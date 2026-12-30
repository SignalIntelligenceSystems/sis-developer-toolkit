# SIS Live Check free beta

Did your agent test the code it actually delivered? A small local, project-specific verification tool for selected Python tests, with an explicitly configured passing-test claim.

- **Linux / WSL live beta v0.2.0:** qualified with pinned local Codex CLI 0.172.0-alpha.2 on WSL2. Ordinary live Codex/model-provider usage may apply.
- **Windows x64 source-only offline preview v0.2.2:** obtain the official Python embeddable archive directly from python.org, follow the explicit local verification/setup, then run DEMO.cmd. One separate initial download, no system Python installation or global PATH change. Native Windows live Codex integration is not yet qualified. No bundled Python/Microsoft vendor runtime binaries.
- **Recorded demonstration:** actual WSL synthetic TUI excerpts, not a screenshot.

Free Apache-2.0 source. The offline demo requires no account, email, model request, session upload or SIS registration. No automatic test execution, agent restart, retry or hook trust. Silence is not a pass. Evidence is cooperative, scoped and not tamper-proof; it does not prove general task completion or every line, dependency or language. Only run trusted local code.

The [PyPI package v0.2.0](https://pypi.org/project/sis-live-check/0.2.0/) offers Linux/WSL CPython 3.11+ installation: `python -m pip install sis-live-check==0.2.0`. Run `sis-live-check --help` for Codex or `sis-live-check-claude --help` for the separate Claude Code v0.1.0 beta adapter. Package qualification is offline; the original live beta evidence above remains scoped to its qualified clients. Installing the package does not configure or trust hooks. Review the project-local plan and hook definitions first, and disable/uninstall owned hooks before removing the Python package. Native Windows live is not qualified; the Windows offline preview remains separate.

See the platform-specific GET-STARTED.md and FAQ.md inside each ZIP. Verify the download against SHA256SUMS. Source is included in each ZIP.

Signal Intelligence Systems Ltd.


- [Release and downloads](https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/live-check-beta-v0.2.0)
- Linux/WSL: [Get started](linux-wsl/GET-STARTED.md) · [FAQ](linux-wsl/FAQ.md) · [Apache license](linux-wsl/LICENSE)
- Windows x64 offline preview: [Get started](windows-offline/GET-STARTED.md) · [FAQ](windows-offline/FAQ.md) · [Apache license](windows-offline/LICENSE)
