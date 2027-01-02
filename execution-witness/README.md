# Execution Witness v0.1

Signal Intelligence Systems Ltd — standalone local developer tool, 2026-12-25.

**Question:** Can we obtain stronger evidence that a specific Python code artifact entered execution than a matching checkout hash, identical test IDs, or a passing result?

This pilot uses standard CPython profiling, code-object inspection, SHA-256, process supervision, and file readback. It is an engineering experiment combining established techniques, not a claim of novel attestation, a proof of all executed instructions,. The supervisor uses no model calls, cloud APIs, paid services, or third-party dependencies.

## Run locally

Requires **CPython 3.11 or later**, including code-object attributes used by the fingerprint; tested specifically on Linux CPython 3.12.16. Verify on the intended Python release/platform before relying on it. Use the same interpreter for snapshot and run.

Execution Witness is also available as the [PyPI package v0.2.0](https://pypi.org/project/sis-execution-witness/0.2.0/) for Linux CPython 3.11+: for current use install `python -m pip install sis-execution-witness`, then `sis-execution-witness --help`. For the exact documented v0.2.0 reproduction use `python -m pip install sis-execution-witness==0.2.0`. Cooperative Alpha; Windows is not qualified. Only run trusted local Python targets; execution is not sandboxed. The [previous PyPI v0.1.0 package](https://pypi.org/project/sis-execution-witness/0.1.0/) and original Toolkit v0.1.0 ZIP remain available. The source script in the original ZIP still provides the original v0.1 workflow; the new commands below are in the installed PyPI package.

The original no-install ZIP path remains available:

1. Unzip the archive.
2. In the directory containing `witness.py`, use the sample:

```bash
python witness.py snapshot --root examples --source hello.py --require hello.py:service --output expected.json
python witness.py run --root examples --manifest expected.json --target hello.py --output observed.json
python -m unittest discover -s tests -v
```

PowerShell supports the same one-line commands. The Windows runtime was not tested. No install or account is required.

The first command must run over **trusted expected source**, before any experimental changes. The manifest is portable across directories, but binds to the interpreter version and the expected source's resolved path relative to the selected root. A snapshot of substituted code is not an independent reference. Preserve the manifest separately under owner control.

Use repeated `--source` arguments for project-local imported modules, and repeated `--require path.py:qualname` for explicitly required functions. Each declared module's top-level entry is automatically required. Choose a root that encloses the monitored application but not the witness itself. The wrapper runs a trusted Python script, not a shell command or pytest executable. It uses isolated child flags `-I -S -B`, inserts the script directory into `sys.path`, sets its arguments, and invokes `runpy.run_path`; projects requiring site packages, startup hooks, or different invocation semantics may need adapters. Remaining script arguments can be passed after witness options. The target runs with the caller's local permissions; this is **not a sandbox for untrusted scripts**.

## Optional local diagnostics in 0.2.0

The package retains the original snapshot and run workflow. The top-level help lists the original commands; request `sis-execution-witness relation --help` or `sis-execution-witness result-use --help` directly for the new commands. Their legacy help description says "Private cooperative diagnostic"; both commands are included in the published, Apache-2.0 v0.2.0 distribution. The bundled DIAGNOSTICS.md also retains stale private-approval wording; the shipped commands are public and remain subject to the cooperative execution scope explained here. The new `relation` and `result-use` commands are explicit, local and dependency-free (qualified on Linux CPython 3.12.16; cooperative synchronous main thread only). Try the fictional supplied fixture in a new empty directory after installing v0.2.0:

```sh
python -c 'from pathlib import Path; import shutil,sis_execution_witness; src=Path(sis_execution_witness.__file__).parent/"examples"/"result_use"; dst=Path("fixture"); dst.mkdir(); [shutil.copy2(p,dst/p.name) for p in src.glob("*.py")]'
sis-execution-witness snapshot --root fixture --source check.py --source service.py --source boundary.py --require check.py:test_expected --require service.py:calculate --require boundary.py:deliver --output expected.json
sis-execution-witness relation --execute-trusted-main-thread --root fixture --manifest expected.json --target check.py --caller check.py:test_expected --callee service.py:calculate --output relation.json ignored
sis-execution-witness result-use --execute-trusted-main-thread --root fixture --manifest expected.json --mode exact --assert-line 7 --expected 7 --replacement 8 --output contrast.json
sis-execution-witness result-use --execute-trusted-main-thread --root fixture --manifest expected.json --mode ignored --assert-line 9 --expected 7 --replacement 8 --output ignored.json
```

The relation reports `observed_relation` (exit 0) even in the ignored-result fixture: a matching function entry inside a test does not show that the return value is used. The result-use diagnostic supplies an explicit integer contrast, 7 to 8, through the reviewed boundary. The exact assertion reports `reviewed_assertion_rejected_replacement` (exit 0); the ignored-result example reports `replacement_not_rejected` (exit 2, expected for this example). Survival of one replacement does not establish that the result was ignored; a legitimate weaker assertion might accept it. Caught assertions, unrelated exceptions and unqualified observations are `unknown` (exit 3); an optimized child that can omit plain assertions is refused.

Preserve the expected-source manifest separately. Use fresh output paths and only trusted, bounded, owned fixtures; there is no sandbox, automatic mutation or hook installation. This is not a general pytest, async, subprocess or native instruction observer, data-dependency proof, universal mutation score, independent effect verification or semantic correctness assurance. Native Windows is not qualified. Review reports before sharing.

## Evidence contract

| Layer | Observation | Boundary |
| --- | --- | --- |
| Expected inventory | Source SHA-256 and recursive compiled code identities from a separately prepared manifest | Reference integrity is the operator's responsibility |
| Runtime | First observed Python call/frame entries for each code-object identity, path, and thread | Cooperative CPython instrumentation inside the observed process |
| Process | Supervisor sees the OS child PID, exit code, timeout and stdout/stderr digests | Exit success or a reported result does not verify the required effect |
| File state | Supervisor reads expected source-file SHA-256 before and after the child | Snapshots are not an atomic history or proof those bytes ran |

The code fingerprint includes bytecode, nested code-object constants, lexical names, argument layout, flags, line and exception tables, and other code-object structure. Runtime filename is checked **separately**. A module fingerprint includes child definitions, so observing the module alone cannot establish that its functions were called. Explicitly require the relevant function entries. A frame entry establishes only that execution reached that code object under this instrumentation. It does not show that the whole function completed or which branches, lines, or machine instructions executed.

The CLI reports exactly one execution status:

- `observed_match` (exit 0): every declared required entry was observed with an expected compiled identity and path, no unexpected scoped code was observed, source snapshots matched, and no known observer coverage gap was reported.
- `observed_mismatch` (exit 2): at least one unexpected scoped path or unexpected compiled identity was **observed**. Other missing observations remain separately reported.
- `insufficient_evidence` (exit 3): a required entry is missing, snapshots differ without a witnessed mismatch, the observer is incomplete, the process times out, or other checks are uncertain.

These represent the evidence returned by the witness under its trust assumptions, not an assurance certificate or overall application pass/fail. Always inspect the target process status and independent task-specific outcome controls separately. A failure can still enter the correct code. A successful process can provide insufficient or mismatching evidence. The event-stream and manifest digests support correlation, not authentication. JSON reports contain observed paths and output previews; inspect for secrets before sharing.

## Scope and limitations

- Standard Python frame profiling records entries, not complete instruction sequences, call counts, arguments, or return values; repeated identities are deduplicated. It covers the main thread and ordinary future threads instrumented through `threading.setprofile`, not every thread construction mechanism. Child subprocesses, native/C extension instructions, subprocess shells, other interpreters, external services and actual durable effects are out of scope.
- Scope is files under the selected resolved project root plus external files matching a watched basename or the launched target. Imports outside these boundaries are not inventoried. A match does not assert that nothing else ran. Extra observed project-local code should be declared or treated as an observed mismatch.
- Runtime code objects have metadata, including a filename that can be supplied dynamically. A fingerprint identifies observed compiled structure, not the historical origin, loaded source bytes at every instant, or a particular filesystem inode. Comments can change file bytes with identical compiled structure. Python version, compiler mode, code layout, and implementation changes can alter fingerprints. Hashing bytecode does not prove equivalence of runtime semantics under different globals, builtins, data, monkey patches, or extension libraries.
- The supervisor independently receives process results and separately reads files; the code witness is **not independent of the target process**. Malicious target code can alter the hook, event stream, Python objects or process environment, or emit forged events. Checks for absent end, disabled hook, correlation/sequence errors and counted observation gaps are useful diagnostics, not anti-tamper guarantees. A temporary disabled hook may go undetected if restored. Abrupt exits and timeouts are marked insufficient when no mismatch is seen. Open file/path observations are subject to races and symlinks.
- Running a target may cause its intended side effects and consume CPU/disk; use only known bounded test scripts in a safe environment. Timeout kills the direct child, not an entire process tree. Output data is retained in temporary files and digests/preview are returned. The Python profiler has runtime overhead, not quantified yet. No signed remote receipt or external publication occurs.

## Acceptance controls

The test suite invokes the actual CLI in subprocesses and generates only benign synthetic fixtures in temporary directories. The cases reproduce the core problem: matching stdout and source snapshots are not sufficient to establish runtime identity. Run the supplied tests on your machine for the observed controls.

## Further work

Compare with established tracing and operating-system observations; validate on your intended runtime, assess instrumentation overhead, and preserve independent task-level outcome readback alongside the code-entry evidence. No arbitrary target is assumed trustworthy merely because the wrapper reports a match.
