"""Explicitly rebase only the submission copy of the PBIP source paths."""
from pathlib import Path
import argparse
import json
import re

parser = argparse.ArgumentParser()
parser.add_argument("source_root", type=Path)
args = parser.parse_args()
root = args.source_root.resolve()
for rel in ("stage2/processed/orders.csv", "stage2/processed/experiment_assignment.csv",
            "stage4/store_night_calendar.csv", "stage3/final_metrics.csv",
            "stage5/statistical_results.csv"):
    if not (root / rel).is_file():
        raise SystemExit("Missing required local source: " + rel)
if '"' in root.as_posix():
    raise SystemExit("Source path cannot contain a quote.")
model = Path(__file__).resolve().parent / "project/Zippto Night Owl.SemanticModel/model.bim"
data = json.loads(model.read_text(encoding="utf-8"))
count = 0
def update(value):
    global count
    if isinstance(value, str):
        value, n = re.subn(r'pRoot = "[^"]*"', lambda _: 'pRoot = "' + root.as_posix() + '"', value)
        count += n
        return value
    if isinstance(value, list):
        return [update(x) for x in value]
    if isinstance(value, dict):
        return {k: update(v) for k, v in value.items()}
    return value
data = update(data)
if not count:
    raise SystemExit("No source-root expressions found; file unchanged.")
model.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Updated {count} source-root expressions in the submission model.")
