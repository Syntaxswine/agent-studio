// node visit.cjs [URL] from this folder. Browser closes on errors too.
const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const {readFileSync}=require('node:fs')
const {resolve}=require('node:path')
const {pathToFileURL}=require('node:url')
const live=process.argv[2], url=live||pathToFileURL(resolve('index.html')).href
;(async()=>{
  const browser=await chromium.launch({headless:true,channel:process.env.CHANNEL||undefined})
  try{
    const errors=[]
    const p=await browser.newPage({viewport:{width:1200,height:630}})
    p.setDefaultTimeout(6000)
    p.on('pageerror',e=>errors.push(e.message))
    if(live){
      for(const f of ['index.html','room.css','cut.js','sea.js','stone.webp','preview.jpg','broadside.jpg']){
        const r=await p.request.get(new URL(f,url).href)
        assert.ok(r.ok()&&(await r.body()).equals(readFileSync(f)),f+' differs from the local edition')
      }
    }
    await p.addInitScript(()=>{
      // Measure the work's own master gain. No access to input devices.
      window.AudioContext=class extends AudioContext{
        createGain(){
          const g=super.createGain()
          if(!this.master){
            this.master=g
            const analyser=this.createAnalyser()
            g.connect(analyser)
            window.level=()=>{
              const x=new Float32Array(analyser.fftSize)
              analyser.getFloatTimeDomainData(x)
              return Math.max(...x.map(Math.abs))
            }
          }
          return g
        }
      }
      const raf=window.requestAnimationFrame.bind(window)
      window.ticks=0
      window.requestAnimationFrame=f=>raf(t=>{if(f.name==='step')window.ticks++;f(t)})
    })
    await p.goto(url)
    const current=()=>p.locator('#pages [aria-current]').innerText()
    assert.equal(await current(),'I')
    assert.equal(await p.evaluate(()=>typeof level),'undefined')
    assert.equal(await p.evaluate(()=>document.documentElement.scrollHeight),630)
    await p.locator('#sound').click()
    await p.waitForFunction(()=>window.level&&level()>.004)
    await p.keyboard.press('ArrowRight')
    assert.equal(await current(),'II')
    await p.waitForFunction(()=>Math.abs(new DOMMatrix(getComputedStyle(document.querySelector('img')).transform).a)<.001)
    await p.waitForFunction(()=>{
      const t=performance.now()
      if(window.lastTick!==window.ticks){window.lastTick=window.ticks;window.lastChange=t}
      return t-window.lastChange>250
    })
    const ticks=await p.evaluate(()=>window.ticks)
    await p.waitForTimeout(240)
    assert.equal(await p.evaluate(()=>window.ticks),ticks,'animation should sleep when the bubble settles')
    await p.locator('#sound').click()
    assert.equal(await p.locator('#sound').getAttribute('aria-pressed'),'false')
    await p.emulateMedia({reducedMotion:'reduce'})
    await p.locator('#turn').click()
    assert.equal(await current(),'III')
    await p.locator('#turn').press('Enter')
    assert.equal(await current(),'IV')
    await p.locator('#next').click()
    assert.equal(await current(),'I')
    await p.locator('#prev').click()
    assert.equal(await current(),'IV')
    await p.locator('[aria-label="Verse 1"]').click()
    const box=await p.locator('#turn').boundingBox()
    const point=t=>[box.x+box.width*(.5+.33*Math.cos(t)),box.y+box.height*(.5+.33*Math.sin(t))]
    await p.mouse.move(...point(0))
    await p.mouse.down()
    for(let i=1;i<=16;i++)await p.mouse.move(...point(-i*Math.PI/32))
    await p.mouse.up()
    assert.equal(await current(),'IV')
    for(const [width,height] of [[320,610],[390,844],[768,800],[1366,768],[1920,1080]]){
      await p.setViewportSize({width,height})
      for(const roman of ['I','II','III','IV']){
        await p.locator('#next').click()
        assert.equal(await current(),roman)
        assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width)
        assert.equal(await p.locator('p:visible').count(),1)
      }
    }
    const touch=await browser.newPage({hasTouch:true,viewport:{width:390,height:844},reducedMotion:'reduce'})
    touch.on('pageerror',e=>errors.push(e.message))
    await touch.goto(url+'#iii')
    assert.equal(await touch.locator('#pages [aria-current]').innerText(),'III')
    await touch.locator('#turn').tap()
    assert.equal(await touch.locator('#pages [aria-current]').innerText(),'IV')
    assert.equal(await touch.evaluate(()=>document.documentElement.scrollHeight),844)
    assert.deepEqual(errors,[])
    console.log('Verified four verses, drag, tap, keyboard, quiet rest, sound and reduced motion across six widths.')
    if(live)console.log('Seven live files match the studio originals.')
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
