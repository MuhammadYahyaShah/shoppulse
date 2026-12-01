export interface Tenant {
  id: number;
  name: string;
  slug: string;
}

export interface ValidationIssue {
  row_number: number;
  reason: string;
}

export interface UploadResponse {
  batch_id: number;
  tenant_id: number;
  filename: string;
  rows_total: number;
  rows_valid: number;
  rows_skipped: number;
  detected_columns: Record<string, string>;
  warnings: ValidationIssue[];
  uploaded_at: string;
}

export interface KpiSummary {
  total_revenue: number;
  total_units: number;
  transaction_count: number;
  avg_order_value: number;
  active_skus: number;
  dead_stock_count: number;
  date_start: string | null;
  date_end: string | null;
}

export interface TrendPoint {
  period: string;
  revenue: number;
  units: number;
}

export interface TopProductItem {
  sku: string;
  product_name: string;
  category: string;
  revenue: number;
  units_sold: number;
  share_pct: number;
}

export interface SeasonalityItem {
  month_num: number;
  month_name: string;
  avg_revenue: number;
  seasonality_index: number;
}

export interface DeadStockItem {
  sku: string;
  product_name: string;
  category: string;
  last_sale_date: string;
  days_since_last_sale: number;
  total_units_sold: number;
  historical_revenue: number;
}

export interface DashboardAnalyticsResponse {
  kpis: KpiSummary;
  revenue_trend: TrendPoint[];
  top_products: TopProductItem[];
  seasonality: SeasonalityItem[];
  dead_stock: DeadStockItem[];
}

export interface ForecastPoint {
  date: string;
  predicted_revenue: number;
  lower_bound: number;
  upper_bound: number;
}

export interface CategoryForecast {
  category: string;
  historical_daily_avg: number;
  forecast_total: number;
  lower_total: number;
  upper_total: number;
  growth_pct: number;
  series: ForecastPoint[];
}

export interface ForecastResponse {
  horizon_days: number;
  categories: CategoryForecast[];
}

export interface ExecutiveSummaryResponse {
  tenant_name: string;
  period_label: string;
  what_happened: string[];
  what_to_do: string[];
  narrative: string;
  generated_by: string;
}