import React, { useCallback, useEffect, useState } from "react";
import { Store } from "lucide-react";
import { DeadStockTable } from "./components/DeadStockTable";
import { ExecutiveSummary } from "./components/ExecutiveSummary";
import { ForecastChart } from "./components/ForecastChart";
import { KpiRow } from "./components/KpiRow";
import { RevenueTrendChart } from "./components/RevenueTrendChart";
import { SeasonalityChart } from "./components/SeasonalityChart";
import { TopProductsCard } from "./components/TopProductsCard";
import { UploadDropzone } from "./components/UploadDropzone";
import {
  createTenant,
  downloadPdfReport,
  fetchDashboardAnalytics,
  fetchExecutiveSummary,
  fetchForecast,
  fetchTenants,
  loadDemoData,
  uploadPosFile
} from "./services/api";
import type {
  DashboardAnalyticsResponse,
  ExecutiveSummaryResponse,
  ForecastResponse,
  Tenant,
  UploadResponse
} from "./types/shoppulse";

const EMPTY_ANALYTICS: DashboardAnalyticsResponse = {
  kpis: {
    total_revenue: 0,
    total_units: 0,
    transaction_count: 0,
    avg_order_value: 0,
    active_skus: 0,
    dead_stock_count: 0,
    date_start: null,
    date_end: null
  },
  revenue_trend: [],
  top_products: [],
  seasonality: [],
  dead_stock: []
};

export default function App() {
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [activeTenantId, setActiveTenantId] = useState<number>(1);
  const [newStoreName, setNewStoreName] = useState("");
  const [horizonDays, setHorizonDays] = useState<30 | 90>(30);
  const [deadStockDays, setDeadStockDays] = useState<number>(45);

  const [analytics, setAnalytics] = useState<DashboardAnalyticsResponse>(EMPTY_ANALYTICS);
  const [forecast, setForecast] = useState<ForecastResponse | null>(null);
  const [summary, setSummary] = useState<ExecutiveSummaryResponse | null>(null);
  const [lastUpload, setLastUpload] = useState<UploadResponse | null>(null);

  const [loading, setLoading] = useState<boolean>(false);
  const [downloadingPdf, setDownloadingPdf] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const refreshWorkspace = useCallback(
    async (tenantId: number, horizon: 30 | 90, deadDays: number) => {
      setLoading(true);
      setErrorMsg(null);
      try {
        const [dash, fc, ai] = await Promise.all([
          fetchDashboardAnalytics(tenantId, deadDays),
          fetchForecast(tenantId, horizon),
          fetchExecutiveSummary(tenantId, horizon)
        ]);
        setAnalytics(dash);
        setForecast(fc);
        setSummary(ai);
      } catch (err: unknown) {
        const message = err instanceof Error ? err.message : "Failed to load workspace analytics.";
        setErrorMsg(message);
      } finally {
        setLoading(false);
      }
    },
    []
  );

  useEffect(() => {
    (async () => {
      try {
        const list = await fetchTenants();
        setTenants(list);
        const firstId = list[0]?.id ?? 1;
        setActiveTenantId(firstId);
        await refreshWorkspace(firstId, horizonDays, deadStockDays);
      } catch {
        await refreshWorkspace(1, horizonDays, deadStockDays);
      }
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!activeTenantId) return;
    refreshWorkspace(activeTenantId, horizonDays, deadStockDays);
  }, [activeTenantId, horizonDays, deadStockDays, refreshWorkspace]);

  const handleCreateStore = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newStoreName.trim()) return;
    const slug = `${newStoreName
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "")}-${Date.now().toString().slice(-4)}`;
    try {
      const created = await createTenant(newStoreName.trim(), slug);
      setTenants((prev) => [...prev, created]);
      setActiveTenantId(created.id);
      setNewStoreName("");
    } catch (err: unknown) {
      setErrorMsg(err instanceof Error ? err.message : "Could not create store workspace.");
    }
  };

  const handleUploadFile = async (file: File) => {
    setLoading(true);
    setErrorMsg(null);
    try {
      const res = await uploadPosFile(file, activeTenantId, true);
      setLastUpload(res);
      await refreshWorkspace(activeTenantId, horizonDays, deadStockDays);
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } } };
      setErrorMsg(
        axiosErr?.response?.data?.detail ||
          (err instanceof Error ? err.message : "POS file upload failed.")
      );
      setLoading(false);
    }
  };

  const handleLoadDemo = async () => {
    setLoading(true);
    setErrorMsg(null);
    try {
      const res = await loadDemoData(activeTenantId);
      setLastUpload(res);
      await refreshWorkspace(activeTenantId, horizonDays, deadStockDays);
    } catch (err: unknown) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to load demo dataset.");
      setLoading(false);
    }
  };

  const handleDownloadPdf = async () => {
    setDownloadingPdf(true);
    try {
      const blob = await downloadPdfReport(activeTenantId, horizonDays);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `shoppulse-report-${activeTenantId}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err: unknown) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to export PDF.");
    } finally {
      setDownloadingPdf(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800/90 bg-slate-900/60 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-4 py-4 sm:px-6 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-500/15 text-emerald-400 ring-1 ring-emerald-500/30">
              <Store className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-lg font-bold tracking-tight text-white">ShopPulse</h1>
              <p className="text-xs text-slate-400">
                POS Analytics, Dead-Stock Detection & Category Demand Forecasting
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            {tenants.length > 0 && (
              <select
                value={activeTenantId}
                onChange={(e) => setActiveTenantId(Number(e.target.value))}
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-white"
              >
                {tenants.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.name}
                  </option>
                ))}
              </select>
            )}

            <form onSubmit={handleCreateStore} className="flex items-center gap-2">
              <input
                type="text"
                placeholder="New store name..."
                value={newStoreName}
                onChange={(e) => setNewStoreName(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-white placeholder-slate-500"
              />
              <button
                type="submit"
                className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-100 transition hover:bg-slate-700"
              >
                Add Store
              </button>
            </form>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6">
        {errorMsg && (
          <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-xs text-rose-200">
            {errorMsg}
          </div>
        )}

        <UploadDropzone
          loading={loading}
          lastUpload={lastUpload}
          onUploadFile={handleUploadFile}
          onLoadDemo={handleLoadDemo}
        />

        <KpiRow kpis={analytics.kpis} />

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <RevenueTrendChart data={analytics.revenue_trend} />
          <TopProductsCard items={analytics.top_products} />
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <SeasonalityChart data={analytics.seasonality} />
          <ForecastChart
            forecast={forecast}
            horizonDays={horizonDays}
            onHorizonChange={setHorizonDays}
          />
        </div>

        <DeadStockTable
          items={analytics.dead_stock}
          thresholdDays={deadStockDays}
          onThresholdChange={setDeadStockDays}
        />

        <ExecutiveSummary
          summary={summary}
          onDownloadPdf={handleDownloadPdf}
          downloadingPdf={downloadingPdf}
        />
      </main>
    </div>
  );
}