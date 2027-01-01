// Regenerate the three folded sheets with node menus.cjs. No dependencies.
const assert=require('node:assert/strict'), fs=require('node:fs'),path=require('node:path')
const {Fold} = require('./rules.cjs')
const turns=Fold.strips
const menu=['Nothing','Tea','Toast','Both']
const cards=[[1,2,3,4],[5,6,7,8]]
const seats=[{name:'Nell',keep:[2,4],ask:[1,3]},{name:'Flo',keep:[5,7],ask:[6,8]}]
const ways=([a,b])=>[[],[a],[b],[a,b]]
const same=(x,y)=>x.length===y.length&&x.every(i=>y.includes(i))
const modes=['breakfast','quiet','challenge']
function set(houses,seat,smart){
 const m=Fold.mask(houses.join(''))
 const o=Fold.breakfast(m,smart)[seat]
 const letters=[...Fold.letters].filter((l,i)=>o.s&(1<<i)).join('')
 const hits=Array.from(turns[o.t],(ch,i)=>letters.includes(ch)?i+1:0).filter(Boolean)
 assert.ok(same(hits,houses))
 return {hits,n:o.n,label:Fold.say(o).replace('off','Off')}
}
for(const mode of modes){
const lamps=seats.map((s,i)=>ways(s.keep).map(row=>ways(seats[1-i].ask).map(col=>set([...row,...col],i,mode==='quiet'))))
for(let m=0;m<256;m++){
 const order=([a,b])=>Number(!!(Fold.bit(a-1)&m))+2*Number(!!(Fold.bit(b-1)&m))
 const orders=seats.map(s=>order(s.ask))
 const choices=seats.map((s,i)=>lamps[i][order(s.keep)][orders[1-i]])
 assert.ok(same(cards.flat().filter(k=>m&Fold.bit(k-1)),choices.flatMap(c=>c.hits)))
 if(mode==='quiet')assert.equal(choices[0].n+choices[1].n,Fold.cost(m))
}
function homes(h){
 return h.length?h.join(' + '):'Neither'
}
const cup=`<svg viewBox="0 0 130 65" width="104" height="52" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
<path d="M45 44 L48 20 Q37 14 48 7 C63 -1 95 4 92 15 Q91 19 87 21 L83 47Z" fill="#e8ad66"/>
<path d="M55 37 L57 17 M66 41 L69 13 M76 39 L80 18" stroke="#b45b35"/>
<path d="M80 34 Q103 22 94 40 Q89 48 76 47" stroke-width="4"/>
<path d="M10 56 Q63 66 104 56 M15 28 Q21 56 45 56 H56 Q79 56 83 28Z" fill="#f9f4df"/>
<ellipse cx="49" cy="28" rx="34" ry="5" fill="#a64b30"/><path d="M33 21 C20 12 43 11 32 3 M46 20 Q37 14 46 9" stroke="#568579"/>
<path d="M28 39 H70 M35 45 H63" stroke="#e29d57"/><path d="M105 18 l2 -8 2 8 8 2 -8 2 -2 8 -2 -8 -8 -2Z" fill="#c56138" stroke="none"/>
</svg>`
function panel(s,i){
 const a=s.ask,k=s.keep
 return `<section class="seat${i}">
  <header>${cup}<div><small>STILLPOINT &nbsp; / &nbsp; ACROSS THE FOLD</small><h1>${s.name}’s breakfast</h1></div>
  <div class="windows">${cards[i].map(n=>'<span>'+n+'</span>').join('')}</div></header>
  <p>Secretly choose any of your four houses to wake. Write them down. The others sleep.</p>
  <div class="order"><b>Order for ${a.join(' and ')}</b> ${menu.map((m,j)=>'<span>'+homes(ways(a)[j])+' <b>'+m+'</b></span>').join('')}</div>
  ${mode==='challenge'?`  <p>Swap orders together. Keep your own requests among <b>${k.join(' and ')}</b>. Add these from ${seats[1-i].name}’s order.</p>
  <div class="duo">
  <table aria-label="The other menu"><thead><tr><th>${seats[1-i].name} says</th><th>Add</th></tr></thead><tbody>
  ${menu.map((m,j)=>'<tr><th>'+m+'</th><td>'+homes(ways(seats[1-i].ask)[j])+'</td></tr>').join('')}</tbody></table>
`:`  <p>Exchange orders together. Find your row from <b>${k.join(' and ')}</b>. Use the column for <b>${seats[1-i].name}’s order</b>.</p>
  <div class="duo">
  <table aria-label="Choose a lamp setting"><thead><tr><th>My row</th>${menu.map(m=>'<th>'+m+'</th>').join('')}</tr></thead><tbody>
  ${lamps[i].map((line,j)=>'<tr><th>'+homes(ways(k)[j])+'</th>'+line.map(o=>'<td>'+o.label+'</td>').join('')+'</tr>').join('')}</tbody></table>
`}
  <table aria-label="Lamp wheel"><thead><tr><th>Turn</th>${cards.flat().map(n=>'<th>'+n+'</th>').join('')}</tr></thead><tbody>
  ${turns.map((line,i)=>'<tr><th>'+i+'</th>'+Array.from(line,c=>'<td>'+c+'</td>').join('')+'</tr>').join('')}</tbody></table>
  </div>
  <p>${mode==='challenge'?'Pick one turn on the right. Choose letters to light just your houses. Try the fewest letters.':'Write the turn and letters from your row and column. Off means no light.'} Unfold together. Each letter lights every matching house in its row. Give each request exactly one light and leave the sleepers in the dark.</p>
  <footer><b>Tea &amp; toast · ${{breakfast:'First menu',quiet:'Quiet menu',challenge:'Puzzle'}[mode]}</b><span>One menu each &nbsp; · &nbsp; one lamp each &nbsp; · &nbsp; eight houses</span></footer>
 </section>`
}
const page=`<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Across the Fold · Tea and toast</title><link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20viewBox%3D%220%200%2032%2032%22%3E%3Crect%20width%3D%2232%22%20height%3D%2232%22%20rx%3D%227%22%20fill%3D%22%23123945%22%2F%3E%3Cpath%20fill%3D%22%23fff0ca%22%20d%3D%22M3%2013%2010%206%2016%2012%2022%206%2029%2013V27H3Z%22%2F%3E%3Cpath%20fill%3D%22%23ec8752%22%20d%3D%22M16%2012%2022%206%2029%2013V27H16Z%22%2F%3E%3Cpath%20fill%3D%22%23123945%22%20d%3D%22M7%2014H12V20H7ZM20%2014H25V20H20Z%22%2F%3E%3Cpath%20stroke%3D%22%23123945%22%20stroke-width%3D%222%22%20d%3D%22M16%2012V28%22%2F%3E%3Ccircle%20cx%3D%2216%22%20cy%3D%225%22%20r%3D%222%22%20fill%3D%22%23ffd36b%22%2F%3E%3C%2Fsvg%3E">
<style>
*{box-sizing:border-box}body{margin:0;background:#173839;color:#1c3534;font:16px/1.38 Georgia,serif}
main{background:#fffae9;max-width:800px;margin:35px auto;box-shadow:0 18px 56px #071e23}
aside{color:#fff6df;max-width:760px;margin:22px auto;padding:0 15px}aside b{color:#ffbf76}
section{padding:24px 28px;--rust:#984322;--accent:#21554e}
.seat1{--accent:#85402e;--rust:#195958}
header,footer,.order,.duo{display:flex;align-items:center;justify-content:space-between;gap:10px}
header{justify-content:flex-start}h1{margin:0;font-size:32px;font-weight:normal;line-height:1.1;letter-spacing:-.9px}
small,footer,.windows,.order,table{font:13px/1.4 Arial,sans-serif}small{font-size:10px;letter-spacing:2.4px;color:var(--rust);font-weight:bold}
.windows{margin-left:auto;display:flex;gap:6px}
.windows span{border:1.6px solid var(--accent);color:var(--accent);border-radius:30px 30px 3px 3px;width:32px;padding-top:11px;height:43px;text-align:center;font:bold 18px Georgia}
p{margin:12px 0}b{color:var(--rust)}.order{border:1px solid var(--accent);padding:10px 12px;border-radius:3px}
.order span b{display:block;color:var(--accent);font-size:16px}
table{flex:1;border-collapse:collapse;white-space:nowrap;text-align:center}thead{background:var(--accent);color:white}td,th{padding:5px;border:1px solid #889e90}
td{font:14px monospace}tbody th{color:var(--accent)}tbody tr:nth-child(even){background:#e9eddd}footer{font-size:11px;border-top:1px solid var(--accent);padding-top:7px;letter-spacing:1px}
hr{border:none;border-top:1px dashed #9f7258;margin:0}
@media screen and (max-width:720px){.duo{display:grid;grid-template-columns:1fr}section{padding:18px 9px}.order,header{flex-wrap:wrap}svg{width:65px}h1{font-size:24px}.windows{margin:0 auto}small{letter-spacing:1px}.order>b{width:100%}td,th{padding:5px 2px;font-size:12px}footer{letter-spacing:0}}
@page{size:portrait;margin:10mm}
@media print{
 aside{display:none}body,main{background:white;box-shadow:none;margin:0;max-width:none}
 section{height:123mm;padding:5mm;break-inside:avoid}section:first-child{transform:rotate(180deg)}
 thead{background:white;color:#193630}p{font-size:10.3pt;margin:9px 0}small{letter-spacing:1.7px}
 .windows span{width:28px}header{gap:4px}.order{padding:6px 10px}td,th{padding:4px}
}
aside a{color:#a7f1db;text-underline-offset:4px}
aside h2{font:normal 38px/1.2 Georgia;margin:18px 0}
nav{display:flex;gap:8px;flex-wrap:wrap}
nav a,nav button{border:1px solid #87b9ac;padding:10px 12px;border-radius:24px;text-decoration:none;font:600 14px system-ui}
nav [aria-current]{background:#fdf0cf;color:#152f2e;border-color:#fdf0cf}
nav button{background:#ffcb7a;color:#152f2e;cursor:pointer}
aside summary{cursor:pointer;color:#ffcb7a}aside details{margin-top:12px}
</style>
<aside>
 <a href="index.html">← Across the Fold</a>
 <h2>Tea &amp; toast</h2>
 <p><b>A paper game for two.</b> Print one sheet in portrait on A4 or Letter. The top menu turns upside down on paper. Fold along the dotted line with the menus facing out. Give each reader a pencil and a scrap of paper.</p>
 <p><b>First, choose a sheet.</b> The first menu always works. The puzzle leaves the settings to you. The quiet menu shows how to spend the fewest shutters. Only the sheet below will print.</p>
 <nav aria-label="Folding sheets">${modes.map((v,i)=>'<a '+(mode===v?'aria-current="page" ':'')+'href="'+v+'.html">'+['First menu','Try it yourself','Quiet menu'][i]+'</a>').join('')}<button id="print" hidden>Print this sheet</button></nav>
 <p><b>How to play.</b> Each reader chooses which of their own houses should wake. Keep your picks hidden. Write and swap your breakfast orders at the same time. You get one turn setting for the entire lamp. A setting of 0 / B means turn 0, shutter B. That lights houses 2 and 4. Off lights nothing.</p>
 <p>Write both lamp settings before unfolding. Compare the rows with the same house numbers, even if your partner sees the street upside down. Every request needs exactly one light. Try moving eight buttons on the table to keep score.</p>
 <details><summary>A first game to try</summary><p>Nell chooses 1, 3 and 4. Flo chooses 6 and 7. Nell orders both, Flo orders tea. Nell takes row 4 and the Tea column. Flo takes row 7 and the Both column. The settings 2 / B and 2 / CE give the wren a seat by the butter without waking number 2.</p></details>
</aside>
<script>const b=document.getElementById('print');b.hidden=false;b.onclick=()=>window.print()</script>
<main>${panel(seats[0],0)}<hr>${panel(seats[1],1)}</main></html>`
fs.writeFileSync(path.join(__dirname,mode+'.html'),page+'\n')
}
console.log('Both settings tables checked on all 256 streets. Three sheets written.')
