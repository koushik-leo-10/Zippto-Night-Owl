"""Compare extracted originals to the supplied archive and brief, read-only."""
from pathlib import Path
from zipfile import ZipFile
import argparse
import hashlib
import json
from pypdf import PdfReader

parser = argparse.ArgumentParser()
parser.add_argument("--archive", default="E:/AccioJob Hackathon.zip")
parser.add_argument("--brief", default="E:/Problem Overview.pdf")
args = parser.parse_args()
root = Path(__file__).resolve().parent.parent
checks = []
def digest(data):
    return hashlib.sha256(data).hexdigest()
with ZipFile(args.archive) as z:
    for member in z.infolist():
        if member.is_dir():
            continue
        local = root / "stage1/original" / member.filename
        ok = local.is_file() and digest(local.read_bytes()) == digest(z.read(member))
        checks.append({"item": member.filename, "status": "PASS" if ok else "FAIL"})
reader = PdfReader(args.brief)
text = "\n\n".join(f"Page {i+1}\n{p.extract_text()}" for i, p in enumerate(reader.pages))
ok = text == (root / "stage1/problem_overview_text.txt").read_text(encoding="utf-8")
checks.append({"item": "Brief extracted text", "status": "PASS" if ok else "FAIL"})
out = root / "stage8h/validation/originals_checks.json"
out.write_text(json.dumps(checks, indent=2), encoding="utf-8")
print(f"{sum(c['status']=='PASS' for c in checks)}/{len(checks)} original checks passed")
if any(c["status"] != "PASS" for c in checks):
    raise SystemExit(1)
