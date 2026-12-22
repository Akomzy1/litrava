// One public catalogue for desktop and mobile. Future rows never receive targets.
const ServiceMenus = (() => {
  const catalog = {
    diesel: {
      name:'Diesel',
      upcoming:['Find a Diesel Supplier','Place a Diesel Order','Track a Delivery','Request a Quality Check'],
      previews:[['Compare Diesel Quotes','quotes'],['Check a Delivery','delivery'],['Estimate Generator Costs','generator']]
    },
    gas: {
      name:'Gas',
      upcoming:GasRoles.paths.slice(0,3).map(([,label])=>label),
      previews:[[GasRoles.paths[3][1],'energy']]
    },
    fleet: {
      name:'Fleet',
      upcoming:['Manage My Fleet','Connect Existing Fuel Cards','Monitor Fuel Use Live','LitravaEnergies Fuel Cards'],
      previews:[['Review Fleet Mileage','fleet'],['Investigate a Card Charge','evidence'],['Compare Petrol Stations','stations']]
    },
    aviation: {
      name:'Aviation',
      upcoming:['Find a Jet A-1 Supplier','Request Private Quotes','Track Flight Costs','Manage Multiple Airports'],
      previews:[['Reconcile a Jet A-1 Invoice','air'],['Compare Jet A-1 Offers','avquote']]
    },
    enterprise: {
      name:'Enterprise',
      upcoming:['Audit & Financial Controls','Fuel Consumption Monitoring','Fraud Detection','AI & Business Intelligence','Integrations','Book a Demo'],
      previews:[['Enterprise Overview','enterprise'],['Procurement Management','network'],['Invoice Reconciliation','audit'],['Estimate Your Savings','savings']]
    },
    suppliers: {
      name:'For suppliers',
      upcoming:['Become a Supplier','Invite My Buyers','Submit Private Quotes','Track Receivables'],
      previews:[['Supplier Guide','suppliers'],['Preview a Buyer Invitation','buyerInvite']]
    }
  };
  const chevron='<svg aria-hidden="true" viewBox="0 0 16 16"><path d="m3 6 5 5 5-5"/></svg>';
  const arrow='<svg aria-hidden="true"><use href="#arrow"/></svg>';
  function dropdown(key) {
    const {name,upcoming,previews}=catalog[key];
    const pending=upcoming.map(label=>'<li class="service-pending"><span>'+label+'</span><span class="service-badge">Coming Soon</span></li>').join('');
    const actions=previews.map(([label,destination])=>'<li><button type="button" data-dialog="'+destination+'">'+label+arrow+'</button></li>').join('');
    if(key==='enterprise'){
      const ready=actions.match(/<li>.*?<\/li>/g);
      const future=pending.match(/<li .*?<\/li>/g);
      return '<div class="service-caption">Interactive previews</div><ul>'+ready.slice(0,3).join('')+future.slice(0,5).join('')+ready[3]+future[5]+'</ul>';
    }
    return (pending?'<ul aria-label="'+name+' upcoming services">'+pending+'</ul>':'')+
      (actions?
      '<div class="service-caption">'+(key==='gas'?'Calculator':'Interactive previews')+'</div>'+
      '<ul aria-label="'+name+' examples">'+actions+'</ul>':'');
  }
  function mobile() {
    return Object.entries(catalog).map(([key,entry])=>
      (key==='suppliers'?'<button class="menu-link mobile-price" data-dialog="pricing">Pricing'+arrow+'</button>':'')+
      '<details class="service-mobile" id="'+key+'-mobile" name="services"><summary>'+entry.name+chevron+'</summary>'+
      '<div class="service-list">'+dropdown(key)+'</div></details>').join('');
  }
  function mount(panel) {
    let current=null;
    function close(restore=false){
      if(!current)return;
      const {trigger,list}=current;
      current=null;
      list.hidden=true;
      trigger.setAttribute('aria-expanded','false');
      if(restore)trigger.focus({preventScroll:true});
    }
    function show(entry){
      close();
      current=entry;
      const {trigger,list}=entry;
      trigger.setAttribute('aria-expanded','true');
      list.hidden=false;
      list.scrollTop=0;
      list.style.removeProperty('--shift');
      const rect=list.getBoundingClientRect();
      list.style.maxHeight=Math.max(0,innerHeight-rect.top-12)+'px';
      const shift=Math.min(0,document.documentElement.clientWidth-16-rect.right)+Math.max(0,16-rect.left);
      list.style.setProperty('--shift',shift+'px');
    }
    // Move only between working actions. Pending rows never receive focus.
    function move(list,key){
      const buttons=Array.from(list.querySelectorAll('button'));
      const index=buttons.indexOf(document.activeElement);
      const down=key==='ArrowDown';
      const next=index===-1?(down?0:buttons.length-1):(index+(down?1:-1)+buttons.length)%buttons.length;
      buttons[next]?.focus();
    }
    const triggers=Object.keys(catalog).map(key=>document.getElementById(key+'-trigger'));
    for(const key of Object.keys(catalog)){
      const trigger=document.getElementById(key+'-trigger');
      const list=document.getElementById(key+'-list');
      const entry={trigger,list,container:trigger.parentElement};
      list.innerHTML=dropdown(key);
      trigger.addEventListener('click',()=>{
        if(current===entry)close();
        else show(entry);
      });
      entry.container.addEventListener('keydown',e=>{
        if(e.key==='Escape' && current===entry){e.preventDefault();close(true);return}
        if(['ArrowRight','ArrowLeft'].includes(e.key)){
          e.preventDefault();
          const next=triggers[(triggers.indexOf(trigger)+(e.key==='ArrowRight'?1:-1)+triggers.length)%triggers.length];
          const reopen=current===entry;
          next.focus();
          if(reopen)next.click();
          return;
        }
        if(!['ArrowDown','ArrowUp'].includes(e.key))return;
        e.preventDefault();
        if(current!==entry)show(entry);
        move(list,e.key);
      });
      list.addEventListener('click',e=>{if(e.target.closest('button'))close(true)});
    }
    function outside(e){
      if(current&&!current.container.contains(e.target))close();
    }
    document.addEventListener('click',outside);
    document.addEventListener('focusin',outside);
    document.addEventListener('keydown',e=>{if(e.key==='Escape' && current)close(true)});
    window.addEventListener('resize',()=>close());
    window.addEventListener('pagehide',()=>close());
    panel.addEventListener('click',e=>{
      const open=panel.querySelector('.service-mobile[open]');
      if(open&&!open.contains(e.target))open.open=false;
    });
    // Also handle engines that don't yet support mutually exclusive named details.
    panel.addEventListener('toggle',e=>{
      const section=e.target;
      if(!section.matches('details.service-mobile[open]'))return;
      for(const other of panel.querySelectorAll('details.service-mobile[open]')){
        if(other!==section)other.open=false;
      }
      const y=section.getBoundingClientRect().top-panel.getBoundingClientRect().top;
      if(section.contains(document.activeElement)&&document.activeElement.matches('button'))return;
      if(y<60 || y+section.offsetHeight>panel.clientHeight)panel.scrollTop+=y-60;
    },true);
    panel.addEventListener('keydown',e=>{
      const section=e.target.closest('.service-mobile');
      if(section&&['ArrowDown','ArrowUp'].includes(e.key)){
        e.preventDefault();
        section.open=true;
        move(section,e.key);
        return;
      }
      if(e.key!=='Escape')return;
      const active=panel.querySelector('.service-mobile[open]');
      if(active){
        e.preventDefault();active.open=false;active.querySelector('summary').focus();
      }
    });
  }
  return {catalog,dropdown,mobile,mount};
})();
