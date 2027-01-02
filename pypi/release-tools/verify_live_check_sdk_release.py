"""Private proposed prepublication Live Check version/SDK compatibility gate.
Uses only a reviewed local wheel/sdist, exact local dependency wheelhouse and synthetic installed fixture.
No provider calls, credentials, repository writes or publication.
"""
from __future__ import annotations
import argparse, ast, email.parser, email.policy, hashlib, json, os, re, subprocess, sys, tarfile, zipfile
from pathlib import Path

DIRECT={
 "openai-agents":"0.30.0",
 "openai":"3.76.1",
 "opentelemetry-api":"1.46.2",
 "opentelemetry-sdk":"1.46.2",
 "opentelemetry-exporter-otlp-proto-http":"1.46.2",
}
GUARD_PATH="sis_live_check/agents_sdk/sis_agents_addon.py"
ENTRY_PATH="sis_live_check/agents_sdk/entrypoint.py"
QUALIFIED_ENTRY_SHA256="6dfaa8c7a65f9b1ff3bd6b87df6f94539c68e7a4861029b542ef8404ca7ad9d0"
def sha(b):return hashlib.sha256(b).hexdigest()
def normalized(n):return re.sub(r"[-_.]+","-",n).lower()
def require(ok,reason):
 if not ok:raise ValueError(reason)
def exact_sha(p,h):
 require(p.is_file() and h==sha(p.read_bytes()),"artifact_sha256_mismatch")
def metadata(raw):
 return email.parser.BytesParser(policy=email.policy.default).parsebytes(raw)
def check_metadata(meta,expected):
 require(normalized(meta["Name"] or "")=="sis-live-check" and meta["Version"]==expected,"distribution_metadata_version_mismatch")
 require("agents-sdk" in meta.get_all("Provides-Extra",[]),"agents_sdk_extra_missing")
 pins={}
 for spec in meta.get_all("Requires-Dist",[]):
  if not re.search(r"extra\s*==\s*['\"]agents-sdk['\"]",spec):continue
  m=re.fullmatch(r"([A-Za-z0-9._-]+)\s*==\s*([0-9]+\.[0-9]+\.[0-9]+)\s*;\s*extra\s*==\s*['\"]agents-sdk['\"]",spec.strip())
  require(m is not None,"optional_sdk_pin_not_exact")
  n=normalized(m.group(1));require(n not in pins,"duplicate_sdk_direct_pin")
  pins[n]=m.group(2)
 require(pins==DIRECT,"optional_sdk_direct_pins_mismatch")
 return pins
def check_guard(raw,expected):
 tree=ast.parse(raw.decode())
 observe=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="observe"]
 require(len(observe)==1,"qualified_observe_function_missing")
 matches=[]
 for node in ast.walk(observe[0]):
  if not isinstance(node,ast.If):continue
  x=node.test
  if isinstance(x,ast.Compare) and isinstance(x.left,ast.Call) and isinstance(x.left.func,ast.Name) and x.left.func.id=="version" and len(x.left.args)==1 and isinstance(x.left.args[0],ast.Constant) and x.left.args[0].value=="sis-live-check":
   matches.append(node)
 require(len(matches)==1,"qualified_distribution_guard_missing_or_ambiguous")
 node=matches[0];x=node.test
 require(len(x.ops)==1 and isinstance(x.ops[0],ast.NotEq) and len(x.comparators)==1 and isinstance(x.comparators[0],ast.Constant),"qualified_distribution_guard_shape_changed")
 require(x.comparators[0].value==expected,"qualified_distribution_guard_version_mismatch")
 require(len(node.body)==1 and isinstance(node.body[0],ast.Raise) and isinstance(node.body[0].exc,ast.Call) and isinstance(node.body[0].exc.func,ast.Name) and node.body[0].exc.func.id=="RuntimeError","qualified_distribution_guard_not_fail_closed")
 # Direct SDK API callers retain the original independent SDK version gate.
 cls=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="ScopedObserver"]
 require(len(cls)==1,"qualified_scoped_observer_missing")
 init=[n for n in cls[0].body if isinstance(n,ast.FunctionDef) and n.name=="__init__"]
 require(len(init)==1,"qualified_scoped_observer_init_missing")
 sdk_guards=[]
 for n in ast.walk(init[0]):
  if not isinstance(n,ast.If):continue
  t=n.test
  if isinstance(t,ast.Compare) and isinstance(t.left,ast.Call) and isinstance(t.left.func,ast.Name) and t.left.func.id=="version" and len(t.left.args)==1 and isinstance(t.left.args[0],ast.Constant) and t.left.args[0].value=="openai-agents":
   sdk_guards.append(n)
 require(len(sdk_guards)==1,"qualified_direct_sdk_version_guard_missing_or_ambiguous")
 g=sdk_guards[0];t=g.test
 require(len(t.ops)==1 and isinstance(t.ops[0],ast.NotEq) and len(t.comparators)==1 and isinstance(t.comparators[0],ast.Constant) and t.comparators[0].value==DIRECT["openai-agents"] and len(g.body)==1 and isinstance(g.body[0],ast.Raise),"qualified_direct_sdk_version_guard_mismatch")
 return x.comparators[0].value
def check_entry(raw):
 # The same exact entrypoint bytes occur in qualified historical 0.4.0 and
 # current 0.4.8. A future intentional runtime/guard change requires requalification;
 # merely passing on a matching runtime cannot certify that other runtimes remain blocked.
 require(sha(raw)==QUALIFIED_ENTRY_SHA256,"qualified_sdk_runtime_entrypoint_changed")
 tree=ast.parse(raw.decode());matches=[]
 for node in ast.walk(tree):
  if not isinstance(node,ast.For) or not isinstance(node.target,ast.Tuple) or [getattr(x,"id",None) for x in node.target.elts]!=["name","pin"]:continue
  try:pairs=ast.literal_eval(node.iter)
  except (ValueError,TypeError):continue
  matches.append(pairs)
 require(len(matches)==1 and isinstance(matches[0],list),"sdk_direct_pin_runtime_guard_missing")
 pairs=matches[0]
 require(len(pairs)==len(DIRECT) and dict(pairs)==DIRECT,"sdk_direct_pin_runtime_guard_mismatch")
 return dict(pairs)
def check_lock(path):
 specs={}
 for line in path.read_text().splitlines():
  if not line.strip() or line.lstrip().startswith("#"):continue
  m=re.fullmatch(r"([A-Za-z0-9._-]+)==([^\s]+) --hash=sha256:([a-f0-9]{64})",line)
  require(m is not None,"invalid_hash_locked_requirement")
  n=normalized(m.group(1));require(n not in specs,"duplicate_locked_dependency")
  specs[n]=(m.group(2),m.group(3))
 require(all(specs.get(n,(None,None))[0]==v for n,v in DIRECT.items()),"lock_direct_pins_mismatch")
 return specs
def check_wheelhouse(folder,specs):
 require(folder.is_dir(),"local_wheelhouse_unavailable")
 observed={}
 for p in sorted(folder.glob("*.whl")):
  with zipfile.ZipFile(p) as z:
   metas=[n for n in z.namelist() if n.endswith(".dist-info/METADATA")]
   require(len(metas)==1,"wheelhouse_invalid_metadata")
   m=metadata(z.read(metas[0]));n=normalized(m["Name"]);v=m["Version"]
  require(n in specs and n not in observed and specs[n]==(v,sha(p.read_bytes())),"wheelhouse_lock_mismatch")
  observed[n]=v
 require(set(observed)==set(specs),"wheelhouse_roster_incomplete")
 return observed
def read_wheel(path,expected):
 with zipfile.ZipFile(path) as z:
  require(z.testzip() is None,"invalid_wheel_archive")
  names=[n for n in z.namelist() if n.endswith(".dist-info/METADATA")]
  require(len(names)==1,"ambiguous_wheel_metadata")
  pins=check_metadata(metadata(z.read(names[0])),expected)
  guard=z.read(GUARD_PATH);entry=z.read(ENTRY_PATH)
  bound=check_guard(guard,expected);check_entry(entry)
 return guard,entry,pins,bound
def read_sdist(path,expected,guard,entry):
 with tarfile.open(path,"r:gz") as t:
  members={m.name:m for m in t.getmembers() if m.isfile()}
  prefix="sis_live_check-"+expected+"/"
  require(prefix+"PKG-INFO" in members,"sdist_metadata_unavailable")
  def raw(n):return t.extractfile(members[prefix+n]).read()
  check_metadata(metadata(raw("PKG-INFO")),expected)
  require(raw(GUARD_PATH)==guard and raw(ENTRY_PATH)==entry,"wheel_sdist_sdk_guard_mismatch")
 return True
def run(args,env,timeout=120):
 p=subprocess.run([str(x) for x in args],env=env,capture_output=True,timeout=timeout)
 require(p.returncode==0,"subprocess_failed:"+Path(str(args[0])).name+":"+str(p.returncode)+":"+p.stderr.decode(errors="replace")[-800:])
 return p.stdout
def env_for(work,guard=None):
 home=work/"empty-home";home.mkdir(exist_ok=True)
 # Deliberately reconstruct minimal environment, not inherited secrets/proxies.
 e={"HOME":str(home),"PATH":os.environ.get("PATH","/usr/bin:/bin"),"LANG":"C.UTF-8","LC_ALL":"C.UTF-8","TZ":"UTC","PYTHONDONTWRITEBYTECODE":"1","PIP_NO_INDEX":"1","PIP_DISABLE_PIP_VERSION_CHECK":"1","OPENAI_AGENTS_DISABLE_TRACING":"1"}
 if guard:e["PYTHONPATH"]=str(guard)
 return e
def base_install(work,wheel,expected,guard,entry):
 env=env_for(work);venv=work/"installed";run([sys.executable,"-m","venv",venv],env)
 pi=venv/"bin"/"python";run([pi,"-m","pip","--isolated","--disable-pip-version-check","install","--no-index","--no-deps",wheel],env)
 code="""import importlib.metadata as m, importlib.util, json
from pathlib import Path
import sis_live_check
print(json.dumps({'version':m.version('sis-live-check'),'path':str(Path(sis_live_check.__file__).parent),'agents_absent':importlib.util.find_spec('agents') is None}))
"""
 installed=json.loads(run([pi,"-B","-c",code],env))
 require(installed["version"]==expected and installed["agents_absent"] is True,"clean_base_version_or_optional_dependency_mismatch")
 pkg=Path(installed["path"]).resolve()
 require(pkg.is_relative_to(venv.resolve()) and (pkg/"agents_sdk/sis_agents_addon.py").read_bytes()==guard and (pkg/"agents_sdk/entrypoint.py").read_bytes()==entry,"installed_sdk_source_mismatch")
 versions={}
 for name in ("sis-live-check","sis-live-check-claude","sis-live-check-agents"):
  text=run([venv/"bin"/name,"--version"],env).decode().strip()
  label="sis-live-check-agents" if name=="sis-live-check-agents" else "sis-live-check"
  require(re.search(r"^"+re.escape(label)+r" "+re.escape(expected)+r"(?:\s|$)",text) is not None,"installed_console_version_mismatch")
  versions[name]=text
 return venv,versions
def network_guard(work):
 d=work/"network-guard";d.mkdir()
 (d/"sitecustomize.py").write_text("""import os, socket
def deny(*a, **k):
    raise RuntimeError('SIS release SDK smoke forbids network')
socket.socket.connect=deny
socket.socket.connect_ex=deny
socket.create_connection=deny
socket.getaddrinfo=deny
os.environ['SIS_RELEASE_GATE_NETWORK_DISABLED']='1'
""")
 return d
def smoke(work,venv,lock,wheelhouse,expected,expected_pins):
 env=env_for(work);pi=venv/"bin"/"python"
 run([pi,"-m","pip","--isolated","--disable-pip-version-check","install","--no-index","--find-links",wheelhouse,"--require-hashes","-r",lock],env)
 run([pi,"-m","pip","--isolated","--disable-pip-version-check","check"],env)
 code="import importlib.metadata as m, json; print(json.dumps({k:m.version(k) for k in "+repr(list(DIRECT)+["sis-live-check"])+"}))"
 installed=json.loads(run([pi,"-B","-c",code],env))
 require(installed==dict(expected_pins,**{"sis-live-check":expected}),"installed_sdk_direct_or_distribution_version_mismatch")
 guarded=env_for(work,network_guard(work))
 guard_test="""import os,socket
assert os.environ.get('SIS_RELEASE_GATE_NETWORK_DISABLED')=='1'
try:socket.create_connection(('127.0.0.1',9))
except RuntimeError as e:assert str(e)=='SIS release SDK smoke forbids network'
else:raise AssertionError('network guard not active')
"""
 run([pi,"-B","-c",guard_test],guarded)
 input_dir=work/"teaching-input";output_dir=work/"teaching-output"
 run([pi,"-B","-m","sis_live_check.agents_sdk.teaching_fixture",input_dir],guarded)
 raw=run([venv/"bin"/"sis-live-check-agents","--input",input_dir,"--output",output_dir],guarded)
 report=json.loads(raw)
 require(report==json.loads((output_dir/"framework-report.json").read_bytes()),"installed_sdk_report_output_mismatch")
 require(report.get("schema")=="sis-agents-live-check-private-addon/v1" and report.get("run_id")=="teaching-unobserved","installed_sdk_report_schema_or_run_mismatch")
 require(report.get("authenticated") is False and report.get("retry_authorized") is False,"installed_sdk_authority_contract_mismatch")
 d=report.get("dispatch_body",{});t=report.get("live_check",{})
 require(d.get("status")=="unknown" and d.get("retry_authorized") is False and t.get("trace_coverage")=="unknown" and t.get("effect_outcome")=="unknown" and t.get("retry_authorized") is False,"installed_sdk_teaching_unknown_contract_mismatch")
 for filename in ("dispatch-snapshot.json","journal-receipt.json","source-journal.jsonl","manifest.json"):
  require(report.get("binding",{}).get(filename)==sha((input_dir/filename).read_bytes()),"installed_sdk_input_binding_mismatch")
 return {"network_guard_active":True,"provider_calls":False,"direct_installed_versions":installed,"stdout_sha256":sha(raw),"report_sha256":sha((output_dir/"framework-report.json").read_bytes()),"dispatch_body":d["status"],"trace_coverage":t["trace_coverage"],"effect_outcome":t["effect_outcome"],"retry_authorized":False}
def main(argv=None):
 p=argparse.ArgumentParser(description="Live Check qualified product version and actual installed optional SDK prepublication smoke gate")
 p.add_argument("--expected-version",required=True);p.add_argument("--wheel",type=Path,required=True);p.add_argument("--wheel-sha256",required=True)
 p.add_argument("--sdist",type=Path);p.add_argument("--sdist-sha256");p.add_argument("--lock",type=Path,required=True)
 p.add_argument("--wheelhouse",type=Path);p.add_argument("--work-dir",type=Path,required=True);p.add_argument("--check-only",action="store_true")
 a=p.parse_args(argv);stage="before_sdk_work";receipt={"schema":"sis-live-check-sdk-release-gate/v1","expected_version":a.expected_version,"optional_sdk_work_started":False}
 try:
  require(sys.platform.startswith("linux") and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and getattr(sys,"_is_gil_enabled",lambda:True)(),"unqualified_gate_runtime")
  require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+",a.expected_version),"invalid_selected_release_version")
  a.wheel=a.wheel.resolve();a.lock=a.lock.resolve();a.work_dir=a.work_dir.resolve()
  exact_sha(a.wheel,a.wheel_sha256)
  require((a.sdist is None)==(a.sdist_sha256 is None),"sdist_pin_pair_required")
  guard,entry,pins,bound=read_wheel(a.wheel,a.expected_version)
  require(a.wheel.name==f"sis_live_check-{a.expected_version}-py3-none-any.whl","wheel_filename_version_mismatch")
  if a.sdist:
   a.sdist=a.sdist.resolve();exact_sha(a.sdist,a.sdist_sha256)
   require(a.sdist.name==f"sis_live_check-{a.expected_version}.tar.gz","sdist_filename_version_mismatch")
   read_sdist(a.sdist,a.expected_version,guard,entry)
  specs=check_lock(a.lock)
  receipt.update(wheel_sha256=a.wheel_sha256,sdist_sha256=a.sdist_sha256,qualified_distribution_guard=bound,qualified_sdk_runtime_entrypoint_sha256=sha(entry),direct_sdk_pins=pins,lock_sha256=sha(a.lock.read_bytes()),locked_wheel_count=len(specs))
  a.work_dir.mkdir()
  venv,versions=base_install(a.work_dir,a.wheel,a.expected_version,guard,entry)
  receipt["installed_base_versions"]=versions
  if a.check_only:
   receipt.update(result="pass",stage="precheck_complete_no_optional_sdk_work")
  else:
   require(a.wheelhouse is not None,"qualified_local_wheelhouse_required")
   folder=a.wheelhouse.resolve();observed=check_wheelhouse(folder,specs)
   receipt["wheelhouse_locked_roster_verified"]=len(observed)
   receipt["optional_sdk_work_started"]=True;stage="actual_installed_sdk_smoke"
   receipt["smoke"]=smoke(a.work_dir,venv,a.lock,folder,a.expected_version,pins)
   receipt.update(result="pass",stage="installed_sdk_smoke_complete")
 except (ValueError,OSError,KeyError,TypeError,AttributeError,zipfile.BadZipFile,tarfile.TarError,subprocess.TimeoutExpired,SyntaxError) as e:
  receipt.update(result="fail",stage=stage,reason=str(e))
 print(json.dumps(receipt,sort_keys=True,indent=2))
 return 0 if receipt.get("result")=="pass" else 2
if __name__=="__main__":raise SystemExit(main())
