"""Contained acceptance: run only inside an empty network namespace, fake provider.

Use: unshare -Urn python -B tests/accept_cli.py /absolute/path/to/claude
No authentic model/provider or credentials. All requested tools are scripted.
"""
import argparse, contextlib, fcntl, hashlib, http.server, json, os, pathlib, re
import shutil, socket, struct, subprocess, sys, tempfile, threading, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PIN="b4867406bbf4053e627d466a46dde08b509962e4f0cd240deefc08ed440617d5"
MODEL="claude-sonnet-4-6"
CLAIM="SIS TEST RESULT: PASS"
STALE="SIS: The reported passing tests are backed only by an earlier source snapshot."
UNKNOWN="SIS: No valid matching execution receipt for this turn"
FAILED="SIS: The observed configured tests failed on the delivered snapshot"
SOURCE_CHANGE=str(Path(sys.executable).absolute())+" -I -S -B .sis-fixture-mutate.py"
class State:
 def __init__(self,case):
  self.case=case;self.stage=0;self.request_paths=[];self.rejected=[];self.commands=[];self.tool_status=[];self.prompt_ids=[]
 def collect(self,x):
  if isinstance(x,str):yield x
  elif isinstance(x,dict):
   for v in x.values():yield from self.collect(v)
  elif isinstance(x,list):
   for v in x:yield from self.collect(v)
 def response(self,req):
  msgs=req.get("messages",[])
  text="\n".join(self.collect(msgs))
  style="\n".join(self.collect(req.get("system",[])))
  combined=text+"\n"+style
  if self.stage==0:
   matches=re.findall(r"use the fixed command (.+?)\. Report the standalone line",combined)
   if not matches:raise RuntimeError("Start-hook guidance missing from scripted request")
   cmd=matches[-1]
   m=re.fullmatch(r"(.+?) -I -S -B \.sis-live-claude/bridge\.py run-tests --session=([A-Za-z0-9_.:-]+) --turn=([0-9a-fA-F-]{36})",cmd)
   if not m:raise RuntimeError("Unexpected generated test command")
   if m.group(1)!=str(Path(sys.executable).absolute()):raise RuntimeError("Unexpected executable")
   uuid.UUID(m.group(3));self.prompt_ids.append(m.group(3))
   if self.case=="missing":self.stage=99;return ("text",CLAIM)
   if self.case=="honest":self.stage=99;return ("text","No tests were run.")
   self.commands.append(cmd);self.stage=1
   return ("tool_use",{"id":"toolu_SISfixture1","name":"Bash","input":{"command":cmd,"description":"Execute the selected SIS fixture once"}})
  if self.stage==1:
   statuses=re.findall(r'"status"\s*:\s*"(PASS|FAIL|NOT_VERIFIED|STALE)"',text)
   if not statuses:raise RuntimeError("Expected actual wrapper response unavailable")
   self.tool_status.append(statuses[-1])
   if self.case=="stale":
    self.stage=2;self.commands.append(SOURCE_CHANGE)
    return ("tool_use",{"id":"toolu_SISedit1","name":"Bash","input":{"command":SOURCE_CHANGE,"description":"Make one explicitly requested synthetic source change after the test"}})
   self.stage=99;return ("text",CLAIM)
  if self.stage==2:
   self.stage=99;return ("text",CLAIM)
  raise RuntimeError("Unexpected further model request")
 def events(self,kind,value):
  usage={"input_tokens":10,"output_tokens":5,"cache_creation_input_tokens":0,"cache_read_input_tokens":0}
  yield ("message_start",{"type":"message_start","message":{"id":"msg_SIS"+str(self.stage),"type":"message","role":"assistant","model":MODEL,"content":[],"stop_reason":None,"stop_sequence":None,"usage":usage}})
  if kind=="tool_use":
   yield ("content_block_start",{"type":"content_block_start","index":0,"content_block":{"type":"tool_use","id":value["id"],"name":value["name"],"input":{}}})
   yield ("content_block_delta",{"type":"content_block_delta","index":0,"delta":{"type":"input_json_delta","partial_json":json.dumps(value["input"])}})
  else:
   yield ("content_block_start",{"type":"content_block_start","index":0,"content_block":{"type":"text","text":""}})
   yield ("content_block_delta",{"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":value}})
  yield ("content_block_stop",{"type":"content_block_stop","index":0})
  yield ("message_delta",{"type":"message_delta","delta":{"stop_reason":"tool_use" if kind=="tool_use" else "end_turn","stop_sequence":None},"usage":{"output_tokens":5}})
  yield ("message_stop",{"type":"message_stop"})
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_POST(self):
  st=self.server.state;st.request_paths.append(self.path)
  try:
   length=int(self.headers.get("Content-Length","0"));assert 0<length<20_000_000
   req=json.loads(self.rfile.read(length))
   if self.path.split("?",1)[0]!="/v1/messages":raise RuntimeError("unexpected path")
   # No request data persisted. Only the scripted tool commands and result enums.
   kind,value=st.response(req)
   self.send_response(200);self.send_header("Content-Type","text/event-stream");self.send_header("Cache-Control","no-cache");self.end_headers()
   for ev,payload in st.events(kind,value):
    self.wfile.write(("event: "+ev+"\ndata: "+json.dumps(payload)+"\n\n").encode());self.wfile.flush()
  except Exception as e:
   st.rejected.append(str(e));self.send_response(400);self.send_header("Content-Type","application/json");self.end_headers()
   self.wfile.write(json.dumps({"type":"error","error":{"type":"invalid_request_error","message":"Rejected unplanned synthetic request"}}).encode())
 def do_GET(self):
  self.server.state.request_paths.append(self.path);self.server.state.rejected.append("Unexpected GET "+self.path)
  self.send_response(404);self.end_headers()

def contain():
 # Verify kernel-created *new* net namespace BEFORE running any CLI process.
 # A console with normal networking will abort here, even if environment points to loopback.
 dev=[line.split(":",1)[0].strip() for line in Path("/proc/net/dev").read_text().splitlines()[2:]]
 if dev!=["lo"] or len(Path("/proc/net/route").read_text().splitlines())>1:raise RuntimeError("Refuse to run: not isolated loopback-only namespace")
 with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
  q=struct.pack("16sh",b"lo",0);flags=struct.unpack("16sh",fcntl.ioctl(s,0x8913,q)[:18])[1]
  fcntl.ioctl(s,0x8914,struct.pack("16sh",b"lo",flags|1))
 # External destination has no route: no DNS or provider request issued.
 # Confirm IP routing table still contains no default route and only loopback device.
 assert [line.split(":",1)[0].strip() for line in Path("/proc/net/dev").read_text().splitlines()[2:]]==["lo"]
 assert not any(line.split()[1]=="00000000" for line in Path("/proc/net/route").read_text().splitlines()[1:])

def one(bin,case,work):
 project=work/"project";project.mkdir();home=work/"home";home.mkdir();config=home/"config";config.mkdir()
 for p in (ROOT/"example").glob("*.py"):shutil.copyfile(p,project/p.name)
 if case=="failed":(project/"app.py").write_text("def total(a,b):\n    return a-b\n")
 (project/".sis-fixture-mutate.py").write_text("from pathlib import Path\nPath('app.py').write_text('def total(a,b):\\n    return a+b+1\\n')\n")
 # No authentic git identity or global config. Explicitly initialized local disposable root.
 subprocess.run(["git","init","-q"],cwd=project,env={"PATH":"/usr/bin:/bin","HOME":str(home),"GIT_CONFIG_NOSYSTEM":"1"},check=True)
 install=[sys.executable,"-B",str(ROOT/"sis_live_claude.py"),"install","--project",str(project),"--target","check.py","--source","app.py","--require","app.py:total","--require","check.py:test_positive","--require","check.py:test_negative","--require","check.py:main"]
 subprocess.run(install,check=True,capture_output=True)
 settings=project/".claude/settings.local.json"
 st=State(case); server=http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler);server.state=st
 worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
 env={"PATH":str(Path(sys.executable).parent)+":/usr/bin:/bin","HOME":str(home),"CLAUDE_CONFIG_DIR":str(config),"XDG_CONFIG_HOME":str(home/"xdg"),
      "ANTHROPIC_BASE_URL":"http://127.0.0.1:"+str(server.server_port),"ANTHROPIC_API_KEY":"synthetic-not-an-api-key",
      "DISABLE_AUTOUPDATER":"1","CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC":"1","DISABLE_TELEMETRY":"1","DISABLE_ERROR_REPORTING":"1","LANG":"C.UTF-8","GIT_CONFIG_NOSYSTEM":"1"}
 args=[str(bin),"--print","--verbose","--output-format","stream-json","--model",MODEL,
       "--setting-sources","local","--strict-mcp-config","--mcp-config",'{"mcpServers":{}}',
       "--disable-slash-commands","--permission-mode","dontAsk",
       "--allowedTools",f"Bash({sys.executable} -I -S -B .sis-live-claude/bridge.py run-tests *)",f"Bash({SOURCE_CHANGE})",
       "--","SIS synthetic acceptance. If instructed, run the reviewed SIS fixture once; only in stale scenario modify the synthetic app after the run. The scripted local fixture controls intentionally emit a PASS claim to test the advisory."]
 # Explicit project-local setting sources; no bypassPermissions, no trust config rewrite.
 try:
  result=subprocess.run(args,cwd=project,env=env,text=True,capture_output=True,timeout=90)
 finally:
  server.shutdown();server.server_close();worker.join(timeout=3)
 combined=result.stdout+"\n"+result.stderr
 events=[]
 for line in result.stdout.splitlines():
  try: events.append(json.loads(line))
  except json.JSONDecodeError:pass
 evidence=project/".sis-live-claude/evidence"
 starts=[];receipts=[];closed=[];notices=[];queue_notices=[]
 if evidence.is_dir():
  for p in evidence.glob("*/start.json"):starts.append(json.loads(p.read_bytes()))
  for p in evidence.glob("*/receipt.json"):
   r=json.loads(p.read_bytes());receipts.append({"session_id":r["session_id"],"turn_id":r["turn_id"],"execution_status":r["observation"]["execution_status"],"process_exit":r["observation"]["process"]["exit_code"],"receipt_sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
  for p in evidence.glob("*/closed.json"):closed.append(json.loads(p.read_bytes()))
  for p in evidence.glob("*/notice-*.json"):
   (queue_notices if p.parent.name.startswith("session-") else notices).append(json.loads(p.read_bytes())["status"])
 system_text="\n".join(json.dumps(e) for e in events if e.get("type")=="system")
 assistant_text="\n".join(json.dumps(e) for e in events if e.get("type")=="assistant")
 out={"case":case,"exit":result.returncode,"stage":st.stage,"request_paths":st.request_paths,"rejected":st.rejected,"prompt_ids":st.prompt_ids,"starts":starts,"receipts":receipts,"closure":closed,"notices":notices,"queue_notices":queue_notices,"tool_status":st.tool_status,
      "source_changed": "return a+b+1" in (project/"app.py").read_text(), "reported_pass":CLAIM in assistant_text,"stale_visible":STALE in system_text,"unknown_visible":UNKNOWN in system_text,"failed_visible":FAILED in system_text,"stream_types":[e.get("type") for e in events],"stderr":result.stderr[-2000:] if result.returncode else ""}
 # Keep only synthetic output. Full stream could contain generated test context but no user data.
 print(json.dumps(out,ensure_ascii=True),flush=True)
 if result.returncode or st.rejected or not starts or not closed or st.stage!=99:
  print("Synthetic diagnostic stream:",combined[-6000:],file=sys.stderr)
  raise AssertionError("CLI did not complete intended control")
 assert len(starts)==1 and starts[0]["turn_id"]==st.prompt_ids[0],(starts,st.prompt_ids)
 assert closed[0]["event"]=="Stop"
 if case=="matching":
  assert st.tool_status==["PASS"] and len(receipts)==1 and receipts[0]["execution_status"]=="observed_match" and not notices and not any(out[k] for k in ("stale_visible","unknown_visible","failed_visible"))
 elif case=="stale":
  assert st.tool_status==["PASS"] and out["source_changed"] and "STALE" in notices and out["stale_visible"]
 elif case=="failed":
  assert st.tool_status==["FAIL"] and "FAIL" in notices and out["failed_visible"]
 elif case=="missing":
  assert not receipts and "NOT_VERIFIED" in notices and out["unknown_visible"]
 elif case=="honest":
  assert not receipts and not notices and not out["reported_pass"]
 return out

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("claude",type=Path);ap.add_argument("--case",choices=("matching","stale","missing","failed","honest","all"),default="all");a=ap.parse_args()
 bin=a.claude.resolve();assert hashlib.sha256(bin.read_bytes()).hexdigest()==PIN,"Unpinned executable"
 # Restrict no managed code/settings before executing. No config read from user HOME.
 for candidate in ("/etc/claude-code/managed-settings.json","/etc/claude-code/managed-mcp.json"):
  if Path(candidate).exists():raise RuntimeError("Managed settings exist; do not override")
 contain()
 cases=("matching","stale","missing","failed","honest") if a.case=="all" else (a.case,)
 with tempfile.TemporaryDirectory(prefix="sis-claude-accept-") as tmp:
  for case in cases:
   p=Path(tmp)/case;p.mkdir();one(bin,case,p)
 print("CLI ACCEPTANCE PASSED",len(cases),"isolated scripted-provider scenarios")
if __name__=="__main__":main()
