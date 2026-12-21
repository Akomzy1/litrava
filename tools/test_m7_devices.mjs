// Run only against the rollback API and a built Next workspace.
import { chromium, webkit, devices, expect } from "@playwright/test";
import assert from "node:assert/strict";
import { rehearsalTLS } from "./m7_tls.mjs";

const health=await fetch("http://127.0.0.1:8000/api/v1/health");
assert.equal(health.headers.get("x-local-rehearsal"),"rollback");
const apple=process.argv.includes("--webkit");
const https=await rehearsalTLS();
const check=expect.configure({timeout:35000});
const errors=[];
const launch=apple?webkit:chromium;
const browser=await launch.launch(apple?{executablePath:process.env.WEBKIT_PATH}:{channel:process.env.PLAYWRIGHT_CHANNEL||"chrome",
  args:["--allow-insecure-localhost","--ignore-certificate-errors-spki-list="+https.pin]}).catch(err=>{https.close();throw err;});
console.log(apple?"WebKit, iPhone layout":"Chrome, Android layout",browser.version());
const button=(p,name)=>p.getByRole("button",{name,exact:true});
const label=(p,name)=>p.getByLabel(name);
const draft=p=>p.locator("summary").filter({hasText:"Diesel draft"});
const entry=https.url+"/workspace";
const setup=async(installed=false)=>{
  const context=await browser.newContext({...devices[apple?"iPhone 13":"Pixel 5"],
    ignoreHTTPSErrors:true, reducedMotion:"reduce"});
  if(installed)await context.addInitScript(()=>{
    const actual=window.matchMedia.bind(window);
    window.matchMedia=s=>s==="(display-mode: standalone)"?actual("(min-width: 1px)"):actual(s);
    Object.defineProperty(navigator,"standalone",{value:true,configurable:true});
  });
  const p=await context.newPage();p.setDefaultTimeout(60000);
  p.on("pageerror",e=>{console.log("Page error",e.message,e.stack?.slice(0,240));errors.push(e.message);});
  p.on("request",r=>{if(!r.url().startsWith(https.url+"/")&&!r.url().startsWith("data:"))errors.push("Unexpected host");});
  p.on("requestfailed",r=>console.log("failed",new URL(r.url()).pathname,r.failure()?.errorText));
  p.on("response",r=>{if(r.status()>=400)console.log("response",new URL(r.url()).pathname,r.status());});
  p.on("console",m=>{if(m.type()==="error")console.log(m.text().slice(0,160));});
  await p.route("**/*",r=>r.request().url().startsWith(https.url+"/") ? r.continue() : r.abort());
  await p.bringToFront();
  await p.goto(entry,{waitUntil:"domcontentloaded"});
  await p.bringToFront();
  await check(label(p,"Demo mobile number")).toBeVisible();
  return p;
};
async function login(p,n){
  await label(p,"Demo mobile number").fill(String(n).padStart(11,"0"));
  await button(p,"Request code").click();
  await button(p,"Open local inbox").click();
  await check(label(p,"Local code")).toHaveText(/^\d{6}$/);
  await label(p,"One-time code").fill(await label(p,"Local code").innerText());
  await button(p,"Verify code").click();
  await check(button(p,"Sign out")).toBeVisible();
}
async function save(p,litres){
  await draft(p).focus();
  await p.keyboard.press("Enter");
  await label(p,"Allow this tab").check();
  await label(p,"Draft litres").fill(litres);
  const time=new Date(Date.now()+2*86400000).toISOString().slice(0,10)+"T15:00";
  await label(p,"Preferred delivery time").fill(time);
  await button(p,"Save draft").click();
  await check(p.getByText(/Saved in this tab/)).toBeVisible();
}
async function noDraft(p){
  await check.poll(()=>p.evaluate(()=>sessionStorage.getItem("litrava-draft"))).toBeNull();
}
try{
  const p=await setup();
  const manifest=await p.evaluate(async()=>{
    if(!isSecureContext || location.protocol!=="https:")throw Error("Not a secure context");
    return (await fetch(document.querySelector('link[rel=manifest]').href)).json();
  });
  assert.deepEqual([manifest.id,manifest.start_url,manifest.name,manifest.short_name,manifest.display,manifest.scope],
    ["/workspace","/workspace","LitravaEnergies","LitravaEnergies","standalone","/"]);
  assert.equal(manifest.icons.length,4);
  await check(button(p,"Dismiss install guidance")).toHaveCount(0);
  if(!apple){
    // The temporary certificate is not a system trust root. Keep this distinct
    // from the mandatory installed-worker test on the normal loopback origin.
    await p.waitForFunction(()=>!!navigator.serviceWorker.controller ||
      document.body.innerText.includes("Offline start unavailable."),null,{timeout:20000});
    console.log(await p.evaluate(()=>navigator.serviceWorker.controller ?
      "HTTPS worker ready" : "HTTPS worker unavailable under test certificate, warning visible"));
    await p.context().setOffline(true);
    await check(p.getByRole("heading",{name:"Offline"})).toBeVisible();
    await p.context().setOffline(false);
    await check(label(p,"Demo mobile number")).toBeVisible();
  }
  console.log("PASS HTTPS manifest");
  await login(p,1);
  await save(p,"647");
  if(apple){
    await check(p.getByText(/Safari, choose Share/)).toBeVisible();
    await button(p,"Dismiss install guidance").click();
    await button(p,"Installation options").click();
    await check(button(p,"Dismiss install guidance")).toBeFocused();
    await button(p,"Dismiss install guidance").click();
  } else {
    await p.evaluate(()=>{
      const install=new Event("beforeinstallprompt",{cancelable:true});
      install.prompt=async()=>{window.attempted=true;return {outcome:"dismissed"};};
      window.dispatchEvent(install);
    });
    await button(p,"Install LitravaEnergies").focus();
    await p.keyboard.press("Enter");
    await check.poll(()=>p.evaluate(()=>window.attempted)).toBe(true);
  }
  await check(p.locator("main h1")).toBeFocused();
  await check(label(p,"Draft litres")).toHaveValue("647");
  await check(button(p,"Sign out")).toBeVisible();
  await draft(p).focus();
  await p.keyboard.press("Tab");
  await check(label(p,"Allow this tab")).toBeFocused();
  await p.keyboard.press("Tab");
  await check(label(p,"Draft litres")).toBeFocused();
  assert.ok(await label(p,"Draft litres").evaluate(el=>parseFloat(getComputedStyle(el).outlineWidth)>=2));
  const area=p.getByRole("region",{name:"Connection and alerts"});
  const tree=await area.ariaSnapshot();
  for(const name of ["Allow this tab","Draft litres","Preferred delivery time","Discard draft","Review online"])assert.ok(tree.includes(name),name);
  await label(p,"Draft litres").fill("0");
  await button(p,"Save draft").click();
  await check(area.getByRole("status").filter({hasText:"whole litres"})).toBeVisible();
  await button(p,"Discard draft").click();
  await noDraft(p);
  await p.getByText("Alert preferences · simulation").click();
  await label(p,"Fallback channel").selectOption("SMS");
  await button(p,"Enable alerts").click();
  await button(p,"Allow simulated push").click();
  await button(p,"Test push failure").click();
  await check(p.getByText("Booking update · SMS · simulated once")).toBeVisible();
  await button(p,"Test critical update").click();
  await button(p,"Test critical update").click();
  await check(p.getByText("Booking update · SMS and Push · simulated once")).toBeVisible();
  await button(p,"Turn off alerts").click();
  const sizing=await area.evaluate(el=>[...el.querySelectorAll("button,summary,select,.draft-consent")]
    .filter(e=>e.getClientRects().length).map(e=>Math.round(e.getBoundingClientRect().height)));
  assert.ok(sizing.length>=5 && Math.min(...sizing)>=44,JSON.stringify(sizing));
  await p.evaluate(()=>{document.documentElement.style.fontSize="200%";});
  await check.poll(()=>p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBe(0);
  await p.evaluate(()=>{document.documentElement.style.fontSize="";});
  console.log("PASS HTTPS launch, keyboard, accessibility tree, 44px controls, 200% text, opt-out, SMS and installation guidance");
  await button(p,"Sign out").click();
  await check(label(p,"Demo mobile number")).toBeVisible();
  await p.context().close();
  const installed=await setup(true);
  await login(installed,2);
  await save(installed,"643");
  if(!apple)await installed.evaluate(()=>window.dispatchEvent(new Event("beforeinstallprompt",{cancelable:true})));
  await check(button(installed,"Dismiss install guidance")).toHaveCount(0);
  const admin=await setup();
  await login(admin,1);
  const staff=admin.locator("details").filter({has:admin.locator("p").filter({hasText:"00000000002"})}).last();
  await staff.locator("summary").first().click();
  if(!apple)await installed.context().setOffline(true);
  else await installed.evaluate(()=>window.dispatchEvent(new Event("offline")));
  await check(installed.getByText("Offline · Draft only")).toBeVisible();
  await button(staff,"Remove access").click();
  await check(admin.getByText(/Access removed. Existing sessions have ended/)).toBeVisible();
  await installed.bringToFront();
  if(!apple)await installed.context().setOffline(false);
  else await installed.evaluate(()=>window.dispatchEvent(new Event("online")));
  await check(label(installed,"Demo mobile number")).toBeVisible();
  await noDraft(installed);
  await check(draft(installed)).toHaveCount(0);
  await installed.reload();
  await check(label(installed,"Demo mobile number")).toBeVisible();
  assert.deepEqual(errors,[]);
  console.log("PASS simulated standalone, offline revocation, reconnect purge and unauthorised relaunch");
} finally {await browser.close();https.close();}
