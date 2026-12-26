# SIS First Check v0.1.4

Local AI coding-session screening by Signal Intelligence Systems Ltd.
Licensed under Apache-2.0; see LICENSE and NOTICE. Contact: hello@signalintelligencesystems.com.

Download [the versioned release](https://github.com/SignalIntelligenceSystems/sis-developer-toolkit/releases/tag/first-check-v0.1.4) and open the standalone HTML in a current desktop browser. To inspect or rebuild the source, extract the source ZIP from that release and open its `index.html`. No registration, network, upload, agent hook or installation is required. Try the synthetic example first. Select only your own authorized completed JSON/JSONL session files. Supported documented subsets include Codex, Claude Code, GitHub Copilot CLI, Gemini CLI, OpenCode, and Qwen Code. Counts are format-specific screening signals, not comparable failure rates or proof of execution. A missing candidate is not a clean bill of health.

## Install from release artifacts

- HTML: open directly.
- Portable ZIP: extract, open SIS-First-Check.html.
- Windows x64 EXE: run to open the local HTML in your default browser. It is unsigned; if blocked, use the HTML rather than bypass security controls. The exact v0.1.4 binary was cross-compiled and inspected; its Windows launch has not been tested. The earlier v0.1.3 launcher was successfully opened by the owner.
- Debian/Ubuntu: install the local .deb using `sudo dpkg -i ./sis-first-check_0.1.4_all.deb` (xdg-utils, coreutils and browser required), then `sis-first-check`. Remove with `sudo dpkg -r sis-first-check`. Extraction/launcher accepted on Linux; actual Debian system installation not tested.
- Python 3.9+: install from [PyPI](https://pypi.org/project/sis-first-check/) using `python -m pip install sis-first-check`, or install local wheel using `python -m pip install --no-index --no-deps ./sis_first_check-0.1.4-py3-none-any.whl`, then `sis-first-check` or `python -m sis_first_check`. Remove with `python -m pip uninstall sis-first-check`. For a source build without fetching dependencies, setuptools and wheel must already be installed.

Launchers support --version, --help and --self-check. Windows and Python additionally support --export PATH, refusing to overwrite an existing destination. The Windows and Python launchers create a local temporary HTML copy; delete its temporary folder after closing the browser if desired.

## Reproduce the release

The application is ordinary JavaScript/CSS/HTML with no runtime dependencies. The fixtures are artificial examples. The build script assembles the standalone application from these sources. No private research engine or workflow is part of this release.

```sh
python build-html.py
node tests/test_scanner.cjs
node tests/test_stream.cjs
# Optional real-browser acceptance, requires Playwright and a local Chromium binary:
SIS_TEST_CHROMIUM=/path/to/chromium python tests/test_browser.py
# Rebuild distributables with official Go compiler, Python/setuptools/wheel, dpkg-deb:
python packaging/build.py --go /path/to/go --out ./release-build
python packaging/verify.py --go /path/to/go --dist ./release-build
```

The embedded HTML hash is pinned in the packaging source. If developing a modified HTML version, update all embedded copies and their expected hash before packaging. The released source contains the exact pinned copies used by the build. Go runtime license/patent text is included for the Windows executable; this does not change the Apache-2.0 license of First Check.
