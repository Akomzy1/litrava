// T01 counts authenticated screen loads from the existing workspace, never cached API data.
// Run via test_procurement.mjs --m7-network against the isolated rollback database.
import assert from "node:assert/strict";

export async function measureScreen(page, comparison) {
  const original = page.viewportSize();
  const network = await page.context().newCDPSession(page);
  const title = comparison ? "quote comparison" : "request editor";
  const samples = [];
  let gets = 0;
  function count(response) {
    if (response.ok() && response.url().endsWith("/access/procurement")) gets++;
  }
  try {
    await page.setViewportSize({width:360,height:800});
    await network.send("Network.enable");
    await network.send("Network.emulateNetworkConditions",{
      offline:false, latency:150, downloadThroughput:187500, uploadThroughput:187500,
      connectionType:"cellular3g"
    });
    const refresh = page.getByRole("button",{name:"Refresh requests",exact:true});
    await refresh.waitFor({state:"visible"});
    await page.waitForFunction(()=>!!document.querySelector(".procurement:not(.deliveries) fieldset:enabled button"));
    await page.getByRole("button",{name:comparison ? "Preview Tide House Demo" : "New diesel request", exact:true}).waitFor();
    page.on("response", count);
    for(let block=0;block<10;block++){
      const batch=await page.evaluate(async quotes=>{
        const panel=document.querySelector(".procurement:not(.deliveries)");
        const button=name=>[...panel.querySelectorAll("button")].find(b=>b.textContent.trim()===name && !b.matches(":disabled"));
        const paint=()=>new Promise(resolve=>requestAnimationFrame(resolve));
        async function until(test) {
          const start=performance.now();
          do {
            await paint();
            if(test())return;
          }while(performance.now()-start<30000);
          throw Error("No usable screen after refresh: "+panel.querySelector('[role="alert"]')?.textContent);
        }
        const times=[];
        for(let i=0;i<10;i++){
          await until(()=>button("Refresh requests"));
          const start=performance.now();
          button("Refresh requests").click();
          await until(()=>panel.querySelector("fieldset:disabled"));
          await until(()=>button("Refresh requests") && panel.querySelector('[role="status"]')?.textContent.includes("Updated just now."));
          if(!quotes)button("New diesel request").click();
          await until(()=>quotes ?
            panel.querySelector(".best")?.innerText.includes("766,000") && button("Preview Tide House Demo") :
            panel.querySelector('input[name="litres"]:enabled') && button("Save & find suppliers"));
          await paint();
          if(document.documentElement.scrollWidth>innerWidth)throw Error("Horizontal overflow");
          times.push(Math.round(performance.now()-start));
          if(!quotes)button("Leave editor").click();
        }
        return times;
      },comparison);
      samples.push(...batch);
      console.log(title, samples.length, "loads");
    }
    assert.equal(gets,100);
    const sorted=samples.slice().sort((a,b)=>a-b);
    console.log(JSON.stringify({title,chrome:page.context().browser().version(),width:360,gets,
      within3000:samples.filter(ms=>ms<=3000).length,medianMs:sorted[49],p95Ms:sorted[94],maxMs:sorted[99]}));
    return sorted[94] <= 3000;
  } finally {
    page.off("response",count);
    await network.detach();
    await page.setViewportSize(original);
  }
}
