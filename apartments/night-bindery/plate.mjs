import {windows, routes} from './paths.mjs'

// A two-ink building. No external fonts, photographs or textures.
export function plate() {
  let seed = 1771
  const rand = () => (seed = (1664525 * seed + 1013904223) >>> 0) / 4294967296
  const night = '#101f31', paper = '#faeacc', brass = '#eaaa6c', pale = '#8dbcbf'
  const serif = "Georgia, 'Times New Roman', serif"
  const sans = 'Arial, sans-serif'
  const parts = []
  const put = s => parts.push(s)
  const rect = (x,y,w,h,fill) => put(`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"/>`)
  const stroke = (d,color,width=1) => put(`<path d="${d}" fill="none" stroke="${color}" stroke-width="${width}"/>`)
  function title(x,y,size,content,fill=paper,extra='') {
    put(`<text x="${x}" y="${y}" font-family="${serif}" font-size="${size}" fill="${fill}" ${extra}>${content}</text>`)
  }
  function small(x,y,text,color,size=16) {
    put(`<text x="${x}" y="${y}" fill="${color}" font-family="${sans}" font-weight="bold" font-size="${size}" letter-spacing="4">${text}</text>`)
  }

  put(`<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="1088" viewBox="0 0 1280 1088" role="img" aria-labelledby="title description">
<title id="title">Two Ways In</title>
<desc id="description">A rainy building at night. Warm windows hold subjects, blue windows hold predicates. Start at the top left and snake along the rows, or down the columns.</desc>
<defs>
<linearGradient id="sky" x2="0%" y2="100%"><stop stop-color="#102237"/><stop offset="1" stop-color="#395e6e"/></linearGradient>
<linearGradient id="warm" x2="0%" y2="100%"><stop stop-color="#eeba7a"/><stop offset="1" stop-color="#ffebbd"/></linearGradient>
<linearGradient id="cool" x2="0%" y2="100%"><stop stop-color="#264359"/><stop offset="1" stop-color="#192e43"/></linearGradient>
</defs>`)
  rect(0,0,1280,1088,night)
  rect(0,0,1280,220,'url(#sky)')
  // Crescent and two receding rows of tenements.
  put('<path fill="#f9d497" d="M1057 33 A51 51 0 1 0 1111 107 A56 56 0 0 1 1057 33Z"/>')
  for(let layer=0;layer<2;layer++){
    for(let x=560+layer*64;x<1280;){
      const w=32+Math.floor(85*rand())
      const y=112+layer*31+Math.floor(rand()*61)
      const color=layer?'#182c40':'#244254'
      rect(x,y,w,212-y,color)
      if(rand()>.45)rect(x+7,y-13,9,14,color)
      for(let a=x+9;a<x+w-6;a+=13)for(let b=y+11;b<203;b+=17) {
        if(rand()>.74)rect(a,b,5,8,rand()>.72?brass:'#547486')
      }
      x+=w
    }
  }
  // Water tank, iron supports, antenna and sagging wire.
  stroke('M846 206L853 119H908L914 205M849 126L914 192M910 126L846 192','#122237',5)
  put('<path d="M839 74L880 49L922 74H917V127H844V74Z" fill="#122237"/>')
  stroke('M844 84H916M844 112H916M856 64L880 49L914 69','#456375',1.5)
  stroke('M1180 167V75M1154 96L1206 83M1166 78V99M1195 74V92M919 108 Q1096 212 1180 112 Q1240 139 1280 117','#112438',3)
  put('<g stroke="#c4e4da" stroke-width="1.2" opacity=".21">')
  for(let i=0;i<255;i++){
    const x=Math.floor(1280*rand()), y=Math.floor(214*rand())
    if(x<565 && y>27 && y<170)continue
    put(`<path d="M${x} ${y}l-4 13"/>`)
  }
  put('</g>')
  small(78,66,'THE NIGHT BINDERY    /    01',paper,17)
  title(72,157,84,'Two Ways In',paper,'font-style="italic"')
  rect(36,197,1208,8,'#080f1c')
  rect(45,205,1190,7,'#4b6672')
  rect(55,212,1170,722,'#1c3345')
  rect(68,219,1144,706,night)
  for(let row=0;row<4;row++){
    const y=239+172*row
    for(let col=0;col<4;col++){
      const x=90+280*col
      const light=(col+row)%2===0
      const ink=light?night:paper
      const phrase=windows[4*row+col].split('/')
      put(`<g id="pane-${4*row+col}">`)
      rect(x-6,y-6,272,158,'#080f1c')
      rect(x,y,260,146,light?'url(#warm)':'url(#cool)')
      rect(x,y,260,11,light?'#c28f59':'#1f384b')
      rect(x,y+11,260,3,night)
      put(`<g stroke="${ink}" opacity=".25">`)
      for(const sx of [x+10,x+250])put(`<path d="M${sx} ${y+15}v131"/>`)
      for(let i=0;i<13;i++){
        const dx=x+10+Math.floor(rand()*241)
        const dy=y+(rand()<.5?15:119)+Math.floor(rand()*12)
        put(`<path d="M${dx} ${dy}l-3 10"/>`)
      }
      put('</g>')
      phrase.forEach((s,j)=>title(x+130,y+(phrase.length===1?88:68+j*40),35,s,ink,
        `text-anchor="middle" font-style="${light?'normal':'italic'}"`))
      rect(x-9,y+150,278,5,'#536d79')
      rect(x-9,y+155,278,4,'#080f1c')
      put('</g>')
    }
  }
  put(`<path id="star" fill="${night}" transform="translate(115 274)" d="M0 -15 Q2 -2 13 0 Q2 2 0 15 Q-2 2 -13 0 Q-2 -2 0 -15Z"/>`)
  rect(45,931,1190,4,'#55727a')
  // Reading marks under the two doors.
  for(const [k,x] of [139,721].entries()){
    const color=k?pale:brass
    put(`<g id="door-${k}" transform="translate(${x} 982)">`)
    rect(-56,-38,534,135,'transparent')
    const path=routes[k].map((index,i)=>(i?'L':'M')+19*(index%4)+' '+19*Math.floor(index/4)).join(' ')
    stroke(path,color,3)
    put(`<circle cx="0" cy="0" r="6" fill="${paper}"/>`)
    small(97,23,k?'II    BY LIFT':'I    BY CORRIDOR',color,17)
    title(96,58,26,k?'Down, then up.':'Right, then left.',paper,'font-style="italic"')
    put('</g>')
  }
  stroke('M640 978V1041','#496471',1.5)
  put('</svg>')
  return parts.join('\n')+'\n'
}
