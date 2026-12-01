from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.routes.tenants import resolve_tenant
from app.core.database import get_db
from app.models.tenant import Tenant
from app.schemas.forecast import ForecastResponse
from app.services.forecaster import forecast_by_category

router = APIRouter()


@router.get("/", response_model=ForecastResponse)
def get_sales_forecast(
    horizon_days: int = Query(default=30, description="30 or 90 days"),
    db: Session = Depends(get_db),
    tenant: Tenant = Depends(resolve_tenant),
):
    return forecast_by_category(db=db, tenant_id=tenant.id, horizon_days=horizon_days)