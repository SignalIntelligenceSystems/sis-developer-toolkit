# SIS Developer Toolkit — Python distribution sources

Copyright 2026 Signal Intelligence Systems Ltd. Apache-2.0 with original notices retained in each distribution.

These exact versioned source distributions and wheels package the already public Execution Witness (Developer Toolkit v0.1.0), Codex Live Check beta v0.2.0, and separate Claude Code Live Check beta v0.1.0. No proprietary products, provider models, vendor binaries or other private implementations are included. The source archives contain packaging metadata and public runtime source; wheels were qualified against those exact source archives. Execution Witness remains cooperative Alpha; Live Check remains Beta. Linux/WSL CPython 3.11+ scope, directly tested Linux CPython 3.12.16; native Windows live is not qualified. The Windows source-only offline preview is separate. Installing packages does not configure hooks. Only explicit project opt-in may configure selected local hooks; ordinary agent trust remains a user's separate decision.

Original public releases:
- https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/v0.1.0
- https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/live-check-beta-v0.2.0
- https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/live-check-claude-code-v0.1.0

Check the exact bytes with `sha256sum -c SHA256SUMS` from this folder. These files are reviewed release inputs; do not rebuild or overwrite them for publication. The manually dispatched protected PyPI workflow accepts only the listed exact distribution bytes and uses Trusted Publishing. This commit itself does not trigger a publication. The inclusion of these sources does not announce a PyPI release; check PyPI separately.
