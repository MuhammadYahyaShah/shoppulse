from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.models import tenant as _tenant_models  # noqa: F401
from app.models import upload as _upload_models  # noqa: F401
from app.models import sale as _sale_models  # noqa: F401
from app.models.tenant import Tenant
from app.api.routes import tenants, ingestion, analytics, forecast, reports


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        existing = db.query(Tenant).filter(Tenant.slug == settings.DEFAULT_TENANT_SLUG).first()
        if not existing:
            db.add(Tenant(name="Demo Retail Store", slug=settings.DEFAULT_TENANT_SLUG))
            db.commit()
    finally:
        db.close()
    yield


app = FastAPI(title=settings.APP_NAME, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tenants.router, prefix="/api/tenants", tags=["Tenants"])
app.include_router(ingestion.router, prefix="/api/ingestion", tags=["Ingestion"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(forecast.router, prefix="/api/forecast", tags=["Forecast"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])


@app.get("/health")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}