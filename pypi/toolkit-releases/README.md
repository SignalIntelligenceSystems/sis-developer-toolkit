# SIS Developer Toolkit — Python distribution sources

Copyright 2026 Signal Intelligence Systems Ltd. Apache-2.0 with original notices retained in each distribution.

These exact versioned source distributions and wheels package the already public Execution Witness (Developer Toolkit v0.1.0), Codex Live Check beta v0.2.0, and separate Claude Code Live Check beta v0.1.0. No proprietary products, provider models, vendor binaries or other private implementations are included. The source archives contain packaging metadata and public runtime source; wheels were qualified against those exact source archives. Execution Witness remains cooperative Alpha; Live Check remains Beta. Linux/WSL CPython 3.11+ scope, directly tested Linux CPython 3.12.16; native Windows live is not qualified. The Windows source-only offline preview is separate. Installing packages does not configure hooks. Only explicit project opt-in may configure selected local hooks; ordinary agent trust remains a user's separate decision.

The [published Live Check package v0.3.0](https://pypi.org/project/sis-live-check/0.3.0/) retains those two original beta components and adds free Apache-2.0 explicit local evidence assembly and observation on both CLI entrypoints (see the [Live Check guide](../../live-check/beta/README.md#local-evidence-workflow)). The earlier [PyPI v0.2.0 release](https://pypi.org/project/sis-live-check/0.2.0/) and reviewed wheel/sdist are retained. The new distribution does not qualify additional live agent versions, native Windows live integration or any proprietary SIS product.

The [published Live Check package v0.4.0](https://pypi.org/project/sis-live-check/0.4.0/) retains v0.3.0 local evidence assembly/review and the original beta commands, with a dependency-free base and optional pinned OpenAI Agents SDK addon: `python -m pip install "sis-live-check[agents-sdk]==0.4.0"`, `sis-live-check-agents --help`. The addon is scoped to explicit application instrumentation on Linux CPython 3.12 GIL-enabled, qualified with actual SDK Runner invocations and scripted local models, no real provider calls. Native hook end does not prove body entry or receiver effect; no automatic acquisition or retry. See the [optional addon guide](../../live-check/beta/README.md#optional-agents-sdk-addon). Prior 0.3.0 and 0.2.0 distributions remain unchanged.

Original public releases:
- https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/v0.1.0
- https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/live-check-beta-v0.2.0
- https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/live-check-claude-code-v0.1.0

Check the exact bytes with `sha256sum -c SHA256SUMS` from this folder. These files are reviewed release inputs; do not rebuild or overwrite them for publication. The manually dispatched protected PyPI workflow accepts only the listed exact distribution bytes and uses Trusted Publishing. This commit itself does not trigger a publication. The inclusion of these sources does not announce a PyPI release; check PyPI separately.
