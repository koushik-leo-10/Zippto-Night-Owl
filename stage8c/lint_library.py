"""Static checks only. This is not a DAX parser or execution engine."""
from pathlib import Path
import csv,json,re
root=Path(__file__).resolve().parent
defs=[]
for path in sorted((root/"definitions").glob("*.json")):
    defs.extend(json.loads(path.read_text(encoding="utf-8-sig")))
names={x[0] for x in defs}
with (root.parent/"stage8b/column_dictionary.csv").open(encoding="utf-8-sig",newline="") as f:
    cols={(r["Table"],r["Column"]) for r in csv.DictReader(f)}
cols.update(("FrequencyBands",c) for c in ("Band","MinOrders","MaxOrders"))
nov=json.loads((root.parent/"stage5/novelty_tests.json").read_text(encoding="utf-8-sig"))
cols.update(("Stage5Novelty",c) for c in nov)
errors=[]
for name,expr,fmt,desc in defs:
    stack=[]; quoted=False; i=0
    while i<len(expr):
        c=expr[i]
        if quoted:
            if c=='"':
                if i+1<len(expr) and expr[i+1]=='"': i+=1
                else: quoted=False
        elif c=='"': quoted=True
        elif c in "({": stack.append(c)
        elif c in ")}":
            if not stack or "({".index(stack.pop())!=")}".index(c):
                errors.append(name+": mismatched delimiter"); break
        i+=1
    if stack or quoted: errors.append(name+": unclosed delimiter")
    for table,col in re.findall(r"\b(\w+)\[([^\]]+)\]",expr):
        if (table,col) not in cols: errors.append(f"{name}: unknown column {table}[{col}]")
    for ref in re.findall(r"(?<![\w'])\[([^\]]+)\]",expr):
        if ref not in names: errors.append(f"{name}: unknown measure [{ref}]")
out=root/"validation/static_checks.json"
out.write_text(json.dumps({"measures":len(defs),"errors":errors,"scope":"delimiter and reference checks only"},indent=2),encoding="utf-8")
print(f"{len(defs)} measures, {len(errors)} static errors")
if errors:
    print("\n".join(errors)); raise SystemExit(1)

