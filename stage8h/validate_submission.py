"""Check the assembled submission against its source manifest."""
from pathlib import Path
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "Zippto_Night_Owl_Submission"
with (DEST / "09_Validation_and_QA/deliverable_manifest.csv").open(
        encoding="utf-8-sig", newline="") as f:
    manifest = list(csv.DictReader(f))
checks = []
def check(name, ok, detail):
    checks.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()
missing, mismatched = [], []
for row in manifest:
    target, source = DEST / row["submission_path"], ROOT / row["source_path"]
    if not target.is_file() or not source.is_file():
        missing.append(row["submission_path"])
    elif row["action"] == "Copy" and sha(target) != sha(source):
        mismatched.append(row["submission_path"])
check("Manifest files exist", not missing, f"{len(manifest)} entries, {len(missing)} missing")
check("Copied files match source", not mismatched, f"{len(mismatched)} mismatches")
notebooks = list(DEST.rglob("*.ipynb"))
check("Notebook outputs removed", all(not cell.get("outputs") for p in notebooks
      for cell in json.loads(p.read_text(encoding="utf-8"))["cells"]
      if cell.get("cell_type") == "code"), f"{len(notebooks)} notebooks")
check("No record-level data bundles", not list(DEST.rglob("*.parquet")) and
      not any(p.name in {"orders.csv", "customers.csv", "experiment_assignment.csv"}
              for p in DEST.rglob("*")), "No raw order or customer files or parquet")
check("PBIP present", (DEST / "05_PowerBI/project/Zippto Night Owl.pbip").is_file(),
      "Project definition exists")
check("No PBIX claim", not list(DEST.rglob("*.pbix")), "No PBIX found")
check("Folder structure", len([p for p in DEST.iterdir() if p.is_dir()]) == 10,
      "Ten submission sections")
result = {"scope": "Local file integrity and package checks", "checks": checks}
(ROOT / "stage8h/validation/submission_checks.json").write_text(
    json.dumps(result, indent=2), encoding="utf-8")
print(f"{sum(c['status']=='PASS' for c in checks)}/{len(checks)} submission checks passed")
if any(c["status"] != "PASS" for c in checks):
    raise SystemExit(1)
