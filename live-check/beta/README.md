# SIS Live Check free beta

Did your agent test the code it actually delivered? A small local, project-specific verification tool for selected Python tests, with an explicitly configured passing-test claim.

- **Linux / WSL live beta v0.2.0:** qualified with pinned local Codex CLI 0.172.0-alpha.2 on WSL2. Ordinary live Codex/model-provider usage may apply.
- **Windows x64 source-only offline preview v0.2.2:** obtain the official Python embeddable archive directly from python.org, follow the explicit local verification/setup, then run DEMO.cmd. One separate initial download, no system Python installation or global PATH change. Native Windows live Codex integration is not yet qualified. No bundled Python/Microsoft vendor runtime binaries.
- **Recorded demonstration:** actual WSL synthetic TUI excerpts, not a screenshot.

Free Apache-2.0 source. The offline demo requires no account, email, model request, session upload or SIS registration. No automatic test execution, agent restart, retry or hook trust. Silence is not a pass. Evidence is cooperative, scoped and not tamper-proof; it does not prove general task completion or every line, dependency or language. Only run trusted local code.

The [current PyPI package](https://pypi.org/project/sis-live-check/) offers a dependency-free base installation on Linux/WSL CPython 3.11+. For ordinary installation use `python -m pip install sis-live-check`; for exact historical 0.4.7 reproduction use `python -m pip install sis-live-check==0.4.7`. Run `sis-live-check --help` for the retained Codex v0.2.0 beta or `sis-live-check-claude --help` for the retained Claude Code v0.1.0 beta. The package retains explicit local evidence assembly (`collect`) and review (`observe`) on both entrypoints. Package qualification is offline; the original live beta evidence above remains scoped to its qualified clients. Installing the package does not configure or trust hooks. Review the project-local plan and hook definitions first, and disable/uninstall owned hooks before removing the Python package. Native Windows live is not qualified; the Windows offline preview remains separate. The [previous PyPI v0.4.6 package](https://pypi.org/project/sis-live-check/0.4.6/), [PyPI v0.4.4 reference](https://pypi.org/project/sis-live-check/0.4.4/), [PyPI v0.4.0 package](https://pypi.org/project/sis-live-check/0.4.0/), [PyPI v0.3.0 package](https://pypi.org/project/sis-live-check/0.3.0/), [PyPI v0.2.0 package](https://pypi.org/project/sis-live-check/0.2.0/) and original versioned ZIP downloads remain available.

## Local evidence workflow

Use an isolated local directory and the current installed package. The exact tested 0.4.7 package remains a historical reference for reproducing its earlier workflow. The original v0.4.0 evidence example remains an immutable historical reference. Both command entrypoints expose the same optional workflow; no hook configuration, background monitoring, model call or telemetry is needed.

```sh
python -c "from importlib.resources import files; from pathlib import Path; Path('demo-manifest.json').write_bytes(files('sis_live_check').joinpath('evidence_example/manifest.json').read_bytes())"
sis-live-check collect --manifest demo-manifest.json --output evidence.json --receipt assembly-receipt.json
sis-live-check observe --evidence evidence.json
```

The bundled synthetic example deliberately supplies no available evidence channels. Expect `trace_coverage=unknown`, `effect_outcome=unknown`, `retry_authorized=false`. Use new output paths for repeat runs. Substitute `sis-live-check-claude` for the same workflow with the other CLI. The optional receipt is local.

For actual local evidence, supply a typed `sis-local-signal-manifest/v1` with run identity and the five explicit channel entries (expected and observed trace, expected and observed receiver, metrics). Each channel is unavailable (null) or refers to a local bounded input with its declared hash, freshness, provenance and independence. The assembler reads supported typed source files and closed SQLite snapshots, not arbitrary agent logs; it does not automatically acquire or monitor anything. Review the packaged QUICKSTART.md and OBSERVER.md for the exact contract.

Trace coverage and scoped receiver outcome are separate; an incomplete trace can coexist with matching scoped receiver effects, and complete trace coverage need not mean a receiver effect is verified. Supplied hash/provenance declarations do not authenticate the producer, establish external authority or prove effects outside the scope. Unknown is not absence. The return status indicates receipt creation, not success of the original task. For the optional v0.4.7 correction review, use `sis-live-check review-correction --evidence envelope.json` or the matching Claude entrypoint with your own typed envelope. Inspect the structured verdict; exit code 0 means the review ran, not that the declared evidence matched. See packaged CORRECTION.md. No automatic retries or hook trust. Existing ZIP/native beta setup remains separate.


## Optional correction history, evidence coverage and execution closure (0.4.9)

The [published 0.4.9 distribution](https://pypi.org/project/sis-live-check/0.4.9/) adds three explicit local typed-evidence reviews on both front doors: `review-correction-history --evidence correction-history.json`, `review-evidence-coverage --evidence evidence-coverage.json` and `review-execution-closure --evidence execution-closure.json`. These distinguish active answer revision and actual consumption, evidence coverage through separate stages, and terminal response versus worker/receiver closure. See the packaged guides and illustrative examples. Select ordinary local regular files; leaf symlinks are refused for these three new commands. Unknown evidence stays unknown; no automatic acquisition, execution, producer authentication or retry authority.

## Optional Agents SDK addon

The base install is dependency-free. Use a separate Linux CPython 3.12 virtual environment for the historical SDK example: installing an older pin in the current base environment replaces the newer package. For normal current installation use `python -m pip install "sis-live-check[agents-sdk]"` in a fresh qualified Linux CPython 3.12 virtual environment. The 0.4.8 and 0.4.9 releases were independently requalified with the unchanged runtime/dependency guards. The following historical SDK example retains its exact original v0.4.0 pin and is not the ordinary current install. The optional v0.4.0 `agents-sdk` extra pins OpenAI Agents SDK 0.30.0 and OpenTelemetry 1.46.2. The addon was qualified on Linux CPython 3.12 GIL-enabled with actual Runner invocations using scripted local models; no genuine provider calls. It does not configure global hooks or automatically acquire agent traces.

```sh
python -m pip install "sis-live-check[agents-sdk]==0.4.0"
sis-live-check-agents --help
python -m sis_live_check.agents_sdk.teaching_fixture teaching-input
sis-live-check-agents --input teaching-input --output teaching-output
```

The example is intentionally unobserved: dispatch/body linkage, sampled trace coverage and receiver outcome are unknown, and retry is not authorized. For your own SDK integration, explicitly install the application-scoped observer and pre-sampling witness; provide actual call identities and an independently supplied scoped receiver snapshot. Native tool start/end hooks do not establish validated-body entry or business effects. The addon distinguishes declared dispatches, validated instrumented bodies and sampled export eligibility. Missing/ambiguous links or journal loss remain unknown; intentional sampling is separate. No automatic retry or independent authority claim. See the [versioned v0.4.0 source archive](https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/tree/4ccf423eee6960a1060a9c8c85382bd1fa645707/pypi/toolkit-releases/sis-live-check-0.4.0) for the packaged guide and exact API. Native Windows live is not qualified.


See the platform-specific GET-STARTED.md and FAQ.md inside each ZIP. Verify the download against SHA256SUMS. Source is included in each ZIP.

Signal Intelligence Systems Ltd.


- [Release and downloads](https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/live-check-beta-v0.2.0)
- Linux/WSL: [Get started](linux-wsl/GET-STARTED.md) · [FAQ](linux-wsl/FAQ.md) · [Apache license](linux-wsl/LICENSE)
- Windows x64 offline preview: [Get started](windows-offline/GET-STARTED.md) · [FAQ](windows-offline/FAQ.md) · [Apache license](windows-offline/LICENSE)
