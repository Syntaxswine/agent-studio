"""Independently inspect the selected Light Kept OBJ, paint and media bytes."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
from check import check_obj

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'work'/'light-kept'
ARTIFACTS={'light-kept-source.obj','light-kept-production.obj','light-kept.mtl',
           'light-kept-skin.png','light-kept.png','light-kept.gif'}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def attributes(path):
    uv=[];normals=[]
    for line in path.read_text(encoding='utf-8').splitlines():
        words=line.split()
        if words and words[0]=='vt':uv.append([float(x) for x in words[1:]])
        if words and words[0]=='vn':normals.append([float(x) for x in words[1:]])
    uv=np.asarray(uv);normals=np.asarray(normals)
    assert uv.shape[1]==2 and np.isfinite(uv).all()
    assert np.min(uv)>=0 and np.max(uv)<=1
    assert np.max(np.abs(np.linalg.norm(normals,axis=1)-1))<1e-7
    grid=normals.reshape(-1,25,3)
    error=float(np.max(np.abs(grid[-1,:24]-np.roll(grid[0,:24],-12,axis=0))))
    assert error<1e-7
    return {'uvRange':[float(uv.min()),float(uv.max())],
            'exportedHalfTurnNormalJoinMaximumDifference':error}

def main():
    objects={k:check_obj(OUT/f'light-kept-{k}.obj') for k in ['source','production']}
    assert objects['source']['triangles']==13824
    assert objects['production']['triangles']==4608
    assert all(x['eulerCharacteristic']==0 and x['signedVolumeM3']>0 for x in objects.values())
    assert abs(objects['source']['outsideWidthM']-.30)<1e-7
    bounds=float(np.max(np.abs(np.asarray(objects['source']['bounds'])-np.asarray(objects['production']['bounds']))))
    assert bounds<.00013
    attrs={k:attributes(OUT/f'light-kept-{k}.obj') for k in objects}
    for kind in objects:
        lines=(OUT/f'light-kept-{kind}.obj').read_text(encoding='utf-8').splitlines()
        assert 'mtllib light-kept.mtl' in lines and 'usemtl glaze' in lines
    assert (OUT/'light-kept.mtl').read_text(encoding='utf-8').splitlines()[-1]=='map_Kd -clamp on light-kept-skin.png'
    with Image.open(OUT/'light-kept-skin.png') as image:
        assert image.size==(1025,513) and image.mode=='RGB'
        rgb=np.asarray(image).astype(int)
    u_error=int(np.max(np.abs(rgb[:-1,-1]-np.roll(rgb[:-1,0],-256,axis=0))))
    v_error=int(np.max(np.abs(rgb[0]-rgb[-1])))
    assert u_error==0 and v_error==0
    with Image.open(OUT/'light-kept.png') as image:assert image.size==(2070,1080)
    with Image.open(OUT/'light-kept.gif') as image:
        assert image.size==(420,520) and image.n_frames==32
    receipt=json.loads((OUT/'measurements.json').read_text(encoding='utf-8'))
    assert set(receipt['artifacts'])==ARTIFACTS
    assert receipt['publicSelection'] is True
    assert receipt['photoInputUsed'] is False and receipt['imageGenInputUsed'] is False
    assert receipt['sourceTriangles']==13824 and receipt['productionTriangles']==4608
    assert receipt['productionVerticesSha256']=='7cf4a9dfd752a739fa51da71b71ddb9bb973a74f30cfdf49535844b0df0c0acd'
    for name,expected in receipt['artifacts'].items():assert sha(OUT/name)==expected,name
    for name,expected in receipt['sourceSha256'].items():assert sha(ROOT/name)==expected,name
    result={'status':'passed independent saved-export checks','objects':objects,'attributes':attrs,
            'maximumSavedBoundsDifferenceM':bounds,
            'savedTextureJoinMaximumCodeDifferences':{'uWithHalfTurn':u_error,'v':v_error},
            'artifactHashesChecked':len(ARTIFACTS),'sourceHashesChecked':len(receipt['sourceSha256']),
            'limits':'An original painted response to imagined light; no physical optics or fabrication certification'}
    (ROOT/'light-check-results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result))
if __name__=='__main__':main()
