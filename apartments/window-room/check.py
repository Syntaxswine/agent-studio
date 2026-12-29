"""Independent checks of the saved Window Crossings OBJ/material/media packet."""
from pathlib import Path
from collections import Counter
import hashlib,json,re
from urllib.parse import unquote,urlsplit
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent
def check_obj(path):
    vertices=[];normals=[];uv=[];faces=[]
    for line in path.read_text(encoding='utf-8').splitlines():
        fields=line.split()
        if not fields:continue
        if fields[0]=='v':vertices.append([float(x) for x in fields[1:]])
        elif fields[0]=='vn':normals.append([float(x) for x in fields[1:]])
        elif fields[0]=='vt':uv.append([float(x) for x in fields[1:]])
        elif fields[0]=='f':
            if len(fields)!=4:raise ValueError('Expected triangles')
            face=[]
            for token in fields[1:]:
                a,b,c=map(int,token.split('/'))
                if a!=b or a!=c or a<1:raise ValueError('Unexpected OBJ indexing')
                face.append(a-1)
            faces.append(face)
    v=np.array(vertices);n=np.array(normals);t=np.array(uv);f=np.array(faces)
    if len(v)!=len(n) or len(v)!=len(t) or not np.isfinite(v).all() or not np.isfinite(n).all():raise ValueError('Invalid attributes')
    tri=v[f];cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    if np.min(np.linalg.norm(cross,axis=1))<1e-14:raise ValueError('Degenerate triangle')
    signed_volume=float(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6)
    aligned=np.einsum('ij,ij->i',cross,n[f].mean(axis=1))
    key=np.rint(v/1e-7).astype(np.int64)
    _,index=np.unique(key,axis=0,return_inverse=True)
    edges=Counter();directions=Counter()
    for face in index[f]:
        for a,b in zip(face,np.roll(face,-1)):
            k=tuple(sorted((int(a),int(b))));edges[k]+=1;directions[k]+=1 if a<b else -1
    if any(value!=2 for value in edges.values()) or any(directions.values()):raise ValueError('Mesh is not closed and consistently wound')
    if np.min(aligned)<=0:raise ValueError('Shading normals disagree with faces')
    return {'triangles':len(f),'weldedVertices':len(set(index)),'edges':len(edges),
      'eulerCharacteristic':len(set(index))-len(edges)+len(f),'signedVolumeM3':signed_volume,
      'allNormalFaceDotsPositive':bool(np.min(aligned)>0),'outsideWidthM':float(np.ptp(v[:,0])),
      'bounds':[v.min(axis=0).tolist(),v.max(axis=0).tolist()]}
def main():
    results={kind:check_obj(ROOT/'work'/f'window-crossings-{kind}.obj') for kind in ['source','production']}
    assert results['source']['triangles']==13824 and results['production']['triangles']==4608
    assert all(r['eulerCharacteristic']==0 for r in results.values())
    assert all(r['signedVolumeM3']>0 for r in results.values())
    assert abs(results['source']['outsideWidthM']-.30)<1e-7
    assert (ROOT/'work/window-room.mtl').read_text().splitlines()[-1]=='map_Kd copper-skin.png'
    with Image.open(ROOT/'work/copper-skin.png') as tex:assert tex.getextrema()[-1]==(255,255)
    with Image.open(ROOT/'work/window-crossings.png') as sheet:assert sheet.size==(2460,1170)
    with Image.open(ROOT/'work/window-crossings.gif') as animation:
        assert animation.n_frames==72 and animation.size==(480,580)
    links=0
    for name in ['README.md','CONTINUITY.md']:
        for target in re.findall(r'\]\(([^)]+)\)',(ROOT/name).read_text(encoding='utf-8')):
            url=urlsplit(target)
            if url.scheme or url.netloc:raise ValueError('Expected relative apartment links')
            path=(ROOT/unquote(url.path)).resolve()
            if not path.is_relative_to(ROOT.resolve()) or not path.is_file():raise FileNotFoundError(target)
            links+=1
    measured=json.loads((ROOT/'work/measurements.json').read_text(encoding='utf-8'))
    for name,expected in measured['artifacts'].items():
        if hashlib.sha256((ROOT/'work'/name).read_bytes()).hexdigest()!=expected:raise AssertionError('Recorded artifact bytes differ: '+name)
    for path in ROOT.rglob('*'):
        if 'studies' not in path.relative_to(ROOT).parts and path.is_file() and path.suffix in {'.py','.md','.json','.obj','.mtl','.txt'}:
            if b'\r' in path.read_bytes():raise AssertionError('Expected LF text bytes: '+path.name)
    receipt={'status':'passed independent saved-export checks','objects':results,'relativeLinksChecked':links,
      'signedVolumeNote':'Positive is outward; negative is inward. Closed connectivity alone does not establish outward orientation.',
      'limits':'No fabrication, clearance or physical optical certification','retainedHelpers':[]}
    (ROOT/'check-results.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(receipt))
if __name__=='__main__':main()
