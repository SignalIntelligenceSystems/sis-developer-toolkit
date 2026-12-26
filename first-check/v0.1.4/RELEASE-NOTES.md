# SIS First Check v0.1.4

Free, local screening for AI coding-agent session files. Download one of the files below and inspect recorded test-pass claims and command evidence without uploading your sessions or signing in.

## Start here

- **HTML:** download and open in a current desktop browser; no installation.
- **ZIP:** extract and open `SIS-First-Check.html`.
- **Windows x64 EXE:** portable launcher opening the local HTML in your default browser. Unsigned; if Windows blocks it, use the standalone HTML instead. Do not bypass security controls.
- **Debian/Ubuntu:** install the `.deb` with `sudo dpkg -i ./sis-first-check_0.1.4_all.deb`; then run `sis-first-check`. A compatible browser and local `xdg-utils` are required.
- **Python:** install the wheel via `python -m pip install ./sis_first_check-0.1.4-py3-none-any.whl`, then run `sis-first-check`. Python 3.9+ required.

## What the first screening covers

Codex rollout JSONL, Claude Code raw JSONL, GitHub Copilot CLI events JSONL, Gemini CLI saved JSON/JSONL, OpenCode supported JSON exports and Qwen Code supported JSON/JSONL. Format-specific units and evidence are reported separately. Unknown formats, malformed records and excluded portions remain explicitly unreviewed. Maximum 512 MiB/JSONL file, 128 MiB/full JSON document, 2 GiB selection. No automatic log search, execution, upload, accounts or telemetry.

A recognized passing-test claim is not proof of correct execution. No match is not a clean bill of health. Use independent outcome and execution evidence for important decisions.

## License

Apache-2.0; see the attached LICENSE and NOTICE. Windows executable includes Go runtime attribution. Public build source is provided in the source ZIP. Contact: hello@signalintelligencesystems.com.

## Verification

55 scanner tests, 9 reader tests, 26 actual offline Chromium checks, and 66 packaging assertions passed on the final release candidate.

The multi-agent adapters were exercised with synthetic documented cases; actual Codex logs were screened by the owner in earlier First Check versions. The earlier portable Windows launcher was successfully opened by the owner. The release isolates the basic screening from private research code; this exact revised executable has not been run on Windows. The Debian package has been unpacked and its launcher tested, not installed on a full Debian system. Check the supplied `SHA256SUMS` for exact release-file integrity.

Signal Intelligence Systems Ltd · https://signalintelligencesystems.com/
