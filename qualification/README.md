# Public-safe qualification workflow

Use only synthetic inputs or public reference data whose redistribution is authorized. Keep controlled product builds and private qualification evidence outside this repository. A public test result must not be represented as production approval.

For every test run record the artifact SHA-256, test tool version, input identity, platform, test result, and limitations. Distinguish simulated filesystem/browser behavior from native execution. Record a test that could not execute as NOT RUN, not PASS.

Verify an artifact without uploading it:

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath ./artifact.zip
```

```sh
sha256sum ./artifact.zip
```

Use relative paths and the current repository remote rather than a fixed organization. Never put controlled source, test fixtures, or logs in a public CI workspace. Public CI is limited to reviewed public-safe inputs. Review changes through a PR, and do not equate a successful build with authorization to release.
