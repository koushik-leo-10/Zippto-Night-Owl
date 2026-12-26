"""Reproducible Zippto Stage 2 pipeline. Run from any directory with pandas installed."""
from pathlib import Path
import hashlib
import json
import math
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "stage1" / "original"
OUT = ROOT / "stage2"
PROCESSED = OUT / "processed"
AUDIT = OUT / "audit"
for folder in (PROCESSED, AUDIT):
    folder.mkdir(parents=True, exist_ok=True)
TZ = "Asia/Kolkata"
LAUNCH = pd.Timestamp("2026-09-28 00:00:00", tz=TZ)
ALIASES = {
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
    "mumbai": "Mumbai", "bombay": "Mumbai",
    "gurugram": "Gurugram", "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad", "hyd": "Hyderabad",
}

def hashes():
    return {str(p.relative_to(RAW)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(RAW.rglob("*")) if p.is_file()}

def city_standard(series):
    mapped = series.astype("string").str.strip().str.lower().map(ALIASES)
    if mapped.isna().any():
        raise ValueError(f"Unknown or missing city: {series[mapped.isna()].unique()}")
    return mapped

def classify(ts):
    return pd.Series("Day", index=ts.index).mask(ts.dt.hour.lt(4), "Night")

def parse_order_time(o):
    # The observed formats are strict: legacy_pos has Z, app has no offset.
    legacy = o.source_system.eq("legacy_pos")
    app = o.source_system.eq("app")
    text = o.created_at.astype("string")
    utc_format = text.str.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", na=False)
    local_format = text.str.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", na=False)
    if not ((legacy & utc_format) | (app & local_format)).all():
        raise ValueError("Unexpected source/timestamp format. Review raw rows before proceeding.")
    # Parse each source according to its meaning, then combine in a single timezone.
    utc = pd.to_datetime(text[legacy], format="%Y-%m-%dT%H:%M:%SZ", errors="raise", utc=True).dt.tz_convert(TZ)
    local = pd.to_datetime(text[app], format="%Y-%m-%d %H:%M:%S", errors="raise").dt.tz_localize(
        TZ, ambiguous="raise", nonexistent="raise")
    result = pd.concat([utc, local]).reindex(o.index)
    assert result.notna().all(), "Unparsed timestamps"
    return result

def save_csv(frame, path):
    frame.to_csv(path, index=False, encoding="utf-8", date_format="%Y-%m-%dT%H:%M:%S%z")

def check_key(frame, key):
    assert frame[key].notna().all() and frame[key].is_unique, f"Invalid key {key}"

def check_fk(child, key, parent):
    assert child[key].notna().all() and child[key].isin(parent[key]).all(), f"Unmatched {key}"

def main():
    before_hash = hashes()
    o = pd.read_csv(RAW / "orders.csv")
    customers = pd.read_csv(RAW / "customers.csv")
    stores = pd.read_csv(RAW / "stores.csv")
    riders = pd.read_csv(RAW / "riders.csv")
    assignments = pd.read_csv(RAW / "experiment_assignment.csv")
    hourly = pd.read_csv(RAW / "cost_rider_by_hour.csv")
    costs = json.loads((RAW / "cost_sheet.json").read_text(encoding="utf-8-sig"))
    assert pd.api.types.is_bool_dtype(o.is_test) and o.is_test.notna().all()
    for col in ["gmv", "discount", "delivery_fee", "promised_minutes", "delivered_minutes"]:
        o[col] = pd.to_numeric(o[col], errors="raise")
        assert o[col].dropna().map(math.isfinite).all(), f"Non-finite {col}"
    for col in ["promised_minutes", "delivered_minutes"]:
        assert o[col].dropna().mod(1).eq(0).all(), f"Non-integer {col}"
        o[col] = o[col].astype("Int64")
    raw_columns = list(o.columns)
    o["_raw_line"] = o.index + 2  # CSV line number including header
    exact = o.duplicated(subset=raw_columns)
    o["created_at_ist"] = parse_order_time(o)
    o["_city_clean"] = city_standard(o.city)
    o["_period"] = classify(o.created_at_ist)
    o["_reason"] = ""
    o.loc[exact, "_reason"] = "exact_duplicate"
    active = o.loc[~exact].copy()

    # A repeated ID is safe to collapse only when all business fields agree
    # after normalizing city and timestamp. Source is provenance, not a value to average.
    compare = [c for c in raw_columns if c not in {"city", "created_at", "source_system"}]
    compare += ["_city_clean", "created_at_ist"]
    repeated = active[active.duplicated("order_id", keep=False)]
    conflicts = repeated.groupby("order_id")[compare].nunique(dropna=False).gt(1).any(axis=1)
    if conflicts.any():
        raise ValueError(f"Conflicting order IDs require review: {list(conflicts[conflicts].index[:10])}")
    active["_priority"] = active.source_system.map({"app": 0, "legacy_pos": 1})
    ranked = active.sort_values(["_priority", "_raw_line"], kind="stable")
    logical_drop = ranked.index[ranked.duplicated("order_id", keep="first")]
    o.loc[logical_drop, "_reason"] = "equivalent_order_id"
    keep = o.loc[o._reason.eq("")].copy()
    keep.loc[keep.is_test, "_reason"] = "test"
    o.loc[keep.index[keep.is_test], "_reason"] = "test"
    real = keep.loc[~keep.is_test].copy()
    assert real.status.isin(["DELIVERED", "CANCELLED", "REFUNDED"]).all()
    o.loc[real.index[real.status.eq("CANCELLED")], "_reason"] = "cancelled"
    delivered = real.loc[real.status.eq("DELIVERED")].copy()
    refunds = real.loc[real.status.eq("REFUNDED")].copy()
    o.loc[delivered.index, "_reason"] = "delivered"
    o.loc[refunds.index, "_reason"] = "refund"
    assert o._reason.ne("").all()

    # Validate dimension keys and parse dates without inventing values.
    for frame, key in [(customers,"customer_id"),(stores,"store_id"),(riders,"rider_id"),
                       (assignments,"customer_id"),(hourly,"hour"),(delivered,"order_id"),(refunds,"order_id")]:
        check_key(frame, key)
    for frame in (customers, stores, riders):
        frame["city"] = city_standard(frame.city)
    customers["signup_date"] = pd.to_datetime(customers.signup_date, format="%Y-%m-%d", errors="raise")
    assignments["assigned_at"] = pd.to_datetime(assignments.assigned_at, format="%Y-%m-%d", errors="raise")
    assert customers.signup_date.notna().all() and assignments.assigned_at.notna().all()
    assert pd.api.types.is_bool_dtype(stores.night_enabled)
    assert set(hourly.hour) == set(range(24))
    check_fk(assignments, "customer_id", customers)
    for frame in (delivered, refunds):
        for key, dim in [("customer_id",customers),("store_id",stores),("rider_id",riders)]:
            check_fk(frame, key, dim)
        assert frame._city_clean.eq(frame.store_id.map(stores.set_index("store_id").city)).all()
    assert delivered.gmv.gt(0).all() and refunds.gmv.lt(0).all()
    assert delivered[["gmv","discount","delivery_fee","promised_minutes","delivered_minutes"]].notna().all().all()
    assert delivered.discount.ge(0).all() and delivered.discount.le(delivered.gmv).all()
    assert delivered.delivery_fee.ge(0).all() and delivered.delivered_minutes.gt(0).all()
    assert delivered.promised_minutes.gt(0).all()
    assert refunds.order_id.str.endswith("-R").all()
    refunds["original_order_id"] = refunds.order_id.str.removesuffix("-R")
    original = delivered.set_index("order_id")
    assert refunds.original_order_id.isin(original.index).all(), "Refund without delivered original"
    for col in ["customer_id", "store_id"]:
        assert refunds[col].eq(refunds.original_order_id.map(original[col])).all()
    refunds["original_order_created_at_ist"] = refunds.original_order_id.map(original.created_at_ist)
    refunds["original_order_period"] = refunds.original_order_id.map(original._period)
    refunds["original_order_since_launch"] = refunds.original_order_created_at_ist.ge(LAUNCH)
    refunds["original_order_city"] = refunds.original_order_id.map(original._city_clean)

    def order_output(frame):
        result = frame[["order_id","customer_id","store_id","rider_id","_city_clean","created_at_ist",
                        "source_system","status","gmv","discount","delivery_fee","promo_code",
                        "promised_minutes","delivered_minutes","_period"]].copy()
        result = result.rename(columns={"_city_clean":"city", "_period":"order_period"})
        result["is_since_launch"] = result.created_at_ist.ge(LAUNCH)
        return result

    clean_orders = order_output(delivered)
    clean_refunds = order_output(refunds)
    for col in ["original_order_id","original_order_created_at_ist","original_order_period",
                "original_order_since_launch","original_order_city"]:
        clean_refunds[col] = refunds[col]
    # Boundary tests include exact midnight and exact 04:00.
    boundary = pd.Series(pd.to_datetime(["2026-09-27 23:59:59","2026-09-28 00:00:00",
                                        "2026-09-28 03:59:59","2026-09-28 04:00:00"]).tz_localize(TZ))
    assert classify(boundary).tolist() == ["Day","Night","Night","Day"]
    assert boundary.ge(LAUNCH).tolist() == [False, True, True, True]
    assert clean_orders.order_id.is_unique and clean_orders.status.eq("DELIVERED").all()
    assert clean_refunds.status.eq("REFUNDED").all()
    assert not set(clean_orders.order_id) & set(clean_refunds.order_id)
    assert clean_orders.created_at_ist.dt.tz is not None
    assert clean_orders.order_period.eq("Night").eq(clean_orders.created_at_ist.dt.hour.lt(4)).all()
    assert not (clean_orders.is_since_launch & clean_orders.order_period.eq("Night") &
                ~clean_orders.store_id.map(stores.set_index("store_id").night_enabled)).any()

    # Export mapping includes the actual spellings, including whitespace and case.
    mapping = pd.DataFrame({"raw_city": sorted(set(o.city) | set(customers.city) |
                           set(stores.city) | set(riders.city))})
    mapping["standard_city"] = city_standard(mapping.raw_city)
    save_csv(mapping, PROCESSED / "city_mapping.csv")
    save_csv(clean_orders, PROCESSED / "orders.csv")
    save_csv(clean_refunds, PROCESSED / "refunds.csv")
    for name, frame in [("customers",customers),("stores",stores),("riders",riders),
                        ("experiment_assignment",assignments),("cost_rider_by_hour",hourly)]:
        frame.to_csv(PROCESSED / f"{name}.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
    (PROCESSED / "cost_sheet.json").write_text(json.dumps(costs, indent=2, ensure_ascii=False), encoding="utf-8")

    ledger = o[["_raw_line","order_id","source_system","_reason"]].rename(
        columns={"_raw_line":"raw_csv_line","_reason":"disposition"})
    save_csv(ledger, AUDIT / "row_disposition.csv")
    dup_audit = o.loc[exact | o.index.isin(logical_drop) | o.order_id.isin(repeated.order_id),
                      ["_raw_line","order_id","city","created_at","source_system","_city_clean","created_at_ist","_reason"]]
    save_csv(dup_audit, AUDIT / "duplicate_review.csv")
    flow = []
    n = len(o)
    for reason in ["exact_duplicate","equivalent_order_id","test","cancelled"]:
        removed = int(o._reason.eq(reason).sum())
        flow.append({"step":reason, "before":n, "removed_or_routed":removed, "after":n-removed})
        n -= removed
    flow.append({"step":"split_refunds_to_separate_table", "before":n,
                 "removed_or_routed":len(refunds), "after":len(delivered)})
    assert n == len(delivered) + len(refunds)
    save_csv(pd.DataFrame(flow), AUDIT / "row_flow.csv")

    raw_utc = o.source_system.eq("legacy_pos")
    changed_city = o.city.ne(o._city_clean)
    raw_missing_promo = int(o.promo_code.isna().sum())
    raw_missing_minutes = int(o.delivered_minutes.isna().sum())
    issues = [
        ["Exact duplicate rows",int(exact.sum()),"Keep first identical row",int(exact.sum()),0],
        ["Equivalent repeated IDs after exact removal",len(logical_drop),"Verify normalized fields; prefer app then earliest raw line",len(logical_drop),0],
        ["Conflicting IDs after alignment",int(conflicts.sum()),"Stop for review if business fields differ",int(conflicts.sum()),0],
        ["Nonstandard city labels",int(changed_city.sum()),"Trim, case-fold and map to canonical city",int(changed_city.sum()),0],
        ["UTC timestamps",int(raw_utc.sum()),"Convert legacy_pos UTC to Asia/Kolkata; localize app IST",int(raw_utc.sum()),0],
        ["Invalid timestamps",int(o.created_at_ist.isna().sum()),"Strict source-specific parsing",int(o.created_at_ist.isna().sum()),0],
        ["Test rows",int(o.is_test.sum()),"Exclude after deduplication",int(o.is_test.sum()),0],
        ["Cancelled rows",int(o.status.eq("CANCELLED").sum()),"Exclude from delivered and refund outputs",int(o.status.eq("CANCELLED").sum()),0],
        ["Refund rows",int(o.status.eq("REFUNDED").sum()),"Route to refunds; link to delivered original",int(o.status.eq("REFUNDED").sum()),len(refunds)],
        ["Missing promo codes",raw_missing_promo,"Retain null as no recorded promotion",raw_missing_promo,int(clean_orders.promo_code.isna().sum())],
        ["Missing delivery minutes",raw_missing_minutes,"Exclude non-delivered events; retain measured durations",raw_missing_minutes,int(clean_orders.delivered_minutes.isna().sum())],
        ["Unmatched customer IDs",int((~o.customer_id.isin(customers.customer_id)).sum()),"Exclude test customer; validate remaining references",int((~o.customer_id.isin(customers.customer_id)).sum()),int((~clean_orders.customer_id.isin(customers.customer_id)).sum())],
    ]
    quality = pd.DataFrame(issues, columns=["Issue","Rows affected","Cleaning method","Before","After"])
    save_csv(quality, AUDIT / "data_quality.csv")
    quality_lines = [
        "# Data quality report",
        "Counts can overlap. Before and After refer to the named issue, except refunds and missing promo codes, which show retained rows in their respective outputs.",
        "| Issue | Rows affected | Cleaning method | Before | After |",
        "| --- | ---: | --- | ---: | ---: |",
    ]
    quality_lines.extend(f"| {r['Issue']} | {r['Rows affected']:,} | {r['Cleaning method']} | {r['Before']:,} | {r['After']:,} |"
                         for _, r in quality.iterrows())
    (AUDIT / "data_quality.md").write_text("\n".join(quality_lines), encoding="utf-8")
    after_hash = hashes()
    assert before_hash == after_hash, "Raw files changed"
    checks = {
        "raw_files_unchanged_sha256":before_hash == after_hash,
        "all_raw_rows_accounted_for":len(ledger) == len(o),
        "delivered_unique":bool(clean_orders.order_id.is_unique),
        "refunds_unique":bool(clean_refunds.order_id.is_unique),
        "refunds_linked_to_delivered":bool(clean_refunds.original_order_id.isin(clean_orders.order_id).all()),
        "dimension_keys_unique":True,
        "foreign_keys_valid":True,
        "city_matches_store":True,
        "timestamp_parse_failures":int(clean_orders.created_at_ist.isna().sum()),
        "boundary_tests_passed":True,
        "night_orders_at_disabled_stores_since_launch":0,
        "raw_rows":len(o), "delivered_orders":len(clean_orders), "refund_rows":len(clean_refunds),
        "cancelled_excluded":int(o._reason.eq("cancelled").sum()),
        "test_excluded":int(o._reason.eq("test").sum()),
        "exact_duplicates_excluded":int(exact.sum()), "equivalent_ids_excluded":len(logical_drop),
        "raw_source_counts":o.source_system.value_counts().to_dict(),
        "delivered_period_counts":clean_orders.order_period.value_counts().to_dict(),
        "refunds_before_original":int(refunds.created_at_ist.lt(refunds.original_order_created_at_ist).sum()),
        "refund_amount_exceeds_original":int((-refunds.gmv).gt(refunds.original_order_id.map(original.gmv)).sum()),
        "raw_sha256":before_hash,
    }
    assert checks["refunds_before_original"] == 0
    assert checks["refund_amount_exceeds_original"] == 0
    (AUDIT / "validation.json").write_text(json.dumps(checks, indent=2, default=str), encoding="utf-8")
    # Reopen the actual exports to catch serialization or column-loss problems.
    disk_orders = pd.read_csv(PROCESSED / "orders.csv")
    disk_refunds = pd.read_csv(PROCESSED / "refunds.csv")
    assert len(disk_orders) == len(clean_orders) and disk_orders.order_id.is_unique
    assert len(disk_refunds) == len(clean_refunds) and disk_refunds.order_id.is_unique
    disk_ts = pd.to_datetime(disk_orders.created_at_ist, utc=True, errors="raise").dt.tz_convert(TZ)
    assert classify(disk_ts).eq(disk_orders.order_period).all()
    assert disk_ts.ge(LAUNCH).eq(disk_orders.is_since_launch).all()
    assert disk_refunds.original_order_id.isin(disk_orders.order_id).all()
    disk_original_ts = pd.to_datetime(disk_refunds.original_order_created_at_ist, utc=True, errors="raise").dt.tz_convert(TZ)
    assert classify(disk_original_ts).eq(disk_refunds.original_order_period).all()
    assert disk_original_ts.ge(LAUNCH).eq(disk_refunds.original_order_since_launch).all()
    assert math.isclose(disk_orders.gmv.sum(), clean_orders.gmv.sum(), abs_tol=0.01)
    assert math.isclose(disk_refunds.gmv.sum(), clean_refunds.gmv.sum(), abs_tol=0.01)
    assert hashes() == before_hash
    checks["saved_csv_roundtrip_passed"] = True
    (AUDIT / "validation.json").write_text(json.dumps(checks, indent=2, default=str), encoding="utf-8")
    validation_md = [
        "# Stage 2 validation report",
        "All assertions passed on the in-memory data and the exported CSVs.",
        "| Check | Result |", "| --- | --- |",
        f"| Raw rows accounted for | {len(ledger):,} / {len(o):,} |",
        f"| Unique delivered orders | {len(clean_orders):,} |",
        f"| Unique linked refund rows | {len(clean_refunds):,} |",
        "| Dimension keys and foreign keys | Pass |",
        "| Canonical city matches store | Pass |",
        "| Timestamp parsing and source formats | Pass |",
        "| Midnight, 03:59:59 and 04:00 boundary tests | Pass |",
        "| Launch boundary test | Pass |",
        "| Night orders since launch at disabled stores | 0 |",
        f"| Refunds before original order | {checks['refunds_before_original']} |",
        f"| Refund magnitude exceeds original GMV | {checks['refund_amount_exceeds_original']} |",
        "| Reopened CSVs, classifications and GMV sums | Pass |",
        "| Raw file SHA-256 unchanged | Pass |",
        "See validation.json for counts and raw hashes. See row_flow.csv for the exclusive row waterfall.",
    ]
    (AUDIT / "validation.md").write_text("\n".join(validation_md), encoding="utf-8")
    print(pd.DataFrame(flow).to_string(index=False))
    print(f"Processed: {PROCESSED}\nAudit: {AUDIT}")

if __name__ == "__main__":
    main()
