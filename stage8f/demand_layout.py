"""Arrange the six demand charts in a two-row grid."""
from pathlib import Path
import json
def apply(project):
    pages=Path(project)/"Zippto Night Owl.Report/definition/pages"
    changed=[]
    for pp in pages.glob("*/page.json"):
        page=json.loads(pp.read_text(encoding="utf-8"))
        if page["displayName"]!="Demand and Revenue": continue
        charts=[]
        for p in (pp.parent/"visuals").glob("*/visual.json"):
            d=json.loads(p.read_text(encoding="utf-8"))
            if d["visual"]["visualType"] in ("lineChart","clusteredBarChart","clusteredColumnChart"):
                charts.append((p,d))
        charts.sort(key=lambda x:(x[1]["position"]["y"],x[1]["position"]["x"]))
        if len(charts)!=6: raise ValueError("Expected six demand charts")
        for i,(p,d) in enumerate(charts):
            d["position"].update(x=[24,492,960][i%3],y=[392,716][i//3],width=456,height=312)
            p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
            changed.append(d["name"])
    return changed
