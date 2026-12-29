from pathlib import Path
import hashlib,json,subprocess,sys
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 names=[p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ['checks.json','portable-source.json']];before={p.relative_to(HERE).as_posix():sha(p) for p in names}
 for name in ['study.py','spread.py','detail.py','selection.py','turn.py']:subprocess.run([sys.executable,'-B',str(HERE/name)],cwd=HERE,check=True,capture_output=True)
 assert before=={p.relative_to(HERE).as_posix():sha(p) for p in names}
 provenance=json.loads((HERE/'provenance.json').read_text(encoding='utf-8'))
 for r in provenance['copiedOwnInputs']:assert sha(HERE/r['copied'])==r['sha256']
 earlier=0
 for r in provenance['olderPrivateFiles']:
  old=HERE.parent/r['folder']
  if old.exists():assert sha(old/r['path'])==r['sha256'];earlier+=1
 base=json.loads((HERE/'record.json').read_text());spread=json.loads((HERE/'spread-record.json').read_text());selection=json.loads((HERE/'selection.json').read_text());turn=json.loads((HERE/'turn-record.json').read_text())
 assert base['baselineNativeViewBytesMatchEarlierSelection'] and spread['middlePaintedViewExactlyEarlierSmallTurn']
 assert all(r['sourceTriangles']==13824 and r['productionTriangles']==4608 for r in base['variants']+spread['variants'])
 assert all(r['correspondingGridApproximation']['maxCorrespondingGridErrorM']<.0003 for r in spread['variants'])
 assert selection['chosenAmount']==.14 and selection['chosenSpread']==.035 and not selection['publicSelected']
 assert turn['forwardNativePoses']==25 and turn['encodedFrames']==48 and turn['oneSharedPalette']
 result=dict(result='pass',regeneratedFilesByteIdentical=len(before),ownCopiedSourceInputsVerified=len(provenance['copiedOwnInputs']),baselineNativeViewsMatchEarlierSelection=True,middleSpreadMatchesEarlierAmountStudy=True,sourceProductionTriangles=[13824,4608],sampledGridDifferencesBelowM=.0003,finiteTurnUsesOnePalette=True,olderPrivatePolicy='Compare all87 older saved files when those pieces are locally available. The portable proof only certifies its copied sources.',private=True,publicSelected=False)
 (HERE/'checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(**result,earlierLocalFilesActuallyVerified=earlier)))
if __name__=='__main__':main()

