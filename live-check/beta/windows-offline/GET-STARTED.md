# Windows x64 offline preview — setup and demo

1. Download the original official [Python 3.13.16 Windows embeddable package (64-bit)](https://www.python.org/downloads/release/python-31316/) or [official archive](https://www.python.org/ftp/python/3.13.16/python-3.13.16-embed-amd64.zip). Review its vendor license. This SIS package contains no vendor binaries and does not download anything itself.
2. Extract this SIS source ZIP into a new local folder. Open PowerShell in its sis-live-check folder. Run the following with your actual downloaded archive path:

```powershell
.\SETUP-RUNTIME.ps1 -Archive "C:\Path\To\python-3.13.16-embed-amd64.zip"
```

Setup verifies the exact official archive SHA-256, 97dae5274cc54867065e8d5a3226e48c35017ed332a0fdb0e27d5b5821961297, verifies every expected runtime file in a local stage and then moves it to the package-local python folder. No global installation, registry or PATH changes. Existing exact runtime is preserved; differing content is refused. No hidden download. If policy does not permit the script, do not disable security; use the following manual commands if allowed:

```powershell
$archive = "C:\Path\To\python-3.13.16-embed-amd64.zip"
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant() -ne "97dae5274cc54867065e8d5a3226e48c35017ed332a0fdb0e27d5b5821961297") { throw "Archive hash mismatch" }
if (Test-Path -LiteralPath ".\python") { throw "Existing folder; stop and review" }
Expand-Archive -LiteralPath $archive -DestinationPath ".\python"
```

Only extract the exact verified original vendor archive. The installer independently checks copied runtime file hashes. Do not redistribute assembled vendor bytes without verifying vendor rights.

3. Double-click `DEMO.cmd` (or `.\DEMO.cmd` in PowerShell). Expect actual matching PASS, stale-source warning, next synthetic advisory, disable/uninstall and OFFLINE ACCEPTANCE PASSED. No Codex turn, model, email, trust or network after runtime acquisition.

**Native Windows live Codex is not qualified.** This package is an offline preview; do not activate native Codex hooks based on it. WSL users can use the separate live beta. The included sis-live.cmd exposes plan/install/status/disable/uninstall for offline qualification in a disposable project. See FAQ for the bounded reviewed Python test contract and safety limitations. Close active projects before changing installation. Disable/uninstall only exact owned entries/files; preserve evidence and foreign/modified files. Never bypass hook trust or relax security settings.
