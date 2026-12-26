"""Additional read-only diagnostics. No cleaned data is saved."""
from pathlib import Path
from datetime import timezone, timedelta
import pandas as pd

root = Path(__file__).resolve().parent / "stage1"
raw = root / "original"
out = root / "reports"
out.mkdir(exist_ok=True)
o = pd.read_csv(raw / "orders.csv")
c = pd.read_csv(raw / "customers.csv")
s = pd.read_csv(raw / "stores.csv")
e = pd.read_csv(raw / "experiment_assignment.csv")
r = pd.read_csv(raw / "riders.csv")
lines = ["# Additional raw-data diagnostics",
         "These are checks on temporary views. The original files remain unchanged."]
def add(title, value):
    lines.extend(["## " + title, "```text\n" + str(value) + "\n```"])

add("Status by test flag", pd.crosstab(o.status, o.is_test))
add("Status and missing delivery duration", o.groupby("status").delivered_minutes.agg(["size","count"]))
add("GMV by status", o.groupby("status").gmv.agg(["count","min","mean","max"]))
add("Test customer IDs", o.loc[o.is_test, "customer_id"].value_counts(dropna=False))
unique_rows = o.drop_duplicates()
same_id = unique_rows[unique_rows.duplicated("order_id", keep=False)]
add("Repeated order IDs after removing exact copies for diagnosis",
    {"rows":len(same_id), "distinct_ids":same_id.order_id.nunique(),
     "status_counts":same_id.status.value_counts().to_dict()})
add("Examples of non-identical rows sharing an order ID", same_id.head(8).to_string(index=False))
variation = same_id.groupby("order_id").nunique(dropna=False)
add("Columns varying within repeated IDs after exact-copy removal",
    variation.gt(1).sum().sort_values(ascending=False))

# Treat Z timestamps as UTC and all unzoned timestamps as IST for inspection.
ist = timezone(timedelta(hours=5, minutes=30))
is_z = o.created_at.astype("string").str.endswith("Z", na=False)
parsed = pd.to_datetime(o.created_at, format="ISO8601", errors="coerce", utc=True)
utc = parsed - pd.to_timedelta((~is_z).astype(int) * 330, unit="min")
local = utc.dt.tz_convert(ist)
diag = same_id[["order_id", "city"]].copy()
diag["local_time"] = local.loc[diag.index]
aliases = {"bengaluru":"Bengaluru","bangalore":"Bengaluru","blr":"Bengaluru",
           "mumbai":"Mumbai","bombay":"Mumbai","gurugram":"Gurugram","gurgaon":"Gurugram",
           "hyderabad":"Hyderabad","hyd":"Hyderabad"}
diag["city_standard"] = diag.city.str.strip().str.lower().map(aliases)
v = diag.groupby("order_id")[["local_time","city_standard"]].nunique(dropna=False)
add("Repeated IDs after diagnostic time and city alignment",
    {"ids_with_different_IST_times":int(v.local_time.gt(1).sum()),
     "ids_with_different_standard_cities":int(v.city_standard.gt(1).sum())})
launch = pd.Timestamp("2026-09-28", tz=ist)
night = local.dt.hour.lt(4)
add("IST time range and launch boundary (raw rows)",
    {"min":str(local.min()), "max":str(local.max()), "parse_failures":int(local.isna().sum()),
     "since_launch":int(local.ge(launch).sum()), "night_since_launch":int((local.ge(launch)&night).sum())})
enabled = o.store_id.map(s.set_index("store_id").night_enabled)
add("Delivered night rows since launch at non-enabled stores (raw, includes tests and duplicates)",
    int((local.ge(launch)&night&o.status.eq("DELIVERED")&enabled.eq(False)).sum()))
add("Store flags by city", pd.crosstab(s.city, s.night_enabled))
add("Experiment assignments by group", e.experiment_group.value_counts())
add("Assignments without any raw order", int((~e.customer_id.isin(o.customer_id)).sum()))
add("Raw orders without assignment", o.loc[~o.customer_id.isin(e.customer_id), ["is_test","status"]].value_counts())
add("Raw rider and store cities disagree", int(o.store_id.map(s.set_index("store_id").city).ne(
    o.rider_id.map(r.set_index("rider_id").city)).sum()))
refunds = o[o.order_id.str.endswith("-R", na=False)]
base_ids = refunds.order_id.str.removesuffix("-R")
base = unique_rows.drop_duplicates("order_id").set_index("order_id")
add("Refund linkage checks", {
    "refund_rows":len(refunds), "missing_original":int((~base_ids.isin(base.index)).sum()),
    "original_statuses":base_ids.map(base.status).value_counts(dropna=False).to_dict(),
    "customer_mismatch":int(refunds.customer_id.ne(base_ids.map(base.customer_id)).sum()),
    "store_mismatch":int(refunds.store_id.ne(base_ids.map(base.store_id)).sum())})
(out / "additional_checks.md").write_text("\n\n".join(lines), encoding="utf-8")
