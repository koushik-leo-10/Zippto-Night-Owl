"""Offline PBIR schema and binding checks. Does not replace Power BI Desktop validation."""
from pathlib import Path
import json,sys,itertools
from jsonschema import Draft7Validator
from referencing import Registry,Resource
from referencing.jsonschema import DRAFT7

here=Path(__file__).resolve().parent
regdata=json.loads((here/"schemas/registry.json").read_text(encoding="utf-8-sig"))
registry=Registry().with_resources((url,Resource.from_contents(s,default_specification=DRAFT7))
                                   for url,s in regdata.items()).crawl()
report=here/"project/Zippto Night Owl.Report/definition"
model=json.loads((here/"project/Zippto Night Owl.SemanticModel/model.bim").read_text(encoding="utf-8"))
tables={t["name"]:t for t in model["model"]["tables"]}
measure_names={m["name"] for t in tables.values() for m in t.get("measures",[])}
errors=[]; files=0; visual_count=0; page_count=0; boxes={}
for path in sorted(report.rglob("*.json")):
    data=json.loads(path.read_text(encoding="utf-8-sig"))
    url=data.get("$schema")
    if not url or url not in regdata:
        errors.append(f"{path}: unregistered schema {url}"); continue
    files+=1
    try:
        for e in Draft7Validator(regdata[url],registry=registry).iter_errors(data):
            errors.append(f"{path.relative_to(report)} /{'/'.join(map(str,e.absolute_path))}: {e.message[:200]}")
    except Exception as e: errors.append(f"{path}: schema resolution {e}")
    if path.name=="page.json": page_count+=1
    if path.name!="visual.json": continue
    visual_count+=1
    pos=data["position"]; x,y,w,h=(pos[k] for k in ("x","y","width","height"))
    if min(x,y,w,h)<0 or x+w>1440.01 or y+h>900.01: errors.append(f"Out of bounds {path}")
    page=path.parents[2].name
    boxes.setdefault(page,[]).append((path.parent.name,x,y,w,h))
    v=data.get("visual",{})
    for role,roledef in v.get("query",{}).get("queryState",{}).items():
        for proj in roledef.get("projections",[]):
            for kind,field in proj["field"].items():
                table=field["Expression"]["SourceRef"]["Entity"]; prop=field["Property"]
                if table not in tables: errors.append(f"Unknown table {table} in {path}"); continue
                allowed={c["name"] for c in tables[table]["columns"]} if kind=="Column" else {m["name"] for m in tables[table].get("measures",[])}
                if prop not in allowed: errors.append(f"Unknown {kind} {table}[{prop}] in {path}")
for page,items in boxes.items():
    for a,b in itertools.combinations(items,2):
        _,x,y,w,h=a; _,xx,yy,ww,hh=b
        if min(x+w,xx+ww)-max(x,xx)>0.1 and min(y+h,yy+hh)-max(y,yy)>0.1:
            errors.append(f"Overlapping visuals on {page}: {a[0]} and {b[0]}")
if page_count!=6: errors.append(f"Expected six pages, got {page_count}")
result={"schema_files_checked":files,"pages":page_count,"visuals_including_headers":visual_count,
        "model_tables":len(tables),"measures":len(measure_names),"errors":errors,
        "desktop_rendering":"NOT RUN","dax_execution":"NOT RUN","power_query_execution":"NOT RUN"}
(here/"validation/pbir_checks.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print(f"PBIR schema/binding checks: {files} files, {page_count} pages, {visual_count} visuals, {len(errors)} errors")
for e in errors[:20]: print(e)
if errors: sys.exit(1)

