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
  await check(p.locator(".finance")).toBeVisible();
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
 const desk=b.locator(".software");
 await desk.locator("summary").first().click();
 const review=button(desk,"Invoice reconciliation");
 await review.click();
 await check(desk.locator(".upgrade h3")).toBeFocused();
 await check(desk.getByRole("link",{name:"Compare Plans"})).toHaveAttribute("href","http://127.0.0.1:4500/#pricing");
 await button(desk,"Preview with Sample Data").click();
 await check(desk.locator(".upgrade")).toContainText("Fictional example");
 await bounds(b);
 await button(desk,"Continue Free").click();
 await check(review).toBeFocused();
 await b.setViewportSize({width:360,height:640});
 await desk.getByText("Explore a plan",{exact:true}).click();
 await desk.getByLabel(/Simulate a 14-day/).check();
 await desk.getByLabel(/I reviewed the simulated/).check();
 await bounds(b);
 await button(desk,"Confirm simulation").click();
 await check(desk.locator(".term")).toContainText("WAT");
 await check(desk.getByText("Manage current term",{exact:true})).toBeVisible();
 await review.click();
 await button(desk,"Save site review").click();
 await check(desk.getByText("Retained reviews")).toBeVisible();
 await desk.getByText("Manage current term",{exact:true}).click();
 await button(desk,"End simulated trial").click();
 await check(desk.locator(".term")).toContainText("Your organisation is now on Free");
 await review.click();
 await check(button(desk,"Save site review")).toHaveCount(0);
 await button(desk,"Continue Free").click();
 const [file] = await Promise.all([b.waitForEvent("download"),desk.getByRole("button",{name:/^Download /}).click()]);
 assert.equal(await file.failure(),null);
 await check(desk.locator(".snapshot")).toContainText("Verified corrections");
 await bounds(b);
 await b.close();
 console.log("PASS admin paywall, sample, trial, expiry, retained download and mobile layout");
 const seller=await open(7,390);
 await check(seller.locator(".software")).toHaveCount(0);
 await seller.close();
 assert.deepEqual(errors,[]);
 console.log("PASS supplier access stays outside buyer billing");
} finally {await browser.close()}
