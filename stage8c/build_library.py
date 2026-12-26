"""Build DAX library and per-measure files from the editable definitions."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent
out = ROOT / "measures"
out.mkdir(exist_ok=True)
measures = []
for path in sorted((ROOT / "definitions").glob("*.json")):
    measures.extend(json.loads(path.read_text(encoding="utf-8-sig")))
seen = set()
blocks = []
catalog = ["# Measure catalog", "", "Home table for all measures is FactOrders.", ""]
fence = chr(96)*3
for i, (name, expr, fmt, description) in enumerate(measures, 1):
    if name in seen:
        raise ValueError("Duplicate measure: " + name)
    seen.add(name)
    # C is reserved by DAX for R1C1 notation. Use descriptive variable names.
    expr = re.sub(r"\bC\b", "ControlValue", expr)
    expr = re.sub(r"\bT\b", "TreatmentValue", expr)
    if name == "Conversion Z P Value":
        expr = re.sub(r"\bP\b", "PooledRate", expr)
    block = f"    /// {description}\n    MEASURE 'FactOrders'[{name}] =\n        {expr}\n"
    blocks.append(block)
    slug = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")
    (out / f"{slug}.dax").write_text(f"{name} =\n{expr}\n", encoding="utf-8")
    catalog += [f"## {name}", "", description, "", f"Format: {fmt}", "", fence+"dax",
                f"{name} =\n{expr}", fence, ""]
define = "DEFINE\n" + "\n".join(blocks)
(ROOT / "measures.dax").write_text(define + '\nEVALUATE\n    ROW("Launch delivered orders", [Delivered Orders])\n', encoding="utf-8")
(ROOT / "measure_catalog.md").write_text("\n".join(catalog), encoding="utf-8")
(ROOT / "_define.txt").write_text(define, encoding="utf-8")
print(f"Generated {len(measures)} measures.")

