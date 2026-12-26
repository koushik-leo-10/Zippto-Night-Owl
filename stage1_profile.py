"""Stage 1: inspect raw files without rewriting any source data.
Run: python stage1_profile.py
Requires pandas. The extracted files live in stage1/original.
"""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parent / "stage1"
RAW = ROOT / "original"
OUT = ROOT / "reports"
OUT.mkdir(parents=True, exist_ok=True)

def table(frame):
    """Small Markdown table, without requiring the optional tabulate package."""
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    rows = [list(frame.columns)] + frame.astype(object).where(frame.notna(), "").values.tolist()
    return "\n".join(["| " + " | ".join(map(cell, rows[0])) + " |",
                      "| " + " | ".join(["---"] * len(rows[0])) + " |"] +
                     ["| " + " | ".join(map(cell, row)) + " |" for row in rows[1:]])

frames = {p.name: pd.read_csv(p) for p in sorted(RAW.glob("*.csv"))}
sheet = json.loads((RAW / "cost_sheet.json").read_text(encoding="utf-8-sig"))
# A JSON object has no intrinsic rows. Represent its properties as one row.
frames["cost_sheet.json"] = pd.json_normalize(sheet)
inventory, dictionary, duplicates, category, numeric, dates = [], [], [], [], [], []
report = ["# Stage 1 raw-data profile", "All statistics below are calculated on the extracted originals. No source values were changed.",
          "JSON is displayed as one record with one column per property. CSV types are Pandas inference."]

meanings = {
    "orders.csv": {"order_id":"Order identifier; refunds may append -R", "customer_id":"Customer identifier",
        "store_id":"Fulfilment store", "rider_id":"Delivery rider", "city":"Raw city label",
        "created_at":"Order placement timestamp", "source_system":"Origin of order record",
        "status":"Order or refund status", "gmv":"Gross merchandise value in INR; refunds are negative",
        "discount":"Discount in INR", "delivery_fee":"Delivery fee in INR", "promo_code":"Promotion identifier",
        "promised_minutes":"Promised delivery duration", "delivered_minutes":"Actual delivery duration",
        "is_test":"Test-record flag"},
    "customers.csv": {"customer_id":"Customer identifier", "city":"Customer city", "signup_date":"Customer signup date"},
    "stores.csv": {"store_id":"Store identifier", "city":"Store city", "night_enabled":"Whether store offers night service"},
    "riders.csv": {"rider_id":"Rider identifier", "city":"Rider city"},
    "experiment_assignment.csv": {"customer_id":"Assigned customer", "experiment_group":"Assigned experiment arm", "assigned_at":"Assignment date"},
    "cost_rider_by_hour.csv": {"hour":"Hour of day for rider cost lookup", "rider_cost_per_order":"Rider cost in INR per order"},
    "cost_sheet.json": {"gross_margin_on_goods":"Gross margin fraction", "packaging_cost_per_order":"Packaging cost in INR per order",
        "night_store_cost_per_store_per_night_inr":"Fixed INR per enabled store-night", "notes":"Cost calculation guidance"}
}
keys = {"orders.csv":"order_id", "customers.csv":"customer_id", "stores.csv":"store_id",
        "riders.csv":"rider_id", "experiment_assignment.csv":"customer_id", "cost_rider_by_hour.csv":"hour"}
date_cols = {"created_at", "signup_date", "assigned_at"}
for name, df in frames.items():
    inventory.append({"file":name, "rows":len(df), "columns":len(df.columns)})
    duplicates.append({"file":name, "full_row_duplicates":int(df.duplicated().sum()),
                       "rows_in_duplicate_sets":int(df.duplicated(keep=False).sum()),
                       "candidate_key":keys.get(name, "—"),
                       "duplicate_key_rows":int(df.duplicated(subset=[keys[name]]).sum()) if name in keys else None,
                       "null_key_rows":int(df[keys[name]].isna().sum()) if name in keys else None})
    report += [f"## {name}", f"{len(df):,} rows × {len(df.columns)} columns", "First five rows", table(df.head())]
    for col in df:
        s = df[col]
        dictionary.append({"file":name, "column":col, "dtype":str(s.dtype),
            "meaning":meanings.get(name, {}).get(col, "Unclassified"),
            "missing":int(s.isna().sum()), "missing_pct":round(s.isna().mean()*100, 4),
            "distinct_nonnull":int(s.nunique())})
        if col in date_cols:
            # UTC parsing below is only for inspecting ranges of explicitly zoned timestamps.
            # Naive timestamps are interpreted as local wall-clock values for inspection.
            parsed = pd.to_datetime(s, errors="coerce", format="ISO8601", utc=True)
            dates.append({"file":name, "column":col, "nonmissing":int(s.notna().sum()),
                "parse_failures":int((s.notna() & parsed.isna()).sum()),
                "min_parsed":str(parsed.min()), "max_parsed":str(parsed.max()),
                "ends_Z":int(s.astype("string").str.endswith("Z", na=False).sum()),
                "note":"UTC parser treats naive values as UTC here; ranges are diagnostic only, not IST conversion"})
        elif pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s):
            stats = s.describe(percentiles=[.01,.25,.5,.75,.99])
            numeric.append({"file":name, "column":col, **stats.to_dict(),
                            "negative":int((s<0).sum()), "zero":int((s==0).sum())})
        elif col not in {"order_id","customer_id","store_id","rider_id","notes"}:
            counts = s.value_counts(dropna=False)
            category.append({"file":name, "column":col, "distinct":int(s.nunique()),
                             "values_and_counts":json.dumps({str(k):int(v) for k,v in counts.items()}, ensure_ascii=False)})

for filename, records in [("inventory",inventory),("data_dictionary",dictionary),("duplicates",duplicates),
                          ("categories",category),("numeric_summary",numeric),("timestamps",dates)]:
    frame = pd.DataFrame(records)
    frame.to_csv(OUT / f"{filename}.csv", index=False, encoding="utf-8-sig")
    report += [f"## {filename.replace('_',' ').title()}", table(frame)]

orders = frames["orders.csv"]
checks = []
def fk(child, parent, key):
    a, b = frames[child][key], frames[parent][key]
    bad = a.notna() & ~a.isin(b.dropna())
    checks.append({"relationship":f"{child}.{key} → {parent}.{key}", "missing_child":int(a.isna().sum()),
                   "unmatched_rows":int(bad.sum()), "unmatched_distinct":int(a[bad].nunique())})
for parent, key in [("customers.csv","customer_id"),("stores.csv","store_id"),("riders.csv","rider_id")]:
    fk("orders.csv", parent, key)
fk("experiment_assignment.csv","customers.csv","customer_id")
refunds = orders[orders["order_id"].astype("string").str.endswith("-R", na=False)]
original_ids = refunds["order_id"].str.removesuffix("-R")
checks.append({"relationship":"refund order_id minus -R → orders.order_id",
               "missing_child":int(original_ids.isna().sum()), "unmatched_rows":int((~original_ids.isin(orders["order_id"])).sum()),
               "unmatched_distinct":int(original_ids[~original_ids.isin(orders["order_id"])].nunique())})
rel = pd.DataFrame(checks)
rel.to_csv(OUT / "relationships.csv", index=False, encoding="utf-8-sig")
report += ["## Reference checks", table(rel)]

# Diagnostic comparisons use temporary series only. No cleaned dataset is produced.
city_aliases = {"bengaluru":"Bengaluru","bangalore":"Bengaluru","blr":"Bengaluru",
                "mumbai":"Mumbai","bombay":"Mumbai","gurugram":"Gurugram","gurgaon":"Gurugram",
                "hyderabad":"Hyderabad","hyd":"Hyderabad"}
raw_city = orders["city"].astype("string")
mapped = raw_city.str.strip().str.lower().map(city_aliases)
store_city = orders["store_id"].map(frames["stores.csv"].drop_duplicates("store_id").set_index("store_id")["city"])
source = orders["source_system"]
z = orders["created_at"].astype("string").str.endswith("Z", na=False)
quality = {
    "raw_rows":len(orders), "full_row_duplicates":int(orders.duplicated().sum()),
    "test_rows":int(orders["is_test"].eq(True).sum()), "refund_suffix_rows":len(refunds),
    "negative_gmv_rows":int(orders["gmv"].lt(0).sum()),
    "negative_gmv_without_refund_suffix":int((orders["gmv"].lt(0) & ~orders.index.isin(refunds.index)).sum()),
    "utc_Z_rows":int(z.sum()), "legacy_pos_rows":int(source.eq("legacy_pos").sum()),
    "legacy_without_Z":int((source.eq("legacy_pos") & ~z).sum()),
    "nonlegacy_with_Z":int((~source.eq("legacy_pos") & z).sum()),
    "unmapped_nonmissing_city_rows":int((raw_city.notna() & mapped.isna()).sum()),
    "city_differs_from_store_after_diagnostic_mapping":int((mapped.notna() & store_city.notna() & mapped.ne(store_city)).sum()),
    "delivered_missing_actual_minutes":int((orders["status"].eq("DELIVERED") & orders["delivered_minutes"].isna()).sum()),
    "enabled_stores":int(frames["stores.csv"]["night_enabled"].eq(True).sum()),
    "total_stores":len(frames["stores.csv"])
}
pd.Series(quality, name="count").rename_axis("check").to_csv(OUT / "quality_checks.csv", encoding="utf-8-sig")
report += ["## Targeted quality checks", table(pd.DataFrame(quality.items(), columns=["check","count"]))]
report += ["## Files outside the CSV tables",
           "README.md and questions.md are documentation. Read them directly in stage1/original. The JSON cost sheet is profiled above.",
           "The problem overview PDF text is saved in stage1/problem_overview_text.txt. Its example results are not used as raw-data statistics."]
(OUT / "profile.md").write_text("\n\n".join(report), encoding="utf-8")
