"""Kiểm tra dấu vân tay và tái lập nghiên cứu mà không ghi đè bản đã khóa."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "artifacts"
FINAL = "devcare-handoff-20261215"
if not __debug__:
    raise RuntimeError("Cần bật assert. Hãy bỏ tùy chọn -O.")

def check(folder):
    total = 0
    for d in sorted(folder.iterdir()):
        if not d.is_dir():
            continue
        for name in ("frozen.json", "manifest.json", "SHA256.json"):
            file = d / name
            if not file.exists():
                continue
            data = json.loads(file.read_bytes())
            for key, expected in data.get("sha256", data).items():
                p = d / key
                if key == "../../DevCare-BE/config/risk-policy.json":
                    p = ROOT.parent / "sources" / "risk-policy-before.json"
                elif key == "../../DevCare-BE/config/review-budget.json":
                    p = ROOT / FINAL / "review-budget.json"
                elif key.startswith("../../DevCare-BE/src/"):
                    print("External BE source, excluded:", key)
                    continue
                if key == "sources.json" and folder != ROOT:
                    def sources(path):
                        return {k.replace("\\","/"):v for k,v in json.loads(path.read_bytes()).items()}
                    assert sources(p) == sources(ROOT / FINAL / key), p
                else:
                    assert hashlib.sha256(p.read_bytes()).hexdigest() == expected, p
                total += 1
    return total

print("SHA-256:", check(ROOT), flush=True)
with tempfile.TemporaryDirectory(prefix="devcare-") as temp:
    work = Path(temp)
    for folder in (FINAL, "c4-students-20261215", "c4-reference-20261215",
                   "devcare-reviewer-20261215", "devcare-four-20261215",
                   "devcare-c4-context-20261215"):
        shutil.copytree(ROOT/folder, work/folder,
                        ignore=shutil.ignore_patterns("node_modules", "gitdata", ".deps", "__pycache__"))
    for cmd in ([sys.executable, "-B", "extract.py"], [sys.executable, "-B", "research.py"], ["node", "verify.cjs"]):
        subprocess.run(cmd, cwd=work/FINAL, check=True)
    print("Verified after replay:", check(work))
