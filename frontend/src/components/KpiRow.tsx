import React from "react";
import { AlertTriangle, DollarSign, Layers, Receipt, ShoppingBag } from "lucide-react";
import type { KpiSummary } from "../types/shoppulse";

interface Props {
  kpis: KpiSummary;
}

export const KpiRow: React.FC<Props> = ({ kpis }) => {
  const cards = [
    {
      label: "Total Revenue",
      value: `$${kpis.total_revenue.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`,
      sub: kpis.date_start && kpis.date_end ? `${kpis.date_start} to ${kpis.date_end}` : "No data loaded",
      icon: DollarSign,
      accent: "text-emerald-400"
    },
    {
      label: "Transactions",
      value: kpis.transaction_count.toLocaleString(),
      sub: `${kpis.total_units.toLocaleString()} units sold`,
      icon: Receipt,
      accent: "text-sky-400"
    },
    {
      label: "Avg Order Value",
      value: `$${kpis.avg_order_value.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`,
      sub: "Per line transaction",
      icon: ShoppingBag,
      accent: "text-violet-400"
    },
    {
      label: "Active SKUs",
      value: kpis.active_skus.toLocaleString(),
      sub: "Distinct sold items",
      icon: Layers,
      accent: "text-cyan-400"
    },
    {
      label: "Dead-Stock SKUs",
      value: kpis.dead_stock_count.toLocaleString(),
      sub: "Stagnant inventory items",
      icon: AlertTriangle,
      accent: kpis.dead_stock_count > 0 ? "text-amber-400" : "text-slate-400"
    }
  ];

  return (
    <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-5">
      {cards.map((c) => {
        const Icon = c.icon;
        return (
          <div
            key={c.label}
            className="rounded-xl border border-slate-800 bg-slate-900/80 p-4 shadow-sm"
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium uppercase tracking-wider text-slate-400">
                {c.label}
              </span>
              <Icon className={`h-4 w-4 ${c.accent}`} />
            </div>
            <div className="mt-2 text-2xl font-bold text-white">{c.value}</div>
            <div className="mt-1 text-xs text-slate-400">{c.sub}</div>
          </div>
        );
      })}
    </section>
  );
};