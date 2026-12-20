"""Repeat the numeric build and compare the saved result, without changing the originals."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
BASE=Path(__file__).resolve().parents[1]
OUTPUTS=['record/record.tsv','record/story_counts.json','record/matched_organisations.tsv',
         'record/additional.tsv','record/categories_by_rank.tsv','record/drawing.tsv',
         'elements.tsv',*(f'ranked_roster_{n}_of_4.png' for n in range(1,5))]

def compare(a,b):
    return sha256(a.read_bytes()).digest()==sha256(b.read_bytes()).digest()

def execute(step,root):
    result=subprocess.run([sys.executable,'-I','-B',str(BASE/'build'/step),str(root)],
                          cwd=BASE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    if result.returncode:
        print(result.stdout)
        raise SystemExit(step+' failed')
    if step in ['check.py','check_claims.py','self_test.py']: print(result.stdout,end='')

def main(out):
    if out.exists(): raise SystemExit('Choose a new output directory. Existing files stay intact.')
    out.mkdir(parents=True)
    for script in ('make_record.py','make_matched.py','details.py','layout.py','build.py','check.py'):
        execute(script,out)
    diff=[name for name in OUTPUTS if not compare(BASE/name,out/name)]
    if diff: raise SystemExit('Rebuilt files differ: '+', '.join(diff))
    print('Identical rebuilt files',len(OUTPUTS))
    execute('check_claims.py',BASE)
    execute('self_test.py',BASE)
    print('Reproduction passed.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    a=p.parse_args()
    main(a.output.resolve())
