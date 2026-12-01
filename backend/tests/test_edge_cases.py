from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
import app.main
import app.models


def _make_client():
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
    return fastapi_app, TestClient(fastapi_app)


def test_empty_tenant_does_not_crash_endpoints():
    fastapi_app, client = _make_client()
    try:
        t = client.post("/api/tenants/", json={"name": "Empty Store", "slug": "empty-store"})
        assert t.status_code in (200, 201)
        tid = t.json()["id"]
        headers = {"X-Tenant-ID": str(tid)}

        for days in (14, 30, 45, 60):
            r = client.get(f"/api/analytics/dashboard?dead_stock_days={days}", headers=headers)
            assert r.status_code == 200

        fc = client.get("/api/forecast/", headers=headers)
        assert fc.status_code == 200

        rep = client.get("/api/reports/summary", headers=headers)
        assert rep.status_code == 200

        pdf = client.get("/api/reports/export.pdf", headers=headers)
        assert pdf.status_code == 200
        assert pdf.content.startswith(b"%PDF")
    finally:
        fastapi_app.dependency_overrides.clear()


def test_bad_uploads_and_invalid_headers():
    fastapi_app, client = _make_client()
    try:
        t = client.post("/api/tenants/", json={"name": "QA Store", "slug": "qa-store"})
        tid = t.json()["id"]
        headers = {"X-Tenant-ID": str(tid)}

        # Empty file
        empty_resp = client.post(
            "/api/ingestion/upload",
            headers=headers,
            files={"file": ("empty.csv", b"", "text/csv")},
        )
        assert empty_resp.status_code in (400, 422)

        # Wrong extension
        txt_resp = client.post(
            "/api/ingestion/upload",
            headers=headers,
            files={"file": ("notes.txt", b"hello world", "text/plain")},
        )
        assert txt_resp.status_code in (400, 422)

        # Missing/invalid tenant header
        bad_hdr = client.get("/api/analytics/dashboard", headers={"X-Tenant-ID": "not-a-number"})
        assert bad_hdr.status_code in (400, 404, 422)
    finally:
        fastapi_app.dependency_overrides.clear()