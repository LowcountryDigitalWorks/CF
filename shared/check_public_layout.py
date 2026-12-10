"""Check that the documented public development areas have their entry files.

This structural check does not inspect content or establish publication
authorization; those require a separate review of every proposed file.
"""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "workbench/README.md",
    "mini-sdr/README.md",
    "glean-intake/README.md",
    "shared/README.md",
    "shared/sha256_manifest.py",
    "shared/tests/test_sha256_manifest.py",
    "qualification/RESULT_TEMPLATE.md",
    "docs/README.md",
    "docs/REPOSITORY_WORKFLOW.md",
    "docs/RELEASE_RECORD_TEMPLATE.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE/qualification.yml",
    ".github/ISSUE_TEMPLATE/defect.yml",
    ".github/dependabot.yml",
    ".github/workflows/public-safe-checks.yml",
)

def main() -> int:
    missing = [name for name in REQUIRED if not (ROOT / name).is_file()]
    if missing:
        print("Missing public coordination files:", ", ".join(missing), file=sys.stderr)
        return 1
    print(f"PASS: all {len(REQUIRED)} public coordination files are present (structural check only; publication authorization is separate)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
