'use strict';
const byId = id => document.getElementById(id);
const count = n => n.toLocaleString('en-US');
const usd = (n, digits = 2) => n == null ? 'Unavailable' :
  n > 0 && n < 10 ** -digits ? '<$' + (10 ** -digits).toFixed(digits) :
  n.toLocaleString('en-US', {style:'currency', currency:'USD', maximumFractionDigits:digits});
const desktop = matchMedia('(min-width: 681px)');

function chart(data, compact = false) {
  const {total, baseline, ontology} = data;
  const width = compact ? 400 : 1160;
  const left = compact ? 20 : 245;
  const length = compact ? 360 : 740;
  const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
  const height = compact ? 330 : 320;
  svg.setAttribute('viewBox', '0 0 '+width+' '+height);
  svg.setAttribute('width',width);
  svg.setAttribute('height',height);
  svg.setAttribute('role','img');
  svg.setAttribute('aria-label', 'Medicare Part D matches out of '+total+' generic-offer names. Name matching '+baseline+', RxNorm '+ontology+'.');
  function add(type, attrs, content) {
    const el = document.createElementNS(svg.namespaceURI,type);
    Object.entries(attrs).forEach(([k,v]) => el.setAttribute(k,v));
    if (content !== undefined) el.textContent = content;
    svg.append(el);
  }
  function label(x,y,value,size,fill='#102e30',weight=400,anchor='start') {
    add('text',{x,y,fill,'font-family':'Arial, Helvetica, sans-serif','font-size':size,'font-weight':weight,'text-anchor':anchor},value);
  }
  add('rect',{width,height,fill:'#fff'});
  label(compact?20:36,39,'Medicare Part D · 2024',compact?17:20,'#102e30',700);
  label(compact?20:1124,compact?62:39,count(total)+' distinct Cost Plus generic names · Dec 2026',compact?13:16,'#485d5b',400,compact?'start':'end');
  for(let i=0;i<=4;i++){
    const x=left+length*i/4;
    if(!compact) add('line',{x1:x,x2:x,y1:92,y2:268,stroke:'#dfe7e3'});
    label(x,compact?304:81,i*25+'%',14,'#526462',400,compact&&i===0?'start':compact&&i===4?'end':'middle');
  }
  [['Name only',baseline,'#526d83'],['RxNorm',ontology,'#007663']].forEach(([name,n,color],i)=>{
    const y=(compact?124:108)+i*(compact?104:94);
    label(compact?20:36,compact?y-28:y+23,name,compact?18:22,'#102e30',700);
    label(compact?20:36,compact?y-9:y+48,count(n)+' matched',compact?14:16,'#526462');
    const bar={x:left,y,width:length,height:compact?38:54,rx:5};
    add('rect',{...bar,fill:'#edf1ee'});
    add('rect',{...bar,width:length*n/total,fill:color});
    label(width-(compact?20:36),compact?y-12:y+39,(100*n/total).toFixed(1)+'%',compact?28:36,color,700,'end');
  });
  if(!compact) label(36,298,'DoseTrace   /   Share of generic-offer medication names matched to Medicare Part D',15,'#526462');
  return svg;
}

function row(container, title, amount, note) {
  const div=document.createElement('div');
  div.className='row';
  const label=document.createElement('span');
  label.textContent=title;
  if(note){
    const sub=document.createElement('em');
    sub.textContent=note;
    label.append(sub);
  }
  const value=document.createElement('b');
  value.textContent=amount;
  div.append(label,value);
  byId(container).append(div);
}

function comparisons({quarters, fees, ndc}) {
  const ceiling = Math.ceil(Math.max(...quarters.flatMap(q=>q.slice(1))) / 5) * 5;
  byId('package-code').textContent=ndc;
  byId('quarter-bars').innerHTML=quarters.map(([q,ffs,mco,max])=>`
    <div class="quarter">
      <b>Q${q}</b>
      <div class="pair" style="--peak:${100*max/ceiling}%">
        <div style="--width:${100*ffs/ceiling}%"><span>Fee-for-service </span>${usd(ffs)}</div>
        <div style="--width:${100*mco/ceiling}%"><span>Managed care </span>${usd(mco)}</div>
      </div>
      <b class="peak"><span>NADAC max </span>${('$'+max.toFixed(5))}</b>
    </div>`).join('');
  const [eligible,...stages]=fees;
  byId('eligible').textContent=count(eligible);
  const labels=['Medication only','With dispensing','With dispensing + shipping'];
  byId('fee-bars').innerHTML=stages.map((n,i)=>{
    const pct=100*n/eligible;
    return `<div class="stage">
      <b>${labels[i]}</b>
      <div class="rail" style="--width:${pct}%"></div>
      <strong>${count(n)}</strong><b>${pct.toFixed(1)}%</b>
    </div>`;
  }).join('');
}

function render(d) {
  const [paired,thirty,ninety,crossed]=d.sizes;
  byId('paired').textContent=count(paired);
  byId('crossed').textContent=count(crossed);
  byId('duo').innerHTML=[thirty,ninety].map((n,i)=>`<article><small>${i?90:30} units · One order</small><strong>${(100*n/paired).toFixed(1)}%</strong><i style="--size:${100*n/paired}%"></i>${count(n)} of ${count(paired)} offers</article>`).join('');
  const {total, baseline, ontology, recovered, quantity, base, dispensing, shipping, nadac, medicaid} = d;
  if (!Number.isSafeInteger(total) || total<=0 ||
      ![baseline,ontology,recovered].every(n=>Number.isSafeInteger(n)&&n>=0&&n<=total) ||
      recovered>ontology || recovered>total-baseline || ontology-recovered>baseline ||
      !Number.isFinite(quantity) || quantity<=0 ||
      ![base,dispensing,shipping].every(n=>Number.isFinite(n)&&n>=0) ||
      ![nadac,medicaid].every(n=>n===null || (Number.isFinite(n)&&n>=0)) ||
      !['drug','ingredient','ndc','rx','unit','year'].every(k=>typeof d[k]==='string' && d[k].trim()))
    throw new Error('Check counts, identifiers, units and prices in evidence.json.');
  for(const k of ['ingredient','ndc','unit']) byId(k).textContent=d[k];
  for(const k of ['drug','year']) document.querySelectorAll('.'+k).forEach(el=>el.textContent=d[k]);
  byId('rx').textContent=/^\d+$/.test(d.rx)?'RxCUI '+d.rx:d.rx;
  byId('qty').textContent=String(quantity)+' '+d.unit;
  byId('recovered').textContent=count(recovered);
  const draw=()=>byId('chart').replaceChildren(chart(d,!desktop.matches));
  draw();
  desktop.addEventListener('change',draw);
  byId('export').onclick=()=>{
    const xml=new XMLSerializer().serializeToString(chart(d));
    const url=URL.createObjectURL(new Blob([xml],{type:'image/svg+xml;charset=utf-8'}));
    const link=document.createElement('a');
    link.href=url;
    link.download='dosetrace-match-coverage.svg';
    link.click();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
  };
  const delivered=base+dispensing+shipping;
  row('receipt','Medication',usd(base));
  row('receipt','Dispensing',usd(dispensing));
  row('receipt','Standard shipping',usd(shipping));
  row('receipt','Order total',usd(delivered));
  row('rates','Cost Plus before fees',usd(base/quantity,5));
  row('rates','Cost Plus delivered',usd(delivered/quantity,5),'Both fees spread across this order');
  row('rates','NADAC',usd(nadac,5),'Pharmacy acquisition · Dec 2026');
  row('rates','Medicaid share',usd(medicaid,5),'Gross reimbursement · '+d.year);
  comparisons(d);
  byId('status').hidden=true;
  document.querySelector('main').hidden=false;
}

fetch('evidence.json',{cache:'no-store'}).then(response=>{
  if(!response.ok) throw new Error('Waiting for web/evidence.json. Refresh once the file is available.');
  return response.json();
}).then(render).catch(error=>{
  byId('status').textContent=location.protocol==='file:'?'Serve the web directory over local HTTP to load evidence.json.':error.message;
});
