from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.tenant import Tenant

router = APIRouter()


class TenantCreate(BaseModel):
    name: str
    slug: str


class TenantOut(BaseModel):
    id: int
    name: str
    slug: str

    class Config:
        from_attributes = True


def _verify_workspace_access(x_workspace_key: str | None) -> None:
    expected_key = getattr(settings, "WORKSPACE_ACCESS_KEY", None)
    require_key = getattr(settings, "REQUIRE_WORKSPACE_KEY", False)
    if require_key or expected_key:
        if not expected_key or x_workspace_key != expected_key:
            raise HTTPException(status_code=401, detail="Unauthorized workspace access")


def resolve_tenant(
    db: Session = Depends(get_db),
    x_tenant_id: str | None = Header(default=None),
    x_workspace_key: str | None = Header(default=None),
) -> Tenant:
    _verify_workspace_access(x_workspace_key)
    if x_tenant_id:
        if x_tenant_id.isdigit():
            tenant = db.query(Tenant).filter(Tenant.id == int(x_tenant_id)).first()
        else:
            tenant = db.query(Tenant).filter(Tenant.slug == x_tenant_id).first()
        if not tenant:
            raise HTTPException(status_code=404, detail=f"Tenant '{x_tenant_id}' not found")
        return tenant

    tenant = db.query(Tenant).filter(Tenant.slug == settings.DEFAULT_TENANT_SLUG).first()
    if not tenant:
        tenant = Tenant(name="Demo Retail Store", slug=settings.DEFAULT_TENANT_SLUG)
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
    return tenant


@router.get("/", response_model=list[TenantOut])
def list_tenants(
    db: Session = Depends(get_db),
    x_workspace_key: str | None = Header(default=None),
):
    _verify_workspace_access(x_workspace_key)
    return db.query(Tenant).order_by(Tenant.id.asc()).all()


@router.post("/", response_model=TenantOut)
def create_tenant(
    payload: TenantCreate,
    db: Session = Depends(get_db),
    x_workspace_key: str | None = Header(default=None),
):
    _verify_workspace_access(x_workspace_key)
    exists = db.query(Tenant).filter(Tenant.slug == payload.slug).first()
    if exists:
        raise HTTPException(status_code=400, detail="Tenant slug already exists")
    tenant = Tenant(name=payload.name, slug=payload.slug)
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant