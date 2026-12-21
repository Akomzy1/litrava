/* Local-only illustrations. No network, accounts, uploads or browser storage. */
const GasPreview = (() => {
  const sections = [
    ['Diesel baseline', [
      ['spend','Monthly diesel spend (₦)',45000000],
      ['litres','Diesel used (L)',30000],
      ['hours','Generator hours',600],
      ['output','Net output (kWh)',150000]
    ]],
    ['Gas for the same monthly output', [
      ['volume','Estimated gas use (SCM)',40000],
      ['tariff','Delivered tariff (₦/SCM)',700]
    ]],
    ['Other monthly operating costs', [
      ['dieselOps','Diesel scenario (₦)',0],
      ['gasOps','Gas scenario (₦)',0]
    ]]
  ];
  const fields=sections.flatMap(([,items])=>items);
  const money=(n,places=2)=>'₦'+n.toLocaleString('en-NG',{minimumFractionDigits:places,maximumFractionDigits:places});
  const compact=n=>money(n,Number.isInteger(n)?0:2);
  function calculator(){
    return '<p class="energy-intro">Edit the fictional monthly figures below. Use the same metered output for both scenarios. SCM means standard cubic metres.</p>'+
    '<div class="calculator">'+sections.map(([label,items])=>
      '<fieldset><legend>'+label+'</legend><div class="energy-grid">'+items.map(([id,label,value])=>
        '<label>'+label+'<input id="le-'+id+'" autocomplete="off" type="text" inputmode="decimal" maxlength="22" value="'+value+'" aria-describedby="calc-result"></label>').join('')+'</div></fieldset>').join('')+
    '<div id="calc-result" class="energy-box" role="status" aria-live="polite" aria-atomic="true"></div>'+
    '<div class="calc-foot"><small>Local illustration only. No data is sent.</small><button class="reset" id="reset-costs" type="button">Reset example</button></div>'+
    '<details><summary>Assumptions and exclusions</summary><p>Enter a complete month for one generator. Enter gas use independently from a comparable assessment at the same net output. The calculator does not convert diesel litres to gas volumes. Use a tariff on the same metering basis as the gas quantity.</p>'+
    '<p>Gas fuel cost equals gas volume × delivered tariff. Fuel cost per kWh equals monthly fuel spend divided by metered output. Include maintenance, minimum charges and backup costs only once in the relevant scenario. Annual figures assume twelve identical months.</p>'+
    '<p>Capital expenditure, equipment, conversion, financing and one-off connection costs are excluded. This illustration cannot establish site eligibility, net savings or payback. Verify quotes and supply conditions with an independent provider.</p></details></div>';
  }
  // Accept decimal quantities and correctly grouped thousands. Reject partial
  // inputs, scientific notation, currency text and missing or negative readings.
  function compute(raw){
    const v={},errors=[];
    for(const [id,label] of fields){
      const s=String(raw[id]??'').trim(),cost=id.endsWith('Ops');
      const valid=/^(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?$/.test(s);
      const x=Number(s.replace(/,/g,''));
      if(!valid||!Number.isFinite(x)||x>1e12||(cost?x<0:x<=0)||(id==='hours'&&x>744)){
        errors.push({id,label,reason:id==='hours'?'Enter more than 0 and at most 744 hours.':cost?'Enter zero or a positive amount.':'Enter a positive value with up to two decimal places.'});
      } else v[id]=x;
    }
    if(errors.length)return {errors};
    // Two decimal inputs. Multiply in hundredths and round once, half up, to kobo.
    const units=BigInt(Math.round(v.volume*100)),rate=BigInt(Math.round(v.tariff*100));
    const gasKobo=Number((units*rate+50n)/100n);
    const delta=Math.round(v.spend*100)-gasKobo;
    const operating=delta+Math.round(v.dieselOps*100)-Math.round(v.gasOps*100);
    if(!Number.isSafeInteger(gasKobo)||gasKobo<1||!Number.isSafeInteger(operating*12)){
      return {errors:[{id:'volume',label:'Gas cost',reason:'Check the quantity and tariff. The result is outside the supported range.'}]};
    }
    return {errors,gas:gasKobo/100,diesel:v.spend,dieselUnit:v.spend/v.output,gasUnit:gasKobo/100/v.output,
      perHour:v.litres/v.hours,perLitre:v.spend/v.litres,fuelDelta:delta/100,monthly:operating/100,annual:operating*12/100};
  }
  function mountCalculator(node){
    const inputs=fields.map(([id,label,value])=>({id,value,input:node.querySelector('#le-'+id)}));
    const result=node.querySelector('#calc-result');
    function draw(){
      const v=compute(Object.fromEntries(inputs.map(({id,input})=>[id,input.value])));
      inputs.forEach(({id,input})=>input.setAttribute('aria-invalid',String(v.errors.some(e=>e.id===id))));
      if(v.errors.length){
        const e=v.errors[0];
        result.innerHTML='<small>Check your inputs</small><p>'+e.label+' · '+e.reason+'</p>';
        return;
      }
      const row=(label,value)=>'<div class="costline"><span>'+label+'</span><strong>'+value+'</strong></div>';
      const relative=d=>d===0?'Equal cost':compact(Math.abs(d))+(d>0?' lower':' higher');
      result.innerHTML='<small>Gas vs diesel · operating costs</small><b>'+relative(v.monthly)+' per month</b>'+
        row('Diesel fuel',money(v.dieselUnit)+'/kWh')+row('Gas fuel',money(v.gasUnit)+'/kWh')+
        row('Monthly gas fuel bill',compact(v.gas))+row('Fuel alone, monthly',relative(v.fuelDelta))+
        row('Operating costs, 12 months',relative(v.annual))+
        '<p>Diesel baseline · '+v.perHour.toLocaleString('en-NG',{maximumFractionDigits:2})+' L/hour at '+money(v.perLitre)+'/L.</p>'+
        '<p>Includes the operating costs entered above. Excludes conversion and capital costs. No savings guarantee.</p>';
    }
    inputs.forEach(({input})=>input.addEventListener('input',draw));
    node.querySelector('#reset-costs').onclick=()=>{inputs.forEach(({input,value})=>{input.value=value});draw()};
    draw();
  }
  function note(role='Gas buyer'){
    const options=(values,current)=>values.map(v=>'<option'+(v===current?' selected':'')+'>'+v+'</option>').join('');
    return '<p>Prepare a note for your own records. This preview cannot register interest or send a message. No contact details are needed.</p>'+
    '<div class="note-builder"><label>My role<select id="interest-role">'+options(['Gas buyer','Gas supplier','Gas plant operator'],role)+'</select></label>'+
    '<label>Area of interest<select id="interest-type">'+options(
    ['Bulk LPG procurement','Gas plant reporting','CNG fleets','Industrial gas','Gas-to-power','Gas demand study'],role==='Gas plant operator'?'Gas plant reporting':'Bulk LPG procurement')+
    '</select></label><label>Area<select id="interest-area"><option>Lagos State</option><option>Abuja</option><option>Another location</option></select></label>'+
    '<label class="tick"><input type="checkbox" id="local-only">I understand that this creates a local draft only.</label>'+
    '<button class="primary" id="draft" disabled>Prepare draft</button><div id="interest-result" aria-live="polite"></div></div>';
  }
  function mountNote(node){
    const get=id=>node.querySelector('#'+id);
    const reset=()=>{get('draft').disabled=!get('local-only').checked;get('interest-result').replaceChildren()};
    node.querySelectorAll('select,input').forEach(x=>x.onchange=()=>{if(x.id!=='local-only')get('local-only').checked=false;reset()});
    get('draft').onclick=()=>{
      if(!get('local-only').checked)return;
      const result=get('interest-result');
      result.innerHTML='<label>Draft only · select and copy<textarea rows="5" readonly></textarea></label><button type="button" class="reset" id="copy-note">Copy note</button> · <button type="button" class="reset" id="discard">Discard draft</button><p id="copy-status" role="status"></p>';
      const area=result.querySelector('textarea');
      area.value='My role is '+get('interest-role').value+'. I am interested in '+get('interest-type').value+' in '+get('interest-area').value+'. Please explain the proposed service and any participation requirements. This is an enquiry only. I have not authorised sharing my information or placing an order.';
      area.focus();area.select();
      get('copy-note').onclick=async()=>{
        const status=get('copy-status');
        try{await navigator.clipboard.writeText(area.value);status.textContent='Copied to your clipboard.'}
        catch{area.focus();area.select();status.textContent='Use your device’s Copy command on the selected text.'}
      };
      get('discard').onclick=()=>{get('local-only').checked=false;reset();get('local-only').focus()};
    };
  }
  return {calculator,mountCalculator,note,mountNote,compute};
})();
