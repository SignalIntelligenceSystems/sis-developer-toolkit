# SIS First Check v0.1.7

Local AI coding-session screening by Signal Intelligence Systems Ltd.
Licensed under Apache-2.0; see LICENSE and NOTICE. Contact: hello@signalintelligencesystems.com.

Download [the versioned release](https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/first-check-v0.1.7) and open the standalone HTML in a current desktop browser. To inspect or rebuild the source, extract the source ZIP from that release and open its `index.html`. No registration, network, upload, agent hook or installation is required. Try the synthetic example first. Select only your own authorized completed JSON/JSONL session files. Supported documented subsets include Codex, Claude Code, GitHub Copilot CLI, Gemini CLI, OpenCode, and Qwen Code. Counts are format-specific screening signals, not comparable failure rates or proof of execution. v0.1.7 adds a scoped deterministic recorded tool request/result relationship review, separate from the previous screening counts. A missing candidate is not a clean bill of health. Codex forks with an explicit consecutive copied metadata chain are screened as partial stored history, not fresh child executions. A declared fork lacking copied history is a stored subset. Parent and fork counts are not added; unmatched, repeated, cyclic, late or overlong metadata chains are unreviewed. Fixed rejection reasons and physical line positions do not disclose identities. Codex direct and typed test-command records are reported separately, including exact standard unittest variants and conservative edit activity/ordering.

## Install from public registries or release artifacts

- HTML: open directly.
- Portable ZIP: extract, open SIS-First-Check.html.
- Windows x64 EXE: run to open the local HTML in your default browser. It is unsigned; if blocked, use the HTML rather than bypass security controls. The binary was cross-compiled and inspected; Windows execution has not yet been accepted.
- Debian/Ubuntu: install the local .deb using `sudo dpkg -i ./sis-first-check_0.1.7_all.deb` (xdg-utils, coreutils and browser required), then `sis-first-check`. Remove with `sudo dpkg -r sis-first-check`. Fresh extraction and isolated dpkg-root installation/launcher are tested on Linux; actual host system installation is not tested.
- Python 3.9+: install or upgrade from [PyPI](https://pypi.org/project/sis-first-check/) using `python -m pip install --upgrade sis-first-check`, or install local wheel using `python -m pip install --no-index --no-deps ./sis_first_check-0.1.7-py3-none-any.whl`, then `sis-first-check` or `python -m sis_first_check`. Remove with `python -m pip uninstall sis-first-check`. For a source build without fetching dependencies, setuptools and wheel must already be installed.

- Node.js 18+: the local tarball from the versioned release can be launched without fetching from npm; use `npm install --global ./sis-first-check-0.1.7.tgz`, then `sis-first-check`, or `npx --package ./sis-first-check-0.1.7.tgz sis-first-check`. Or launch the [current npm registry release](https://www.npmjs.com/package/sis-first-check) with `npx --yes sis-first-check`. For exact reproduction, launch the [verified v0.1.7 reference](https://www.npmjs.com/package/sis-first-check/v/0.1.7) with `npx --yes sis-first-check@0.1.7`; the first registry fetch requires internet access.

Launchers support --version, --help and --self-check. Windows, Python and Node additionally support --export PATH, refusing to overwrite an existing destination. Their default launchers create a local temporary HTML copy; delete its temporary folder after closing the browser if desired.

## Reproduce the release

The application is ordinary JavaScript/CSS/HTML with no runtime dependencies. The fixtures are artificial examples. The build script assembles the standalone application from these sources. No private research engine or workflow is part of this release.

```sh
python build-html.py
node tests/test_scanner.cjs
node tests/test_stream.cjs
node tests/test_fork.cjs
node tests/test_p0.cjs
# Optional real-browser acceptance, requires Playwright and a local Chromium binary:
SIS_TEST_CHROMIUM=/path/to/chromium python tests/test_browser.py
SIS_TEST_CHROMIUM=/path/to/chromium python tests/test_fork_browser.py
# Rebuild distributables with official Go compiler, Python/setuptools/wheel, dpkg-deb:
python packaging/build.py --go /path/to/go --out ./release-build
python packaging/verify.py --go /path/to/go --dist ./release-build
```

The embedded HTML hash is pinned in the packaging source. If developing a modified HTML version, update all embedded copies and their expected hash before packaging. The released source contains the exact pinned copies used by the build. Go runtime license/patent text is included for the Windows executable; this does not change the Apache-2.0 license of First Check.
