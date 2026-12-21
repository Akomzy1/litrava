// Run only with the rollback server in apps/api/tests/browser_server.py.
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { chromium } from "@playwright/test";

const health = await fetch("http://127.0.0.1:8000/api/v1/health");
assert.equal(health.headers.get("x-local-rehearsal"),"rollback","Start the isolated browser server first.");
const out=process.argv.includes("--delivery")?".local/qa/m4":".local/qa/m3";
await mkdir(out,{recursive:true});
const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL||undefined});
const root="http://127.0.0.1:3000/workspace";
let b=await browser.newPage({viewport:{width:1440,height:920}});

const button=(page,name)=>page.getByRole("button",{name,exact:true});
const visible=async locator=>locator.waitFor({state:"visible",timeout:30000});
async function login(page,n){
  await page.bringToFront();
  page.setDefaultTimeout(90000);
  await page.goto(root);
  await page.getByLabel("Demo mobile number").fill(String(n).padStart(11,"0"));
  await button(page,"Request code").click();
  await button(page,"Open local inbox").click();
  await page.getByLabel("One-time code").fill(await page.getByLabel("Local code").innerText());
  await button(page,"Verify code").click();
  await visible(page.locator(".deliveries"));
}

const panel=p=>p.locator(".procurement:not(.deliveries)");
async function capture(p,name) {
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),"horizontal overflow "+name);
  await panel(p).screenshot({path:out+"/"+name+".png",animations:"disabled"});
}
const errors=[];
function monitor(p){
 p.on("pageerror",e=>errors.push(e.message));
 p.on("response",r=>{if(r.status()>=400&&r.url().includes("/access/"))console.log("API",r.status(),r.url().split("/access/")[1].split("/")[0])});
}
const measure=process.argv.includes("--m7-network");
const times=[];
const split=process.argv.includes("--split");
const delivery=split||process.argv.includes("--delivery");
let tide;
const jobs=p=>p.locator(".deliveries");
async function openJobs(page){
  await page.bringToFront();
  if(await jobs(page).locator(":scope > details[open]").count())await button(page,"Refresh deliveries").click();
  else await jobs(page).locator("summary").first().click();
}
async function shot(page,name){
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),"job overflow");
 await jobs(page).screenshot({path:out+"/"+name+".png",animations:"disabled"});
}
async function throughDelivery(){
  const network=measure?await b.context().newCDPSession(b):null;
  await b.setViewportSize(measure?{width:360,height:800}:{width:1440,height:920});
  if(network){
    await network.send("Network.enable");
    await network.send("Network.emulateNetworkConditions",{offline:false,latency:150,downloadThroughput:187500,uploadThroughput:187500});
  }
  await button(b,"Preview Tide House Demo").click();
  if(measure){
   await visible(panel(b).getByText(/Approval preview/));
   assert.match(await panel(b).locator(".deal").filter({hasText:"Approval preview"}).locator(".grand").innerText(),/766,000/);
   assert.ok(await b.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  }
  await panel(b).locator(".approval input[type=checkbox]").check();
  await button(b,"Approve simulated booking").click();
  await visible(jobs(b).getByText("Awaiting supplier",{exact:true}));
  if(network){
    assert.ok(await b.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await network.detach();
    console.log("PASS T01 approval at 360 px under throttling");
  }
  await openJobs(tide);
  await jobs(tide).getByLabel(/We have the stock/).check();
  await button(tide,"Confirm booking").click();
  await visible(jobs(tide).getByText("Booked",{exact:true}));
  console.log("Booking confirmed by Tide House");
  await openJobs(b);
  await jobs(b).getByLabel(/Report ₦/).check();
  await button(b,"Report simulated transfer").click();
  await visible(jobs(b).getByText("reported",{exact:true}));
  await shot(b,"payment");
  await openJobs(tide);
  await jobs(tide).locator('select[name="crew"]').selectOption("Crew A");
  await button(tide,"Assign supplier crew").click();
  await visible(jobs(tide).getByText("Supplier assigned crew",{exact:true}));
  assert.equal(await button(tide,"Report departure").count(),0);
  const finance=await browser.newPage({viewport:{width:1440,height:920}});
  monitor(finance);
  await login(finance,14);
  await openJobs(finance);
  await jobs(finance).locator('select[name="decision"]').selectOption("received");
  await button(finance,"Record finance decision").click();
  await visible(jobs(finance).getByText("cleared",{exact:true}));
  await finance.close();
  await openJobs(tide);
  await button(tide,"Report departure").click();
  await jobs(tide).locator('input[name="reported"]').fill(split?"300":"570");
  await button(tide,"Submit meter ticket").click();
  await visible(jobs(tide).getByText("Awaiting receipt",{exact:true}));
  await shot(tide,"ticket");
  if(!split)await tide.close();
  console.log("Finance cleared. Supplier recorded departure and ticket.");
  const recipient=await browser.newPage({viewport:{width:360,height:800},hasTouch:true});
  monitor(recipient);
  await login(recipient,16);
  if(!await recipient.locator(".selected h2").filter({hasText:"Harbour Hotel"}).count()){
    await recipient.getByRole("button",{name:/Harbour Hotel/}).click();
    await visible(recipient.locator(".selected h2").filter({hasText:"Harbour Hotel"}));
  }
  await openJobs(recipient);
  if(split){
    await jobs(recipient).locator('[name=litres]').fill("300");
    await jobs(recipient).locator('[name=stage]').selectOption("partial");
    await jobs(recipient).locator('[name=proof]').fill("DEMO-DROP1");
    await jobs(recipient).getByLabel(/I checked the ticket/).check();
    await button(recipient,"Record accepted litres").click();
    await visible(jobs(recipient).getByText(/300 L accepted so far/));
    await openJobs(tide);
    await jobs(tide).locator('[name=reported]').fill("300");
    await button(tide,"Submit meter ticket").click();
    await visible(jobs(tide).getByText("Awaiting receipt",{exact:true}));
    await openJobs(recipient);
    await jobs(recipient).locator('[name=rejected]').fill("30");
    await tide.close();
  }
  await jobs(recipient).locator('input[name="litres"]').fill(split?"270":"570");
  assert.doesNotMatch(await jobs(recipient).innerText(),/₦|payment|reference/i);
  await jobs(recipient).locator('select[name="issue"]').selectOption("quantity");
  await jobs(recipient).locator('input[name="proof"]').fill("DEMO-SHORT30");
  await jobs(recipient).getByLabel(/I checked the ticket/).check();
  await button(recipient,"Record accepted litres").click();
  await visible(jobs(recipient).getByText(/30 L short/));
  if(split)await visible(jobs(recipient).getByText("Independent receipts · 2"));
  await shot(recipient,"case-phone");
  await openJobs(b);
  await visible(jobs(b).getByText(/30 L short/));
  await shot(b,"case-desktop");
  console.log("Passed 600 L ordered / 570 L accepted. Private recipient view, no supplier charge, 30 L case.");
}
try{
 monitor(b);
 await login(b,17);
 if(!await b.locator(".selected h2").filter({hasText:"Harbour Hotel"}).count()){
   await b.getByRole("button",{name:/Harbour Hotel/}).click();
   await visible(b.locator(".selected h2").filter({hasText:"Harbour Hotel"}));
 }
 assert.equal(await panel(b).count(),1,"one request desk for the active site");
 assert.equal(await jobs(b).count(),1,"one delivery desk for the active site");
 await panel(b).locator("summary").first().click();
 if(measure)times.push(await (await import("./measure_m7.mjs")).measureScreen(b,false));
 await button(b,"New diesel request").click();
 await panel(b).locator("[name=mode]").selectOption("hybrid");
 if(measure){
   const toggle=panel(b).locator("summary").first();
   await toggle.focus();
   await b.keyboard.press("Enter");
   await b.keyboard.press("Enter");
   await visible(panel(b).locator("[name=mode]"));
   assert.equal(await panel(b).locator("[name=mode]").inputValue(),"hybrid");
   await visible(b.locator(".selected h2").filter({hasText:"Harbour Hotel"}));
 }
 await panel(b).getByLabel(/Compare against/).check();
 await button(b,"Save & find suppliers").click();
 await visible(panel(b).getByText("Tide House Demo",{exact:true}));
 assert.equal(await panel(b).locator(".slip").count(),3);
 for(const box of await panel(b).locator(".slip input").all())await box.check();
 await panel(b).getByLabel(/I confirm one delivery/).check();
 await capture(b,"review");
 await button(b,"Invite selected suppliers").click();
 await visible(panel(b).getByText(/Invitations saved/));
 console.log("Reviewed three recipients");
 for(const [id,price,eta] of [[5,"1255","14"],[11,"1270","13"],[12,"1240","17"]]){
   const supplier=await browser.newPage({viewport:{width:360,height:800},hasTouch:true});
   monitor(supplier);
   await login(supplier,id);
   await panel(supplier).locator("summary").first().click();
   const rate=panel(supplier).locator("[name=rate]");
   await visible(rate);
   assert.doesNotMatch(await panel(supplier).innerText(),/Harbour|771,000|766,000/);
   await rate.fill(price);
   const arrival=panel(supplier).locator("[name=arrival]");
   assert.equal(await panel(supplier).locator("[name=expires]").inputValue(),await arrival.inputValue(),"new quote stays valid through the review window");
   await arrival.fill((await arrival.inputValue()).slice(0,11)+eta+":00");
   await panel(supplier).getByLabel(/I confirm stock/).check();
   await button(supplier,"Review private quote").click();
   await button(supplier,"Submit private quote").click();
   await visible(panel(supplier).getByText("Private quote submitted."));
   if(id===11)await capture(supplier,"mobile");
   if(delivery&&id===11)tide=supplier;else await supplier.close();
   console.log("Private bid",id);
 }
 await b.close();
 b=await browser.newPage({viewport:{width:1440,height:920}});
 monitor(b);
 await login(b,13);
 if(!await b.locator(".selected h2").filter({hasText:"Harbour Hotel"}).count()){
   await b.getByRole("button",{name:/Harbour Hotel/}).click();
   await visible(b.locator(".selected h2").filter({hasText:"Harbour Hotel"}));
 }
 await panel(b).locator("summary").first().click();
 await visible(panel(b).getByText(/₦5,000 less/));
 assert.match(await panel(b).locator(".best").innerText(),/Tide House Demo[\s\S]*766,000/);
 await visible(panel(b).getByText("Outside the delivery window."));
 await capture(b,"comparison");
 await button(b,"Preview Tide House Demo").click();
 await visible(panel(b).getByText(/Approval preview/));
 await capture(b,"preview");
 await b.setViewportSize({width:360,height:800});
 await button(b,"Back to requests").click();
 await visible(panel(b).locator(".best"));
 await capture(b,"mobile-comparison");
 if(measure)times.push(await (await import("./measure_m7.mjs")).measureScreen(b,true));
 if(delivery)await throughDelivery();
 if(measure)assert.deepEqual(times,[true,true],"T01 needs 95/100 within three seconds on both screens");
 assert.deepEqual(errors,[]);
 console.log("Passed separate requester, approver and supplier sessions, 3 private quotes, exclusions, savings, preview and mobile checks");
} catch(e) {
 for(const c of browser.contexts())for(const p of c.pages()) console.log((await p.locator("body").innerText().catch(()=>"")).slice(0,1050));
 throw e;
} finally {await browser.close()}
