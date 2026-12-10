"""Verify an exact SHA-256 manifest without following symlinks.

New manifests use lowercase SHA-256, two spaces, and canonical root-relative
POSIX paths. Verification is read-only; historical manifests are not rewritten.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path, PurePosixPath, PureWindowsPath

_HASH = re.compile(r"^[0-9a-f]{64}$")


class ManifestError(ValueError):
    """Raised when a manifest is malformed or does not match its file tree."""


def _inside(root: Path, path: Path) -> Path:
    try:
        resolved = path.resolve(strict=True)
        resolved.relative_to(root)
    except (OSError, ValueError) as exc:
        raise ManifestError("manifest path is missing or escapes the root") from exc
    current = root
    for part in path.relative_to(root).parts:
        current = current / part
        if current.is_symlink():
            raise ManifestError("symlinks are not allowed in a verified tree")
    return resolved


def _manifest_path(root: Path, manifest: str | Path) -> Path:
    candidate = Path(manifest)
    if not candidate.is_absolute():
        candidate = root / candidate
    try:
        relative = candidate.relative_to(root)
    except ValueError as exc:
        raise ManifestError("manifest must be inside the root") from exc
    if ".." in relative.parts or "." in relative.parts:
        raise ManifestError("manifest contains an unsafe path")
    current = root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ManifestError("symlinks are not allowed in a verified tree")
    try:
        candidate.resolve(strict=True).relative_to(root)
    except (OSError, ValueError) as exc:
        raise ManifestError("manifest path is missing or escapes the root") from exc
    if not candidate.is_file():
        raise ManifestError("manifest must be a regular file inside the root")
    return candidate


def _relative_name(name: str) -> PurePosixPath:
    path = PurePosixPath(name)
    windows = PureWindowsPath(name)
    if (not name or chr(92) in name or path.is_absolute() or windows.drive
            or ".." in path.parts or path.as_posix() != name or name in {".", ".."}):
        raise ManifestError("manifest contains an unsafe or noncanonical path")
    return path


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_manifest(root: str | Path, manifest: str | Path = "SHA256SUMS.txt") -> int:
    """Verify every regular file under *root* is listed exactly once and matches."""
    root_path = Path(root).resolve(strict=True)
    if not root_path.is_dir():
        raise ManifestError("root must be a directory")
    manifest_path = _manifest_path(root_path, manifest)
    manifest_relative = manifest_path.relative_to(root_path).as_posix()
    expected: dict[str, str] = {}
    for line_number, line in enumerate(manifest_path.read_text(encoding="utf-8").splitlines(), 1):
        if not line:
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2 or not _HASH.fullmatch(parts[0]):
            raise ManifestError(f"malformed checksum entry on line {line_number}")
        relative = _relative_name(parts[1]).as_posix()
        if relative == manifest_relative or relative in expected:
            raise ManifestError(f"duplicate or self-referencing entry on line {line_number}")
        expected[relative] = parts[0]

    actual: dict[str, Path] = {}
    for path in root_path.rglob("*"):
        if path.is_symlink():
            raise ManifestError("symlinks are not allowed in a verified tree")
        if path.is_file() and path != manifest_path:
            relative = path.relative_to(root_path).as_posix()
            actual[relative] = path

    if set(expected) != set(actual):
        missing = sorted(set(actual) - set(expected))
        absent = sorted(set(expected) - set(actual))
        raise ManifestError(f"file coverage mismatch (unlisted={missing[:3]}, missing={absent[:3]})")
    for relative in sorted(expected):
        path = _inside(root_path, actual[relative])
        if _sha256(path) != expected[relative]:
            raise ManifestError(f"checksum mismatch: {relative}")
    return len(expected)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--manifest", type=Path, default=Path("SHA256SUMS.txt"))
    args = parser.parse_args(argv)
    try:
        count = verify_manifest(args.root, args.manifest)
    except (OSError, ManifestError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(f"PASS: verified {count} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
