"""Calculate Stage 4 economics from the read-only Stage 3 SQLite mirror of Stage 2."""
from pathlib import Path
from fractions import Fraction
import json
import math
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "stage4"
DATA = ROOT / "stage2" / "processed"
SCALE = 10000
GROUPS = {
    "total": [], "period": ["order_period"], "city": ["city"], "hour": ["hour"],
    "hour_band": ["hour_band"], "city_period": ["city","order_period"],
    "city_hour_band": ["city","hour_band"], "city_hour": ["city","hour"],
}

def open_analysis():
    """The attached database is read-only. All Stage 4 views are temporary."""
    uri = (ROOT / "stage3" / "zippto.sqlite").as_uri() + "?mode=ro"
    db = sqlite3.connect(":memory:", uri=True)
    db.execute("ATTACH DATABASE ? AS base", (uri,))
    db.executescript((OUT / "views.sql").read_text(encoding="utf-8"))
    return db

def report(db, group):
    cols = GROUPS[group]
    sql = (OUT / "reports.sql").read_text(encoding="utf-8")
    sql = sql.replace("GROUP_COLUMNS", (", ".join(cols)+",") if cols else "'all' AS scope,")
    sql = sql.replace("GROUP_CLAUSE", ("GROUP BY "+", ".join(cols)+" ORDER BY "+", ".join(cols)) if cols else "")
    if group == "hour":
        fields = ["orders","gmv_u","refund_u","net_gmv_u","discount_u","sales_u","platform_u",
                  "fee_u","revenue_u","rider_u","packaging_u","fixed_u","margin_u","variable_margin_u"]
        values = ", ".join(f"COALESCE(r.{col},0) AS {col}" for col in fields)
        sql = ("WITH RECURSIVE hours(h) AS (SELECT 0 UNION ALL SELECT h+1 FROM hours WHERE h<23), "
               "r AS ("+sql.strip().rstrip(";")+") SELECT h AS hour, "+values+
               " FROM hours LEFT JOIN r ON r.hour=hours.h ORDER BY h")
    return pd.read_sql_query(sql, db)

def inr_report(frame):
    f = frame.copy()
    for col in list(f.columns):
        if col.endswith("_u"):
            f[col.removesuffix("_u")+"_inr"] = (f.pop(col)/SCALE).round(4)
    f["revenue_per_order_inr"] = (f.revenue_inr / f.orders.replace(0, float("nan"))).round(6)
    f["cost_per_order_inr"] = ((f.rider_inr+f.packaging_inr+f.fixed_inr) /
                                f.orders.replace(0,float("nan"))).round(6)
    f["margin_per_order_inr"] = (f.margin_inr/f.orders.replace(0,float("nan"))).round(6)
    return f

def break_even(db, margin_percent):
    # Integer units keep the ceiling exact. Fixed cost comes from the full calendar.
    night = pd.read_sql_query("""
      SELECT city, COUNT(*) AS orders,
             SUM(platform_u+fee_u-rider_u-packaging_u) AS variable_u,
             SUM(refund_u) AS refund_u
      FROM s4_orders WHERE order_period='Night' GROUP BY city
    """, db)
    fixed = pd.read_sql_query("""
      SELECT city, COUNT(*) AS store_nights, SUM(fixed_u) AS fixed_u
      FROM s4_calendar GROUP BY city
    """, db)
    joined = fixed.merge(night, on="city", how="left", validate="one_to_one").fillna(0)
    total = {c:joined[c].sum() for c in ["store_nights","fixed_u","orders","variable_u","refund_u"]}
    total["city"] = "ALL"
    joined = pd.concat([joined,pd.DataFrame([total])],ignore_index=True)
    rows = []
    for r in joined.itertuples():
        n, fixed_u, variable, refund = map(int, [r.orders,r.fixed_u,r.variable_u,r.refund_u])
        for scenario, v in [("cost_sheet",variable),
                            ("refund_scenario",variable+refund*margin_percent//100)]:
            target = (fixed_u*n+v-1)//v if v>0 and n>0 else None
            rows.append({"city":r.city,"scenario":scenario,"store_nights":int(r.store_nights),
                "current_orders":n,"fixed_cost_inr":fixed_u/SCALE,
                "variable_margin_per_order_exact_inr":str(Fraction(v,SCALE*n)) if n else None,
                "variable_margin_per_order_inr":v/(SCALE*n) if n else None,
                "break_even_orders":target,"additional_orders":max(0,target-n) if target is not None else None,
                "status":"finite" if target is not None else "no positive observed unit margin"})
    return pd.DataFrame(rows)

def validate(db, reports, calendar, be):
    orders = pd.read_csv(DATA / "orders.csv")
    refunds = pd.read_csv(DATA / "refunds.csv")
    stores = pd.read_csv(DATA / "stores.csv")
    hourly = pd.read_csv(DATA / "cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order
    costs = json.loads((DATA / "cost_sheet.json").read_text(encoding="utf-8"))
    o = orders.loc[orders.is_since_launch].copy()
    ts = pd.to_datetime(o.created_at_ist,utc=True).dt.tz_convert("Asia/Kolkata")
    o["hour"] = ts.dt.hour
    o["date"] = ts.dt.strftime("%Y-%m-%d")
    checks = []
    def check(name, condition):
        assert bool(condition), name
        checks.append({"check":name,"passed":True})
    def near(name, a, b):
        check(name, math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=0.02))
    check("SQL and CSV order count",reports["total"].iloc[0].orders==len(o))
    check("Calendar covers all enabled stores and dates",
          len(calendar)==int(stores.night_enabled.sum())*len(pd.date_range(pd.Timestamp("2026-09-28",tz="Asia/Kolkata"),ts.max().normalize())))
    check("Calendar unique",not calendar.duplicated(["store_id","service_date"]).any())
    check("Calendar only enabled stores",calendar.store_id.isin(stores.loc[stores.night_enabled,"store_id"]).all())
    counts = o.loc[o.order_period.eq("Night")].groupby(["store_id","date"]).size()
    disk_counts = calendar.set_index(["store_id","service_date"]).orders
    check("Night counts match source orders",int(disk_counts.sum())==int(counts.sum()) and
          disk_counts.reindex(counts.index).eq(counts).all())
    check("Cost sheet matches SQL",db.execute("SELECT margin_percent,packaging_paise,night_store_paise FROM base.cost_config").fetchone()
          ==(round(costs["gross_margin_on_goods"]*100),round(costs["packaging_cost_per_order"]*100),
             round(costs["night_store_cost_per_store_per_night_inr"]*100)))
    sql_hourly = pd.read_sql_query("SELECT * FROM base.hourly_cost",db).set_index("hour").rider_cost_paise/100
    check("Hourly cost matches CSV",sql_hourly.sort_index().eq(hourly.sort_index()).all())
    r = reports["total"].iloc[0]
    revenue = (costs["gross_margin_on_goods"]*(o.gmv-o.discount)+o.delivery_fee).sum()
    rider = o.hour.map(hourly).sum()
    pack = len(o)*costs["packaging_cost_per_order"]
    fixed = len(calendar)*costs["night_store_cost_per_store_per_night_inr"]
    for name, actual, expected in [
        ("Gross GMV",r.gmv_u/SCALE,o.gmv.sum()),("Discounts",r.discount_u/SCALE,o.discount.sum()),
        ("Revenue",r.revenue_u/SCALE,revenue),("Rider cost",r.rider_u/SCALE,rider),
        ("Packaging",r.packaging_u/SCALE,pack),("Fixed cost",r.fixed_u/SCALE,fixed),
        ("Margin",r.margin_u/SCALE,revenue-rider-pack-fixed)]:
        near(name,actual,expected)
    f = refunds.loc[refunds.original_order_since_launch]
    near("Refund GMV",r.refund_u/SCALE,f.gmv.sum())
    for group, frame in reports.items():
        for col in ["orders","gmv_u","refund_u","revenue_u","rider_u","packaging_u","fixed_u","margin_u"]:
            near(f"{group} reconciles {col}",frame[col].sum(),r[col])
    # Compare city margin with independently allocated calendar costs.
    city_fixed = calendar.groupby("city").fixed_u.sum()/SCALE
    for row in reports["city"].itertuples():
        b = o.loc[o.city.eq(row.city)]
        variable = (costs["gross_margin_on_goods"]*(b.gmv-b.discount)+b.delivery_fee
                    - b.hour.map(hourly)-costs["packaging_cost_per_order"]).sum()
        near(row.city+" margin",row.margin_u/SCALE,variable-city_fixed.get(row.city,0))
    check("Break-even target covers fixed costs",all(
        pd.isna(row.break_even_orders) or
        Fraction(row.variable_margin_per_order_exact_inr)*int(row.break_even_orders) >= Fraction(str(row.fixed_cost_inr))
        for row in be.itertuples()))
    sql_be = pd.read_sql_query((OUT / "break_even.sql").read_text(encoding="utf-8"),db)
    both = be.merge(sql_be, on=["city","scenario"], validate="one_to_one", suffixes=("_python","_sql"))
    check("SQL and Python break-even targets agree",len(both)==len(be) and
          both.break_even_orders_python.fillna(-1).eq(both.break_even_orders_sql.fillna(-1)).all())
    return pd.DataFrame(checks)

def main():
    db = open_analysis()
    try:
        reports = {name:report(db,name) for name in GROUPS}
        calendar = pd.read_sql_query("SELECT * FROM s4_calendar ORDER BY service_date,city,store_id",db)
        calendar["fixed_cost_inr"] = calendar.fixed_u/SCALE
        calendar["zero_order"] = calendar.orders.eq(0)
        be = break_even(db,db.execute("SELECT margin_percent FROM base.cost_config").fetchone()[0])
        checks = validate(db,reports,calendar,be)
        for name, frame in reports.items():
            inr_report(frame).to_csv(OUT / f"profitability_{name}.csv",index=False)
        waterfall = pd.concat([inr_report(reports["total"]).rename(columns={"scope":"order_period"}),
                               inr_report(reports["period"])],ignore_index=True)
        waterfall[["order_period","orders","gmv_inr","refund_inr","net_gmv_inr","discount_inr",
                   "sales_inr","platform_inr","fee_inr","revenue_inr","rider_inr","packaging_inr",
                   "fixed_inr","margin_inr"]].to_csv(OUT / "revenue_waterfall.csv",index=False)
        pct = db.execute("SELECT margin_percent FROM base.cost_config").fetchone()[0]
        sensitivity = inr_report(reports["period"])[["order_period","orders","refund_inr","margin_inr"]].copy()
        sensitivity["assumed_revenue_reversal_inr"] = sensitivity.refund_inr*pct/100
        sensitivity["scenario_margin_inr"] = sensitivity.margin_inr+sensitivity.assumed_revenue_reversal_inr
        sensitivity["scenario_margin_per_order_inr"] = sensitivity.scenario_margin_inr/sensitivity.orders
        sensitivity.to_csv(OUT / "refund_sensitivity.csv",index=False)
        calendar.drop(columns="fixed_u").to_csv(OUT / "store_night_calendar.csv",index=False)
        be.to_csv(OUT / "break_even.csv",index=False)
        checks.to_csv(OUT / "validation.csv",index=False)
        print(f"Passed {len(checks)} checks. Calendar nights {len(calendar)}, zero-order nights {int(calendar.zero_order.sum())}.")
        print(inr_report(reports["period"]).to_string(index=False))
        print(be.to_string(index=False))
    finally:
        db.close()

if __name__ == "__main__":
    main()
