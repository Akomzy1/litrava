// Static consistency checks. Exercise focus, keyboard and layout in a browser too.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const assert=require('node:assert/strict');
const read=file=>fs.readFileSync(path.resolve(__dirname,'../website',file),'utf8').replace(/\r\n/g,'\n');
const html=read('index.html'),demo=read('demo.js'),source=read('services.js');
const portable=read('LitravaEnergies_Preview.html');
const menus=vm.runInNewContext(read('gas.js')+'\n'+source+'\nServiceMenus',{});
const expected={
 diesel:['quotes','delivery','generator'],gas:['energy'],fleet:['fleet','evidence','stations'],
 aviation:['air','avquote'],enterprise:['enterprise','network','audit','savings'],suppliers:['suppliers','buyerInvite']
};
assert.deepEqual(Object.keys(menus.catalog),Object.keys(expected));
assert.ok(html.indexOf('gas.js')<html.indexOf('services.js') && html.indexOf('services.js')<html.indexOf('demo.js'));
assert.ok(portable.includes(source)&&portable.includes(demo)&&portable.includes(read('style.css').split('/* Service navigation */')[1]));
assert.doesNotMatch(source,/fetch\(|localStorage|sessionStorage|XMLHttpRequest|sendBeacon/);
// Check wording and order independently against the approved service menu brief.
const brief=fs.readFileSync(path.resolve(__dirname,'../SERVICE_MENUS_PROMPT.md'),'utf8');
const groups=Array.from(brief.matchAll(/^(?:Coming Soon|Interactive previews|Calculator) — ([^.\r\n]+)/gm),m=>m[1].split(', '));
assert.equal(groups.length,12);
const mobile=menus.mobile();
const set=new Set();
for(const [key,links] of Object.entries(expected)){
  const text=menus.dropdown(key);
  const trigger=html.match(new RegExp('<button [^>]*id="'+key+'-trigger"[^>]*>'))?.[0];
  assert.ok(trigger && trigger.includes('aria-expanded="false"') && trigger.includes('aria-controls="'+key+'-list"'));
  assert.ok(html.includes('id="'+key+'-list" class="service-list" hidden'));
  assert.ok(mobile.includes('id="'+key+'-mobile"')&&mobile.includes(text));
  const pending=Array.from(text.matchAll(/<li class="service-pending">(.*?)<\/li>/g),m=>m[1]);
  const position=Object.keys(expected).indexOf(key)*2;
  assert.deepEqual(pending.map(row=>row.match(/<span>([^<]+)<\/span>/)[1]),groups[position]);
  assert.deepEqual(Array.from(text.matchAll(/<button [^>]+>([^<]+)/g),m=>m[1]),groups[position+1]);
  assert.equal(pending.length,key==='gas'?3:key==='enterprise'?6:4);
  for (const line of pending) {
    assert.match(line,/Coming Soon/);
    assert.doesNotMatch(line,/<button|<a |data-dialog|tabindex|onclick/);
  }
  assert.deepEqual(Array.from(text.matchAll(/data-dialog="([^"]+)"/g),m=>m[1]),links);
  for(const destination of links){
    assert.ok(demo.includes(' '+destination+':['),destination);
    assert.ok(!set.has(destination));set.add(destination);
  }
}
assert.equal(set.size,15);
console.log('PASS desktop and mobile parity, 6 service menus, 25 inert Coming Soon entries, 15 preview and calculator links');
