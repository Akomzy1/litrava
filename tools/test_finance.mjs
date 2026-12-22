// Run only with the rollback server in apps/api/tests/browser_server.py.
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { chromium } from "@playwright/test";

const health = await fetch("http://127.0.0.1:8000/api/v1/health");
assert.equal(health.headers.get("x-local-rehearsal"),"rollback","Start the isolated browser server first.");
const out=".local/qa/m5";
await mkdir(out,{recursive:true});
const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL||undefined});
const root="http://127.0.0.1:3000/workspace";
const b=await browser.newPage({viewport:{width:1440,height:920}});

const button=(page,name)=>page.getByRole("button",{name,exact:true});
const visible=async locator=>locator.waitFor({state:"visible",timeout:90000});
async function login(page,n){
  await page.bringToFront();
  page.setDefaultTimeout(90000);
  await page.goto(root);
  await page.getByLabel("Demo mobile number").fill(String(n).padStart(11,"0"));
  await button(page,"Request code").click();
  await button(page,"Open local inbox").click();
  await page.getByLabel("One-time code").fill(await page.getByLabel("Local code").innerText());
  await button(page,"Verify code").click();
  if(n===8){
    await visible(page.getByText("Operations MFA",{exact:true}));
    await button(page,"Open local inbox").click();
    await page.getByLabel("One-time code").fill(await page.getByLabel("Local code").innerText());
    await button(page,"Verify code").click();
  }
  await visible(page.locator(".finance"));
}


const s=await browser.newPage({viewport:{width:360,height:800}});
const o=await browser.newPage({viewport:{width:1200,height:860}});
const errors=[];
const panel=p=>p.locator(".finance");
const field=(parent,name)=>parent.locator('[name="'+name+'"]');
const click=(p,title)=>button(panel(p),title).click();
const open=(p,title)=>panel(p).locator("summary").filter({hasText:title}).first().click();
async function ready(p){
 await visible(panel(p).locator("fieldset:enabled"));
 const problem=panel(p).getByRole("alert");
 if(await problem.count())throw Error(await problem.innerText());
}
async function desk(p){
 await p.bringToFront();
 const next=p.waitForResponse(r=>r.url().includes("/access/finance/"));
 if(await panel(p).locator(":scope > details[open]").count())await click(p,"Refresh records");
 else await panel(p).locator("summary").first().click();
 assert.equal((await next).status(),200);
 await ready(p);
}
async function shot(p,name){
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),"horizontal overflow "+name);
 await panel(p).screenshot({path:out+"/"+name+".png",animations:"disabled"});
}
async function submit(p,form){
 const check=form.getByRole("checkbox");
 if(await check.count())await check.check();
 const pending=p.waitForResponse(r=>r.request().method()==="POST"&&r.url().includes("/access/"));
 await form.locator("button[type=submit]").click();
 const response=await pending;
 assert.ok(response.ok(),"write failed "+response.status());
 await ready(p);
 await visible(panel(p).getByText(/Recorded in simulation/));
}
async function step(p,title,fields={}){
 console.log(title);
 await open(p,title);
 const form=panel(p).locator("details[open] > form").filter({has:p.locator("input[type=checkbox]")}).last();
 for(const [k,value] of Object.entries(fields))await field(form,k).fill(value);
 await submit(p,form);
}
try{
 for(const page of [s,b,o])page.on("pageerror",e=>errors.push(e.message));
 await login(s,7);
 await desk(s);
 console.log("Import");
 await open(s,"Import historical invoice");
 const form=panel(s).locator("form:visible").first();
 const select=field(form,"site");
 const hotel=(await select.locator("option").allTextContents()).find(name=>name.endsWith(" / Harbour Hotel"));
 assert.ok(hotel,"connected site");
 await select.selectOption({label:hotel});
 await field(form,"ref").fill("DEMO-199");
 await field(form,"amount").fill("1000000");
 await field(form,"doc").fill("DEMO-ORIGINAL");
 await submit(s,form);
 await visible(panel(s).getByText("Supplier reported",{exact:true}));
 await login(b,13);
 if(!await b.locator(".selected h2").filter({hasText:"Harbour Hotel"}).count()){
   await b.getByRole("button",{name:/Harbour Hotel/}).click();
   await visible(b.locator(".selected h2").filter({hasText:"Harbour Hotel"}));
 }
 await desk(b);
 await open(b,"Evidence and history");
 await click(b,"View evidence 1");
 await visible(panel(b).locator("pre").filter({hasText:"SHA-256"}));
 await step(b,"Confirm original invoice");
 await step(b,"Report a transfer",{amount:"600000",transfer:"DEMO-FIRST1"});
 await desk(s);
 await click(s,"Receipts");
 await submit(s,panel(s).locator("form:visible"));
 const match=panel(s).locator("form:visible");
 await field(match,"invoice").selectOption({index:1});
 await field(match,"amount").fill("600000");
 await submit(s,match);
 await visible(panel(s).getByText(/₦0 unallocated/));
 await desk(b);
 await step(b,"Dispute an amount",{amount:"100000",proof:"DEMO-SHORT"});
 await visible(panel(b).getByText("₦300,000",{exact:true}));
 await shot(b,"desktop");
 await login(o,8);
 await desk(o);
 await step(o,"Propose a remedy",{amount:"100000",proof:"DEMO-CREDIT"});
 await desk(b);
 await step(b,"Agree to remedy");
 await desk(s);
 await click(s,"Invoices");
 await step(s,"Agree to remedy");
 await desk(o);
 await step(o,"Close with agreed remedy",{proof:"DEMO-CLOSED"});
 await click(o,"Reports");
 await visible(panel(o).getByText(/Pilot scorecard/));
 await shot(o,"scorecard");
 await desk(s);
 await visible(panel(s).getByText(/Approved credit note/));
 await shot(s,"mobile");
 await desk(b);
 await visible(panel(b).getByText(/Approved credit note/));
 await click(b,"Reports");
 const download=b.waitForEvent("download");
 await click(b,"Download redacted CSV");
 const csv=await (await download).createReadStream();
 let contents="";
 for await(const bytes of csv)contents+=bytes;
 assert.ok(contents.includes("100000000,10000000,60000000,30000000,0,30000000,confirmed"));
 assert.doesNotMatch(contents,/DEMO-|Harbour/);
 for(const [p,proof] of [[b,"BUYER-1"],[s,"FINANCE-1"]]){
   await p.bringToFront();
   const section=p.locator(".statement-review");
   await section.locator("summary").first().click();
   const confirmation=section.locator("form:visible").first();
   await confirmation.locator("[name=reference]").fill(proof);
   await confirmation.getByRole("checkbox").check();
   await confirmation.getByRole("button",{name:"Confirm statement"}).click();
   await visible(section.getByText(/Evidence recorded/));
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1));
 }
 await visible(s.locator(".statement-review").getByText(/Both confirmed/));
 const pack=s.waitForEvent("download");
 await button(s,"Download evidence pack").click();
 let raw="";
 for await(const bytes of await (await pack).createReadStream())raw+=bytes;
 const log=JSON.parse(raw);
 assert.equal(JSON.parse(log.decisions).length,2);
 assert.equal(JSON.parse(log.statement).totals.outstanding,30000000);
 console.log("Bilateral statement matched and scoped evidence downloaded.");
 if(process.argv.includes("--controls")){
   await b.bringToFront();
   const billing=b.locator(".software");
   await billing.locator("summary").first().click();
   await billing.getByText("Explore a plan",{exact:true}).click();
   await billing.getByLabel(/Simulate a 14-day/).check();
   await billing.getByLabel(/I reviewed the simulated/).check();
   await button(b,"Confirm simulation").click();
   await billing.getByText("Manage current term",{exact:true}).click();
   await button(b,"End simulated trial").click();
   await visible(billing.getByText(/Your organisation is now on Free/));
   await s.bringToFront();
   await step(s,"Propose allocation reversal");
   await click(s,"Receipts");
   await visible(panel(s).getByText(/₦0 unallocated/));
   await b.bringToFront();
   const section=b.locator(".statement-review");
   const refreshed=b.waitForResponse(r=>r.url().endsWith("/access/reconciliation"));
   await button(b,"Refresh statements").click();
   assert.equal((await refreshed).status(),200);
   await visible(section.locator("fieldset:enabled"));
   await section.locator('details summary').filter({hasText:'DEMO-199'}).click();
   const proposal=section.getByText(/proposal REV-/);
   const value=(await proposal.innerText()).match(/REV-[A-F0-9]+/)[0];
   const approval=section.locator('article > details[open] form');
   await field(approval,"action").selectOption("approve");
   await field(approval,"target").fill(value);
   await field(approval,"reference").fill("BUYER-R1");
   await approval.getByRole("checkbox").check();
   await approval.getByRole("button",{name:"Accept adjustment"}).click();
   await visible(section.getByText(/Evidence recorded/));
   await desk(s);
   await visible(panel(s).getByText(/₦600,000 unallocated/));
   console.log("Free participation retained statement rights. Only the buyer approval released the allocation.");
 }
 assert.deepEqual(errors,[]);
 console.log("Passed. Confirmed original, receipt, allocation, dispute, bilateral credit note, operations scorecard and redacted CSV.");
}finally{await browser.close()}
