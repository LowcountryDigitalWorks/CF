# Hosted Mini-SDR validator — public qualification protocol

Public reference: https://www.fedramp.gov/vdr-migration/validate/

Use only fictional, approved public examples or synthetic exports approved for the selected test environment. Do not use customer information or internal evidence. The hosted validator is a format and consistency check, not compliance or CAP approval.

1. Record the candidate's artifact identity in the separately authorized evidence store.
2. Generate both official formats for every supported profile. Record SHA-256 of each exact file before opening the validator. On Windows, use `Get-FileHash -Algorithm SHA256 -LiteralPath <file>`; on Linux use `sha256sum <file>`.
3. Open the hosted validator in a supported browser. Record URL, execution timestamp, browser version, and platform.
4. Load each original file through the file picker; confirm the selected format and verify input text against the expected hash if automation supports exact byte readback. A mismatched reconstruction is not a test of the original export.
5. Run validation, record the actual outcome and errors, and capture the result screenshot if permitted. Clear the form between tests and after the final case. Do not submit any report.
6. Retain the exact inputs, screenshots, test logs, and any failure/correction evidence in authorized storage. Do not place controlled evidence in public CI logs, issues, PRs, or commits.
7. Report hosted execution, local reproduction of validator logic, and native application acceptance as distinct gates. A successful hosted check does not establish Save As, accessibility, desktop Office, or production readiness.

For paired report exports, preserve JSON/CSV parity and import only the report artifact or a supported report-only archive. Do not assume a complete delivery ZIP is an importer-compatible archive.

Repository ownership and paths may change; use relative paths and the current remote. No product implementation or approval is conveyed by this protocol.
