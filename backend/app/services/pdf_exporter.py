from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.schemas.analytics import DashboardAnalyticsResponse
from app.schemas.forecast import ForecastResponse
from app.schemas.report import ExecutiveSummaryResponse


def build_executive_pdf(
    analytics: DashboardAnalyticsResponse,
    forecast: ForecastResponse,
    summary: ExecutiveSummaryResponse,
) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=LETTER, title=f"ShopPulse Report - {summary.tenant_name}")
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(f"ShopPulse Retail Intelligence Report — {summary.tenant_name}", styles["Title"]))
    story.append(Paragraph(f"Reporting Window: {summary.period_label}", styles["Normal"]))
    story.append(Spacer(1, 14))

    k = analytics.kpis
    kpi_data = [
        ["Total Revenue", "Transactions", "Avg Order Value", "Active SKUs", "Dead-Stock SKUs"],
        [
            f"${k.total_revenue:,.2f}",
            f"{k.transaction_count:,}",
            f"${k.avg_order_value:,.2f}",
            str(k.active_skus),
            str(k.dead_stock_count),
        ],
    ]
    kpi_table = Table(kpi_data, hAlign="LEFT")
    kpi_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.append(kpi_table)
    story.append(Spacer(1, 16))

    story.append(Paragraph("What Happened", styles["Heading2"]))
    for item in summary.what_happened:
        story.append(Paragraph(f"• {item}", styles["Normal"]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("What To Do Next", styles["Heading2"]))
    for item in summary.what_to_do:
        story.append(Paragraph(f"• {item}", styles["Normal"]))
    story.append(Spacer(1, 16))

    story.append(Paragraph(f"{forecast.horizon_days}-Day Category Forecast", styles["Heading2"]))
    fc_rows = [["Category", "Forecast Revenue", "Confidence Range", "Projected Change"]]
    for c in forecast.categories[:8]:
        fc_rows.append(
            [
                c.category,
                f"${c.forecast_total:,.2f}",
                f"${c.lower_total:,.2f} – ${c.upper_total:,.2f}",
                f"{c.growth_pct:+.1f}%",
            ]
        )
    fc_table = Table(fc_rows, hAlign="LEFT")
    fc_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(fc_table)

    doc.build(story)
    return buffer.getvalue()