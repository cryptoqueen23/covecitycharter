'use strict';
(async function(){
const $=id=>document.getElementById(id);
const make=(tag,value)=>{const e=document.createElement(tag);e.textContent=value;return e};
try{
const r=await fetch('archive/wayback/index.json',{cache:'no-cache'});if(!r.ok)throw Error(r.status);
const d=await r.json(), records=Object.values(d.captures||{}).sort((a,b)=>a.timestamp.localeCompare(b.timestamp));
$('recovery-status').textContent=records.length+' captures / capturas · '+(d.last_attempt||'First run pending / Primera ejecución pendiente');
function render(){const q=$('recovery-search').value.toLowerCase();$('recovery-results').replaceChildren();for(const v of records.filter(v=>JSON.stringify(v).toLowerCase().includes(q))){const e=make('article','');e.className='panel';e.append(make('h3',v.timestamp.slice(0,8).replace(/^(....)(..)(..)$/,'$1-$2-$3')),make('p',v.original),make('p','Unreviewed candidate / Pendiente de revisión'),make('p','SHA-256: '+v.sha256));for(const [label,url] of [['Wayback capture',v.replay],['Preserved file / Archivo',v.path]]){if(typeof url==='string'&&(url.startsWith('https://web.archive.org/web/')||/^archive\/wayback\/[a-f0-9]{64}\.(pdf|bin)$/.test(url))){const a=make('a',label);a.href=url;e.append(a,make('p',''));}}$('recovery-results').append(e);}}
$('recovery-search').addEventListener('input',render);render();
for(const e of d.errors||[])$('recovery-errors').append(make('p',e.target+': '+e.error));
}catch(e){$('recovery-status').textContent='Recovery index unavailable / Índice no disponible';}
})();
