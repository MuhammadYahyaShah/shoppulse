import calendar
import pandas as pd
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.sale import Sale
from app.schemas.analytics import (
    DashboardAnalyticsResponse,
    DeadStockItem,
    KpiSummary,
    SeasonalityItem,
    TopProductItem,
    TrendPoint,
)


def compute_dashboard_analytics(
    db: Session,
    tenant_id: int,
    dead_stock_days: int | None = None,
    category: str | None = None,
) -> DashboardAnalyticsResponse:
    threshold_days = dead_stock_days if dead_stock_days is not None else settings.DEAD_STOCK_DAYS

    query = db.query(Sale).filter(Sale.tenant_id == tenant_id)
    if category and category.lower() != "all":
        query = query.filter(Sale.category == category)

    rows = query.all()
    if not rows:
        return DashboardAnalyticsResponse(
            kpis=KpiSummary(
                total_revenue=0.0,
                total_units=0.0,
                transaction_count=0,
                avg_order_value=0.0,
                active_skus=0,
                dead_stock_count=0,
                date_start=None,
                date_end=None,
            ),
            revenue_trend=[],
            top_products=[],
            seasonality=[],
            dead_stock=[],
        )

    df = pd.DataFrame(
        [
            {
                "order_date": r.order_date,
                "sku": r.sku,
                "product_name": r.product_name,
                "category": r.category,
                "quantity": float(r.quantity),
                "total_amount": float(r.total_amount),
            }
            for r in rows
        ]
    )
    df["order_date"] = pd.to_datetime(df["order_date"])

    total_revenue = round(float(df["total_amount"].sum()), 2)
    total_units = round(float(df["quantity"].sum()), 2)
    tx_count = int(len(df))
    aov = round(total_revenue / tx_count, 2) if tx_count else 0.0
    active_skus = int(df["sku"].nunique())
    date_start = df["order_date"].min().date()
    date_end = df["order_date"].max().date()

    span_days = (date_end - date_start).days
    freq = "W-MON" if span_days <= 180 else "MS"
    trend_df = (
        df.set_index("order_date")
        .resample(freq)
        .agg(revenue=("total_amount", "sum"), units=("quantity", "sum"))
        .reset_index()
    )
    revenue_trend = [
        TrendPoint(
            period=row["order_date"].strftime("%Y-%m-%d" if freq == "W-MON" else "%Y-%m"),
            revenue=round(float(row["revenue"]), 2),
            units=round(float(row["units"]), 2),
        )
        for _, row in trend_df.iterrows()
    ]

    prod_df = (
        df.groupby(["sku", "product_name", "category"], as_index=False)
        .agg(revenue=("total_amount", "sum"), units_sold=("quantity", "sum"))
        .sort_values("revenue", ascending=False)
        .head(10)
    )
    top_products = [
        TopProductItem(
            sku=row["sku"],
            product_name=row["product_name"],
            category=row["category"],
            revenue=round(float(row["revenue"]), 2),
            units_sold=round(float(row["units_sold"]), 2),
            share_pct=round((float(row["revenue"]) / total_revenue) * 100, 1) if total_revenue > 0 else 0.0,
        )
        for _, row in prod_df.iterrows()
    ]

    df["year_month"] = df["order_date"].dt.to_period("M")
    df["month_num"] = df["order_date"].dt.month
    monthly_totals = df.groupby(["year_month", "month_num"], as_index=False)["total_amount"].sum()
    month_avg = monthly_totals.groupby("month_num", as_index=False)["total_amount"].mean()
    overall_month_mean = float(month_avg["total_amount"].mean()) if len(month_avg) > 0 else 1.0

    seasonality = [
        SeasonalityItem(
            month_num=int(row["month_num"]),
            month_name=calendar.month_abbr[int(row["month_num"])],
            avg_revenue=round(float(row["total_amount"]), 2),
            seasonality_index=round(float(row["total_amount"]) / overall_month_mean, 2)
            if overall_month_mean > 0
            else 1.0,
        )
        for _, row in month_avg.sort_values("month_num").iterrows()
    ]

    ref_date = df["order_date"].max()
    sku_activity = (
        df.groupby(["sku", "product_name", "category"], as_index=False)
        .agg(
            last_sale=("order_date", "max"),
            total_units_sold=("quantity", "sum"),
            historical_revenue=("total_amount", "sum"),
        )
    )
    sku_activity["days_since"] = (ref_date - sku_activity["last_sale"]).dt.days
    dead_df = sku_activity[sku_activity["days_since"] >= threshold_days].sort_values(
        "days_since", ascending=False
    )

    dead_stock = [
        DeadStockItem(
            sku=row["sku"],
            product_name=row["product_name"],
            category=row["category"],
            last_sale_date=row["last_sale"].date(),
            days_since_last_sale=int(row["days_since"]),
            total_units_sold=round(float(row["total_units_sold"]), 2),
            historical_revenue=round(float(row["historical_revenue"]), 2),
        )
        for _, row in dead_df.iterrows()
    ]

    return DashboardAnalyticsResponse(
        kpis=KpiSummary(
            total_revenue=total_revenue,
            total_units=total_units,
            transaction_count=tx_count,
            avg_order_value=aov,
            active_skus=active_skus,
            dead_stock_count=len(dead_stock),
            date_start=date_start,
            date_end=date_end,
        ),
        revenue_trend=revenue_trend,
        top_products=top_products,
        seasonality=seasonality,
        dead_stock=dead_stock,
    )