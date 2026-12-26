"""Offline structural validation. Does not execute Power BI or DAX."""
from pathlib import Path
import json,itertools,sys,re
from jsonschema import Draft7Validator
from referencing import Registry,Resource
from referencing.jsonschema import DRAFT7
H=Path(__file__).resolve().parent
reg=json.loads((H.parent/"stage8d/schemas/registry.json").read_text(encoding="utf-8-sig"))
registry=Registry().with_resources((u,Resource.from_contents(s,default_specification=DRAFT7)) for u,s in reg.items()).crawl()
project=H/"project"
report=project/"Zippto Night Owl.Report/definition"
model=json.loads((project/"Zippto Night Owl.SemanticModel/model.bim").read_text(encoding="utf-8"))
tables={t["name"]:t for t in model["model"]["tables"]}
columns={n:{c["name"] for c in t["columns"]} for n,t in tables.items()}
measures={m["name"] for t in tables.values() for m in t.get("measures",[])}
errors=[]; checks=0; counts={"pages":0,"visuals":0,"slicers":0,"buttons":0,"tooltips":0,"drillthrough":0}
pageids={p.name for p in (report/"pages").iterdir() if p.is_dir()}
sync={}
def check(ok,msg):
    global checks
    checks+=1
    if not ok: errors.append(msg)
def fieldcheck(f,where):
    for kind,expr in f.items():
        if kind not in ("Column","Measure"): continue
        t=expr["Expression"]["SourceRef"]["Entity"]; c=expr["Property"]
        check(t in columns and (c in columns[t] if kind=="Column" else c in measures),f"{where}: unknown {t}.{c}")
for path in report.rglob("*.json"):
    d=json.loads(path.read_text(encoding="utf-8-sig")); url=d.get("$schema")
    check(url in reg,f"{path}: unknown schema")
    if url in reg:
        try:
            for e in Draft7Validator(reg[url],registry=registry).iter_errors(d):
                errors.append(f"{path.relative_to(report)}: {list(e.absolute_path)} {e.message[:160]}")
        except Exception as e: errors.append(f"{path}: {e}")
for pid in sorted(pageids):
    folder=report/"pages"/pid
    p=json.loads((folder/"page.json").read_text(encoding="utf-8"));counts["pages"]+=1
    typ=p.get("type")
    if typ=="Tooltip": counts["tooltips"]+=1
    if typ=="Drillthrough":
        counts["drillthrough"]+=1
        fs={f["name"]:f for f in p.get("filterConfig",{}).get("filters",[])}
        for param in p.get("pageBinding",{}).get("parameters",[]):
            key=param.get("boundFilter")
            check(key in fs and fs[key]["field"]==param["fieldExpr"],pid+": drillthrough binding mismatch")
            fieldcheck(param["fieldExpr"],pid)
    visuals={}; boxes=[]
    for path in (folder/"visuals").glob("*/visual.json"):
        d=json.loads(path.read_text(encoding="utf-8")); v=d["visual"]; name=d["name"];visuals[name]=v
        counts["visuals"]+=1
        pos=d["position"]; x,y,w,h=(pos[k] for k in ("x","y","width","height"))
        check(x>=0 and y>=0 and x+w<=p["width"]+.1 and y+h<=p["height"]+.1,f"{pid}/{name}: bounds")
        boxes.append((name,x,y,w,h))
        for role,r in v.get("query",{}).get("queryState",{}).items():
            for proj in r.get("projections",[]): fieldcheck(proj["field"],name)
        if v["visualType"]=="slicer":
            counts["slicers"]+=1
            g=v["syncGroup"]["groupName"]; f=v["query"]["queryState"]["Values"]["projections"][0]["field"]
            if g in sync: check(sync[g]==f,f"Sync group {g} has mixed fields")
            sync[g]=f
        if v["visualType"]=="actionButton":
            counts["buttons"]+=1
            link=v["visualContainerObjects"]["visualLink"][0]["properties"]
            if link["type"]["expr"]["Literal"]["Value"]=="'PageNavigation'":
                target=link["navigationSection"]["expr"]["Literal"]["Value"].strip("'")
                check(target in pageids,f"{name}: missing navigation target")
        tooltip=v.get("visualContainerObjects",{}).get("visualTooltip")
        if tooltip:
            section=tooltip[0]["properties"]["section"]["expr"]["Literal"]["Value"].strip("'")
            check(section in pageids,f"{name}: missing tooltip")
            if section in pageids:
                tp=json.loads((report/"pages"/section/"page.json").read_text(encoding="utf-8"))
                check(tp.get("type")=="Tooltip",f"{name}: target is not a tooltip")
    for a,b in itertools.combinations(boxes,2):
        _,x,y,w,h=a;_,xx,yy,ww,hh=b
        check(not (min(x+w,xx+ww)-max(x,xx)>.1 and min(y+h,yy+hh)-max(y,yy)>.1),f"{pid}: overlap {a[0]} {b[0]}")
    for link in p.get("visualInteractions",[]):
        check(link["source"] in visuals and link["target"] in visuals,f"{pid}: missing interaction endpoint")
meta=json.loads((report/"pages/pages.json").read_text(encoding="utf-8"))
check(set(meta["pageOrder"])==pageids,"page order mismatch")
prior=H.parent/"stage8e/project"
check((project/"Zippto Night Owl.SemanticModel/model.bim").read_bytes()==
      (prior/"Zippto Night Owl.SemanticModel/model.bim").read_bytes(),"Stage 8E semantic model changed")
oldreport=prior/"Zippto Night Owl.Report/definition"
for path in report.rglob("*.json"):
    old=oldreport/path.relative_to(report)
    check(old.exists(),f"New unexpected definition {path.relative_to(report)}")
    if not old.exists(): continue
    current=json.loads(path.read_text(encoding="utf-8")); previous=json.loads(old.read_text(encoding="utf-8"))
    if path.name=="visual.json":
        for key in ("query","visualType","syncGroup"):
            check(current["visual"].get(key)==previous["visual"].get(key),f"{path}: changed {key}")
        check(current.get("filterConfig")==previous.get("filterConfig"),f"{path}: changed filters")
    elif path.name=="page.json":
        check(current==previous,f"{path}: page binding or interaction changed")
check(set(p.relative_to(report) for p in report.rglob("*.json"))==
      set(p.relative_to(oldreport) for p in oldreport.rglob("*.json")),"report file set changed")
base=json.loads((H.parent/"stage8d/project/Zippto Night Owl.SemanticModel/model.bim").read_text(encoding="utf-8"))
base_tables={t["name"]:t for t in base["model"]["tables"]}
check(set(base_tables)==set(tables),"base table set changed")
check(base["model"]["relationships"]==model["model"]["relationships"],"base relationships changed")
for name,t in tables.items():
    bt=base_tables[name]
    check({k:v for k,v in t.items() if k!="measures"}=={k:v for k,v in bt.items() if k!="measures"},name+": base table changed")
    current={m["name"]:m for m in t.get("measures",[])}
    check(len(current)==len(t.get("measures",[])),name+": duplicate measures")
    for m in bt.get("measures",[]): check(current.get(m["name"])==m,name+": changed "+m["name"])
    for m in current.values():
        e=m["expression"]
        if isinstance(e,list): e="\n".join(e)
        qualified=re.findall(r"\b(\w+)\[([^\]]+)\]",e)
        unqualified=re.findall(r"(?<![\w\]])\[([^\]]+)\]",e)
        check(all(a in columns and b in columns[a] for a,b in qualified),m["name"]+": unknown qualified reference")
        check(all(b in measures for b in unqualified),m["name"]+": unknown measure reference")
check(counts["pages"]==14 and counts["tooltips"]==6 and counts["drillthrough"]==2,"page type counts")
result={"checks":checks,"counts":counts,"errors":errors,"desktop_interactions":"NOT RUN","dax_and_m":"NOT RUN"}
(H/"validation").mkdir(exist_ok=True)
(H/"validation/structure.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print(json.dumps({**result,"errors":errors[:12]},indent=2))
if errors: sys.exit(1)
