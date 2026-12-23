// Requires an isolated rollback server. Never edit the developer's simulation.
import { chromium, expect } from "@playwright/test";
import assert from "node:assert/strict";

const api = await fetch("http://127.0.0.1:8000/api/v1/health");
assert.equal(api.headers.get("x-local-rehearsal"), "rollback");
const browser = await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL || undefined});
const check = expect.configure({timeout:45000});
const errors=[];
const button=(p,name)=>p.getByRole("button",{name,exact:true});


async function open(n,width){
  const p=await browser.newPage({viewport:{width,height:800},hasTouch:width<500});
  p.on("pageerror",e=>errors.push(e.message));
  p.setDefaultTimeout(90000);
  await p.goto("http://127.0.0.1:3000/workspace",{waitUntil:"domcontentloaded"});
  await p.getByLabel("Demo mobile number").fill(String(n).padStart(11,"0"));
  await button(p,"Request code").click();
  await button(p,"Open local inbox").click();
  await p.getByLabel("One-time code").fill(await p.getByLabel("Local code").innerText());
  await button(p,"Verify code").click();
  if(n===8){
    await check(p.getByRole("heading",{name:"Operations MFA"})).toBeVisible();
    await button(p,"Open local inbox").click();
    await p.getByLabel("One-time code").fill(await p.getByLabel("Local code").innerText());
    await button(p,"Verify code").click();
  }
  await check(p.locator(n===16?".portfolio":".finance")).toBeVisible();
  return p;
}

async function bounds(p){
  await check.poll(()=>p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBe(0);
}
try {
 const b=await open(13,1440);
 if(!await b.locator(".selected h2").filter({hasText:"Harbour Hotel"}).count()){
    await b.getByRole("button",{name:/Harbour Hotel/}).click();
    await check(b.locator(".selected h2").filter({hasText:"Harbour Hotel"})).toBeVisible();
 }

 // Use existing authenticated API controls only to prepare the fictional team.
 const setup=await b.evaluate(async()=>{
   async function send(path,data,version=0){
    const response=await fetch("/api/v1/access/"+path,{method:data?"POST":"GET",body:data?JSON.stringify(data):undefined,
     headers:{"Content-Type":"application/json","X-Litrava":"workspace","Idempotency-Key":crypto.randomUUID(),"If-Match":String(version)}});
    if(!response.ok)throw Error(path+" "+response.status);
    return response.json()
   }
   const me=await send("me"),user=me.team.find(x=>x.mobile==="00000000017");
   const term=await send("subscriptions");
   const date=new Date(term.now);
   const month=new Intl.DateTimeFormat("sv-SE",{year:"numeric",month:"2-digit",timeZone:"Africa/Lagos"}).format(date);
   await send("members/"+user.id+"/access",{role:"approver",site_ids:[me.site_id]},user.version);
   await send("subscriptions/simulate",{action:"trial",plan:"enterprise",starts:term.next_start,confirmed:true},term.version);
   const active=await send("subscriptions");
   await send("subscriptions/enable",{member:user.id,site:me.site_id,month,confirmed:true},active.plan_version);
   const recipient=me.team.find(x=>x.mobile==="00000000016");
   await send("subscriptions/enable",{member:recipient.id,site:me.site_id,month,confirmed:true},(await send("subscriptions")).plan_version);
   return month;
 });
 console.log("Rehearsal controls ready",setup);
 const r=await open(17,360);

 // Reuse the authorised enterprise seats. No real fuel or payment data.
 const controls=p=>p.locator(".usage");
 async function usageDesk(p) {
   await p.bringToFront();
   const section=controls(p);
   if(!await section.getByLabel("Operating month").isVisible())await section.locator("summary").first().click();
   await button(section,"Review operations").click();
   await check(section.locator(".term")).toBeVisible();
   return section;
 }
 async function metricLayout(section) {
   const metrics=section.locator("article dl").first();
   await check(metrics).toBeVisible();
   assert.ok(await metrics.evaluate(dl=>[...dl.querySelectorAll("dt")].every(label=>
     label.getBoundingClientRect().bottom < label.nextElementSibling.getBoundingClientRect().top
   )), "Each metric value clears its label");
 }
 const observations=await usageDesk(b);
 await button(observations,"Tank & generator").click();
 await button(observations,"Load fictional example").click();
 await check(button(observations,"Record evidence")).toBeDisabled();
 await observations.getByLabel("I reviewed this fictional entry").check();
 await button(observations,"Record evidence").click();
 await check(observations.getByRole("status")).toContainText("Recorded");
 await check(observations.locator("dt").filter({hasText:"Stock variance"}).locator("..").locator("dd")).toHaveText("20");
 await check(observations).toContainText("Maintenance due");
 await check(button(observations,"resolve · DIP-01")).toHaveCount(0);
 await bounds(b);
 await metricLayout(observations);
 await check(observations.locator(".term")).toContainText("1 record ·");
 await observations.locator(".term").evaluate(el=>el.scrollIntoView({block:"start",behavior:"instant"}));
 await b.screenshot({path:".local/qa/ent2-desktop.png"});
 await button(observations,"Existing card").click();
 await button(observations,"Load fictional example").click();
 await observations.getByLabel("Independent evidence code").fill("");
 await observations.getByLabel("I reviewed this fictional entry").check();
 await button(observations,"Record evidence").click();
 await check(observations).toContainText("Check the receipt");
 await check(observations.locator("dt").filter({hasText:"Fuel cost / km"}).locator("..").locator("dd")).toHaveText("Unknown");
 const reviews=await usageDesk(r);
 await check(reviews.locator(".term")).toContainText("2 open reviews");
 await check(reviews.getByRole("button",{name:"resolve · DIP-01"})).toBeVisible();
 await reviews.locator(".term").evaluate(el=>el.scrollIntoView({block:"start",behavior:"instant"}));
 await bounds(r);
 await metricLayout(reviews);
 await r.screenshot({path:".local/qa/ent2-mobile.png"});
 await button(reviews,"resolve · DIP-01").click();
 await reviews.getByLabel("Evidence reference").fill("CHECK-01");
 await reviews.getByLabel("Review owner code").fill("FIN-01");
 await reviews.getByLabel("I reviewed this fictional entry").check();
 await button(reviews,"Record decision").click();
 await check(reviews.locator(".term")).toContainText("1 open review");
 await check(button(reviews,"appeal · DIP-01")).toBeVisible();
 await button(reviews,"Open board pack").click();
 await check(reviews).toContainText("Selected month");
 await check(reviews).not.toContainText("Laundry tank");
 await bounds(r);
 await b.bringToFront();
 await button(observations,"Open board pack").click();
 await check(observations).toContainText("Laundry tank");
 await check(observations).toContainText("Previous month");
 await bounds(b);
 console.log("PASS operating evidence, independent decisions, suppressed ratios and scoped board pack");

 const sheet=p=>p.locator(".monthly");
 async function refresh(p,phase){
   await p.bringToFront();
   const area=sheet(p);
   if(!await area.getByLabel("Statement period").isVisible())await area.locator("summary").first().click();
   await button(area,"Review month").click();
   await check(area.locator(".term")).toContainText("· "+phase+" ·");
   await bounds(p);
 }
 async function confirm(p,option,next,costs=false){
   const area=sheet(p);
   await button(area,option).click();
   if(costs){
    await area.getByLabel("All attributable costs").check();
    for(const [name,value] of [["Software cost","20000000"],["Setup allocation","0"],["Operating cost","5000000"]]){
     await area.getByLabel(name).fill(value);
    }
   }
   await area.getByLabel("Evidence or reason").fill("DOC-01");
   await area.getByLabel("I reviewed this version").check();
   await button(area,"Confirm decision").click();
   await check(area.getByRole("status")).toHaveText("Recorded in the private simulation.");
   await check(area.locator(".term")).toContainText("· "+next+" ·");
   await bounds(p);
 }
 await refresh(b,"new");
 await confirm(b,"Propose site budget","budget");
 await check(button(sheet(b),"Approve site budget")).toHaveCount(0);
 await refresh(r,"budget");
 await confirm(r,"Approve site budget","open");
 await refresh(b,"open");
 await sheet(b).locator("input[type=file]").setInputFiles("apps/web/public/diesel-history.xlsx");
 await check(button(sheet(b),"Import reviewed rows")).toBeVisible();
 await confirm(b,"Import reviewed rows","open");
 await confirm(b,"Prepare statement","review",true);
 await refresh(r,"review");
 await confirm(r,"Sign monthly close","closed");
 await check(sheet(r).locator(".term")).toContainText("10,000.00");
 const [download]=await Promise.all([r.waitForEvent("download"),button(sheet(r),"Download signed history").click()]);
 let body="";
 for await(const bytes of await download.createReadStream())body+=bytes;
 assert.equal(JSON.parse(body)[0].totals.net,-1000000);
 console.log("Signed workbook verified");
 const desk=p=>p.locator(".portfolio");
 for(const p of [r,b]){
   await p.bringToFront();
   await desk(p).locator("summary").first().click();
   await button(desk(p),"Review sites").click();
   await check(desk(p).locator(".term")).toContainText("240,000.00");
   await check(desk(p).locator(".term")).toContainText(p===b?"Partial":"All visible sites signed");
   await bounds(p);
 }
 const admin=desk(b);
 await button(admin,"Bulk invitations").click();
 await button(admin,"Review invitation desk").click();
 await button(admin,"Try 200 examples").click();
 await button(admin,"Check recipients").click();
 await check(admin).toContainText("Eligible 180");
 await check(admin).toContainText("Suppressed 4");
 await button(admin,"Select all eligible").click();
 await check(button(admin,"Queue 180 invitations")).toBeDisabled();
 await admin.getByLabel("I reviewed the message").check();
 await button(admin,"Queue 180 invitations").click();
 await check(admin.getByRole("status")).toContainText("180 invitations. No messages sent.");
 await admin.locator("summary").filter({hasText:"Last batch"}).click();
 await check(admin).toContainText("Queued locally 180");
 await bounds(b);
 console.log("Site summary + bulk invitation screening verified");
 await button(admin,"Auditor access").click();
 await button(admin,"Review access").click();
 await admin.getByLabel("Signed document").selectOption("PALM/INV-88");
 await admin.getByLabel("Site reviewer").selectOption({index:1});
 await check(button(admin,"Grant read-only access")).toBeDisabled();
 await admin.getByLabel("I authorise this reviewer").check();
 await button(admin,"Grant read-only access").click();
 const revoke=admin.getByRole("button",{name:/^Revoke PALM/});
 await check(revoke).toBeVisible();
 const v=await open(16,320);
 await v.bringToFront();
 if(!await v.locator(".selected h2").filter({hasText:"Harbour Hotel"}).count()){
   await v.getByRole("button",{name:/Harbour Hotel/}).click();
   await check(v.locator(".selected h2").filter({hasText:"Harbour Hotel"})).toBeVisible();
 }
 const audit=desk(v);
 await audit.locator("summary").first().click();
 await button(audit,"Check shared documents").click();
 await button(audit,"Read PALM/INV-88").click();
 await check(audit.locator(".upgrade")).toContainText("960,000.00");
 await check(audit.locator(".upgrade")).toContainText("1,200,000.00");
 await check(audit.locator("a,form")).toHaveCount(0);
 await check(v.locator(".monthly")).toHaveCount(0);
 await bounds(v);
 await b.bringToFront();
 await revoke.click();
 await check(admin.getByRole("status")).toContainText("Access revoked");
 await v.bringToFront();
 await check(audit.locator(".upgrade")).toHaveCount(0);
 await button(audit,"Check shared documents").click();
 await check(audit).toContainText("No documents shared.");
 await bounds(v);
 console.log("PASS named 320px read-only session and revocation");

// Use authenticated controls for budget setup, then exercise real UI choices.
async function call(p,path,body,version=0){
 return p.evaluate(async ([path,body,version])=>{
   const res=await fetch("/api/v1/access/"+path,{method:body?"POST":"GET",body:body?JSON.stringify(body):undefined,
     headers:{"X-Litrava":"workspace","Content-Type":"application/json","If-Match":String(version),"Idempotency-Key":crypto.randomUUID()}});
   if(!res.ok)throw Error(path+" "+res.status);
   return res.json()
 },[path,body,version])
}
await b.bringToFront();
const me=await call(b,"me");
const sites=[me.site_id,me.sites.find(s=>s.name==="Laundry tank").id];
const reviewer=me.team.find(m=>m.mobile.endsWith("17"));
await call(b,"members/"+reviewer.id+"/access",{role:"approver",site_ids:sites},reviewer.version);
await r.close();
await v.close();
const second=await open(17,390);
const url="enterprise/2026-10";
for(const site of sites){
 for(const p of [b,second]){
    const current=await call(p,"me");
    if(current.site_id!==site)await call(p,"sites/"+site+"/select",{},current.version);
 }
 const term=(await call(b,"subscriptions")).plan_version;
 const base={confirmed:true,reference:"TEST-42",term};
 await call(b,url,{...base,action:"prepare",budget:120000000});
 await call(second,url,{...base,action:"approve",digest:(await call(second,url)).digest},1);
}
await b.bringToFront();
await b.reload({waitUntil:"domcontentloaded"});
await admin.locator("summary").first().click();
await button(admin,"Shared costs & deliveries").click();
await admin.getByLabel("Reporting month").fill("2026-10");
await button(admin,"Load open sites").click();
await button(admin,"Try two fictional drops").click();
await button(admin,"Preview allocation").click();
await check(admin.locator(".upgrade")).toContainText("120,000.00");
await check(button(admin,"Record allocation")).toBeDisabled();
await bounds(b);
await b.setViewportSize({width:360,height:800});
await bounds(b);
await admin.getByLabel("I checked the site amounts").check();
await button(admin,"Record allocation").click();
await check(admin.getByRole("status")).toContainText("Allocation recorded.");
await bounds(b);
await second.bringToFront();
await sheet(second).locator("summary").first().click();
await sheet(second).getByLabel("Statement period").fill("2026-10");
await button(sheet(second),"Review month").click();
await check(sheet(second)).toContainText("Shared costs locked");
await check(sheet(second)).toContainText("120,000.00");
await bounds(second);
await second.close();
await b.close();
const ops=await open(8,360);
const report=ops.locator(".portfolio");
await report.locator("summary").first().click();
await report.getByLabel("Enterprise (kobo)",{exact:true}).fill("10000000");
await button(report,"Review subscriptions").click();
await check(report.locator(".term")).toContainText("0.00 booked MRR");
await check(report).toContainText("1 trials or pilots");
await bounds(ops);
await ops.setViewportSize({width:1440,height:900});
await bounds(ops);
console.log("PASS multi-site allocation, shared costs, recipient totals, MFA-only simulated reporting and viewport bounds");

 assert.deepEqual(errors,[]);
 console.log("PASS signed private close and evidence, four accounts, 1440, 390, 360 and 320, budget, import, cost, decision and viewport bounds");
}finally{await browser.close()}
