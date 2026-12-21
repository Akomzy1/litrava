// From the project root run node tools/verify_gas_site.cjs. No packages required.
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const assert = require('node:assert/strict');
const read = f => fs.readFileSync(path.resolve(__dirname,'../website',f),'utf8').replace(/\r\n/g,'\n');
const html=read('index.html'), js=read('energy.js');
const {compute,calculator} = vm.runInNewContext(js+'\nGasPreview', {});
const inputs=Object.fromEntries([...calculator().matchAll(/id="le-(\w+)"[^>]*?value="([^"]+)"/g)].map(m=>m.slice(1)));
assert.equal(Object.keys(inputs).length,8);
const given=override=>compute({...inputs,...override});
const base=given({});
assert.equal(base.errors.length,0);
assert.equal(base.monthly,17000000);
assert.equal(base.annual,204000000);
assert.equal(base.dieselUnit,300);
assert.equal(base.gasUnit.toFixed(2),'186.67');
assert.equal(base.perHour,50);
assert.equal(base.perLitre,1500);
assert.equal(given({tariff:'1,200'}).monthly,-3000000);
assert.equal(given({tariff:1125}).monthly,0);
assert.equal(given({gasOps:18000000,dieselOps:200000}).monthly,-800000);
assert.equal(given({gasOps:18000000,dieselOps:200000}).fuelDelta,17000000);
assert.equal(given({volume:'1.10',tariff:'1.05'}).gas,1.16);
for(const id of Object.keys(inputs)){
  for (const value of ['', '-1', '1e3','0,00','2.222','NaN','<b>','1000000000001',...(id.endsWith('Ops')?[]:[0])]){
    const r=given({[id]:value});
    assert.equal(r.errors[0].id,id);
    assert.equal(r.monthly,undefined);
  }
}
assert.equal(given({hours:745}).errors[0].id,'hours');
assert.ok(given({volume:1e12,tariff:1e12}).errors.length);
assert.deepEqual([...html.matchAll(/data-sc-w="([^"]+)" data-sc-waypoint="([^"]+)"/g)].map(m=>m.slice(1)),
  [['0.82','Diesel'],['1.06','Gas'],['1.08','Fleets'],['0.78','Aviation']]);
assert.equal((html.match(/data-go="1"/g)||[]).length,2);
for(const name of ['diesel','gas','fleet','aviation']){
  const asset='assets/'+name+'.webp';
  assert.ok(html.includes(asset));
  assert.ok(read('LitravaEnergies_Preview.html').includes(fs.readFileSync(path.resolve(__dirname,'../website',asset)).toString('base64')));
}
assert.ok(html.indexOf('energy.js')>0 && html.indexOf('energy.js')<html.indexOf('demo.js'));
assert.ok(read('LitravaEnergies_Preview.html').includes(js));
assert.doesNotMatch(js,/fetch\(|XMLHttpRequest|localStorage|sessionStorage|sendBeacon/);
console.log('PASS 4 scenes, portable assets, gas costs, rounding, operating differences and input validation');

const roles=read('gas.js');
assert.ok(read('LitravaEnergies_Preview.html').includes(roles));
assert.ok(html.indexOf('gas.js')>0 && html.indexOf('gas.js')<html.indexOf('demo.js'));
assert.doesNotMatch(roles,/fetch\(|XMLHttpRequest|localStorage|sessionStorage|sendBeacon/);
const g=vm.runInNewContext(roles+'\nGasRoles',{});
for(const title of ['Find a Gas Supplier','Become a Gas Supplier','Manage My Gas Business','Compare Energy Costs'])assert.ok(g.routes().includes(title));
for(const key of Object.keys(g.roles))assert.ok(g.pages()[key][2]().includes('data-dialog="'+key+'Note"'));
assert.equal(g.offers('Private Network',false,true)[0].cost,20100000);
for(const m of ['Hybrid','Marketplace']){
  assert.equal(g.offers(m,false,false).length,0);
  assert.equal(g.offers(m,true,true).length,0);
  assert.equal(g.offers(m,true,false)[0].cost,20000000);
}
assert.equal(g.offers('Marketplace',true,false).length,2);
assert.equal(g.offers('Hybrid',true,false).length,3);
assert.equal(g.offers('unknown',true,false).length,0);
for (const state of [0,2,3,42])assert.doesNotMatch(g.supplierResult(state,true),/₦/);
assert.doesNotMatch(g.supplierResult(1,false),/₦/);
assert.match(g.supplierResult(1,true),/20,100,000/);
assert.doesNotMatch(g.supplierResult(1,true),/20,000,000|20,200,000|New supplier/);
assert.equal(g.sites.length,5);
assert.match(g.managerResult(0,false),/20,000 kg to target/);
for (const [i,site] of g.sites.entries()) {
  const branch=g.managerResult(i+1,false);
  assert.ok(branch.includes(site[5].toLocaleString('en-NG')+' kg'));
  assert.ok(branch.includes(site[1].toLocaleString('en-NG')+' kg'));
}
assert.match(g.managerResult(1,false,1),/1,000 kg pending/);
assert.match(g.managerResult(1,false,2),/2,500 kg/);
assert.match(g.managerResult(2,false,2),/2,700 kg/);
assert.match(g.managerResult(0,false,2),/20,000 kg to target/);
assert.equal(g.sites.map(g.stock).reduce((a,s)=>a+s.refill,0),20000);
assert.equal(g.stock(g.sites[0]).days,1.5);
assert.equal(g.stock(['test',500,0,200,1,3000]).days,null);
assert.doesNotMatch(g.managerResult(1,true),/1.5 days|20,000 kg/);
console.log('PASS Gas roles, draft paths, sourcing consent, eligibility, bid privacy in the sample UI and five-site planning');
const services=read('services.js');
const menus=vm.runInNewContext(services+'\nServiceMenus',{GasRoles:g});
const list=menus.dropdown('gas');
const labels=['Find a Gas Supplier','Become a Gas Supplier','Manage My Gas Business','Compare Energy Costs'];
const rows=Array.from(list.matchAll(/<li[^>]*>(.*?)<\/li>/g),m=>m[1]);
assert.equal(rows.length,4);
for(const [i,label] of labels.entries()){
  assert.ok(rows[i].includes(label));
  assert.equal(rows[i].includes('Coming Soon'),i<3);
  assert.equal(rows[i].includes('<button'),i===3);
}
assert.match(rows[3],/data-dialog="energy"/);
assert.match(html,/id="gas-trigger"[^>]*aria-controls="gas-list"[^>]*aria-expanded="false"/);
assert.ok(menus.mobile().includes('id="gas-mobile"'));
assert.ok(read('LitravaEnergies_Preview.html').includes(roles));
console.log('PASS four Gas dropdown entries, three Coming Soon labels and only the energy calculator enabled');

for(const m of ['Marketplace','Hybrid'])assert.equal(g.offers(m,true,false,false).length,0);
assert.doesNotMatch(g.supplierResult(4,true),/₦/);
assert.equal(g.ledger(19650,19650000).held,350000);
assert.equal(g.ledger(19650,10000000).due,9650000);
assert.equal(g.ledger(19650,19650000,true).outstanding,0);
assert.equal(g.ledger(20000,19650000,true).applied,0);
assert.equal(g.ledger(null,10000000).gap,null);
console.log('PASS unresolved permissions, suspension and independent invoice evidence');

// Render each local template without a network or browser and resolve its routes.
const stub = {addEventListener(){}, querySelector(){return stub}};
stub.parentElement = stub;
const site = vm.runInNewContext([js,roles,services,read('demo.js').replace(/\}\)\(\);\s*$/, 'return {pages,samples};})();')].join('\n'),
  {window:stub,document:{...stub,getElementById(){return stub}}});
const views = [html,list,...Object.values(site.pages).map(([, ,render])=>render())];
const destinations = views.flatMap(view=>[...view.matchAll(/data-dialog="([^"]+)"/g)].map(m=>m[1]));
for (const target of destinations.concat(site.samples.map(question=>question[3]))) {
  assert.ok(Object.hasOwn(site.pages,target),'Missing dialog '+target);
}
for(const [,url] of html.matchAll(/(?:href|src)="([^"]+)"/g)){
  if(url.startsWith('#')) assert.ok(html.includes('id="'+url.slice(1)+'"'),url);
  else assert.ok(fs.existsSync(path.resolve(__dirname,'../website',url)),url);
}
console.log('PASS',Object.keys(site.pages).length,'templates,',site.samples.length,'guided answers and local asset links');
