from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.routes.tenants import resolve_tenant
from app.core.database import get_db
from app.models.tenant import Tenant
from app.schemas.analytics import DashboardAnalyticsResponse
from app.services.analytics_engine import compute_dashboard_analytics

router = APIRouter()


@router.get("/dashboard", response_model=DashboardAnalyticsResponse)
def get_dashboard_analytics(
    dead_stock_days: int | None = Query(default=None, ge=7, le=365),
    category: str | None = Query(default=None),
    db: Session = Depends(get_db),
    tenant: Tenant = Depends(resolve_tenant),
):
    return compute_dashboard_analytics(
        db=db,
        tenant_id=tenant.id,
        dead_stock_days=dead_stock_days,
        category=category,
    )