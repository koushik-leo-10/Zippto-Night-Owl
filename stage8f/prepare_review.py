"""Create a separate Stage 8F project with presentation-only edits."""
from pathlib import Path
import json,shutil,re,argparse
H=Path(__file__).resolve().parent
src=H.parent/"stage8e/project"
parser=argparse.ArgumentParser()
parser.add_argument("--output",type=Path,default=H/"project")
dst=parser.parse_args().output.resolve()
if dst.exists(): raise SystemExit("Refusing to overwrite existing Stage 8F project")
shutil.copytree(src,dst)
P=dst/"Zippto Night Owl.Report/definition/pages"
model=json.loads((dst/"Zippto Night Owl.SemanticModel/model.bim").read_text(encoding="utf-8"))
ms={m["name"]:m["expression"] for t in model["model"]["tables"] for m in t.get("measures",[])}
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def lit(s): return {"expr":{"Literal":{"Value":s}}}
def txt(s): return lit("'"+s.replace("'","''")+"'")
def col(s): return {"solid":{"color":txt(s)}}
def val(o): return o.get("expr",{}).get("Literal",{}).get("Value","").strip("'")
def title(v):
    p=v.get("visualContainerObjects",{}).get("title",[{}])[0].get("properties",{}).get("text",{})
    s=val(p)
    if s: return s
    m=p.get("expr",{}).get("Measure",{}).get("Property")
    if m:
        e=ms.get(m,"")
        match=re.match(r'"([^"]+)"',e)
        if match: return match.group(1).replace(" · "," ")
    return ""
log=[]
def record(page,vid,change): log.append({"page":page,"visual":vid,"change":change})
for pp in P.glob("*/page.json"):
    page=read(pp); name=page["displayName"]
    paths=list((pp.parent/"visuals").glob("*/visual.json"))
    docs={p:read(p) for p in paths}
    # Read order follows the visible page, with navigation before filters and data.
    for order,(p,d) in enumerate(sorted(docs.items(),key=lambda x:(x[1]["position"]["y"],x[1]["position"]["x"])),1):
        v=d["visual"]; typ=v["visualType"]; pos=d["position"]; vc=v.setdefault("visualContainerObjects",{})
        label=title(v)
        pos["tabOrder"]=order*1000
        if typ=="textbox":
            if name=="Executive Overview" and pos["y"]>500:
                pars=v["objects"]["general"][0]["properties"]["paragraphs"]
                pars[0]["textRuns"][0]["value"]="Full-launch snapshot · fixed"
                pars[1]["textRuns"][0]["value"]="Night contribution was −₹631,513 after fixed costs. This snapshot does not change with filters."
                pos["y"]=716;pos["height"]=171
                record(name,d["name"],"Clarified fixed full-launch annotation and aligned its grid.")
        else:
            if typ=="actionButton":
                link=vc.get("visualLink",[{}])[0].get("properties",{})
                label=val(link.get("tooltip",{}))
                description="Button: "+label
            elif typ=="slicer":
                header=v.get("objects",{}).get("header",[{}])[0].get("properties",{})
                label=val(header.get("text",{}))
                description="Filter: "+label
            else:
                fields=[]
                for role in v.get("query",{}).get("queryState",{}).values():
                    for proj in role.get("projections",[]):
                        fields.extend(x.get("Property","") for x in proj["field"].values())
                description=(label or typ)+". "+", ".join(fields)
            vc.setdefault("general",[{"properties":{}}])[0]["properties"]["altText"]=txt(description[:250])
            if typ not in ("actionButton","slicer") and "title" in vc:
                tp=vc["title"][0]["properties"]
                tp.update({"fontFamily":txt("Segoe UI Semibold"),"fontSize":lit("11D" if typ=="cardVisual" else "12D"),
                           "fontColor":col("#0A0F1E"),"bold":lit("true")})
            if typ=="cardVisual":
                sz="18D" if page.get("type")=="Tooltip" else "22D"
                obj=v.setdefault("objects",{})
                obj["value"]=[{"properties":{"fontSize":lit(sz),"fontColor":col("#0A0F1E")},"selector":{"id":"default"}}]
                obj["label"]=[{"properties":{"show":lit("false")},"selector":{"id":"default"}}]
                record(name,d["name"],"Standardized card typography and accessible description.")
            if typ in ("clusteredBarChart","clusteredColumnChart","lineChart","waterfallChart"):
                dp=v.get("objects",{}).get("dataPoint")
                if dp:
                    raw=json.dumps(dp)
                    if "Interactive Margin Color" in raw and "Night margin per order by city" in label:
                        v["objects"]["dataPoint"]=[{"properties":{"defaultColor":col("#475569")}}]
                        record(name,d["name"],"Removed all-period margin colour from night-only chart. Neutral marks preserve the zero-axis comparison.")
                    elif "Interactive Margin Color" in raw and name=="Experiment and Growth":
                        v["objects"]["dataPoint"]=[{"properties":{"defaultColor":col("#007E75")}}]
                        record(name,d["name"],"Removed operational margin colour from the experiment-specific contribution chart.")
                    else:
                        def replace_teal(obj):
                            if isinstance(obj,dict):
                                for k,x in obj.items(): obj[k]=replace_teal(x)
                            elif isinstance(obj,list): obj=[replace_teal(x) for x in obj]
                            elif obj=="'#00C4B4'": return "'#007E75'"
                            return obj
                        v["objects"]["dataPoint"]=replace_teal(dp)
            if name=="Experiment and Growth" and typ=="cardVisual" and label in ("Lift CI low","Lift CI high","Holm p-value"):
                new={"Lift CI low":"95% lift · low","Lift CI high":"95% lift · high","Holm p-value":"Holm-adjusted p"}[label]
                vc["title"][0]["properties"]["text"]=txt(new)
                record(name,d["name"],"Clarified statistical card label.")
            if name=="Executive Overview" and pos["y"]==394:
                pos["y"]=392;pos["height"]=312
            if name=="Executive Overview" and typ=="tableEx":
                pos["y"]=716;pos["height"]=312
            if name=="Executive Overview" and label.startswith("Night − Day margin / order"):
                vc["title"][0]["properties"]["text"]=txt("Night − Day margin/order")
            record(name,d["name"],"Added accessible description and reading order.")
        write(p,d)
from demand_layout import apply as align_demand
for vid in align_demand(dst):
    record("Demand and Revenue",vid,"Reflowed into a two-row grid with taller chart areas.")
(dst.parent/"change_log.json").write_text(json.dumps(log,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"Created {dst}. Presentation edits only.")
