#!/usr/bin/env python3
"""Simple local entry point for the public SIS Developer Toolkit."""
import argparse, datetime, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
W=BASE/'execution-witness'; E=BASE/'evidence-pack-builder'; H=BASE/'reproduction-hub'
def run(cwd,argv):
    return subprocess.run(list(map(str,argv)),cwd=cwd,check=True)
def py(cwd,*argv): return run(cwd,[sys.executable,'-B',*argv])
def demo(out=None):
    out=Path(out).resolve() if out else BASE/'runs'/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out.mkdir(parents=True,exist_ok=False)
    project=out/'synthetic';project.mkdir()
    shutil.copyfile(W/'examples/hello.py',project/'hello.py')
    expected=project/'expected.json'; observed=project/'observed.json'
    py(W,'witness.py','snapshot','--root',project,'--source','hello.py','--require','hello.py:service','--output',expected)
    py(W,'witness.py','run','--root',project,'--manifest',expected,'--target','hello.py','--output',observed)
    report=json.loads(observed.read_text(encoding='utf-8'))
    verification=project/'verification.json'
    verification.write_text(json.dumps({'observed_report_sha256':hashlib.sha256(observed.read_bytes()).hexdigest(),'scope':'Local report content digest and successful Witness CLI return; not independently verified code execution or effect.'},indent=2),encoding='utf-8')
    (project/'README.md').write_text('Synthetic hello.py example. Run the toolkit demo to repeat the observed entry checks. The manifest is created before the run; output is not independent effect proof.\n',encoding='utf-8')
    spec=out/'selection.json'; spec.write_text(json.dumps({'title':'Synthetic Witness demo','files':[{'path':f,'role':r} for f,r in [('hello.py','code'),('expected.json','config'),('observed.json','raw_result'),('verification.json','verification'),('README.md','instructions')]]},indent=2),encoding='utf-8')
    pack=out/'evidence-private.zip'
    py(E,'evidence_pack.py','create','--project',project,'--spec',spec,'--output',pack)
    digest=hashlib.sha256(pack.read_bytes()).hexdigest()
    py(E,'evidence_pack.py','verify',pack,'--expected-sha256',digest)
    (out/'SHA256.txt').write_text(digest+'  evidence-private.zip\n',encoding='utf-8')
    print('Demo completed:',out)
    print('Open public research catalogue:',H/'index.html')
def tests():
    py(W,'-m','unittest','discover','-s','tests','-v')
    py(E,'-m','unittest','discover','-s','tests','-v')
    py(H,'-m','unittest','-v','test_hub')
    node=shutil.which('node')
    if not node: print('Node.js unavailable; JavaScript catalogue test not run.');return 2
    run(H,[node,'test_ui.mjs'])
    return 0
def menu():
    print('SIS Developer Toolkit\n1. Run synthetic Witness + evidence pack demo\n2. Run local regression tests\n3. Browse public research catalogue (file path)\n4. Re-run six public research checks\n5. Show tool instructions\n0. Exit')
    n=input('Choose: ').strip()
    if n=='0':return 0
    if n=='1':demo();return 0
    if n=='2':return tests()
    if n=='3':print(H/'index.html');return 0
    if n=='4':
        out=BASE/'runs'/('replay-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
        out.parent.mkdir(exist_ok=True)
        py(H,'replay.py','all','--out',out);return 0
    if n=='5':
        for p in (W,E,H):print(p/'README.md')
        return 0
    return 1
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['menu','demo','test']);p.add_argument('--out');a=p.parse_args()
    try:
        if a.command=='menu':return menu()
        if a.command=='test':return tests()
        demo(a.out);return 0
    except (OSError,ValueError,subprocess.CalledProcessError) as e:
        print('Toolkit:',e,file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
