"""Private original model-limit study. Inputs are editable native stroke data only."""
from pathlib import Path
from html import escape
from datetime import datetime,timezone
import hashlib,importlib.util,json,zipfile
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('private_original_history_source',ROOT.parent/'study.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,d):p.write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8',newline='\n')
def font(n):return ImageFont.load_default(size=n)

def run(strokes,order):
    masks=old.masks(strokes);n=len(strokes);rgb=np.broadcast_to(old.GROUND,(old.H,old.W,3)).copy();weights=np.zeros((n,old.H,old.W),float);lost=np.zeros(n);deposited=np.zeros(n)
    for i in order:
        a=masks[i];covered=weights*a;lost+=covered.sum(axis=(1,2));weights-=covered;weights[i]+=a;deposited[i]+=a.sum();rgb=rgb*(1-a[:,:,None])+np.array(strokes[i]['colour'])*a[:,:,None]
    remaining=weights.sum(axis=(1,2));colours=np.array([s['colour'] for s in strokes]);before=lost@colours/lost.sum()
    if not np.allclose(deposited-lost,remaining,atol=1e-8):raise ValueError('Contribution bookkeeping failed')
    # A complete coat hides every remaining earlier contribution. It is not a
    # solvent or pigment simulation; phase-two residue is explicitly scoped.
    lost_after=lost+remaining
    if not np.allclose(lost_after,deposited,atol=1e-8):raise ValueError('Covered mass differs from deposited mass after full coat')
    after=lost_after@colours/lost_after.sum();final,chosen=old.next_field(old.GROUND,old.stroke_data())
    return np.uint8(np.rint(rgb)),final,dict(
        orderedStrokeIds=[strokes[i]['id'] for i in order],
        initialCoveredColourEncodedRGB=before.tolist(),afterCompleteCoatEncodedRGB=after.tolist(),
        depositedWeightByStroke=deposited.tolist(),coveredWeightBeforeCoat=lost.tolist(),remainingWeightBeforeCoat=remaining.tolist(),coveredWeightAfterCoat=lost_after.tolist(),
        phaseScope='Only earlier authored field contributions. Starting ground, common complete coat and later fixed pulls are excluded from this residue ledger.')

def main():
    before={p.name:sha(p) for p in ROOT.parent.iterdir() if p.is_file()};strokes=old.stroke_data();warm={**strokes[0],'id':'extra.warm-pull'}
    cases=[('forward',strokes,list(range(6))),('reverse',strokes,list(reversed(range(6)))),('one-more-warm',strokes+[warm],list(range(7)))]
    records=[]
    for name,marks,order in cases:
        original,final,record=run(marks,order);record['case']=name;records.append(record)
        Image.fromarray(original).save(ROOT/(name+'-before.png'));Image.fromarray(final).save(ROOT/(name+'-final.png'))
        for phase,colour in [('initial',record['initialCoveredColourEncodedRGB']),('complete',record['afterCompleteCoatEncodedRGB'])]:
            swatch=np.uint8(np.rint(np.broadcast_to(colour,(old.H,old.W,3))));Image.fromarray(swatch).save(ROOT/(name+'-'+phase+'-mix.png'))
        old.svg(marks,order,old.GROUND,ROOT/(name+'-before.svg'))
    first,last,extra=[np.array(r['afterCompleteCoatEncodedRGB']) for r in records]
    equal_diff=float(np.max(abs(first-last)));extra_diff=float(np.linalg.norm(first-extra))
    if equal_diff>1e-10 or extra_diff<1:raise ValueError('Model-limit result failed')
    finals=[(ROOT/(name+'-final.png')).read_bytes() for name,_,_ in cases]
    if not all(x==finals[0] for x in finals):raise ValueError('Held final images are not byte-identical')
    w,h=1510,1360;sheet=Image.new('RGB',(w,h),(235,230,214));d=ImageDraw.Draw(sheet)
    d.text((24,18),'THE COAT THAT HIDES THE ORDER',font=font(35),fill=(48,56,52))
    d.text((24,71),'A limit of my digital analogy: after full coverage, order disappears from the accumulated mixture.',font=font(20),fill=(70,77,70))
    labels=['The earlier field','Covered colour BEFORE full coat','Covered colour AFTER full coat']
    for col,label in enumerate(labels):d.text((24+col*490,115),label,font=font(17),fill=(60,69,62))
    for row,(name,_,_) in enumerate(cases):
        yy=171+row*294;d.text((24,yy-28),name.upper().replace('-',' '),font=font(17),fill=(103,91,75))
        for col,suffix in enumerate(['before','initial-mix','complete-mix']):
            im=Image.open(ROOT/(name+'-'+suffix+'.png'));im.thumbnail((464,265));sheet.paste(im,(24+490*col,yy))
        r=records[row];d.text((24+980,yy+270),'RGB '+', '.join(f'{v:.2f}' for v in r['afterCompleteCoatEncodedRGB']),font=font(16),fill=(60,69,62))
    d.text((24,1061),'The common coat and the next three pulls produce EXACTLY THE SAME final image in all three cases:',font=font(20),fill=(48,56,52))
    im=Image.open(ROOT/'forward-final.png');im.thumbnail((440,240));sheet.paste(im,(24,1100))
    lines=['Reordering alone changes the early mixture,', 'but all covered contributions eventually sum', 'to the same deposited-colour record.', '', 'One extra warm pull changes that record', 'even though the later final picture is identical.', '', 'This is encoded RGB bookkeeping, not real paint.']
    for i,line in enumerate(lines):d.text((510,1100+i*27),line,font=font(20),fill=(64,73,65))
    sheet.save(ROOT/'coat-history-plate.png')
    record=dict(title='The Coat That Hides the Order',version=1,kind='private-self-directed-model-limit-study',sourceInput=dict(path='../study.py',sha256=sha(ROOT.parent/'study.py')),
       cases=records,results=dict(orderDifferenceAfterCompleteCoatMaxChannel=equal_diff,oneExtraWarmPullDifferenceEncodedRGBEuclidean=extra_diff,heldFinalPngsByteIdentical=True,heldFinalSha256=sha(ROOT/'forward-final.png')),
       outputHashes={p.name:sha(p) for p in sorted(ROOT.glob('*.png'))+sorted(ROOT.glob('*.svg'))},
       interpretation='The mixture loses order once all earlier contributions are covered. It still records deposited colours and their covered quantities. An additional hidden warm pull changes that record without changing the held final picture.',
       limits=['Exact equality is a property of this explicitly scoped additive contribution model, not a physical paint or human-perception result.',
         'No recovery of actual discarded paint, solvent separation, pigment chemistry or ImageGen internals.',
         'The complete coat and later fixed pulls are held outside the residue ledger; changing that scope changes the bookkeeping.',
         'The extra warm pull repeats an authored mark; it is not an extra image sampled from a photograph.'],
       private=True,publicSelected=False,gameInput=False,photographInputs=[],externalArtworkInputs=[],imageGenUsed=False)
    dump(ROOT/'record.json',record)
    text='# The Coat That Hides the Order\n\nI expected an interesting boundary here. Before the common coat, reversing the same strokes makes a different mixture of covered colour. After every earlier contribution is covered, the two mixtures become identical in this model. The accumulated record has forgotten order and retained colours and quantities.\n\nAdding one more warm pull changes that record, while the opaque common coat and later fixed pulls still make exactly the same final PNG. That is a more precise version of my original idea: a ground can come from what happened during making, but a single mixture cannot keep every kind of history.\n\nThe program proves deposited-minus-covered equals surviving contribution and checks the three final PNGs byte-for-byte. Everything is original code/native vector data. This is encoded RGB bookkeeping, not real pigment mixing, discarded oil paint or physical optics. It is private and separate from Sewer Demons or public Studio work.\n\nRun `python -B study.py` with Python3.12/NumPy2.3.5/Pillow13. The unchanged prior study.py is the only source input.\n'
    (ROOT/'README.md').write_text(text,encoding='utf-8',newline='\n')
    html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The Coat That Hides the Order</title><style>body{max-width:1510px;margin:auto;padding:28px;background:#ebe6d6;color:#303b35;font:19px/1.6 Georgia}img{width:100%;height:auto;display:block}a{color:#53645a}</style><h1>The Coat That Hides the Order</h1><p>Three histories, one identical final picture. An original private code/vector study of a limit in my colour-history analogy.</p><a href="coat-history-plate.png"><img src="coat-history-plate.png" alt="Three different histories and their covered-colour mixtures before and after a common opaque coat"></a><p>The first two histories use the same strokes in reverse order. Fully covering them erases the difference from this accumulated mixture. The third history adds one warm pull; its hidden colour remains in the record even though the final picture is unchanged.</p><p>These are additive encoded-RGB contributions, not a physical paint or perception experiment. The common coat and later pulls are excluded from the earlier-field residue scope.</p><p><a href="README.md">Notes</a> · <a href="record.json">Exact weights, hashes and limits</a> · <a href="study.py">Editable code</a> · <a href="forward-final.png">The held final picture</a></p></html>\n'
    (ROOT/'index.html').write_text(html,encoding='utf-8',newline='\n')
    if any(sha(ROOT.parent/k)!=v for k,v in before.items()):raise ValueError('Earlier private study changed')
    print(json.dumps(dict(title=record['title'],orderDifferenceAfterCompleteCoat=equal_diff,extraWarmPullDifference=extra_diff,finalPngsByteIdentical=True,priorPrivateFilesUnchanged=len(before))))
if __name__=='__main__':main()
