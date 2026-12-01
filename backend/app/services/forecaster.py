from datetime import timedelta
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.sale import Sale
from app.schemas.forecast import CategoryForecast, ForecastPoint, ForecastResponse


def forecast_by_category(db: Session, tenant_id: int, horizon_days: int = 30) -> ForecastResponse:
    horizon = 90 if horizon_days >= 60 else 30
    rows = db.query(Sale).filter(Sale.tenant_id == tenant_id).all()
    if not rows:
        return ForecastResponse(horizon_days=horizon, categories=[])

    df = pd.DataFrame(
        [
            {
                "order_date": pd.to_datetime(r.order_date),
                "category": r.category,
                "revenue": float(r.total_amount),
            }
            for r in rows
        ]
    )

    global_min = df["order_date"].min()
    global_max = df["order_date"].max()
    full_idx = pd.date_range(global_min, global_max, freq="D")

    results: list[CategoryForecast] = []
    z = settings.DEFAULT_CONFIDENCE_Z

    for category, grp in df.groupby("category"):
        daily = grp.groupby("order_date")["revenue"].sum().reindex(full_idx, fill_value=0.0)
        y = daily.values.astype(float)
        n = len(y)

        t = np.arange(n, dtype=float).reshape(-1, 1)
        dow = pd.get_dummies(full_idx.dayofweek, prefix="dow", dtype=float)
        for d in range(7):
            col = f"dow_{d}"
            if col not in dow.columns:
                dow[col] = 0.0
        dow = dow[[f"dow_{d}" for d in range(7)]].values
        X = np.hstack([t, dow])

        future_dates = pd.date_range(global_max + timedelta(days=1), periods=horizon, freq="D")
        t_fut = np.arange(n, n + horizon, dtype=float).reshape(-1, 1)
        dow_fut = pd.get_dummies(future_dates.dayofweek, prefix="dow", dtype=float)
        for d in range(7):
            col = f"dow_{d}"
            if col not in dow_fut.columns:
                dow_fut[col] = 0.0
        dow_fut = dow_fut[[f"dow_{d}" for d in range(7)]].values
        X_fut = np.hstack([t_fut, dow_fut])

        if n >= 14:
            model = Ridge(alpha=10.0)
            model.fit(X, y)
            y_hat_hist = model.predict(X)
            dof_denom = max(n - 2, 1)
            resid_std = float(np.sqrt(np.sum((y - y_hat_hist) ** 2) / dof_denom))
            preds = np.maximum(0.0, model.predict(X_fut))
        else:
            mean_val = float(np.mean(y))
            resid_std = float(np.std(y, ddof=1)) if n > 1 else max(mean_val * 0.25, 1.0)
            preds = np.full(horizon, max(0.0, mean_val))

        resid_std = max(resid_std, float(np.mean(y)) * 0.1, 1.0)

        points: list[ForecastPoint] = []
        for step, (dt, pred) in enumerate(zip(future_dates, preds), start=1):
            spread = z * resid_std * (1.0 + 0.005 * step)
            low = max(0.0, float(pred - spread))
            high = max(low, float(pred + spread))
            points.append(
                ForecastPoint(
                    date=dt.date(),
                    predicted_revenue=round(float(pred), 2),
                    lower_bound=round(low, 2),
                    upper_bound=round(high, 2),
                )
            )

        hist_window = y[-min(n, horizon) :]
        hist_avg = float(np.mean(y))
        hist_comparable_sum = float(np.mean(hist_window) * horizon) if len(hist_window) > 0 else 0.0
        forecast_total = round(sum(p.predicted_revenue for p in points), 2)
        lower_total = round(sum(p.lower_bound for p in points), 2)
        upper_total = round(sum(p.upper_bound for p in points), 2)
        growth_pct = (
            round(((forecast_total - hist_comparable_sum) / hist_comparable_sum) * 100, 1)
            if hist_comparable_sum > 0
            else 0.0
        )

        results.append(
            CategoryForecast(
                category=str(category),
                historical_daily_avg=round(hist_avg, 2),
                forecast_total=forecast_total,
                lower_total=lower_total,
                upper_total=upper_total,
                growth_pct=growth_pct,
                series=points,
            )
        )

    results.sort(key=lambda c: c.forecast_total, reverse=True)
    return ForecastResponse(horizon_days=horizon, categories=results)