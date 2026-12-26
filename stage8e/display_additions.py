"""Display-only additions for Stage 8E. Run once on a freshly authored project."""
from pathlib import Path
import json,uuid

def apply(dest):
    dest=Path(dest)
    report=dest/"Zippto Night Owl.Report/definition/pages"
    mp=dest/"Zippto Night Owl.SemanticModel/model.bim"
    def read(p): return json.loads(p.read_text(encoding="utf-8"))
    def write(p,v): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    def uid(s): return uuid.uuid5(uuid.NAMESPACE_URL,"zippto-stage8e/"+s).hex[:20]
    def field(t,c,kind="Column"): return {kind:{"Expression":{"SourceRef":{"Entity":t}},"Property":c}}
    def lit(s): return {"expr":{"Literal":{"Value":s}}}
    def txt(s): return lit("'"+s.replace("'","''")+"'")
    def color(s): return {"solid":{"color":txt(s)}}
    m=read(mp)
    fact=next(t for t in m["model"]["tables"] if t["name"]=="FactOrders")
    fact["measures"]=[x for x in fact["measures"] if not x["name"].startswith("Interactive City Store ") and not x["name"].startswith("Interactive Chart Title ") and x["name"] not in ("Night vs Day AOV Difference","Night vs Day Margin per Order Difference")]
    def add(n,e,fmt):
        fact["measures"].append({"name":n,"expression":e,"formatString":fmt,
          "description":"Stage 8E display only; preserves base metric definitions.",
          "lineageTag":str(uuid.uuid5(uuid.NAMESPACE_URL,"zippto-stage8e/"+n))})
    wrappers={}
    for base in ["Delivered Orders","Net GMV","Contribution Margin","Contribution Margin per Order","On-Time Delivery Percentage"]:
        n="Interactive City Store "+base
        add(n,'IF(SELECTEDVALUE(DimStore[city]) IN VALUES(DimCity[City]), ['+base+'], BLANK())',
            next(x["formatString"] for x in fact["measures"] if x["name"]==base))
        wrappers[base]=n
    for n,base in [("Night vs Day AOV Difference","Average Order Value"),
                    ("Night vs Day Margin per Order Difference","Contribution Margin per Order")]:
        expr=('VAR NightValue = CALCULATE(['+base+'], REMOVEFILTERS(DimTime[Period]), DimTime[Period] = "Night") '
              'VAR DayValue = CALCULATE(['+base+'], REMOVEFILTERS(DimTime[Period]), DimTime[Period] = "Day") '
              'RETURN IF(NOT ISBLANK(NightValue) && NOT ISBLANK(DayValue), NightValue - DayValue, BLANK())')
        add(n,expr,"₹#,0.00")
    write(mp,m)
    for p in report.glob("*/page.json"):
        d=read(p)
        if d["displayName"]=="City detail":
            for vpath in (p.parent/"visuals").glob("*/visual.json"):
                v=read(vpath)
                if v["visual"]["visualType"]!="tableEx": continue
                for proj in v["visual"]["query"]["queryState"]["Values"]["projections"]:
                    f=proj["field"].get("Measure")
                    if f and f["Property"] in wrappers:
                        new=wrappers[f["Property"]]; f["Property"]=new
                        proj["queryRef"]="FactOrders."+new; proj["nativeQueryRef"]=new
                write(vpath,v)
        if d["displayName"]=="Executive Overview":
            for vpath in (p.parent/"visuals").glob("*/visual.json"):
                v=read(vpath)
                if v["visual"]["visualType"]=="textbox" and v["position"]["y"]>500:
                    v["position"]["height"]=175
                    write(vpath,v)
            for i,(n,label) in enumerate([("Night vs Day AOV Difference","Night − Day AOV · INR"),
                              ("Night vs Day Margin per Order Difference","Night − Day margin / order · INR")]):
                name=uid("compare/"+n)
                v={"$schema":"https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
                   "name":name,"position":{"x":24+i*220,"y":893,"width":214,"height":135,"z":600000+i,"tabOrder":600000+i},
                   "visual":{"visualType":"cardVisual","query":{"queryState":{"Data":{"projections":[
                       {"field":field("FactOrders",n,"Measure"),"queryRef":"FactOrders."+n,"nativeQueryRef":n}]}}},
                       "visualContainerObjects":{"title":[{"properties":{"show":lit("true"),"text":txt(label),
                               "fontColor":color("#0A0F1E")}}],
                             "background":[{"properties":{"show":lit("true"),"color":color("#FFFFFF")}}]}}}
                write(p.parent/"visuals"/name/"visual.json",v)


    # Preserve each chart's original analytical title while adding filter context.
    source=Path(__file__).resolve().parent.parent/"stage8d/project/Zippto Night Owl.Report/definition/pages"
    for vp in report.glob("*/visuals/*/visual.json"):
        v=read(vp)
        if v["visual"]["visualType"]!="lineChart": continue
        original=source/vp.parents[2].name/"visuals"/vp.parent.name/"visual.json"
        if not original.exists(): continue
        ov=read(original)
        raw=ov["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"]["expr"]["Literal"]["Value"]
        label=raw[1:-1].replace("''","'")
        n="Interactive Chart Title "+vp.parent.name
        add(n,'"'+label.replace('"','""')+' · " & [Interactive Scope Label]',"General")
        v["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"]={"expr":field("FactOrders",n,"Measure")}
        write(vp,v)
    write(mp,m)
