"""Rebuild the dashboard bundle from validated Stage 2 and Stage 4 outputs."""
from pathlib import Path
import hashlib
import json
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "stage2" / "processed"
DEST = HERE / "data"
LAUNCH = pd.Timestamp("2026-09-28")
ORIGIN = pd.Timestamp("2026-08-03")

def main():
    DEST.mkdir(exist_ok=True)
    orders = pd.read_csv(DATA/"orders.csv")
    users = pd.read_csv(DATA/"customers.csv").merge(pd.read_csv(DATA/"experiment_assignment.csv"),
        on="customer_id",validate="one_to_one")
    refunds = pd.read_csv(DATA/"refunds.csv")
    calendar = pd.read_csv(ROOT/"stage4"/"store_night_calendar.csv")
    cost = json.loads((DATA/"cost_sheet.json").read_text(encoding="utf-8"))
    hourly = pd.read_csv(DATA/"cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order
    assert users.customer_id.is_unique and orders.order_id.is_unique
    assert orders.customer_id.isin(users.customer_id).all()
    users = users.sort_values("customer_id").reset_index(drop=True)
    users["user_key"] = users.index.astype("int64")
    orders["user_key"] = orders.customer_id.map(users.set_index("customer_id").user_key)
    orders["group"] = orders.customer_id.map(users.set_index("customer_id").experiment_group)
    assert orders.city.eq(orders.customer_id.map(users.set_index("customer_id").city)).all()
    ts = pd.to_datetime(orders.created_at_ist,utc=True).dt.tz_convert("Asia/Kolkata")
    orders["date"] = ts.dt.tz_localize(None).dt.normalize()
    orders["hour"] = ts.dt.hour
    orders["week"] = ((orders.date-ORIGIN).dt.days//7+1).astype("int64")
    orders["hour_band"] = orders.hour.floordiv(4).mul(4).map(lambda h:f"{h:02d}-{h+3:02d}")
    orders["refund"] = orders.order_id.map(refunds.groupby("original_order_id").gmv.sum()).fillna(0)
    orders["net_gmv"] = orders.gmv+orders.refund
    orders["revenue"] = cost["gross_margin_on_goods"]*(orders.gmv-orders.discount)+orders.delivery_fee
    orders["variable_cost"] = orders.hour.map(hourly)+cost["packaging_cost_per_order"]
    cal = calendar.copy()
    cal["date"] = pd.to_datetime(cal.service_date)
    counts = orders.loc[orders.order_period.eq("Night")].groupby(["store_id","date"]).size()
    assert counts.index.isin(pd.MultiIndex.from_frame(cal[["store_id","date"]])).all()
    cal["actual_orders"] = [int(counts.get((r.store_id,r.date),0)) for r in cal.itertuples()]
    assert cal.actual_orders.eq(cal.orders).all()
    fixed_rate = cal.set_index(["store_id","date"])
    fixed_rate = (fixed_rate.fixed_cost_inr/fixed_rate.actual_orders.replace(0,float("nan"))).to_dict()
    orders["fixed_cost"] = [fixed_rate.get((r.store_id,r.date),0) if r.order_period=="Night" else 0
                            for r in orders.itertuples()]
    assert orders.fixed_cost.notna().all()
    assert abs(orders.fixed_cost.sum()+cal.loc[cal.actual_orders.eq(0),"fixed_cost_inr"].sum()
               -cal.fixed_cost_inr.sum())<0.001
    # Zero-order costs remain filterable. Split across four night hours and assigned city shares.
    shares = pd.crosstab(users.city,users.experiment_group,normalize="index")
    overhead = []
    for r in cal.loc[cal.actual_orders.eq(0)].itertuples():
        for group, share in shares.loc[r.city].items():
            for hour in range(4):
                overhead.append({"city":r.city,"date":r.date,"week":(r.date-ORIGIN).days//7+1,
                    "hour":hour,"hour_band":"00-03","order_period":"Night","group":group,
                    "fixed_cost":r.fixed_cost_inr*share/4})
    overhead = pd.DataFrame(overhead,columns=["city","date","week","hour","hour_band","order_period","group","fixed_cost"])
    columns = ["user_key","city","group","date","week","hour","hour_band","order_period","gmv","refund",
               "net_gmv","discount","delivery_fee","revenue","variable_cost","fixed_cost",
               "promised_minutes","delivered_minutes"]
    orders[columns].to_parquet(DEST/"orders.parquet",index=False)
    users[["user_key","city","experiment_group"]].rename(columns={"experiment_group":"group"}).to_parquet(
        DEST/"users.parquet",index=False)
    overhead.to_parquet(DEST/"overhead.parquet",index=False)
    stage4 = pd.read_csv(ROOT/"stage4"/"profitability_total.csv").iloc[0]
    launch = orders.loc[orders.date.ge(LAUNCH)]
    zero_fixed = cal.loc[cal.actual_orders.eq(0),"fixed_cost_inr"].sum()
    margin = (launch.revenue-launch.variable_cost-launch.fixed_cost).sum()-zero_fixed
    assert abs(margin-stage4.margin_inr)<0.001
    assert abs(launch.net_gmv.sum()-stage4.net_gmv_inr)<0.001
    stage3 = pd.read_csv(ROOT/"stage3"/"q03.csv").iloc[0]
    assert len(launch)==stage3.total_orders and launch.order_period.eq("Night").sum()==stage3.night_orders
    stage5 = pd.read_csv(ROOT/"stage5"/"dashboard_groups.csv").set_index("arm")
    for group, b in launch.groupby("group"):
        assert len(b)==stage5.loc[group,"orders"]
        assert b.order_period.eq("Night").sum()==stage5.loc[group,"night_orders"]
        common_fixed = cal.fixed_cost_inr.sum()*users.experiment_group.eq(group).sum()/len(users)
        cm = (b.revenue-b.variable_cost).sum()-common_fixed
        assert abs(cm-stage5.loc[group,"contribution"])<0.001
    pd.read_csv(ROOT/"stage5"/"statistical_results.csv").to_csv(DEST/"experiment_results.csv",index=False)
    meta = {"launch":"2026-09-28","origin":"2026-08-03","date_min":str(orders.date.min().date()),
        "date_max":str(orders.date.max().date()),"orders":len(orders),"users":len(users),
        "zero_order_store_nights":int(cal.actual_orders.eq(0).sum()),
        "launch_margin_inr":float(margin),"cost_sheet":cost,
        "source_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [DATA/"orders.csv",DATA/"refunds.csv",DATA/"customers.csv",
                      DATA/"experiment_assignment.csv",DATA/"cost_sheet.json",DATA/"cost_rider_by_hour.csv",
                      ROOT/"stage4"/"store_night_calendar.csv"]}}
    (DEST/"metadata.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    print(f"Built {len(orders):,} orders and {len(users):,} users. Stage 4 margin reconciles.")

if __name__ == "__main__":
    main()
