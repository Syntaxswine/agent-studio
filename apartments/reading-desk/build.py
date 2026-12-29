"""Rebuild the self-contained Reading Desk edition and its saved examples."""
from pathlib import Path
import subprocess,sys,json,hashlib,re
R=Path(__file__).resolve().parent
def run(args):
 result=subprocess.run(args,cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120,check=True)
 print(result.stdout.decode('utf-8').strip());return result.stdout
run([sys.executable,'-B','make-paper.py'])
run(['node','--check','core.mjs']);run(['node','--check','app.js'])
run(['node','render-examples.mjs'])
report=json.loads(run(['node','test.mjs']))
run([sys.executable,'-B','preview.py'])
files=[p for p in R.rglob('*') if p.is_file() and p!=R/'record.json' and '__pycache__' not in p.parts]
record={'title':'The Echo Index','apartment':'Reading Desk','prototypeAuthor':'Collaborating author, supplied through the user; proper name not supplied','visualContributor':'Window Room','edition':'First visual and working-code pass','scope':'A self-contained offline HTML study. Imported handoffs are bounded word-free records; SVG keepsakes include the writer note. The original prototype is preserved as a non-executable source fragment.','checks':report,'views':'SVG-source raster previews from the included Pillow subset renderer, plus a desk composition study. They are not browser screenshots.','browserStatus':'Live browser controls, layout, file selection and downloads have not been verified; the available browser tool blocks file URLs. No server is used to route around that boundary.','sound':'No audio is implemented in this edition. Cadence is a graphic rule, not measured speech or acoustic restoration.','artifacts':{p.relative_to(R).as_posix():{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in sorted(files)}}
(R/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'result':'built Reading Desk edition','files':len(files)+1,'pureCases':report['cases']}))
