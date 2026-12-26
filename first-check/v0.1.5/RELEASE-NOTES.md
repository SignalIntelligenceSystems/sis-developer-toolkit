# SIS First Check v0.1.5

Signal Intelligence Systems Ltd · Apache-2.0

This release improves support for Codex copied-fork session histories. The first session metadata remains canonical. A consecutive inherited metadata prefix is accepted only when the explicit parent links form a bounded, distinct ancestry chain; unrelated, cyclic, repeated or late metadata remains unreviewed. Stored fork-composite histories are reported separately from ordinary records, with partial coverage, not as fresh independent executions or proof of the child's work.

Supported subsets of Codex, Claude Code, GitHub Copilot CLI, Gemini CLI, OpenCode, and Qwen Code remain available. No account, upload, network access, model call, or agent hook is required for the standalone HTML. Review only files you are authorized to inspect. A zero-finding scan is not a clean bill of health.

## Distribution and verification

- Standalone HTML, portable ZIP, Windows x64 launcher, Debian package, Python wheel/source distribution and public source ZIP.
- 55 scanner tests, 9 bounded reader tests, 18 copied-fork assertions, 26 real offline Chromium baseline assertions, 10 fork browser assertions, and 66 packaging assertions passed in the reviewed build.
- The Windows executable is unsigned and cross-built; the exact v0.1.5 Windows launch and Debian system installation have not been independently tested. Use standalone HTML if the launcher is blocked.
- SHA256SUMS covers the exact distributed artifacts. No private analysis engine, trial implementation, research dataset, or user session is included.

See the [First Check guide](https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/tree/main/first-check).
