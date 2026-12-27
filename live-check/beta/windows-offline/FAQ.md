# Questions, controls and limits

## Is the beta free? Does it use my account?
The preview is free and the offline demonstration requires no account, email, model request, or Internet connection after the separate official runtime setup. SIS Live Check itself has no telemetry, upload or model endpoint. A live Codex turn uses your normal Codex/model-provider account and may consume your usage. A test script you explicitly select is executable local code and can access files or network available to its process. SIS does not sandbox arbitrary test code. Select reviewed, bounded, local scripts only; no credential-dependent code.

## What does it verify?
For the configured selected Python source files and pinned script, the wrapper observes actual CPython code-object entries, selected hashes, child result, required entries, attempt/turn correlation and source snapshots. A matching passing receipt applies to the observed selected scope and current snapshot, not every dependency, branch, system effect, file, instruction, or all languages. A changed source after a passing test is no longer verified by that receipt. An observed failing configured test contradicts the exact affirmative PASS claim. Missing, invalid, wrong-turn or mismatching evidence is not verified, not proof of failure.

| Scenario | Expected handling |
|---|---|
| Matching selected code, passing test | No SIS warning when the explicit claim has matching evidence |
| Code changed after passing test | Earlier snapshot warning |
| Configured test failed, agent claims PASS | Contradictory result warning |
| Missing/wrong-turn/malformed evidence | Not verified |
| Wrong compiled Python code despite passing child | Not verified |
| No explicit affirmative claim | No verdict; silence is not a pass |

The supported claim is the standalone line `SIS TEST RESULT: PASS`, outside fenced examples. Other phrasing is outside this pilot. The one configured Python script uses fixed arguments (none) and exact output/exit markers described in GET STARTED. Pytest CLI, arbitrary shell, third-party site-package test environments and non-Python languages are not supported starting points.

## Can I trust the result?
This is cooperative instrumentation, not tamper-proof attestation. A process or writer with the same permissions may alter or forge evidence. A snapshot of substituted code is not an independent release reference. Stop is a turn-boundary advisory, not a blocking security or task-completion gate. The installer cannot tell whether Codex actually loaded/trusted a hook; review the exact definitions normally. The hooks do not start tests, rerun work, change project source, block a turn or start another turn automatically. A subsequent distinct user turn may receive an earlier advisory in context once. Test receipt output previews are stripped, but local receipts contain selected source identities, paths and session/turn linkage. Keep receipts local and review before sharing.

## Are extra Codex model requests caused by the SIS hook?
Codex may do auxiliary work. In two independent synthetic tests with actual Codex 0.172.0-alpha.2 and zero configured hooks, one primary HTTP request and one additional automatic thread-title request were observed each time. The second matched the vendor title instruction, title-only output schema and thread-title source metadata and had no tools. This mechanism exists independently of SIS; it is not proof every extra request in every version is a title request. Prior Live Check observations had compatible coarse metadata. User-initiated live model usage and Codex auxiliary requests are separate from the offline SIS demo.

## What platforms are qualified?
Linux CPython 3.12.16 offline installer/direct tests and actual WSL2 CPython 3.12.3 with Codex CLI 0.172.0-alpha.2 (synthetic provider) were qualified for the v0.2.0 candidate. Visible stale warning, matching clean contrast, next deliberate context, disable/uninstall and zero hook inventory after removal were observed. Native Windows offline behavior is separately qualified; native Codex live integration remains unqualified. This source-only preview obtains the exact Python runtime directly from its vendor. macOS, ARM, other client versions, hosted agents and other frameworks are not qualified.

## Where is it installed?
Only the specified project: .sis-live runtime/contract and two groups merged into .codex/hooks.json. Unrelated JSON fields/groups are preserved semantically, not byte-for-byte formatting; project config.toml and global config untouched. No automatic trust. Symlink/reparse paths, collisions, malformed or duplicate config are refused. Disable removes exact owned hooks; uninstall removes verified owned runtime and keeps local evidence and foreign files. Modified/duplicate hook declarations or modified installed assets may require manual review; the tool never silently overwrites or removes those. Close the active project before changing installation. See GET STARTED.

## Is this an official Codex plugin?
No. It is an independent manually installed project-local beta. Lifecycle hooks are reviewed within compatible local Codex clients; no plugin directory listing or affiliation is claimed.
