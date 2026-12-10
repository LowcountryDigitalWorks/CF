# Shared public utilities

Place only reusable utilities whose source and dependencies are approved for this public repository. A shared interface should document its version, inputs, outputs, and compatibility expectations. Product owners agree on a shared contract before either product depends on it.

`sha256_manifest.py` is a small standard-library verifier for deterministic handoff manifests. New manifests use a lowercase 64-character SHA-256 digest, two ASCII spaces, and a canonical root-relative POSIX path with `/` separators. Do not rewrite historical manifests to adopt this convention; verify them as originally issued. The verifier is read-only, and its tests use temporary synthetic files.
