const { chromium } = require("playwright");
const {pathToFileURL} = require("node:url");
const path = require("node:path"), fs = require("node:fs"), assert = require("node:assert/strict");
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-background-networking','--disable-sync','--disable-component-update','--no-first-run','--disable-extensions','--host-resolver-rules=MAP * ~NOTFOUND']});
 try{
 const ctx=await browser.newContext({offline:true,viewport:{width:1366,height:768},acceptDownloads:true});
 const page=await ctx.newPage();page.setDefaultTimeout(4000);
 const bad=[];page.on('pageerror',e=>bad.push(String(e)));page.on('request',r=>{if(!/^(file|blob|data):/.test(r.url()))bad.push(r.url())});
 const source=pathToFileURL(path.join(__dirname,'SpiceGate.html')).href;
 const img = async ()=>page.waitForFunction(()=>document.querySelector('#photo').naturalWidth>0&&!document.querySelector('#photo').hidden);
 const click=async sel=>{await page.click(sel);await img()};
 await page.goto(source);await img();
 const text=sel=>page.locator(sel).innerText();
 assert.equal(await text('#count'),'0 / 13 rated');
 assert.equal(await page.locator('.entry').count(),13);
 assert.equal(await page.locator('.vote[aria-pressed=true]').count(),0);
 assert(await page.isDisabled('#prev'));
 assert(await page.locator('.entry img').evaluateAll(list=>list.every(im=>im.complete&&im.naturalWidth===1152)));
 await page.screenshot({path:path.join(__dirname,'Preview-SpiceGate.png'),fullPage:true});
 const names=["Really don't like","Don't like","Neutral","Like","Really like"];
 for(let i=0;i<13;i++){
   if(i>=0){
     const file='Spice121/'+["North.png","Gate.png","Cannons.png","Shield.png","Yard.png","Receiving.png","Water.png","Institute.png","Barracks.png","GuestRow.png","Keep.png","Palace.png","District.png"][i];
     const photo=await page.locator('#photo').evaluate(im=>[im.currentSrc,im.naturalWidth,im.naturalHeight]);
     assert(photo[0].endsWith(file));assert.deepEqual(photo.slice(1),[1152,648]);
   }
   assert.equal(await text('#current'),'Unrated');
   await page.getByRole('button',{name:names[i%5],exact:true}).click();
   assert.equal(await text('#current'),names[i%5]);
   assert.equal(await page.locator('.vote[aria-pressed=true]').count(),1);
   assert.equal(await page.locator('.answer').nth(i).innerText(),names[i%5]);
   if(i<12)await click('#next');
 }
 assert.equal(await text('#count'),'13 / 13 rated');assert(await page.isDisabled('#next'));
 await click('#prev');assert.equal(await text('#current'),names[1]);
 await page.keyboard.press("ArrowRight");await img();assert.equal(await text('#current'),names[2]);
 await page.keyboard.press("ArrowLeft");await img();assert.equal(await text('#current'),names[1]);
 await click('.entry:first-child');await click('.vote:last-child');assert.equal(await text('#current'),'Really like');
 await click('#clear');assert.equal(await text('#current'),'Unrated');
 await page.reload();await img();assert.equal(await text('#count'),'12 / 13 rated');
 await click('.entry:nth-child(2)');assert.equal(await text('#current'),names[1]);
 await page.click('#expand');assert(await page.isVisible('dialog'));await page.click('#close');assert(!await page.isVisible('dialog'));
 const pending=page.waitForEvent('download');await page.click('#export');const d=await pending;
 const contents=fs.readFileSync(await d.path(),'utf8');assert(contents.includes('North industrial district — Unrated'));assert(contents.includes("Collector at the gate — Don't like"));assert(contents.includes('12 / 13 rated'));assert(contents.includes('Yard.png'));
 assert(contents.includes('Industrial street plan — Neutral'));assert(contents.includes('Palace from above — Don\'t like'));
 console.log('Desktop, vote states, navigation, edit, clear, reload, zoom, text download PASS');
 for(const [width,height] of [[1280,720],[1536,864],[390,844],[320,650]]){
  await page.setViewportSize({width,height});await click('.entry:last-child');await click('.vote:first-child');
  const stats=await page.evaluate(()=>[document.documentElement.scrollWidth,Math.ceil(document.querySelector('#choices').getBoundingClientRect().bottom+scrollY),document.documentElement.scrollHeight]);console.log(width,stats);assert(stats[0]<=width);if(width>1000)assert(stats[1]<=height);
 }
 await page.addInitScript(()=>Object.defineProperty(window,'localStorage',{get(){throw Error('test storage unavailable')}}));
 await page.reload();await img();assert.equal(await text('#saveText'),'This tab only');await click('.vote:last-child');assert.equal(await text('#count'),'1 / 13 rated');
 assert.deepEqual(bad,[]);console.log('Storage fallback and offline checks PASS');
 await ctx.close();
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})




