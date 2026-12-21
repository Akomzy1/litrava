// Fictional, in-memory website exercises only. No real data or authority.
const GasRoles = (() => {
  const paths = [
    ['gasBuy','Find a Gas Supplier','Compare delivered LPG quotes'],
    ['gasSell','Become a Gas Supplier','Explore eligibility and private bids'],
    ['gasManage','Manage My Gas Business','Review five branches and accounts'],
    ['energy','Compare Energy Costs','Compare gas and diesel per kWh']
  ];
  // Only the calculator is ready. The three guided examples remain in Explore Gas.
  const comingSoon = key => key !== 'energy';
  const roles = {gasBuy:'Gas buyer',gasSell:'Gas supplier',gasManage:'Gas plant operator'};
  const titles = {gasBuy:'Find a Gas Supplier',gasSell:'Become a Gas Supplier',gasManage:'Manage My Gas Business'};
  const currency = x=>'₦'+x.toLocaleString('en-NG');
  const link=(title,name)=>'<button type="button" class="menu-link" data-dialog="'+name+'">'+title+'<span aria-hidden="true">↗</span></button>';
  const routes = () => '<div class="gas-paths">'+paths.map(([key,title,line],i)=>
    '<button type="button" data-dialog="'+key+'"><span class="gas-index">0'+(i+1)+(comingSoon(key)?' · Coming Soon':' · Calculator')+'</span><strong>'+title+'</strong><span>'+line+'</span></button>').join('')+'</div>';
  function select(id,label,choices){
    return '<label class="gas-field">'+label+'<select id="'+id+'">'+choices.map(x=>'<option>'+x+'</option>').join('')+'</select></label>';
  }
  const tick=(id,txt)=>'<label class="tick gas-tick"><input id="'+id+'" type="checkbox">'+txt+'</label>';
  const box=id=>'<div id="gas-output" class="energy-box" role="status" aria-live="polite"></div>'+link('Prepare an interest note',id+'Note');
  const card=(tag,heading,body)=>'<small>'+tag+'</small><b>'+heading+'</b>'+body;
  const row=(a,b)=>'<div class="costline"><span>'+a+'</span><strong>'+b+'</strong></div>';
  const modes=['Private Network','Marketplace','Hybrid'];
  function offers(mode,permission,exclusive,clear=true){
    if(!modes.includes(mode))return [];
    if(mode!=='Private Network' && (!permission || exclusive || !clear))return [];
    const quotes=[
      {label:'Current supplier',cost:20*990000+300000},
      {label:'New supplier A',cost:20000*1000},
      {label:'New supplier B',cost:20000*1010}];
    return (mode==='Hybrid'?quotes:mode==='Marketplace'?quotes.slice(1):quotes.slice(0,1)).sort((a,b)=>a.cost-b.cost);
  }
  function buyer(){
    return '<p>Try a fictional 20-tonne LPG purchase for a Lagos refilling plant. Test permissions and comparable evidence. No request will be sent.</p>'+
      '<details><summary>Who is this for?</summary><p>LPG refilling stations, commercial kitchens, hotels and restaurants, manufacturing companies, bakeries, hospitals, schools, estates, transport and logistics companies, independent power producers and industrial energy consumers. Product permissions and supply routes would vary by site.</p></details>'+
      select('gas-mode','Who should quote?',modes)+
      select('gas-terms','Existing agreement',['Both signatories confirmed','Permission unclear','Unsupported amendment'])+
      select('gas-basis','Compare quote evidence',['All terms equivalent','A excludes tax','B has expired','A uses an incompatible measurement','B misses the delivery window'])+
      tick('gas-exclusive','My agreement requires exclusive supply')+
      '<div id="gas-opt">'+tick('gas-consent','Include new suppliers in this example')+'</div>'+box('gasBuy')+
      '<details><summary>How the comparison works</summary><p>Private Network keeps your existing supplier. Marketplace compares new suppliers. Hybrid includes both. The buyer chooses who may quote, subject to existing terms.</p><p>The current supplier quotes ₦990,000 per tonne plus ₦300,000 freight. Divide the delivered cost by 20,000 kg to compare. A future service would check credentials, delivery dates and private revisions before your approval.</p></details>'+
      '<details><summary>Private negotiation and existing credit</summary><p>Review eligible profiles, invite an existing supplier, request a private quote and negotiate freight and terms. Track a recurring delivery against weighbridge evidence, invoices, direct payments and disputes. Check your balance against existing supplier credit. A future assistant could suggest a reorder review, subject to human approval.</p></details>'+
      '<details><summary>Plan repeat purchases</summary><p>Set a preferred schedule and compare each fresh quote. Review stock alerts, weighbridge records, payments and disputed amounts before reordering. A reminder would never place an order for you.</p></details>';
  }
  function buyerResult(root){
    const get=id=>root.querySelector('#'+id);
    const mode=get('gas-mode').value, exclusive=get('gas-exclusive').checked;
    const privateOnly=mode===modes[0];
    const clear=get('gas-terms').selectedIndex===0;
    const basis=get('gas-basis').selectedIndex;
    const problem=['','Tax excluded','Validity expired','Measurement basis differs','Delivery window missed'][basis];
    const exclude=['','New supplier A','New supplier B','New supplier A','New supplier B'][basis];
    get('gas-opt').hidden=privateOnly||exclusive||!clear;
    if(!clear)return card('Records only','Agreement needs review','<p>Confirm both signatories and resolve unsupported or unclear terms before requesting quotes. No alternatives are visible.</p>');
    const quotes=offers(mode,get('gas-consent').checked,exclusive,clear);
    if(!quotes.length)return card('Private terms protected',exclusive?'Exclusive agreement':'Permission required',
      '<p>'+(exclusive?'Choose Private Network to review your existing supplier.':'Tick the box to include fictional alternatives. Your current supplier and prices stay private.')+'</p>');
    const included=quotes.filter(q=>q.label!==exclude);
    const missing=quotes.find(q=>q.label===exclude);
    return card('Sample • '+mode, included.length+' comparable '+(included.length===1?'offer':'offers'),
      included.map(q=>row(q.label,currency(q.cost)+' · '+currency(q.cost/20000)+'/kg')).join('')+
      (missing?row(missing.label+' · excluded',problem):'')+
      '<p>Eligible offers cover 20,000 kg delivered, the same tax treatment, verified net weight and the same delivery and validity windows.</p>'+
      '<p>'+(privateOnly?'Includes ₦300,000 freight. All supplier participation is free.':'A quotes ₦1,000/kg and B quotes ₦1,010/kg delivered. No supplier has been contacted or selected. Only the buyer compares bids.')+'</p>');
  }
  function supplier(){
    return '<p>Explore the proposed checks for bulk LPG suppliers and depot operators. No registration, document upload or commercial access is available here.</p>'+
      '<details><summary>Who could join?</summary><p>Bulk LPG suppliers, LPG depot operators, CNG distributors, industrial gas suppliers, natural gas marketers, gas-to-power providers and future LNG suppliers. Onboarding would verify the company and documents by product, activity and territory. Sellers would set available capacity.</p></details>'+
      select('gas-status','Sample supplier review',['Pending verification','Eligible','Expired documentation','Outside service area','Suspended'])+
      tick('gas-visible','Show eligible sample opportunities')+box('gasSell')+
      '<details><summary>What would we verify?</summary><p>Business identity, authorised signatory, gas product and activity, operating location, supply capacity, service area and current supporting documents. A diesel approval cannot qualify a gas supplier.</p></details>'+
      '<details><summary>Manage customers and quotes</summary><p>Invite your existing buyers privately and retain agreed terms. Decide which new requests to answer. Revise your own price, freight and validity without seeing competitors’ offers. No supplier pays commission at launch.</p></details>'+
      '<details><summary>Track receivables and demand</summary><p>Match direct payments, review overdue balances and agreed credit limits, and separate disputed sums. Review customer contracts and receivables. Use authorised sales analytics to forecast demand. No debt guarantee or platform credit.</p></details>';
  }
  function supplierResult(status,visible){
    if(status!==1)return card('Private profile',({0:'Checks pending',2:'Permission expired',3:'Location outside scope',4:'Suspended'})[status]||'Review required',
      '<p>New opportunities are unavailable. A reviewer would check the supplier, product, service area and expiry before access.</p>');
    if(!visible)return card('Private profile','Invitation only','<p>Discovery is off. Existing customers could connect privately after both parties confirm their relationship.</p>');
    return card('Fictional request • Lagos','20 t of bulk LPG',row('Your sample rate','₦990,000/t')+row('Freight','₦300,000')+row('Your delivered total',currency(20*990000+300000))+'<p>Only your example quote is visible. No customer identity, competing bid or submission.</p>');
  }
  // [site, usable stock, daily sales, reserve, lead days, target stock]
  const sites=[['Ikeja',3000,1000,500,1,8000],['Yaba',2200,800,400,2,7200],
    ['Epe',4500,500,500,2,8500],['Ikorodu',1800,600,300,1,4800],['Surulere',3200,400,400,2,6200]];
  function stock(site){
    const [name,amount,rate,reserve,lead,target]=site;
    return {name,amount,rate,reserve,lead,target,refill:Math.max(0,target-amount),
      days:rate>0 && Number.isFinite(amount)?Math.max(0,(amount-reserve)/rate-lead):null};
  }
  function manager(){
    return '<p>Review a fictional five-branch LPG business in Lagos. Choose a site or compare the stock needed to reach each branch’s target.</p>'+
      select('gas-site','Branch',['All five branches',...sites.map(s=>s[0])])+
      select('gas-inbound','Logistics scenario',['No pending receipts','1,000 kg pending for Ikeja','500 kg transfer from Ikeja to Yaba received'])+
      tick('gas-incomplete','Test missing stock readings')+box('gasManage')+
      '<details><summary>Opening and closing stock</summary><p>Separate daily example. Opening 2,000 kg plus 3,000 kg received less 1,950 kg sold gives 3,050 kg. A closing reading of 3,000 kg leaves 50 kg to check against transfers and readings. No loss is assumed.</p></details>'+
      '<details><summary>Daily sales, cash and margin</summary><p>At Ikeja, 1,000 kg sold at ₦1,200/kg gives ₦1,200,000 in sales. With a supported cost of ₦1,000/kg, gross profit is ₦200/kg, or ₦200,000. Without reliable cost records, withhold the margin.</p><p>₦900,000 received and ₦300,000 on agreed credit account for those sales. Record customer debt separately from cash shortages.</p></details>'+
      '<details><summary>Supplier invoice and credit exposure</summary><p>On a separate ₦20m purchase, ₦19.65m paid directly leaves ₦350,000 disputed over weight. Keep that amount out of overdue reminders while under review. A credit note counts once when applied.</p></details>'+
      '<details><summary>How reorder reviews work</summary><p>Subtract reserve from stock, divide by daily sales, then subtract delivery lead time. This illustration assumes no inbound deliveries. Combined target gaps are planning figures. Each site still needs approval.</p></details>';
  }
  function managerResult(index,missing,logistics=0){
    if(missing)return card('Stock review','More evidence needed','<p>Confirm the latest measurements before calculating a forecast or combining quantities.</p>');
    const list=sites.map((source,i)=>{
      const current=source.slice();
      if(logistics===2)current[1]+=[-500,500,0,0,0][i];
      return stock(current);
    });
    const transit=logistics===1?'<p>Ikeja · 1,000 kg pending. Excluded until independently received. Check arrival before reordering.</p>':logistics===2?'<p>Transfer T-01 received once. Ikeja −500 kg and Yaba +500 kg. Network stock is unchanged.</p>':'';

    if(index===0)return card('Five branches • Fictional',list.reduce((n,s)=>n+s.refill,0).toLocaleString('en-NG')+' kg to target',
      transit+list.map(s=>row(s.name+' · '+s.amount.toLocaleString('en-NG')+' of '+s.target.toLocaleString('en-NG')+' kg',s.refill.toLocaleString('en-NG')+' kg gap')).join('')+'<p>These are individual target gaps. No order or shared demand has been created.</p>');
    const s=list[index-1];
    return card('Fictional • '+s.name,'Review in '+Number(s.days.toFixed(2))+' days',
      transit+row('Target',s.target.toLocaleString('en-NG')+' kg')+row('Stock',s.amount.toLocaleString('en-NG')+' kg')+row('Daily sales',s.rate.toLocaleString('en-NG')+' kg')+
      row('Stock depletion at this rate',Number((s.amount/s.rate).toFixed(2))+' days')+row('Reserve',s.reserve+' kg')+row('Lead time',s.lead+(s.lead===1?' day':' days'))+row('Gap to target',s.refill.toLocaleString('en-NG')+' kg')+
      '<p>Confirm measurements and delivery timing before deciding what to buy.</p>');
  }
  function ledger(reading,paid,credit=false){
    const billed=20000,rate=1000;
    if(![19650,20000,null].includes(reading)||![0,10000000,19650000].includes(paid))return null;
    const gap=reading===null?null:billed-reading;
    const dispute=gap===null?null:gap*rate;
    const applied=credit && dispute===350000 ? dispute : 0;
    const outstanding=billed*rate-paid-applied;
    const held=dispute===null?outstanding:dispute-applied;
    return {gap,held,applied,outstanding,due:outstanding-held};
  }
  function audit(){
    return '<p>Fictional LPG supply · 20 metric tonnes at ₦1,000/kg. Tax and freight excluded. Each change replays a separate example.</p>'+
      '<details><summary>Check the evidence chain</summary><p>Request R-20, approved quotation Q-20 and PO-20 agree on 20,000 kg. The supplier delivery ticket and invoice INV-20 both show 20,000 kg. Compare the independent net weighbridge reading and goods received record below. Confirm tolerances with both parties.</p></details>'+
      select('gasReading','Independent weight and goods received',['19,650 kg recorded','20,000 kg confirmed','No comparable reading'])+
      select('gasPaid','Confirmed direct payments',['₦19,650,000 paid','₦10,000,000 paid','No payment'])+
      '<div class="energy-box" id="gasGap" role="status"></div><button id="gas-credit" class="reset">Show agreed credit CN-20</button>'+
      '<p class="fine">Illustration only. No automatic deductions, allegations or overdue reminders on disputed amounts. Recheck evidence and obtain agreement before any correction.</p>'+link('Explore Gas','gas');
  }
  function mountAudit(root){
    const get=id=>root.querySelector('#'+id);
    const button=get('gas-credit');
    let applied=false;
    function draw(){
      const reading=[19650,20000,null][get('gasReading').selectedIndex];
      const paid=[19650000,10000000,0][get('gasPaid').selectedIndex];
      const result=ledger(reading,paid,applied);
      button.hidden=!result.gap;
      button.disabled=applied;
      button.textContent=applied?'CN-20 applied once':'Show agreed credit CN-20';
      const label=reading===null?'More evidence needed':!result.gap?'Quantities agree':applied?'Agreed credit applied':'350 kg · ₦350,000 under review';
      get('gasGap').innerHTML=card('Supplier statement · INV-20',label,
        row('Invoice',currency(20000000))+row('Paid directly',currency(paid))+
        row('Credit applied',currency(result.applied))+row('Outstanding',currency(result.outstanding))+
        row(reading===null?'Held for evidence':'Disputed',currency(result.held))+
        row('Undisputed balance',currency(result.due))+
        '<p>Due date unconfirmed. No overdue amount inferred.</p>');
    }
    root.querySelectorAll('select').forEach(field=>field.onchange=()=>{applied=false;draw()});
    button.onclick=()=>{if(!applied){applied=true;draw()}};
    draw();
  }
  function agreement(){
    return '<details><summary>Review a fictional agreement</summary><p>Version 1 · 1 January to 31 December 2027. Buyer and supplier signatories independently confirmed ₦990,000/t, ₦300,000 freight and 20 t delivered. Net 14 with a ₦25m supplier limit. Record the agreed quantity tolerance and any site exclusivity. Review renewal in November.</p><p>Version 2 · Proposed change to Net 30 or Net 7. Retain version 1 and its audit record until both authorised signatories confirm an amendment. Unsupported terms remain records only. No automatic replacement, credit funding, underwriting or guarantee.</p></details>';
  }
  function pages(){
    return Object.fromEntries(Object.keys(roles).map(id=>[id,['Coming Soon • '+roles[id],titles[id],()=>
      ({gasBuy:buyer,gasSell:supplier,gasManage:manager})[id]()+agreement()+
      link(id==='gasSell'?'Invite my buyer · preview':'Invite my supplier · preview',id==='gasSell'?'gasInviteBuyer':'gasInviteSupplier')+
      link('Check a sample LPG invoice','gasCase')+link('Back to Explore Gas','gas')]]));
  }
  function mount(id,root){
    const get=key=>root.querySelector('#'+key);
    const draw=e=>{
      if(id==='gasBuy' && e && e.target.id!=='gas-consent')get('gas-consent').checked=false;
      if(id==='gasSell' && e && e.target.id==='gas-status')get('gas-visible').checked=false;
      get('gas-output').innerHTML=id==='gasBuy'?buyerResult(root):id==='gasSell'?
        supplierResult(get('gas-status').selectedIndex,get('gas-visible').checked):
        managerResult(get('gas-site').selectedIndex,get('gas-incomplete').checked,get('gas-inbound').selectedIndex);
    };
    root.querySelectorAll('select,input').forEach(x=>x.addEventListener('change',draw));
    draw();
  }
  return {ledger,audit,mountAudit,routes,paths,roles,pages,mount,offers,supplierResult,managerResult,stock,sites};
})();
