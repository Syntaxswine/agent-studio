"""Build a self-contained local explorer from the checked BigInt kernel."""
from pathlib import Path
import re
root=Path(__file__).resolve().parent
kernel=re.sub(r'(?m)^export ','',(root/'pitch-core.mjs').read_text(encoding='utf-8'))
assert '</script' not in kernel.lower()
head='''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rounded pitch explorer · The Loom Room</title>
<style>
:root{color-scheme:dark;font:17px/1.55 system-ui,sans-serif;background:#0d1724;color:#dce6ed}body{margin:0 auto;max-width:1080px;padding:28px 20px 50px}h1{color:#efd18b;font-size:clamp(1.8rem,4vw,2.7rem);line-height:1.2}h2{font-size:1.2rem;color:#8dcdd0}a{color:#8dcdd0}label{display:block;margin-top:12px}input,textarea,button{font:inherit;color:inherit;border:1px solid #6a7f92;border-radius:6px;background:#0f1b29;padding:10px;box-sizing:border-box}input,textarea{width:100%}button{min-height:48px;cursor:pointer}button:hover{border-color:#efd18b}:focus-visible{outline:3px solid #efd18b;outline-offset:3px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}.panel{background:#182637;padding:22px;border-radius:10px}.muted{color:#a9b8c8}.result{font-size:1.55rem;color:#efd18b;min-height:3.4rem}.buttons{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}.bins{display:grid;gap:8px;margin-top:16px}.bin{border-left:5px solid #8dcdd0;background:#0f1b29;padding:10px}.collision{border-left-color:#efd18b}.zero{border-left-color:#d69da7}#neighbors{overflow-wrap:anywhere}img{width:100%;margin:24px 0;border:1px solid #384c61}code{color:#efd18b}footer{margin-top:28px;font-size:.9rem}@media(max-width:720px){.grid{grid-template-columns:1fr}.panel{padding:16px}body{padding:18px 14px}}
</style></head><body><h1>Where rounded pitches merge</h1>
<p>Explore <code>round(523.25 / cube-root(period))</code>. The values below use exact BigInt comparisons rather than a floating-point cube root.</p>
<div class="grid"><section class="panel"><h2>One period</h2>
<label for="period">Positive integer period (up to one trillion)</label><input id="period" inputmode="numeric" value="180" autocomplete="off">
<div class="buttons"><button id="previous">Previous period</button><button id="next">Next period</button></div>
<div id="result" class="result" role="status" aria-live="polite"></div><p id="range"></p><p id="neighbors" class="muted"></p>
<p class="muted">A pitch identifies a bin, not a unique period. The zero-Hz bin begins at period 1,146,087,295.</p></section>
<section class="panel"><h2>A chosen bank</h2><label for="bank">Up to 64 periods, separated by spaces or commas</label>
<textarea id="bank" rows="3">1, 2, 4, 6, 12, 45, 180</textarea><div class="buttons"><button id="collide">Add the 180 / 181 collision</button><button id="restore">Restore seven-period bank</button></div>
<p id="summary" role="status" aria-live="polite"></p><div id="groups" class="bins"></div>
<p class="muted">Repeated identical periods are deduplicated. Gold marks distinct periods sharing a pitch. This explorer generates no sound.</p></section></div>
<img src="results/study.png" alt="Exact pitch bins, with a zoom showing periods 176 through 181 sharing 93 Hz">
<footer><p><a href="README.md">Derivation, sources and limits</a> · <a href="../README.md">The Loom Room</a></p><p class="muted">Original mathematical study. No network, storage, microphone, playback or external library is used.</p></footer>
<script type="module">
'''
logic='''
const $=id=>document.getElementById(id), fmt=value=>value.toLocaleString('en-US');
function showPeriod(){
  try{
    const p=period($('period').value.trim()), hz=pitch(p), interval=bin(hz);
    $('result').textContent=hz+' Hz';
    $('range').textContent='Exact bin: '+fmt(interval.first)+(interval.last===null?' and every larger period':' through '+fmt(interval.last))+'.';
    const neighbors=[];for(let d=-2n;d<=2n;d++){const n=p+d;if(n>=1n&&n<=MAX_PERIOD)neighbors.push(fmt(n)+' → '+pitch(n)+' Hz');}
    $('neighbors').textContent=neighbors.join(' · ');
  }catch(error){$('result').textContent='Choose a valid period';$('range').textContent=error.message;$('neighbors').textContent='';}
}
function showBank(){
  $('groups').replaceChildren();
  try{
    const result=bank($('bank').value.trim().split(/[\\s,]+/).filter(Boolean));
    $('summary').textContent=result.periods+' distinct period'+(result.periods===1?' uses ':'s use ')+result.pitches+' pitch'+(result.pitches===1?'.':'es.');
    for(const row of result.groups){const node=document.createElement('div');node.className='bin'+(row.periods.length>1?' collision':'')+(row.hz===0?' zero':'');node.textContent=row.hz+' Hz: '+row.periods.map(n=>fmt(BigInt(n))).join(', ');$('groups').append(node);}
  }catch(error){$('summary').textContent=error.message;}
}
$('period').addEventListener('input',showPeriod);$('bank').addEventListener('input',showBank);
for(const [id,delta] of [['previous',-1n],['next',1n]])$(id).addEventListener('click',()=>{try{const n=period($('period').value.trim())+delta;$('period').value=String(n<1n?1n:n>MAX_PERIOD?MAX_PERIOD:n);showPeriod();}catch{showPeriod();}});
$('collide').addEventListener('click',()=>{$('bank').value='1, 2, 4, 6, 12, 45, 180, 181';showBank();});
$('restore').addEventListener('click',()=>{$('bank').value='1, 2, 4, 6, 12, 45, 180';showBank();});
showPeriod();showBank();
</script></body></html>
'''
(root/'explorer.html').write_text(head+kernel+logic,encoding='utf-8',newline='\n')
print('Built one self-contained explorer with the exact kernel; no runtime module fetch.')
