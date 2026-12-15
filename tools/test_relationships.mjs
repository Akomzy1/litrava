// Run only with the rollback server in apps/api/tests/browser_server.py.
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { chromium } from "@playwright/test";

const health = await fetch("http://127.0.0.1:8000/api/v1/health");
assert.equal(health.headers.get("x-local-rehearsal"),"rollback","Start the isolated browser server first.");
const out=".local/qa/m2";
await mkdir(out,{recursive:true});
const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL||undefined});
const root="http://127.0.0.1:3000/workspace";
const b=await browser.newPage({viewport:{width:1440,height:920}});
const s=await browser.newPage({viewport:{width:360,height:800},hasTouch:true});
const button=(page,name)=>page.getByRole("button",{name,exact:true});
const summary=(page,name)=>page.locator(".trading summary:visible").filter({hasText:name}).first();
const visible=async locator=>locator.waitFor({state:"visible",timeout:30000});
async function refresh(page){
  await page.bringToFront();
  await page.reload();
  await visible(page.locator(".trading"));
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
}
async function login(page,n){
  await page.bringToFront();
  page.setDefaultTimeout(90000);
  await page.goto(root);
  await page.getByLabel("Demo mobile number").fill(String(n).padStart(11,"0"));
  await button(page,"Request code").click();
  await button(page,"Open local inbox").click();
  await page.getByLabel("One-time code").fill(await page.getByLabel("Local code").innerText());
  await button(page,"Verify code").click();
  await visible(page.locator(".trading"));
}
async function sign(page,n){
  const title=summary(page,"Version "+n);
  await title.click();
  await page.getByLabel(/I reviewed this exact version/).check();
  await button(page,"Sign version "+n+" in simulation").click();
  await visible(page.locator(".notice").filter({hasText:"Signature recorded"}));
}
async function save(page,n){
  await summary(page,n===1?"Add an agreement":"Propose a new version").click();
  if(n===1)await page.getByLabel("Exclusive at this site").check();
  else{
    await page.locator('select[name="payment"]').selectOption("net30");
    await page.getByLabel("Exclusive at this site").uncheck();
  }
  await button(page,"Review terms").click();
  await button(page,"Save version").click();
  await visible(summary(page,"Version "+n+" · draft"));
}
async function capture(page,name){
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.evaluate(()=>window.scrollTo(0,0));
  await page.screenshot({path:out+"/"+name+".png",fullPage:true});
}
try{
  await login(s,5);
  await summary(s,"Record a private").click();
  await s.getByLabel("Fictional reference").fill("DEMO-101");
  await s.getByLabel("Balance in").fill("80000");
  await s.getByLabel("Original due date").fill("2027-01-31");
  await button(s,"Save privately").click();
  await visible(summary(s,"Unshared invoices"));
  await login(b,1);
  await summary(b,"Invite my supplier").click();
  for(const site of await b.locator('.invite input[name="sites"]').all())await site.uncheck();
  await b.locator('.invite label').filter({hasText:"Lekki"}).getByRole("checkbox").check();
  await button(b,"Review invitation").click();
  await b.getByLabel(/I represent the sender/).check();
  await button(b,"Confirm local invitation").click();
  await visible(button(b,"Revoke"));
  assert.equal(await b.getByText(/DEMO-101/).count(),0);
  console.log("Private invitation issued without invoice disclosure.");
  await refresh(s);
  await s.getByLabel(/I represent Palm/).check();
  await button(s,"Accept invitation").click();
  await summary(s,"Share selected invoices").click();
  await s.getByLabel(/DEMO-101/).check();
  await button(s,"Share 1 with Lagoon House Demo").click();
  await visible(summary(s,"Awaiting buyer review"));
  await refresh(b);
  await summary(b,"Awaiting buyer review").click();
  await button(b,"Dispute this item").click();
  await visible(summary(b,"DEMO-101 · disputed"));
  console.log("Consent, selective sharing and dispute passed.");
  await save(b,1);
  await sign(b,1);
  await visible(summary(b,"pending · 1/2"));
  await refresh(s);
  await sign(s,1);
  await visible(summary(s,"active · 2/2"));
  await capture(s,"supplier");
  await refresh(b);
  await summary(b,"Check commercial terms").click();
  await b.getByLabel("Purchasing mode").selectOption("marketplace");
  await button(b,"Check prepaid scenario").click();
  await visible(b.locator(".notice").filter({hasText:"Exclusivity prevents"}));
  console.log("Mutual signing and exclusive-site marketplace denial passed.");
  await save(b,2);
  await sign(b,2);
  await visible(summary(b,"Version 1 · active"));
  await refresh(s);
  await sign(s,2);
  await visible(summary(s,"Version 2 · records only"));
  await refresh(b);
  await summary(b,"Check commercial terms").click();
  await button(b,"Check prepaid scenario").click();
  await visible(b.locator(".notice").filter({hasText:"Net 30 requires credit"}));
  await summary(b,"Version 2").click();
  await capture(b,"terms");
  const download=b.waitForEvent("download");
  await button(b,"Export fictional agreement history").click();
  assert.equal((await download).suggestedFilename(),"fictional-agreements.json");
  await visible(b.locator(".notice").filter({hasText:"Fictional history exported."}));
  await refresh(b);
  await summary(b,"Disconnect relationship").click();
  await button(b,"Confirm disconnect").click();
  await visible(b.getByText(/Disconnected · Records only/));
  assert.equal(await summary(b,"Check commercial terms").count(),0);
  await visible(summary(b,"DEMO-101 · disputed"));
  console.log("Amendment, Net 30 denial, scoped download and retained records passed.");
  await capture(b,"records");
}catch(error){
  for(const [name,page] of [["buyer",b],["seller",s]]){
    console.log(name,await page.locator(".notice").innerText().catch(()=>"No notice"));
    await page.screenshot({path:out+"/"+name+"-state.png"}).catch(()=>{});
  }
  throw error;
}finally{await browser.close();}
