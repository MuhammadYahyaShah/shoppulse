from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
import app.main
import app.models


def test_api_end_to_end_flow():
    fastapi_app = app.main.app
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db
    client = TestClient(fastapi_app)

    try:
        t1 = client.post("/api/tenants/", json={"name": "Store One", "slug": "store-one"})
        t2 = client.post("/api/tenants/", json={"name": "Store Two", "slug": "store-two"})
        assert t1.status_code in (200, 201)
        assert t2.status_code in (200, 201)
        t1_id = t1.json()["id"]
        t2_id = t2.json()["id"]

        csv_rows = ["order_date,sku,product_name,category,quantity,unit_price,total_amount"]
        for day in range(1, 16):
            d_str = f"2026-11-{day:02d}"
            csv_rows.append(f"{d_str},SKU-1,Espresso,Beverages,4,$3.50,$14.00")
        csv_content = "\n".join(csv_rows).encode("utf-8")

        upload = client.post(
            "/api/ingestion/upload",
            headers={"X-Tenant-ID": str(t1_id)},
            files={"file": ("pos.csv", csv_content, "text/csv")},
        )
        assert upload.status_code == 200

        dash_t1 = client.get("/api/analytics/dashboard", headers={"X-Tenant-ID": str(t1_id)})
        dash_t2 = client.get("/api/analytics/dashboard", headers={"X-Tenant-ID": str(t2_id)})
        assert dash_t1.status_code == 200
        assert dash_t2.status_code == 200
        assert dash_t1.json()["kpis"]["transaction_count"] == 15
        assert dash_t2.json()["kpis"]["transaction_count"] == 0

        forecast = client.get("/api/forecast/", headers={"X-Tenant-ID": str(t1_id)})
        summary = client.get("/api/reports/summary", headers={"X-Tenant-ID": str(t1_id)})
        pdf = client.get("/api/reports/export.pdf", headers={"X-Tenant-ID": str(t1_id)})

        assert forecast.status_code == 200
        assert summary.status_code == 200
        assert pdf.status_code == 200
        assert len(pdf.content) > 100
    finally:
        fastapi_app.dependency_overrides.clear()