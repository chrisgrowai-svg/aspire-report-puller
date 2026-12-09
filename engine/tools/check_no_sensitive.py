"""Block tenant, deal, lead and contact data from ever reaching GitHub (Chris's rule, 2026-12-09).

Runs as a git pre-commit hook and in GitHub Actions:
  python3 engine/tools/check_no_sensitive.py            # checks staged files (pre-commit)
  python3 engine/tools/check_no_sensitive.py --all      # checks every tracked file (CI)
  python3 engine/tools/check_no_sensitive.py --path types/industrial app/x.html   # files or folders, no git needed

Fails if a file:
  1. is in a folder that holds real data (samples, real fixtures, outputs, state, test cases), or
  2. is a report-type file (.xlsx .xls .pdf .docx .msg .eml .csv) outside engine/report_engine/assets/, or
  3. contains an email address, a phone number, or a dollar amount, or
  4. contains any name from the private names list (SENSITIVE_NAMES_FILE, one name per line).
     That list is built from HubSpot and kept off GitHub; CI runs checks 1-3 only.

To allow a line on purpose, end it with:  # sensitive-ok
"""
import os
import re
import subprocess
import sys
from pathlib import Path

BLOCKED_DIRS = re.compile(r"(^|/)(samples|fixtures/real|output|outputs|state|pulls|history|private)(/|$)")
BLOCKED_FILES = re.compile(r"(^|/)tests/cases\.json$|\.env$|token", re.I)
REPORT_EXT = {".xlsx", ".xls", ".pdf", ".docx", ".msg", ".eml", ".csv"}
ASSET_DIR = "engine/report_engine/assets/"
PATTERNS = {
    "email address": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "phone number": re.compile(r"(?<!\d)(\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4})(?!\d)"),
    "dollar amount": re.compile(r"\$\s?\d[\d,]*"),
}
SKIP_SCAN = {"engine/tools/check_no_sensitive.py"}


def files(all_files):
    if "--path" in sys.argv:  # no git needed: scan a folder, skipping what .gitignore would skip
        skip = re.compile(r"(^|/)(samples|fixtures/real|output|state|__pycache__)(/|$)|(^|/)tests/cases\.json$")
        out = []
        for arg in sys.argv[sys.argv.index("--path") + 1:]:  # one or more files or folders
            root = Path(arg)
            if not root.exists():
                sys.exit(f"--path: {arg} does not exist")
            found = [root] if root.is_file() else [p for p in root.rglob("*") if p.is_file()]
            out += [str(p) for p in found if not skip.search(str(p)) and p.suffix.lower() not in REPORT_EXT]
        return out
    cmd = ["git", "ls-files"] if all_files else ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"]
    return [f for f in subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.splitlines() if f]


def names():
    p = os.environ.get("SENSITIVE_NAMES_FILE")
    if not p or not Path(p).exists():
        return []
    return [n.strip() for n in Path(p).read_text().splitlines() if len(n.strip()) >= 4]


def main():
    all_files = "--all" in sys.argv
    bad = []
    name_list = names()
    name_re = re.compile("|".join(re.escape(n) for n in name_list), re.I) if name_list else None
    for f in files(all_files):
        if BLOCKED_DIRS.search(f) or BLOCKED_FILES.search(f):
            bad.append(f"{f}: this folder or file type holds real data and never goes to GitHub")
            continue
        if Path(f).suffix.lower() in REPORT_EXT and not f.startswith(ASSET_DIR):
            bad.append(f"{f}: report/document files never go to GitHub")
            continue
        if f in SKIP_SCAN or Path(f).suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".ico"}:
            continue
        try:
            text = Path(f).read_text(errors="ignore")
        except (FileNotFoundError, IsADirectoryError):
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if line.rstrip().endswith("# sensitive-ok"):
                continue
            for what, rx in PATTERNS.items():
                if rx.search(line):
                    bad.append(f"{f}:{i}: looks like a {what}")
            if name_re and name_re.search(line):
                bad.append(f"{f}:{i}: contains a tenant/contact name from the private list")
    if bad:
        print("Blocked: sensitive data must stay off GitHub.\n" + "\n".join("  " + b for b in bad))
        return 1
    print(f"No sensitive data found ({'folder' if '--path' in sys.argv else 'all files' if all_files else 'staged files'}"
          f"{', with private names list' if name_list else ', no private names list'}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
