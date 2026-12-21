// Run with the loopback preview running and the portable file rebuilt.
import { chromium } from '@playwright/test';
import { pathToFileURL } from 'node:url';
import path from 'node:path';
import assert from 'node:assert/strict';
import { mkdir } from 'node:fs/promises';
await mkdir('.local/qa191/regression', { recursive: true });
const errors = [];
const source = name => pathToFileURL(path.resolve('website', name+'.html')).href;

(async () => {
  const browser = await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL || 'chrome',headless:true});
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(90000);
    page.on('pageerror',e=>errors.push(e.message));
    page.on('requestfailed',req=>{if(!req.url().startsWith('data:')) errors.push(req.url().slice(0,100))});
    const shot = async name => page.screenshot({path:'.local/qa191/regression/'+name+'.jpg',quality:86});
    const click = selector => page.locator(selector).first().click();
    const openMenu = name => click('.active [data-dialog="'+name+'"]');
    const choose = async name => {
      await click('#panel [data-dialog="'+name+'"]');
      assert.ok(await page.locator('dialog').evaluate(d=>d.scrollWidth<=d.clientWidth),name);
    };
    const wait = ms => page.waitForTimeout(ms);
    const close = () => page.keyboard.press('Escape');
    const contains = async (selector,str) => assert.ok((await page.innerText(selector)).includes(str),str);
    async function checkRoadmap(width) {
      const start = '#menu';
      await click(start);
      await choose('about');
      async function states(input, output, labels) {
        for (const [index, label] of labels.entries()) {
          await page.selectOption('#'+input, {index});
          await contains('#'+output,label);
          assert.ok(await page.locator('dialog').evaluate(d=>d.scrollWidth<=d.clientWidth),input);
        }
      }
      await choose('network');
      await states('direction','pathInfo',['Invite my supplier','Invite my customer']);
      await choose('audit');
      await states('relief','caseInfo',['500 L','₦12,350,000','₦0 outstanding']);
      await close();
      await click(start);
      await choose('gas');
      await contains('#panel','No gas orders');
      await choose('gasCase');
      await states('gasReading','gasGap',['₦350,000','Quantities agree','More evidence needed']);
      await choose('gas');
      await choose('energy');
      assert.ok(await page.locator('#panel-title').evaluate(el=>el===document.activeElement));
      await shot('energy-'+width);
      await choose('examples');
      await states('analysisType','energyResult',['₦186.67','₦120 per km','More evidence needed']);
      await close();
      assert.ok(await page.locator(start).evaluate(el=>el===document.activeElement));
    }
    async function move(percent) {
      await page.evaluate(p=>scrollTo({top:p*(document.documentElement.scrollHeight-innerHeight),behavior:'instant'}),percent);
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      await wait(200);
    }
    async function bounds(name) {
      const result = await page.evaluate(() => {
        const box = s => document.querySelector(s).getBoundingClientRect();
        const title = box('.active .label'), actions = box('.active .actions');
        return {
          top: title.top - box('header').bottom,
          bottom:box('footer').top - actions.bottom,
          edge:innerWidth-Math.max(...Array.from(document.querySelectorAll('.active button, footer button, header button'),b=>b.getBoundingClientRect().right)),
          active:document.querySelectorAll('.caption:not([inert])').length,
          width:document.documentElement.scrollWidth-innerWidth
        };
      });
      if(result.top < 0 || result.bottom < 0 || result.edge < 0 || result.active!==1 || result.width>0) errors.push([name,result]);
    }
    await page.goto('http://127.0.0.1:4500/',{waitUntil:'domcontentloaded'});
    await page.evaluate(()=>document.fonts.ready);
    const first = page.locator('[data-sc-waypoint="Diesel"] img');
    assert.equal(await first.getAttribute('src'), 'assets/diesel.webp');
    assert.equal(await page.locator('[data-sc-waypoint="Fleets"] img').getAttribute('src'), 'assets/fleet.webp');
    await first.evaluate(el => el.decode());
    for(const [width,height] of [[1440,900],[390,844],[360,640],[768,1024],[320,568],[568,320],[844,390],[1024,768],[720,450],[1280,720],[1366,768]]) {
      await page.setViewportSize({width,height});
      await wait(180);
      const steps = width===1440||width===390 ? [0,.15,.3,.44,.6,.72,.86,1] : [0,.35,.65,1];
      for(const progress of steps) {
        await move(progress);
        const name = width+'-'+Math.round(progress*100);
        await bounds(name);
        if (progress === 0 && width < height) {
          // Verify the visible tanker at the opening, including both ends of its silhouette.
          const limits = await first.evaluate(el => {
            const r = el.getBoundingClientRect();
            const scale = Math.max(r.width / el.naturalWidth, r.height / el.naturalHeight);
            const left = r.left + (r.width - el.naturalWidth * scale) *
              parseFloat(getComputedStyle(el).objectPosition) / 100;
            return [left + 1070 * scale, left + 1790 * scale];
          });
          if (limits[0] < -1 || limits[1] > width+1) errors.push([name,'tanker crop',limits]);
        }
        if([1440,390,360,768,568].includes(width)) await shot(name);
      }
      console.log('Checked',width,height);
    }
    console.log('Bounds errors', errors);
    await page.waitForFunction(()=>document.querySelector('video')?.readyState>=2);
    assert.match(await page.locator('video').getAttribute('data-desktop'), /diesel\.mp4$/);
    assert.equal(await page.locator('video').evaluate(v=>v.videoWidth),1600);
    await move(.14);
    await page.waitForFunction(()=>document.querySelector('video')?.currentTime>1);
    await move(0);
    await page.mouse.move(1160,220);
    await wait(400);
    await shot('pointer');
    await click('#playback');
    await wait(800);
    assert.ok(await page.evaluate(()=>scrollY>0));
    await click('#playback');
    await move(0);
    await page.waitForSelector('main[data-chapter="0"]');
    await click('#next');
    await page.waitForSelector('main[data-chapter="1"]');
    assert.equal(await page.getAttribute('main','data-chapter'),'1');
    await click('#previous');
    await page.waitForSelector('main[data-chapter="0"]');
    assert.equal(await page.getAttribute('main','data-chapter'),'0');
    console.log('Motion',await page.evaluate(()=>Array.from(document.querySelectorAll("video"),v=>[v.readyState,v.videoWidth,v.error?.message])));
    await click('.chapters [data-go="2"]');
    await page.waitForSelector('main[data-chapter="2"]');
    await click('.chapters [data-go="0"]');
    await page.waitForSelector('main[data-chapter="0"]');
    await checkRoadmap(page.viewportSize().width);
    await click('.caption.active [data-dialog="quotes"]');
    await contains('.win','766,000');
    await page.selectOption('#deadline','12');
    await contains('#offers','No offer');
    await close();
    await move(1);
    await page.waitForSelector('main[data-chapter="3"]');
    await move(.64);
    await page.waitForSelector('main[data-chapter="2"]');
    await move(.35);
    await page.waitForSelector('main[data-chapter="1"]');
    assert.equal(await page.getAttribute('main','data-chapter'),'1');
    await move(0);
    assert.equal(await page.getAttribute('main','data-chapter'),'0');
    const plain = await browser.newPage({javaScriptEnabled:false});
    await plain.goto('http://127.0.0.1:4500/');
    assert.ok(await plain.locator('.fallback').isVisible());
    assert.equal(await plain.locator('.fallback h2').count(),4);
    await plain.close();
    // A missing film must leave the independent supplier's still visible and the UI usable.
    const fallback = await browser.newPage({viewport:{width:390,height:844}});
    fallback.setDefaultTimeout(90000);
    const missing = fallback.waitForResponse('**/diesel-mobile.mp4');
    await fallback.route('**/diesel-mobile.mp4',r=>r.fulfill({status:404,body:''}));
    await fallback.goto('http://127.0.0.1:4500/');
    assert.equal((await missing).status(),404);
    const poster = fallback.locator('[data-sc-waypoint="Diesel"] img');
    assert.equal(await poster.evaluate(async el=>{await el.decode(); return el.naturalWidth;}),1923);
    assert.equal(await fallback.locator('video').evaluate(v=>getComputedStyle(v).opacity),'0');
    await fallback.locator('.active [data-dialog="diesel"]').click();
    await fallback.locator('#panel [data-dialog="quotes"]').click();
    assert.match(await fallback.innerText('.win'),/766,000/);
    await fallback.close();
    console.log('Return journey, sample and static fallback passed');
    await page.emulateMedia({reducedMotion:'reduce'});
    await page.context().setOffline(true);
    await page.goto(source('LitravaEnergies_Preview'),{waitUntil:'domcontentloaded'});
    await wait(350);
    assert.ok(await page.isHidden('.trace'));
    assert.equal(await page.locator('video').count(),0);
    assert.ok(await page.isHidden('#playback'));
    assert.equal(await page.locator('.lens').first().evaluate(el=>getComputedStyle(el).transform),'none');
    await page.keyboard.press('Tab');
    assert.ok(await page.locator('.skip').evaluate(el=>el.matches(':focus-visible')));
    await page.keyboard.press('Tab');
    assert.ok(await page.locator('.wordmark').evaluate(el=>el.matches(':focus-visible')));
    await shot('reduced');
    for(const [width,height] of [[1366,768],[390,844],[320,568]]) {
      await page.setViewportSize({width,height});
      await wait(180);
      await click('.chapters [data-go="0"]');
      await page.waitForSelector('main[data-chapter="0"]');
      await openMenu('diesel');
      await choose('quotes');
      await contains('.win','₦766,000');
      await contains('#offers','₦771,000');
      await contains('#offers','Too late');
      assert.ok(await page.locator('dialog').evaluate(d=>d.scrollWidth<=d.clientWidth));
      await shot('quotes'+width);
      await page.selectOption('#deadline','12');
      await contains('#offers','No offer');
      await click('#reset');
      for (const [site, expected] of [['Ikeja','₦758,000'],['Yaba','₦768,000']]) {
        await page.selectOption('#zone',site);
        await contains('.win',expected);
      }
      await page.selectOption('#litres','1500');
      await contains('#offers','No supplier covers this volume');
      await page.selectOption('#litres','600');
      await page.selectOption('#zone','Epe');
      await contains('#offers','paused');
      await page.selectOption('#zone','Badagry');
      await contains('#offers','No eligible suppliers');
      await click('#reset');
      assert.equal(await page.inputValue('#zone'),'Lekki Phase 1');
      await page.selectOption('#litres','1500');
      await contains('.win','₦1,900,500');
      await choose('diesel');
      await choose('delivery');
      await contains('#variance','30 L short');
      await page.selectOption('#received','600');
      await contains('#variance','quantity matches');
      await choose('diesel');
      await choose('generator');
      await contains('#estimate','12 L/hour · ₦390/kWh');
      await contains('#estimate','in 3 days');
      await page.selectOption('#daily','160');
      await contains('#estimate','in 2 days');
      await click('#validTank');
      await contains('#estimate','Check missing readings');
      await close();
      await click('.chapters [data-go="2"]');
      await openMenu('petrol');
      await choose('evidence');
      await contains('#risk','Insufficient evidence');
      await page.selectOption('#sensor','12');
      await contains('#risk','₦60,000 under review');
      await page.selectOption('#sensor','62');
      await contains('#risk','supports the recorded purchase');
      await choose('petrol');
      await choose('stations');
      await contains('#trip','₦250 less');
      await click('#detour');
      await contains('#trip','₦800 less');
      await click('#stock');
      await contains('#trip','Recheck required');
      await choose('petrol');
      await choose('fleet');
      await contains('#mileage','₦133.33/km');
      await contains('#mileage','9 km/L');
      await click('#full');
      await contains('#mileage','Add two verified');
      await close();
      await click('.chapters [data-go="3"]');
      await openMenu('aviation');
      await choose('avquote');
      await contains('#avtotals','B costs ₦50,000 less');
      await click('#deferred');
      await contains('#avtotals','A costs ₦30,000 less');
      await choose('aviation');
      await choose('air');
      await contains('#gap','200 L');
      await click('#ticket');
      await contains('#gap','100 L');
      await contains('#gap','₦150,000');
      await contains('#credit-note','₦90,000');
      await contains('#credit-note','₦60,000');
      await choose('aviation');
      await click('[data-go="0"].menu-link');
      await click('.ask');
      await page.locator('.suggest').filter({hasText:"Who can supply me?"}).click();
      await contains('#conversation','Supplier B');
      await close();
      for(const dialog of ['faq','suppliers','about']){
        await click('#menu');
        if(dialog==='suppliers')await click('#suppliers-mobile summary');
        await click('#panel [data-dialog="'+dialog+'"]');
        if(dialog==='faq') await click('#panel summary');
        await close();
      }
      await checkRoadmap(width);
      console.log('Offline demos verified',width);
    }
    await page.emulateMedia({reducedMotion:'no-preference'});
    await page.reload({waitUntil:'load'});
    await page.waitForFunction(()=>document.querySelector('video')?.readyState>=2);
    assert.equal(await page.locator('video').evaluate(v=>v.videoWidth),960);
    await move(.18);
    await page.waitForFunction(()=>document.querySelector('video')?.currentTime>1);
    await move(.025);
    await page.waitForFunction(()=>document.querySelector('video')?.currentTime < 1);
    console.log('Offline terminal',await page.locator('video').evaluate(v=>[v.videoWidth,v.currentTime]));
    assert.deepEqual(errors,[]);
  } finally { console.log(errors); await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
