"""Check publishable source without printing potential secret values."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = [rb"AIza[0-9A-Za-z_-]{30,}", rb"gsk_[A-Za-z0-9]{20,}",
            rb"gh[pousr]_[A-Za-z0-9]{30,}", rb"sk-(?:proj-)?[A-Za-z0-9_-]{30,}",
            rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"]
paths = subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=ROOT).decode().split("\0")
issues = []
count = 0
for relative in set(paths):
    if not relative:
        continue
    path = ROOT / relative
    if not path.is_file():
        continue
    count += 1
    if path.name.startswith(".env") and path.name != ".env.example":
        issues.append("Environment file: " + relative)
    if any(p in path.relative_to(ROOT).parts for p in [".venv", "__pycache__", "output"]):
        issues.append("Generated directory: " + relative)
    if path.stat().st_size > 20_000_000:
        issues.append("Large file: " + relative)
    if any(re.search(pattern, path.read_bytes()) for pattern in PATTERNS):
        issues.append("Potential credential pattern (value redacted): " + relative)
if issues:
    raise SystemExit("\n".join(issues))
print(f"Release source check passed: {count} files; no configured secret patterns found.")
