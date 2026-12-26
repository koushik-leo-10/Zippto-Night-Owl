"""Export authored interaction metadata for review."""
from pathlib import Path
import json,csv
H=Path(__file__).resolve().parent
P=H/"project/Zippto Night Owl.Report/definition/pages"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def literal(p): return p.get("expr",{}).get("Literal",{}).get("Value","").strip("'")
names={p.parent.name:read(p)["displayName"] for p in P.glob("*/page.json")}
nav=[]; filters=[]; tips=[]; cross=[]
for p in sorted(P.glob("*/page.json")):
    page=read(p); pid=p.parent.name; name=names[pid]
    for vp in sorted((p.parent/"visuals").glob("*/visual.json")):
        d=read(vp); v=d["visual"]; typ=v["visualType"]; vid=d["name"]; vc=v.get("visualContainerObjects",{})
        if typ=="actionButton":
            link=vc["visualLink"][0]["properties"]
            target=literal(link.get("navigationSection",{}))
            nav.append({"page":name,"action":literal(link["type"]),"target":names.get(target,""),
                        "label":literal(link["tooltip"]),"visual_id":vid})
        if typ=="slicer":
            f=v["query"]["queryState"]["Values"]["projections"][0]["field"]["Column"]
            filters.append({"page":name,"field":f["Expression"]["SourceRef"]["Entity"]+"["+f["Property"]+"]",
                            "sync_group":v["syncGroup"]["groupName"],"mode":literal(v["objects"]["data"][0]["properties"]["mode"])})
        if "visualTooltip" in vc:
            target=literal(vc["visualTooltip"][0]["properties"]["section"])
            tips.append({"page":name,"visual_id":vid,"visual_type":typ,"tooltip_page":names.get(target,"UNKNOWN")})
    for it in page.get("visualInteractions",[]):
        cross.append({"page":name,**it})
def save(filename,rows):
    with (H/filename).open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for f,r in [("navigation_inventory.csv",nav),("filter_inventory.csv",filters),
            ("tooltip_inventory.csv",tips),("cross_filter_inventory.csv",cross)]: save(f,r)
print(f"Exported {len(nav)} actions, {len(filters)} slicers, {len(tips)} tooltip bindings, {len(cross)} interaction rules.")
