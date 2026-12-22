// Exercise only the local first-party assets. No inactive service may submit data.
import {chromium,expect} from "@playwright/test";
import assert from "node:assert/strict";
import {mkdir,readFile} from "node:fs/promises";
const out=".local/pricing-review",base="http://127.0.0.1:4500/";
await mkdir(out,{recursive:true});
const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL||"chrome"});
const privatePrice=/(?:₦|NGN)\s*(?:75,?000|250,?000|750,?000)\b|interviewKobo|interviewFloorKobo/;
for(const file of ["index.html","demo.js","services.js","LitravaEnergies_Preview.html"]){
 assert.doesNotMatch(await readFile("website/"+file,"utf8"),privatePrice);
}
try{
 for(const [width,height] of [[1440,900],[390,844],[320,568],[360,640],[568,320],[820,1180],[1051,560],[1161,720],[1280,800]]){
  const mobile=width<=1050||height<=550;
  const p=await browser.newPage({viewport:{width,height},hasTouch:mobile,reducedMotion:"reduce"});
  p.setDefaultTimeout(60000);
  const errors=[];
  p.on("pageerror",e=>errors.push(e.message));
  p.on("response",r=>{if(r.status()>=400)errors.push(r.url())});
  await p.route("**/*",r=>{
   if(r.request().method()==="GET"&&r.request().url().startsWith(base))return r.continue();
   errors.push(r.request().url());return r.abort();
  });
  await p.goto(base);
  await p.evaluate(()=>document.fonts.ready);
  const panel=p.locator("#panel");
  if(mobile)await p.locator("#menu").tap();
  const trigger=p.locator(mobile?".mobile-price":"nav [data-dialog=pricing]");
  await trigger.focus();await p.keyboard.press("Enter");
  await expect(panel).toHaveAttribute("data-view","pricing");
  await expect(p.locator("#panel-title")).toBeFocused();
  await expect(panel.locator(".plan h3")).toHaveText(["Free","Business","Enterprise","Enterprise Plus"]);
  await expect(panel.locator(".plan strong")).toHaveText(["₦0","Request pricing","Request pricing","Custom pricing"]);
  await expect(panel.locator(".plan-state small")).toHaveCount(4);
  await expect(panel.locator("form,input,.plan a,.plan button")).toHaveCount(0);
  await expect(panel.locator("tbody tr")).toHaveCount(10);
  assert.doesNotMatch(await panel.innerText(),privatePrice);
  const bad=await p.evaluate(()=>[...document.querySelectorAll("header,footer,#panel,.pricing,table,.plan,td,th")].filter(n=>n.clientWidth&&n.scrollWidth>n.clientWidth+2).map(n=>n.tagName+"."+n.className));
  assert.deepEqual(bad,[],"overflow "+width+" "+bad);
  if([1440,390,820].includes(width))await p.screenshot({path:out+"/"+width+".png",timeout:90000});
  await p.locator("#compare-plans").click();
  await expect(p.locator("#compare-heading")).toBeFocused();
  await panel.getByText("Calculate Your Potential Savings").click();
  await expect(p.locator("#spend")).toBeVisible();
  await p.keyboard.press("Escape");
  await expect(p.locator(mobile?"#menu":"nav [data-dialog=pricing]")).toBeFocused();
  await p.locator(".price-foot").click();await expect(panel).toHaveAttribute("data-view","pricing");
  await panel.getByText("Continue Free").click();await expect(panel).toHaveAttribute("data-view","start");
  await p.keyboard.press("Escape");
  await expect(panel).not.toHaveAttribute("data-view","start");
  await expect(p).toHaveURL(base);
  await p.goto(base+"#pricing");
  await expect(panel).toHaveAttribute("data-view","pricing");
  assert.deepEqual(errors,[]);
  await p.close();console.log("PASS pricing",width,height);
 }
}finally{await browser.close()}
