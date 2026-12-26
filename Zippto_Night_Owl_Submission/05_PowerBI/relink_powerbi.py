"""Rebind the Power BI semantic model pRoot parameter to a local path or HTTPS base URL."""
from pathlib import Path
import argparse
import json
import re

REQUIRED_FILES = (
    "stage2/processed/orders.csv",
    "stage2/processed/experiment_assignment.csv",
    "stage4/store_night_calendar.csv",
    "stage3/final_metrics.csv",
    "stage5/statistical_results.csv",
)

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Set the pRoot Power Query parameter in Zippto Night Owl.SemanticModel/model.bim."
    )
    parser.add_argument(
        "source_root",
        help="Local folder path (e.g. E:/India AI Open) or HTTPS base URL (e.g. https://storage.example.com/zippto).",
    )
    args = parser.parse_args()

    raw_target = args.source_root.strip().rstrip("/\\")
    if '"' in raw_target:
        raise SystemExit("Source path or URL cannot contain a double quote.")

    is_web = raw_target.lower().startswith(("https://", "http://"))
    if is_web:
        new_root = raw_target
    else:
        root = Path(raw_target).resolve()
        for rel in REQUIRED_FILES:
            if not (root / rel).is_file():
                raise SystemExit(f"Missing required local source: {root / rel}")
        new_root = root.as_posix()

    model = Path(__file__).resolve().parent / "project/Zippto Night Owl.SemanticModel/model.bim"
    data = json.loads(model.read_text(encoding="utf-8"))

    updated = 0
    # 1. Update shared pRoot parameter in model.expressions (current format)
    for expr in data.get("model", {}).get("expressions", []):
        if expr.get("name") == "pRoot":
            param_line = (
                f'"{new_root}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
            )
            expr["expression"] = [param_line]
            updated += 1

    # 2. Fallback: update any legacy inline pRoot = "..." definitions if present
    def update_inline(value):
        nonlocal updated
        if isinstance(value, str):
            value, n = re.subn(
                r'pRoot = "[^"]*"',
                lambda _: f'pRoot = "{new_root}"',
                value,
            )
            updated += n
            return value
        if isinstance(value, list):
            return [update_inline(x) for x in value]
        if isinstance(value, dict):
            return {k: update_inline(v) for k, v in value.items()}
        return value

    if updated == 0:
        data = update_inline(data)

    if updated == 0:
        raise SystemExit("No pRoot parameter or inline source-root expression found; file unchanged.")

    model.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Updated pRoot ({updated} target(s)) to: {new_root}")

if __name__ == "__main__":
    main()
