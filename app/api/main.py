from pathlib import Path
from uuid import uuid4
import json
import shutil
import cv2
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from app.services.file_type_detector import FileTypeDetector
from app.services.quality_engine import QualityEngine
from app.services.correction_engine import CorrectionEngine
from app.services.pdf_engine import PdfInspectionEngine
from app.storage.repository import DB, Application, REQUIRED_DOC_RULES
from app.core.enums import ApplicationStatus, QualityStatus

app = FastAPI(title="대리점 서류접수 품질검사 MVP")
quality_engine = QualityEngine()
correction_engine = CorrectionEngine()
pdf_engine = PdfInspectionEngine()
BASE = Path("storage")


@app.post("/applications")
def create_application(application_id: str = Form(...), biz_type: str = Form(...), owner_type: str = Form(...)):
    DB[application_id] = Application(application_id=application_id, biz_type=biz_type, owner_type=owner_type)
    return {"application_id": application_id, "status": DB[application_id].status}


@app.post("/applications/{application_id}/documents/{document_type}")
def upload_document(application_id: str, document_type: str, file: UploadFile = File(...)):
    if application_id not in DB:
        raise HTTPException(404, "application not found")

    app_data = DB[application_id]
    app_data.status = ApplicationStatus.QUALITY_CHECKING
    base_dir = BASE / application_id
    originals = base_dir / "originals"
    processed = base_dir / "processed"
    prints = base_dir / "print"
    metadata = base_dir / "metadata"
    for d in [originals, processed, prints, metadata, base_dir / "audit"]:
        d.mkdir(parents=True, exist_ok=True)

    file_id = str(uuid4())
    origin_path = originals / f"{file_id}_{file.filename}"
    with origin_path.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    detected = FileTypeDetector.detect(origin_path, file.content_type)
    output_files = {"original": str(origin_path)}
    corrections = []

    if detected["detected_file_type"] in {"pdf"}:
        pdf_info = pdf_engine.inspect(origin_path)
        score = 65.0 if pdf_info["photo_pdf_suspected"] else 80.0
        issues = [k for k, v in pdf_info.items() if v and k in {"photo_pdf_suspected", "print_unfit_pdf"}]
    else:
        image = cv2.imread(str(origin_path))
        if image is None:
            raise HTTPException(400, "unsupported or corrupted file")
        score, issues = quality_engine.evaluate_image(image)
        processed_path = processed / f"{file_id}.jpg"
        corrections = correction_engine.process_image(origin_path, processed_path)
        output_files["processed"] = str(processed_path)
        pdf_path = prints / f"{file_id}.pdf"
        correction_engine.convert_to_a4_pdf(processed_path, pdf_path)
        output_files["print_pdf"] = str(pdf_path)

    result = quality_engine.build_result(
        file_id=file_id,
        document_type=document_type,
        original_filename=file.filename,
        detected_file_type=detected["detected_file_type"],
        mime_type=detected["mime_type"],
        file_signature_result=detected["file_signature_result"],
        score=score,
        issues=issues,
        corrections=corrections,
        outputs=output_files,
    )

    meta_path = metadata / f"{file_id}.json"
    meta_path.write_text(json.dumps(result, ensure_ascii=False, default=str, indent=2), encoding="utf-8")
    app_data.documents[document_type] = result

    required = REQUIRED_DOC_RULES.get((app_data.biz_type, app_data.owner_type), [])
    required_results = [app_data.documents.get(doc) for doc in required if app_data.documents.get(doc)]
    if any(r["quality_status"] == QualityStatus.RETAKE for r in required_results):
        app_data.status = ApplicationStatus.NEEDS_SUPPLEMENT
    elif required and len(required_results) == len(required):
        app_data.status = ApplicationStatus.READY_TO_SUBMIT

    return {"application_id": application_id, "status": app_data.status, "result": result}


@app.post("/applications/{application_id}/submit")
def submit(application_id: str):
    app_data = DB[application_id]
    if app_data.status != ApplicationStatus.READY_TO_SUBMIT:
        raise HTTPException(400, "required documents are not ready")
    app_data.status = ApplicationStatus.SUBMITTED
    return {"application_id": application_id, "status": app_data.status}
