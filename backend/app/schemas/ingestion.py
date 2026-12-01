from datetime import datetime
from pydantic import BaseModel


class ValidationIssue(BaseModel):
    row_number: int
    reason: str


class UploadResponse(BaseModel):
    batch_id: int
    tenant_id: int
    filename: str
    rows_total: int
    rows_valid: int
    rows_skipped: int
    detected_columns: dict[str, str]
    warnings: list[ValidationIssue]
    uploaded_at: datetime