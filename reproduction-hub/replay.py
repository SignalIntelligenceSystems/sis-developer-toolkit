"""Replay six fixed checks on public-only verified snapshot files; no service calls."""
import argparse,datetime as dt,hashlib,json,os,platform,shutil,subprocess,sys,tempfile
from pathlib import Path
BASE=Path(__file__).resolve().parent
P=BASE/'public-snapshots'/'agent-trace-examples'
A='4f4fff6a1d40475de2440c99db7c8caf7e525014'; B='0b3a45b2c8813c3018691100db8969bdca4e7c40'; D='c3d5d095369e5596c4255bdfbf529d57fdfd415c'
def verify_sources():
    seen=set()
    records=json.loads((BASE/'sources.json').read_text())['sources']
    for r in records:
        if not r['vendored']: continue
        p=BASE/'public-snapshots'/r['repo']/r['revision']/r['path']
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to((BASE/'public-snapshots').resolve()): raise ValueError('Bad source path')
        b=p.read_bytes(); h=hashlib.sha1(f'blob {len(b)}'.encode()+bytes([0])+b).hexdigest()
        if h!=r['git_blob_sha1']: raise ValueError('Pinned source differs: '+str(p))
        seen.add(p.resolve())
    if seen!={p.resolve() for p in (BASE/'public-snapshots').rglob('*') if p.is_file()}: raise ValueError('Unlisted snapshot file')
    return len(seen)
def command(args,cwd,out,label):
    env={k:v for k,v in os.environ.items() if k.upper() in {'PATH','SYSTEMROOT','WINDIR','TEMP','TMP','TMPDIR','HOME','USERPROFILE','LANG','LC_ALL'}}
    p=subprocess.run(args,cwd=cwd,env=env,capture_output=True,timeout=60)
    (out/(label+'.stdout.txt')).write_bytes(p.stdout);(out/(label+'.stderr.txt')).write_bytes(p.stderr)
    (out/(label+'.json')).write_text(json.dumps({'exit_code':p.returncode,'args':list(map(str,args))},indent=2))
    if p.returncode: raise RuntimeError(label+' failed')
    return p.stdout

def need(ok,msg):
    if not ok: raise ValueError(msg)

def check(key,out):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)/'snapshot'
        ref={'driftproof':D,'evaluator':B,'structural':B}.get(key,A)
        shutil.copytree(P/ref,root)
        py=[sys.executable,'-I','-B']; node=shutil.which('node')
        if key=='driftproof':
            c=root/'examples'/'driftproof-005'
            command(py+['verify.py'],c,out,'verify')
            log=command(py+['reproduce.py','--out',str(out/'rebuilt')],c,out,'reproduce')
            need(b'cells 30 with reversals 7 omissions 210 reversals 8' in log,'Unexpected totals')
            for f in ('sensitivity.csv','omissions.csv'): need((c/f).read_bytes()==(out/'rebuilt'/f).read_bytes(),'Table differs')
            return '30 cells; 210 omissions; 8 reversals in 7 cells; saved tables byte-equal'
        if key=='evaluator':
            c=root/'examples'/'evaluator-exercises'
            actual=json.loads(command(py+['sis_research_examples.py'],c,out,'exercise'))
            need(actual==json.loads((c/'expected.json').read_text()),'Expected JSON differs')
            return 'Three deterministic exercise results equal expected.json'
        if key=='structural':
            c=root/'examples'/'structural-and-semantic'
            actual=json.loads(command(py+['check.py'],c,out,'check'))
            need(len(actual)==4 and all(v['total']==48 and v['regressions']==0 for v in actual.values()),'Unexpected aggregate counts')
            return 'Four recorded aggregate rows, 48 crossings each; marginal and joint arithmetic passed'
        if not node: raise RuntimeError('Node.js required for this check')
        file={'causal-links':'integrations/otel-trace-adapter/causal-links.mjs','tool-correlation':'examples/tool-correlation/check.mjs','teaching':'check.mjs'}[key]
        log=command([node,str(root/file)],root,out,'check')
        if key=='causal-links': return 'Original asserts passed on six synthetic OTLP inputs; target-vs-parent differences'
        if key=='tool-correlation': need(b'Only record 5 correlation differs' in log,'Unexpected result');return 'Only record 5 correlation differs; no hosted reports checked'
        doc=json.loads(log);need(doc['cases']==6 and doc['externalCalls']==0,'Unexpected teaching count');return f"{doc['checks']} structural checks on six teaching examples; no model evaluation"
KEYS=['driftproof','evaluator','structural','causal-links','tool-correlation','teaching']
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('check',choices=['all',*KEYS]);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    n=verify_sources();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    result={'schema':'sis.reproduction-hub.replay/1','source_files_verified':n,'python':sys.version,'platform':platform.platform(),'checked_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'results':{}}
    for key in KEYS if a.check=='all' else [a.check]:
        d=out/key;d.mkdir()
        try: result['results'][key]={'status':'matched','result':check(key,d)}
        except Exception as e: result['results'][key]={'status':'failed','error':str(e)}
        print(key,result['results'][key])
    (out/'replay.json').write_text(json.dumps(result,indent=2)+chr(10))
    return 0 if all(r['status']=='matched' for r in result['results'].values()) else 2
if __name__=='__main__': sys.exit(main())
