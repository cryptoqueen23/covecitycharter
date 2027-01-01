'use strict';
(function(root){
const statuses={'resolved':['Resolved within stated scope','Resuelto dentro del alcance indicado'],'insufficient-evidence':['Insufficient evidence','Evidencia insuficiente'],'not-evaluated':['Not evaluated','Sin evaluar']};
const normalize=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
function filter(records,city,query,status){const words=normalize(query).trim().split(/\s+/).filter(Boolean);return records.filter(x=>x.municipality===city&&(!status||x.status===status)&&words.every(w=>normalize(JSON.stringify(x)).includes(w)));}
function safeUrl(value){try{const u=new URL(value);return u.protocol==='https:'?u.href:null}catch{return null}}
if(typeof module!=='undefined')module.exports={filter,safeUrl};if(typeof document==='undefined')return;
const by=id=>document.getElementById(id), node=(tag,value)=>{const n=document.createElement(tag);n.textContent=value;return n};
const spanish=()=>document.documentElement.lang==='es', t=(a,b)=>spanish()?b:a;
let records=[],failed=0,ready=false;
function render(){const city=by('case-city').value, result=by('case-results');result.replaceChildren();const list=filter(records,city,by('case-query').value,by('case-status').value);
by('case-count').textContent=!ready?t('Loading investigations…','Cargando investigaciones…'):city!=='copperas-cove'?t('Research not yet loaded for this municipality.','Investigaciones aún no disponibles para este municipio.'):list.length+' '+t('matching investigations','investigaciones coincidentes')+(failed?' · '+failed+' '+t('failed to load','no se pudieron cargar'):'');
for(const x of list){const article=node('article','');article.className='panel';article.append(node('h3',x.id+' · '+(spanish()?x.es?.topic||x.topic:x.topic)),node('p',(statuses[x.status]||[x.status,x.status])[spanish()?1:0]));
const finding=spanish()?x.es?.finding||x.es?.scope:x.finding||x.scope;if(finding)article.append(node('p',finding));if(spanish())article.append(node('small','Resumen traducido; detalles y fuentes en inglés.'));
const detail=node('details','');detail.append(node('summary',t('Sources, missing evidence and next steps','Fuentes, evidencia faltante y próximos pasos')));
if(x.missing?.length){detail.append(node('h4',t('Missing evidence (English)','Evidencia faltante (inglés)')));const ul=node('ul','');for(const m of x.missing)ul.append(node('li',m));detail.append(ul)}
if(x.guidance)detail.append(node('h4',t('Advice before acting','Antes de actuar')),node('p',spanish()?x.es?.guidance||x.guidance:x.guidance));
const ul=node('ul','');for(const s of x.sources||[]){const li=node('li',''),url=safeUrl(s.url);if(url){const a=node('a',s.citation);a.href=url;li.append(a)}else li.textContent=s.citation;ul.append(li)}detail.append(node('h4',t('Source references','Referencias')),ul);article.append(detail);result.append(article)}}
for(const id of ['case-city','case-query','case-status'])by(id).addEventListener(id==='case-query'?'input':'change',render);
new MutationObserver(render).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
Promise.allSettled(Array.from({length:9},(_,i)=>fetch('municipalities/copperas-cove/investigations/CC-00'+(i+1)+'.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json()}))).then(all=>{records=all.filter(x=>x.status==='fulfilled').map(x=>x.value);failed=all.length-records.length;ready=true;render()});render();
})(typeof globalThis==='undefined'?this:globalThis);
