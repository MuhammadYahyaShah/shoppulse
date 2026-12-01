from datetime import date
from pydantic import BaseModel


class KpiSummary(BaseModel):
    total_revenue: float
    total_units: float
    transaction_count: int
    avg_order_value: float
    active_skus: int
    dead_stock_count: int
    date_start: date | None
    date_end: date | None


class TrendPoint(BaseModel):
    period: str
    revenue: float
    units: float


class TopProductItem(BaseModel):
    sku: str
    product_name: str
    category: str
    revenue: float
    units_sold: float
    share_pct: float


class SeasonalityItem(BaseModel):
    month_num: int
    month_name: str
    avg_revenue: float
    seasonality_index: float


class DeadStockItem(BaseModel):
    sku: str
    product_name: str
    category: str
    last_sale_date: date
    days_since_last_sale: int
    total_units_sold: float
    historical_revenue: float


class DashboardAnalyticsResponse(BaseModel):
    kpis: KpiSummary
    revenue_trend: list[TrendPoint]
    top_products: list[TopProductItem]
    seasonality: list[SeasonalityItem]
    dead_stock: list[DeadStockItem]