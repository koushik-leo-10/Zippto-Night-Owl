"""Check authored model references and compare display helper calculations to source data.
These are static/Python checks, not DAX or Power Query execution.
"""
from pathlib import Path
import csv, json, re, math, sqlite3
import pandas as pd

here=Path(__file__).resolve().parent
root=here.parent
model=json.loads((here/"project/Zippto Night Owl.SemanticModel/model.bim").read_text(encoding="utf-8"))
tables={t["name"]:t for t in model["model"]["tables"]}
cols={n:{c["name"] for c in t["columns"]} for n,t in tables.items()}
measures={m["name"] for t in tables.values() for m in t.get("measures",[])}
results=[]
def check(name, passed, detail):
    results.append({"check":name,"status":"PASS" if passed else "FAIL","detail":str(detail)})

for rel in model["model"]["relationships"]:
    a,b=rel["fromTable"],rel["toTable"]
    check("relationship "+a+"."+rel["fromColumn"],
          a in cols and b in cols and rel["fromColumn"] in cols[a] and rel["toColumn"] in cols[b],
          a+" -> "+b)
for table in tables.values():
    for measure in table.get("measures",[]):
        expr=measure["expression"]
        if isinstance(expr,list): expr="\n".join(expr)
        qualified=re.findall(r"\b(\w+)\[([^\]]+)\]",expr)
        missing=[f"{t}[{c}]" for t,c in qualified if t not in cols or c not in cols[t]]
        unqualified=re.findall(r"(?<![\w\]])\[([^\]]+)\]",expr)
        missing += [f"[{m}]" for m in unqualified if m not in measures]
        check("measure references "+measure["name"],not missing,", ".join(missing) or "all references found")

o=pd.read_csv(root/"stage2/processed/orders.csv")
o=o.loc[o.is_since_launch].copy()
by_customer=o.groupby(["customer_id","order_period"]).size().unstack(fill_value=0).reindex(columns=["Day","Night"],fill_value=0)
con=sqlite3.connect((root/"stage3/zippto.sqlite").as_uri()+"?mode=ro",uri=True)
# Read the same source through an independent SQL engine.
con.execute("CREATE TEMP TABLE check_orders (customer_id TEXT, period TEXT)")
con.executemany("INSERT INTO check_orders VALUES (?,?)",zip(o.customer_id,o.order_period))
sql=dict(con.execute("""SELECT CASE WHEN n>0 AND d>0 THEN 'both'
 WHEN n>0 THEN 'night' ELSE 'day' END, COUNT(*) FROM
 (SELECT customer_id, SUM(period='Night') n, SUM(period='Day') d
 FROM check_orders GROUP BY customer_id) GROUP BY 1""").fetchall())
segments={"night":int(((by_customer.Night>0)&(by_customer.Day==0)).sum()),
          "day":int(((by_customer.Day>0)&(by_customer.Night==0)).sum()),
          "both":int(((by_customer.Day>0)&(by_customer.Night>0)).sum())}
check("customer period segments",segments==sql,segments)
check("segments partition active customers",sum(segments.values())==o.customer_id.nunique(),sum(segments.values()))
for period in ["Day","Night"]:
    count=int(o.order_period.eq(period).sum())
    check("order share "+period,abs(count/len(o)-(o.order_period==period).mean())<1e-12,count/len(o))
wf=pd.read_csv(root/"stage4/revenue_waterfall.csv").set_index("order_period")
n=wf.loc["Night"]
be=pd.read_csv(root/"stage4/break_even.csv").query("city == 'ALL' and scenario == 'cost_sheet'").iloc[0]
v=(n.revenue_inr-n.rider_inr-n.packaging_inr)/n.orders
needed=math.ceil(n.fixed_inr/v)
check("break-even reference",needed==int(be.break_even_orders),needed)
for period,r in wf.iterrows():
    expected=r.revenue_inr-r.rider_inr-r.packaging_inr-r.fixed_inr
    check("waterfall "+period,abs(expected-r.margin_inr)<0.0001,expected)
costs=pd.read_csv(root/"stage2/processed/cost_rider_by_hour.csv")
check("hourly rider cost lookup",len(costs)==24 and set(costs.hour)==set(range(24)),len(costs))
cal=pd.read_csv(root/"stage4/store_night_calendar.csv")
check("store-night reference cost",abs(cal.fixed_cost_inr.sum()-n.fixed_inr)<0.0001,cal.fixed_cost_inr.sum())
stores=pd.read_csv(root/"stage2/processed/stores.csv")
dates=pd.date_range("2026-09-28",pd.to_datetime(o.created_at_ist.str[:10]).max(),freq="D").strftime("%Y-%m-%d")
expected={(sid,d) for sid in stores.loc[stores.night_enabled,"store_id"] for d in dates}
actual=set(zip(cal.store_id,cal.service_date))
check("eligible store-night grid",actual==expected and len(actual)==len(cal),len(actual))
night=o.loc[o.order_period.eq("Night")].assign(service_date=lambda x:x.created_at_ist.str[:10])
counts=night.groupby(["store_id","service_date"]).size()
expected_empty=sum(counts.get(key,0)==0 for key in expected)
check("empty store-nights retained",int((cal.orders==0).sum())==expected_empty,expected_empty)
con.close()
out=here/"validation/display_checks.csv"
with out.open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["check","status","detail"]);w.writeheader();w.writerows(results)
failed=[r for r in results if r["status"]=="FAIL"]
print(f"{len(results)} static/Python checks, {len(failed)} failures. DAX not executed.")
for r in failed: print(r)
if failed: raise SystemExit(1)


