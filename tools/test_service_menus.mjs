// Run against the local public preview only. No account or network services.
import {chromium,expect} from '@playwright/test';
import assert from 'node:assert/strict';
import {mkdir} from 'node:fs/promises';
const menus={
  diesel:['Diesel',['quotes','delivery','generator']],
  gas:['Gas',['energy']],
  fleet:['Fleet',['fleet','evidence','stations']],
  aviation:['Aviation',['air','avquote']],
  enterprise:['Enterprise',['enterprise','network','audit','savings']],
  suppliers:['For suppliers',['suppliers','buyerInvite']]
};
const out='.local/qa192',base='http://127.0.0.1:4500/';
await mkdir(out,{recursive:true});
const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL||'chrome'});
const baseline={}, faults=[];
try {
 for(const [width,height] of [[1440,900],[390,844],[320,568],[568,320],[820,1180],[1051,560],[1161,720],[1280,800],[1366,440]]){
  const mobile=width<=1050||height<=550,full=width===1440||width===390;
  const p=await browser.newPage({viewport:{width,height},hasTouch:mobile,reducedMotion:'reduce'});
  p.setDefaultTimeout(120000);
  p.on('pageerror',e=>{faults.push(e.message);console.error(e.message)});
  p.on('response',r=>{if(r.status()>=400)faults.push(r.url())});
  await p.route('**/*',r=>{
    const req=r.request();
    if(req.url().startsWith(base)&&req.method()==='GET')return r.continue();
    faults.push(req.url());return r.abort();
  });
  const at=s=>p.locator(s),press=k=>p.keyboard.press(k);
  const click=async s=>mobile?at(s).tap():at(s).click();
  const trigger=k=>'#'+k+(mobile?'-mobile summary':'-trigger');
  const list=k=>'#'+k+(mobile?'-mobile .service-list':'-list');
  const panel=at('#panel');
  const shot=name=>p.screenshot({path:out+'/'+width+'-'+name+'.png',timeout:120000});
  await p.goto(base,{timeout:90000});
  await p.evaluate(()=>document.fonts.ready);
  await expect(at('nav')).toBeVisible({visible:!mobile});
  const bounds=await p.evaluate(()=>{
    const box=s=>document.querySelector(s).getBoundingClientRect();
    return [box('.wordmark').right,box('nav').left,box('nav').right,box('.utilities').left];
  });
  if(!mobile)assert.ok(bounds[0]<=bounds[1]&&bounds[2]<=bounds[3],JSON.stringify([width,bounds]));
  if(mobile)await click('#menu');
  for(const [key,[name,ids]] of Object.entries(menus)){
    const t=trigger(key),l=list(key);
    if(full)console.log('Checking',width,key);
    await expect(at(t)).toHaveAccessibleName(name);
    await click(t);
    await expect(at(l)).toBeVisible();
    if(!mobile)await expect(at(t)).toHaveAttribute('aria-expanded','true');
    await expect(at(mobile?'.service-mobile[open]':'.service-trigger[aria-expanded=true]')).toHaveCount(1);
    const details=await at(l).evaluate(el=>({
      entries:Array.from(el.querySelectorAll('li'),li=>[li.textContent,li.querySelector('button')?.dataset.dialog]),
      invalid:el.querySelectorAll('.service-pending :is(a,button,input,[tabindex]),.service-pending:is([tabindex],[data-dialog],[onclick])').length,
      overflow:[document.documentElement,el,...el.querySelectorAll('li,button,span'),...document.querySelectorAll('dialog[open],header')].some(x=>x.clientWidth&&x.scrollWidth>x.clientWidth+1),
      caption:el.querySelector('.service-caption').textContent
    }));
    assert.equal(details.overflow,false,width+' '+key+' horizontal overflow');
    assert.equal(details.invalid,0);
    assert.equal(details.caption,key==='gas'?'Calculator':'Interactive previews');
    assert.deepEqual(details.entries.filter(e=>e[1]).map(e=>e[1]),ids);
    assert.equal(details.entries.filter(e=>!e[1]&&e[0].endsWith('Coming Soon')).length,key==='gas'?3:key==='enterprise'?6:4);
    baseline[key]??=details;
    assert.deepEqual(details,baseline[key]);
    const box=await at(mobile?'#panel .close':l).boundingBox();
    assert.ok(box.x>=0&&box.x+box.width<=width+1&&box.y>=0&&box.y+box.height<=height+1,JSON.stringify([key,width,box]));
    if(full&&['fleet','aviation','suppliers'].includes(key)){
      await p.waitForTimeout(260);await shot(key);
    }
    if(full){
      await at(l+' .service-pending').first().click();
      await expect(at(l)).toBeVisible();
      for(const [i,id] of ids.entries()){
        if(i){if(mobile)await click('#menu');await click(t)}
        await click(l+' [data-dialog="'+id+'"]');
        await expect(panel).toHaveAttribute('data-view',id);
        await expect(at('#panel-title')).toBeFocused();
        await expect(at('#content')).not.toBeEmpty();
        if(id==='evidence'){await at('#sensor').selectOption('12');await expect(at('#risk')).toContainText('₦60,000')}
        if(id==='air'){await click('#ticket');await expect(at('#gap')).toContainText('100 L')}
        if(id==='energy'){await at('#le-tariff').fill('1125');await expect(at('#calc-result')).toContainText('Equal cost')}
        if(id==='buyerInvite'){
          await expect(at('#content')).toContainText('independently confirm');
          await click('#panel [data-dialog="network"]');
          await at('#direction').selectOption({index:1});
          await expect(at('#pathInfo')).toContainText('Invite my customer');
        }
        await press('Escape');
        await expect(at(mobile?'#menu':t)).toBeFocused();
      }
      if(mobile)await click('#menu');
    }
  }
  const fleet=trigger('fleet'),l=list('fleet');
  if(!full)await press('Escape');
  await at(fleet).focus();
  await press('Space');
  await expect(at(l)).toBeVisible();
  await press('ArrowDown');
  await expect(at(l+' [data-dialog="fleet"]')).toBeFocused();
  await press('ArrowUp');
  await expect(at(l+' [data-dialog="stations"]')).toBeFocused();
  await press('Escape');
  await expect(at(fleet)).toBeFocused();
  await expect(at(l)).toBeHidden();
  await press('Enter');await press('Tab');
  await expect(at(l+' [data-dialog="fleet"]')).toBeFocused();
  await press('Shift+Tab');
  if(!mobile){
    await press('ArrowRight');await expect(at('#aviation-list')).toBeVisible();
    await press('ArrowLeft');await expect(at(l)).toBeVisible();
    await p.mouse.click(width-4,height-8);await expect(at(l)).toBeHidden();
  }else{
    await click('#panel .close');await expect(panel).toBeHidden();
    if(full){
      await click('#menu');await click('#fleet-mobile summary');
      await p.touchscreen.tap(3,Math.floor(height/2));
      await expect(panel).toBeHidden();
    }
    await click('#menu');await click('#aviation-mobile summary');
    await click('#panel .chapter-links [data-go="3"]');
    await expect(at('main')).toHaveAttribute('data-chapter','3');
  }
  assert.deepEqual(await p.evaluate(()=>[localStorage.length,sessionStorage.length,document.cookie]),[0,0,'']);
  assert.deepEqual(faults,[]);
  await p.close();
  console.log('PASS',width,height,full?'all 15 actions':'all six menus','keyboard, focus and bounds');
 }
}finally{await browser.close()}
