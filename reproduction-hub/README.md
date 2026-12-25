# SIS Research Reproduction Hub v0.1.0

**Signal Intelligence Systems Ltd · Public-source material only · 25 December 2026**

Open **index.html** directly in your browser. The catalogue works offline (all content is rendered even without JavaScript); keyword search, reproduction class, finding/example and fresh-check filters are available with JavaScript. Expand a card for requirements, exact reproduction instructions, pinned source, citation, evidence boundary and outside-replication status. Website links open externally only when selected.

18 entries: all eight findings on the observed public research index plus ten public examples. A finding without public executable artifacts is not given a fabricated command. Website findings are identified by their visible V1 publication, not a claimed immutable Git revision; linked code is pinned separately. Both example repositories' public visibility was checked. The public software DOI 10.5281/zenodo.25536836 resolved to Zenodo at the matching pinned revision. Public metadata was checked on 25 December; the Hub is not an automatically refreshed index.

## Reproduction classes

- **Offline aggregate:** recalculate saved numerical inputs; does not rerun original models or produce new source observations.
- **Teaching check:** execute invented controls or structural checks; not a benchmark of models or production behavior.
- **Dependency replay:** actual public program and instructions exist; this Hub did not install dependencies or execute it.
- **Partial replay:** related controls available, but not an exact reproduction of the central historical result.
- **Historical only:** no verified public exact executable path for the original study; read the source and its limitations.

## Fresh reruns included

Run from the extracted folder with Python 3.10+ and Node.js 22+:

```sh
python replay.py all --out new-checks
python replay.py driftproof --out driftproof-only
```

Six actual fixed, local checks were rerun with CPython 3.12.16 and Node 24.24.0: Driftproof paired-input arithmetic, evaluator exercises, structural-semantic aggregate check, causal links, tool correlation fixture, and six teaching cases' structural integrity checker. The release includes the fresh local replay summary. Run the fixed checks yourself to generate execution logs and rebuilt tables. Each source file in public-snapshots was copied from the stated public pinned revision and Git-blob verified. The runner checks hashes and exact inventory before execution. New result directories must not exist. Scripts run using the pinned local version, no network/API/model/hosted product execution. No arbitrary command is loaded from catalogue entries. No private research code or case records are included. These successful reruns are SIS-side repeatability checks, not new independent external replications.

The public-snapshots folder is a limited selection of files required by the six bundled checks, not a full checkout; follow the linked complete repositories for other entries. The original source documents and applicable licensing files are retained alongside inputs. The signed-edit-verifier repository is public; no license was confirmed, so its original files are linked rather than redistributed. The source register distinguishes vendored verified bytes from link-only files fetched through GitHub. All eight website articles were read live and citations supplied; linked article metadata endpoints were identified but not individually checked. External dataset and other related links are not claimed independently fetched. The replay tool does not contact external parties, call paid services or change SIS systems.

## Use from a tool or agent

catalogue.json is the authoritative versioned catalogue. It includes question, claim, reproduction class, source publication, revision, instructions, evidence boundary, citations and optional relations/replay IDs. CSV is a flat export. sources.json records pinned public Git blob identities and inclusion status. results/fresh-public-checks/replay.json records only actual fresh checks, with raw logs beside it. Update catalogue and regenerate offline UI using `python build.py`. Use fixed reviewed replay adapters if adding an executable check, never run a command from external imported data.

The Hub deliberately separates published findings, reproducible public examples, new local reruns, and independent external replication. Driftproof original report arithmetic was independently reproduced by SIS; the Hub does not claim another organization's replication of SIS's result. The public site reports all other historical SIS findings with independent replication unconfirmed.

Use `python -m unittest -v test_hub` for catalogue and source-integrity checks.
