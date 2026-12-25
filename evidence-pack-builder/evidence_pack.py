#!/usr/bin/env python3
"""SIS Evidence Pack Builder: local, explicit, byte-preserving evidence packages."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import zipfile

VERSION = "0.1.0"
SCHEMA = "sis-evidence-pack/0.1"
ROLES = {"code", "config", "raw_result", "verification", "instructions", "report", "input", "source_archive", "other"}
MAX_FILES = 4096
MAX_MEMBER = 128 * 1024 * 1024
MAX_TOTAL = 512 * 1024 * 1024
HEX = re.compile(r"[0-9a-f]{64}")
RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1,10)), *(f"LPT{i}" for i in range(1,10))}
LIMITS = [
    "Hashes bind bytes, not truth, validity, authorship, authorization or actual execution.",
    "This is an unsigned snapshot; a rewritten manifest and payload can pass internal integrity checks.",
    "Keep the archive SHA-256 separately to check an independently retained receipt.",
    "Source revision and status are observed at packaging time, not at historical execution time.",
    "Selection covers only listed paths; ignored, external, transient and omitted inputs may be missing.",
    "No automatic secret discovery, sanitization, external transmission or publication is performed.",
]
class PackError(Exception): pass

def require(condition, message):
    if not condition: raise PackError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def filehash(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def canonical(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def strict_json(data):
    def pairs(xs):
        result = {}
        for k, v in xs:
            require(k not in result, "duplicate JSON key: " + k)
            result[k] = v
        return result
    return json.loads(data, object_pairs_hook=pairs, parse_constant=lambda x: (_ for _ in ()).throw(PackError("invalid JSON value")))

def portable(name):
    require(isinstance(name, str) and name and len(name) <= 1024, "empty or oversized path")
    bits = name.split("/")
    require(all(b and b not in (".", "..") and not b.endswith((".", " ")) and
        b.split(".")[0].upper() not in RESERVED and
        not re.search(r'[\\:*?"<>|\x00-\x1f\x7f]', b) for b in bits), "unsafe portable path: " + repr(name))
    return name

def permitted(name):
    portable(name)
    bits = [x.lower() for x in name.split("/")]
    require(".git" not in bits and not any(b == ".env" or b.startswith(".env.") or b in ("id_rsa","id_ed25519","credentials.json") or b.endswith((".key",".pem",".pfx",".p12")) for b in bits),
        "excluded likely credential or Git metadata path: " + name)
    return name

def localpath(root, name):
    parts = permitted(name).split("/")
    p = root
    for bit in parts:
        p = p / bit
        require(not p.is_symlink(), "symlink rejected: " + name)
    require(p.is_relative_to(root), "path outside project")
    return p

def read_regular(path):
    require(path.is_file() and not path.is_symlink(), "not a regular file: " + str(path.name))
    s = path.stat()
    require(stat.S_ISREG(s.st_mode) and s.st_size <= MAX_MEMBER, "file too large or not regular")
    with path.open("rb") as f: data = f.read(MAX_MEMBER + 1)
    require(len(data) <= MAX_MEMBER, "file grew over limit")
    return data

def git(root, *args, check=True):
    env = os.environ.copy()
    # Do not inherit caller overrides for repository, index, config, or external diff.
    for key in list(env):
        if key.startswith("GIT_"): del env[key]
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    cp = subprocess.run(["git","-c","core.fsmonitor=false","-c","core.untrackedCache=false","-C",str(root),*args], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    if check: require(cp.returncode == 0, "Git check failed: " + " ".join(args))
    return cp

def git_state(root):
    # A missing repository is explicitly unknown; failure within a repository is not silently downgraded.
    try: result = git(root,"rev-parse","--show-toplevel",check=False)
    except FileNotFoundError: return {"status":"git_unavailable","revision":None}, set()
    if result.returncode:
        require(not (root / ".git").exists(), "Git metadata exists but revision could not be inspected")
        return {"status":"not_a_repository","revision":None},set()
    top = Path(os.fsdecode(result.stdout.rstrip(b"\r\n"))).resolve()
    require(top == root, "project must be repository root, not a nested directory")
    head = git(root,"rev-parse","--verify","HEAD^{commit}").stdout.decode().strip()
    require(re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}",head), "invalid Git revision")
    status = os.fsdecode(git(root,"status","--porcelain=v1","-z","--untracked-files=all").stdout).split("\0")
    tracked = {os.fsdecode(p) for p in git(root,"ls-files","-z").stdout.split(b"\0") if p}
    # Porcelain records include the second path of renames; retain verbatim.
    return {"status":"dirty" if any(status) else "clean", "revision":head,"porcelain_records":[s for s in status if s]}, tracked

def selections(root, spec):
    require(isinstance(spec,dict) and set(spec) <= {"title","files","note","expected_revision"} and isinstance(spec.get("title"),str) and spec["title"].strip(), "spec needs title and files")
    rules = spec.get("files")
    require(isinstance(rules,list) and rules, "at least one file selection is required")
    result={}
    for rule in rules:
        require(isinstance(rule,dict) and set(rule) <= {"path","role","share_candidate","recursive"}, "unknown or malformed selection")
        name=permitted(rule.get("path"))
        role=rule.get("role"); candidate=rule.get("share_candidate",False)
        require(role in ROLES and type(candidate) is bool and type(rule.get("recursive",False)) is bool, "invalid role or flags")
        p=localpath(root,name)
        if p.is_dir():
            require(rule.get("recursive") is True,"directory selection needs recursive: true")
            children=[]
            for base,dirs,files in os.walk(p, followlinks=False):
                for d in dirs: require(not (Path(base)/d).is_symlink(),"symlink directory rejected")
                for f in files:
                    children.append((Path(base)/f).relative_to(root).as_posix())
            require(children, "selected directory is empty")
        else: children=[name]
        for child in sorted(children):
            permitted(child)
            require(child not in result, "overlapping selection: " + child)
            result[child]={"role":role,"share_candidate":candidate}
    require(len(result) <= MAX_FILES, "too many files")
    validate_paths(["payload/"+p for p in result])
    return result

def validate_paths(names):
    seen=set()
    files=set()
    prefixes=set()
    spell={}
    for name in names:
        portable(name)
        fold=name.casefold()
        require(fold not in seen, "duplicate/case-colliding archive path: " + name)
        seen.add(fold); files.add(fold)
        bits=name.split("/")
        for i in range(1,len(bits)+1):
            original="/".join(bits[:i]); k=original.casefold()
            require(spell.get(k,original)==original,"case-colliding path components")
            spell[k]=original
            if i<len(bits): prefixes.add(k)
    require(not files.intersection(prefixes),"file/directory path collision")

def archive_write(out, manifest, payload):
    out=Path(out)
    require(not out.exists() and not out.is_symlink(),"output already exists")
    require(out.parent.is_dir(),"output parent does not exist")
    manifest_bytes=canonical(manifest)
    all_files={"manifest.json":manifest_bytes,**{"payload/"+p:data for p,data in payload.items()}}
    validate_paths(list(all_files))
    require(len(all_files)<=MAX_FILES+1 and all(len(x)<=MAX_MEMBER for x in all_files.values()) and sum(map(len,all_files.values()))<=MAX_TOTAL,"archive size limits exceeded")
    # Exclusive creation; remove incomplete file on failure.
    with out.open("xb") as f:
        try:
            with zipfile.ZipFile(f,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
                for name,data in sorted(all_files.items()):
                    info=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
                    info.compress_type=zipfile.ZIP_DEFLATED; info.external_attr=(stat.S_IFREG|0o600)<<16
                    z.writestr(info,data)
        except Exception:
            f.close(); out.unlink(missing_ok=True); raise
    try:
        verify(out)
    except Exception:
        out.unlink(missing_ok=True); raise
    return {"archive":str(out),"archive_sha256":filehash(out),"bytes":out.stat().st_size,"files":len(payload),"pack_type":manifest["pack_type"]}

def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def create(root,spec_path,out):
    root=Path(root).resolve(strict=True)
    require(root.is_dir(),"project is not a directory")
    out=Path(out).absolute()
    require(not out.is_symlink(),"output symlink rejected")
    require(not out.parent.resolve().is_relative_to(root),"write the pack outside the source project")
    # Read spec separately; spec note/title are local private metadata.
    spec=strict_json(read_regular(Path(spec_path)))
    selected=selections(root,spec)
    before,tracked=git_state(root)
    expected=spec.get("expected_revision")
    if expected is not None:
        require(isinstance(expected,str) and expected==before["revision"],"expected Git revision does not match observed HEAD")
    payload={}; records=[]; total=0
    for p,r in sorted(selected.items()):
        data=read_regular(localpath(root,p)); total+=len(data)
        require(total<=MAX_TOTAL,"selected files exceed archive limit")
        payload[p]=data
        matches=None
        if before["revision"] and p in tracked:
            blob=git(root,"cat-file","blob",before["revision"]+":"+p,check=False)
            if blob.returncode==0: matches=blob.stdout==data
        records.append({"path":p,**r,"bytes":len(data),"sha256":sha(data),"tracked":p in tracked if before["revision"] else None,"matches_head_blob":matches})
    require(selections(root,spec)==selected,"selection changed during capture")
    for p,data in payload.items():
        require(filehash(localpath(root,p))==sha(data),"selected file changed during capture: " + p)
    after,tracked_after=git_state(root)
    require(before==after and tracked==tracked_after,"Git state changed during capture")
    missing=sorted({"code","config","raw_result","verification","instructions"}-{x["role"] for x in records})
    manifest={"schema":SCHEMA,"builder_version":VERSION,"pack_type":"private","title":spec["title"],"created_utc":stamp(),
        "source":before,"selection_note":spec.get("note",""),
        "missing_roles":missing,"unselected_tracked_paths":sorted(tracked-set(selected)),
        "files":records,"limitations":LIMITS}
    rec=archive_write(out,manifest,payload)
    rec.update(git_status=before["status"],revision=before["revision"],missing_roles=missing,omitted_tracked=len(tracked-set(selected)))
    return rec

def verify(path,expected=None):
    path=Path(path)
    require(path.is_file() and not path.is_symlink(),"archive missing or symlink")
    actual=filehash(path)
    if expected is not None:
        require(isinstance(expected,str) and HEX.fullmatch(expected) and actual==expected,"archive receipt SHA-256 mismatch")
    with zipfile.ZipFile(path,"r") as z:
        infos=z.infolist()
        require(0<len(infos)<=MAX_FILES+1,"invalid ZIP entry count")
        names=[i.filename for i in infos]
        validate_paths(names)
        for i in infos:
            mode=(i.external_attr>>16)&0xffff
            require(i.orig_filename==i.filename,"ambiguous ZIP member name")
            require(not i.is_dir() and stat.S_IFMT(mode) in (0,stat.S_IFREG) and not (i.flag_bits&1),"directory, special, symlink or encrypted ZIP entry")
            require(i.file_size<=MAX_MEMBER,"oversized ZIP member")
        require(sum(i.file_size for i in infos)<=MAX_TOTAL,"oversized ZIP expansion")
        require("manifest.json" in names,"manifest missing")
        man=strict_json(z.read("manifest.json"))
        require(isinstance(man,dict) and man.get("schema")==SCHEMA and man.get("pack_type") in {"private","share_draft"},"invalid manifest schema")
        records=man.get("files")
        require(isinstance(records,list) and records and len(records)<=MAX_FILES,"invalid file inventory")
        paths=[]; payload={}
        for rec in records:
            require(isinstance(rec,dict),"invalid file record")
            p=permitted(rec.get("path"))
            require(p not in payload,"duplicate manifest file")
            require(rec.get("role") in ROLES and isinstance(rec.get("sha256"),str) and HEX.fullmatch(rec["sha256"]) and type(rec.get("bytes")) is int and 0<=rec["bytes"]<=MAX_MEMBER,"malformed file record")
            name="payload/"+p; paths.append(name)
            require(name in names,"missing payload: "+p)
            data=z.read(name)
            require(len(data)==rec["bytes"] and sha(data)==rec["sha256"],"payload mismatch: "+p)
            payload[p]=data
        require(set(names)=={"manifest.json",*paths},"unindexed archive entries")
        require(filehash(path)==actual,"archive changed during verification")
    return man,payload,actual

def share(source,out,include,ack,expected=None):
    require(ack,"share draft requires --ack-review; this is not publication approval")
    man,payload,_=verify(source,expected)
    require(man["pack_type"]=="private","share drafts must originate from a private pack")
    require(include and len(set(include))==len(include),"provide unique explicit --include paths")
    index={r["path"]:r for r in man["files"]}
    records=[]
    for p in sorted(include):
        require(p in index and index[p].get("share_candidate") is True,"not an explicitly eligible candidate: "+p)
        r=index[p]; records.append({k:r[k] for k in ("path","role","bytes","sha256")})
    # Never carry title, original manifest, status, omitted names, provenance paths or parent digest into draft.
    draft={"schema":SCHEMA,"builder_version":VERSION,"pack_type":"share_draft","title":"Review-only selected evidence",
        "created_utc":stamp(),"files":records,"limitations":LIMITS,
        "review_status":"draft_not_approved_for_external_sharing"}
    return archive_write(out,draft,{p:payload[p] for p in include})

def extract(path,dest,expected=None):
    man,payload,actual=verify(path,expected)
    dest=Path(dest)
    require(not dest.exists() and not dest.is_symlink(),"extraction destination already exists")
    require(dest.parent.is_dir(),"extraction parent does not exist")
    dest.mkdir(mode=0o700)
    try:
        for name,data in {"manifest.json":canonical(man),**{"payload/"+p:b for p,b in payload.items()}}.items():
            f=dest.joinpath(*name.split("/"))
            f.parent.mkdir(parents=True,exist_ok=True)
            with f.open("xb") as stream: stream.write(data)
        # Exact raw manifest retained; avoid normalization of valid custom JSON.
        with zipfile.ZipFile(path) as z: raw=z.read("manifest.json")
        require(filehash(path)==actual,"archive changed during extraction")
        (dest/"manifest.json").write_bytes(raw)
    except Exception:
        shutil.rmtree(dest); raise
    return {"extracted_to":str(dest),"files":len(payload),"archive_sha256":actual}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version",action="version",version=VERSION)
    subs=parser.add_subparsers(dest="command",required=True)
    p=subs.add_parser("create",help="build a private evidence pack"); p.add_argument("--project",required=True); p.add_argument("--spec",required=True); p.add_argument("--output",required=True)
    p=subs.add_parser("verify",help="check integrity without executing content"); p.add_argument("archive"); p.add_argument("--expected-sha256")
    p=subs.add_parser("extract",help="verify then extract into a new directory"); p.add_argument("archive"); p.add_argument("destination"); p.add_argument("--expected-sha256")
    p=subs.add_parser("share-draft",help="prepare a strictly selected review-only subset"); p.add_argument("archive"); p.add_argument("--output",required=True); p.add_argument("--include",action="append",required=True); p.add_argument("--ack-review",action="store_true"); p.add_argument("--expected-sha256")
    a=parser.parse_args(argv)
    try:
        if a.command=="create": result=create(a.project,a.spec,a.output)
        elif a.command=="verify":
            m,d,h=verify(a.archive,a.expected_sha256)
            result={"integrity":"verified","pack_type":m["pack_type"],"files":len(d),"archive_sha256":h,"external_receipt_checked":a.expected_sha256 is not None,"validity":"not_assessed","external_sharing":"not_authorized"}
        elif a.command=="extract": result=extract(a.archive,a.destination,a.expected_sha256)
        else: result=share(a.archive,a.output,a.include,a.ack_review,a.expected_sha256)
        print(json.dumps(result,indent=2,ensure_ascii=True)); return 0
    except (PackError,OSError,ValueError,TypeError,KeyError,AttributeError,RuntimeError,zipfile.BadZipFile,subprocess.SubprocessError) as e:
        print("Evidence pack error: "+str(e),file=sys.stderr); return 2
if __name__=="__main__": raise SystemExit(main())
