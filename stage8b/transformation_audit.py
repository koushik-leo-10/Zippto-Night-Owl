"""Snapshot row-flow checks and basic M delimiter checks. Does not execute M."""
from pathlib import Path
import pandas as pd
import csv

here = Path(__file__).resolve().parent
root = here.parent
out = here / "validation"
out.mkdir(exist_ok=True)
p = root / "stage2/processed"
o = pd.read_csv(p/"orders.csv")
f = pd.read_csv(p/"refunds.csv")
a = pd.read_csv(p/"experiment_assignment.csv")
c = pd.read_csv(p/"customers.csv")
s = pd.read_csv(p/"stores.csv")
h = pd.read_csv(p/"cost_rider_by_hour.csv")
ref = pd.read_csv(root/"stage4/store_night_calendar.csv")
flow = pd.read_csv(root/"stage2/audit/row_flow.csv")
ledger = pd.read_csv(root/"stage2/audit/row_disposition.csv")
rows = []
def record(step,before,expected,actual,reason):
    rows.append(dict(step=step,before=int(before),expected_after=int(expected),
        actual_after=int(actual),status="PASS" if expected==actual else "FAIL",reason=reason))
for x in flow.itertuples():
    record(x.step,x.before,x.after,x.before-x.removed_or_routed,
           "Stage 2 recorded flow arithmetic; dispositions are checked separately")
for reason, expected in [("exact_duplicate",1133),("equivalent_order_id",2569),("test",900),
                         ("cancelled",8661),("refund",10005),("delivered",316981)]:
    n=int(ledger.disposition.eq(reason).sum())
    record("ledger "+reason,len(ledger),expected,n,"Disjoint raw-row disposition")
orders_join=o.merge(a[["customer_id","experiment_group"]],on="customer_id",how="left",validate="many_to_one")
record("orders assignment left join",len(o),len(o),len(orders_join),"No row loss or multiplication")
refund_join=f.merge(a[["customer_id","experiment_group"]],on="customer_id",how="left",validate="many_to_one")
record("refund assignment left join",len(f),len(f),len(refund_join),"Original refund rows preserved")
assignment=a.merge(c[["customer_id","city"]],on="customer_id",how="left",validate="one_to_one")
record("assignment customer left join",len(a),len(a),len(assignment),"Retain all assigned users")
orders_join["hour"]=pd.to_datetime(orders_join.created_at_ist,utc=True).dt.tz_convert("Asia/Kolkata").dt.hour
cost_join=orders_join.merge(h,on="hour",how="left",validate="many_to_one")
record("hour cost left join",len(o),len(o),len(cost_join),"One cost per order hour")
last=pd.to_datetime(o.created_at_ist,utc=True).dt.tz_convert("Asia/Kolkata").max().date()
dates=pd.date_range("2026-09-28",last).strftime("%Y-%m-%d")
grid=s.loc[s.night_enabled,["store_id"]].merge(pd.DataFrame({"service_date":dates}),how="cross")
night=orders_join.loc[orders_join.is_since_launch & orders_join.order_period.eq("Night")].copy()
night["service_date"]=pd.to_datetime(night.created_at_ist,utc=True).dt.tz_convert("Asia/Kolkata").dt.strftime("%Y-%m-%d")
counts=night.groupby(["store_id","service_date"]).size().rename("n").reset_index()
joined=grid.merge(counts,on=["store_id","service_date"],how="left",validate="one_to_one")
record("store-night grid",int(s.night_enabled.sum()),len(ref),len(grid),"Enabled stores cross launch dates")
record("store-night count join",len(grid),len(grid),len(joined),"Left join retains zero-order nights")
slots=joined.merge(pd.DataFrame({"hour":range(4)}),how="cross")
record("hourly allocation slots",len(joined),len(joined)*4,len(slots),"Four night hours per store-night")
pd.DataFrame(rows).to_csv(out/"transformation_counts.csv",index=False)
# Lexical balance only. This cannot validate M syntax or connector behavior.
mrows=[]
for path in sorted((here/"power_query").glob("*.pq")):
    text=path.read_text(encoding="utf-8-sig")
    stack=[]; i=0; quoted=False; error=""
    while i<len(text):
        ch=text[i]
        if quoted:
            if ch=='"':
                if i+1<len(text) and text[i+1]=='"': i+=1
                else: quoted=False
        elif ch=='"': quoted=True
        elif ch=='/' and i+1<len(text) and text[i+1]=='/':
            j=text.find("\n",i); i=len(text) if j<0 else j
        elif ch in "([{": stack.append(ch)
        elif ch in ")]}":
            if not stack or "([{".index(stack.pop())!=")]}".index(ch):
                error="Mismatched delimiter at offset "+str(i); break
        i+=1
    if not error and (stack or quoted): error="Unclosed delimiter or string"
    mrows.append(dict(query=path.stem,status="FAIL" if error else "PASS",detail=error or "Delimiter balance only"))
pd.DataFrame(mrows).to_csv(out/"m_structure_checks.csv",index=False)
bad=[r for r in rows+mrows if r["status"]!="PASS"]
print(f"Row-flow checks: {len(rows)}; M delimiter checks: {len(mrows)}; failures: {len(bad)}")
if bad: raise SystemExit(1)

