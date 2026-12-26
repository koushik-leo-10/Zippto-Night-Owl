"""Check available memo text and local slide content against source aggregates."""
from pathlib import Path
import csv
import json
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "stage8h/validation"
OUT.mkdir(exist_ok=True)
slides = json.loads((ROOT / "stage8g/slide_outline.json").read_text(encoding="utf-8"))
def rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

wf = {r["order_period"]: r for r in rows("stage4/revenue_waterfall.csv")}
stat = {r["metric"]: r for r in rows("stage5/statistical_results.csv")}
groups = {r["arm"]: r for r in rows("stage5/dashboard_groups.csv")}
city = sorted((r for r in rows("stage4/profitability_city_period.csv")
               if r["order_period"] == "Night"), key=lambda r: float(r["margin_per_order_inr"]))
checks = []
def check(label, passed):
    checks.append({"check": label, "status": "PASS" if passed else "FAIL"})

for i, period in enumerate(("Night", "Day")):
    check("Slide 7 " + period, abs(slides[6]["visual"]["values"][i] -
          float(wf[period]["margin_inr"])/float(wf[period]["orders"])) < 1e-8)
check("Slide 8 city margins", all(abs(v - float(r["margin_per_order_inr"])) < 1e-8
      for v, r in zip(slides[7]["visual"]["values"], city)))
for i, arm in enumerate(("free_delivery", "control")):
    check("Slide 12 " + arm, abs(slides[11]["visual"]["values"][i] -
          float(groups[arm]["night_orders"])/float(groups[arm]["assigned_users"])) < 1e-8)
check("Slide 12 lift", f'{float(stat["night_orders_per_user"]["lift_pct"]):.2f}%' in
      " ".join(slides[11]["copy"]))
nov = json.loads((ROOT / "stage5/novelty_tests.json").read_text(encoding="utf-8"))
check("Slide 13 early and late", all(abs(v - nov[k]) < 1e-8 for v, k in
      zip(slides[12]["visual"]["values"], ("early_lift_pct", "late_lift_pct"))))
memo = " ".join(p.extract_text() or "" for p in
                PdfReader(ROOT / "output/pdf/zippto_cfo_memo.pdf").pages)
for label, token in [("night loss", "631,513.43"), ("night margin", "21.52"),
                     ("day margin", "97.17"), ("city margin", "52.14"),
                     ("lift", "14.85%"), ("fixed cost", "2,060,800"),
                     ("break-even", "42,308"), ("repeat", "85.72%")]:
    check("CFO memo " + label, token in memo)
result = {"scope": "Local slide outline and PDF text, no Canva rendering",
          "checks": checks}
(OUT / "presentation_checks.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(f"{sum(x['status']=='PASS' for x in checks)}/{len(checks)} presentation checks passed")
if any(x["status"] != "PASS" for x in checks):
    raise SystemExit(1)
