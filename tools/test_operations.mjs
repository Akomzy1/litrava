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
  p.on("response",r=>{if(r.status()>=400&&r.status()!==401)console.log(new URL(r.url()).pathname,r.status());});
  p.setDefaultTimeout(60000);
  await p.goto("http://127.0.0.1:3000/workspace",{waitUntil:"domcontentloaded"});
  await p.getByLabel("Demo mobile number").fill(String(n).padStart(11,"0"));
  await button(p,"Request code").click();
  for(let i=0;i<2;i++){
    await button(p,"Open local inbox").click();
    const code=await p.getByLabel("Local code").innerText();
    await p.getByLabel("One-time code").fill(code);
    await button(p,"Verify code").click();
    if (!i) await check(p.getByRole("heading",{name:"Operations MFA"})).toBeVisible();
  }
  const desk=p.getByRole("region",{name:"Coverage operations"});
  await check(desk).toBeVisible();
  const field=desk.getByLabel("Service zone");
  await field.selectOption({label:"Lekki · "+(n===8?"Enabled":"Paused")});
  await check.poll(()=>p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBe(0);
  return p;
}
async function decide(p,label){
  const desk=p.getByRole("region",{name:"Coverage operations"});
  await desk.getByLabel("Evidence reference").fill("DEMO-TEST");
  await desk.getByLabel(/I reviewed this simulated/).check();
  await button(desk,label).focus();
  await p.keyboard.press("Enter");
}
try{
  const mobile=await open(8,360);
  const section=mobile.getByRole("region",{name:"Coverage operations"});
  await section.getByText("Pilot scorecard · Simulation").click();
  await check(section.getByText("Paid adoption")).toBeVisible();
  await section.getByText(/Review queue ·/).click();
  const issue=section.locator("summary").filter({hasText:"Expired credentials"}).first();
  await issue.click();
  const item=issue.locator("..");
  const record=item.getByRole("button",{name:"Record follow-up"});
  for(const step of ["claim","escalate","close","reopen"]){
    const chooser=item.getByLabel("Next action");
    await chooser.selectOption(step);
    await item.getByLabel("Review reference").fill("DEMO-TEST");
    await item.getByLabel("I checked this fictional record.").check();
    await record.click();
    await check(item.getByText(new RegExp(" · "+step+" · Reviewer"))).toBeVisible();
    await check.poll(()=>mobile.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBe(0);
  }
  await issue.click();
  await decide(mobile,"Suspend zone");
  await check(mobile.getByText("A different reviewer must activate this zone.")).toBeVisible();
  const desktop=await open(18,1440);
  await decide(desktop,"Activate zone");
  await check(button(desktop,"Suspend zone")).toBeVisible();
  const awaited=desktop.waitForEvent("download");
  await button(desktop,"Download zone audit").click();
  const file=await awaited;
  let contents="";
  for await (const chunk of await file.createReadStream()) contents+=chunk;
  const events=JSON.parse(contents).events;
  assert.deepEqual(JSON.parse(contents).follow_up,[]);
  await mobile.bringToFront();
  const full=mobile.waitForEvent("download");
  await button(mobile,"Download zone audit").click();
  let scoped="";
  for await(const part of await (await full).createReadStream()) scoped+=part;
  assert.ok(JSON.parse(scoped).follow_up.some(t=>t.history.length===4));
  await desktop.bringToFront();
  assert.deepEqual(events.map(x=>x.action),["suspend","activate"]);
  assert.notEqual(events[0].member,events[1].member);
  assert.equal(events[1].previous,events[0].seal);
  await button(desktop,"Create a zone").click();
  await desktop.getByLabel("Fictional area name").fill("Demo South");
  for (const [name,value] of Object.entries({West:3.46,South:6.445,East:3.47,North:6.45})){
    await desktop.getByLabel(name,{exact:true}).fill(String(value));
  }
  await decide(desktop,"Save paused zone");
  await check(desktop.getByRole("option",{name:"Demo South · Paused"})).toHaveCount(1);
  assert.deepEqual(errors,[]);
  console.log("PASS case ownership, escalation, closure, reopening, restricted export, MFA, 360 and 1440 px, keyboard, two reviewers, pause, activation, signed export and paused zone creation");
} finally { await browser.close(); }
