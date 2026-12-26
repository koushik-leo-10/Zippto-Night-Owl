"""Independent source checks and DAX reconciliation-query generation. No DAX engine is invoked."""
from pathlib import Path
from functools import lru_cache
import json
import sqlite3
import pandas as pd
import math
from datetime import timedelta

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
OUT=HERE/"validation"
OUT.mkdir(exist_ok=True)
P=ROOT/"stage2/processed"
o=pd.read_csv(P/"orders.csv")
f=pd.read_csv(P/"refunds.csv")
a=pd.read_csv(P/"experiment_assignment.csv")
c=pd.read_csv(P/"customers.csv")
h=pd.read_csv(P/"cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order
cost=json.loads((P/"cost_sheet.json").read_text(encoding="utf-8-sig"))
cal=pd.read_csv(ROOT/"stage4/store_night_calendar.csv")
o["date"]=o.created_at_ist.str[:10]
o["hour"]=o.created_at_ist.str[11:13].astype(int)
f["date"]=f.original_order_created_at_ist.str[:10]
f["hour"]=f.original_order_created_at_ist.str[11:13].astype(int)
a=a.merge(c[["customer_id","city"]],on="customer_id",validate="one_to_one")
groups=a.set_index("customer_id").experiment_group
o["group"]=o.customer_id.map(groups)
f["group"]=f.customer_id.map(groups)
launch="2026-09-28"
for frame in (o,f):
    frame["week"]=(pd.to_datetime(frame.date)-pd.Timestamp(launch)).dt.days//7+1
o["revenue"]=cost["gross_margin_on_goods"]*(o.gmv-o.discount)+o.delivery_fee
o["rider_cost"]=o.hour.map(h)
o["packaging_cost"]=cost["packaging_cost_per_order"]
# Stage 4 allocation, including empty store-nights.
slots=cal.merge(pd.DataFrame({"hour":range(4)}),how="cross")
cnt=o.loc[o.is_since_launch & o.order_period.eq("Night")].groupby(
    ["store_id","date","hour"]).size().rename("hour_orders").reset_index()
slots=slots.merge(cnt,left_on=["store_id","service_date","hour"],
    right_on=["store_id","date","hour"],how="left",validate="one_to_one")
slots["hour_orders"]=slots.hour_orders.fillna(0)
slots["allocated"]=slots.fixed_cost_inr*slots.hour_orders/slots.orders.replace(0,float("nan"))
slots.loc[slots.orders.eq(0),"allocated"]=slots.loc[slots.orders.eq(0),"fixed_cost_inr"]/4
slots["date"]=slots.service_date
slots["week"]=(pd.to_datetime(slots.date)-pd.Timestamp(launch)).dt.days//7+1
slots["period"]="Night"
db=sqlite3.connect((ROOT/"stage3/zippto.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True)
q3=pd.read_csv(ROOT/"stage3/final_metrics.csv")
wf=pd.read_csv(ROOT/"stage4/revenue_waterfall.csv").set_index("order_period")
stat=pd.read_csv(ROOT/"stage5/statistical_results.csv").set_index("metric")
dg=pd.read_csv(ROOT/"stage5/dashboard_groups.csv").set_index("arm")
def q(n,metric,segment="all"):
    x=q3.loc[q3.q_no.eq(n)&q3.metric.eq(metric)&q3.segment.eq(segment),"decimal_value_12dp"]
    assert len(x)==1,(n,metric,segment)
    return float(x.iloc[0])
def subset(frame,ctx,kind):
    t=frame
    if kind=="orders": t=t.loc[t.is_since_launch]
    elif kind=="refunds": t=t.loc[t.original_order_since_launch]
    for k,v in ctx.items():
        if k=="city": t=t.loc[t["original_order_city" if kind=="refunds" else "city"].eq(v)]
        elif k=="week": t=t.loc[t.week.eq(v)]
        elif k=="hour": t=t.loc[t.hour.eq(v)]
        elif k=="period":
            col={"orders":"order_period","refunds":"original_order_period","slots":"period"}[kind]
            t=t.loc[t[col].eq(v)]
        elif k=="group" and kind!="slots": t=t.loc[t["group"].eq(v)]
    return t

@lru_cache(maxsize=128)
def metrics(key):
    ctx=dict(key)
    b=subset(o,ctx,"orders")
    r=subset(f,ctx,"refunds")
    s=subset(slots,ctx,"slots")
    pop=a
    if "city" in ctx: pop=pop.loc[pop.city.eq(ctx["city"])]
    if "group" in ctx: pop=pop.loc[pop.experiment_group.eq(ctx["group"])]
    night=b.loc[b.order_period.eq("Night")]
    n=len(b); nn=len(night); gross=float(b.gmv.sum()); refund=-float(r.gmv.sum())
    unique=b.customer_id.nunique(); nc=night.customer_id.nunique()
    repeat=int(night.groupby("customer_id").size().ge(2).sum())
    revenue=float(b.revenue.sum()); rider=float(b.rider_cost.sum()); pack=float(b.packaging_cost.sum())
    fixed=float(s.allocated.sum()) if "group" not in ctx else float("nan")
    margin=revenue-rider-pack-fixed
    common=float(slots.loc[slots.week.isin([ctx["week"]])] .allocated.sum()) if "week" in ctx else float(slots.allocated.sum())
    denom=len(pop)
    return dict(orders=n,night=nn,day=n-nn,gross=gross,refund=refund,net=gross-refund,
        aov=gross/n if n else None,share=nn/n if n else None,
        ontime=int(b.delivered_minutes.le(b.promised_minutes).sum()),
        ontime_rate=float(b.delivered_minutes.le(b.promised_minutes).mean()) if n else None,
        revenue=revenue,rider=rider,pack=pack,fixed=fixed,margin=margin,
        margin_per=margin/n if n else None,unique=unique,night_customers=nc,repeat=repeat,
        repeat_rate=repeat/nc if nc else None,refund_rate=refund/gross if gross else None,
        avg_duration=float(b.delivered_minutes.mean()) if n else None,
        assigned=denom,converters=nc,conversion=nc/denom if denom else None,
        night_per=nn/denom if denom else None,gmv_per=gross/denom if denom else None,
        contribution_per=(revenue-rider-pack)/denom-common/len(a) if denom else None,
        night_contribution_per=(float((night.revenue-night.rider_cost-night.packaging_cost).sum())/denom-common/len(a)) if denom else None,
        contribution_order=((revenue-rider-pack)-common/len(a)*denom)/n if n else None,
        without=denom-b.customer_id.nunique())
def calc(metric,ctx):
    return metrics(tuple(sorted(ctx.items())))[metric]
def dax_filter(ctx):
    mapping={"city":"DimCity[City]","week":"DimDate[WeekSinceLaunch]","period":"DimTime[Period]",
             "hour":"DimTime[Hour]","group":"DimExperiment[experiment_group]"}
    return [f'TREATAS({{{json.dumps(v,ensure_ascii=False) if isinstance(v,str) else v}}}, {mapping[k]})'
            for k,v in ctx.items()]
def expr(measure,ctx):
    filters=dax_filter(ctx)
    return "CALCULATE(["+measure+"], "+", ".join(filters)+")" if filters else "["+measure+"]"

tests=[]
def add(label,reference,python_value,dax,scope="",note="",tol=1e-8):
    ref=float(reference)
    pv=None if python_value is None else float(python_value)
    ok=pv is not None and math.isfinite(pv) and abs(pv-ref)<=tol
    tests.append(dict(metric=label,scope=scope,reference=ref,python=pv,
        python_difference=None if pv is None else pv-ref,python_status="PASS" if ok else "FAIL",
        dax_expression=dax,tolerance=tol,explanation=note))
def normal(label,ref,key,measure,ctx=None,note="",tol=1e-8):
    ctx=ctx or {}
    add(label,ref,calc(key,ctx),expr(measure,ctx),str(ctx) if ctx else "launch",note,tol)

add("Q1 Delivered orders",q(1,"delivered_orders"),len(o),"[Delivered Orders All Weeks]","all 16 weeks")
for city in sorted(o.city.unique()):
    normal("Q2 Net GMV "+city,q(2,"net_gmv",city),"net","Net GMV",{"city":city},tol=.01)
normal("Q3 Night share",q(3,"night_share")/100,"share","Night Order Share")
for period in ("Night","Day"):
    ctx={"period":period}
    normal("Q4 AOV "+period,q(4,"aov_gmv",period),"aov","Average Order Value",ctx,tol=1e-8)
    normal("Q5 On-time "+period,q(5,"on_time_rate",period)/100,"ontime_rate","On-Time Delivery Percentage",ctx)
    normal("Q6 Margin/order "+period,q(6,"contribution_margin_per_order",period),"margin_per","Contribution Margin per Order",ctx)
    normal("Q9 Refund rate "+period,q(9,"refund_rate",period)/100,"refund_rate","Refund Rate",ctx)
for city in sorted(o.city.unique()):
    normal("Q7 Night margin/order "+city,q(7,"contribution_margin_per_night_order",city),
           "margin_per","Contribution Margin per Order",{"city":city,"period":"Night"})
normal("Q8 Night repeat",q(8,"night_repeat_rate")/100,"repeat_rate","Night Repeat Rate")
ledger=pd.read_csv(ROOT/"stage2/audit/row_flow.csv")
dup=int(ledger.loc[ledger.step.isin(["exact_duplicate","equivalent_order_id"]),"removed_or_routed"].sum())
add("Q10 Duplicate rows",q(10,"duplicate_rows"),dup,"[Duplicate Rows Removed]","raw audit",
    "DAX reads the Stage 2 audit; it cannot rederive raw duplicates from cleaned orders.")
utc=db.execute("SELECT COUNT(*) FROM raw_orders WHERE substr(created_at,-1)='Z'").fetchone()[0]
add("Q11 Raw UTC rows",q(11,"utc_raw_rows"),utc,"[UTC Raw Rows]","raw audit",
    "DAX reads the saved Stage 3 raw audit reference.")
for group in ("free_delivery","control"):
    normal("Q12 Night orders/user "+group,q(12,"night_orders_per_assigned_user",group),
           "night_per","Night Orders per Assigned User",{"group":group})
t=metrics((("group","free_delivery"),))
cval=metrics((("group","control"),))["night_per"]
add("Q12 Lift",q(12,"lift","free_delivery_vs_control")/100,(t["night_per"]-cval)/abs(cval),
    "[Treatment vs Control Lift]","launch")
for label,key,measure,col in [
    ("Gross GMV","gross","Gross Merchandise Value","gmv_inr"),
    ("Net GMV","net","Net GMV","net_gmv_inr"),
    ("Net revenue","revenue","Net Revenue","revenue_inr"),
    ("Rider cost","rider","Rider Cost","rider_inr"),
    ("Packaging cost","pack","Packaging Cost","packaging_inr"),
    ("Night store cost","fixed","Night Store Cost","fixed_inr"),
    ("Contribution","margin","Contribution Margin","margin_inr")]:
    normal(label,wf.loc["all",col],key,measure,tol=.01)
for group in ("free_delivery","control"):
    for label,key,measure,col in [
        ("Assigned","assigned","Assigned Users by Group","assigned_users"),
        ("Night orders","night","Night Orders by Experiment Group","night_orders"),
        ("GMV/user","gmv_per","GMV per Assigned User","gross_gmv"),
        ("Contribution/user","contribution_per","Contribution Margin per Assigned User","contribution")]:
        ref=float(dg.loc[group,col])
        if label in ("GMV/user","Contribution/user"): ref/=float(dg.loc[group,"assigned_users"])
        normal("Experiment "+label+" "+group,ref,key,measure,{"group":group},tol=1e-8)
    normal("Experiment conversion "+group,float(stat.loc["night_conversion","treatment" if group=="free_delivery" else "control"]),
           "conversion","Conversion Rate",{"group":group})
add("Assigned users without launch orders",4420,calc("without",{}),
    "[Assigned Users without Orders]","launch","Includes zero-order assigned users.")
add("Eligible store nights",db.execute("SELECT COUNT(*) FROM store_nights").fetchone()[0],len(cal),"[Eligible Store Nights]","launch")
add("Zero-order store nights",int(cal.zero_order.sum()),int(cal.orders.eq(0).sum()),
    "[Zero Order Store Nights]","launch")
add("Cleaned duplicate order IDs",0,int(o.order_id.duplicated().sum()),
    "[Duplicate Order IDs in Cleaned Data]","all weeks")


# Independent SQL checks for selected filter contexts.
def sql_scope(ctx):
    clauses=["o.is_since_launch=1"]; params=[]
    if "city" in ctx: clauses.append("o.city=?"); params.append(ctx["city"])
    if "week" in ctx:
        start=pd.Timestamp(launch)+timedelta(days=7*(int(ctx["week"])-1))
        end=start+timedelta(days=7)
        clauses += ["substr(o.created_at_ist,1,10)>=?","substr(o.created_at_ist,1,10)<?"]
        params += [start.strftime("%Y-%m-%d"),end.strftime("%Y-%m-%d")]
    if "period" in ctx: clauses.append("o.order_period=?"); params.append(ctx["period"])
    if "hour" in ctx: clauses.append("CAST(substr(o.created_at_ist,12,2) AS INTEGER)=?"); params.append(ctx["hour"])
    if "group" in ctx: clauses.append("a.experiment_group=?"); params.append(ctx["group"])
    where=" AND ".join(clauses)
    count,gross,night,ontime=db.execute(
        "SELECT COUNT(*),COALESCE(SUM(o.gmv_paise),0)/100.0,"
        "COALESCE(SUM(o.order_period='Night'),0),COALESCE(SUM(o.delivered_minutes<=o.promised_minutes),0) "
        "FROM orders o JOIN assignments a USING(customer_id) WHERE "+where,params).fetchone()
    refund=db.execute("SELECT COALESCE(-SUM(r.gmv_paise),0)/100.0 FROM refunds r "
        "JOIN orders o ON o.order_id=r.original_order_id JOIN assignments a ON a.customer_id=o.customer_id "
        "WHERE "+where,params).fetchone()[0]
    return count,gross,night,ontime,gross-refund
for ctx in [{"city":"Bengaluru"},{"week":1},{"week":8,"period":"Night"},
            {"city":"Hyderabad","week":3,"period":"Night"},{"hour":4},
            {"group":"control","week":2},{"hour":3}]:
    count,gross,night,ontime,net=sql_scope(ctx)
    for label,ref,key,measure in [("orders",count,"orders","Delivered Orders"),
            ("night",night,"night","Night Orders"),("net GMV",net,"net","Net GMV"),
            ("on-time orders",ontime,"ontime","On-Time Orders")]:
        normal("Filter "+str(ctx)+" "+label,ref,key,measure,ctx,
               "Independent read-only SQLite slice.",tol=.01 if key=="net" else 0)

# Conversion inference follows Stage 5: pooled z test and unpooled normal CI.
from statistics import NormalDist

t=metrics((("group","free_delivery"),))
cmet=metrics((("group","control"),))
nt,nc=t["assigned"],cmet["assigned"]
pt,pc=t["conversion"],cmet["conversion"]
pooled=(t["converters"]+cmet["converters"])/(nt+nc)
se=math.sqrt(pt*(1-pt)/(nt-1)+pc*(1-pc)/(nc-1))
zse=math.sqrt(pooled*(1-pooled)*(1/nt+1/nc))
pval=math.erfc(abs((pt-pc)/zse)/math.sqrt(2))
z95=NormalDist().inv_cdf(.975)
for label,ref,pv,dax in [
    ("Conversion difference",stat.loc["night_conversion","difference"],pt-pc,"[Conversion Difference]"),
    ("Conversion CI low",stat.loc["night_conversion","difference_ci_low"],pt-pc-z95*se,"[Conversion Difference CI Low]"),
    ("Conversion CI high",stat.loc["night_conversion","difference_ci_high"],pt-pc+z95*se,"[Conversion Difference CI High]"),
    ("Conversion z p",stat.loc["night_conversion","p_value"],pval,"[Conversion Z P Value]")]:
    add(label,ref,pv,dax,"full experiment","Stage 5 pooled z / unpooled normal interval.",tol=1e-10)
nov=json.loads((ROOT/"stage5/novelty_tests.json").read_text(encoding="utf-8-sig"))
def demand(lo,hi,group):
    return len(o.loc[o.is_since_launch & o.order_period.eq("Night") & o.group.eq(group)
                     & o.week.between(lo,hi)])/int(a.experiment_group.eq(group).sum())
early=100*(demand(1,4,"free_delivery")/demand(1,4,"control")-1)
late=100*(demand(5,8,"free_delivery")/demand(5,8,"control")-1)
add("Novelty change pp",nov["late_minus_early_lift_percentage_points"],late-early,
    "[Stage 5 Novelty Change pp]","full experiment","DAX reads the saved Stage 5 result; Python recomputes point estimates.")
# Boundary tests exercise the classification rule. They do not execute Power Query.
for label,clock,expected in [("03:59:59","03:59:59",1),("04:00:00","04:00:00",0)]:
    hour=int(clock[:2])
    hh,mm,ss=map(int,clock.split(":"))
    add("Night boundary "+label,expected,int(hour<4),
        f"IF(HOUR(TIME({hh},{mm},{ss})) < 4, 1, 0)","synthetic boundary",
        "Isolated rule test; verify actual Power Query conversion in Desktop.",tol=0)
for label,stamp,expected in [("before","2026-09-27 23:59:59",0),("at","2026-09-28 00:00:00",1)]:
    ts=pd.Timestamp(stamp)
    dax=f"IF(DATE({ts.year},{ts.month},{ts.day}) + TIME({ts.hour},{ts.minute},{ts.second}) >= DATE(2026,9,28), 1, 0)"
    add("Launch boundary "+label,expected,int(ts>=pd.Timestamp(launch)),dax,"synthetic boundary",
        "Isolated rule test; verify the actual imported timestamp in Desktop.",tol=0)
fixed=float(cost["night_store_cost_per_store_per_night_inr"])
empty_slots=[fixed/4]*4
add("Empty store-night allocation fixture",fixed,sum(empty_slots),
    f"SUMX(GENERATESERIES(0,3,1), {fixed}/4)","synthetic fixture",
    "No empty nights exist in the snapshot. This tests the allocation rule only, not a loaded empty fact row.",tol=1e-8)


# Additional behavioural, operational and experiment checks.
active_sql,night_sql,repeat_sql=db.execute("""
    WITH per AS (SELECT customer_id,COUNT(*) n,
        SUM(order_period='Night') nn FROM orders WHERE is_since_launch=1 GROUP BY customer_id)
    SELECT COUNT(*),SUM(nn>0),SUM(nn>=2) FROM per
""").fetchone()
normal("Unique customers",active_sql,"unique","Unique Customers")
normal("Night customers",night_sql,"night_customers","Night Customers")
normal("Night repeat customers",repeat_sql,"repeat","Night Repeat Customers")
duration=db.execute("SELECT AVG(delivered_minutes) FROM orders WHERE is_since_launch=1").fetchone()[0]
normal("Average delivery minutes",duration,"avg_duration","Average Delivery Duration")
freq=db.execute("""SELECT COUNT(*) FROM (
    SELECT customer_id FROM orders WHERE is_since_launch=1
    GROUP BY customer_id HAVING COUNT(*) BETWEEN 2 AND 3)""").fetchone()[0]
pyfreq=int(o.loc[o.is_since_launch].groupby("customer_id").size().between(2,3).sum())
add("Frequency 2–3 orders",freq,pyfreq,
    'CALCULATE([Customers in Frequency Segment], TREATAS({"2–3"}, FrequencyBands[Band]))',
    "launch","Analyst-defined nonoverlapping frequency band.")
for group in ("free_delivery","control"):
    n=float(dg.loc[group,"assigned_users"])
    normal("Night contribution/user "+group,float(dg.loc[group,"night_contribution"])/n,
        "night_contribution_per","Experiment Night Contribution per Assigned User",{"group":group})
    normal("Experiment contribution/order "+group,float(dg.loc[group,"contribution"])/float(dg.loc[group,"orders"]),
        "contribution_order","Experiment Contribution per Order",{"group":group})
# Assignment denominator must not shrink when a week or period is selected.
ctx={"city":"Mumbai","week":2,"period":"Night","group":"control"}
den=db.execute("""SELECT COUNT(*) FROM assignments a JOIN customers c USING(customer_id)
    WHERE c.city=? AND a.experiment_group=?""",("Mumbai","control")).fetchone()[0]
normal("Stable assigned denominator under filters",den,"assigned","Assigned Users by Group",ctx)
converters=db.execute("""SELECT COUNT(DISTINCT o.customer_id) FROM orders o
    JOIN assignments a USING(customer_id) WHERE o.is_since_launch=1 AND o.city='Mumbai'
    AND a.experiment_group='control' AND o.order_period='Night'
    AND substr(o.created_at_ist,1,10)>='2026-10-05' AND substr(o.created_at_ist,1,10)<'2026-10-12'""").fetchone()[0]
normal("Filtered conversion",converters/den,"conversion","Conversion Rate",ctx)
add("Lift ignores selected arm",q(12,"lift","free_delivery_vs_control")/100,
    (t["night_per"]-cval)/abs(cval),expr("Treatment vs Control Lift",{"group":"control"}),
    "control selected","Comparison deliberately removes the group filter.")


weekly=pd.read_csv(ROOT/"stage5/dashboard_weekly.csv").set_index(["week","arm"])
contrasts=pd.read_csv(ROOT/"stage5/weekly_contrasts.csv").set_index("week")
for week in range(1,9):
    for arm in ("free_delivery","control"):
        ctx={"week":week,"group":arm}
        row=weekly.loc[(week,arm)]
        normal(f"Week {week} {arm} night orders/user",row.night_orders_per_user,
               "night_per","Night Orders per Assigned User",ctx)
        normal(f"Week {week} {arm} conversion",row.night_conversion,
               "conversion","Conversion Rate",ctx)
    tv=calc("night_per",{"week":week,"group":"free_delivery"})
    cv=calc("night_per",{"week":week,"group":"control"})
    add(f"Week {week} lift",contrasts.loc[week,"lift_pct"]/100,(tv-cv)/abs(cv),
        expr("Treatment vs Control Lift",{"week":week}),f"week {week}","Stage 5 weekly contrast.")
ci=pd.read_csv(ROOT/"stage5/confidence_intervals.csv").set_index("metric")
for label,col,measure,scale in [
    ("Night lift CI low","lift_ci_low","Night Orders Lift CI Low",100),
    ("Night lift CI high","lift_ci_high","Night Orders Lift CI High",100),
    ("Night difference CI low","difference_ci_low","Night Orders Difference CI Low",1),
    ("Night difference CI high","difference_ci_high","Night Orders Difference CI High",1)]:
    # Compare the separately saved CI export with the statistical-results export.
    add(label,float(ci.loc["night_orders_per_user",col])/scale,
        float(stat.loc["night_orders_per_user",col])/scale,f"[{measure}]",
        "full experiment","Reference-export consistency; DAX reads the Stage 5 statistical table.")

report=pd.DataFrame(tests)
report["DAX value"]=None
report["Difference"]=None
report["Pass/Fail"]="NOT RUN"
report=report.rename(columns={"metric":"Metric","scope":"Scope","reference":"Reference value",
    "python":"Python value","python_difference":"Python difference","python_status":"Python status",
    "dax_expression":"DAX expression","tolerance":"Tolerance","explanation":"Explanation"})
report.to_csv(OUT/"reconciliation.csv",index=False,encoding="utf-8-sig")
# A query with temporary measures runs in Power BI DAX Query View after model setup.
define=(HERE/"_define.txt").read_text(encoding="utf-8")
rows=[]
for i,r in enumerate(tests,1):
    label=json.dumps(r["metric"],ensure_ascii=False)
    ref=format(r["reference"],".17g")
    tol=format(r["tolerance"],".17g")
    rows.append(f'''ROW("Metric", {label}, "Reference value", {ref},
        "DAX value", VAR V = {r["dax_expression"]} RETURN V,
        "Difference", VAR V = {r["dax_expression"]} RETURN IF(ISBLANK(V), BLANK(), V - {ref}),
        "Pass/Fail", VAR V = {r["dax_expression"]} RETURN
            IF(ISBLANK(V), "FAIL", IF(ABS(V - {ref}) <= {tol}, "PASS", "FAIL")))''')
query=define+"\nEVALUATE\nUNION(\n"+",\n".join(rows)+"\n)\n"
(HERE/"queries/reconcile.dax").write_text(query,encoding="utf-8")
print(report["Python status"].value_counts().to_string())
print("DAX execution: NOT RUN")
db.close()
if not report["Python status"].eq("PASS").all():
    print(report.loc[report["Python status"].ne("PASS"),["Metric","Reference value","Python value"]].to_string(index=False))
    raise SystemExit(1)



