"""Static UI, model and accessibility audit. No Power BI engine is invoked."""
from pathlib import Path
import json,csv,re,collections,hashlib
import pandas as pd
H=Path(__file__).resolve().parent
P=H/"project"
R=P/"Zippto Night Owl.Report/definition/pages"
M=json.loads((P/"Zippto Night Owl.SemanticModel/model.bim").read_text(encoding="utf-8"))
V=H/"validation"; V.mkdir(exist_ok=True)
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def lit(x): return x.get("expr",{}).get("Literal",{}).get("Value","").strip("'")
def dumpcsv(path,rows):
    if not rows: return
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
measures={m["name"]:m for t in M["model"]["tables"] for m in t.get("measures",[])}
def find_measures(o):
    found=set()
    if isinstance(o,dict):
        if "Measure" in o and isinstance(o["Measure"],dict):
            found.add(o["Measure"].get("Property",""))
        for v in o.values(): found.update(find_measures(v))
    elif isinstance(o,list):
        for v in o: found.update(find_measures(v))
    return found
def label(v):
    vc=v.get("visualContainerObjects",{})
    t=vc.get("title",[{}])[0].get("properties",{}).get("text",{})
    if lit(t): return lit(t)
    ms=find_measures(t)
    if ms:
        e=measures[next(iter(ms))]["expression"]
        m=re.match(r'"([^"]+)"',e)
        if m:return m.group(1).strip(" ·")
    if v["visualType"]=="actionButton":
        return lit(vc["visualLink"][0]["properties"]["tooltip"])
    if v["visualType"]=="slicer":
        return lit(v["objects"]["header"][0]["properties"]["text"])
    return v["visualType"]
def luminance(h):
    a=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    a=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a]
    return .2126*a[0]+.7152*a[1]+.0722*a[2]
def contrast(a,b):
    x,y=sorted([luminance(a),luminance(b)])
    return (y+.05)/(x+.05)
rows=[]; page_rows=[]; used=set(); warnings=[]
for pp in sorted(R.glob("*/page.json")):
    page=read(pp); name=page["displayName"]; typ=page.get("type","Main")
    vs=[read(p) for p in (pp.parent/"visuals").glob("*/visual.json")]
    types=collections.Counter(v["visual"]["visualType"] for v in vs)
    content=0; missing_alt=0
    for d in vs:
        v=d["visual"]; p=d["position"]; t=v["visualType"]; vc=v.get("visualContainerObjects",{})
        refs=find_measures(v);used.update(refs)
        alt=bool(lit(vc.get("general",[{}])[0].get("properties",{}).get("altText",{})))
        if t!="textbox" and not alt: missing_alt+=1
        title=label(v)
        if t not in ("textbox","actionButton","slicer"): content+=1
        q=v.get("query",{}).get("queryState",{})
        fields=[proj["queryRef"] for role in q.values() for proj in role.get("projections",[])]
        rows.append({"page":name,"page_type":typ,"visual_id":d["name"],"type":t,"title":title,
           "x":p["x"],"y":p["y"],"width":p["width"],"height":p["height"],
           "tab_order":p.get("tabOrder",""),"alt_text":alt,"fields":"; ".join(fields),
           "measures":"; ".join(sorted(refs)),"tooltip":bool(vc.get("visualTooltip"))})
        if typ=="Main" and t in ("lineChart","clusteredColumnChart","clusteredBarChart") and p["height"]<240:
            warnings.append({"page":name,"visual":title,"risk":"Compact chart height","detail":str(p["height"])+" px; verify axis labels in Desktop"})
        if typ=="Main" and title=="Orders by IST hour" and p["width"]<500:
            warnings.append({"page":name,"visual":title,"risk":"Dense hourly axis","detail":"24 hours in "+str(p["width"])+" px; verify label sampling in Desktop"})
    page_rows.append({"page":name,"type":typ,"visuals":len(vs),"data_visuals":content,
                      "slicers":types["slicer"],"buttons":types["actionButton"],"missing_alt_text":missing_alt,
                      "cross_filter_rules":len(page.get("visualInteractions",[]))})
direct=used.copy()
todo=list(used)
while todo:
    n=todo.pop()
    if n not in measures: continue
    e=measures[n]["expression"]
    if isinstance(e,list):e="\n".join(e)
    refs=set(re.findall(r"(?<![\w\]])\[([^\]]+)\]",e)) & set(measures)
    for x in refs-used: used.add(x);todo.append(x)
usage=[]
for n,m in sorted(measures.items()):
    e=m["expression"];e="\n".join(e) if isinstance(e,list) else e
    funcs=sorted(set(re.findall(r"\b(FILTER|SUMX|COUNTX|CALCULATETABLE|RANKX|DISTINCTCOUNT|NORM\.S\.DIST|CONCATENATEX)\s*\(",e,re.I)))
    usage.append({"measure":n,"usage":"visual" if n in direct else "dependency" if n in used else "not referenced by report",
                  "review_functions":"; ".join(funcs),"expression_chars":len(e)})
edges=collections.defaultdict(list)
for r in M["model"]["relationships"]:
    if r.get("isActive",True): edges[r["toTable"]].append(r["fromTable"])
paths=[]
for start in sorted(edges):
    counts=collections.Counter()
    def visit(n,seen):
        for child in edges.get(n,[]):
            if child in seen: continue
            counts[child]+=1;visit(child,seen|{child})
    visit(start,{start})
    for end,count in counts.items():paths.append({"from":start,"to":end,"active_paths":count})
contrast_rows=[]
for fg,bg,role in [("#FFFFFF","#0A0F1E","header text"),("#C7D0DD","#0A0F1E","header subtitle"),
                    ("#FFFFFF","#263349","navigation text"),("#0A0F1E","#FF5722","active navigation text"),
                    ("#00C4B4","#FFFFFF","original teal mark"),("#007E75","#FFFFFF","review teal mark"),
                    ("#FF5722","#FFFFFF","orange mark"),("#FF4C4C","#FFFFFF","negative mark"),
                    ("#334155","#FFFFFF","body text")]:
    ratio=contrast(fg,bg)
    contrast_rows.append({"role":role,"foreground":fg,"background":bg,"ratio":round(ratio,2),
                          "normal_text_4_5":ratio>=4.5,"non_text_3":ratio>=3})
cardinal=[]
sources={"FactOrders":"orders.csv","FactRefunds":"refunds.csv","FactAssignment":"experiment_assignment.csv",
         "DimCustomer":"customers.csv","DimStore":"stores.csv","DimRider":"riders.csv"}
for table,file in sources.items():
    frame=pd.read_csv(H.parent/"stage2/processed"/file)
    for c in frame.columns:
        cardinal.append({"table":table,"source_column":c,"rows":len(frame),"distinct":frame[c].nunique(dropna=False)})
part=[]
for t in M["model"]["tables"]:
    exprs=[p.get("source",{}).get("expression","") for p in t.get("partitions",[])]
    texts=["\n".join(e) if isinstance(e,list) else e for e in exprs]
    part.append({"table":t["name"],"columns":len(t["columns"]),"measures":len(t.get("measures",[])),
                 "partition_expression_chars":sum(len(e) for e in texts),
                 "csv_document_mentions":sum(e.count("Csv.Document") for e in texts)})
summary={"tables":len(M["model"]["tables"]),"columns":sum(len(t["columns"]) for t in M["model"]["tables"]),
         "measures":len(measures),"direct_visual_measures":len(direct & set(measures)),
         "reachable_measures":len(used & set(measures)),"unreferenced_measures":sum(r["usage"]=="not referenced by report" for r in usage),
         "relationships":len(M["model"]["relationships"]),"multiple_active_paths":sum(r["active_paths"]>1 for r in paths),
         "visuals":len(rows),"missing_alt_text_nontextbox":sum(r["missing_alt_text"] for r in page_rows),
         "semantic_model_unchanged":(P/"Zippto Night Owl.SemanticModel/model.bim").read_bytes()==
             (H.parent/"stage8e/project/Zippto Night Owl.SemanticModel/model.bim").read_bytes(),
         "runtime_performance":"NOT RUN","rendering":"NOT RUN"}
for n,rr in [("visual_audit",rows),("page_audit",page_rows),("measure_usage",usage),("relationship_paths",paths),
             ("contrast",contrast_rows),("source_cardinality",cardinal),("partition_complexity",part),("layout_warnings",warnings)]:
    dumpcsv(V/(n+".csv"),rr)
(V/"model_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
print(json.dumps(summary,indent=2))
print("Layout warnings:",len(warnings))
