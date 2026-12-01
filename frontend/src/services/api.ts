import axios from "axios";
import type {
  DashboardAnalyticsResponse,
  ExecutiveSummaryResponse,
  ForecastResponse,
  Tenant,
  UploadResponse
} from "../types/shoppulse";

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8010";

const client = axios.create({
  baseURL: API_BASE
});

function withTenant(tenantId: number) {
  return {
    headers: {
      "X-Tenant-ID": String(tenantId)
    }
  };
}

export async function fetchTenants(): Promise<Tenant[]> {
  const res = await client.get<Tenant[]>("/api/tenants/");
  return res.data;
}

export async function createTenant(name: string, slug: string): Promise<Tenant> {
  const res = await client.post<Tenant>("/api/tenants/", { name, slug });
  return res.data;
}

export async function loadDemoData(tenantId: number): Promise<UploadResponse> {
  const res = await client.post<UploadResponse>("/api/ingestion/demo", null, withTenant(tenantId));
  return res.data;
}

export async function uploadPosFile(
  file: File,
  tenantId: number,
  replaceExisting = true
): Promise<UploadResponse> {
  const form = new FormData();
  form.append("file", file);
  const res = await client.post<UploadResponse>(
    `/api/ingestion/upload?replace_existing=${replaceExisting}`,
    form,
    {
      headers: {
        "X-Tenant-ID": String(tenantId),
        "Content-Type": "multipart/form-data"
      }
    }
  );
  return res.data;
}

export async function fetchDashboardAnalytics(
  tenantId: number,
  deadStockDays?: number,
  category?: string
): Promise<DashboardAnalyticsResponse> {
  const params = new URLSearchParams();
  if (deadStockDays) params.set("dead_stock_days", String(deadStockDays));
  if (category && category !== "all") params.set("category", category);
  const query = params.toString() ? `?${params.toString()}` : "";
  const res = await client.get<DashboardAnalyticsResponse>(
    `/api/analytics/dashboard${query}`,
    withTenant(tenantId)
  );
  return res.data;
}

export async function fetchForecast(
  tenantId: number,
  horizonDays: 30 | 90
): Promise<ForecastResponse> {
  const res = await client.get<ForecastResponse>(
    `/api/forecast/?horizon_days=${horizonDays}`,
    withTenant(tenantId)
  );
  return res.data;
}

export async function fetchExecutiveSummary(
  tenantId: number,
  horizonDays: 30 | 90
): Promise<ExecutiveSummaryResponse> {
  const res = await client.get<ExecutiveSummaryResponse>(
    `/api/reports/summary?horizon_days=${horizonDays}`,
    withTenant(tenantId)
  );
  return res.data;
}

export async function downloadPdfReport(tenantId: number, horizonDays: 30 | 90): Promise<Blob> {
  const res = await client.get(`/api/reports/export.pdf?horizon_days=${horizonDays}`, {
    headers: { "X-Tenant-ID": String(tenantId) },
    responseType: "blob"
  });
  return res.data as Blob;
}