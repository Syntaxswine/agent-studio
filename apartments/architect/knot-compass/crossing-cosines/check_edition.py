"""Replay the fixed cosine certificate and a small set of real failure paths."""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile

HERE=Path(__file__).resolve().parent
SOURCES=['curve_laurent.py','reflection-roots.input.json','crossing_certificate.py']
def need(ok,why):
    if not ok:raise ArithmeticError(why)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    expected=(HERE/'certificate.json').read_bytes();rows=[]
    original={n:(HERE/n).read_bytes() for n in SOURCES}
    with tempfile.TemporaryDirectory(prefix='knot-crossing-cosines-') as folder:
        root=Path(folder)
        def fresh():
            for name,body in original.items():(root/name).write_bytes(body)
        for mode in [[],['-O']]:
            fresh();r=subprocess.run([sys.executable,*mode,'-B','crossing_certificate.py'],cwd=root,capture_output=True,text=True,timeout=15)
            need(r.returncode==0,r.stderr);need((root/'certificate.json').read_bytes()==expected,'Saved certificate does not reproduce exactly')
        mutations=[
            ('changed-root-input','reflection-roots.input.json',b'-75,',b'-74,'),
            ('wrong-original-radius','curve_laurent.py',b'a=F(19,50)',b'a=F(18,50)'),
            ('wrong-normal-derivative-sign','crossing_certificate.py',b'fp),-k)',b'fp),k)'),
            ('wrong-Sturm-remainder-sign','crossing_certificate.py',b'chain.append([-x for x in r])',b'chain.append([x for x in r])')
        ]
        for name,file,before,after in mutations:
            fresh();p=root/file;raw=p.read_bytes();need(raw.count(before)==1,'Expected one mutation site');p.write_bytes(raw.replace(before,after))
            r=subprocess.run([sys.executable,'-O','-B','crossing_certificate.py'],cwd=root,capture_output=True,text=True,timeout=15)
            need(r.returncode!=0,'Invalid certificate program accepted '+name)
            rows.append(dict(case=name,refused=True,reason=r.stderr.strip().splitlines()[-1]))
    readme=(HERE/'README.md').read_text(encoding='utf-8');certificate=json.loads(expected)
    for row in certificate['baseFamilies']:
        need(all(bound in readme for bound in row['acuteLineCosine']['outwardDecimal']),'README cosine table differs')
    need(all((HERE/n).read_bytes()==raw for n,raw in original.items()),'Original input changed during replay')
    result=dict(profile='knot-compass-cosine-edition-replay-v1',savedCertificateSHA256=hashlib.sha256(expected).hexdigest(),normalAndOptimizedOutputByteIdentical=True,READMEBoundsChecked=True,failureCases=rows,subprocessTimeoutSeconds=15,temporaryConsumerRemoved=True,sourceFiles=[dict(name=n,sha256=sha(HERE/n)) for n in [*SOURCES,'check_edition.py','README.md']])
    (HERE/'verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(passed=True,normalAndOptimizedByteIdentical=True,failureCases=len(rows))))

if __name__=='__main__':main()
