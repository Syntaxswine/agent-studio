from pathlib import Path
import hashlib,json,subprocess,sys,xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 names=[p for p in HERE.iterdir() if p.suffix in ['.png','.gif']]+[HERE/n for n in ['glaze-regions.svg','record.json','near-view.json','turn.json','relative-size.json']]
 before={p.name:sha(p) for p in names}
 for program in ['study.py','turn.py','near_view.py','relative_size.py']:subprocess.run([sys.executable,'-B',str(HERE/program)],cwd=HERE,check=True,capture_output=True)
 assert before=={p.name:sha(p) for p in names}
 provenance=json.loads((HERE/'provenance.json').read_text())
 for record in provenance['copiedOwnInputs']:assert sha(HERE/record['copied'])==record['sha256']
 verified=0
 for record in provenance['earlierPrivateFiles']:
  parent=HERE.parent/record['folder']
  if parent.exists():assert sha(parent/record['path'])==record['sha256'];verified+=1
 record=json.loads((HERE/'record.json').read_text());near=json.loads((HERE/'near-view.json').read_text());turn=json.loads((HERE/'turn.json').read_text())
 assert record['sourceTriangles']==13824 and record['productionTriangles']==4608 and record['undercoatMatchesPriorSelection'] and all(r['changesOnlyInsideAuthoredRegions'] for r in record['views'])
 assert near['sameSurfaceProbe']['sameActualTriangleCentroidVisibleToBothEyes'] and max(near['sameSurfaceProbe']['firstHitDistanceErrorsM'])<1e-9 and near['sameSurfaceProbe']['responseDifference']>.3
 assert turn['allFramesUseOnePalette'] and turn['encodedFrames']==64
 size=json.loads((HERE/'relative-size.json').read_text());assert size['middleEyePngsByteIdentical'] and size['fixedEyeSeparationChangesBothSideViews']
 ET.parse(HERE/'glaze-regions.svg')
 result=dict(result='pass',regeneratedArtifactsByteIdentical=len(names),copiedOwnVectorCodeInputs=len(provenance['copiedOwnInputs']),earlierPrivateFilePolicy='If the two earlier pieces exist locally, compare all75 saved file hashes; portable proof only certifies copied sources.',sameActualSurfacePointVisibleFromBothEyes=True,finiteTurnUsesOnePalette=True,geometryUnchanged=True,private=True,publicSelected=False)
 (HERE/'checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(**result,localEarlierFilesActuallyVerified=verified)))
if __name__=='__main__':main()

