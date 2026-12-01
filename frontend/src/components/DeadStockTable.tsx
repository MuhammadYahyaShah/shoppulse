import React from "react";
import type { DeadStockItem } from "../types/shoppulse";

interface Props {
  items: DeadStockItem[];
  thresholdDays: number;
  onThresholdChange: (days: number) => void;
}

export const DeadStockTable: React.FC<Props> = ({
  items,
  thresholdDays,
  onThresholdChange
}) => {
  return (
    <section className="rounded-xl border border-slate-800 bg-slate-900/80 p-5">
      <div className="mb-4 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h3 className="text-base font-semibold text-white">Dead-Stock & Slow Movers</h3>
          <p className="text-xs text-slate-400">
            SKUs with no recorded sales for at least {thresholdDays} days before latest transaction
          </p>
        </div>
        <label className="flex items-center gap-2 text-xs text-slate-300">
          <span>Threshold:</span>
          <select
            value={thresholdDays}
            onChange={(e) => onThresholdChange(Number(e.target.value))}
            className="rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs text-white"
          >
            <option value={14}>14+ days</option>
            <option value={30}>30+ days</option>
            <option value={45}>45+ days</option>
            <option value={60}>60+ days</option>
          </select>
        </label>
      </div>

      {items.length === 0 ? (
        <div className="rounded-lg border border-slate-800/80 bg-slate-950/50 py-10 text-center text-sm text-slate-400">
          No dead-stock SKUs detected at the {thresholdDays}-day threshold.
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="py-2.5 pr-3">SKU</th>
                <th className="py-2.5 pr-3">Product</th>
                <th className="py-2.5 pr-3">Category</th>
                <th className="py-2.5 pr-3">Last Sale</th>
                <th className="py-2.5 pr-3">Idle Days</th>
                <th className="py-2.5 text-right">Hist. Revenue</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70 text-slate-200">
              {items.map((item) => (
                <tr key={item.sku} className="hover:bg-slate-800/30">
                  <td className="py-2.5 pr-3 font-mono text-amber-300">{item.sku}</td>
                  <td className="py-2.5 pr-3 font-medium">{item.product_name}</td>
                  <td className="py-2.5 pr-3 text-slate-400">{item.category}</td>
                  <td className="py-2.5 pr-3">{item.last_sale_date}</td>
                  <td className="py-2.5 pr-3">
                    <span className="rounded-full bg-amber-500/15 px-2 py-0.5 font-semibold text-amber-300">
                      {item.days_since_last_sale}d
                    </span>
                  </td>
                  <td className="py-2.5 text-right font-medium">
                    ${item.historical_revenue.toLocaleString(undefined, { minimumFractionDigits: 2 })}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
};