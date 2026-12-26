"""Build the SQLite database, execute all 12 queries and validate with Pandas."""
from pathlib import Path
import json
import os
import re
import sqlite3
import math
from contextlib import closing
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "stage3"
DATA = ROOT / "stage2" / "processed"
RAW = ROOT / "stage1" / "original"
AUDIT = ROOT / "stage2" / "audit"
OUT.mkdir(exist_ok=True)

def paise(s):
    n = pd.to_numeric(s, errors="raise") * 100
    assert n.notna().all() and (n-n.round()).abs().lt(1e-6).all()
    return n.round().astype("int64")

def bool_int(s):
    assert s.notna().all() and s.isin([True, False]).all()
    return s.astype("int64")

def build(db):
    db.executescript((OUT / "schema.sql").read_text(encoding="utf-8"))
    read = lambda name: pd.read_csv(DATA / (name + ".csv"))
    for name in ["customers","stores","riders"]:
        df = read(name)
        if name == "stores":
            df["night_enabled"] = bool_int(df.night_enabled)
        df.to_sql(name, db, if_exists="append", index=False)
    read("experiment_assignment").to_sql("assignments", db, if_exists="append", index=False)
    orders = read("orders")
    for col in ["gmv","discount","delivery_fee"]:
        orders[col + "_paise"] = paise(orders.pop(col))
    orders["is_since_launch"] = bool_int(orders.is_since_launch)
    orders.to_sql("orders", db, if_exists="append", index=False, chunksize=5000)
    refunds = read("refunds")
    refunds["gmv_paise"] = paise(refunds.gmv)
    refunds["original_order_since_launch"] = bool_int(refunds.original_order_since_launch)
    refunds[["order_id","original_order_id","gmv_paise","created_at_ist","original_order_created_at_ist",
             "original_order_period","original_order_since_launch","original_order_city"]].to_sql(
                 "refunds", db, if_exists="append", index=False)
    hourly = read("cost_rider_by_hour")
    hourly["rider_cost_paise"] = paise(hourly.rider_cost_per_order)
    hourly[["hour","rider_cost_paise"]].to_sql("hourly_cost", db, if_exists="append", index=False)
    cost = json.loads((DATA / "cost_sheet.json").read_text(encoding="utf-8"))
    pct = cost["gross_margin_on_goods"] * 100
    assert math.isclose(pct, round(pct))
    config = pd.DataFrame([{"singleton":1,"margin_percent":round(pct),
        "packaging_paise":round(cost["packaging_cost_per_order"]*100),
        "night_store_paise":round(cost["night_store_cost_per_store_per_night_inr"]*100)}])
    config.to_sql("cost_config", db, if_exists="append", index=False)
    raw = pd.read_csv(RAW / "orders.csv", usecols=["order_id","created_at","source_system"])
    raw.insert(0, "raw_line", raw.index + 2)
    raw.to_sql("raw_orders", db, if_exists="append", index=False, chunksize=5000)
    pd.read_csv(AUDIT / "row_disposition.csv", usecols=["raw_csv_line","order_id","disposition"]).to_sql(
        "dispositions", db, if_exists="append", index=False, chunksize=5000)
    db.executescript((OUT / "views.sql").read_text(encoding="utf-8"))
    assert not db.execute("PRAGMA foreign_key_check").fetchall()
    assert db.execute("SELECT COUNT(*) FROM order_economics").fetchone()[0] == len(orders.loc[orders.is_since_launch.eq(1)])
    # The observed last date covers the entire 00:00–04:00 service window.
    last = db.execute("SELECT MAX(created_at_ist) FROM orders").fetchone()[0]
    assert int(last[11:13]) >= 4, "Review last service night coverage"
    db.commit()

def get_queries():
    sql = (OUT / "queries.sql").read_text(encoding="utf-8")
    parts = re.split(r"(?m)^-- Q(\d\d)\s*$", sql)
    queries = {int(parts[i]):parts[i+1].strip() for i in range(1,len(parts),2)}
    assert set(queries) == set(range(1,13))
    return queries

def validate(results):
    o = pd.read_csv(DATA / "orders.csv")
    r = pd.read_csv(DATA / "refunds.csv")
    s = pd.read_csv(DATA / "stores.csv")
    a = pd.read_csv(DATA / "experiment_assignment.csv")
    h = pd.read_csv(DATA / "cost_rider_by_hour.csv")
    raw = pd.read_csv(RAW / "orders.csv")
    cost = json.loads((DATA / "cost_sheet.json").read_text(encoding="utf-8"))
    ts = pd.to_datetime(o.created_at_ist, utc=True).dt.tz_convert("Asia/Kolkata")
    launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
    assert ts.ge(launch).eq(o.is_since_launch).all()
    assert ts.dt.hour.lt(4).eq(o.order_period.eq("Night")).all()
    d = o.loc[ts.ge(launch)].copy()
    f = r.loc[r.original_order_since_launch].copy()
    checks = []
    def eq(q, label, actual, expected):
        assert math.isclose(float(actual),float(expected),rel_tol=1e-10,abs_tol=1e-7), (q,label,actual,expected)
        checks.append({"question":q,"check":label,"passed":True})
    eq(1,"delivered row count",results[1].iloc[0].delivered_orders,len(o))
    for row in results[2].itertuples():
        gross = d.loc[d.city.eq(row.city),"gmv"].sum()
        refunds = -f.loc[f.original_order_city.eq(row.city),"gmv"].sum()
        eq(2,row.city+" gross",row.gross_gmv,gross)
        eq(2,row.city+" refunds",row.refunded_gmv,refunds)
        eq(2,row.city+" net",row.net_gmv,gross-refunds)
    eq(3,"night share",results[3].iloc[0].night_pct,100*d.order_period.eq("Night").mean())
    for row in results[4].itertuples():
        eq(4,row.order_period+" AOV",row.aov_gmv,d.loc[d.order_period.eq(row.order_period),"gmv"].mean())
    for row in results[5].itertuples():
        b = d.loc[d.order_period.eq(row.order_period)]
        eq(5,row.order_period+" on-time",row.on_time_pct,100*b.delivered_minutes.le(b.promised_minutes).mean())
    local_hour = ts.loc[d.index].dt.hour
    d["rider_cost"] = local_hour.map(h.set_index("hour").rider_cost_per_order)
    d["variable_margin"] = (cost["gross_margin_on_goods"]*(d.gmv-d.discount) + d.delivery_fee
                             - d.rider_cost - cost["packaging_cost_per_order"])
    # Calendar days, not dates with orders, determine fixed store-night costs.
    dates = pd.date_range(launch.normalize(), ts.max().normalize(), freq="D")
    per_night = cost["night_store_cost_per_store_per_night_inr"]
    fixed = int(s.night_enabled.sum())*len(dates)*per_night
    for row in results[6].itertuples():
        b = d.loc[d.order_period.eq(row.order_period)]
        expected = (b.variable_margin.sum() - (fixed if row.order_period == "Night" else 0))/len(b)
        eq(6,row.order_period+" margin/order",row.margin_per_order,expected)
    for row in results[7].itertuples():
        b = d.loc[d.order_period.eq("Night") & d.city.eq(row.city)]
        city_fixed = int((s.city.eq(row.city)&s.night_enabled).sum())*len(dates)*per_night
        eq(7,row.city+" margin/order",row.margin_per_night_order,(b.variable_margin.sum()-city_fixed)/len(b))
    n = d.loc[d.order_period.eq("Night")].groupby("customer_id").size()
    eq(8,"repeat rate",results[8].iloc[0].repeat_pct,100*n.ge(2).mean())
    for row in results[9].itertuples():
        gross = d.loc[d.order_period.eq(row.order_period),"gmv"].sum()
        refunds = -f.loc[f.original_order_period.eq(row.order_period),"gmv"].sum()
        eq(9,row.order_period+" refund rate",row.refund_pct,100*refunds/gross)
    exact = int(raw.duplicated().sum())
    deduped = raw.drop_duplicates()
    logical = int(deduped.duplicated("order_id").sum())
    eq(10,"exact duplicates",results[10].iloc[0].exact_rows,exact)
    eq(10,"equivalent IDs",results[10].iloc[0].equivalent_rows,logical)
    eq(10,"all duplicates",results[10].iloc[0].duplicate_rows_removed,exact+logical)
    eq(11,"UTC suffix count",results[11].iloc[0].utc_raw_rows,raw.created_at.str.endswith("Z").sum())
    per_user = a.merge(n.rename("n"),left_on="customer_id",right_index=True,how="left",validate="one_to_one")
    per_user["n"] = per_user.n.fillna(0)
    rates = per_user.groupby("experiment_group").n.mean()
    lift = 100*(rates["free_delivery"]/rates["control"]-1)
    for row in results[12].itertuples():
        eq(12,row.experiment_group+" orders/user",row.night_orders_per_user,rates[row.experiment_group])
        eq(12,"lift",row.lift_pct,lift)
    return checks

def main():
    temp = OUT / "zippto.build.sqlite"
    if temp.exists():
        temp.unlink()
    with closing(sqlite3.connect(temp)) as db:
        build(db)
        queries = get_queries()
        results = {q:pd.read_sql_query(sql, db) for q,sql in queries.items()}
        checks = validate(results)
    os.replace(temp, OUT / "zippto.sqlite")
    for q, frame in results.items():
        frame.to_csv(OUT / f"q{q:02d}.csv", index=False)
    pd.DataFrame(checks).to_csv(OUT / "validation.csv", index=False)
    pd.concat([f.assign(q_no=q) for q,f in results.items()], ignore_index=True).to_csv(
        OUT / "query_results.csv", index=False)
    print(f"Executed {len(results)} queries and passed {len(checks)} independent checks.")
    for q, frame in results.items():
        print(f"\nQ{q:02d}\n{frame.to_string(index=False)}")

if __name__ == "__main__":
    main()
