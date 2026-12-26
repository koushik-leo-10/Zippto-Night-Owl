"""Read-only source checks. Writes only stage8b/validation outputs. Requires pandas."""
from pathlib import Path
import hashlib
import json
import math
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
P = ROOT / "stage2" / "processed"
OUT = HERE / "validation"
OUT.mkdir(exist_ok=True)
checks = []

def check(name, actual, expected, detail="", tolerance=0):
    if isinstance(actual, (float, int)) and isinstance(expected, (float, int)):
        ok = abs(actual - expected) <= tolerance
    else:
        ok = actual == expected
    checks.append(dict(check=name, expected=str(expected), actual=str(actual),
                       status="PASS" if ok else "FAIL", detail=detail))

def read(name):
    return pd.read_csv(P / (name + ".csv"))

def key(frame, cols, name):
    check(name + " null keys", int(frame[cols].isna().any(axis=1).sum()), 0)
    check(name + " duplicate keys", int(frame.duplicated(cols).sum()), 0)

def fk(child, col, parent, pcol, name):
    check(name, int((~child[col].isin(parent[pcol])).sum()), 0)

def main():
    o, f, c, s, r, a, h, m = [read(n) for n in (
        "orders", "refunds", "customers", "stores", "riders", "experiment_assignment",
        "cost_rider_by_hour", "city_mapping")]
    cost = json.loads((P / "cost_sheet.json").read_text(encoding="utf-8-sig"))
    ref = pd.read_csv(ROOT / "stage4/store_night_calendar.csv")
    for frame, cols, name in [(o,["order_id"],"orders"),(f,["order_id"],"refunds"),
            (c,["customer_id"],"customers"),(s,["store_id"],"stores"),
            (r,["rider_id"],"riders"),(a,["customer_id"],"assignment"),
            (h,["hour"],"hourly costs"),(m,["raw_city"],"city mapping"),
            (ref,["store_id","service_date"],"reference calendar")]:
        key(frame,cols,name)
    for name, frame, expected in [("orders",o,316981),("refunds",f,10005),("customers",c,42000),
          ("stores",s,28),("riders",r,240),("assignment",a,42000),("hourly costs",h,24),
          ("city mapping",m,13),("reference calendar",ref,896)]:
        check(name + " snapshot rows",len(frame),expected)
    for name, frame in [("orders",o),("refunds",f)]:
        for col, dim in [("customer_id",c),("store_id",s),("rider_id",r)]:
            fk(frame,col,dim,col,name+" "+col+" FK")
        fk(frame,"customer_id",a,"customer_id",name+" assignment FK")
    fk(a,"customer_id",c,"customer_id","assignment customer FK")
    fk(f,"original_order_id",o,"order_id","refund original order FK")
    check("order statuses", sorted(o.status.unique().tolist()), ["DELIVERED"])
    check("refund statuses", sorted(f.status.unique().tolist()), ["REFUNDED"])
    check("refund nonnegative amounts",int(f.gmv.ge(0).sum()),0)
    check("missing order critical cells",int(o[["order_id","customer_id","store_id","rider_id",
        "city","created_at_ist","gmv","discount","delivery_fee","promised_minutes",
        "delivered_minutes","order_period","is_since_launch"]].isna().sum().sum()),0)
    check("invalid order monetary rows",int(((o.gmv<=0)|(o.discount<0)|(o.discount>o.gmv)|
        (o.delivery_fee<0)).sum()),0)
    for name, frame, keycol in [("customer",c,"customer_id"),("store",s,"store_id"),("rider",r,"rider_id")]:
        check(name+" city mismatch",int(o.city.ne(o[keycol].map(frame.set_index(keycol).city)).sum()),0)
    check("hours 0 through 23", sorted(h.hour.tolist()),list(range(24)))
    # All cleaned timestamps have the explicit +0530 offset. Parse as instants, then IST.
    ts = pd.to_datetime(o.created_at_ist,format="%Y-%m-%dT%H:%M:%S%z",utc=True).dt.tz_convert("Asia/Kolkata")
    launch = pd.Timestamp("2026-09-28",tz="Asia/Kolkata")
    check("order timestamp format offset",int((~o.created_at_ist.str.endswith("+0530")).sum()),0)
    check("period mismatch",int(o.order_period.ne(ts.dt.hour.lt(4).map({True:"Night",False:"Day"})).sum()),0)
    check("launch flag mismatch",int(o.is_since_launch.ne(ts.ge(launch)).sum()),0)
    check("launch orders",int(ts.ge(launch).sum()),173726)
    check("launch night orders",int((ts.ge(launch)&ts.dt.hour.lt(4)).sum()),29343)
    for hour, expected in [(0,"Night"),(3,"Night"),(4,"Day"),(23,"Day")]:
        check("boundary hour "+str(hour),"Night" if hour<4 else "Day",expected)
    orig = o.set_index("order_id")
    for col, origcol in [("customer_id","customer_id"),("store_id","store_id"),
          ("original_order_city","city"),("original_order_period","order_period"),
          ("original_order_since_launch","is_since_launch"),
          ("original_order_created_at_ist","created_at_ist")]:
        check("refund attribution "+col,int(f[col].ne(f.original_order_id.map(orig[origcol])).sum()),0)
    check("assigned users with zero launch orders",int((~a.customer_id.isin(o.loc[o.is_since_launch,"customer_id"])).sum()),4420)
    check("assigned groups",a.experiment_group.value_counts().to_dict(),{"free_delivery":21098,"control":20902})
    # Reconstruct Stage 3/4 footprint independently from enabled stores and local dates.
    dates = pd.date_range(launch.date(),ts.max().date(),freq="D")
    stores = s.loc[s.night_enabled,["store_id","city"]]
    grid = stores.merge(pd.DataFrame({"service_date":dates.strftime("%Y-%m-%d")}),how="cross")
    night = o.loc[o.is_since_launch & o.order_period.eq("Night")].copy()
    night["service_date"] = ts.loc[night.index].dt.strftime("%Y-%m-%d")
    night["hour"] = ts.loc[night.index].dt.hour
    counts = night.groupby(["store_id","service_date"]).size().rename("orders").reset_index()
    grid = grid.merge(counts,on=["store_id","service_date"],how="left",validate="one_to_one")
    grid["orders"] = grid.orders.fillna(0).astype(int)
    grid["fixed"] = cost["night_store_cost_per_store_per_night_inr"]
    check("night orders in eligible grid",int(grid.orders.sum()),len(night))
    check("eligible store-nights",len(grid),896)
    check("zero-order store-nights",int(grid.orders.eq(0).sum()),0)
    check("fixed cost INR",float(grid.fixed.sum()),2060800)
    compare = grid.merge(ref,on=["store_id","service_date"],how="outer",indicator=True,
                         suffixes=("_calc","_ref"),validate="one_to_one")
    check("calendar key differences",int(compare._merge.ne("both").sum()),0)
    check("calendar order differences",int(compare.orders_calc.ne(compare.orders_ref).sum()),0)
    check("calendar cost differences",int(compare.fixed.ne(compare.fixed_cost_inr).sum()),0)
    check("calendar city differences",int(compare.city_calc.ne(compare.city_ref).sum()),0)
    # Hour allocation: Stage 4 occupied nights use own order shares; empty nights split four ways.
    hourly_counts = night.groupby(["store_id","service_date","hour"]).size().rename("hour_orders")
    slots = grid.merge(pd.DataFrame({"hour":range(4)}),how="cross")
    slots = slots.join(hourly_counts,on=["store_id","service_date","hour"])
    slots["hour_orders"] = slots.hour_orders.fillna(0)
    slots["allocated"] = slots["fixed"] * slots.hour_orders / slots.orders.replace(0,float("nan"))
    slots.loc[slots.orders.eq(0),"allocated"] = slots.loc[slots.orders.eq(0),"fixed"]/4
    check("allocation total INR",float(slots.allocated.sum()),float(grid.fixed.sum()),tolerance=0.0001)
    check("allocation per store-night mismatches",int((slots.groupby(["store_id","service_date"]).allocated.sum()
        - grid.set_index(["store_id","service_date"]).fixed).abs().gt(0.0001).sum()),0)
    # Snapshot finance is checked against the saved Stage 4 waterfall.
    launch_o = o.loc[o.is_since_launch].copy()
    launch_o["hour"] = ts.loc[launch_o.index].dt.hour
    rider = launch_o.hour.map(h.set_index("hour").rider_cost_per_order)
    revenue = cost["gross_margin_on_goods"]*(launch_o.gmv-launch_o.discount)+launch_o.delivery_fee
    margin = revenue-rider-cost["packaging_cost_per_order"]-grid.fixed.sum()
    # Fixed cost is total, so subtract once from the summed variable margin.
    total_margin = float((revenue-rider-cost["packaging_cost_per_order"]).sum()-grid.fixed.sum())
    waterfall = pd.read_csv(ROOT/"stage4/revenue_waterfall.csv")
    total = waterfall.loc[waterfall.order_period.eq("all")].iloc[0]
    check("Stage 4 revenue INR",float(revenue.sum()),float(total.revenue_inr),tolerance=0.01)
    check("Stage 4 margin INR",total_margin,float(total.margin_inr),tolerance=0.01)
    check("net GMV INR",float(launch_o.gmv.sum()+f.loc[f.original_order_since_launch,"gmv"].sum()),
          float(total.net_gmv_inr),tolerance=0.01)
    # Independently validate source-specific raw timestamps for retained records using the disposition ledger.
    raw = pd.read_csv(ROOT/"stage1/original/orders.csv",usecols=["order_id","source_system","created_at"])
    ledger = pd.read_csv(ROOT/"stage2/audit/row_disposition.csv")
    check("raw ledger rows",len(ledger),len(raw))
    kept = ledger.loc[ledger.disposition.isin(["delivered","refund"])].copy()
    raw_kept = raw.iloc[(kept.raw_csv_line-2).to_numpy()].copy()
    parsed = pd.Series(index=raw_kept.index,dtype="datetime64[ns, UTC]")
    utc = raw_kept.source_system.eq("legacy_pos")
    parsed.loc[utc] = pd.to_datetime(raw_kept.loc[utc,"created_at"],format="%Y-%m-%dT%H:%M:%SZ",utc=True)
    parsed.loc[~utc] = pd.to_datetime(raw_kept.loc[~utc,"created_at"],format="%Y-%m-%d %H:%M:%S").dt.tz_localize("Asia/Kolkata").dt.tz_convert("UTC")
    cleaned_ts = pd.concat([o[["order_id","created_at_ist"]],f[["order_id","created_at_ist"]]]).set_index("order_id")
    expected_ts = pd.to_datetime(raw_kept.order_id.map(cleaned_ts.created_at_ist),utc=True,format="mixed")
    check("retained raw timestamp mismatches",int(parsed.ne(expected_ts).sum()),0)
    flow = pd.read_csv(ROOT/"stage2/audit/row_flow.csv")
    for row in flow.itertuples():
        check("flow "+row.step,int(row.before-row.removed_or_routed),int(row.after))
    # Stage 5 assignment-denominator check.
    n = o.loc[o.is_since_launch & o.order_period.eq("Night")].merge(a,on="customer_id",validate="many_to_one")
    ncounts = n.groupby("experiment_group").size()
    acounts = a.groupby("experiment_group").size()
    lift = 100*((ncounts["free_delivery"]/acounts["free_delivery"])/(ncounts["control"]/acounts["control"])-1)
    q12 = pd.read_csv(ROOT/"stage3/final_metrics.csv")
    expected_lift = float(q12.loc[(q12.q_no==12)&(q12.metric=="lift"),"decimal_value_12dp"].iloc[0])
    check("Stage 3 experiment lift percent",float(lift),expected_lift,tolerance=1e-9)
    report = pd.DataFrame(checks)
    report.to_csv(OUT/"python_checks.csv",index=False,encoding="utf-8")
    sources = list(P.glob("*")) + [ROOT/"stage4/store_night_calendar.csv",ROOT/"stage4/revenue_waterfall.csv",
        ROOT/"stage3/final_metrics.csv",ROOT/"stage1/original/orders.csv",ROOT/"stage2/audit/row_disposition.csv"]
    hashes = {str(p.relative_to(ROOT)).replace(chr(92),"/"):hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sources if p.is_file()}
    (OUT/"source_hashes.json").write_text(json.dumps(hashes,indent=2),encoding="utf-8")
    print(report.status.value_counts().to_string())
    if not report.status.eq("PASS").all():
        print(report.loc[report.status.ne("PASS")].to_string(index=False))
        raise SystemExit(1)

if __name__ == "__main__":
    main()

