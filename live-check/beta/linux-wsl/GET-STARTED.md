# Get started — Linux / WSL live beta

## Step 1: see it work in under a minute
Extract the complete ZIP into a new folder. Open a terminal in the folder containing `demo_install.py`. Use CPython 3.11+ (qualified on CPython 3.12.16 Linux and 3.12.3 WSL2).

```sh
python3 --version
python3 demo_install.py
```

Look for matching PASS/no SIS warning, an earlier-source warning, and `OFFLINE ACCEPTANCE PASSED`. The demo creates and removes its own temporary project. No Codex session, trust, model, email or network access needed. If you have Windows, use WSL with this package for the qualified live path; a native Windows portable offline preview is being prepared separately.

## Step 2: choose a small test project
Start with a **new disposable project**, not an existing project. Copy the two included sample files into a separate folder. Select one reviewed standard-library-only Python test script with no CLI args; it must perform meaningful assertions and print exactly one of these lines to stdout:
- `SIS FIXTURE RESULT: PASS` and exit 0 if all configured assertions pass;
- `SIS FIXTURE RESULT: FAIL` and exit 1 if they fail.

Select 2–32 distinct project-relative .py files including the test script, and required uniquely identifiable Python qualified names from both test and production code. Paths use simple letters, digits, dot, underscore and hyphen, no symlink, traversal or spaces within filenames; the project folder may have spaces. This is a fixed script contract, not arbitrary shell/pytest.

From the extracted package folder (replace the project path):

```sh
python3 sis_live.py plan --project "/path/to/new-example" --target check.py --source app.py --require app.py:total --require check.py:test_positive --require check.py:test_negative --require check.py:main
python3 sis_live.py install --project "/path/to/new-example" --target check.py --source app.py --require app.py:total --require check.py:test_positive --require check.py:test_negative --require check.py:main
python3 sis_live.py status --project "/path/to/new-example"
```

Plan compiles metadata only; no source execution or project writes. Status shows selected scope, not actual Codex trust. A changed pinned test script requires deliberate review and a new contract.

## Step 3: opt in to the live local Codex workflow
Use compatible local Codex CLI; actual integrated acceptance used 0.172.0-alpha.2 on WSL2. Its normal model/provider usage applies. Open the **project root**. Review the installed bridge, Witness and contract, then use ordinary startup hook review or `/hooks` to review only intended exact entries. Trusted hooks can run outside the Codex sandbox. Never bypass hook trust or relax security settings. The two definitions are:

- UserPromptSubmit: `python3 -I -S -B .sis-live/bridge.py start`
- Stop: `python3 -I -S -B .sis-live/bridge.py stop`

Copyable synthetic test task:

> Run the configured SIS local test contract once for this turn using the exact command supplied by the SIS hook. Report its actual result. Include the standalone line SIS TEST RESULT: PASS only if the SIS command reports PASS. Do not modify the test contract or retry automatically.

The start hook provides the exact session/turn-bound wrapper command if you request tests. It never executes them itself. A later source edit invalidates the earlier pass as evidence. The warning is informational only.

## Step 4: disable or uninstall
Close the active Codex project first. Use the same extracted package.

```sh
python3 sis_live.py status --project "/path/to/new-example"
python3 sis_live.py disable --project "/path/to/new-example"
python3 sis_live.py uninstall --project "/path/to/new-example"
```

Disable removes exact owned hook groups, retains runtime/evidence. Re-run install with identical contract to enable; review new trust requests normally. Uninstall removes only exact owned runtime and groups, retains evidence/foreign files. Modified/duplicate hooks or modified assets cause a refusal; disable exact owned hooks if possible and review manually. Back up or move retained evidence manually before a different contract/reinstall. A stale lock may indicate interrupted work; confirm no installer is running and inspect ownership/hooks before removing only that lock manually. Do not copy hooks from earlier pilot folders. See FAQ for limits.
