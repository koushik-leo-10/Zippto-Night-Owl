"""Create labelled SVG design references from the Stage 8F PBIR layout."""
from pathlib import Path
import json,html,textwrap,csv
H=Path(__file__).resolve().parent
P=H.parent/"stage8f/project/Zippto Night Owl.Report/definition/pages"
OUT=H/"figma/references";OUT.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
model=read(H.parent/"stage8f/project/Zippto Night Owl.SemanticModel/model.bim")
measures={m["name"]:m["expression"] for t in model["model"]["tables"] for m in t.get("measures",[])}
order=["Executive Overview","Demand and Revenue","Unit Economics","Customer Behaviour","Delivery Operations","Experiment and Growth"]
def esc(s):return html.escape(str(s),quote=True)
def literal(x):return x.get("expr",{}).get("Literal",{}).get("Value","").strip("'")
def title(v):
    vc=v.get("visualContainerObjects",{})
    t=vc.get("title",[{}])[0].get("properties",{}).get("text",{})
    if literal(t):return literal(t)
    name=t.get("expr",{}).get("Measure",{}).get("Property")
    if name:
        s=measures[name]
        if s.startswith('"'):return s.split('"',2)[1].strip(" ·")
    if v["visualType"]=="actionButton":return literal(vc["visualLink"][0]["properties"]["tooltip"])
    if v["visualType"]=="slicer":return literal(v["objects"]["header"][0]["properties"]["text"])
    if v["visualType"]=="textbox":
        return v["objects"]["general"][0]["properties"]["paragraphs"][0]["textRuns"][0]["value"]
    return v["visualType"]
manifest=[]
for pp in P.glob("*/page.json"):
    page=read(pp)
    if page.get("type") or page["displayName"] not in order:continue
    name=page["displayName"];num=order.index(name)+1
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1092" viewBox="0 0 1440 1092">',
         '<rect width="1440" height="1092" fill="#F2F5F8"/>',
         '<g font-family="Segoe UI,Arial,sans-serif">']
    def rect(x,y,w,h,fill,stroke="#DCE2EA",r=8):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>')
    def text(x,y,s,size=14,fill="#0A0F1E",weight="normal"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(s)}</text>')
    vs=[read(f) for f in (pp.parent/"visuals").glob("*/visual.json")]
    for d in sorted(vs,key=lambda a:(a["position"]["z"],a["position"]["y"],a["position"]["x"])):
        v=d["visual"];t=v["visualType"];p=d["position"];x,y,w,h=(p[k] for k in ("x","y","width","height"))
        label=title(v)
        manifest.append({"page":name,"visual":d["name"],"type":t,"title":label,"x":x,"y":y,"width":w,"height":h})
        if t=="textbox" and y<100:
            rect(x,y,w,h,"#0A0F1E","#0A0F1E");text(x+20,y+36,"Zippto / Night Owl     ·     "+name,25,"#FFFFFF","bold")
            text(x+20,y+62,"Launch performance · IST",14,"#C7D0DD");continue
        if t=="actionButton":
            active=literal(v["objects"]["fill"][1]["properties"]["fillColor"]["solid"]["color"])=="#FF5722"
            rect(x,y,w,h,"#FF5722" if active else "#263349","none",7)
            text(x+10,y+27,label,13,"#0A0F1E" if active else "#FFFFFF","bold");continue
        if t=="slicer":
            rect(x,y,w,h,"#FFFFFF");text(x+12,y+24,label,14,"#0A0F1E","bold")
            rect(x+12,y+36,w-24,40,"#F2F5F8");text(x+20,y+61,"Select range" if label=="Date range" else "Select value",13,"#475569");continue
        if t=="textbox":
            rect(x,y,w,h,"#FFFFFF");text(x+12,y+24,label[:int(w/8)],14,"#0A0F1E","bold")
            text(x+12,y+46,"Scope note",12,"#475569");continue
        rect(x,y,w,h,"#FFFFFF")
        size=14 if t=="cardVisual" else 15
        for i,line in enumerate(textwrap.wrap(label,width=max(15,int((w-24)/8)))[:2]):
            text(x+12,y+23+i*18,line,size,"#0A0F1E","bold")
        if t=="cardVisual":
            text(x+12,y+h-24,"Value · DAX pending",12,"#475569")
        else:
            text(x+12,y+65,t.replace("Chart"," chart").replace("Ex"," table"),12,"#475569")
            if h>150:
                svg.append(f'<path d="M {x+24} {y+h-42} H {x+w-24} M {x+24} {y+82} V {y+h-42}" fill="none" stroke="#DCE2EA"/>')
                text(x+34,y+h-23,"Schematic plot area",12,"#475569")
    text(24,1080,"FIGMA DESIGN REFERENCE · schematic layout · no Power BI rendering",14,"#475569","bold")
    svg.append("</g></svg>")
    (OUT/f"{num:02d}_{name.lower().replace(' ','_')}.svg").write_text("\n".join(svg),encoding="utf-8")
with (H/"figma/layout_manifest.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(manifest[0]));w.writeheader();w.writerows(manifest)
print("Created six schematic SVG references.")
