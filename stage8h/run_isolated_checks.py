"""Re-run existing validators on an isolated copy, never on prior deliverables."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TASKS = [
    "stage8b/validate_architecture.py",
    "stage8b/validate_relationships.py",
    "stage8c/lint_library.py",
    "stage8c/validate_metrics.py",
    "stage8f/validate_structure.py",
    "stage8f/validate_source.py",
    "stage8g/validate_package.py",
]


def main():
    out = HERE / "validation"
    out.mkdir(exist_ok=True)
    results = []
    # A short workspace-local path avoids Windows MAX_PATH in nested PBIR files.
    with tempfile.TemporaryDirectory(prefix="q", dir=HERE) as temp:
        dest = Path(temp)
        for name in ("stage1", "stage2", "stage3", "stage4", "stage5",
                     "stage8b", "stage8c", "stage8d", "stage8e", "stage8f",
                     "stage8g", "output"):
            shutil.copytree(ROOT / name, dest / name)
        for path in ROOT.glob("stage*.py"):
            shutil.copy2(path, dest / path.name)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
        for task in TASKS:
            start = time.monotonic()
            try:
                run = subprocess.run([sys.executable, "-B", task], cwd=dest, env=env,
                                     capture_output=True, text=True, encoding="utf-8",
                                     errors="replace", timeout=600)
                code = run.returncode
                # Keep only short summaries, avoiding source records in logs.
                tail = "\n".join((run.stdout + "\n" + run.stderr).splitlines()[-8:])
            except subprocess.TimeoutExpired:
                code, tail = -1, "Timed out"
            results.append({"task": task, "exit_code": code,
                            "seconds": round(time.monotonic() - start, 2),
                            "summary": tail})
            print(task, code, flush=True)
        for source, target in (
            ("stage8c/validation/reconciliation.csv", "dax_reconciliation_pending.csv"),
            ("stage8f/validation/structure.json", "pbip_structure.json"),
            ("stage8f/validation/source_filter_tests.csv", "source_filter_tests.csv"),
            ("stage8g/qa_results.json", "stage8g_static_checks.json"),
            ("stage8b/validation/python_checks.csv", "architecture_checks.csv"),
            ("stage8b/validation/relationship_checks.csv", "relationship_checks.csv"),
        ):
            if (dest / source).is_file():
                shutil.copy2(dest / source, out / target)
    (out / "isolated_checks.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if any(r["exit_code"] != 0 for r in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
