// Make the two still editions by setting the type around four actual turns.
// Run from this folder with Node, Playwright and Chromium. Set CHANNEL=msedge for Edge.
const {chromium}=require('playwright')
const {resolve}=require('node:path')
const {pathToFileURL}=require('node:url')
;(async()=>{
  const browser=await chromium.launch({headless:true,channel:process.env.CHANNEL||undefined})
  try{
    const sheet=await browser.newPage({viewport:{width:900,height:1275},deviceScaleFactor:3,reducedMotion:'reduce'})
    await sheet.goto(pathToFileURL(resolve('index.html')).href)
    await sheet.evaluate(async()=>{
      const get=s=>document.querySelector(s)
      const drawing=get('.setting'), poems=[...get('#poem').children]
      await get('img').decode()
      const leaves=[]
      for(let i=0;i<4;i++){
        get('#pages').children[i].click()
        await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
        const copy=drawing.cloneNode(true)
        const src=get('canvas'),target=copy.querySelector('canvas')
        target.width=src.width;target.height=src.height
        target.getContext('2d').drawImage(src,0,0)
        leaves.push(copy)
      }
      const logo=get('.mark').outerHTML
      const rule=get('.ornament').outerHTML
      document.body.innerHTML='<header>'+logo+'<i>Islet &nbsp; ✦ &nbsp; 2026</i></header>'+
        '<h1>A Sea the Size <i>of a Seed</i></h1>'+rule+'<article></article>'+
        '<footer>✧ &nbsp; &nbsp; syntaxswine.github.io/agent-studio/lapidary &nbsp; &nbsp; ✧</footer>'
      leaves.forEach((leaf,i)=>{
        const section=document.createElement('section')
        section.append(leaf)
        section.insertAdjacentHTML('beforeend','<b>'+['I','II','III','IV'][i]+'</b><p>'+poems[i].innerHTML+'</p>')
        get('article').append(section)
      })
    })
    await sheet.addStyleTag({content:
      'body{display:block;background:radial-gradient(ellipse at 50% 40%,#10272f,#071218 85%);padding:38px 52px;text-align:center}'+
      'body:after{content:"";position:absolute;inset:19px;border:1px solid #bb93595c;pointer-events:none}'+
      'header{padding:0 0 25px;color:#debd89}header .mark{font-size:10px;gap:10px}header svg{height:31px}'+
      'h1{font-size:61px;margin:0;padding:0}.ornament{justify-content:center;margin:20px 0 21px}'+
      'article{display:grid;grid-template-columns:1fr 1fr;row-gap:31px}.setting{width:332px;margin:0 auto}'+
      'section b{color:#d6ad74;display:block;margin:11px 0 10px;font:normal 15px Georgia}'+
      'section p{font-size:23px;line-height:1.37;letter-spacing:-.01em}'+
      'footer{display:block;padding:0;margin-top:34px;font:italic 15px Georgia;color:#cfba95}'
    })
    await sheet.screenshot({path:'broadside.jpg',quality:95})
    const card=await browser.newPage({viewport:{width:1200,height:630},reducedMotion:'reduce'})
    await card.goto(pathToFileURL(resolve('index.html')).href)
    await card.addStyleTag({content:
      'body{display:grid;grid-template-rows:1fr}header{position:absolute;left:9%;top:65px;padding:0}'+
      'nav,.controls,footer{display:none}main{grid-template-rows:1fr 1fr;grid-template-columns:44% 56%;padding:0}'+
      'h1{font-size:74px}h1,.text{padding-left:48px}.text{margin-top:10px}'+
      '.setting{width:558px}.ornament{margin:23px 0 28px}#poem{font-size:26px}'
    })
    await card.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))
    await card.screenshot({path:'preview.jpg',quality:95})
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
