import React from "react";
import type { TopProductItem } from "../types/shoppulse";

interface Props {
  items: TopProductItem[];
}

export const TopProductsCard: React.FC<Props> = ({ items }) => {
  return (
    <section className="rounded-xl border border-slate-800 bg-slate-900/80 p-5">
      <div className="mb-4">
        <h3 className="text-base font-semibold text-white">Top Performing Products</h3>
        <p className="text-xs text-slate-400">Ranked by total revenue contribution</p>
      </div>

      {items.length === 0 ? (
        <div className="flex h-64 items-center justify-center text-sm text-slate-500">
          No product sales recorded yet.
        </div>
      ) : (
        <div className="space-y-3">
          {items.slice(0, 6).map((item, idx) => (
            <div key={item.sku} className="space-y-1">
              <div className="flex items-center justify-between text-xs">
                <span className="font-medium text-slate-200">
                  <span className="mr-2 text-slate-500">#{idx + 1}</span>
                  {item.product_name}{" "}
                  <span className="text-slate-500">({item.category})</span>
                </span>
                <span className="font-semibold text-emerald-400">
                  ${item.revenue.toLocaleString(undefined, { minimumFractionDigits: 2 })} ({item.share_pct}%)
                </span>
              </div>
              <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800">
                <div
                  className="h-full rounded-full bg-emerald-500"
                  style={{ width: `${Math.min(100, Math.max(4, item.share_pct))}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
};