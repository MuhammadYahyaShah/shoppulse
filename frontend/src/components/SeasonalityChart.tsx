import React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import type { SeasonalityItem } from "../types/shoppulse";

interface Props {
  data: SeasonalityItem[];
}

export const SeasonalityChart: React.FC<Props> = ({ data }) => {
  return (
    <section className="min-w-0 rounded-xl border border-slate-800 bg-slate-900/80 p-5">
      <div className="mb-4">
        <h3 className="text-base font-semibold text-white">Monthly Seasonality</h3>
        <p className="text-xs text-slate-400">Average monthly revenue and seasonality index (1.00 = baseline)</p>
      </div>

      {data.length === 0 ? (
        <div className="flex h-64 items-center justify-center text-sm text-slate-500">
          No seasonality data yet.
        </div>
      ) : (
        <div className="min-w-0 w-full">
          <ResponsiveContainer width="100%" height={256}>
            <BarChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="month_name" stroke="#94a3b8" fontSize={12} />
              <YAxis stroke="#94a3b8" fontSize={12} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#0f172a",
                  borderColor: "#334155",
                  borderRadius: "8px",
                  color: "#f8fafc"
                }}
                formatter={(val: number, name: string) =>
                  name === "avg_revenue"
                    ? [`$${val.toLocaleString()}`, "Avg Revenue"]
                    : [val, "Seasonality Index"]
                }
              />
              <Bar dataKey="avg_revenue" fill="#38bdf8" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </section>
  );
};