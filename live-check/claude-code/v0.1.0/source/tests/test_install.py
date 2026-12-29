import importlib.util,json,os,pathlib,shutil,subprocess,sys,tempfile,unittest
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import sis_live_claude as sis
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.p=pathlib.Path(self.tmp.name)/"project with spaces åäö";self.p.mkdir()
  for n in ("app.py","check.py"):shutil.copy(ROOT/"example"/n,self.p/n)
  self.args=["--project",str(self.p),"--target","check.py","--source","app.py","--require","app.py:total","--require","check.py:test_positive","--require","check.py:test_negative","--require","check.py:main"]
  self.hp=self.p/".claude/settings.local.json"
 def tearDown(self):self.tmp.cleanup()
 def cli(self,a,args=None,ok=0):
  r=subprocess.run([sys.executable,"-B",str(ROOT/"sis_live_claude.py"),a]+(self.args if args is None else args),capture_output=True,text=True)
  self.assertEqual(r.returncode,ok,r.stdout+r.stderr);return r.stdout+r.stderr
 def install(self):self.cli("install")
 def foreign(self):
  self.hp.parent.mkdir();d={"description":"existing","hooks":{"Stop":[{"matcher":"", "hooks":[{"type":"command","command":"echo foreign","timeout":8}]}],"SessionStart":[]}}
  self.hp.write_text(json.dumps(d));return d
 def read(self):return json.loads(self.hp.read_text())
 def event(self,mode,turn="550e8400-e29b-41d4-a716-446655440000",summary="SIS TEST RESULT: PASS",session="s",**extra):
  names={"start":"UserPromptSubmit","stop":"Stop","interrupt":"Interrupt","failure":"StopFailure"}
  e={"hook_event_name":names[mode],"session_id":session,"prompt_id":turn,"cwd":str(self.p),
     "last_assistant_message":summary,"stop_hook_active":False,"background_tasks":[],"session_crons":[],**extra}
  cfg=self.read()["hooks"][e["hook_event_name"]][-1]["hooks"][0]
  cmd=[cfg["command"],*[arg.replace("${CLAUDE_PROJECT_DIR}",str(self.p)) for arg in cfg["args"]]]
  r=subprocess.run(cmd,cwd=self.p,input=json.dumps(e),text=True,capture_output=True)
  self.assertEqual(r.returncode,0,r.stderr);return json.loads(r.stdout)
 def run_tests(self,turn="550e8400-e29b-41d4-a716-446655440000",session="s",status="PASS"):
  r=subprocess.run([sys.executable,"-B",".sis-live-claude/bridge.py","run-tests","--session="+session,"--turn="+turn],cwd=self.p,text=True,capture_output=True)
  self.assertEqual(json.loads(r.stdout)["status"],status,r.stdout+r.stderr)
 def test_plan_no_write(self):
  before=sorted(self.p.iterdir());self.cli("plan");self.assertEqual(before,sorted(self.p.iterdir()))
 def test_install_idempotence(self):
  self.install();b=self.hp.read_bytes();self.cli("install");self.assertEqual(b,self.hp.read_bytes());self.assertIn("Configured",self.cli("status"))
 def test_existing_unrelated(self):
  old=self.foreign();self.install();d=self.read();self.assertEqual(d["description"],old["description"]);self.assertEqual(d["hooks"]["Stop"][0],old["hooks"]["Stop"][0]);self.cli("uninstall");self.assertEqual(self.read(),old)
 def test_later_foreign_edit(self):
  self.install();d=self.read();d["extra"]="later";d["hooks"]["Stop"].append({"hooks":[{"type":"command","command":"echo later"}]});self.hp.write_text(json.dumps(d));self.cli("uninstall");self.assertEqual(self.read()["extra"],"later");self.assertEqual(len(self.read()["hooks"]["Stop"]),1)
 def test_disable_reenable(self):
  self.install();self.cli("disable");self.assertFalse(self.hp.exists());self.assertIn("Disabled",self.cli("status"));self.install();self.assertTrue(self.hp.is_file())
 def test_uninstall_new(self):
  self.install();self.cli("uninstall");self.assertFalse(self.hp.exists());self.assertFalse((self.p/".sis-live-claude").exists())
 def test_modified_hook_conflict(self):
  self.install();d=self.read();d["hooks"]["Stop"][0]["hooks"][0]["timeout"]=9;self.hp.write_text(json.dumps(d));b=self.hp.read_bytes();self.cli("uninstall",ok=2);self.assertEqual(b,self.hp.read_bytes())
 def test_duplicate_conflict(self):
  self.install();d=self.read();d["hooks"]["Stop"]*=2;self.hp.write_text(json.dumps(d));self.cli("disable",ok=2)
 def test_drift_preserved(self):
  self.install();f=self.p/".sis-live-claude/bridge.py";f.write_text("changed");self.cli("uninstall",ok=2);self.assertEqual(f.read_text(),"changed");self.cli("disable");self.assertFalse(self.hp.exists())
 def test_unknown_folder(self):
  (self.p/".sis-live-claude").mkdir();self.cli("install",ok=2)
 def test_malformed(self):
  self.hp.parent.mkdir();self.hp.write_text('{"hooks":{},"hooks":{}}');self.cli("install",ok=2);self.assertEqual(self.hp.read_text(),'{"hooks":{},"hooks":{}}')
 def test_foreign_exact(self):
  self.hp.parent.mkdir();self.hp.write_text(json.dumps({"hooks":{"Stop":[sis.HOOKS["Stop"]]}}));self.cli("install",ok=2)
 def test_path_escape(self):
  self.cli("install",self.args+["--source","../other.py"],ok=2);self.assertFalse(self.hp.exists())
 def test_bad_qualname(self):
  self.cli("install",self.args+["--require","app.py:missing"],ok=2)
 @unittest.skipIf(os.name=="nt","Native Windows symlink creation may require privileges; review reparse behavior separately")
 def test_symlink_source(self):
  (self.p/"app.py").unlink();(self.p/"app.py").symlink_to(ROOT/"example/app.py");self.cli("install",ok=2)
 @unittest.skipIf(os.name=="nt","Native Windows symlink creation may require privileges")
 def test_symlink_hooks(self):
  other=pathlib.Path(self.tmp.name)/"other";other.write_text("{}");self.hp.parent.mkdir();self.hp.symlink_to(other);self.cli("install",ok=2);self.assertEqual(other.read_text(),"{}")
 @unittest.skipIf(os.name=="nt","Native Windows symlink creation may require privileges")
 def test_symlink_install_folder(self):
  (self.p/".sis-live-claude").symlink_to(ROOT/"example",target_is_directory=True);self.cli("install",ok=2)
 def test_lock(self):
  (self.p/".sis-live-claude-install.lock").write_text("");self.cli("install",ok=2);self.assertFalse(self.hp.exists())
 def test_atomic_failure_rollback(self):
  old=self.foreign();a=type("A",(),{"target":"check.py","source":["app.py"],"require":["check.py:main","app.py:total"]})()
  with patch.object(sis,"atomic",side_effect=OSError("injected")):
   with self.assertRaises(OSError):sis.do_install(self.p,a)
  self.assertEqual(self.read(),old);self.assertFalse((self.p/".sis-live-claude").exists())
 def test_interrupted_assets_recovery(self):
  self.install();self.hp.unlink();self.assertIn("interrupted",self.cli("status"));self.install();self.assertTrue(self.hp.exists())
 def test_matching_stale(self):
  self.install();self.assertIn("run-tests",self.event("start")["hookSpecificOutput"]["additionalContext"]);self.run_tests();self.assertEqual(self.event("stop"),{})
  (self.p/"app.py").write_text("def total(a,b):\n    return a+b+1\n")
  self.assertIn("earlier source snapshot",self.event("stop")["systemMessage"]);self.assertEqual(self.event("stop"),{})
  self.assertIn("Previous recorded SIS advisory",self.event("start","550e8400-e29b-41d4-a716-446655440001")["hookSpecificOutput"]["additionalContext"])
 def test_failed(self):
  self.install();self.event("start");(self.p/"app.py").write_text("def total(a,b):\n    return a-b\n");self.run_tests(status="FAIL");self.assertIn("contradicting",self.event("stop")["systemMessage"])
 def test_missing_and_honest(self):
  self.install();self.event("start");self.assertEqual(self.event("stop",summary="No tests"),{});self.assertIn("not verified",self.event("stop")["systemMessage"])
 def test_test_script_changed(self):
  self.install();self.event("start");(self.p/"check.py").write_text("print('changed')");self.run_tests(status="NOT_VERIFIED")
 def test_evidence_retained(self):
  self.install();self.event("start");self.run_tests();self.cli("uninstall");self.assertTrue((self.p/".sis-live-claude/evidence").is_dir())
 def test_contract_drift(self):
  self.install();f=self.p/".sis-live-claude/contract.json";f.write_text("{}");self.assertIn("Drift",self.cli("status"));self.cli("uninstall",ok=2)
 def test_project_config_preserved(self):
  self.hp.parent.mkdir();cfg=self.hp.parent/"settings.json";cfg.write_text('{"model":"example"}\n')
  before=cfg.read_bytes();self.install();self.cli("uninstall");self.assertEqual(cfg.read_bytes(),before)
 def test_shared_conflict(self):
  self.hp.parent.mkdir();cfg=self.hp.parent/"settings.json";cfg.write_text(json.dumps({"hooks":{"Stop":[sis.HOOKS["Stop"]]}}))
  before=cfg.read_bytes();self.cli("install",ok=2);self.assertEqual(cfg.read_bytes(),before);self.assertFalse(self.hp.exists())
 def test_preexisting_no_hooks_preserved(self):
  self.hp.parent.mkdir();self.hp.write_text('{"model":"demo","permissions":{"allow":[]}}')
  old=self.read();self.install();self.cli("uninstall");self.assertEqual(self.read(),old)
 def test_disable_all_hooks_not_overridden(self):
  self.hp.parent.mkdir();self.hp.write_text('{"disableAllHooks":true}')
  old=self.hp.read_bytes();self.cli("install",ok=2);self.assertEqual(old,self.hp.read_bytes())
 def test_missing_native_prompt_id_not_verified(self):
  self.install();e=self.event("start",prompt_id=None)
  self.assertNotIn("additionalContext",e.get("hookSpecificOutput",{}))
  self.assertIn("not verified",self.event("stop",prompt_id=None)["systemMessage"])
  self.assertFalse((self.p/".sis-live-claude/evidence").exists())
 def test_cross_prompt_receipt_not_reused(self):
  self.install();self.event("start");self.run_tests()
  self.assertIn("not verified",self.event("stop",turn="550e8400-e29b-41d4-a716-446655440001")["systemMessage"])
  self.assertEqual(self.event("stop"),{})
 def test_cross_session_receipt_not_reused(self):
  self.install();self.event("start");self.run_tests()
  self.assertIn("not verified",self.event("stop",session="different")["systemMessage"])
  self.assertEqual(self.event("stop"),{})
 def test_stop_without_claim_closes_prompt(self):
  self.install();self.event("start");self.assertEqual(self.event("stop",summary="not tested"),{})
  self.run_tests(status="NOT_VERIFIED")
  self.assertIn("not verified",self.event("stop")["systemMessage"])
 def test_interrupt_closes_prompt(self):
  self.install();self.event("start");self.assertEqual(self.event("interrupt"),{})
  self.run_tests(status="NOT_VERIFIED");self.assertIn("not verified",self.event("stop")["systemMessage"])
 def test_failure_closes_prompt(self):
  self.install();self.event("start");self.assertEqual(self.event("failure"),{})
  self.run_tests(status="NOT_VERIFIED")
 def test_stop_continuation_does_not_promote(self):
  self.install();self.event("start");self.run_tests()
  self.assertIn("not verified",self.event("stop",stop_hook_active=True)["systemMessage"])
 def test_background_tasks_not_closed(self):
  self.install();self.event("start");self.run_tests()
  self.assertIn("not verified",self.event("stop",background_tasks=[{"id":"local"}])["systemMessage"])
 def test_scheduled_tasks_not_closed(self):
  self.install();self.event("start");self.run_tests()
  self.assertIn("not verified",self.event("stop",session_crons=[{"id":"local"}])["systemMessage"])
 def test_subagent_cannot_reuse_main_prompt(self):
  self.install();self.event("start");self.run_tests()
  self.assertIn("not verified",self.event("stop",agent_id="child")["systemMessage"])
 def test_quoted_claim_is_not_a_verdict(self):
  self.install();self.event("start");self.assertEqual(self.event("stop",summary="```\nSIS TEST RESULT: PASS\n```"),{})
 def test_no_prompt_or_transcript_contents_retained(self):
  self.install();self.event("start",prompt="SYNTHETIC_SECRET_MARKER",transcript_path="/unread/SYNTHETIC_PRIVATE_PATH")
  self.run_tests();self.event("stop",summary="SIS TEST RESULT: PASS")
  for f in (self.p/".sis-live-claude/evidence").rglob("*.json"):
   self.assertNotIn(b"SYNTHETIC_SECRET_MARKER",f.read_bytes());self.assertNotIn(b"SYNTHETIC_PRIVATE_PATH",f.read_bytes())
 def test_stale_bytecode(self):
  import py_compile
  self.install();self.event("start")
  app=self.p/"app.py";app.write_text("def total(a,b):\n    x = 1\n    return a+b\n");st=app.stat()
  py_compile.compile(str(app),doraise=True,invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
  app.write_text("def total(a,b):\n    x = 2\n    return a+b\n");os.utime(app,ns=(st.st_atime_ns,st.st_mtime_ns))
  self.run_tests(status="NOT_VERIFIED");self.assertIn("not verified",self.event("stop")["systemMessage"])
 def test_permission_error(self):
  if os.name!="posix" or os.geteuid()==0:self.skipTest("POSIX nonroot required")
  self.hp.parent.mkdir();self.hp.parent.chmod(0o500)
  try:self.cli("install",ok=2);self.assertFalse((self.p/".sis-live-claude").exists());self.assertFalse(self.hp.exists())
  finally:self.hp.parent.chmod(0o700)
 def test_runtime_contract_drift_no_execution(self):
  self.install();(self.p/".sis-live-claude/contract.json").write_text("{}")
  r=subprocess.run([sys.executable,".sis-live-claude/bridge.py","start"],cwd=self.p,input="{}",capture_output=True,text=True);self.assertNotEqual(r.returncode,0);self.assertFalse((self.p/".sis-live-claude/evidence").exists())
 @unittest.skipUnless(os.name=="nt","Native pinned embeddable runtime only")
 def test_relative_stdlib_origin_guard(self):
  import pkgutil,types,importlib.util
  sp=importlib.util.spec_from_file_location("sis_witness_native_guard",ROOT/"runtime/witness.py")
  w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
  o=w.Observer(pathlib.Path(self.tmp.name)/"observer.jsonl","n",self.p,self.p/"check.py",["app.py","check.py"])
  try:
   code=pkgutil.get_importer.__code__
   frame=types.SimpleNamespace(f_globals=pkgutil.__dict__)
   self.assertTrue(o.is_pinned_embedded_stdlib(frame,code,code.co_filename))
   fake=compile("x=1",code.co_filename,"exec")
   self.assertFalse(o.is_pinned_embedded_stdlib(frame,fake,code.co_filename))
   self.assertFalse(o.is_pinned_embedded_stdlib(types.SimpleNamespace(f_globals={}),code,code.co_filename))
   o.basename.add(pathlib.Path(code.co_filename).name)
   self.assertFalse(o.is_pinned_embedded_stdlib(frame,code,code.co_filename))
  finally:o.finish(False)
if __name__=="__main__":unittest.main()
