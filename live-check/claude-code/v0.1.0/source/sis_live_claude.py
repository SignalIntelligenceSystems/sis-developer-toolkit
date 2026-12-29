"""SIS Live Check beta installer: explicit, project-local, cooperative."""
import argparse, contextlib, hashlib, json, os, re, stat, sys, tempfile
from pathlib import Path
from copy import deepcopy
sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parent
VERSION="0.1.0-claude-beta"
OWN=".sis-live-claude"
# Claude Code v2.1.358: exec-form hook avoids shell injection from paths.
# Use the same reviewed CPython executable for plan/install/status/removal.
HOOKS={event:{"hooks":[{"type":"command","command":str(Path(sys.executable).absolute()),
         "args":["-I","-S","-B","${CLAUDE_PROJECT_DIR}/"+OWN+"/bridge.py",mode],"timeout":5}]}
       for event,mode in (("UserPromptSubmit","start"),("Stop","stop"),("StopFailure","close"),("Interrupt","close"))}
NAMES=("bridge.py","witness.py","contract.json")
LIMIT=1_000_000
def digest(b):return hashlib.sha256(b).hexdigest()
def encode(x):return (json.dumps(x,indent=2,ensure_ascii=True)+"\n").encode()
def fail(s):raise ValueError(s)
def guard(p):
    p=Path(p).absolute()
    for part in (p,*p.parents):
        try: st=part.lstat()
        except FileNotFoundError:continue
        if stat.S_ISLNK(st.st_mode) or getattr(st,"st_file_attributes",0)&0x400:fail("Symlink/reparse path rejected")
    return p
def read(p):
    guard(p)
    if not p.is_file() or p.stat().st_size>LIMIT:fail("Missing, nonregular or oversized file")
    return p.read_bytes()
def parse(b):
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:fail("Duplicate JSON key")
            d[k]=v
        return d
    try:return json.loads(b.decode("utf-8-sig"),object_pairs_hook=pairs,parse_constant=lambda _:fail("Invalid JSON constant"))
    except (UnicodeError,json.JSONDecodeError):fail("Malformed JSON; unchanged")
def atomic(p,data,expected):
    guard(p);actual=read(p) if p.exists() else None
    if actual!=expected:fail("File changed during operation; retry after review")
    fd,tmp=tempfile.mkstemp(prefix=".sis-write-",dir=p.parent)
    try:
        if p.exists():os.chmod(tmp,stat.S_IMODE(p.stat().st_mode))
        with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
        guard(p)
        if (read(p) if p.exists() else None)!=expected:fail("Concurrent change; unchanged")
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def rel(s):
    if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.\-/]{0,199}\.py",s) or "\\" in s:
        fail("Use a project-relative .py path with letters, digits, dot, underscore or hyphen")
    parts=s.split("/")
    if any(x in (".","..","") or x.startswith(".") or x.endswith((".", " ")) or x.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))} for x in parts):
        fail("Unsafe relative path")
    return s
def contract(root,args):
    if not args.target or not args.source or not args.require:fail("Specify --target, --source and --require explicitly")
    target=rel(args.target)
    files=list(dict.fromkeys([target,*map(rel,args.source)]))
    if len(files)<2 or len(files)>32 or len({f.casefold() for f in files})!=len(files):fail("Select 2–32 distinct source files (including test script)")
    req=[]
    for spec in args.require:
        f,sep,name=spec.partition(":")
        if not sep or f not in files or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]{0,119}",name):fail("Required entry must be selected-file.py:qualname")
        req.append(spec)
    req=list(dict.fromkeys(req))
    if len(req)>64 or not any(x.startswith(target+":") for x in req) or not any(not x.startswith(target+":") for x in req):fail("Require at least one test-script and one production code entry")
    for f in files:
        p=guard(root/f);read(p)
        if p.resolve().relative_to(root).as_posix()!=f:fail("Source path alias")
    # Compile only, never execute. Confirm exact unique code objects using existing Witness.
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location("sis_witness_contract",BASE/"runtime/witness.py")
    m=module_from_spec(spec);spec.loader.exec_module(m)
    m.snapshot(root,files,req)
    return {"schema":"sis.live.contract/v0.2","target":target,"sources":files,"required":req,"test_sha256":digest(read(root/target))}
def doc(root):
    p=guard(root/".claude/settings.local.json");raw=read(p) if p.exists() else None
    shared=guard(root/".claude/settings.json")
    if shared.exists():
        settings=parse(read(shared))
        if not isinstance(settings,dict):fail("Malformed shared settings; unchanged")
        if settings.get("disableAllHooks") is True:fail("Shared hooks disabled; review manually")
        if OWN in json.dumps(settings.get("hooks",{})).casefold():fail("SIS-like shared hook; review manually")
    d=parse(raw) if raw is not None else {"hooks":{}}
    if not isinstance(d,dict) or not isinstance(d.get("hooks",{}),dict):fail("Unrecognized settings.local.json structure")
    if d.get("disableAllHooks") is True:fail("Local hooks disabled; review manually")
    h=d.setdefault("hooks",{})
    for event,groups in h.items():
        if not isinstance(groups,list) or any(not isinstance(g,dict) for g in groups):fail("Unrecognized hook group structure")
    return p,raw,d
def exact_counts(d):
    return {ev:d["hooks"].get(ev,[]).count(group) for ev,group in HOOKS.items()}
def suspicious(d):
    # Reject all near-owned command definitions, including different events/matchers.
    for event,groups in d["hooks"].items():
        for group in groups:
            if event in HOOKS and group==HOOKS[event]:continue
            if OWN in json.dumps(group).casefold():return True
    return False
def ownership(root):
    p=guard(root/OWN)
    if not p.exists():return None
    m=guard(p/"install.json")
    if not m.exists():fail("Existing .sis-live-claude directory is not owned; preserve it")
    obj=parse(read(m))
    if not isinstance(obj,dict) or set(obj)!={"schema","version","assets","created_hooks","original_events","original_had_hooks"} or obj.get("schema")!="sis.live.install/v0.2" or obj.get("version")!=VERSION or set(obj.get("assets",{}))!=set(NAMES) or not all(isinstance(v,str) and re.fullmatch(r"[a-f0-9]{64}",v) for v in obj["assets"].values()) or not isinstance(obj["original_had_hooks"],bool) or not isinstance(obj["created_hooks"],bool) or not isinstance(obj["original_events"],list) or not all(isinstance(x,str) for x in obj["original_events"]):fail("Unrecognized ownership manifest")
    return obj
def clean_assets(root,m):
    if not all((root/OWN/n).exists() and digest(read(root/OWN/n))==m["assets"][n] for n in NAMES):return False
    cb=read(root/OWN/"contract.json")
    return read(root/OWN/"bridge.py")==read(BASE/"runtime/bridge.py.in").replace(b"@CONTRACT_SHA@",digest(cb).encode()) and read(root/OWN/"witness.py")==read(BASE/"runtime/witness.py")
def status(root):
    p,raw,d=doc(root);m=ownership(root);c=exact_counts(d)
    if guard(root/".sis-live-claude-install.lock").exists():return "Installer lock exists; stop and inspect before removing a stale lock manually"
    if suspicious(d) or any(n>1 for n in c.values()):return "Conflict: modified or duplicate SIS-like hook; no automatic change"
    if not m:return "Not installed"+("; foreign SIS-like exact hooks present" if any(c.values()) else "")
    if not clean_assets(root,m):return "Drift: installed runtime modified; do not trust; disable is available if exact entries remain"
    cfg=parse(read(root/OWN/"contract.json"))
    try: changed=digest(read(root/cfg["target"]))!=cfg["test_sha256"]
    except (OSError,ValueError):changed=True
    if changed:return "Contract drift: pinned test script missing or changed; no current PASS established. Disable and review."
    if all(n==1 for n in c.values()):return "Configured: four project-local Claude Code hooks; review exact definitions in /hooks (trust is not checked)\nTest script: "+cfg["target"]+"; selected sources: "+", ".join(cfg["sources"])+"; required entries: "+", ".join(cfg["required"])
    if all(n==0 for n in c.values()):return "Disabled or interrupted install: no SIS hook entries"
    return "Partial hook inventory: conflict; disable exact entries or review before reinstall"
@contextlib.contextmanager
def lock(root):
    p=guard(root/".sis-live-claude-install.lock")
    fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    try:os.close(fd);yield
    finally:guard(p);p.unlink()
def remove_exact(root,p,raw,d,m):
    for ev,g in HOOKS.items():
        rows=d["hooks"].get(ev,[])
        if g in rows:rows.remove(g)
        if ev in d["hooks"] and not rows and ev not in m["original_events"]:del d["hooks"][ev]
    if raw is not None:
        if not m["original_had_hooks"] and not d["hooks"]:del d["hooks"]
        # only remove a file we originally created if there are no unrelated settings
        if m["created_hooks"] and d=={"hooks":{}}:
            guard(p)
            if read(p)!=raw:fail("Concurrent change; unchanged")
            p.unlink()
        else:atomic(p,encode(d),raw)
def do_install(root,args,planning=False):
    cfg=contract(root,args);p,raw,d=doc(root);m=ownership(root);counts=exact_counts(d)
    if suspicious(d) or any(n>1 for n in counts.values()):fail("Conflicting SIS-like hooks; unchanged")
    if m is None and any(counts.values()):fail("Unowned matching hooks; unchanged")
    if m:
        if not clean_assets(root,m):fail("Installed assets changed; disable and review")
        if parse(read(root/OWN/"contract.json"))!=cfg:fail("Different contract; uninstall first or use fresh project")
        if all(n==1 for n in counts.values()):return "Already configured; unchanged"
        if any(counts.values()):fail("Partial inventory; disable first")
    if planning and guard(root/".sis-live-claude-install.lock").exists():fail("Installer lock exists; review before proceeding")
    if planning:return "Plan only: install four project-local Claude Code hooks, pin test script, preserve unrelated settings. No trust or test execution.\n"+json.dumps(HOOKS,indent=2)
    made=False;made_codex=False
    if not m:
        folder=root/OWN;stage=Path(tempfile.mkdtemp(prefix=".sis-stage-",dir=root))
        try:
            cb=encode(cfg);bridge=read(BASE/"runtime/bridge.py.in").replace(b"@CONTRACT_SHA@",digest(cb).encode())
            assets={"contract.json":cb,"bridge.py":bridge,"witness.py":read(BASE/"runtime/witness.py")}
            for n,b in assets.items():(stage/n).write_bytes(b)
            m={"schema":"sis.live.install/v0.2","version":VERSION,"assets":{n:digest(b) for n,b in assets.items()},"created_hooks":raw is None,"original_events":list(d["hooks"]),"original_had_hooks":raw is None or "hooks" in parse(raw)}
            (stage/"install.json").write_bytes(encode(m));guard(folder)
            if folder.exists():fail("Unexpected existing install directory")
            stage.rename(folder);made=True
        finally:
            if stage.exists():
                for n in (*NAMES,"install.json"):
                    q=stage/n
                    if q.exists():q.unlink()
                stage.rmdir()
    try:
        if not p.parent.exists():guard(p.parent);p.parent.mkdir();made_codex=True
        for ev,g in HOOKS.items():d["hooks"].setdefault(ev,[]).append(deepcopy(g))
        atomic(p,encode(d),raw)
    except Exception:
        if made and clean_assets(root,m):
            for n in (*NAMES,"install.json"):(root/OWN/n).unlink()
            (root/OWN).rmdir()
        if made_codex and not any(p.parent.iterdir()):p.parent.rmdir()
        raise
    return "Configured locally. Review four exact Claude Code hook definitions in /hooks; no hook trust or tool permissions granted."
def disable(root,uninstall):
    m=ownership(root)
    if not m:return "Not installed; unchanged"
    p,raw,d=doc(root);counts=exact_counts(d)
    if suspicious(d) or any(n>1 for n in counts.values()):fail("Modified/duplicate SIS-like entries; review manually; unchanged")
    if uninstall and not clean_assets(root,m):fail("Modified installed assets; use disable then review manually; unchanged")
    if any(counts.values()):remove_exact(root,p,raw,d,m)
    if not uninstall:return "Disabled exact owned hooks; unrelated settings and local evidence retained"
    for n in (*NAMES,"install.json"):
        q=guard(root/OWN/n)
        q.unlink()
    if not any((root/OWN).iterdir()):(root/OWN).rmdir()
    return "Uninstalled exact owned files and hooks; evidence/foreign files retained"
def main(argv=None):
    a=argparse.ArgumentParser(description="SIS Live Check Claude Code 0.1 — beta, project-local")
    a.add_argument("--version",action="version",version=VERSION)
    a.add_argument("action",choices=("plan","install","status","disable","uninstall"))
    a.add_argument("--project",required=True)
    a.add_argument("--target")
    a.add_argument("--source",action="append")
    a.add_argument("--require",action="append")
    args=a.parse_args(argv)
    try:
        if sys.implementation.name!="cpython" or sys.version_info<(3,11):fail("CPython 3.11+ required")
        root=guard(Path(args.project))
        if not root.is_dir() or root==root.parent or root==Path.home().absolute():fail("Choose a specific project folder, not root/home")
        root=root.resolve()
        if args.action=="status":msg=status(root)
        elif args.action=="plan":msg=do_install(root,args,True)
        else:
            with lock(root):
                msg=do_install(root,args) if args.action=="install" else disable(root,args.action=="uninstall")
        print(msg);return 0
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as e:
        print("SIS Live Check: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
