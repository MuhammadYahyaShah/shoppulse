from app.services.pos_cleaner import parse_and_clean_pos_file


def test_clean_csv_with_currency_and_skips_invalid_rows():
    csv_data = (
        "Date,Item Code,Item,Dept,Qty,Price,Total\n"
        "2026-10-01,SKU-1,Espresso Beans,Coffee,2,$12.50,\n"
        "2026-10-02,SKU-2,Refunded Cup,Coffee,-1,$5.00,-$5.00\n"
        "bad-date,SKU-3,Mystery Item,Misc,1,$10.00,$10.00\n"
    ).encode("utf-8")

    res = parse_and_clean_pos_file(csv_data, "pos_export.csv")
    assert res.rows_total == 3
    assert res.rows_valid == 1
    assert res.rows_skipped == 2
    assert float(res.dataframe.iloc[0]["total_amount"]) == 25.0