import {covers,leaf,turnAt,linesFor,stripAt,scale} from './leaves.mjs'

// Millimetres. The ring follows the folds with the bottom next to the
// reader. The slit links the two quarter folds in the middle of the sheet.
export const paper=[297,210]
export const map=[[7,6,5,4],[8,1,2,3]]
export const width=paper[0]/4,height=paper[1]/2

const ink=['#173f49','#8c381f']
const serif='Georgia, Cambria, serif'
const mono='Consolas, monospace'
function type(x,y,str,size,font=serif,anchor='middle') {
  return `<text x="${x}" y="${y}" text-anchor="${anchor}" font-size="${size}" font-family="${font}">${str}</text>`
}
function line(x,y,u,v,t=.13) {
  return `<path fill="none" stroke="currentColor" stroke-width="${t}" d="M${x},${y}L${u},${v}"/>`
}

export function stave(strip,x,y,span,ink) {
  const unit=span/12
  let s=`<g color="${ink}" fill="${ink}">`
  for(let i=0;i<12;i++) {
    const at=x+(i+.5)*unit
    const n=scale[strip[i]]
    if (n===undefined) {
      if(strip[i]==='.') s+=line(at-.23,y,at+.23,y,.28)
      else s+=line(at-.86,y,at+.86,y)
    } else {
      s+=line(at,y,at,y-.67-n*.25,.18)
      s+=`<circle cx="${at}" cy="${y-.67-n*.25}" r=".53"/>`
    }
  }
  return s+'</g>'
}
function water(page) {
  let result=''
  // An unbroken line at both ends. The opposing page makes its underside.
  for (let i=0;i<18;i++) {
    const x=5.5+i*(width-11)/18,a=(width-11)/18
    const y=height/2
    const z=.22+.42*(1+Math.sin(page+i*.9))
    result+=`<path d="M${x} ${y}q${a/4} ${-z} ${a/2} 0t${a/2} 0" fill="none" stroke="#536c75" stroke-width=".15"/>`
  }
  return result
}

function panel(page,v) {
  const k=turnAt(v,page),mid=width/2
  const lines=linesFor(page,v)
  let s=`<g fill="${ink[v]}" color="${ink[v]}" transform="rotate(${v*180} ${mid} ${height/2})">`
  s+=type(6.25,9,'0'+(k+1),2.45,mono,'start')+line(14.2,8.1,width-6,8.1)
  for(let j=0;j<lines.length;j++) s+=type(6.25,20+j*5.8,lines[j],3.68,serif,'start')
  s+=stave(stripAt(page,v),5.6,45,width-11.2,ink[v])
  return s+'</g>'
}

function title(v) {
  const mid=width/2,cover=covers[v]
  let s=`<g fill="${ink[v]}" color="${ink[v]}" transform="rotate(${v*180} ${mid} ${height/2})">`
  s+=type(mid,12,'A  /  C R O S S I N G',2.5,mono)
  s+=type(mid,30,cover.title[0],7.2)+type(mid,38,cover.title[1],7.2)
  s+=type(mid,47,cover.voice,3)
  s+=water(9)
  // On the pier the other side has already begun.
  s+=stave(stripAt(leaf(1-v,0),1-v),mid-18,71,36,ink[v])
  s+=type(mid,88,'The Night Bindery',3.35)
  s+=type(mid,94,'XII  ·  2026',2.3,mono)
  return s+'</g>'
}

export function pageArt(page) {
  if(page===1 || page===8) return title(Number(page===8))
  return panel(page,0)+panel(page,1)+water(page)
}

export function sheet() {
  let s='<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">'
  for(let r=0;r<2;r++) for(let c=0;c<4;c++){
    const page=map[r][c]
    s+=`<g data-page="${page}" transform="translate(${c*width} ${r*height}) rotate(${r?0:180} ${width/2} ${height/2})">${pageArt(page)}</g>`
  }
  s+='<g color="#69838b">'
  for(const x of [width,2*width,3*width]) {
    s+=line(x,3,x,5)+line(x,205,x,207)
  }
  s+=line(3,height,5,height)+line(292,height,294,height)
  s+=line(width,height,3*width,height,.14)
  s+=line(width,104,width,106)+line(3*width,104,3*width,106)
  return s+'</g></svg>'
}

// The cover carries both parts of the opening leaf at the same scale.
export function coverArt() {
  const mid=600
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <title>A Crossing · Folio · The Night Bindery</title>
  <rect width="1200" height="630" fill="#f8f5e9"/>
  <g fill="${ink[0]}" color="${ink[0]}">
    ${type(mid,81,'T H E   N I G H T   B I N D E R Y     /     0 2',21,mono)}
    ${type(mid,233,'A Crossing',143)}
    ${type(mid,305,'A reversible poem for wood and enamel',37)}
    <g transform="translate(96 344) scale(10.08)">
      ${stave(stripAt(2,0),0,10,100,ink[0])}
      ${line(0,11.5,100,11.5,.12)}
      <g transform="rotate(180 50 11.5)">${stave(stripAt(2,1),0,10,100,ink[1])}</g>
    </g>
  </g>
</svg>`
}
