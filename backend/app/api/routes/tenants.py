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


def resolve_tenant(
    db: Session = Depends(get_db),
    x_tenant_id: str | None = Header(default=None),
) -> Tenant:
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
def list_tenants(db: Session = Depends(get_db)):
    return db.query(Tenant).order_by(Tenant.id.asc()).all()


@router.post("/", response_model=TenantOut)
def create_tenant(payload: TenantCreate, db: Session = Depends(get_db)):
    exists = db.query(Tenant).filter(Tenant.slug == payload.slug).first()
    if exists:
        raise HTTPException(status_code=400, detail="Tenant slug already exists")
    tenant = Tenant(name=payload.name, slug=payload.slug)
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant