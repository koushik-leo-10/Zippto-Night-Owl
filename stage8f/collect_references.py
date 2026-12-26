"""Collect prior reference evidence without executing DAX."""
from pathlib import Path
import pandas as pd,re,json
H=Path(__file__).resolve().parent
R=H.parent
v=H/"validation"
q=pd.read_csv(R/"stage3/final_metrics.csv")
q.to_csv(v/"stage3_reference_metrics.csv",index=False,encoding="utf-8-sig")
c=pd.read_csv(R/"stage8c/validation/reconciliation.csv")
c["question"]=c.Metric.str.extract(r"^Q(\d+)")[0]
rows=[]
for n in range(1,13):
    part=c.loc[c.question.eq(str(n))]
    rows.append({"question":n,"stage3_reference_rows":int(q.q_no.eq(n).sum()),
        "stage8c_reference_rows":len(part),"prior_python_pass":int(part["Python status"].eq("PASS").sum()),
        "prior_dax_not_run":int(part["Pass/Fail"].eq("NOT RUN").sum())})
pd.DataFrame(rows).to_csv(v/"reference_coverage.csv",index=False,encoding="utf-8-sig")
print(pd.DataFrame(rows).to_string(index=False))
print("All prior Python checks:",c["Python status"].value_counts().to_dict())
print("Prior DAX statuses:",c["Pass/Fail"].value_counts().to_dict())
