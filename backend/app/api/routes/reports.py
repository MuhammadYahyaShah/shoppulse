import calendar
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.routes.tenants import resolve_tenant
from app.core.database import get_db
from app.models.sale import Sale
from app.models.tenant import Tenant
from app.schemas.report import ExecutiveSummaryResponse
from app.services.ai_narrator import generate_executive_summary
from app.services.analytics_engine import compute_dashboard_analytics
from app.services.forecaster import forecast_by_category
from app.services.pdf_exporter import build_executive_pdf

router = APIRouter()


def _month_date_range(db: Session, tenant_id: int, month: str) -> tuple[date, date, str]:
    if month == "latest":
        latest_sale = (
            db.query(Sale)
            .filter(Sale.tenant_id == tenant_id)
            .order_by(Sale.order_date.desc())
            .first()
        )
        if not latest_sale:
            raise HTTPException(status_code=404, detail="No sales records found for this tenant")
        year, mo = latest_sale.order_date.year, latest_sale.order_date.month
    else:
        try:
            parts = month.split("-")
            if len(parts) != 2:
                raise ValueError
            year, mo = int(parts[0]), int(parts[1])
            if not (1 <= mo <= 12):
                raise ValueError
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid month format; use YYYY-MM or 'latest'")

    last_day = calendar.monthrange(year, mo)[1]
    start_dt = date(year, mo, 1)
    end_dt = date(year, mo, last_day)
    label = f"{year:04d}-{mo:02d} ({start_dt} to {end_dt})"
    return start_dt, end_dt, label


@router.get("/summary", response_model=ExecutiveSummaryResponse)
def get_ai_summary(
    horizon_days: int = Query(default=30),
    month: str | None = Query(default=None),
    db: Session = Depends(get_db),
    tenant: Tenant = Depends(resolve_tenant),
):
    analytics = compute_dashboard_analytics(db=db, tenant_id=tenant.id)
    forecast = forecast_by_category(db=db, tenant_id=tenant.id, horizon_days=horizon_days)
    summary = generate_executive_summary(tenant.name, analytics, forecast)
    if month:
        start_dt, end_dt, label = _month_date_range(db, tenant.id, month)
        month_sales = (
            db.query(Sale)
            .filter(Sale.tenant_id == tenant.id, Sale.order_date >= start_dt, Sale.order_date <= end_dt)
            .all()
        )
        month_rev = sum(float(r.total_amount) for r in month_sales)
        month_txns = len(month_sales)
        summary.period_label = label
        summary.what_happened.insert(
            0,
            f"Monthly window ({year_mo := f'{start_dt.year:04d}-{start_dt.month:02d}'}): ${month_rev:,.2f} across {month_txns:,} transactions.",
        )
    return summary


@router.get("/export.pdf")
def export_report_pdf(
    horizon_days: int = Query(default=30),
    month: str | None = Query(default=None),
    db: Session = Depends(get_db),
    tenant: Tenant = Depends(resolve_tenant),
):
    analytics = compute_dashboard_analytics(db=db, tenant_id=tenant.id)
    forecast = forecast_by_category(db=db, tenant_id=tenant.id, horizon_days=horizon_days)
    summary = generate_executive_summary(tenant.name, analytics, forecast)
    if month:
        start_dt, end_dt, label = _month_date_range(db, tenant.id, month)
        month_sales = (
            db.query(Sale)
            .filter(Sale.tenant_id == tenant.id, Sale.order_date >= start_dt, Sale.order_date <= end_dt)
            .all()
        )
        month_rev = sum(float(r.total_amount) for r in month_sales)
        month_txns = len(month_sales)
        summary.period_label = label
        summary.what_happened.insert(
            0,
            f"Monthly window ({start_dt.year:04d}-{start_dt.month:02d}): ${month_rev:,.2f} across {month_txns:,} transactions.",
        )
    pdf_bytes = build_executive_pdf(analytics, forecast, summary)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="shoppulse-{tenant.slug}.pdf"'},
    )