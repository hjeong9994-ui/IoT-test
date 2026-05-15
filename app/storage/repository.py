from dataclasses import dataclass, field
from app.core.enums import ApplicationStatus


@dataclass
class Application:
    application_id: str
    biz_type: str
    owner_type: str
    status: ApplicationStatus = ApplicationStatus.DRAFT
    documents: dict = field(default_factory=dict)


DB: dict[str, Application] = {}

REQUIRED_DOC_RULES = {
    ("신규", "개인/개인사업자"): ["application_form", "id_card"],
    ("신규", "법인사업자"): ["application_form", "business_license", "corporate_seal_certificate"],
    ("변경", "개인/개인사업자"): ["application_form", "id_card"],
    ("정지/해지", "개인/개인사업자"): ["application_form", "id_card"],
}
