'use strict';
const $=id=>document.getElementById(id);
const labels={active:'En cours',waiting:'En attente',ok:'Terminée',failed:'Échec',expired:'Expirée',cancel:'Annulée',uncertain:'Incertaine',quarantine:'Quarantaine',recovered:'Bail récupéré',partial:'Trace partielle'};
const engine={idle:'Au repos',loading:'Chargement',inference:'Inférence',both:'Inférence + chargement',unknown:'Indisponible'};
const events={queue_entered:'Entrée en file',queue_admitted:'Admission',inference_started:'Début de génération',inference_completed:'Fin de traitement',probe_started:'Sonde lancée',probe_completed:'Sonde terminée',external_inference_detected:'Inférence externe',external_loading_detected:'Chargement externe',model_switch_requested:'Changement demandé',queue_cancelled:'Annulation',queue_expired:'Expiration',memory_pressure_detected:'Pression mémoire',retry_scheduled:'Nouvelle tentative prévue',inference_failed:'Échec',capacity_deferred:'Admission différée',uncertain:'Issue incertaine'};
const date=(t,short=false)=>new Date(t*1000).toLocaleString('fr-FR',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit',second:short?undefined:'2-digit'});
const time=t=>new Date(t*1000).toLocaleTimeString('fr-FR');
const duration=n=>!Number.isFinite(n)||n<0?'—':n<1?Math.round(n*1000)+' ms':n<60?n.toFixed(1).replace('.',',')+' s':Math.floor(n/60)+' min '+Math.floor(n%60)+' s';
const el=(tag,text,cls='')=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
const badge=s=>el('span',labels[s]||s,'badge '+s);
let hours=24,page=0,timer,seq=0,last=null;
for(const [key,name] of Object.entries(labels)) $('status').add(new Option(name,key));
const num=n=>n==null?'—':n.toLocaleString('fr-FR');
const who=r=>[r.app||'Non identifiée',r.agent].filter(Boolean).join(' · ');
function stats(d){
 for(const id of ['api','agent','app']){
  const sel=$(id), value=sel.value;
  const items=d.options[id];
  if(JSON.stringify(items)!==sel.dataset.items){
    sel.length=1;
    for(const name of items)sel.add(new Option(name,name));
    sel.add(new Option('Non renseigné','?'));
    if(value&&!items.includes(value)&&value!=='?')sel.add(new Option(value,value));
    sel.value=value;sel.dataset.items=JSON.stringify(items);
  }
 }
 $('stats').replaceChildren();
 const total={calls:0,success:0,incoming:0,outgoing:0,n_incoming:0,n_outgoing:0};
 function append(g){
  const tr=el('tr','');
  for(const name of ['api','app','calls','success','incoming','outgoing']){
   const td=el('td',name==='api'?g.api:name==='app'?(g.app||'Non identifiée'):num(g[name]));
   if(name==='incoming'||name==='outgoing'){
    const n=g['n_'+name];
    if(!n)td.textContent='—';
    else if(n<g.calls)td.append(el('small',' ('+n+'/'+g.calls+')'));
   }
   tr.append(td);
  }
  $('stats').append(tr);
 }
 const groups=new Map();
 for(const g of d.stats){
  if(!groups.has(g.api))groups.set(g.api,{...total,api:g.api,app:'Ensemble'});
  for(const k of Object.keys(total))groups.get(g.api)[k]+=g[k];
 }
 for(const g of groups.values()){
  append(g);
  for(const k of Object.keys(total))total[k]+=g[k];
  if($('split').checked)for(const item of d.stats.filter(item=>item.api===g.api)){
    append({...item,api:'↳'});$('stats').lastChild.className='sub';
  }
 }
 if(d.stats.length)append({...total,api:'Total',app:' '});
 $('meter').textContent=d.accounting?num(total.calls)+' appels avec route connue':'En attente de mesures';
 $('counts').textContent='Sommes des compteurs fournis par le moteur. — = non communiqué. Entre parenthèses, appels mesurés / appels observés. '+num(d.unattributed)+' traces sans route exclues.';
}
function details(r){
 $('identifier').textContent=r.id;
 $('steps').replaceChildren();
 const pair=(a,b)=>{const line=el('div','','bar');line.append(el('span',a),el('b',b));$('steps').append(line)};
 pair('Application',r.app||'Non identifiée');pair('Client API',r.client||'Non renseigné');pair('Agent déclaré',r.agent||'Non renseigné');pair('API',r.api||'—');pair('Résultat API',r.terminal||'—');pair('Tokens en entrée',num(r.incoming));pair('Tokens en sortie',num(r.outgoing));
 pair(r.model,labels[r.status]);pair('Tentatives',r.attempt);
 for(const [name,at] of Object.entries(r.steps||{}))pair(events[name]||name,date(at)+','+String(Math.floor(at*1000)%1000).padStart(3,'0'));
 $('detail').showModal();
}
function chart(d){
 const span=hours*3600/48, start=d.at-span*48,max=Math.max(1,...d.bins);
 $('start').textContent=date(start,true);$('end').textContent=date(d.at,true);
 const hint='Entrées en file · pic de '+Math.max(...d.bins);
 $('hint').textContent=hint;
 $('chart').replaceChildren();
 d.bins.forEach((v,i)=>{
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  const bar=document.createElementNS(svg.namespaceURI,'rect');
  const h=v?Math.max(3,100*v/max):1;
  bar.setAttribute('y',100-h+'%');bar.setAttribute('height',h+'%');bar.setAttribute('width','100%');bar.setAttribute('rx',2);
  if(!v)bar.setAttribute('opacity','.25');
  const msg=date(start+i*span,true)+' – '+date(start+(i+1)*span,true)+' · '+v;
  svg.setAttribute('aria-label',msg);svg.onpointerenter=()=>{$('hint').textContent=msg};svg.onpointerleave=()=>{$('hint').textContent=hint};
  svg.append(bar);$('chart').append(svg);
 });
}
function render(d){
 last=d;
 const e=d.engine,live=d.live,count=s=>live.filter(r=>r.status===s).length;
 $('connection').textContent=(+$('interval').value?'Direct · ':'Pause · ')+time(d.at);
 $('connection').className='pill '+(+$('interval').value?'ok':'');
 $('engine').textContent=engine[e.activity];
 $('resident').textContent=e.resident?.length?'En mémoire · '+e.resident.join(', '):'Aucun modèle identifié';
 const gb=n=>(n/1e9).toFixed(1).replace('.',',');
 $('memory').textContent=e.ceiling?gb(e.current)+' / '+gb(e.ceiling)+' Go':'—';
 $('gauge').hidden=!e.ceiling;$('gauge').value=e.ceiling?100*e.current/e.ceiling:0;
 $('waiting').textContent=count('waiting')+' en attente';$('active').textContent=count('active')+' en cours';
 $('quarantine').textContent=count('quarantine');
 $('live').replaceChildren();
 for(const r of live){
  const line=el('div','','bar'),btn=el('button',r.id.slice(0,12)+' ↗');
  btn.onclick=()=>details(d.rows.find(x=>x.id===r.id)||r);
  line.append(badge(r.status),el('b',who(r)),el('span',r.api||'—'),el('b',r.model),el('span',duration(d.at-r.first)),btn);$('live').append(line);
 }
 const warnings=[];
 if(e.activity==='unknown')warnings.push('Sonde oMLX indisponible.');
 if(count('quarantine'))warnings.push('Bail expiré à vérifier.');
 if(live.some(r=>r.status==='waiting'&&d.at-r.first>60))warnings.push('Attente supérieure à une minute.');
 $('notice').hidden=!warnings.length;$('notice').textContent=warnings.join(' ');
 for(const m of d.models)if(![...$('model').options].some(o=>o.value===m))$('model').add(new Option(m,m));
 $('total').textContent=d.total;$('ok').textContent=d.ok;$('p95').textContent=duration(d.p95);
 stats(d);chart(d);
 $('history').replaceChildren();
 for(const r of d.rows){
  const row=el('tr',''),s=r.steps,begin=s.queue_entered;
  const cell=x=>{const td=el('td','');td.append(x);row.append(td)};
  const ongoing=['active','waiting'].includes(r.status);
  cell(begin?date(begin):'—');cell(r.model);cell(badge(r.status));
  cell(duration((s.queue_admitted??(r.status==='waiting'?d.at:NaN))-begin));
  cell(duration((ongoing?d.at:r.last)-begin));
  const btn=el('button',r.id.slice(0,12)+' ↗');btn.title=r.id;btn.onclick=()=>details(r);cell(btn);
  $('history').append(row);
 }
 if(!d.rows.length){const tr=el('tr',''),td=el('td','Aucune requête pour cette sélection.');td.colSpan=8;tr.append(td);$('history').append(tr)}
 $('page').textContent='Page '+(page+1)+' sur '+Math.max(1,Math.ceil(d.total/25));$('prev').disabled=!page;$('next').disabled=(page+1)*25>=d.total;
 $('coverage').textContent='Première trace conservée le '+date(d.since)+' · Rétention 30 jours · Heures locales · Les filtres concernent uniquement l’historique. Une ligne correspond à un identifiant de file. Identités disponibles depuis l’activation du suivi. Les noms d’agents sont déclaratifs.';
}
async function refresh(){
 clearTimeout(timer);
 const n=++seq;
 try{
  const args=new URLSearchParams({hours,page,app:$('app').value,agent:$('agent').value,api:$('api').value,model:$('model').value,status:$('status').value,q:$('query').value.trim().toLowerCase()});
  const response=await fetch('/data?'+args,{cache:'no-store',signal:AbortSignal.timeout(8000)});
  if(!response.ok)throw Error();
  const d=await response.json();if(n!==seq)return;
  if(page>0&&page*25>=d.total){page=0;return refresh()}
  render(d);
 }catch{
  if(n!==seq)return;
  $('connection').textContent='Hors ligne';$('connection').className='pill bad';
  $('notice').hidden=false;$('notice').textContent='Mesures indisponibles.'+(last?' Dernière lecture le '+date(last.at):'');
 }finally{
  if(n===seq&&+$('interval').value)timer=setTimeout(refresh,+$('interval').value*1000);
 }
}
$('split').onchange=()=>{if(last)stats(last)};
$('close').onclick=()=>$('detail').close();
$('prev').onclick=()=>{page--;refresh()};$('next').onclick=()=>{page++;refresh()};
for(const b of $('period').children)b.onclick=()=>{hours=+b.dataset.hours;for(const opt of $('period').children)opt.setAttribute('aria-pressed',String(b===opt));page=0;refresh()};
for(const id of ['model','status','query','app','agent','api'])$(id).oninput=()=>{page=0;refresh()};
$('interval').onchange=refresh;
refresh();
