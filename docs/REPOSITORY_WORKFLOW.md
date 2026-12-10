# Repository workflow

## Before a change

1. Confirm the proposed files are authorized for this public repository. Review source, fixtures, documentation, issue text, workflow configuration, logs, and artifacts. Public visibility applies to all of them.
2. Use synthetic examples or public references that may be redistributed. Keep controlled product source and internal evidence in their approved storage until publication authorization is documented for that material.
3. Check the current repository and branch instead of assuming the owner name or remote: `git remote -v`, `git status --short`, and `git branch --show-current`. Avoid scripts or documentation that require a fixed owner or organization.

## Build and review

1. Create a focused branch from the current default branch.
2. Run the relevant local tests with their exact tool versions and synthetic fixtures.
3. Open a PR with a concise purpose, reproducible commands, results, and limits. The PR template records the public-content review.
4. Review the exact diff and generated output before merge. Tests, CI, checksums, and a public repository do not grant publication rights or production approval.

The public-layout check confirms only that expected coordination files exist. It does not inspect file contents or establish that any material is authorized for publication; review publication authorization separately for every changed file.

## Repository administration

Main-branch protection is a separate repository-administration control. Repository administrators must configure and maintain the required reviews and status checks in GitHub settings. This workflow does not change, verify, or substitute for that protection.

## Manifest path convention

For new checksum manifests, use lowercase SHA-256 digests, two ASCII spaces, and canonical paths relative to the manifest root using POSIX `/` separators. Do not rewrite historical manifests as part of adopting this convention; preserve and verify their original bytes.

## Evidence and handoff

Record source commit, artifact hash when safe, tool/version, inputs, platform, outcome, skips, and limits. Mark unavailable checks `Not run` or `Blocked`. Keep full historical archives out of the repository; link only to authorized artifacts and avoid recursively embedding prior releases.
