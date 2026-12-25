from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
import cv2
import numpy as np
from app.core.enums import QualityStatus


class QualityEngine:
    def evaluate_image(self, image: np.ndarray) -> tuple[float, list[str]]:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        brightness = float(np.mean(gray))
        lap = cv2.Laplacian(gray, cv2.CV_64F).var()
        h, w = gray.shape
        issues = []

        if brightness < 70:
            issues.append("brightness")
        if lap < 90:
            issues.append("blur")
        if w < 1200 or h < 1600:
            issues.append("resolution")

        border = gray[0:20, :].mean() + gray[-20:, :].mean() + gray[:, 0:20].mean() + gray[:, -20:].mean()
        if border / 4 < 40:
            issues.append("crop_missing")

        score = max(0.0, 100.0 - (len(issues) * 18.0))
        return score, issues

    def classify(self, score: float, issues: list[str]) -> QualityStatus:
        if "crop_missing" in issues or "blur" in issues and score < 55:
            return QualityStatus.RETAKE
        if score < 70 or issues:
            return QualityStatus.REVIEW
        return QualityStatus.PASS

    def build_result(self, *, file_id: str, document_type: str, original_filename: str, detected_file_type: str, mime_type: str, file_signature_result: str, score: float, issues: list[str], corrections: list[str], outputs: dict) -> dict:
        return {
            "file_id": file_id,
            "document_type": document_type,
            "original_filename": original_filename,
            "detected_file_type": detected_file_type,
            "mime_type": mime_type,
            "file_signature_result": file_signature_result,
            "quality_status": self.classify(score, issues),
            "quality_score": round(score, 2),
            "detected_issues": issues,
            "correction_applied": corrections,
            "output_files": outputs,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
