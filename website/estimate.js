// Inputs are whole naira strings. Outputs are bigint kobo and integer basis points.
function estimate(values) {
  function money(s) {
    s=String(s).trim();
    if(!/^(?:\d{1,13}|\d{1,3}(?:,\d{3}){1,4})$/.test(s))return null;
    const n=BigInt(s.replaceAll(',',''));
    return n<=1000000000000n?n*100n:null;
  }
  const fields=['spend','software','other','setup'];
  const nums=fields.map(k=>money(values[k]));
  const invalid=fields.filter((k,i)=>nums[i]===null);
  const rate=String(values.rate).trim();
  const valid=/^\d{1,3}(?:\.\d{1,2})?$/.test(rate);
  const bp=valid?BigInt(rate.split('.')[0])*100n+BigInt((rate.split('.')[1]||'').padEnd(2,'0')):0n;
  if(!valid||bp>10000n)invalid.push('rate');
  if(invalid.length)return {invalid};
  const [spend,software,other,setup]=nums;
  const gross=(spend*bp+5000n)/10000n;
  const annualCost=(software+other)*12n+setup;
  const year=gross*12n-annualCost;
  const be=spend===0n?null:(annualCost*10000n+12n*spend-1n)/(12n*spend);
  return {gross,cost:(annualCost+6n)/12n,net:(year<0n?-1n:1n)*(((year<0n?-year:year)+6n)/12n),be,year};
}
if(typeof module!=='undefined')module.exports=estimate;

function mountSavings() {
 const el=id=>document.getElementById(id);
 const inputs=[...document.querySelectorAll('.inputs input')];
 const fmt=n=>(n<0?'−':'')+'₦'+(n<0?-n:n).toLocaleString('en-US',{minimumIntegerDigits:3,useGrouping:false}).replace(/(\d{2})$/,'.$1').replace(/\B(?=(\d{3})+\.)/g,',').replace(/\.00$/,'');
 function render(){
   const r=estimate(Object.fromEntries(inputs.map(i=>[i.id,i.value])));
   for(const i of inputs)i.setAttribute('aria-invalid',String(!!r.invalid?.includes(i.id)));
   el('results').hidden=!!r.invalid;
   el('msg').textContent=r.invalid?'Complete the highlighted fields. Enter whole naira and a percentage between 0 and 100.':'';
   if(r.invalid)return;
   for(const key of ['net','gross','year','cost'])el(key).textContent=fmt(r[key]);
   el('be').textContent=r.be===null?'N/A at zero spend':r.be>10000n?'Above 100% · cannot break even':(Number(r.be)/100).toFixed(2)+'%';
   el('detail').textContent=r.year<0?'Your assumed reduction would leave a shortfall.':r.year===0?'Your inputs balance costs and benefits.':'Estimated benefit after all entered costs. Your actual savings may differ.';
 }
 for(const i of inputs){i.addEventListener('input',render);i.setAttribute('aria-describedby','hint')}
 for(const id of ['reset','clear'])el(id).onclick=()=>{inputs.forEach(i=>i.value=id==='reset'?i.defaultValue:'');render();inputs[0].focus()};
 render();
}
