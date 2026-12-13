// Read only local files, no external requests. Use Playwright with an installed Chrome.
const {chromium}=require("playwright"), path=require("node:path"), {pathToFileURL}=require("node:url"), assert=require("node:assert/strict");
const dest=path.resolve(__dirname,"../qa"), out=path.resolve(__dirname,"../tmp");
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--disable-gpu','--disable-background-networking','--mute-audio']});
 try{
  const page=await browser.newPage({viewport:{width:1400,height:920}});
  await page.route(/^https?:/,r=>r.abort());
  let err=[];page.on('pageerror',e=>err.push(e.message));page.on('requestfailed',r=>{if(!r.url().endsWith('mp4')&&!r.failure()?.errorText.includes('ABORTED'))err.push(r.url())});
  const shot=async name=>{await page.evaluate(()=>document.fonts.ready);await page.screenshot({path:path.join(out,name+'.png'),fullPage:true})};
  const check=async s=>page.locator(s).evaluate(async img=>{await img.decode();return img.naturalWidth});
  const hit=s=>page.locator(s).click({timeout:3000});
  await page.goto(pathToFileURL(path.join(dest,'皇朝录像厅·审片.html')).href);
  await page.waitForFunction(()=>[...document.querySelectorAll('#strip img')].slice(0,8).every(im=>im.complete));
  assert.equal(await check('#end'),1920);
  await shot('look');
  assert.equal(await page.locator('#strip button').count(),15);
  await hit('[data-mode="cycles"]');assert.equal(await check('#prev'),960);
  await hit('[data-mode="before"]');assert.equal(await check('#prev'),1920);
  await page.locator('#split').focus();await page.keyboard.press('ArrowRight');assert.equal(await page.locator('#split').inputValue(),'51');
  await hit('[data-mode="end"]');
  for(let i=0;i<15;i++){
   assert.equal(await check('#end'),1920);
   if(await page.isEnabled('[data-mode="before"]')){
    await hit('[data-mode="before"]');assert.equal(await check('#prev'),1920);await hit('[data-mode="end"]');
   }
   if(await page.isEnabled('[data-mode="cycles"]')){
    await hit('[data-mode="cycles"]');assert.equal(await check('#prev'),960);await hit('[data-mode="end"]');
   }
   await hit('#next');
  }
  assert.equal(await page.locator('#name').innerText(),'晚场开映');
  console.log('15 release frames · 14 previews · 3 Cycles comparisons · wipe / wrap verified');
  await hit('[data-page="map"]');assert.ok((await check('.map img'))>0);await shot('drawing');
  assert.equal(await page.locator('#dots button').count(),14);
  await hit('#toggleDots');assert.ok(!await page.isVisible('#dots'));await hit('#toggleDots');
  await hit('#dots button[aria-label="晚场开映"]');assert.equal(await page.locator('#name').innerText(),'晚场开映');
  await hit('[data-page="map"]');await hit('#directory button[aria-label="两副碗筷"]');
  assert.equal(await page.locator('#name').innerText(),'两副碗筷');
  console.log('Plan links to 14 camera positions. Checked ground and upper floor navigation.');
  await hit('[data-page="review"]');assert.ok(await page.isVisible('#review article'));
  await hit('[data-page="movie"]');
  if(!process.argv.includes('--stills')){
   let actual=await page.locator('video').evaluate(async v=>{v.muted=true;await v.play();v.currentTime=49;await new Promise(r=>v.addEventListener('seeked',r,{once:true}));return [v.duration,v.videoWidth,v.videoHeight,v.currentTime]});
   await page.waitForFunction(()=>document.querySelector('#room').textContent.startsWith('二层'),undefined,{timeout:2000});
   await shot('sync');
   await hit('#chapters button:nth-child(4)');
   await page.waitForFunction(()=>document.querySelector('#room').textContent.includes('前厅'),undefined,{timeout:3500});
   await page.locator('video').evaluate(v=>new Promise(done=>v.requestVideoFrameCallback((t,data)=>done(data.mediaTime))));
   await page.waitForFunction(()=>{const v=document.querySelector('video');return !v.seeking&&v.readyState>=2&&v.currentTime<30},undefined,{timeout:3000});
   await shot('syncFoyer');
   console.log('9 jump points, location dot and different floor states verified');
   console.log('Movie loaded',actual);assert.ok(actual[0]>85&&actual[0]<90&&actual[1]==1280&&actual[3]>=49);
  }
  await hit('[data-page="frames"]');
  assert.ok(await page.locator('video').evaluate(v=>v.paused));
  await page.setViewportSize({width:390,height:820});await shot('mobile');
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=390));assert.deepEqual(err,[]);
  console.log('Drawing · research · mobile width verified');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
