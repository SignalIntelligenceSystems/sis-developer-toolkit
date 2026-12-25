import hashlib
import json
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

CLI=Path(__file__).resolve().parents[1]/"evidence_pack.py"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

class PackTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name); self.p=self.base/"project"; self.p.mkdir()
        (self.p/"code.py").write_text("print('synthetic')\n",encoding="utf-8")
        (self.p/"config.json").write_bytes(b'{"seed":7}\n')
        (self.p/"raw.bin").write_bytes(b"\x00\xff\x0d\x0a\x01")
        (self.p/"verification.txt").write_text("synthetic recorded check\n",encoding="utf-8")
        (self.p/"README.md").write_text("Run code.py\n",encoding="utf-8")
        (self.p/"public.txt").write_text("Synthetic example only.\n",encoding="utf-8")
        self.spec=self.base/"spec.json"; self.out=self.base/"private.zip"
        self.data={"title":"PRIVATE TITLE","note":"PRIVATE NOTE","files":[
            {"path":p,"role":r,"share_candidate":p=="public.txt"}
            for p,r in [("code.py","code"),("config.json","config"),("raw.bin","raw_result"),("verification.txt","verification"),("README.md","instructions"),("public.txt","report")]]}
        self.save_spec()
    def tearDown(self): self.temp.cleanup()
    def save_spec(self): self.spec.write_text(json.dumps(self.data),encoding="utf-8")
    def cli(self,*args,ok=True):
        c=subprocess.run([sys.executable,str(CLI),*map(str,args)],capture_output=True,text=True,cwd=self.base)
        if ok:
            self.assertEqual(c.returncode,0,c.stderr); return json.loads(c.stdout)
        self.assertNotEqual(c.returncode,0,c.stdout); return c.stderr
    def create(self,ok=True): return self.cli("create","--project",self.p,"--spec",self.spec,"--output",self.out,ok=ok)
    def manifest(self,path=None): 
        with zipfile.ZipFile(path or self.out) as z: return json.loads(z.read("manifest.json"))
    def mutate(self,target,fn):
        with zipfile.ZipFile(self.out) as s,zipfile.ZipFile(target,"w") as d:
            for info in s.infolist(): d.writestr(info,fn(info.filename,s.read(info)))
    def initgit(self):
        if not shutil.which("git"): self.skipTest("Git unavailable")
        for args in [["init","-b","main"],["config","user.name","SIS Synthetic"],["config","user.email","synthetic@example.invalid"],["add","."],["commit","-m","fixture"]]:
            subprocess.run(["git","-C",str(self.p),*args],check=True,capture_output=True)
        return subprocess.check_output(["git","-C",str(self.p),"rev-parse","HEAD"],text=True).strip()
    def test_roundtrip_exact_binary_and_receipt(self):
        r=self.create(); self.assertEqual(r["archive_sha256"],sha(self.out))
        self.assertEqual(r["missing_roles"],[])
        v=self.cli("verify",self.out,"--expected-sha256",r["archive_sha256"])
        self.assertTrue(v["external_receipt_checked"]); self.assertEqual(v["validity"],"not_assessed")
        dest=self.base/"extracted"; self.cli("extract",self.out,dest)
        for f in self.data["files"]: self.assertEqual((self.p/f["path"]).read_bytes(),(dest/"payload"/f["path"]).read_bytes())
        self.cli("extract",self.out,dest,ok=False)
    def test_nonrepo_unknown_revision(self):
        self.assertIsNone(self.create()["revision"]); self.assertEqual(self.manifest()["source"]["status"],"not_a_repository")
    def test_clean_git_revision_expected_and_blob(self):
        head=self.initgit(); self.data["expected_revision"]=head; self.save_spec()
        r=self.create(); self.assertEqual(r["revision"],head); self.assertEqual(r["git_status"],"clean")
        self.assertTrue(all(f["matches_head_blob"] for f in self.manifest()["files"]))
    def test_dirty_git_tracks_changes_and_omissions(self):
        (self.p/"omitted.txt").write_text("not selected")
        head=self.initgit(); (self.p/"code.py").write_text("changed"); (self.p/"new.txt").write_text("untracked")
        r=self.create(); self.assertEqual(r["git_status"],"dirty"); self.assertEqual(r["revision"],head)
        m=self.manifest(); self.assertIn("omitted.txt",m["unselected_tracked_paths"])
        self.assertTrue(any("new.txt" in s for s in m["source"]["porcelain_records"]))
        self.assertFalse(next(f for f in m["files"] if f["path"]=="code.py")["matches_head_blob"])
    def test_wrong_expected_revision(self):
        self.initgit(); self.data["expected_revision"]="0"*40; self.save_spec()
        self.assertIn("revision",self.create(ok=False)); self.assertFalse(self.out.exists())
    def test_missing_role_flag(self):
        self.data["files"]=self.data["files"][:2]; self.save_spec()
        self.assertEqual(self.create()["missing_roles"],["instructions","raw_result","verification"])
    def test_recursive_selection(self):
        d=self.p/"results"; d.mkdir(); (d/"record.json").write_text("{}")
        self.data["files"].append({"path":"results","role":"raw_result","recursive":True}); self.save_spec()
        self.assertEqual(self.create()["files"],7)
    def test_overlap_rejected(self):
        self.data["files"].append({"path":"code.py","role":"code"}); self.save_spec()
        self.assertIn("overlapping",self.create(ok=False))
    def test_missing_file_rejected(self):
        (self.p/"raw.bin").unlink(); self.create(ok=False); self.assertFalse(self.out.exists())
    def test_traversal_credential_and_absolute_rejected(self):
        for p in ["../secret","/tmp/file",".git/config",".env","keys/private.pem","CON.txt","sub\\escape"]:
            with self.subTest(p=p):
                self.data["files"][0]["path"]=p; self.save_spec(); self.create(ok=False)
    def test_symlink_rejected(self):
        try: (self.p/"link").symlink_to(self.p/"raw.bin")
        except OSError: self.skipTest("symlink unavailable")
        self.data["files"].append({"path":"link","role":"raw_result"}); self.save_spec()
        self.assertIn("symlink",self.create(ok=False))
    def test_no_overwrite_and_inside_source_rejected(self):
        self.create(); before=sha(self.out); self.create(ok=False); self.assertEqual(sha(self.out),before)
        self.cli("create","--project",self.p,"--spec",self.spec,"--output",self.p/"bad.zip",ok=False)
    def test_tamper_detected(self):
        self.create(); target=self.base/"bad.zip"
        self.mutate(target,lambda name,data:b"CHANGED" if name.endswith("/raw.bin") else data)
        self.assertIn("payload mismatch",self.cli("verify",target,ok=False))
        dest=self.base/"unsafe"; self.cli("extract",target,dest,ok=False); self.assertFalse(dest.exists())
    def test_wrong_external_receipt_detected(self):
        self.create()
        self.assertIn("receipt",self.cli("verify",self.out,"--expected-sha256","0"*64,ok=False))
    def test_rewritten_payload_and_manifest_needs_receipt(self):
        r=self.create(); target=self.base/"rewritten.zip"; changed=b"forged"
        def rewrite(name,data):
            if name=="manifest.json":
                m=json.loads(data)
                rec=next(x for x in m["files"] if x["path"]=="raw.bin")
                rec.update(bytes=len(changed),sha256=hashlib.sha256(changed).hexdigest())
                return json.dumps(m).encode()
            return changed if name=="payload/raw.bin" else data
        self.mutate(target,rewrite)
        result=self.cli("verify",target); self.assertEqual(result["validity"],"not_assessed")
        self.cli("verify",target,"--expected-sha256",r["archive_sha256"],ok=False)
    def test_extra_entries_traversal_zip_symlink(self):
        self.create()
        for i,name in enumerate(["payload/extra","../outside","payload/RAW.BIN","payload/dir/../../x","payload/link"]):
            target=self.base/f"bad-{i}.zip"; shutil.copyfile(self.out,target)
            with zipfile.ZipFile(target,"a") as z:
                zi=zipfile.ZipInfo(name)
                if name.endswith("/link"): zi.external_attr=(stat.S_IFLNK|0o777)<<16
                z.writestr(zi,b"unexpected")
            self.cli("verify",target,ok=False)
    def test_duplicate_entry_rejected(self):
        self.create()
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with zipfile.ZipFile(self.out,"a") as z: z.writestr("payload/raw.bin",b"duplicate")
        self.cli("verify",self.out,ok=False)
    def test_share_draft_only_explicit_reviewed_candidates(self):
        self.create(); d=self.base/"share.zip"
        self.cli("share-draft",self.out,"--output",d,"--include","public.txt",ok=False)
        self.cli("share-draft",self.out,"--output",d,"--include","raw.bin","--ack-review",ok=False)
        self.cli("share-draft",self.out,"--output",d,"--include","public.txt","--ack-review")
        m=self.manifest(d); self.assertEqual(m["pack_type"],"share_draft")
        self.assertEqual(m["review_status"],"draft_not_approved_for_external_sharing")
        self.assertNotIn("source",m); self.assertNotIn("PRIVATE",json.dumps(m))
        with zipfile.ZipFile(d) as z: self.assertEqual(set(z.namelist()),{"manifest.json","payload/public.txt"})
        self.cli("share-draft",d,"--output",self.base/"second.zip","--include","public.txt","--ack-review",ok=False)
    def test_case_colliding_source_rejected(self):
        (self.p/"CODE.PY").write_text("other")
        if (self.p/"CODE.PY").samefile(self.p/"code.py"): self.skipTest("case-insensitive filesystem")
        self.data["files"].append({"path":"CODE.PY","role":"code"}); self.save_spec()
        self.create(ok=False)
if __name__=="__main__": unittest.main()
