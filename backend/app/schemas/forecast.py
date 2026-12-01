from datetime import date
from pydantic import BaseModel


class ForecastPoint(BaseModel):
    date: date
    predicted_revenue: float
    lower_bound: float
    upper_bound: float


class CategoryForecast(BaseModel):
    category: str
    historical_daily_avg: float
    forecast_total: float
    lower_total: float
    upper_total: float
    growth_pct: float
    series: list[ForecastPoint]


class ForecastResponse(BaseModel):
    horizon_days: int
    categories: list[CategoryForecast]