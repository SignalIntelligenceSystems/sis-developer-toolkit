import csv,json,re,subprocess,sys,unittest
from pathlib import Path
from html.parser import HTMLParser
import replay
B=Path(__file__).resolve().parent
class Hub(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=json.loads((B/'catalogue.json').read_text())['entries']
        cls.runs=json.loads((B/'results/fresh-public-checks/replay.json').read_text())['results']
    def test_population(self):
        self.assertEqual(len(self.rows),18);self.assertEqual(len({r['id'] for r in self.rows}),18)
        self.assertEqual(sum(r['record_type']=='finding' for r in self.rows),8)
        self.assertEqual(sum(r['kind']=='historical-only' for r in self.rows),5)
    def test_required_fields(self):
        for r in self.rows:
            for k in ['question','expected_result','requirements','instructions','source_url','revision','citation','evidence_boundary','external_evidence']:self.assertTrue(r[k],(r['id'],k))
            self.assertTrue(r['source_url'].startswith('https://'))
            self.assertEqual(r['public_status'],'verified')
            self.assertNotIn('private repository',r['source_url'])
    def test_replay_mapping(self):
        self.assertEqual({r['fresh_check'] for r in self.rows if r['fresh_check']},set(self.runs))
        self.assertEqual(len(self.runs),6)
        self.assertTrue(all(r['status']=='matched' for r in self.runs.values()))
        self.assertTrue(all(r['fresh_check'] is None for r in self.rows if r['kind']=='historical-only'))
    def test_sources(self): self.assertEqual(replay.verify_sources(),33)
    def test_related(self):
        ids={r['id'] for r in self.rows}
        for r in self.rows:self.assertTrue(set(r.get('related',[]))<=ids)
    def test_csv_and_html(self):
        with (B/'catalogue.csv').open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
        self.assertEqual([r['id'] for r in rows],[r['id'] for r in self.rows])
        class Parser(HTMLParser):
            def __init__(self):super().__init__();self.ids=[];self.run=[]
            def handle_starttag(self,tag,attrs):
                if tag=='article':
                    a=dict(attrs);self.ids.append(a['id']);self.run.append(a['data-run'])
        p=Parser();p.feed((B/'index.html').read_text(encoding='utf-8'))
        self.assertEqual(p.ids,[r['id'] for r in self.rows]);self.assertEqual(p.run.count('true'),6)
    def test_build_reproducibility(self):
        html=(B/'index.html').read_bytes();csv=(B/'catalogue.csv').read_bytes()
        subprocess.run([sys.executable,str(B/'build.py')],check=True)
        self.assertEqual((B/'index.html').read_bytes(),html);self.assertEqual((B/'catalogue.csv').read_bytes(),csv)
if __name__=='__main__':unittest.main(verbosity=2)
