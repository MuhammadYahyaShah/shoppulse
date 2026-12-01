import React, { useEffect, useState } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import type { ForecastResponse } from "../types/shoppulse";

interface Props {
  forecast: ForecastResponse | null;
  horizonDays: 30 | 90;
  onHorizonChange: (h: 30 | 90) => void;
}

export const ForecastChart: React.FC<Props> = ({
  forecast,
  horizonDays,
  onHorizonChange
}) => {
  const [selectedCategory, setSelectedCategory] = useState<string>("");

  useEffect(() => {
    if (forecast && forecast.categories.length > 0) {
      const exists = forecast.categories.some((c) => c.category === selectedCategory);
      if (!exists) {
        setSelectedCategory(forecast.categories[0].category);
      }
    } else {
      setSelectedCategory("");
    }
  }, [forecast, selectedCategory]);

  const activeCat =
    forecast?.categories.find((c) => c.category === selectedCategory) ||
    forecast?.categories[0] ||
    null;

  return (
    <section className="rounded-xl border border-slate-800 bg-slate-900/80 p-5">
      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h3 className="text-base font-semibold text-white">
            Category Sales Forecast ({horizonDays}-Day)
          </h3>
          <p className="text-xs text-slate-400">
            Ridge trend + day-of-week model with lower/upper confidence bounds
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {forecast && forecast.categories.length > 0 && (
            <select
              value={activeCat?.category || ""}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs text-white"
            >
              {forecast.categories.map((c) => (
                <option key={c.category} value={c.category}>
                  {c.category}
                </option>
              ))}
            </select>
          )}

          <div className="inline-flex rounded-lg border border-slate-700 bg-slate-950 p-0.5 text-xs">
            <button
              type="button"
              onClick={() => onHorizonChange(30)}
              className={`rounded-md px-2.5 py-1 font-medium transition ${
                horizonDays === 30
                  ? "bg-emerald-500 text-slate-950"
                  : "text-slate-300 hover:text-white"
              }`}
            >
              30d
            </button>
            <button
              type="button"
              onClick={() => onHorizonChange(90)}
              className={`rounded-md px-2.5 py-1 font-medium transition ${
                horizonDays === 90
                  ? "bg-emerald-500 text-slate-950"
                  : "text-slate-300 hover:text-white"
              }`}
            >
              90d
            </button>
          </div>
        </div>
      </div>

      {!activeCat ? (
        <div className="flex h-64 items-center justify-center text-sm text-slate-500">
          Load POS data to generate category forecasts.
        </div>
      ) : (
        <>
          <div className="mb-4 grid grid-cols-3 gap-3 rounded-lg border border-slate-800 bg-slate-950/70 p-3 text-xs">
            <div>
              <div className="text-slate-400">Projected Total</div>
              <div className="mt-0.5 text-sm font-bold text-emerald-400">
                ${activeCat.forecast_total.toLocaleString(undefined, { minimumFractionDigits: 2 })}
              </div>
            </div>
            <div>
              <div className="text-slate-400">Confidence Band</div>
              <div className="mt-0.5 text-sm font-semibold text-slate-200">
                ${activeCat.lower_total.toLocaleString()} – ${activeCat.upper_total.toLocaleString()}
              </div>
            </div>
            <div>
              <div className="text-slate-400">Vs. Recent Pace</div>
              <div
                className={`mt-0.5 text-sm font-bold ${
                  activeCat.growth_pct >= 0 ? "text-emerald-400" : "text-amber-400"
                }`}
              >
                {activeCat.growth_pct >= 0 ? `+${activeCat.growth_pct}%` : `${activeCat.growth_pct}%`}
              </div>
            </div>
          </div>

          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={activeCat.series} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="date" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0f172a",
                    borderColor: "#334155",
                    borderRadius: "8px",
                    color: "#f8fafc"
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="upper_bound"
                  stroke="#64748b"
                  strokeDasharray="3 3"
                  fill="#475569"
                  fillOpacity={0.18}
                  name="Upper Bound"
                />
                <Area
                  type="monotone"
                  dataKey="predicted_revenue"
                  stroke="#34d399"
                  strokeWidth={2}
                  fill="#10b981"
                  fillOpacity={0.3}
                  name="Forecast"
                />
                <Area
                  type="monotone"
                  dataKey="lower_bound"
                  stroke="#64748b"
                  strokeDasharray="3 3"
                  fill="#0f172a"
                  fillOpacity={0.4}
                  name="Lower Bound"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </>
      )}
    </section>
  );
};