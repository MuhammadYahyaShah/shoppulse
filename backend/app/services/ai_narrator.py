import json
from openai import OpenAI

from app.core.config import settings
from app.schemas.analytics import DashboardAnalyticsResponse
from app.schemas.forecast import ForecastResponse
from app.schemas.report import ExecutiveSummaryResponse


def _rule_based_summary(
    tenant_name: str,
    analytics: DashboardAnalyticsResponse,
    forecast: ForecastResponse,
) -> ExecutiveSummaryResponse:
    k = analytics.kpis
    period_label = f"{k.date_start} to {k.date_end}" if k.date_start and k.date_end else "Current Period"

    top_sku = analytics.top_products[0] if analytics.top_products else None
    top_cat = forecast.categories[0] if forecast.categories else None

    what_happened = [
        f"Generated ${k.total_revenue:,.2f} across {k.transaction_count:,} transactions (AOV: ${k.avg_order_value:,.2f}).",
    ]
    if top_sku:
        what_happened.append(
            f"Top revenue driver was {top_sku.product_name} ({top_sku.sku}) at ${top_sku.revenue:,.2f} ({top_sku.share_pct}% of sales)."
        )
    if k.dead_stock_count > 0:
        what_happened.append(
            f"Detected {k.dead_stock_count} slow/dead-stock SKUs with zero sales in {settings.DEAD_STOCK_DAYS}+ days."
        )

    what_to_do = []
    if top_cat:
        what_to_do.append(
            f"Prioritize inventory replenishment for {top_cat.category}, projected at ${top_cat.forecast_total:,.2f} over the next {forecast.horizon_days} days ({top_cat.growth_pct:+.1f}%)."
        )
    if analytics.dead_stock:
        sample_dead = ", ".join(d.sku for d in analytics.dead_stock[:3])
        what_to_do.append(
            f"Run a clearance bundle or 15-25% markdown campaign on stagnant SKUs ({sample_dead}) to free working capital."
        )
    what_to_do.append("Review weekly reorder thresholds ahead of peak seasonal months identified in the seasonality chart.")

    narrative = " ".join(what_happened + what_to_do)
    return ExecutiveSummaryResponse(
        tenant_name=tenant_name,
        period_label=period_label,
        what_happened=what_happened,
        what_to_do=what_to_do,
        narrative=narrative,
        generated_by="deterministic-engine",
    )


def generate_executive_summary(
    tenant_name: str,
    analytics: DashboardAnalyticsResponse,
    forecast: ForecastResponse,
) -> ExecutiveSummaryResponse:
    if not settings.OPENAI_API_KEY:
        return _rule_based_summary(tenant_name, analytics, forecast)

    k = analytics.kpis
    period_label = f"{k.date_start} to {k.date_end}" if k.date_start and k.date_end else "Current Period"

    facts = {
        "tenant": tenant_name,
        "period": period_label,
        "kpis": k.model_dump(mode="json"),
        "top_products": [p.model_dump(mode="json") for p in analytics.top_products[:5]],
        "dead_stock_sample": [d.model_dump(mode="json") for d in analytics.dead_stock[:5]],
        "forecast_horizon_days": forecast.horizon_days,
        "category_forecasts": [
            {
                "category": c.category,
                "forecast_total": c.forecast_total,
                "lower_total": c.lower_total,
                "upper_total": c.upper_total,
                "growth_pct": c.growth_pct,
            }
            for c in forecast.categories[:5]
        ],
    }

    prompt = (
        "You are a retail merchandising analyst. Using ONLY the JSON metrics provided, "
        "return valid JSON with keys: 'what_happened' (list of 3 concise bullet strings), "
        "'what_to_do' (list of 3 actionable bullet strings), and 'narrative' (1 short executive paragraph). "
        "Never invent numbers not present in the JSON.\n\n"
        f"METRICS:\n{json.dumps(facts)}"
    )

    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        data = json.loads(resp.choices[0].message.content or "{}")
        return ExecutiveSummaryResponse(
            tenant_name=tenant_name,
            period_label=period_label,
            what_happened=data.get("what_happened", []),
            what_to_do=data.get("what_to_do", []),
            narrative=data.get("narrative", ""),
            generated_by=settings.OPENAI_MODEL,
        )
    except Exception:
        return _rule_based_summary(tenant_name, analytics, forecast)