const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const assert=require('node:assert/strict');
(async()=>{
  const browser=await chromium.launch({args:process.platform==='win32'?['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']:['--enable-unsafe-swiftshader']});
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1420,height:870}});
    const errors=[];
    page.on('pageerror',e=>{console.error(e);errors.push(e.message)});
    await page.goto(pathToFileURL(path.resolve('index.html')).href);
    await page.waitForFunction(()=>window.__bench?.bodyGLB()?.status==='ok',null,{timeout:65000});
    console.log(await page.evaluate(async()=>{
      const B=window.__bench,clips=new Set(['idle']);
      for(const d of B.DIAG){
        if(d.snd)clips.add(d.snd);
        if(!d.causes.some(c=>c[2].some(id=>B.parts[id])))throw Error('Missing part '+d.id);
      }
      for(const kind of clips){
        const buffer=await B.sampleFor(kind);
        const samples=buffer.getChannelData(0);
        let peak=0;
        for(const n of samples)peak=Math.max(peak,Math.abs(n));
        if(!(peak>.01&&peak<.56&&buffer.duration===3.2))throw Error('Bad audio '+kind+' '+peak);
      }
      B.setTab('diag');
      return {clips:clips.size,symptoms:B.DIAG.length,audio:B.DIAG.filter(d=>d.snd).length};
    }));
    await page.click('[data-v="sounds"]');
    assert.equal(await page.locator('[data-diag]').count(),34);
    assert.equal(await page.locator('[data-diag="heaterOutput"]').count(),0);
    await page.fill('#diagQ','20-EM-001H');
    await page.click('[data-diag="centerLeak"]');
    await page.waitForTimeout(1200);
    assert(await page.evaluate(()=>__bench.S.focusSet.has('centerMuffler')));
    await page.screenshot({path:'.shots/sound-center.png'});
    await page.click('#diagPlay');
    await page.waitForFunction(()=>document.querySelector('#soundStatus').textContent==='Playing A');
    await page.click('#diagCompare');
    await page.waitForFunction(()=>document.querySelector('#soundStatus').textContent==='Playing B');
    assert.equal(await page.getAttribute('#diagPlay','aria-pressed'),'false');
    await page.click('#diagCompare');
    assert.equal(await page.textContent('#soundStatus'),'Ready');
    await page.click('#diagClear');
    await page.fill('#diagQ','column');
    await page.click('[data-diag="columnRoll"]');
    await page.waitForTimeout(1200);
    assert(await page.evaluate(()=>__bench.S.focusSet.has('mdps')));
    await page.screenshot({path:'.shots/sound-steer.png'});
    await page.click('#diagClear');
    await page.fill('#diagQ','');
    await page.setViewportSize({width:390,height:844});
    await page.click('[data-v="common"]');
    assert.equal(await page.locator('[data-diag]').count(),14);
    await page.click('[data-diag="nocrank"]');
    await page.click('#diagPlay');
    await page.waitForTimeout(600);
    await page.screenshot({path:'.shots/sound-phone.png'});
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.waitForFunction(()=>document.querySelector('#soundStatus').textContent==='Ready',null,{timeout:8000});
    assert.deepEqual(errors,[]);
    console.log('PASS offline sounds, search, filters, highlights, A/B playback, stop, phone');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
