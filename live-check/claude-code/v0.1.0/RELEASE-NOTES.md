# SIS Live Check for Claude Code v0.1.0 — Linux beta

A separate free Apache-2.0, local, source-only adapter for Claude Code. Check selected Python test claims against matching current-code evidence using explicitly configured project hooks.

- Real pinned Claude Code 2.1.358 Linux CLI acceptance: five isolated scripted-provider scenarios passed, including matching/honest quiet behavior and stale, missing and failed test advisories. No genuine provider calls.
- 45 Linux offline tests passed, one platform-specific skip, zero failures.
- Prior native Windows Python adapter qualification passed 42 offline controls, four platform-specific skips, zero failures. Native Windows Claude Code integration itself is not qualified.
- No vendor binaries included. Separate Python 3.11+ required. The offline checks do not need an account or provider call. Normal live Claude Code use may consume provider usage.
- The adapter only reviews explicitly marked PASS claims within the selected Python test scope. No automatic test execution, retries, trust or upload. Silence is not a pass.

[Offline quick start and project setup](https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/blob/live-check-claude-code-v0.1.0/live-check/claude-code/v0.1.0/source/README.md) · [Acceptance and evidence boundaries](https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/blob/live-check-claude-code-v0.1.0/live-check/claude-code/v0.1.0/source/ACCEPTANCE.md)

This release is separate from the existing Codex Live Check Linux/WSL beta v0.2.0 and Windows offline preview v0.2.2.
