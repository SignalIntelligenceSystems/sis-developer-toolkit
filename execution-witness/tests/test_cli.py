"""Integration tests exercise witness.py's real subprocess CLI, not helper mocks."""
import json
import os
from pathlib import Path
import py_compile
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "witness.py"


class WitnessCLI(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "fixture"
        self.root.mkdir()
        self.manifest = self.base / "manifest.json"
        self.report = self.base / "report.json"

    def write(self, name, source):
        p = self.root / name
        p.write_text(source, encoding="utf-8")
        return p

    def snapshot(self, files, require=()):
        args = []
        for f in files:
            args += ["--source", f]
        for name in require:
            args += ["--require", name]
        c = subprocess.run([sys.executable, str(CLI), "snapshot", "--root", str(self.root),
                            "--output", str(self.manifest), *args], capture_output=True, text=True)
        self.assertEqual(c.returncode, 0, c.stderr)

    def run_witness(self, target="main.py", timeout=5):
        c = subprocess.run([sys.executable, str(CLI), "run", "--root", str(self.root),
                            "--manifest", str(self.manifest), "--target", target,
                            "--timeout", str(timeout), "--output", str(self.report)],
                           capture_output=True, text=True, timeout=timeout+5)
        self.assertTrue(self.report.exists(), c.stderr)
        return c.returncode, json.loads(self.report.read_text())

    def test_exact_module_and_function(self):
        self.write("main.py", "def execute():\n    return 'accepted'\nprint(execute())\n")
        self.snapshot(["main.py"], ["main.py:execute"])
        rc, r = self.run_witness()
        self.assertEqual(rc, 0)
        self.assertEqual(r["execution_status"], "observed_match")
        self.assertEqual(r["process"]["stdout"]["preview"], "accepted\n")
        self.assertTrue(r["source_snapshots"][0]["snapshots_match_expected"])

    def test_same_output_different_code(self):
        p = self.write("main.py", "value = 1\nprint('accepted')\n")
        self.snapshot(["main.py"])
        matched, prior = self.run_witness()
        self.assertEqual(matched, 0)
        p.write_text("value = 2\nprint('accepted')\n")
        rc, r = self.run_witness()
        self.assertEqual(rc, 2)
        self.assertEqual(r["execution_status"], "observed_mismatch")
        self.assertEqual(prior["process"]["stdout"]["sha256"], r["process"]["stdout"]["sha256"])

    def test_same_source_alternate_path(self):
        src = "print('accepted')\n"
        self.write("main.py", src)
        self.write("alternate.py", src)
        self.snapshot(["main.py"])
        rc, r = self.run_witness(target="alternate.py")
        self.assertEqual(rc, 2)
        self.assertEqual(r["unexpected_entries"][0]["path"], "alternate.py")
        self.assertTrue(r["source_snapshots"][0]["snapshots_match_expected"])

    def test_missing_required_function(self):
        self.write("main.py", "def execute():\n    return 'accepted'\nprint('accepted')\n")
        self.snapshot(["main.py"], ["main.py:execute"])
        rc, r = self.run_witness()
        self.assertEqual(rc, 3)
        self.assertIn({"path": "main.py", "qualname": "execute"}, r["missing_required_entries"])

    def test_stale_timestamp_bytecode(self):
        self.write("main.py", "import operation\nprint(operation.value())\n")
        # A controlled cache-coherence fixture: equal-length module sources
        # and a pre-existing timestamp cache. No malicious code or external input.
        p = self.write("operation.py", "def value():\n    x = 2\n    return 'accepted'\n")
        st = p.stat()
        py_compile.compile(str(p), doraise=True, invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
        p.write_text("def value():\n    x = 1\n    return 'accepted'\n")
        os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
        self.snapshot(["main.py", "operation.py"], ["operation.py:value"])
        rc, r = self.run_witness()
        self.assertEqual(rc, 2)
        self.assertTrue(all(x["snapshots_match_expected"] for x in r["source_snapshots"]))
        self.assertEqual(r["process"]["stdout"]["preview"], "accepted\n")
        self.assertTrue(any(x["path"] == "operation.py" and x["reason"] == "compiled identity mismatch"
                            for x in r["unexpected_entries"]))

    def test_observer_disabled(self):
        self.write("main.py", "import sys\nsys.setprofile(None)\nprint('accepted')\n")
        self.snapshot(["main.py"])
        rc, r = self.run_witness()
        self.assertEqual(rc, 3)
        self.assertIn("observer reported a coverage gap", r["coverage_problems"])

    def test_missing_end(self):
        self.write("main.py", "import os\nos._exit(0)\n")
        self.snapshot(["main.py"])
        rc, r = self.run_witness()
        self.assertEqual(rc, 3)
        self.assertIn("no end", r["coverage_problems"])
        self.assertEqual(r["process"]["exit_code"], 0)

    def test_exception_is_separate_from_identity(self):
        self.write("main.py", "raise RuntimeError('test exception')\n")
        self.snapshot(["main.py"])
        rc, r = self.run_witness()
        self.assertEqual(rc, 0)
        self.assertEqual(r["execution_status"], "observed_match")
        self.assertNotEqual(r["process"]["exit_code"], 0)

    def test_file_only_change_is_not_compiled_identity_mismatch(self):
        p = self.write("main.py", "print('accepted') # a\n")
        self.snapshot(["main.py"])
        p.write_text("print('accepted') # b\n")
        rc, r = self.run_witness()
        self.assertEqual(rc, 3)
        self.assertEqual(r["unexpected_entries"], [])
        self.assertFalse(r["source_snapshots"][0]["snapshots_match_expected"])

    def test_timeout(self):
        self.write("main.py", "import time\ntime.sleep(10)\n")
        self.snapshot(["main.py"])
        rc, r = self.run_witness(timeout=0.25)
        self.assertEqual(rc, 3)
        self.assertTrue(r["process"]["timed_out"])


if __name__ == "__main__":
    unittest.main()
