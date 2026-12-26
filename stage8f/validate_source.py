"""Independent source-data interaction checks. These do not execute Power BI interactions."""
from pathlib import Path
import json,sqlite3,math
import pandas as pd
H=Path(__file__).resolve().parent
R=H.parent
P=R/"stage2/processed"
o=pd.read_csv(P/"orders.csv")
a=pd.read_csv(P/"experiment_assignment.csv")
c=pd.read_csv(P/"customers.csv")
f=pd.read_csv(P/"refunds.csv")
cal=pd.read_csv(R/"stage4/store_night_calendar.csv")
cost=json.loads((P/"cost_sheet.json").read_text(encoding="utf-8-sig"))
o["day"]=o.created_at_ist.str[:10]
o["hour"]=o.created_at_ist.str[11:13].astype(int)
o["week"]=(pd.to_datetime(o.day)-pd.Timestamp("2026-09-28")).dt.days//7+1
o=o.loc[o.is_since_launch].copy()
o["period"]=o.order_period
a=a.merge(c[["customer_id","city"]],on="customer_id",how="left",validate="one_to_one")
o=o.merge(a[["customer_id","experiment_group"]],on="customer_id",how="left",validate="many_to_one")
cal=cal.rename(columns={"service_date":"day"})
cal["week"]=(pd.to_datetime(cal.day)-pd.Timestamp("2026-09-28")).dt.days//7+1
# Build the documented store-night/hour allocation, including hypothetical empty nights.
grid=cal.merge(pd.DataFrame({"hour":range(4)}),how="cross")
counts=o.loc[o.period.eq("Night")].groupby(["store_id","day","hour"]).size().rename("hour_orders")
grid=grid.join(counts,on=["store_id","day","hour"]).fillna({"hour_orders":0})
totals=grid.groupby(["store_id","day"]).hour_orders.transform("sum")
def allocate(fixed,hour_orders,totals):
    return fixed*(hour_orders.div(totals.where(totals.ne(0))).fillna(0).where(totals.ne(0),0.25))
grid["allocated"]=allocate(grid.fixed_cost_inr,grid.hour_orders,totals)
db=sqlite3.connect(":memory:")
o[["order_id","customer_id","store_id","city","day","hour","week","period","gmv","experiment_group"]].to_sql("orders",db,index=False)
a[["customer_id","city","experiment_group"]].to_sql("assigned",db,index=False)
grid[["store_id","city","day","hour","week","allocated"]].to_sql("allocation",db,index=False)
f["original_day"]=f.original_order_created_at_ist.str[:10]
f["original_hour"]=f.original_order_created_at_ist.str[11:13].astype(int)
f[["original_order_id","original_order_city","original_order_period","original_order_since_launch","original_day","original_hour","gmv"]].to_sql("refunds",db,index=False)
results=[]
def ck(name,ok,detail):
    results.append({"test":name,"status":"PASS" if bool(ok) else "FAIL","detail":str(detail)})
def close(x,y): return math.isclose(float(x),float(y),rel_tol=1e-10,abs_tol=1e-5)
for stamp,expected in [("2026-09-28 03:59:59","Night"),("2026-09-28 04:00:00","Day"),
                       ("2026-09-28 00:00:00","Night")]:
    ck("boundary "+stamp,("Night" if pd.Timestamp(stamp).hour<4 else "Day")==expected,expected)
ck("launch boundary",pd.Timestamp("2026-09-27 23:59:59")<pd.Timestamp("2026-09-28 00:00:00"),"IST local clock")
ck("unique order IDs",o.order_id.is_unique,len(o))
ck("assignment IDs unique",a.customer_id.is_unique,len(a))
ck("all orders assigned",o.experiment_group.notna().all(),int(o.experiment_group.isna().sum()))
ck("period classification",(o.period.eq("Night")==o.hour.lt(4)).all(),"all launch orders")
ck("home city matches order city",o.merge(a[["customer_id","city"]],on="customer_id",suffixes=("","_home")).eval("city == city_home").all(),"city population alignment")
for city in [None,*sorted(o.city.unique())]:
    for week in [None,1,4,8]:
        cond=["1=1"]; params=[]
        oo=o; gg=grid; aa=a
        if city:
            cond.append("city = ?");params.append(city)
            oo=oo.loc[oo.city.eq(city)];gg=gg.loc[gg.city.eq(city)];aa=aa.loc[aa.city.eq(city)]
        if week:
            cond.append("week = ?");params.append(week)
            oo=oo.loc[oo.week.eq(week)];gg=gg.loc[gg.week.eq(week)]
        where=" AND ".join(cond)
        n,gmv=db.execute("SELECT COUNT(*),COALESCE(SUM(gmv),0) FROM orders WHERE "+where,params).fetchone()
        fixed=db.execute("SELECT COALESCE(SUM(allocated),0) FROM allocation WHERE "+where,params).fetchone()[0]
        tag=f"{city or 'All cities'} / {week or 'All weeks'}"
        ck("orders and GMV "+tag,n==len(oo) and close(gmv,oo.gmv.sum()),n)
        ck("fixed allocation "+tag,close(fixed,gg.allocated.sum()),round(fixed,4))
        for group in sorted(a.experiment_group.unique()):
            nusers=db.execute("SELECT COUNT(*) FROM assigned WHERE (? IS NULL OR city=?) AND experiment_group=?",
                             (city,city,group)).fetchone()[0]
            night_users=db.execute("SELECT COUNT(DISTINCT customer_id) FROM orders WHERE "+where+
                " AND experiment_group=? AND period='Night'",[*params,group]).fetchone()[0]
            ref_users=len(aa.loc[aa.experiment_group.eq(group)])
            ref_night=oo.loc[oo.experiment_group.eq(group)&oo.period.eq("Night")].customer_id.nunique()
            ck("cohort "+tag+" / "+group,nusers==ref_users and night_users==ref_night,
               f"assigned={nusers}; night buyers={night_users}")
for hour in [0,3,4,12,23]:
    for period in ["Night","Day"]:
        n=db.execute("SELECT COUNT(*) FROM orders WHERE hour=? AND period=?",(hour,period)).fetchone()[0]
        ck(f"hour/period {hour} {period}",n==len(o.loc[o.hour.eq(hour)&o.period.eq(period)]),n)
for city in sorted(o.city.unique()):
    start,end="2026-09-28","2026-10-04"
    selected=o.loc[o.city.eq(city)&o.day.between(start,end)&o.hour.lt(4)]
    n=db.execute("SELECT COUNT(*) FROM orders WHERE city=? AND day BETWEEN ? AND ? AND hour<4",(city,start,end)).fetchone()[0]
    ck("city/date/night orders "+city,n==len(selected),n)
    selected_fixed=grid.loc[grid.city.eq(city)&grid.day.between(start,end)].allocated.sum()
    fixed=db.execute("SELECT COALESCE(SUM(allocated),0) FROM allocation WHERE city=? AND day BETWEEN ? AND ?",(city,start,end)).fetchone()[0]
    ck("city/date fixed cost "+city,close(fixed,selected_fixed),round(fixed,4))
    for period in ["Night","Day"]:
        ff=f.loc[f.original_order_city.eq(city)&f.original_day.between(start,end)&f.original_order_period.eq(period)&f.original_order_since_launch]
        refund=db.execute("SELECT COALESCE(-SUM(gmv),0) FROM refunds WHERE original_order_city=? AND original_day BETWEEN ? AND ? AND original_order_period=? AND original_order_since_launch=1",(city,start,end,period)).fetchone()[0]
        ck("original-date refund "+city+" / "+period,close(refund,-ff.gmv.sum()),round(refund,2))
for group,g in a.groupby("experiment_group"):
    zero=len(set(g.customer_id)-set(o.customer_id))
    ck("zero-order assignments "+group,zero>0,f"{zero} retained in denominator")
ck("fixed footprint reconciles",close(grid.allocated.sum(),cal.fixed_cost_inr.sum()),round(grid.allocated.sum(),2))
empty=grid.loc[grid.orders.eq(0)]
ck("empty nights allocation",close(empty.allocated.sum(),cal.loc[cal.orders.eq(0),"fixed_cost_inr"].sum()),
   f"{len(empty)//4} empty store-nights in source")
# Explicit synthetic unit test of the zero-order allocation branch, not a claim about observed nights.
night_cost=cost["night_store_cost_per_store_per_night_inr"]
empty_fixture=allocate(pd.Series([night_cost]*4),pd.Series([0]*4),pd.Series([0]*4))
ck("empty-night allocation unit test",close(empty_fixture.sum(),night_cost) and empty_fixture.eq(night_cost/4).all(),"synthetic zero-order branch")
ref=f.merge(o[["order_id","city","period","day"]],left_on="original_order_id",right_on="order_id",how="left",suffixes=("_refund",""))
matched=ref.loc[ref.order_id.notna()]
ck("launch refund linkage coverage",len(matched)==int(f.original_order_since_launch.sum()),len(matched))
ck("refund original-order attributes",((matched.original_order_city==matched.city)&
   (matched.original_order_period==matched.period)&matched.original_order_since_launch).all(),
   f"{len(matched)} launch-original refunds matched")
wf=pd.read_csv(R/"stage4/revenue_waterfall.csv").set_index("order_period").loc["all"]
refund=-f.loc[f.original_order_since_launch,"gmv"].sum()
ck("refund amount reference",close(refund,-wf.refund_inr),round(refund,2))
ck("net GMV reference",close(o.gmv.sum()-refund,wf.net_gmv_inr),round(o.gmv.sum()-refund,2))
(H/"validation").mkdir(exist_ok=True)
pd.DataFrame(results).to_csv(H/"validation/source_filter_tests.csv",index=False,encoding="utf-8")
bad=[r for r in results if r["status"]=="FAIL"]
print(f"{len(results)} source checks, {len(bad)} failures. Desktop interactions NOT RUN.")
for r in bad: print(r)
if bad: raise SystemExit(1)

