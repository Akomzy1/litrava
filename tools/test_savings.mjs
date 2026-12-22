import {chromium, expect} from "@playwright/test";
import assert from "node:assert/strict";
import {mkdir} from "node:fs/promises";
const folder=".local/pricing-review";
await mkdir(folder,{recursive:true});
const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL||"chrome"});
const base="http://127.0.0.1:4500/";
try{
 for(const [width,height] of [[390,844],[1440,900],[320,568],[360,640],[568,320],[820,1180],[1280,800]]){
  const p=await browser.newPage({viewport:{width,height},reducedMotion:"reduce"});
  p.setDefaultTimeout(60000);
  const errors=[];
  p.on("pageerror",e=>errors.push(e.message));
  p.on("request",r=>{if(!r.url().startsWith(base)||r.method()!=="GET"||r.url().includes("?"))errors.push(r.url());});
  await p.goto(base);
  await p.evaluate(()=>document.fonts.ready);
  const hero=p.locator(".caption.active");
  const shoot=async tag=>{if([390,1440].includes(width)||(width===820 && tag==='home'))await p.screenshot({path:folder+"/v21-"+width+"-"+tag+".png"})};
  await expect(hero.locator("p")).toHaveText("Compare delivered prices, verify deliveries and spot billing errors across your sites. Keep the suppliers you already trust or discover new suppliers through LitravaEnergies.");
  const bounds=await hero.evaluate(el=>{
    const box=s=>document.querySelector(s).getBoundingClientRect();
    const {top,bottom}=el.getBoundingClientRect();
    return top>=box("header").bottom && bottom<=box("footer").top &&
      document.documentElement.scrollWidth<=innerWidth;
  });
  assert.ok(bounds,"Hero clears navigation and chapter controls at "+width+"x"+height);
  await shoot("home");
  const trigger=hero.getByText("Estimate Savings");
  await trigger.focus();await p.keyboard.press("Enter");
  const at=id=>p.locator("#"+id);
  await expect(at("net")).toHaveText("₦70,000");
  await shoot("estimate");
  const requests=[];
  p.on("request",r=>requests.push(r.url()));
  for(const [field,value] of Object.entries({spend:"100000000",rate:"2",software:"250000",other:"0",setup:"0"}))await at(field).fill(value);
  for(const [field,value] of Object.entries({net:"₦1,750,000",gross:"₦2,000,000",year:"₦21,000,000",be:"0.25%"}))await expect(at(field)).toHaveText(value);
  await at("rate").fill("0");await expect(at("net")).toHaveText("−₦250,000");
  await at("rate").fill("0.25");await expect(at("net")).toHaveText("₦0");
  await at("spend").fill("0");await expect(at("be")).toContainText("N/A");
  await at("rate").fill("100.01");await expect(at("results")).toBeHidden();
  await at("reset").click();await at("rate").fill("100");
  await at("spend").fill("1000000000000");
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth && document.querySelector("dialog").scrollWidth<=document.querySelector("dialog").clientWidth));
  await at("clear").click();await expect(at("spend")).toHaveValue("");
  assert.deepEqual(requests,[]);
  assert.deepEqual(await p.evaluate(()=>[localStorage.length,sessionStorage.length,location.search]),[0,0,""]);
  await p.keyboard.press("Escape");
  await expect(trigger).toBeFocused();
  await hero.getByText("Explore Enterprise").click();
  await expect(at("content")).toContainText("Before payment");
  await expect(at("content")).toContainText("discover new suppliers through LitravaEnergies");
  await at("content").getByText("Estimate savings").click();
  await expect(at("net")).toHaveText("₦70,000");
  assert.deepEqual(errors,[]);
  console.log("PASS private estimator",width,height);
  await p.close();
 }
}finally{await browser.close()}
