# SIS Live Check for Claude Code v0.1.0 — Linux beta

Signal Intelligence Systems Ltd · Free · Apache-2.0 · Local source-only download

Did your coding agent test the code it actually delivered? This experimental Claude Code adapter checks deliberately reported passing tests against matching local evidence for selected Python source files. It is separate from the Codex Live Check beta.

- Qualified on Linux with Claude Code 2.1.358 using real CLI hook execution and an isolated scripted loopback HTTP provider (no model requests to an external provider).
- Windows adapter logic has been qualified offline using native Python. Native Windows Claude Code integration is not qualified.
- The adapter does not upload source, prompts, transcripts or receipts or call a model. No account or provider call is required for its offline tests. Normal live Claude Code use is separate and may require an account and incur provider usage.
- The adapter only reviews an explicit standalone `SIS TEST RESULT: PASS` marker. It does not interpret arbitrary natural-language claims, automatically run tests, retry, block completion or grant trust. Silence is not a verdict.

## Offline quick start

Extract this ZIP into a folder you control. Install CPython 3.11+ separately if necessary; no third-party Python dependencies or vendor runtimes are included.

From the extracted folder:

```sh
python3 -B -m unittest discover -s tests -p test_install.py -v
```

This runs a local synthetic installer and execution-evidence acceptance suite without an AI service.

## Try a disposable project on Linux

Create a temporary folder, copy the supplied synthetic test files, and preview the project-local hook configuration:

```sh
demo="$(mktemp -d)"
cp example/app.py example/check.py "$demo/"
python3 sis_live_claude.py plan --project "$demo" \
  --target check.py --source app.py \
  --require app.py:total --require check.py:test_positive \
  --require check.py:test_negative --require check.py:main
```

Plan does not write or run tests. After reviewing the exact definitions and test scope, repeat with `install` instead of `plan`. Use the same absolute Python interpreter. The installer writes only project-local `.claude/settings.local.json` and `.sis-live-claude`; existing unrelated settings are preserved. Run Claude Code in that disposable project and review the exact four hook definitions through its normal /hooks workflow. The installer does not grant trust or permissions; do not bypass Claude Code's safeguards. Live Claude Code itself can consume model/provider usage.

The start hook supplies the specific session/prompt-bound test command. Run it only when relevant to the user-authorized work and report the exact standalone `SIS TEST RESULT: PASS` line only when the configured test result supports it. A changed test script must be deliberately reviewed and reconfigured. Only run trusted local code with intended permissions.

Check the configuration, disable the exact owned hooks or remove unchanged owned adapter files:

```sh
python3 sis_live_claude.py status --project "$demo"
python3 sis_live_claude.py disable --project "$demo"
python3 sis_live_claude.py uninstall --project "$demo"
```

Evidence and unrelated settings remain local after disable/uninstall. Review evidence before deletion. Do not copy installed hook settings between projects.

## Qualification and scope

See [ACCEPTANCE.md](ACCEPTANCE.md) for reproduction and the exact supported boundaries. This is cooperative scoped evidence, not tamper-proof attestation or proof of arbitrary task completion, external effects, test completeness or absence of failures. No Windows-native actual CLI, macOS, arbitrary languages or genuine model/provider behavior is claimed. Do not treat quiet output as verification.

More information: https://signalintelligencesystems.com/live-check/
