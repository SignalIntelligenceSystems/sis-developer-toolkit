# SIS Developer Toolkit v0.1.0

**Signal Intelligence Systems Ltd · Local development tools**

Inspect scoped Python execution evidence, preserve your experiment results, and reproduce public SIS research examples without sending data to an external service. No account, API key, installation from a package manager or paid API required.

## New: SIS First Check

Did your coding agent really test your code? First Check is a free local browser-based screening tool for supported Codex, Claude Code, GitHub Copilot CLI, Gemini CLI, OpenCode, and Qwen Code session files. No login, installation or upload required for the HTML edition. [Download First Check v0.1.7](https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/first-check-v0.1.7) or read the [First Check guide](first-check/README.md). Screening signals are not independent proof of execution. v0.1.7 adds a scoped deterministic recorded tool relationship review. Python users can install the [verified PyPI package](https://pypi.org/project/sis-first-check/) with `pip install sis-first-check`, then run `sis-first-check`. Node.js 18+ users can launch the [verified npm registry release](https://www.npmjs.com/package/sis-first-check/v/0.1.7) with `npx --yes sis-first-check@0.1.7`, or use the local npm tarball from the versioned release. Registry fetches require internet access; analysis runs locally without an account or upload.

## New: SIS Live Check free beta

Check selected Python test claims against matching current-code evidence during a configured agent workflow. [Download the free beta](https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/live-check-beta-v0.2.0) or see the [Live Check guide](live-check/beta/README.md). Linux/WSL v0.2.0 live beta; native Windows x64 v0.2.2 source-only offline preview (official Python runtime obtained separately, native live integration not qualified). Apache-2.0; no account or model calls needed for the offline demo.

**Claude Code:** [SIS Live Check for Claude Code v0.1.0 Linux beta](https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/live-check-claude-code-v0.1.0) is a separate source-only adapter. Qualified with the actual Linux CLI 2.1.358 and an isolated scripted provider, not genuine model calls. Windows Python adapter controls passed offline; native Windows Claude Code integration is not qualified. See the [quick start](live-check/claude-code/v0.1.0/source/README.md) and [acceptance scope](live-check/claude-code/v0.1.0/source/ACCEPTANCE.md).

The [PyPI package v0.4.7](https://pypi.org/project/sis-live-check/0.4.7/) provides local evidence review on Linux/WSL CPython 3.11+. For ordinary installation use `python -m pip install sis-live-check`; for reproducibility use the verified reference `python -m pip install sis-live-check==0.4.7`. Run `sis-live-check --help` for the retained Codex v0.2.0 beta or `sis-live-check-claude --help` for the retained Claude Code v0.1.0 beta. The package retains explicit local evidence assembly (`collect`) and review (`observe`) on both entrypoints. Package qualification is offline; the original live beta evidence above remains scoped to its qualified clients. Installing the package does not configure or trust hooks. Review the project-local plan and hook definitions first, and disable/uninstall owned hooks before removing the Python package. Native Windows live is not qualified; the Windows offline preview remains separate. The [previous PyPI v0.4.6 package](https://pypi.org/project/sis-live-check/0.4.6/), [PyPI v0.4.5 package](https://pypi.org/project/sis-live-check/0.4.5/), [PyPI v0.4.4 package](https://pypi.org/project/sis-live-check/0.4.4/), [PyPI v0.4.2 package](https://pypi.org/project/sis-live-check/0.4.2/), [PyPI v0.4.1 package](https://pypi.org/project/sis-live-check/0.4.1/), [PyPI v0.4.0 package](https://pypi.org/project/sis-live-check/0.4.0/), [PyPI v0.3.0 package](https://pypi.org/project/sis-live-check/0.3.0/), [PyPI v0.2.0 package](https://pypi.org/project/sis-live-check/0.2.0/) and original versioned ZIP downloads remain available. [Try the local evidence workflow](live-check/beta/README.md#local-evidence-workflow). The optional `observe --authority-evidence` and `--diagnostic-evidence` flags review explicitly bound local declarations for authority at commit, logical call/attempt allocation, checkpoint dependency order, invocation grouping and work-item handoff. Authority, execution, effects and completeness remain separate; missing evidence is unknown. No producer authentication or automatic retry; the prior private archive-only adapter is not distributed. The optional `sis-live-check plan-evidence --input declaration.json` (also `sis-live-check-claude plan-evidence`) distinguishes missing, explicitly unsupported, unqualified and conflicting declared evidence and suggests a qualified next read. It accepts explicit scoped declarations only, does not acquire evidence, infer trust, authorize retry or assess the claim. See packaged PLANNER.md. Optional OpenAI Agents SDK addon (retained 0.4.4 reference, not re-qualified on 0.4.7). Use a separate Linux CPython 3.12 virtual environment: installing the older pin in the current base environment replaces the newer package. `python -m pip install "sis-live-check[agents-sdk]==0.4.4"` and `sis-live-check-agents --help` (Linux CPython 3.12 GIL-enabled; explicit opt-in, scoped scripted-model qualification). [Agents SDK addon guide](live-check/beta/README.md#optional-agents-sdk-addon).


Optional 0.4.7 correction review (`sis-live-check review-correction --evidence envelope.json` or `sis-live-check-claude review-correction --evidence envelope.json`) distinguishes declared authority, checkpoint selection, consumed payload, attempts and committed receiver effects. Unknown stays unknown, and count/identity settlement is separate. No automatic evidence collection, producer authentication or retry authority. Inspect the structured verdict; exit code 0 means the review ran, not that the declared evidence matched. See packaged CORRECTION.md.

Optional 0.4.4 source-coverage and structured evidence reviews, scoped restart capture and native receipt review, and advisory Live Feedback beta are available through both Linux entrypoints. These local interfaces neither authenticate producers nor authorize retries; feedback demo uses scripted SQLite fixtures, not a model. See packaged README for exact commands.

## Download and start

Unzip the release into a directory you control. Install Python 3.12 if needed. Node.js 22+ is required only for the JavaScript reproduction checks; Git is optional for evidence packs that describe a checkout. Double-click `START.cmd` on Windows with Python on PATH, or run:

```sh
python toolkit.py menu
python toolkit.py demo
python toolkit.py test
```

On Linux/macOS, substitute `python3` if required. The demo uses an invented local program, verifies its scoped entry evidence, creates and verifies a private evidence package, and shows the offline research catalogue location. It never uses your own files. All generated outputs are private by default and placed in a new run directory. The supplied release was tested on Linux; test on your own runtime before relying on it. No Windows acceptance is implied.

## Choose a tool

| Tool | Purpose | Quick start |
| --- | --- | --- |
| [Execution Witness](execution-witness/README.md) | Observe expected Python code-object entries and distinguish match, mismatch, missing evidence | `python execution-witness/witness.py --help` |
| [Evidence Pack Builder](evidence-pack-builder/README.md) | Select and verify local research artifacts by hash with explicit sharing drafts | `python evidence-pack-builder/evidence_pack.py --help` |
| [Research Reproduction Hub](reproduction-hub/index.html) | Browse 18 public findings/examples and replay six documented local checks | Open `reproduction-hub/index.html`; run `python reproduction-hub/replay.py all --out replay-01` |

For actual trace analysis without the private SIS implementations, see [Free Agent Reliability Analysis](https://analysis.signalintelligencesystems.com/products/agent-reliability/) as a separate optional online service. It is not invoked by this toolkit. Review its privacy and data handling before choosing to upload anything.

Execution Witness is also available as the [PyPI package v0.2.0](https://pypi.org/project/sis-execution-witness/0.2.0/) for Linux CPython 3.11+: `python -m pip install sis-execution-witness==0.2.0`, then `sis-execution-witness --help`. Cooperative Alpha; Windows is not qualified. Only run trusted local Python targets; execution is not sandboxed. The [previous PyPI v0.1.0 package](https://pypi.org/project/sis-execution-witness/0.1.0/) and original Toolkit v0.1.0 ZIP remain available. Two optional local diagnostics in v0.2.0 (`sis-execution-witness relation --help` and `sis-execution-witness result-use --help`) check whether an expected Python function was entered within the intended test and whether a reviewed assertion rejects an explicit integer-return replacement. They are scoped to cooperative synchronous main-thread CPython (qualified on Linux CPython 3.12.16); they do not prove semantic correctness, independent effects or general test coverage. [Try the optional diagnostics](execution-witness/README.md#optional-local-diagnostics-in-020).

## Evidence boundaries

Witness measures scoped cooperative CPython frame entries; it does not authenticate a hostile process, prove entire instructions ran, or establish an external effect. Targets run with your permissions; only run trusted code. Evidence Pack Builder verifies selected bytes and an optional separately retained digest, not scientific validity or authority. A sharing draft remains review-only; no automatic removal of secrets. Hub checks are local deterministic or aggregate replays, not new independent external replications or model evaluations. Review the component documentation and use independent task-specific outcome controls.

No private SIS source, research datasets, internal Git history, or user logs are included. The toolkit is separate from the commercial products and private research workspace. License terms and source attributions: LICENSING.md. More information: https://signalintelligencesystems.com/

Optional 0.4.5 boundary review (`review-boundaries --help` on either entrypoint) separates an observed attempt after revocation from the original commit, and input checkpoint/task-result write coverage from receiver effects, for the explicit qualified ARB and LangGraph Functional async profiles. The selected records remain supplied evidence; missing or unbound evidence stays unknown.
