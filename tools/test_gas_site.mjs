// Dedicated local website QA. A new browser context per width, no user session.
import {chromium,expect} from "@playwright/test";
import {mkdir} from "node:fs/promises";
import assert from "node:assert/strict";
const out=".local/qa191",base="http://127.0.0.1:4500/";
const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL||"chrome"});
const faults=[];
await mkdir(out,{recursive:true});
try {
 for (const [width,height] of [[1440,900],[390,844],[320,568],[568,320],[360,640],[820,1180],[1280,800]]){
  const mobile=width<1051;
  const page=await browser.newPage({viewport:{width,height},hasTouch:mobile,reducedMotion:"reduce"});
  const at=s=>page.locator(s);
  const status=at("#gas-output"), panel=at("#panel");
  const click=async s=>{if(mobile)await at(s).tap();else await at(s).click()};
  const shot=name=>page.screenshot({timeout:120000,path:out+"/"+width+"-"+name+".png"});
  const escape=()=>page.keyboard.press("Escape");
  const to=id=>click('#panel [data-dialog="'+id+'"]');
  const text=(sel,t)=>expect(at(sel)).toContainText(t,{timeout:6000});
  const fit=async(label)=>{
   const bad=await page.evaluate(()=>[document.documentElement,...document.querySelectorAll('header, footer, .caption.active, .actions, dialog[open], .dialog-inner, .service-list, .energy-box')].filter(el=>el.clientWidth>0&&el.scrollWidth>el.clientWidth+1).map(el=>[el.tagName,el.className,el.scrollWidth,el.clientWidth]));
   if(bad.length)faults.push([width,label,bad]);
  };
  page.setDefaultTimeout(60000);
  page.on("pageerror",e=>{console.error(e.message);faults.push(e.message)});
  page.on("response",r=>{if(r.status()>=400)faults.push([r.url(),r.status()])});
  await page.route("**/*",route=>{
   const req=route.request();
   if(req.url().startsWith(base)&&req.method()==="GET")return route.continue();
   faults.push(["External or unexpected request",req.url().slice(0,90)]);
   return route.abort();
  });
  await page.goto(base,{timeout:90000});
  await page.evaluate(()=>document.fonts.ready);
  const broken=await page.evaluate(()=>Array.from(document.images).filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src));
  if(broken.length)console.log("Image diagnostics",broken);
  assert.deepEqual(broken,[]);
  assert.equal(await at(".caption").count(),4);
  assert.equal(await at(".trace").isVisible(),false);
  for(const i of [0,1,2,3,2,1]){
    await click('.chapters [data-go="'+i+'"]');
    await expect(at("main")).toHaveAttribute("data-chapter",String(i));
    assert.equal(await at(".caption:not([inert])").count(),1);
    await expect(at(".caption.active :is(h1,h2)")).toHaveText(["Cut fuel costs.Stay in control.","A smarter wayto manage gas.","Every fill.Every kilometre.","Precision atevery altitude."][i],{timeout:3000});
    await fit("chapter "+i);
  }
  await shot("gas-reduced");
  const top=mobile?"#gas-mobile summary":"#gas-trigger", list=mobile?"#gas-mobile .service-list":"#gas-list";
  if(mobile)await click("#menu");
  await click(top);
  await expect(at(list)).toBeVisible();
  const rows=at(list+" li");
  assert.equal(await rows.count(),4);
  for(const [n,t] of ["Find a Gas Supplier","Become a Gas Supplier","Manage My Gas Business","Compare Energy Costs"].entries()){
    await expect(rows.nth(n)).toContainText(t);
    assert.equal(await rows.nth(n).locator("a,button,[tabindex]").count(),n===3?1:0);
  }
  assert.equal(await at(list+" .service-badge").count(),3);
  await fit("dropdown");
  await shot("menu");
  await escape();
  await expect(at(top)).toBeFocused();
  await expect(at(list)).toBeHidden();
  if(!mobile){
   await click(top);await page.mouse.click(width-20,height/2);
   await expect(at(list)).toBeHidden();
   await at(top).focus();await page.keyboard.press("ArrowDown");
   await expect(at(list+" button")).toBeFocused();
   await page.keyboard.press("Enter");
  }else{await click(top);await click(list+" button")}
  await text("#calc-result","₦17,000,000 lower");
  await text("#calc-result","₦204,000,000");
  await text("#calc-result","₦186.67/kWh");
  await at("#le-tariff").fill("1125");await text("#calc-result","Equal cost");
  await at("#le-tariff").fill("1,200");await text("#calc-result","₦3,000,000 higher");
  await at("#le-output").fill("");await text("#calc-result","Check your inputs");
  await at("#le-output").fill("-50");await expect(at("#le-output")).toHaveAttribute("aria-invalid","true");
  await click("#reset-costs");await text("#calc-result","₦17,000,000 lower");
  await fit("calculator");await shot("costs");
  await escape();await expect(at(mobile?"#menu":top)).toBeFocused();
  await click('.caption.active [data-dialog="gas"]');
  await expect(at("#panel-title")).toBeFocused();
  await fit("choices");await shot("choices");
  assert.equal(await at("#panel details").count(),6);
  if([1440,390].includes(width)){
  await to("gasBuy");await text("#gas-output","₦20,100,000");
  assert.doesNotMatch(await status.innerText(),/New supplier/);
  await at("#gas-mode").selectOption("Marketplace");
  await click("#gas-consent");await text("#gas-output","2 comparable");
  await expect(status).not.toContainText("Current supplier");
  await at("#gas-mode").selectOption("Hybrid");
  await text("#gas-output","Permission required");
  await click("#gas-consent");await text("#gas-output","3 comparable");
  await at("#gas-basis").selectOption({index:2});
  await expect(at("#gas-consent")).not.toBeChecked();
  await click("#gas-consent");await text("#gas-output","Validity expired");
  await click("#gas-exclusive");await text("#gas-output","Exclusive agreement");
  await at("#gas-terms").selectOption({index:1});await text("#gas-output","Records only");
  await fit("buyer");
  await to("gas");await to("gasSell");
  for(const i of [0,1,2,3,4]){
    await at("#gas-status").selectOption({index:i});
    await expect(status).not.toContainText("₦");
    await at("#gas-visible").check();
    if(i===1)await text("#gas-output","₦20,100,000");else await expect(status).not.toContainText("₦");
    assert.doesNotMatch(await status.innerText(),/New supplier|20,000,000|20,200,000/);
  }
  await fit("supplier");
  await to("gas");await to("gasManage");
  await text("#gas-output","20,000 kg to target");
  await at("#gas-site").selectOption("Ikeja");await text("#gas-output","1.5 days");
  await at("#gas-inbound").selectOption({index:1});await text("#gas-output","1,000 kg pending");
  await at("#gas-inbound").selectOption({index:2});await text("#gas-output","2,500 kg");
  await click("#gas-incomplete");await text("#gas-output","More evidence needed");
  await expect(status).not.toContainText("days");await fit("plant");
  await to("gasCase");await text("#gasGap","350 kg · ₦350,000");
  await at("#gasPaid").selectOption({index:1});await text("#gasGap","₦9,650,000");
  await click("#gas-credit");await expect(at("#gas-credit")).toBeDisabled();
  await text("#gasGap","₦9,650,000");
  await at("#gasReading").selectOption({index:1});await text("#gasGap","Quantities agree");
  await at("#gasReading").selectOption({index:2});await text("#gasGap","More evidence needed");
  await fit("audit");
  for(const [id,role] of [["gasBuy","Gas buyer"],["gasSell","Gas supplier"],["gasManage","Gas plant operator"]]){
    await to("gas");await to(id);await to(id+"Note");
    await expect(at("#draft")).toBeDisabled();await expect(at("#interest-role")).toHaveValue(role);
    await click("#local-only");await click("#draft");await fit("draft");
    await expect(at("textarea")).toHaveValue(new RegExp(role));await expect(at("#copy-note")).toBeVisible();
    await at("#interest-area").selectOption("Abuja");assert.equal(await at("textarea").count(),0);
    await click("#local-only");await click("#draft");await click("#discard");
    assert.equal(await at("textarea").count(),0);await click("#local-only");await click("#draft");
    await click("#panel .menu-link:last-child");
    assert.equal(await at("textarea").count(),0);
  }
  }
  await escape();await click(".ask");
  await at(".suggest").filter({hasText:"Can you compare diesel and gas costs?"}).click();
  await to("energy");await text("#calc-result","₦17,000,000");
  await escape();
  assert.deepEqual(await page.evaluate(()=>[localStorage.length,sessionStorage.length,document.cookie]),[0,0,""]);
  await page.mouse.click(4,height/2);
  await page.emulateMedia({reducedMotion:"no-preference"});
  await page.evaluate(()=>scrollTo(0,0));
  await page.waitForFunction(()=>document.querySelector('video')?.readyState>=2);
  for (const [idx,percent] of [[0,0],[1,.34],[2,.66],[3,1],[2,.66],[1,.34],[0,0]]){
   await page.evaluate(p=>scrollTo(0,p*(document.documentElement.scrollHeight-innerHeight)),percent);
   await expect(at("main")).toHaveAttribute("data-chapter",String(idx));
   await page.waitForTimeout(480);
   await expect(at(".trace")).toBeVisible();
   if(idx===1)await shot("gas");
  }
  await page.close();
  console.log("Gas and calculator flows",width,height,JSON.stringify(faults.filter(f=>f[0]===width)));
 }
 assert.deepEqual(faults,[]);
}finally{await browser.close()}
