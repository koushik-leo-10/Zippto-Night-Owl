"""Run the optional Stage 6 tests on a temporary copy."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix="q", dir=HERE) as temp:
    dest = Path(temp) / "dashboard"
    shutil.copytree(HERE.parent / "dashboard", dest,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    run = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
                         cwd=dest, capture_output=True, text=True, encoding="utf-8",
                         errors="replace", timeout=300,
                         env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
result = {"scope": "Streamlit automated tests on temporary copy",
          "exit_code": run.returncode,
          "summary": "\n".join((run.stdout + "\n" + run.stderr).splitlines()[-10:])}
(HERE / "validation/streamlit_tests.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(result["summary"])
raise SystemExit(run.returncode)
