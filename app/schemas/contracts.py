from pydantic import BaseModel, Field
from typing import Dict, List
from app.core.enums import QualityStatus


class QualityCheckResult(BaseModel):
    file_id: str
    document_type: str
    original_filename: str
    detected_file_type: str
    mime_type: str
    file_signature_result: str
    quality_status: QualityStatus
    quality_score: float
    detected_issues: List[str] = Field(default_factory=list)
    correction_applied: List[str] = Field(default_factory=list)
    output_files: Dict[str, str] = Field(default_factory=dict)
    created_at: str
