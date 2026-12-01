from datetime import date, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base
import app.models
from app.models.tenant import Tenant
from app.models.sale import Sale
from app.services.analytics_engine import compute_dashboard_analytics
from app.services.forecaster import forecast_by_category

def test_analytics_dead_stock_and_forecast():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    tenant = Tenant(name="Test Store", slug="test-store")
    db.add(tenant); db.commit(); db.refresh(tenant)
    base_date = date(2026, 11, 1)
    for i in range(20):
        db.add(Sale(tenant_id=tenant.id, order_date=base_date + timedelta(days=i), sku="BEV-1", product_name="Iced Latte", category="Beverages", quantity=5, unit_price=4.0, total_amount=20.0))
    db.add(Sale(tenant_id=tenant.id, order_date=base_date - timedelta(days=60), sku="OLD-9", product_name="Legacy Scarf", category="Apparel", quantity=1, unit_price=30.0, total_amount=30.0))
    db.commit()
    analytics = compute_dashboard_analytics(db, tenant_id=tenant.id, dead_stock_days=45)
    assert analytics.kpis.transaction_count == 21
    assert analytics.kpis.dead_stock_count == 1
    assert analytics.dead_stock[0].sku == "OLD-9"
    forecast = forecast_by_category(db, tenant_id=tenant.id, horizon_days=30)
    assert forecast.horizon_days == 30 and len(forecast.categories) >= 1 and forecast.categories[0].forecast_total > 0
    db.close()
