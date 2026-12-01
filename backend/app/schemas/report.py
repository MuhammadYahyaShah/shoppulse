from pydantic import BaseModel


class ExecutiveSummaryResponse(BaseModel):
    tenant_name: str
    period_label: str
    what_happened: list[str]
    what_to_do: list[str]
    narrative: str
    generated_by: str