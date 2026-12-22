// Demonstrations only. No data collection, submit endpoints or external services.
(() => {
const panel=document.getElementById('panel'), content=document.getElementById('content');
const arrow='<svg aria-hidden="true"><use href="#arrow"/></svg>';
const money=n=>'₦'+n.toLocaleString('en-US');
const action=(text,name)=>'<button class="primary" data-dialog="'+name+'">'+text+arrow+'</button>';
const explain=(heading,body)=>'<div class="note"><strong>'+heading+'</strong><p>'+body+'</p></div>';
const menu=(text,attr)=>'<button class="menu-link" '+attr+'>'+text+arrow+'</button>';
ServiceMenus.mount(panel);
window.addEventListener('pagehide',()=>{if(panel.open)panel.close();content.replaceChildren()});
const plans=[["Free","₦0","Households and businesses buying fuel","Get Started Free"],["Business","Request pricing","Growing teams managing several sites","Request Access"],["Enterprise","Request pricing","Organisations with finance and audit teams","Book a Demo"],["Enterprise Plus","Custom pricing","Groups with bespoke controls and integrations","Contact Sales"]];
const matrix=[["Find and invite suppliers, compare quotes","Included","Included","Included","Included"],["Orders and transaction records","Basic","Included","Included","Included"],["Sites and buyer users","Basic access","3 sites, 10 users","15 sites, 50 users","Agreed limits"],["Approvals and budget controls","—","Basic","Advanced","Custom"],["Invoice matching and savings tracking","—","Included","Included","Included"],["Consumption analytics","—","Standard","Advanced","Custom"],["Exception detection and AI analysis","—","Basic, limited AI","Advanced","Custom"],["Internal audit and board reports","—","—","Included","Included"],["ERP integration","—","—","Optional","Custom"],["Dedicated account manager","—","—","—","Included"]];
const pricingFAQ=[["Will we lose our supplier or credit terms if the subscription ends?","No. Your agreement stays between you and your supplier. Your software plan does not change supplier invoices, payments or due dates."],["Can we still download last month’s report?","Authorised users can retrieve retained reports. Generating a new premium analysis requires active access."],["Can we pay by invoice?","Corporate purchase orders and invoicing are planned. A billing request alone does not activate premium tools. Your confirmed service dates determine access."]];
function pricing(){
 const cards=plans.map(([name,price,who,label],i)=>`<article class="plan${i===2?' recommended':''}">
 <small>${i===2?'Recommended · Multi-site':'0'+(i+1)+' / Buyer plan'}</small>
 <h3>${name}</h3><strong>${price}</strong>
 <p>${who}</p><span>${matrix[2][i+1]}</span>
 <p>${['Compare quotes and keep transaction records.','Add invoice matching and basic approvals.','Add advanced controls and board reporting.','Agree custom workflows and integration scope.'][i]}</p>
 <div class="plan-state">${label} <small>Coming Soon</small></div></article>`).join('');
 const table=matrix.map(([label,...values])=>`<tr><th scope="row">${label}</th>${values.map((v,i)=>'<td data-name="'+plans[i][0]+'">'+v+'</td>').join('')}</tr>`).join('');
 return `<div class="pricing">
 <p class="intro">Compare what suppliers charge, check what your sites receive and follow corrections through to your accounts. Start free and add more controls as your company grows.</p>
 <div class="price-actions">${action('Calculate Your Potential Savings','savings')}<button id="compare-plans">Compare Plans ↓</button></div>
 <p class="availability">Pre-launch preview · Proposed features only. Registration, paid plans and live trials are unavailable.</p>
 <div class="plan-grid">${cards}</div>
 <h3 tabindex="-1" id="compare-heading">Compare plans</h3>
 <table role="table"><caption>Proposed buyer capabilities · A dash means the feature is excluded.</caption><thead role="rowgroup"><tr role="row"><th scope="col">Capability</th>${plans.map(([p])=>'<th scope="col">'+p+'</th>').join('')}</tr></thead><tbody role="rowgroup">${table}</tbody></table>
 <div class="supplier-band"><h3>Free for suppliers. Zero commission.</h3><p>Bring your existing buyers or meet new customers. Quote for eligible orders, share delivery records and receive payment from your customers. Supplier checks still apply.</p>${action('Supplier Guide','suppliers')}</div>
 <h3>Questions about access</h3>
 ${pricingFAQ.map(([q,a])=>'<details><summary>'+q+'</summary><p>'+a+'</p></details>').join('')}
 <details><summary>What happens when my plan ends?</summary><p>Premium tools stop at the exact end time in WAT unless a confirmed renewal is effective. Business and Enterprise trials are planned for 14 and 30 days. Enterprise Plus pilots have a fixed end. No card or automatic trial conversion.</p></details>
 ${menu('Preview invoice reconciliation','data-dialog="audit"')}${menu('Continue Free','data-dialog="start"')}</div>`;
}
const questions=[
 ...pricingFAQ,
 ['Can gas buyers and suppliers join today?','The planned service would support both sides. Explore a fictional example or prepare a local note. No account is created and no invitation is sent.'],
 ['Would I pay to bring an existing gas partner?','No. Supplier participation and basic buying are free at launch for all relationships. Gas trading remains planned.'],
 ['Can I register for gas supply?','Gas services are being studied. You can prepare a private interest note locally. No personal details, orders or registrations are sent or stored by the site.'],
 ['Can I place a fuel order today?','No. This is an interactive preview of the proposed Lagos State pilot. All figures and suppliers here are fictional. No orders, messages or payments leave your device.'],
 ['Who sells and delivers the diesel?','The independent supplier would quote, invoice and arrange delivery. The buyer pays that supplier directly. LitravaEnergies would own no stock, fleet or stations.'],
 ['Can I keep my current supplier?','Yes. Invite your current supplier privately and keep your agreed terms. If you want more options, LitravaEnergies can help you discover eligible suppliers serving your site where your agreement allows.'],
 ['Can a buyer pay on credit?','New pilot orders would require prepayment. Existing credit terms could be recorded without changing them. Later credit options depend on separate supplier or finance partner approval.'],
 ['How would quality issues be handled?','Keep the supplier invoice, meter ticket and delivery evidence together. A buyer can flag a discrepancy for review. A qualified independent provider would assess fuel quality.'],
 ['Where would this be available?','Lagos State is the first market. Each site depends on eligible local suppliers, volume and timing. Abuja and Port Harcourt would follow separate reviews. Other commercially viable Nigerian cities are planned for Phase 3. No location is live.'],
 ['Can I use a company fuel card?','The planned first fleet trial would import supported statements from existing issuers. LitravaEnergies would never ask for your PIN or full card number. New branded cards and vouchers would require separate partner approvals.'],
 ['Does a card charge prove a refill?','A charge records a payment. The company would review receipts, vehicle capacity and independent evidence where available. A discrepancy needs investigation before any conclusion.'],
 ['Would you offer Jet A-1 services?','The first study would check invoices and credits at one Lagos airport. Private procurement, multi-airport reporting and partner financing would each need separate approval. Authorised suppliers handle all physical operations.'],
 ['What does it cost?','Suppliers join and trade free at launch. Basic buying is free for households and businesses. Companies can subscribe to additional tools for approvals, invoice checks, audit and reporting. Implementation is agreed separately.'],
 ['Can we keep our supplier?','Yes. Either party can send a private invitation and keep negotiated terms. You can record outside purchases or choose to discover new suppliers where your contract permits.'],
 ['How much will we save?','Try your own assumptions. Results depend on your costs, supplier terms and records. Only finance can confirm a saving against evidence.'],
 ['Who sells the fuel?','Independent suppliers sell, arrange delivery and invoice buyers. Buyers pay them directly.']
];
const privateTerms=()=>explain('Keep your terms','Existing prices, credit terms and exclusivity stay private. Unsupported terms remain records only. All suppliers participate free. No invitation is sent here.')+menu('Explore Gas','data-dialog="gas"');
const pages={
 ...GasRoles.pages(),
 ...Object.fromEntries(Object.entries(GasRoles.roles).map(([id,role])=>[id+'Note',['Local draft • '+role,'Prepare an interest note',()=>GasPreview.note(role)+menu('Back to the example','data-dialog="'+id+'"')]])),
 gasInviteBuyer:['Supplier • Private network','Invite my buyer',()=>explain('Proposed invitation','Choose the buyer and the relevant LPG agreement. The buyer independently confirms its sites and authorised signatory. No other customer, price or balance is shared.')+privateTerms()+menu('Back to supplier preview','data-dialog="gasSell"')],
 gasInviteSupplier:['Buyer • Private network','Invite my supplier',()=>explain('Proposed invitation','Choose an LPG site and the existing supplier. Both businesses confirm their authority and the agreement before sharing any records.')+privateTerms()+menu('Back to buyer preview','data-dialog="gasBuy"')],
 buyerInvite:['Private network  /  Preview','Invite an existing buyer',()=>'<p>This is a fictional invitation. No message will be sent.</p>'+
  explain('Choose the relationship','The supplier would identify a known buyer. Neither side sees other customers, balances or prices.')+
  explain('Confirm sites and terms','Buyer and supplier must independently confirm the sites, existing agreement and what to share. Existing contracts remain private. Every supplier participates free.')+
  menu('Compare both invitation directions','data-dialog="network"')+menu('Supplier guide','data-dialog="suppliers"')],
 pricing:['LitravaEnergies   /   Pricing','How much is inefficient energy management costing your business?',pricing],
 signin:['Local simulation','Sign In',()=>'<p>Live sign-in is Coming Soon. The workspace uses fictional accounts only.</p>'+(window.location?.hostname==='127.0.0.1'?'<a class="primary" href="http://127.0.0.1:3000/workspace">Open local workspace</a>':'')+menu('Explore the free preview','data-dialog="start"')],
 menu:['Navigation','Explore',()=>ServiceMenus.mobile()+
  '<div class="chapter-links" role="group" aria-label="Go to a chapter">'+['Diesel','Gas','Fleet','Aviation'].map((label,i)=>'<button data-go="'+i+'">'+label+'</button>').join('')+'</div>'+
  [['Sign In','signin'],['Get Started','start'],['Ask Litrava','ask'],['The platform','about'],['Private network','network'],['Explore Gas','gas'],['FAQs','faq']].map(([text,target])=>menu(text,'data-dialog="'+target+'"')).join('')],
 start:['Explore the preview','Where would you like to start?',()=>'<p>Suppliers and basic buyers participate free at launch. Try inviting a supplier you trust or discovering new suppliers for your site. These examples create no account, order or payment.</p>'+
  menu('Compare diesel quotes','data-dialog="quotes"')+menu('Explore Gas','data-dialog="gas"')+menu('Check a fleet report','data-dialog="fleet"')+menu('Review an aviation invoice','data-dialog="air"')+menu('Invite an existing partner','data-dialog="network"')+menu('For suppliers','data-dialog="suppliers"')],
 savings:['Private illustration   /   12 months','What would it take to break even?',()=>`<div class="savings">
<p>Compare your assumptions over 12 months. Setup is counted once. Changes stay on this page.</p>
<div class="grid"><div>
<div class="inputs">
<label>Eligible fuel spend per month (₦)<input id="spend" inputmode="numeric" value="20000000" autocomplete="off"></label>
<label>Assumed reduction (%)<input id="rate" inputmode="decimal" value="1" autocomplete="off"></label>
<label>Monthly software cost (₦)<input id="software" inputmode="numeric" value="100000" autocomplete="off"></label>
<label>Other monthly costs (₦)<input id="other" inputmode="numeric" value="20000" autocomplete="off"></label>
<label>One-off setup cost (₦)<input id="setup" inputmode="numeric" value="120000" autocomplete="off"></label>
</div>
<p id="hint">Use whole naira up to ₦1 trillion per field. Use 0–100% with up to two decimal places. Setup is spread over 12 months.</p>
<div class="actions"><button id="reset">Reset example</button><button id="clear">Clear amounts</button></div>
</div>
<aside aria-live="polite" aria-atomic="true"><small>ILLUSTRATION ONLY</small><div id="msg"></div>
<div id="results"><p>Estimated monthly net benefit</p><strong id="net"></strong>
<dl><div><dt>Gross opportunity / month</dt><dd id="gross"></dd></div><div><dt>Total costs / month</dt><dd id="cost"></dd></div><div><dt>Break-even reduction</dt><dd id="be"></dd></div><div><dt>First-year net benefit</dt><dd id="year"></dd></div></dl>
<p id="detail"></p></div></aside></div>
<p class="note">This is an illustration, not a guaranteed result or a price offer. Figures stay in this page and are never sent to LitravaEnergies. Monthly amounts are rounded to the nearest kobo. Break-even rounds up to the next 0.01%.</p>
</div>`+menu('Explore Enterprise','data-dialog="enterprise"')+menu('Compare Plans','data-dialog="pricing"')],
 enterprise:['Enterprise  /  Coming Soon','Know what you ordered, received and paid for.',()=>'<p>Keep the suppliers you trust and your agreed terms. Where your contracts allow, discover new suppliers through LitravaEnergies and compare delivered prices for each site.</p>'+
  action('Estimate savings','savings')+menu('Compare Plans','data-dialog="pricing"')+
  explain('01   ·   Before ordering','Include freight and taxes when comparing quotes. Check site budgets and approval limits against your existing terms.')+
  explain('02   ·   At delivery','Record the litres accepted at each site and keep independent evidence of any shortfall.')+
  explain('03   ·   Before payment','Match invoices to receipts. Flag duplicates and follow credits through to finance sign-off. A flag alone proves neither fraud nor savings.')+
  explain('Planned buyer subscriptions','Business, Enterprise and Enterprise Plus would add controls and reporting. Basic buying stays free. Implementation and training are separate.')+
  menu('Review an invoice','data-dialog="audit"')+menu('Private network','data-dialog="network"')+menu('Compare energy costs','data-dialog="energy"')],
 about:['Platform preview','How it works',()=>'<p>LitravaEnergies is a proposed fuel procurement platform for Nigerian businesses and households. The proposed pilot covers prepaid diesel in eligible zones across Lagos State. Availability depends on the delivery site.</p>'+menu('Private network','data-dialog="network"')+menu('Gas roadmap','data-dialog="gas"')+explain('01   ·   Choose who to invite','Keep your usual supplier or request private quotes from eligible alternatives where your contract allows.')+explain('02   ·   Compare the full cost','Review the price per litre, delivery charge and arrival time together. You decide which offer to accept.')+explain('03   ·   Keep a record','Pay the independent supplier directly. Match delivery evidence with the invoice and flag discrepancies for review.')+menu('Explore Diesel','data-dialog="diesel"')+menu('Explore Fleet','data-dialog="petrol"')+menu('Explore Aviation','data-dialog="aviation"')],
 suppliers:['For independent suppliers','Bring your buyers. Join free at launch.',()=>'<p>Join free at launch. Bring your buyers, quote for eligible requests and keep your agreed terms. LitravaEnergies takes no commission.</p><p>Supplier checks still apply. Your customer pays you directly. In the proposed pilot, you propose service areas, minimum quantities and delivery fees for each area. You set the price and delivery window, invoice your customer and arrange transport.</p>'+explain('Bring existing customers','Invite a buyer to keep records under agreed terms. There is no fee for new or repeat business.')+explain('Quote privately','Choose whether to appear in discovery. Other suppliers cannot see your bid. The buyer chooses on cost, timing and eligibility.')+explain('Reconcile your invoices','Confirm payments and track disputed amounts separately. The platform would never guarantee a buyer’s debt.')+menu('Private network','data-dialog="network"')+menu('Become a Gas Supplier · Coming Soon','data-dialog="gasSell"')+menu('Explore Gas','data-dialog="gas"')+action('See the buyer’s view','quotes')],
 network:['Private accounts   /   Preview','Who would you bring?',()=>'<label class="demo-location">Choose a role<select id="direction"><option>Buyer inviting a supplier</option><option>Supplier inviting a buyer</option></select></label><div id="pathInfo" aria-live="polite"></div>'+
  explain('Private by default','Both sides confirm the relationship and choose what to share. Keep existing terms. All suppliers participate free. No invitations are sent here.')+
  explain('Management only','Record a purchase made elsewhere for reconciliation. This creates no new order. Only the buyer can request alternatives where the contract permits.')+menu('Review an invoice','data-dialog="audit"')],
 audit:['Enterprise   /   Fictional example','Where is the difference?',()=>'<p>10,000 L at ₦1,300/L. The supplier bills ₦13,000,000. Site receipts show 5,000 L and 4,500 L. Tax and delivery are excluded.</p><label class="demo-location">Evidence available<select id="relief"><option>Receipts and invoice</option><option>Direct payment confirmed</option><option>Credit applied after payment</option></select></label><div id="caseInfo" aria-live="polite"></div>'+menu('Private network','data-dialog="network"')],
 gas:['Gas   /   Service previews','Explore Gas',()=>'<p>Compare energy costs now. Commercial Gas services are planned and unavailable. No gas orders or introductions are possible. Independent suppliers would supply, deliver and invoice buyers directly. Try their fictional examples below. No registration or order is sent.</p>'+
  GasRoles.routes()+
  '<h3 class="group-label">Six proposed services</h3>'+
  [
  [
    "Bulk LPG Procurement",
    "Discover eligible suppliers and verified profiles. Invite an existing supplier or request private quotes. Compare delivered cost per kilogram, plan recurring purchases and reconcile deliveries with invoices."
  ],
  [
    "Gas Plant Management",
    "Review opening and closing stock across branches, detect discrepancies and reconcile daily sales with cash, payments and credit. Forecast stock depletion, review reorder timing and check profitability by plant."
  ],
  [
    "CNG Fleet Management",
    "Find eligible suppliers and stations, monitor consumption and compare petrol and CNG cost per kilometre for equivalent trips. Check refuelling evidence and reconcile fleet expenses."
  ],
  [
    "Industrial Gas Procurement",
    "Discover suppliers, manage contracts and compare tariffs with metered consumption for each billing period. Reconcile supplier invoices and report on purchasing and expenditure."
  ],
  [
    "Gas-to-Power",
    "Compare diesel and gas generator operating costs per measured kWh. Monitor consumption and explore independent providers for conversion feasibility assessments."
  ],
  [
    "Gas Demand Aggregation",
    "Voluntarily register compatible purchasing needs across sites. With specific, revocable consent, shared demand could inform supplier forecasts and collective purchasing. This preview collects nothing."
  ]
]
    .map(([label,detail])=>'<details><summary>'+label+'</summary><p>'+detail+'</p></details>').join('')+
  menu('Check a sample LPG invoice','data-dialog="gasCase"')+menu('Abuja natural gas research','data-dialog="abuja"')+menu('Prepare an interest note','data-dialog="interest"')+menu('Ask Litrava about gas','data-dialog="ask"')],
 abuja:['Abuja   /   Research only','Could gas work for your site?',()=>'<p>The AKK corridor is a research opportunity. Site connections, capacity, commercial access and an NNPC partnership are unconfirmed.</p>'+
  explain('Start with the supply route','Check whether a provider can serve a site by pipeline or delivered CNG. Distinguish metered pipeline gas, compressed natural gas (CNG), liquefied natural gas (LNG) and liquefied petroleum gas (LPG). Study industrial and commercial demand, fleet routes, independent providers and gas-to-power economics separately.')+
  explain('Assess the costs','Measure the same energy output or comparable vehicle trips. Include reliability, backup and conversion costs in a separate decision.')+
  explain('Control what you share','Participating in a study would not authorise introductions, demand sharing or purchases. No gas orders or supplier connections are available here.')+
  menu('Compare energy costs','data-dialog="energy"')+menu('Prepare an interest note','data-dialog="interest"')+menu('Gas roadmap','data-dialog="gas"')],
 interest:['Local draft   /   Gas research','Prepare an interest note',()=>GasPreview.note()],
 energy:['Energy comparison   /   Illustration','Compare energy costs',()=>GasPreview.calculator()+menu('Try the fleet and power examples','data-dialog="examples"')+menu('Gas roadmap','data-dialog="gas"')],
 gasCase:['LPG   /   Fictional example','Do the weights agree?',GasRoles.audit],
 examples:['Abuja   /   Research only','Energy examples',()=>'<p>Explore fictional figures. Prices and supply are unconfirmed for any specific site.</p><label class="demo-location">Choose an example<select id="analysisType"><option>Generator fuel cost per kWh</option><option>Fleet fuel cost per km</option><option>Missing meter reading</option></select></label><div id="energyResult" aria-live="polite"></div>'+
  explain('Before making a switch','Confirm availability, tariffs and reliability. Include conversion, financing, maintenance and backup costs in a separate investment review.')+menu('Gas roadmap','data-dialog="gas"')],
 faq:['LitravaEnergies' ,'Common questions',()=>questions.map(([q,a])=>'<details><summary>'+q+'</summary><p>'+a+'</p></details>').join('')],
 diesel:['Lagos State  /  Pilot preview','Diesel services',()=>
  '<p>Plan a purchase for your home, business or estate. The proposed pilot starts with prepaid orders in eligible areas.</p>'+
  explain('01   /   Find suppliers or invite your own','Ask for a shortlist by location, volume, timing and budget. Keep existing contracts and renewal dates. Compare private offers only where your terms allow.')+
  menu('Compare sample quotes','data-dialog="quotes"')+
  explain('02   /   Follow each order','Review approvals and supplier updates. Match delivered litres to meter tickets and invoices. Record quality concerns for independent review. Track balances and disputed charges.')+
  menu('Check a delivery','data-dialog="delivery"')+
  explain('03   /   Plan the next refill','Later tools could connect tank sensors, forecast refills, compare prices and estimate generator costs. Review unusual losses, set approval limits or coordinate group purchases with independent suppliers.')+
  menu('Estimate generator costs','data-dialog="generator"')+
  explain('For suppliers','Manage customers, private quotes, payment confirmations, receivables and performance. New credit would depend on approved partners.')+
  menu('Supplier guide','data-dialog="suppliers"')+menu('Ask LitravaEnergies','data-dialog="ask"')],
 delivery:['Diesel  /  Fictional delivery','Did the full order arrive?',()=>
  '<p>An estate ordered 600 L. Compare the recorded volume with the order before accepting the invoice.</p><label class="demo-location">Received quantity<select id="received"><option value="570">570 L</option><option value="600">600 L</option></select></label><div class="result" id="variance" aria-live="polite"></div><p class="fine">Volume and quality are separate checks. A meter ticket cannot certify fuel quality. This preview sends no claims or payments.</p>'+menu('All diesel services','data-dialog="diesel"')],
 generator:['Diesel  /  Future example','When should we reorder?',()=>
  '<p>A generator used 120 L over 10 hours and produced 400 kWh. Fuel cost ₦1,300/L. The tank now holds 600 L, including a 120 L reserve.</p><label class="demo-location">Expected use per day<select id="daily"><option value="120">120 L</option><option value="160">160 L</option></select></label><label class="tick"><input type="checkbox" id="validTank" checked>Complete, reliable meter and tank readings</label><div class="result" id="estimate" aria-live="polite"></div><p class="fine">Fictional usage and one-day delivery lead time. The estimate excludes maintenance and other costs. No automatic order.</p>'+menu('All diesel services','data-dialog="diesel"')],
 petrol:['Petrol · PMS  /  Planned','Fleet services',()=>
  '<p>Designed for company vehicles and drivers. Independent stations sell and dispense petrol. All examples are fictional.</p>'+
  explain('01   /   Keep your fuel cards','Import supported statements. Digitise receipts and odometer readings, then match each purchase to a driver and vehicle. Review cost per kilometre and monthly budgets.')+
  menu('Check a fleet report','data-dialog="fleet"')+
  explain('02   /   Review unusual charges','Compare the card debit with receipts, tank capacity and purchase history. Future integrations could add GPS, pump records and vehicle fuel readings.')+
  menu('Investigate a card charge','data-dialog="evidence"')+
  explain('03   /   Find a suitable station','Compare petrol prices, stock reports, card acceptance and the extra cost of a detour. Set fuel allowances and review reimbursement requests.')+
  menu('Compare two stations','data-dialog="stations"')+
  explain('Future integrations','Explore route planning, maintenance reminders, driver efficiency comparisons, fuel forecasts and accounting exports. Vouchers and bank-issued LitravaEnergies cards need separate approvals.')+
  menu('Ask about fleet spending','data-dialog="ask"')],
 evidence:['Petrol  /  Fictional evidence','Was fuel received?',()=>
  '<p>A card shows ₦60,000 for 50 L. The receipt agrees and the assigned vehicle was at the station. The tank started at 12 L.</p><label class="demo-location">Independent tank evidence<select id="sensor"><option value="none">No reliable reading</option><option value="12">12 L after the visit</option><option value="62">62 L after the visit</option></select></label><div id="risk" class="result" aria-live="polite"></div><p class="fine">The example assumes a tank that can hold 62 L and validated readings after the reporting window. A human reviewer must hear both parties. No automatic penalties.</p>'+menu('All fleet services','data-dialog="petrol"')],
 stations:['Petrol  /  Future example','Which stop costs less?',()=>
  '<p>For 40 L of petrol, A charges ₦1,200/L with an 8 km detour. B charges ₦1,220/L with a 1 km detour. Both accept the sample card.</p><label class="tick"><input type="checkbox" id="detour" checked>Estimate extra driving at ₦150/km</label><label class="tick"><input type="checkbox" id="stock" checked>B has a current stock confirmation</label><div id="trip" class="result" aria-live="polite"></div><p class="fine">Illustrative prices and distances. These estimates do not change a route or reserve fuel.</p>'+menu('All fleet services','data-dialog="petrol"')],
 quotes:['Diesel   /   Illustrative quotes','Compare delivered costs',()=>`
 <p>Choose a sample Lagos State site, starting with a hotel in Lekki. All prices and coverage are fictional.</p>
 <label class="demo-location">Delivery site<select id="zone"><option>Lekki Phase 1</option><option>Ikeja</option><option>Yaba</option><option>Epe</option><option>Badagry</option></select></label>
 <div class="fields"><label>Diesel volume<select id="litres">${[300,500,600,1000,1500].map(v=>'<option '+(v===600?'selected':'')+' value="'+v+'">'+v+' litres</option>').join('')}</select></label>
 <label>Arrival by · WAT<select id="deadline">${[12,13,14,15,17,18].map(v=>'<option '+(v===15?'selected':'')+' value="'+v+'">'+(v===12?12:v-12)+' pm</option>').join('')}</select></label></div>
 <div id="offers" aria-live="polite"></div><button class="reset" id="reset">Reset example</button>`+menu('All diesel services','data-dialog="diesel"')],
 fleet:['Petrol  /  Sample report','What did the fleet use?',()=>'<p>Proposed reporting for vehicles your business runs. This sample uses two full-tank readings and an existing card statement.</p>'+explain('Vehicle 07   ·   450 km travelled','Opening mileage 45,200 km. Closing mileage 45,650 km. The card shows purchases of 20 L and 30 L at ₦1,200/L between these readings.')+'<label class="tick"><input type="checkbox" id="full" checked>Both readings were taken at a full tank</label><div id="mileage" class="result" aria-live="polite"></div><p class="fine">A card charge alone cannot confirm fuel entered a vehicle. Any discrepancy needs human review.</p>'+menu('All fleet services','data-dialog="petrol"')],
 aviation:['Jet A-1   /   Research','Aviation services',()=>'<p>Three proposed stages for flight operators and their suppliers. The examples use fictional figures. No bookings or credit applications are available.</p>'+explain('01   /   Flight costs and reconciliation','Start at one Lagos airport. Match tickets to contracts and invoices, flag unusual charges and follow credits. Explore flight reports, contract reminders and accounting exports.')+menu('Review a sample invoice','data-dialog="air"')+explain('02   /   Private fuel procurement','After approval, ask for supplier options, check reported availability, compare private offers and route spend for budget approval. Operators retain their agreements.')+menu('Compare sample offers','data-dialog="avquote"')+explain('03   /   Multi-airport accounts','Review spending and payments by airport and currency. Approved partners could later offer buyer credit and supplier invoice financing.')+'<p class="fine">Authorised suppliers handle fuel and aircraft refuelling. Each airport and service needs separate approval.</p>'+menu('Return to diesel','data-go="0"')],
 avquote:['Jet A-1   /   Fictional offers','What changes the total?',()=>'<p>Compare 10,000 L at one airport. Both offers are in naira with zero tax in this example.</p><label class="tick"><input id="deferred" type="checkbox">Add ₦80,000 for deferred terms on B</label><div id="avtotals" aria-live="polite"></div><p class="fine">This example compares amounts only. Payment dates and eligibility need separate review. No offers have been requested.</p>'+menu('All aviation services','data-dialog="aviation"')],
 air:['Jet A-1  /  Sample reconciliation','Does the invoice match?',()=>'<p>A charter operator receives an invoice for 10,000 L at ₦1,500 per litre. Two delivery tickets account for 9,800 L.</p><div class="result" id="gap" aria-live="polite"></div><button class="primary" id="ticket">Include a missing 100 L ticket</button><p class="fine">A flagged amount needs review. A credit note and an applied credit are separate records.</p><div id="credit-note"></div>'+menu('All aviation services','data-dialog="aviation"')],
 ask:['Guided demo   /   No live AI','Ask LitravaEnergies',()=>'<p>Choose a sample question to preview the answers a buyer or supplier could receive.</p><div id="conversation" aria-live="polite"></div><div id="prompts"></div>']
};
function renderQuotes(){
 const l=+document.getElementById('litres').value, deadline=+document.getElementById('deadline').value;
 const zone=document.getElementById('zone').value;
 const sample={
  'Lekki Phase 1':[['A',1255,18000,14,300,1500],['B',1270,4000,13,300,1500],['C',1240,5000,17,300,1500]],
  Ikeja:[['A',1255,5000,14,500,1500],['B',1270,12000,13,300,1000]],
  Yaba:[['B',1270,6000,14,500,1000]],Epe:[],Badagry:[]
 }[zone] || [];
 const quotes=sample.filter(r=>l>=r[4] && l<=r[5]).map(([name,unit,fee,h])=>({name,unit,fee,h,total:l*unit+fee,late:h>deadline}));
 if(!quotes.length){
   const why=zone==='Epe'?'This sample zone is paused. Choose another site.':sample.length?'No supplier covers this volume. Try 600 litres.':'No eligible suppliers in this example. Choose another site.';
   document.getElementById('offers').innerHTML='<p class="result">'+why+'</p>';return
 }
 const usual=quotes.find(q=>q.name==='A'), sorted=quotes.sort((a,b)=>a.late-b.late||a.total-b.total||a.h-b.h), best=sorted[0];
 const outcome=best.late?'No offer meets the deadline. Try a later time.': 'Supplier '+best.name+' has the lowest on-time total.'+(usual&&!usual.late&&usual.total>best.total?' Potential price difference of '+money(usual.total-best.total)+' against your usual supplier.':'');
 document.getElementById('offers').innerHTML=sorted.map(q=>`<div class="offer ${q===best&&!q.late?'win':''}"><div><strong>Supplier ${q.name}${q.name==='A'?' · Usual':''}</strong><small>${money(q.unit)}/L + ${money(q.fee)} delivery</small></div><div><strong>${money(q.total)}</strong><small>${q.h-12} pm · ${q.late?'Too late':q===best?'Best fit':'On time'}</small></div></div>`).join('')+'<p class="result">'+outcome+'</p>';
}
const samples=[
 ['What happens when a trial or plan ends?','Paid tools end at the exact agreed time in WAT unless a confirmed renewal is effective. Free orders, records, supplier terms and open disputes continue. A pending transfer does not extend access.','Compare Plans','pricing'],
 ["Can you help me find a bulk LPG supplier?","Commercial matching is coming soon. Compare the fictional 20 t offers with the same delivery and measurement basis. You decide who to invite.","Compare sample offers","gasBuy"],
 ["Can I bring my existing gas supplier?","A proposed private invitation needs two confirmations. The existing agreement stays in place with no matching fee.","Review a supplier invitation","gasInviteSupplier"],
 ["Can I invite my existing gas customers?","The buyer would confirm its sites independently. An invitation shares no balance or customer list.","Review a buyer invitation","gasInviteBuyer"],
 ["How can I become a gas supplier?","Registration is unavailable. Review the proposed company, document, territory and product checks.","Explore supplier checks","gasSell"],
 ["How can I manage multiple LPG plants?","Review stock and target gaps for five fictional plants. Transfers and pending deliveries have different effects.","Explore branch reporting","gasManage"],
 ["When should I reorder gas?","The example at Ikeja suggests a review in 1.5 days. Confirm measured stock, reserve and lead time before deciding. No purchase is created.","Review Ikeja","gasManage"],
 ["Can you compare diesel and gas costs?","Use independent fuel inputs for the same measured electricity output. Include recurring costs on both sides.","Compare Energy Costs","energy"],
 ["Would CNG reduce my fleet expenditure?","Compare similar vehicles, loads and distances. Include detours, queues and backup fuel. Without route evidence the difference is unknown.","Review the fleet example","examples"],
 ["Can you review my gas invoice?","This preview accepts no uploads. Compare the fictional purchase order with independent weights, payments and the invoice.","Review the sample invoice","gasCase"],
 ["Can you identify delivery discrepancies?","The example shows 350 kg to investigate. Confirm records and tolerance before agreeing any adjustment.","Check the weight","gasCase"],
 ["Can my business access natural gas in Abuja?","Access is unconfirmed. A qualified provider would need to check the exact site and supply route.","Explore Abuja research","abuja"],
 ["How do I track outstanding customer payments?","Review direct payments against each customer invoice. Track agreed credit separately from overdue and disputed balances.","Review supplier accounts","gasSell"],
 ['How do I compare CNG with petrol?','Compare all fuel costs on similar routes and loads, divided by reliable distance readings.','Compare examples','examples'],
 ['Who can supply me?','Invite a trusted supplier or discover eligible alternatives by area, volume, deadline and payment terms where your contract allows. In this example Supplier B can deliver 600 L in Lekki by 1 pm. No suppliers have been contacted.','Compare quotes','quotes'],
 ['I received 570 L instead of 600 L.','That leaves 30 L to review. Keep the meter ticket and invoice together, then ask the supplier to check the difference. This preview cannot submit a case.','Read the FAQs','faq'],
 ['Can I bring my own customers?','Yes. A supplier could invite existing buyers to keep their agreed terms and record deliveries without a per-litre matching fee.','Supplier guide','suppliers'],
 ['Can you find Jet A-1 suppliers?','Private matching is a future option. The operator would specify an airport, volume, timing and payment terms. Only eligible suppliers allowed by its agreement could be considered. No enquiry has been sent.','Explore aviation','aviation'],
 ['When should we reorder diesel?','A forecast needs complete readings and a delivery lead time. Explore how changing the daily use affects the reserve date. No order is placed.','Try the estimate','generator'],
 ['Did Vehicle 07 receive the petrol?','A card charge alone cannot establish a refill. Review independent evidence and ask the driver and station for clarification.','Review evidence','evidence'],
 ['Can I keep my fuel cards?','The planned fleet service would accept existing statements and match them with mileage records. It would not control your cards.','Open sample report','fleet'],
 ['What does it cost?','Suppliers participate free with no commission. Basic buying is free. Companies can choose additional software for approvals, audit and reporting.','Compare Plans','pricing'],
 ['How much will we save?','Test the cost of software, setup and operations against your own assumptions. Only finance can confirm realised benefits.','Estimate savings','savings']
];
function open(name){
 const [group,title,body]=pages[name];
 document.getElementById('category').textContent=group;document.getElementById('panel-title').textContent=title;
 content.innerHTML=body(); if(!panel.open)panel.showModal();
 panel.dataset.view=name;
 if(name!=='pricing'&&window.location?.hash==='#pricing'&&location.protocol!=='file:')history.replaceState(null,'',location.pathname+location.search);
 if(name==='pricing'){
   const heading=document.getElementById('compare-heading');
   document.getElementById('compare-plans').onclick=()=>{heading.focus();heading.scrollIntoView({block:'start'})};
   if(window.location.protocol!=='file:'&&location.hash!=='#pricing') history.replaceState(null,'','#pricing');
 }
 if(name==='savings') mountSavings();
 panel.scrollTop=0;document.getElementById('panel-title').focus({preventScroll:true});
 const compare=(id,element,states)=>{
  const choice=document.getElementById(id);
  choice.onchange=()=>{document.getElementById(element).innerHTML=explain(...states[choice.selectedIndex])};choice.onchange()
 };
 if(name==='network')compare('direction','pathInfo',[
  ['Invite my supplier','Select a site and verify the contact. Both parties must agree before sharing.'],
  ['Invite my customer','The buyer chooses the sites. No balances, other customers or prices appear in an invitation.']]);
 if(name==='audit')compare('relief','caseInfo',[
  ['₦650,000 under review','Check the 500 L difference with the site and supplier. No payment has been confirmed.'],
  ['₦650,000 under review','₦12,350,000 paid directly. Keep the remaining amount in dispute and pause reminders on it.'],
  ['₦0 outstanding','Both parties applied a ₦650,000 credit to the remaining balance. No cash refund was made.']]);
 if(name==='gasCase') GasRoles.mountAudit(content);
 if(name==='energy') GasPreview.mountCalculator(content);
 if(Object.hasOwn(GasRoles.roles,name)) GasRoles.mount(name,content);
 if(name==='interest'||name.endsWith('Note')) GasPreview.mountNote(content);
 if(name==='examples')compare('analysisType','energyResult',[
  ['₦300 vs ₦186.67 per kWh','For the same 150,000 kWh, diesel at ₦45m and gas at ₦28m differ by ₦17m in fuel expense alone. This is an illustration, not a savings forecast.'],
  ['₦150 vs ₦120 per km','Two comparable 400 km trips cost ₦60,000 in petrol and ₦48,000 in CNG. Check that routes, loads and fuel records match.'],
  ['More evidence needed','Without metered output for the same period, cost per kWh cannot be compared.']]);
 if(name==='delivery'){
  const input=document.getElementById('received');
  input.onchange=()=>{const gap=600-Number(input.value);document.getElementById('variance').textContent=gap?gap+' L short. Keep the ticket and invoice together and ask the supplier to review the difference.':'The recorded quantity matches the order. Review the invoice and quality evidence separately.'};input.onchange()
 }
 if(name==='generator'){
  const daily=document.getElementById('daily'), valid=document.getElementById('validTank');
  const update=()=>{const days=(600-120)/Number(daily.value);
   document.getElementById('estimate').textContent=valid.checked?'12 L/hour · ₦390/kWh in fuel costs. At this rate the reserve is reached in '+days+' days. Review a refill in '+(days-1)+' days.':'Deliveries only. Check missing readings before estimating consumption, cost or refill dates.'};
  daily.onchange=valid.onchange=update;update()
 }
 if(name==='evidence'){
  const sensor=document.getElementById('sensor');
  sensor.onchange=()=>{document.getElementById('risk').textContent=({none:'Insufficient evidence. The charge and location alone cannot verify a refill.',12:'50 L difference. ₦60,000 under review. No loss or misconduct has been established.',62:'The 50 L increase supports the recorded purchase. Retain the supporting evidence.'})[sensor.value]};sensor.onchange()
 }
 if(name==='stations'){
  const detour=document.getElementById('detour'), stock=document.getElementById('stock');
  const update=()=>{const cost=detour.checked?150:0,a=40*1200+8*cost,b=40*1220+cost;
   document.getElementById('trip').textContent='A · '+money(a)+(stock.checked?' | B · '+money(b)+'. '+(detour.checked?'B costs an estimated ₦250 less including the detour.':'A costs ₦800 less at the pump. Driving costs excluded.'):' | B · Recheck required. Compare again once stock is confirmed.')};
  detour.onchange=stock.onchange=update;update()
 }
 if(name==='quotes'){
  for(const select of content.querySelectorAll('select'))select.onchange=renderQuotes;
  document.getElementById('reset').onclick=()=>{document.getElementById('zone').value='Lekki Phase 1';document.getElementById('litres').value='600';document.getElementById('deadline').value='15';renderQuotes()};renderQuotes()
 }
 if(name==='avquote'){
  const input=document.getElementById('deferred');
  input.onchange=()=>{
   const a=10000*1500+180000, b=10000*1510+30000+(input.checked?80000:0);
   document.getElementById('avtotals').innerHTML=explain('A · '+money(a),'₦1,500/L plus ₦180,000 service charge. Upfront.')+explain('B · '+money(b),'₦1,510/L plus ₦30,000 service charge.'+(input.checked?' Deferred payment fee of ₦80,000.':' Upfront.'))+'<p class="result">'+(a<b?'A':'B')+' costs '+money(Math.abs(a-b))+' less.</p>'
  };input.onchange()
 }
 if(name==='air'){
  const btn=document.getElementById('ticket');let extra=false;
  const update=()=>{let amount=extra?100:200;document.getElementById('gap').innerHTML='<strong>'+amount+' L to review · '+money(amount*1500)+'</strong><br>Invoice less '+(extra?'9,900':'9,800')+' L of supporting tickets.';btn.textContent=extra?'Remove the extra ticket':'Include a missing 100 L ticket';btn.setAttribute('aria-pressed',extra);document.getElementById('credit-note').innerHTML=extra?explain('Example follow-up','If the supplier issues a ₦150,000 credit note and applies ₦90,000, the outstanding credit is ₦60,000.'):''};
  btn.onclick=()=>{extra=!extra;update()};update()
 }
 if(name==='fleet'){
  const check=document.getElementById('full');check.onchange=()=>{document.getElementById('mileage').textContent=check.checked?'450 km ÷ 50 L = 9 km/L or 11.1 L per 100 km. ₦60,000 spent, equivalent to ₦133.33/km.':'50 L purchased. Add two verified full-tank readings to estimate consumption.'};check.onchange()
 }
 if(name==='ask'){
  samples.forEach(([q,a,cta,d])=>{
   const button=document.createElement('button');button.textContent=q;button.className='suggest';
   button.onclick=()=>{const answer=document.getElementById('conversation');answer.innerHTML=explain(q,a)+action(cta,d);answer.tabIndex=-1;answer.focus({preventScroll:true});panel.scrollTo(0,0)};
   document.getElementById('prompts').append(button)
  })
 }
}
document.addEventListener('click',e=>{const name=e.target.closest('[data-dialog]')?.dataset.dialog;if(name) open(name)});
function routePricing(){if(window.location?.hash==='#pricing')open('pricing')}
window.addEventListener('hashchange',routePricing);
routePricing();
panel.addEventListener('close',()=>{if(panel.open)return;if(location.hash==='#pricing'&&location.protocol!=='file:')history.replaceState(null,'',location.pathname+location.search);content.replaceChildren();delete panel.dataset.view});
panel.querySelector('.close').onclick=()=>panel.close();
panel.addEventListener('click',e=>{if(e.target===panel)panel.close()});
})();
