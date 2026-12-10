"""Synthetic tests for the portable SHA-256 handoff verifier."""
from __future__ import annotations

import hashlib
from pathlib import Path
import tempfile
import unittest

from shared.sha256_manifest import ManifestError, verify_manifest


def write_manifest(root: Path, entries: dict[str, bytes]) -> None:
    for relative, data in entries.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    rows = [f"{hashlib.sha256(data).hexdigest()}  {relative}" for relative, data in sorted(entries.items())]
    (root / "SHA256SUMS.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")


class ManifestTests(unittest.TestCase):
    def test_exact_synthetic_tree_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            write_manifest(root, {"docs/guide.md": b"synthetic guide\n", "sample.json": b"{}\n"})
            self.assertEqual(verify_manifest(root), 2)

    def test_spaces_and_unicode_in_canonical_relative_path(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            relative = "reports/fictional customer/Ångström report.txt"
            write_manifest(root, {relative: b"synthetic report\n"})
            manifest = (root / "SHA256SUMS.txt").read_text(encoding="utf-8")
            self.assertIn("  " + relative + "\n", manifest)
            self.assertNotIn(chr(92), manifest)
            self.assertEqual(verify_manifest(root), 1)

    def test_modified_content_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            write_manifest(root, {"sample.txt": b"before"})
            (root / "sample.txt").write_bytes(b"after")
            with self.assertRaisesRegex(ManifestError, "checksum mismatch"):
                verify_manifest(root)

    def test_unlisted_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            write_manifest(root, {"sample.txt": b"synthetic"})
            (root / "extra.txt").write_text("synthetic", encoding="utf-8")
            with self.assertRaisesRegex(ManifestError, "coverage mismatch"):
                verify_manifest(root)

    def test_path_traversal_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "SHA256SUMS.txt").write_text("0" * 64 + "  ../outside.txt\n", encoding="utf-8")
            with self.assertRaisesRegex(ManifestError, "unsafe"):
                verify_manifest(root)

    def test_windows_drive_and_backslash_paths_fail(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "SHA256SUMS.txt"
            for unsafe in ("C:/outside.txt", "folder" + chr(92) + "file.txt"):
                manifest.write_text("0" * 64 + "  " + unsafe + "\n", encoding="utf-8")
                with self.subTest(path=unsafe), self.assertRaisesRegex(ManifestError, "unsafe"):
                    verify_manifest(root)

    def test_noncanonical_posix_spellings_fail(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "SHA256SUMS.txt"
            for unsafe in ("./file.txt", "folder/../file.txt", "folder//file.txt", "folder/./file.txt"):
                manifest.write_text("0" * 64 + "  " + unsafe + "\n", encoding="utf-8")
                with self.subTest(path=unsafe), self.assertRaisesRegex(ManifestError, "unsafe"):
                    verify_manifest(root)

    def test_manifest_path_cannot_escape_root(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            root = parent / "root"
            root.mkdir()
            outside = parent / "outside.txt"
            outside.write_text("synthetic", encoding="utf-8")
            with self.assertRaisesRegex(ManifestError, "unsafe"):
                verify_manifest(root, "../outside.txt")

    def test_symlinked_manifest_parent_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            root = parent / "root"
            external = parent / "external"
            root.mkdir()
            external.mkdir()
            (external / "SHA256SUMS.txt").write_text("", encoding="utf-8")
            try:
                (root / "linked").symlink_to(external, target_is_directory=True)
            except (NotImplementedError, OSError) as exc:
                self.skipTest(f"directory symlink creation is unavailable: {exc}")
            with self.assertRaisesRegex(ManifestError, "symlinks"):
                verify_manifest(root, "linked/SHA256SUMS.txt")

    def test_symlink_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            write_manifest(root, {"sample.txt": b"synthetic"})
            try:
                (root / "linked.txt").symlink_to(root / "sample.txt")
            except (NotImplementedError, OSError) as exc:
                self.skipTest(f"file symlink creation is unavailable: {exc}")
            with self.assertRaisesRegex(ManifestError, "symlinks"):
                verify_manifest(root)


if __name__ == "__main__":
    unittest.main()
