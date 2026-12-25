# SIS Evidence Pack Builder v0.1.0

A standalone, local-only tool by Signal Intelligence Systems Ltd for collecting
experiment evidence without rewriting original data. It separates private
working packages from explicitly selected **review-only share drafts**.
Nothing is uploaded, posted, transmitted, published or executed by the builder.

## Quick start (Python 3.10+; Git optional for non-repository input)

Use the actual versioned script. No package install, API key, model or account
is needed. Tested here on CPython 3.12.16 and Git 2.56.1, Linux. Windows syntax is
the same in PowerShell with a working Python/Git installation; Windows has not
been run-tested.

```sh
python evidence_pack.py --help
python evidence_pack.py create --project examples/synthetic --spec examples/synthetic-spec.json --output synthetic-private.zip
python evidence_pack.py verify synthetic-private.zip
python evidence_pack.py share-draft synthetic-private.zip --output review-draft.zip --include share-candidate.txt --ack-review
python evidence_pack.py verify review-draft.zip
python -B -m unittest discover -s tests -v
```

To build a new package from a real research checkout, prepare a JSON selection
spec (see examples), preferably at a path outside the source checkout. Stop
active writers before packaging. Use an existing output parent outside the
source project.

```sh
python evidence_pack.py create --project path/to/experiment --spec path/to/spec.json --output evidence-private.zip
python evidence_pack.py verify evidence-private.zip
python evidence_pack.py extract evidence-private.zip recovered-evidence
```

Copy the reported `archive_sha256` into an independently retained record. To
check the received bytes against that record, not just against the package's
own manifest:

```sh
python evidence_pack.py verify evidence-private.zip --expected-sha256 SHA256_FROM_SAVED_RECEIPT
```

## Choosing evidence

A concise spec selects files, assigns roles and optionally pins the expected
revision. No implicit whole-repository sweep occurs.

```json
{
  "title": "Research experiment",
  "expected_revision": "replace with exact Git HEAD or omit",
  "note": "Which observation and run are represented here?",
  "files": [
    {"path":"experiment.py","role":"code"},
    {"path":"config.json","role":"config"},
    {"path":"results/raw","role":"raw_result","recursive":true},
    {"path":"results/verification.json","role":"verification"},
    {"path":"README.md","role":"instructions"},
    {"path":"reviewed-summary.md","role":"report","share_candidate":true}
  ]
}
```

Roles: code, config, raw_result, verification, instructions, report, input,
source_archive, other. A directory is included only with explicit
`recursive:true`. Paths are project-relative and portable (no traversal,
symlinks, Git metadata or selected recognizable credential filenames).
Overlapping selections fail rather than changing the file's classification.
A missing selected path fails. Missing major roles and the names of unselected
tracked paths appear in the **private** manifest/receipt. Unknown config or
run provenance should stay unknown, not be filled in by guessing.

At build time the tool reads the actual Git HEAD when the project root is a
repository, records tracked changes/untracked porcelain status, and compares
each included tracked file's raw bytes to its HEAD blob. An expected revision
must match exactly. A dirty tree is captured, not represented as a clean commit
or refused merely for being dirty. An unversioned folder has null revision.
The tool compares the selection, captured bytes and Git state again before
writing. The archive stores exact selected bytes, including binary data and
the local source notes, under `payload/`. File modes, permissions, symlink
targets, timestamps, environment variables, ignored files and unstated
dependencies are not captured implicitly.

## Review-only candidate subset

Every file is private by default. To prepare a draft for internal human review,
mark a file `share_candidate:true` in the private selection spec. Explicitly
list each eligible path while preparing the draft. Inspect its actual content,
filename and licence independently; candidate status is not a security review,
permission or public classification.

```sh
python evidence_pack.py share-draft evidence-private.zip --output review-draft.zip --include reviewed-summary.md --ack-review
python evidence_pack.py verify review-draft.zip
```

The draft contains only the selected payloads and a new minimal manifest.
It does **not** carry the original private title, selection note, Git status,
omission list, parent hash or original complete manifest. A selected file can
itself reveal private content, paths or linked files: the tool does not claim
automatic sanitization. `--ack-review` acknowledges draft handling only.
External sharing requires separate owner approval. Do not send a private evidence package externally without authorization.

## Included acceptance fixture

The included synthetic arithmetic experiment and explicit selection spec are invented examples. They contain no actual user session or internal research data. The test suite creates isolated fixtures covering exact binary roundtrip, receipt comparison, Git revision/dirty-state handling, rejected unsafe paths, modified archives, and review-only subsets.

## Trust boundaries and limitations

- Byte-level SHA-256 integrity is not execution evidence, truth, authority,
  scientific validity, completeness, identity or a signature. Someone who
  rewrites both payload and manifest can pass internal checks. A separately
  retained authentic digest catches changes to that archive.
- Git observations describe the checkout **at packaging time**; they cannot
  prove what executed during the historical experiment. Exact raw HEAD blob
  equality can differ from Git clean status because of filters/line endings.
- The verifier does not execute content or replay experiments. It refuses
  unexpected members, duplicate/ambiguous paths, traversal, special or symlink
  entries, mismatched sizes/hashes and oversized payloads. Extraction goes
  only into a new directory. Limit: 4,096 payload files, 128 MiB per file,
  512 MiB total uncompressed manifest + payload. This v0.1 keeps selected
  payloads in memory, so split larger data sets into separate packages.
- Run in a trusted, stationary local checkout. Git can have local configuration
  and filters. This is not a secure sandbox, atomic filesystem snapshot,
  robust concurrent writer defense, archival storage system, signing service,
  password scanner, automated redactor or authorization system. Avoid
  untrusted repositories and do not supply confidential material to a sharing
  workflow without reviewing it.
- Recognizable sensitive filenames are rejected, but credentials in other
  filenames or file contents are not detected. Git filename/status metadata
  may be sensitive, which is why it is confined to the private manifest.
- A source ZIP produced by the builder is a working evidence artifact, not a
  certification or publication authorization. The tool can be used alongside any local experiment runner or trace analysis workflow.
