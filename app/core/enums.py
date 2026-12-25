from enum import Enum


class DocumentType(str, Enum):
    application_form = "application_form"
    id_card = "id_card"
    business_license = "business_license"
    bankbook_or_card = "bankbook_or_card"
    power_of_attorney = "power_of_attorney"
    corporate_seal_certificate = "corporate_seal_certificate"
    etc = "etc"


class ApplicationStatus(str, Enum):
    DRAFT = "DRAFT"
    QUALITY_CHECKING = "QUALITY_CHECKING"
    NEEDS_SUPPLEMENT = "NEEDS_SUPPLEMENT"
    READY_TO_SUBMIT = "READY_TO_SUBMIT"
    SUBMITTED = "SUBMITTED"
    PROCESSING = "PROCESSING"
    REJECTED = "REJECTED"
    COMPLETED = "COMPLETED"


class QualityStatus(str, Enum):
    PASS = "PASS"
    REVIEW = "REVIEW"
    RETAKE = "RETAKE"
