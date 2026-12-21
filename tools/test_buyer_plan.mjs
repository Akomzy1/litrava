// Run against a fresh tests.browser_server. Its outer transaction rolls back.
import assert from "node:assert/strict";
import {chromium} from "@playwright/test";
const health=await fetch("http://127.0.0.1:8000/api/v1/health");
assert.equal(health.headers.get("x-local-rehearsal"),"rollback");
const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL||"chrome"});
try {
  const page=await browser.newPage();
  await page.goto("http://127.0.0.1:3000/workspace");
  const results=await page.evaluate(async()=>{
    async function send(path,data,version,key=crypto.randomUUID()){
      const headers={"X-Litrava":"workspace","Content-Type":"application/json"};
      if(version!==undefined)Object.assign(headers,{"If-Match":String(version),"Idempotency-Key":key});
      const res=await fetch("/api/v1/access/"+path,{method:data?"POST":"GET",headers,body:JSON.stringify(data)});
      return {code:res.status,body:await res.json()};
    }
    const ok=async(...args)=>{
      const r=await send(...args);
      if(r.code>=400)throw Error(args[0]+" "+r.code+" "+JSON.stringify(r.body.detail));
      return r.body;
    };
    await ok("auth/challenges",{mobile:"00000000013"});
    await ok("auth/verify",await ok("auth/inbox"));
    let me=await ok("me");
    const site=me.sites.find(s=>s.name==="Harbour Hotel").id;
    if(site!==me.site_id){
      await ok("sites/"+site+"/select",{},me.version);
      me=await ok("me");
    }
    const member=me.team.find(t=>t.state==="Active" && t.sites.some(s=>s.id===site)).id;
    const parts=new Intl.DateTimeFormat("en-GB",{timeZone:"Africa/Lagos",year:"numeric",month:"2-digit"}).formatToParts(Date.now());
    const part=k=>parts.find(p=>p.type===k).value;
    const base={month:part("year")+"-"+part("month"),confirmed:true};
    await ok("subscriptions",{...base,plan:"Business"},0);
    const ids=[crypto.randomUUID(),crypto.randomUUID()];
    const grant=id=>send("subscriptions/enable",{...base,member,site},1,id);
    const responses=await Promise.all(ids.map(grant));
    const race=responses.map(r=>r.code);
    const accepted=race.indexOf(200);
    if(accepted<0)throw Error("No seat accepted "+race);
    for(let i=0;i<2;i++){
      const replay=await grant(ids[accepted]);
      if(replay.code!==200 || JSON.stringify(replay.body)!==JSON.stringify(responses[accepted].body))
        throw Error("Unexpected replay "+replay.code);
    }
    const report=v=>send("reports/buyer/"+v+"/reports").then(r=>r.code);
    const stale=await report(1), current=await report(2);
    await ok("subscriptions/downgrade",base,2);
    return {race:race.sort(), stale,current,expired:await report(2),free:(await send("finance/"+base.month)).code};
  });
  assert.deepEqual(results,{race:[200,412],stale:403,current:200,expired:403,free:200});
  console.log("PASS simultaneous client requests, two retries, stale report, downgrade and free history");
}finally{await browser.close();}
