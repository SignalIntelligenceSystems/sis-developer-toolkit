# SIS First Check v0.1.6

First Check remains a free, local, read-only browser-based screening tool for supported Codex, Claude Code, GitHub Copilot CLI, Gemini CLI, OpenCode and Qwen Code session files.

- Codex now recognizes a conservative subset of typed command records as well as direct response-item records. Direct and typed counts remain separate; unresolved identities are not combined.
- Recognizes exact standard unittest and unittest -q variants in supported direct and typed Codex records, without interpreting shell syntax or treating zero collected tests as successful verification.
- Reports post-test edit activity and uncertain edit ordering. A recorded edit attempt does not establish a successful edit; recorded exit and source identity remain separate.
- Adds a dependency-free Node/npm launcher supplied as a local .tgz, with version, self-check, export and default local-browser launch. The registry command is available only after npm publication.

HTML, portable ZIP, source ZIP, unsigned Windows x64 EXE, Debian package, Python wheel/sdist and the npm tarball all carry the exact same locally reviewed HTML. See SHA256SUMS. No registration, upload, telemetry, network runtime or agent hook is required for analysis. Open only authorized supported session files.

Windows executable cross-compiled and inspected; Windows/macOS native launch has not been accepted for this exact release. Linux launch acceptance, real offline-browser checks, installed Python/npm launchers, local npx tarball and isolated Debian-root installation/removal were tested. The latter is not a real host installation or an assertion of dependency resolution.

Licensed Apache-2.0; see LICENSE and NOTICE.
