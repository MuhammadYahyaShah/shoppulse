from dataclasses import dataclass
from io import BytesIO
import re
import numpy as np
import pandas as pd

from app.schemas.ingestion import ValidationIssue

COLUMN_ALIASES: dict[str, list[str]] = {
    "order_date": ["order_date", "date", "txn_date", "transaction_date", "sale_date", "invoice_date", "timestamp"],
    "sku": ["sku", "item_code", "product_id", "item_id", "barcode", "code"],
    "product_name": ["product_name", "item_name", "product", "item", "description", "title"],
    "category": ["category", "dept", "department", "group", "product_category", "type"],
    "quantity": ["quantity", "qty", "units", "units_sold", "count"],
    "unit_price": ["unit_price", "price", "selling_price", "rate", "item_price"],
    "total_amount": ["total_amount", "total", "amount", "revenue", "net_sales", "line_total", "sales"],
}


@dataclass
class CleanedPOSResult:
    dataframe: pd.DataFrame
    rows_total: int
    rows_valid: int
    rows_skipped: int
    detected_columns: dict[str, str]
    warnings: list[ValidationIssue]


def _normalize_header(col: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(col).strip().lower()).strip("_")


def _clean_numeric(series: pd.Series) -> pd.Series:
    cleaned = (
        series.astype(str)
        .str.replace(r"[$€£¥PKR,\s]", "", regex=True)
        .str.replace(r"^\((.+)\)$", r"-\1", regex=True)
        .replace({"": np.nan, "nan": np.nan, "None": np.nan, "null": np.nan})
    )
    return pd.to_numeric(cleaned, errors="coerce")


def parse_and_clean_pos_file(file_bytes: bytes, filename: str) -> CleanedPOSResult:
    lower_name = filename.lower()
    if lower_name.endswith(".xlsx"):
        raw_df = pd.read_excel(BytesIO(file_bytes), engine="openpyxl")
    elif lower_name.endswith(".xls"):
        raw_df = pd.read_excel(BytesIO(file_bytes), engine="xlrd")
    elif lower_name.endswith(".csv"):
        raw_df = pd.read_csv(BytesIO(file_bytes))
    else:
        raise ValueError("Unsupported file format. Please upload a .csv, .xlsx, or .xls POS export.")

    rows_total = len(raw_df)
    if rows_total == 0:
        raise ValueError("Uploaded POS file is empty.")

    norm_to_orig = {_normalize_header(c): c for c in raw_df.columns}
    detected: dict[str, str] = {}

    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in norm_to_orig:
                detected[canonical] = norm_to_orig[alias]
                break

    required_min = {"order_date", "quantity"}
    missing = required_min - set(detected.keys())
    if missing:
        raise ValueError(f"Missing required POS columns: {', '.join(sorted(missing))}")
    if "unit_price" not in detected and "total_amount" not in detected:
        raise ValueError("POS file must contain either a 'unit_price' or 'total_amount' column.")

    df = pd.DataFrame()
    df["order_date"] = pd.to_datetime(raw_df[detected["order_date"]], errors="coerce").dt.date
    df["quantity"] = _clean_numeric(raw_df[detected["quantity"]])

    if "unit_price" in detected:
        df["unit_price"] = _clean_numeric(raw_df[detected["unit_price"]])
    else:
        df["unit_price"] = np.nan

    if "total_amount" in detected:
        df["total_amount"] = _clean_numeric(raw_df[detected["total_amount"]])
    else:
        df["total_amount"] = np.nan

    df["product_name"] = (
        raw_df[detected["product_name"]].fillna("").astype(str).str.strip()
        if "product_name" in detected
        else "Unnamed Item"
    )
    df["sku"] = (
        raw_df[detected["sku"]].fillna("").astype(str).str.strip()
        if "sku" in detected
        else ""
    )
    df["category"] = (
        raw_df[detected["category"]].fillna("Uncategorized").astype(str).str.strip()
        if "category" in detected
        else "Uncategorized"
    )
    df.loc[df["category"] == "", "category"] = "Uncategorized"
    df.loc[df["product_name"] == "", "product_name"] = "Unnamed Item"
    missing_sku_mask = df["sku"] == ""
    df.loc[missing_sku_mask, "sku"] = (
        df.loc[missing_sku_mask, "product_name"]
        .str.upper()
        .str.replace(r"[^A-Z0-9]+", "-", regex=True)
        .str.slice(0, 24)
    )

    need_total = df["total_amount"].isna() & df["unit_price"].notna() & df["quantity"].notna()
    df.loc[need_total, "total_amount"] = df.loc[need_total, "quantity"] * df.loc[need_total, "unit_price"]

    need_price = (
        df["unit_price"].isna()
        & df["total_amount"].notna()
        & df["quantity"].notna()
        & (df["quantity"] != 0)
    )
    df.loc[need_price, "unit_price"] = df.loc[need_price, "total_amount"] / df.loc[need_price, "quantity"]

    warnings: list[ValidationIssue] = []
    valid_mask = pd.Series(True, index=df.index)

    for idx, row in df.iterrows():
        row_num = int(idx) + 2
        if pd.isna(row["order_date"]):
            valid_mask.loc[idx] = False
            warnings.append(ValidationIssue(row_number=row_num, reason="Invalid or missing order_date"))
        elif pd.isna(row["quantity"]) or row["quantity"] <= 0:
            valid_mask.loc[idx] = False
            warnings.append(ValidationIssue(row_number=row_num, reason="Quantity must be > 0 (refund/zero skipped)"))
        elif pd.isna(row["total_amount"]) or row["total_amount"] < 0:
            valid_mask.loc[idx] = False
            warnings.append(ValidationIssue(row_number=row_num, reason="Invalid or negative total_amount"))

    clean_df = df.loc[valid_mask].copy()
    clean_df["unit_price"] = clean_df["unit_price"].fillna(0.0).round(2)
    clean_df["total_amount"] = clean_df["total_amount"].round(2)
    clean_df["quantity"] = clean_df["quantity"].round(2)

    rows_valid = len(clean_df)
    rows_skipped = rows_total - rows_valid

    return CleanedPOSResult(
        dataframe=clean_df,
        rows_total=rows_total,
        rows_valid=rows_valid,
        rows_skipped=rows_skipped,
        detected_columns=detected,
        warnings=warnings[:50],
    )