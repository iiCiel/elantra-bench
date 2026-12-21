const {chromium}=require('playwright');
const path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({args:process.platform==='win32'?['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']:['--enable-unsafe-swiftshader']});
 try{
  const page=await browser.newPage({viewport:{width:390,height:844},reducedMotion:'reduce'});
  const errors=[];
  page.on('pageerror',e=>{console.error(e);errors.push(e.message)});
  await page.route('https://bench.test/',r=>r.fulfill({path:path.resolve('index.html'),contentType:'text/html'}));
  await page.route('https://www.youtube-nocookie.com/**',r=>r.fulfill({body:'Player request captured'}));
  await page.goto('https://bench.test/');
  await page.waitForFunction(()=>window.__bench?.bodyGLB()?.status==='ok',null,{timeout:70000});
  const summary=await page.evaluate(()=>{
    const {DIAG,guides,prices,videos,setTab}=__bench;
    for(const d of DIAG){
      const [keys,...copy]=guides[d.id];
      if(copy.length!==3||copy.some(t=>!t)||keys.split(' ').some(k=>!prices[k]?.[1]))throw Error('Incomplete guide '+d.id);
      if(videos[d.id]?.some(([id])=>!/^[\w-]{11}$/.test(id)))throw Error('Invalid recording '+d.id);
    }
    setTab('diag');
    return [DIAG.length,Object.keys(videos).length];
  });
  console.log('Guides and video sections',summary);
  for(const query of ['Hum','wheel bearings','front wheel bearing','wheel bearing issue','wheel hub','Wheel bearing']){
    await page.fill('#diagQ',query);
    assert.equal(await page.locator('[data-diag]').first().getAttribute('data-diag'),'hum',query);
  }
  await page.locator('#diagQ').evaluate(el=>el.scrollIntoView({block:'start'}));
  await page.screenshot({path:'.shots/bearing-search.png'});
  await page.click('[data-diag="hum"]');
  await page.waitForTimeout(1100);
  await page.screenshot({path:'.shots/bearing-phone.png'});
  const card=await page.locator('#pane .card').first().innerText();
  for(const phrase of ['How to fix it','Why it happens','$641–$931','Front hub replacement','Rear hub replacement'])assert(card.includes(phrase),phrase);
  assert(!/40 mph|weave|synthesized/i.test(card));
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.click('[data-hub=front]');
  await page.waitForTimeout(1100);
  await page.screenshot({path:'.shots/bearing-hub.png'});
  await page.click('[data-recording="9n0q44GNlSs"]');
  assert.match(await page.getAttribute('#player iframe','src'),/youtube-nocookie.com\/embed\/9n0q44GNlSs/);
  await page.click('[data-recording="3nUYSTpAqkY"]');
  assert.equal(await page.locator('#player iframe').count(),1);
  await page.click('#backIssues');
  assert.equal(await page.locator('#player iframe').count(),0);
  await page.fill('#diagQ','');
  await page.click('[data-v=sounds]');
  assert.equal(await page.locator('[data-diag]').count(),summary[1]);
  await page.setViewportSize({width:1420,height:870});
  await page.click('[data-diag=hum]');
  await page.waitForTimeout(900);
  await page.screenshot({path:'.shots/bearing-desktop.png'});
  await page.click('[data-godiag=cupping]');
  assert.equal(await page.evaluate(()=>__bench.S.diag),'cupping');
  assert.deepEqual(errors,[]);
  console.log('PASS bearing search, prices, guide, video selection, phone, desktop and related repairs');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
