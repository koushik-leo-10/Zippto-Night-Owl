"""Check the proposed relationship keys and hourly cost allocation using source data."""
from pathlib import Path
import pandas as pd

here=Path(__file__).resolve().parent
root=here.parent
p=root/"stage2/processed"
out=here/"validation"
out.mkdir(exist_ok=True)
def read(name): return pd.read_csv(p/(name+".csv"))
o,f,c,s,r,a,h,m=[read(n) for n in ("orders","refunds","customers","stores","riders",
    "experiment_assignment","cost_rider_by_hour","city_mapping")]
for frame,col,datecol,hourcol in [(o,"created_at_ist","OrderDate","OrderHour"),
        (f,"original_order_created_at_ist","OriginalOrderDate","OriginalOrderHour")]:
    ts=pd.to_datetime(frame[col],utc=True).dt.tz_convert("Asia/Kolkata")
    frame[datecol]=ts.dt.strftime("%Y-%m-%d")
    frame[hourcol]=ts.dt.hour
a=a.merge(c[["customer_id","city"]],on="customer_id",how="left",validate="one_to_one").rename(columns={"city":"City"})
for frame in (o,f):
    joined=frame.merge(a[["customer_id","experiment_group"]],on="customer_id",how="left",validate="many_to_one")
    frame["experiment_group"]=joined.experiment_group.to_numpy()
dates=pd.date_range("2026-08-03","2026-11-22").strftime("%Y-%m-%d")
date_dim=pd.DataFrame({"Date":dates})
time_dim=pd.DataFrame({"Hour":range(24)})
city_dim=m[["standard_city"]].drop_duplicates().rename(columns={"standard_city":"City"})
group_dim=a[["experiment_group"]].drop_duplicates()
last=o.OrderDate.max()
grid=s.loc[s.night_enabled,["store_id","city"]].merge(pd.DataFrame(
    {"ServiceDate":pd.date_range("2026-09-28",last).strftime("%Y-%m-%d")}),how="cross")
slots=grid.merge(pd.DataFrame({"OrderHour":range(4)}),how="cross")
night=o.loc[o.is_since_launch & o.order_period.eq("Night")]
counts=night.groupby(["store_id","OrderDate","OrderHour"]).size().rename("HourOrders").reset_index()
slots=slots.merge(counts,left_on=["store_id","ServiceDate","OrderHour"],
    right_on=["store_id","OrderDate","OrderHour"],how="left",validate="one_to_one")
slots["HourOrders"]=slots.HourOrders.fillna(0)
slots["NightOrders"]=slots.groupby(["store_id","ServiceDate"]).HourOrders.transform("sum")
fixed=float(__import__("json").loads((p/"cost_sheet.json").read_text(encoding="utf-8-sig"))["night_store_cost_per_store_per_night_inr"])
slots["Allocated"]=fixed*slots.HourOrders/slots.NightOrders.replace(0,float("nan"))
slots.loc[slots.NightOrders.eq(0),"Allocated"]=fixed/4
tables={"DimDate":date_dim,"DimTime":time_dim,"DimCity":city_dim,"DimCustomer":c,
    "DimStore":s,"DimRider":r,"DimExperiment":group_dim,"FactOrders":o,"FactRefunds":f,
    "FactAssignment":a,"FactStoreNightCost":grid,"FactFixedCostAllocation":slots}
results=[]
# Use dictionary records because pandas renames reserved column names in itertuples.
for rel in pd.read_csv(here/"relationships.csv").to_dict("records"):
    parent=tables[rel["From"]][rel["FromColumn"]]
    child=tables[rel["To"]][rel["ToColumn"]]
    duplicates=int(parent.duplicated().sum())
    nulls=int(parent.isna().sum()+child.isna().sum())
    orphans=int((~child.isin(parent)).sum())
    results.append({"relationship":rel["From"]+"."+rel["FromColumn"]+" -> "+rel["To"]+"."+rel["ToColumn"],
        "parent_duplicates":duplicates,"nulls":nulls,"orphans":orphans,
        "status":"PASS" if duplicates+nulls+orphans==0 else "FAIL"})
actual=slots.groupby(["city","OrderHour"]).Allocated.sum()
reference=pd.read_csv(root/"stage4/profitability_city_hour.csv").query("hour < 4").set_index(["city","hour"]).fixed_inr
actual.index=actual.index.set_names(["city","hour"])
delta=actual.subtract(reference,fill_value=0).abs()
results.append({"relationship":"Stage 4 city-hour fixed allocation","parent_duplicates":0,"nulls":0,
    "orphans":int(delta.gt(0.0001).sum()),"status":"PASS" if delta.le(0.0001).all() else "FAIL"})
report=pd.DataFrame(results)
report.to_csv(out/"relationship_checks.csv",index=False)
print(report.status.value_counts().to_string())
if not report.status.eq("PASS").all(): raise SystemExit(1)

