"""Static checks for the Stage 8G local handoff. Does not execute Power BI."""
from pathlib import Path
import csv
import json
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
checks = []


def check(name, passed, detail):
    checks.append({"check": name, "passed": bool(passed), "detail": detail})


slides = json.loads((HERE / "slide_outline.json").read_text(encoding="utf-8"))
check("Slide sequence", [s["number"] for s in slides] == list(range(1, 17)),
      f"{len(slides)} slides")
missing = sorted({p for s in slides for p in s["sources"] if not (ROOT / p).is_file()})
check("Source paths", not missing, missing or "All referenced files exist")
bad_charts = [s["number"] for s in slides if s["visual"].get("type") == "bar"
              and len(s["visual"]["labels"]) != len(s["visual"]["values"])]
check("Chart series lengths", not bad_charts, bad_charts or "All bar series match")
refs = sorted((HERE / "figma" / "references").glob("*.svg"))
check("Reference count", len(refs) == 6, f"{len(refs)} SVGs")
for path in refs:
    root = ET.parse(path).getroot()
    check(path.name + " XML", root.tag == "{http://www.w3.org/2000/svg}svg",
          "Parsed SVG XML")
    content = path.read_text(encoding="utf-8")
    check(path.name + " label", "placeholder" in content.lower() or "schematic" in content.lower(),
          "Design preview label")
with (HERE / "figma" / "layout_manifest.csv").open(encoding="utf-8-sig", newline="") as f:
    visuals = list(csv.DictReader(f))
outside = [r["visual"] for r in visuals if float(r["x"]) < 0 or float(r["y"]) < 0
           or float(r["x"]) + float(r["width"]) > 1440
           or float(r["y"]) + float(r["height"]) > 1092]
check("Layout bounds", not outside, outside or f"{len(visuals)} source visuals within reference canvas")
with (ROOT / "stage4" / "revenue_waterfall.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = {r["order_period"]: r for r in csv.DictReader(f)}
a, n, d = (rows[k] for k in ("all", "Night", "Day"))
check("Margin additivity", abs(float(a["margin_inr"]) - float(n["margin_inr"]) -
                                float(d["margin_inr"])) < 0.001, "All equals Night plus Day")
check("Net GMV attribution", abs(float(a["net_gmv_inr"]) - float(a["gmv_inr"]) -
                                  float(a["refund_inr"])) < 0.01, "Refunds are signed negative")
result = {"scope": "Local static package checks only", "checks": checks,
          "passed": all(c["passed"] for c in checks)}
(HERE / "qa_results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"{sum(c['passed'] for c in checks)}/{len(checks)} checks passed")
if not result["passed"]:
    raise SystemExit(1)
