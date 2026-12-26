"""Merge a real DAX query result CSV with the local reference. Never creates DAX values."""
from pathlib import Path
import argparse
import pandas as pd
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument("export",type=Path,help="CSV exported from reconcile.dax in Power BI")
args=parser.parse_args()
ref=pd.read_csv(root/"validation/reconciliation.csv",encoding="utf-8-sig")
actual=pd.read_csv(args.export,encoding="utf-8-sig")
actual.columns=[str(c).strip().removeprefix("[").removesuffix("]") for c in actual.columns]
if not {"Metric","DAX value"}.issubset(actual.columns):
    raise SystemExit("Expected Metric and DAX value columns from reconcile.dax.")
if actual.Metric.duplicated().any(): raise SystemExit("Duplicate metric names in export.")
if set(actual.Metric)!=set(ref.Metric): raise SystemExit("Export metrics differ from the reference manifest.")
vals=actual.set_index("Metric")["DAX value"]
ref["DAX value"]=pd.to_numeric(ref.Metric.map(vals),errors="coerce")
ref["Difference"]=ref["DAX value"]-ref["Reference value"]
ref["Pass/Fail"]=((ref["DAX value"].notna()) & (ref["Difference"].abs()<=ref["Tolerance"])).map({True:"PASS",False:"FAIL"})
ref.to_csv(root/"validation/reconciliation_completed.csv",index=False,encoding="utf-8-sig")
print(ref["Pass/Fail"].value_counts().to_string())
if not ref["Pass/Fail"].eq("PASS").all(): raise SystemExit(1)

