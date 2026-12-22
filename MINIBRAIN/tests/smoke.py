"""Run locally with Python 3.10+ against a disposable copy."""
from pathlib import Path
import shutil,subprocess,sys,json,tempfile
if not __debug__: raise RuntimeError("Run without -O to enable assertions")
base=Path(__file__).resolve().parents[1]
scratch=tempfile.TemporaryDirectory()
temp=Path(scratch.name)
copy=temp/'Moved brain'
copy.mkdir()
for rel in json.loads((base/'config/system.json').read_text(encoding='utf8'))['required']+['config/system.json']:
 src=base/rel
 if not src.resolve().is_relative_to(base):raise ValueError('Outside package')
 (copy/rel).parent.mkdir(exist_ok=True,parents=True)
 shutil.copyfile(src,copy/rel)
pr=temp/'Project with spaces'
pr.mkdir()
count=0
def run(*args,ok=True):
 global count
 result=subprocess.run([sys.executable,str(copy/'scripts/brain.py'),*args],cwd=temp,text=True,capture_output=True)
 assert result.returncode==(0 if ok else 1) and (ok or 'STOP' in result.stderr),(args,result)
 count+=1
run('setup')
run('init',pr)
assert not list(pr.iterdir())
run('init',pr,'--apply')
assert len(list((pr/'.minibrain').iterdir()))==4
run('init',pr,'--apply',ok=False)
for profile in ['essential','engineering','knowledge','project','specialized','custom']:
 dest=temp/(profile+'.md')
 args=[dest,'--profile',profile]
 if profile=='custom':args+=['--include','standards/CODING_STANDARDS.md']
 run('bundle',*args)
 assert not dest.exists()
 run('bundle',*args,'--apply')
 assert 'A7.30' in dest.read_text(encoding='utf8')
 run('check',*args)
 run('sync',*args,'--apply',ok=False)
p=copy/'IDENTITY.md'
p.write_text(p.read_text(encoding='utf8')+'\nChanged\n',encoding='utf8')
run('check',temp/'engineering.md',ok=False)
run('sync',temp/'v2.md','--apply')
run('check',temp/'v2.md')
run('bundle',temp/'bad.md','--include','../private.md','--apply',ok=False)
with p.open('a',encoding='utf8') as f:f.write('[bad](missing.md)')
run('validate',ok=False)
print('PASS',count,'checks')


scratch.cleanup()
