#!/usr/bin/env python3
"""Execution Witness: scoped CPython frame-entry evidence, not an attestation system."""
# Modified by Signal Intelligence Systems Ltd, 2026, from Apache-2.0 public
# Execution Witness: pinned embedded-stdlib ZIP origin/loader and observed
# code identity checks avoid misattributing genuine relative stdlib frames.
# Unknown relative code and watched-basename collisions remain observed.
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import threading
import types
import uuid
import zipimport

SCHEMA = "sis.execution-witness/v0.1"
MAX_EVENTS = 20000
EMBED_STDLIB_SHA = "33c48dd2c3031d27784950aaee96d3d65f916e3c43dd3637ace333a7b9e8021a"


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":" )).encode("ascii")


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def file_hash(path):
    try:
        h = hashlib.sha256()
        with Path(path).open("rb") as f:
            for block in iter(lambda: f.read(65536), b""):
                h.update(block)
        return h.hexdigest()
    except OSError:
        return None


def runtime():
    return {"implementation": sys.implementation.name, "version": list(sys.version_info[:3]),
            "cache_tag": sys.implementation.cache_tag, "optimize": sys.flags.optimize}


def const(c):
    if isinstance(c, types.CodeType):
        return {"code": code_payload(c)}
    if c is Ellipsis:
        return {"type": "ellipsis"}
    if isinstance(c, bytes):
        return {"bytes": c.hex()}
    if isinstance(c, tuple):
        return {"tuple": [const(x) for x in c]}
    if isinstance(c, frozenset):
        return {"frozenset": sorted((const(x) for x in c), key=canonical)}
    return {"type": type(c).__name__, "repr": repr(c)}


def code_payload(c):
    # Filename is deliberately a separate identity field: same bytecode at a
    # different path must not be silently treated as an expected path.
    return {
        "name": c.co_name, "qualname": c.co_qualname, "argcount": c.co_argcount,
        "posonlyargcount": c.co_posonlyargcount, "kwonlyargcount": c.co_kwonlyargcount,
        "nlocals": c.co_nlocals, "stacksize": c.co_stacksize, "flags": c.co_flags,
        "bytecode": c.co_code.hex(), "constants": [const(x) for x in c.co_consts],
        "names": c.co_names, "varnames": c.co_varnames, "freevars": c.co_freevars,
        "cellvars": c.co_cellvars, "firstlineno": c.co_firstlineno,
        "linetable": c.co_linetable.hex(), "exceptiontable": c.co_exceptiontable.hex(),
    }


def code_identity(c):
    return {"qualname": c.co_qualname, "firstlineno": c.co_firstlineno,
            "code_sha256": digest(code_payload(c))}


def inventory(code):
    yield code_identity(code)
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            yield from inventory(c)


def relpath(root, p):
    return Path(p).resolve().relative_to(root).as_posix()


def snapshot(root, files, required):
    root = Path(root).resolve()
    entries = {}
    for f in files:
        p = (root / f).resolve()
        name = relpath(root, p)
        data = p.read_bytes()
        codes = sorted(inventory(compile(data, str(p), "exec", dont_inherit=True, optimize=0)),
                       key=lambda c: (c["firstlineno"], c["qualname"], c["code_sha256"]))
        entries[name] = {"source_sha256": hashlib.sha256(data).hexdigest(),
                         "code_inventory": codes, "required": ["<module>"]}
    for spec in required:
        name, sep, qualname = spec.partition(":")
        if not sep or name not in entries:
            raise ValueError(f"Unknown required source: {spec}")
        matches = [c for c in entries[name]["code_inventory"] if c["qualname"] == qualname]
        if len(matches) != 1:
            raise ValueError(f"Required code name must identify exactly one code object: {spec}")
        if qualname not in entries[name]["required"]:
            entries[name]["required"].append(qualname)
    if not entries:
        raise ValueError("At least one source is required")
    return {"schema": SCHEMA, "runtime": {**runtime(), "optimize": 0}, "sources": entries}


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class Observer:
    def __init__(self, path, nonce, root, target, watched):
        self.f = open(path, "w", encoding="utf-8")
        self.nonce = nonce
        self.root = Path(root).resolve()
        self.target = str(Path(target).resolve())
        self.basename = {Path(p).name for p in watched}
        self.lock = threading.Lock()
        self.count = 0
        self.dropped = 0
        self.errors = 0
        self.seen = {}
        # Windows embeddable Python stores stdlib bytecode in a ZIP with
        # relative co_filename fields. Only the exact pinned archive may be
        # recognized, and only with independently matching loaded code identity.
        archive = Path(sys.executable).resolve().parent / "python313.zip"
        self.embedded_archive = archive if os.name == "nt" and file_hash(archive) == EMBED_STDLIB_SHA else None
        self.embedded_inventory = {}
        self.record("start", {"runtime": runtime(), "pid": os.getpid()})

    def record(self, kind, value):
        self.f.write(json.dumps({"nonce": self.nonce, "seq": self.count,
                                 "kind": kind, **value}, sort_keys=True) + "\n")
        self.f.flush()
        self.count += 1

    def is_pinned_embedded_stdlib(self, frame, code, raw_path):
        if self.embedded_archive is None or Path(raw_path).is_absolute() or Path(raw_path).name.casefold() in {n.casefold() for n in self.basename}:
            return False
        # Unknown relative filenames remain visible, even if they look like stdlib.
        try:
            spec = frame.f_globals.get("__spec__")
            loader = spec.loader
            if type(loader) is not zipimport.zipimporter or Path(loader.archive).resolve() != self.embedded_archive:
                return False
            rel = Path(spec.origin).relative_to(self.embedded_archive)
            if rel.suffix != ".pyc" or rel.with_suffix(".py").as_posix() != Path(raw_path).as_posix():
                return False
            name = spec.name
            key = (name, str(spec.origin))
            if key not in self.embedded_inventory:
                if len(self.embedded_inventory) >= 128:
                    return False
                root_code = loader.get_code(name)
                self.embedded_inventory[key] = {(x["qualname"],x["firstlineno"],x["code_sha256"]) for x in inventory(root_code)}
            ident = code_identity(code)
            return (ident["qualname"],ident["firstlineno"],ident["code_sha256"]) in self.embedded_inventory[key]
        except (AttributeError, OSError, ValueError, TypeError, ImportError):
            return False

    def profile(self, frame, event, arg):
        if event != "call":
            return
        try:
            code = frame.f_code
            raw_path = code.co_filename
            if raw_path.startswith("<") or not raw_path:
                return
            if self.is_pinned_embedded_stdlib(frame, code, raw_path):
                return
            p = str(Path(raw_path).resolve())
            try:
                key = Path(p).relative_to(self.root).as_posix()
            except ValueError:
                if Path(p).name not in self.basename and p != self.target:
                    return
                key = "external:" + p
            with self.lock:
                ident_key = (id(code), p)
                # Retain exact code identity events once per code and path; calls
                # repeated in a loop are not a claim about exact invocation counts.
                if ident_key in self.seen:
                    return
                self.seen[ident_key] = code
                if self.count > MAX_EVENTS:
                    self.dropped += 1
                    return
                self.record("entry", {"path": key, "runtime_filename": p,
                                      "thread_id": threading.get_ident(),
                                      **code_identity(code)})
        except Exception:
            self.errors += 1

    def finish(self, active):
        with self.lock:
            self.record("end", {"observer_active": active, "dropped": self.dropped,
                                "errors": self.errors})
            self.f.close()


def child(event_path, nonce, root, target, watched_json, script_args):
    observer = Observer(event_path, nonce, root, target, json.loads(watched_json))
    hook = observer.profile
    # Paths and argv mimic ordinary script invocation for the scoped target.
    # Python startup differs from a normal shell: -I -S -B, no site initialization.
    sys.path.insert(0, str(Path(target).resolve().parent))
    sys.argv = [target, *script_args]
    threading.setprofile(hook)
    sys.setprofile(hook)
    try:
        runpy.run_path(target, run_name="__main__")
    finally:
        active = sys.getprofile() is hook and threading.getprofile() is hook
        sys.setprofile(None)
        threading.setprofile(None)
        observer.finish(active)


def read_events(path, nonce):
    entries, start, end, problems = [], None, None, []
    try:
        with open(path, encoding="utf-8") as f:
            for i, line in enumerate(f):
                try:
                    e = json.loads(line)
                    if e.get("nonce") != nonce or e.get("seq") != i:
                        problems.append("invalid event correlation or sequence")
                        continue
                    kind = e.get("kind")
                    if end is not None:
                        problems.append("event following end")
                    if kind == "start" and i == 0:
                        start = e
                    elif kind == "entry" and start is not None:
                        entries.append(e)
                    elif kind == "end" and start is not None and end is None:
                        end = e
                    else:
                        problems.append("invalid event structure")
                except (ValueError, AttributeError):
                    problems.append("malformed event")
    except OSError:
        problems.append("observer stream unavailable")
    if start is None:
        problems.append("no start")
    if end is None:
        problems.append("no end")
    elif not end.get("observer_active") or end.get("dropped") or end.get("errors"):
        problems.append("observer reported a coverage gap")
    return entries, start, end, problems


def classify(manifest, entries, problems):
    seen = {}
    unexpected = []
    for e in entries:
        name = e.get("path")
        ident = (e.get("qualname"), e.get("firstlineno"), e.get("code_sha256"))
        expected = manifest["sources"].get(name)
        if expected is None:
            unexpected.append({"path": name, "qualname": e.get("qualname"),
                               "code_sha256": e.get("code_sha256"), "reason": "unexpected scoped path"})
            continue
        allowed = {(c["qualname"], c["firstlineno"], c["code_sha256"]) for c in expected["code_inventory"]}
        if ident not in allowed:
            unexpected.append({"path": name, "qualname": e.get("qualname"),
                               "code_sha256": e.get("code_sha256"), "reason": "compiled identity mismatch"})
        else:
            seen.setdefault(name, set()).add(ident[0])
    missing = [{"path": name, "qualname": n} for name, spec in manifest["sources"].items()
               for n in spec["required"] if n not in seen.get(name, set())]
    # A recorded mismatch remains useful even when there are coverage gaps.
    status = "observed_mismatch" if unexpected else ("insufficient_evidence" if problems or missing else "observed_match")
    return status, unexpected, missing


def snapshot_files(root, manifest):
    return {f: file_hash(root / f) for f in manifest["sources"]}


def validate_manifest(m):
    if m.get("schema") != SCHEMA or m.get("runtime") != {**runtime(), "optimize": 0}:
        raise ValueError("Manifest schema or runtime does not match this observer")
    for p in m["sources"]:
        q = Path(p)
        if q.is_absolute() or ".." in q.parts:
            raise ValueError("Expected paths must be relative to the root")


def run(root, manifest_path, target, script_args, timeout):
    root = Path(root).resolve()
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    validate_manifest(manifest)
    target = (root / target).resolve()
    before = snapshot_files(root, manifest)
    nonce = uuid.uuid4().hex
    with tempfile.TemporaryDirectory(prefix="execution-witness-") as tmp:
        events = Path(tmp) / "events.jsonl"
        cmd = [sys.executable, "-I", "-S", "-B", str(Path(__file__).resolve()), "_child",
               str(events), nonce, str(root), str(target), json.dumps(list(manifest["sources"])),
               *script_args]
        timed_out = False
        # Outputs are written to files; report at most 4KiB of each, never an
        # unbounded in-memory read. Intended for trusted, bounded local scripts.
        with open(Path(tmp) / "stdout", "wb") as out, open(Path(tmp) / "stderr", "wb") as err:
            p = subprocess.Popen(cmd, cwd=root, stdout=out, stderr=err)
            try:
                p.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                p.kill()
                p.wait()
        entries, start, end, problems = read_events(events, nonce)
        if start is not None and start.get("pid") != p.pid:
            problems.append("observer PID does not match supervisor child")
        if start is not None and start.get("runtime") != manifest["runtime"]:
            problems.append("child runtime mismatch")
        if timed_out:
            problems.append("child timed out")
        after = snapshot_files(root, manifest)
        file_rows = [{"path": f, "expected_sha256": e["source_sha256"],
                      "before_sha256": before[f], "after_sha256": after[f],
                      "snapshots_match_expected": before[f] == after[f] == e["source_sha256"]}
                     for f, e in manifest["sources"].items()]
        if any(not row["snapshots_match_expected"] for row in file_rows):
            problems.append("source snapshots differed from expected manifest; code and file evidence remain separate")
        status, unexpected, missing = classify(manifest, entries, problems)
        def preview(name):
            path = Path(tmp) / name
            with path.open("rb") as file:
                return {"preview": file.read(4096).decode("utf-8", errors="replace"),
                        "bytes": path.stat().st_size,
                        "sha256": file_hash(path)}
        return {"schema": SCHEMA, "manifest_sha256": digest(manifest), "run_id": nonce,
                "execution_status": status, "unexpected_entries": unexpected,
                "missing_required_entries": missing, "coverage_problems": problems,
                "observed_entries": entries, "observer_start": start, "observer_end": end,
                "process": {"pid": p.pid, "exit_code": p.returncode, "timed_out": timed_out,
                            "stdout": preview("stdout"), "stderr": preview("stderr")},
                "source_snapshots": file_rows, "event_stream_sha256": file_hash(events),
                "trust_boundary": "parent-observed process and file snapshots; cooperative child Python profiler; not tamper-proof"}


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "_child":
        child(*sys.argv[2:7], sys.argv[7:])
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    s = commands.add_parser("snapshot", help="create expected identities from trusted source")
    s.add_argument("--root", required=True)
    s.add_argument("--source", action="append", required=True)
    s.add_argument("--require", action="append", default=[])
    s.add_argument("--output", required=True)
    r = commands.add_parser("run", help="observe a trusted Python script")
    r.add_argument("--root", required=True)
    r.add_argument("--manifest", required=True)
    r.add_argument("--target", required=True)
    r.add_argument("--output", required=True)
    r.add_argument("--timeout", type=float, default=30)
    r.add_argument("script_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command == "snapshot":
        write_json(args.output, snapshot(args.root, args.source, args.require))
        return 0
    result = run(args.root, args.manifest, args.target, args.script_args, args.timeout)
    write_json(args.output, result)
    print(result["execution_status"])
    return {"observed_match": 0, "observed_mismatch": 2, "insufficient_evidence": 3}[result["execution_status"]]


if __name__ == "__main__":
    raise SystemExit(main())
