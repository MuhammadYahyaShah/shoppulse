from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.api.routes.tenants import resolve_tenant
from app.core.database import get_db
from app.models.sale import Sale
from app.models.tenant import Tenant
from app.models.upload import UploadBatch
from app.schemas.ingestion import UploadResponse
from app.services.pos_cleaner import parse_and_clean_pos_file

router = APIRouter()
DEMO_CSV_PATH = Path(__file__).resolve().parents[2] / "data" / "sample_pos_retail.csv"


def _ingest_bytes(
    db: Session,
    tenant: Tenant,
    file_bytes: bytes,
    filename: str,
    replace_existing: bool,
) -> UploadResponse:
    try:
        cleaned = parse_and_clean_pos_file(file_bytes, filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if replace_existing:
        db.query(Sale).filter(Sale.tenant_id == tenant.id).delete()
        db.query(UploadBatch).filter(UploadBatch.tenant_id == tenant.id).delete()
        db.flush()

    batch = UploadBatch(
        tenant_id=tenant.id,
        filename=filename,
        rows_total=cleaned.rows_total,
        rows_valid=cleaned.rows_valid,
        rows_skipped=cleaned.rows_skipped,
    )
    db.add(batch)
    db.flush()

    records = [
        Sale(
            tenant_id=tenant.id,
            batch_id=batch.id,
            order_date=row["order_date"],
            sku=row["sku"],
            product_name=row["product_name"],
            category=row["category"],
            quantity=float(row["quantity"]),
            unit_price=float(row["unit_price"]),
            total_amount=float(row["total_amount"]),
        )
        for _, row in cleaned.dataframe.iterrows()
    ]
    db.bulk_save_objects(records)
    db.commit()
    db.refresh(batch)

    return UploadResponse(
        batch_id=batch.id,
        tenant_id=tenant.id,
        filename=batch.filename,
        rows_total=batch.rows_total,
        rows_valid=batch.rows_valid,
        rows_skipped=batch.rows_skipped,
        detected_columns=cleaned.detected_columns,
        warnings=cleaned.warnings,
        uploaded_at=batch.uploaded_at,
    )


@router.post("/upload", response_model=UploadResponse)
async def upload_pos_file(
    file: UploadFile = File(...),
    replace_existing: bool = Query(default=True),
    db: Session = Depends(get_db),
    tenant: Tenant = Depends(resolve_tenant),
):
    content = await file.read()
    return _ingest_bytes(db, tenant, content, file.filename or "pos_upload.csv", replace_existing)


@router.post("/demo", response_model=UploadResponse)
def load_demo_pos_data(
    db: Session = Depends(get_db),
    tenant: Tenant = Depends(resolve_tenant),
):
    if not DEMO_CSV_PATH.exists():
        raise HTTPException(status_code=500, detail="Demo POS dataset not found on server.")
    return _ingest_bytes(db, tenant, DEMO_CSV_PATH.read_bytes(), "sample_pos_retail.csv", replace_existing=True)