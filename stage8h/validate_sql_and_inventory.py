"""Execute the 12 saved queries read-only and inventory the existing workspace."""
from pathlib import Path
import csv
import hashlib
import json
import re
import sqlite3
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "validation"
OUT.mkdir(exist_ok=True)
sql = (ROOT / "stage3/queries.sql").read_text(encoding="utf-8-sig")
parts = re.split(r"(?m)^-- Q(\d\d)\s*$", sql)
queries = {int(parts[i]): parts[i+1].strip() for i in range(1, len(parts), 2)}
assert set(queries) == set(range(1, 13))
results = []
with sqlite3.connect((ROOT / "stage3/zippto.sqlite").as_uri() + "?mode=ro", uri=True) as db:
    db.execute("PRAGMA query_only=ON")
    for q, query in sorted(queries.items()):
        actual = pd.read_sql_query(query, db)
        expected = pd.read_csv(ROOT / f"stage3/q{q:02}.csv")
        try:
            pd.testing.assert_frame_equal(actual, expected, check_dtype=False,
                                          rtol=1e-10, atol=1e-7)
            status, detail = "PASS", "Matches saved query result"
        except AssertionError as exc:
            status, detail = "FAIL", str(exc)[:500]
        results.append({"question": q, "status": status, "rows": len(actual),
                        "columns": len(actual.columns), "detail": detail})
        actual.to_csv(OUT / f"q{q:02}_executed.csv", index=False)
pd.DataFrame(results).to_csv(OUT / "sql_query_checks.csv", index=False)

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

with (OUT / "workspace_inventory.csv").open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["relative_path", "extension", "bytes", "sha256"])
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if not path.is_file() or any(x in {".git", "__pycache__", "stage8h",
                                           "Zippto_Night_Owl_Submission"} for x in rel.parts):
            continue
        writer.writerow([rel.as_posix(), path.suffix.lower(), path.stat().st_size, digest(path)])
print(json.dumps(results, indent=2))
if any(r["status"] != "PASS" for r in results):
    raise SystemExit(1)
