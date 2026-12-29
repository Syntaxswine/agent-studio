from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
import copy,hashlib,importlib.util,json,subprocess,sys
import numpy as np
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
def snap():return {p.relative_to(HERE).as_posix():sha(p) for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ['check.json','fixed-source.json']}
class Links(HTMLParser):
    def __init__(self,owner):super().__init__();self.owner=owner;self.count=0
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ['href','src'] and v:
                u=urlparse(v);p=(self.owner.parent/unquote(u.path)).resolve();need(not u.scheme and not u.netloc and p.is_relative_to(HERE.resolve()) and p.is_file(),'Nonlocal/missing private link');self.count+=1
def negative(name,fn):
    try:fn()
    except ValueError:return dict(case=name,result='refused')
    raise ValueError('Negative did not refuse '+name)
def main():
    before=snap();run=subprocess.run([sys.executable,'-B','study.py'],cwd=HERE,capture_output=True,text=True);need(run.returncode==0,run.stderr);need(before==snap(),'Private saved-source/output regeneration drift');record=json.loads((HERE/'record.json').read_text());need(all(sha(HERE/p)==h for p,h in record['outputs'].items()),'Saved file hash changed');origin=json.loads((HERE/'origin.json').read_text());palette=origin['paletteRgbCode'];spec=importlib.util.spec_from_file_location('private_proportion_study',HERE/'study.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    for row in record['canvases']:m.fixed_palette(row['paintedPaletteRgbCode'],palette)
    def area_result(row):
        weights=np.array(row['originalColourAreaFractions']);need(np.all(weights>0) and abs(weights.sum()-1)<1e-12,'Native paint shares invalid');need(np.max(abs(weights@np.array(palette)-row['residueRgbCode']))<1e-9,'Residue no longer follows actual surface shares')
    for row in record['canvases']:area_result(row)
    equal=np.mean(np.array(palette),axis=0);need(np.max(abs(equal-record['equalShareControlRgbCode']))<1e-12,'Equal-share control drift');need(np.ptp(np.array([r['residueRgbCode'] for r in record['canvases']]),axis=0).max()>20,'Different emphasis left no material numeric variation')
    bad=copy.deepcopy(record['canvases'][0]['paintedPaletteRgbCode']);bad[0][0]+=1;neg=[negative('different-colour-set',lambda:m.fixed_palette(bad,palette))];bad=copy.deepcopy(record['canvases'][0]);bad['residueRgbCode']=equal.tolist();neg.append(negative('equal-share-mean-substituted-for-surface-use',lambda:area_result(bad)))
    links=0
    for html in HERE.glob('*.html'):p=Links(html);p.feed(html.read_text(encoding='utf-8'));links+=p.count
    result=dict(result='pass',allFilesRebuiltIdentically=len(before),relativeLinks=links,samePaletteSet=True,equalShareControlInvariant=True,areaWeightedResiduesVerified=True,negativeCases=neg,private=True,publicSelected=False,retainedHelpers=[]);(HERE/'check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(result))
if __name__=='__main__':main()
