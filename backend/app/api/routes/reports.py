from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.routes.tenants import resolve_tenant
from app.core.database import get_db
from app.models.tenant import Tenant
from app.schemas.report import ExecutiveSummaryResponse
from app.services.ai_narrator import generate_executive_summary
from app.services.analytics_engine import compute_dashboard_analytics
from app.services.forecaster import forecast_by_category
from app.services.pdf_exporter import build_executive_pdf

router = APIRouter()


@router.get("/summary", response_model=ExecutiveSummaryResponse)
def get_ai_summary(
    horizon_days: int = Query(default=30),
    db: Session = Depends(get_db),
    tenant: Tenant = Depends(resolve_tenant),
):
    analytics = compute_dashboard_analytics(db=db, tenant_id=tenant.id)
    forecast = forecast_by_category(db=db, tenant_id=tenant.id, horizon_days=horizon_days)
    return generate_executive_summary(tenant.name, analytics, forecast)


@router.get("/export.pdf")
def export_report_pdf(
    horizon_days: int = Query(default=30),
    db: Session = Depends(get_db),
    tenant: Tenant = Depends(resolve_tenant),
):
    analytics = compute_dashboard_analytics(db=db, tenant_id=tenant.id)
    forecast = forecast_by_category(db=db, tenant_id=tenant.id, horizon_days=horizon_days)
    summary = generate_executive_summary(tenant.name, analytics, forecast)
    pdf_bytes = build_executive_pdf(analytics, forecast, summary)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="shoppulse-{tenant.slug}.pdf"'},
    )