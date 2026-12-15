"""Embed source data and checked query results in an offline HTML viewer."""
import json
from model import ROOT, read


def render(data):
    queries = {}
    for p in sorted((ROOT / 'queries').glob('*.rq')):
        queries[p.stem] = {'query': p.read_text(encoding='utf-8'),
                           'rows': read('results/' + p.stem + '.csv')}
    payload = json.dumps({**data, 'queries': queries}, ensure_ascii=False, sort_keys=True,
                         separators=(',', ':')).replace('<', r'\u003c')
    return PAGE.replace('@@DATA@@', payload)


PAGE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<title>HQI · QKD requirements explorer</title>
<style>
*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,sans-serif;color:#172d3a;background:#f4f6f6}
header{background:#132d3f;color:white}header>div,main,nav,footer{max-width:1260px;margin:auto;padding:0 32px}
header>div{padding-top:24px;padding-bottom:22px;display:flex;justify-content:space-between;align-items:center;gap:16px}
h1,h2,h3,p{margin:0}h1,h2{font-family:Georgia,serif;font-weight:normal;line-height:1.22}
h1{font-size:clamp(28px,4vw,40px)}h2{font-size:31px;margin-bottom:9px}h3{font-size:18px;margin-bottom:8px}
.label,small{font-size:12px;font-weight:700;letter-spacing:1.2px;text-transform:uppercase}
header .label{color:#9ce1d6;margin-bottom:5px}header a{color:#e6f8fa;font-size:14px}
nav{display:flex;gap:22px;align-items:center;border-bottom:1px solid #ccd6db;margin-bottom:24px}
button,input,select{font:inherit;color:inherit;border-radius:6px}
input[type=search],select{border:1px solid #91a6b0;padding:9px 10px;width:100%;background:white;max-width:100%}
button{cursor:pointer;background:transparent;border:0;padding:0}
nav button{padding:14px 0;border-radius:0;border-bottom:3px solid transparent;font-size:15px;font-weight:600}
button:hover{color:#006254;text-decoration:underline}nav button[aria-pressed=true]{border-color:#007263;color:#006254}
*:focus-visible{outline:3px solid #ce7426;outline-offset:3px}
a{color:#00685b}main{display:grid;grid-template-columns:290px minmax(0,1fr);gap:34px}
aside{max-height:calc(100vh - 50px);overflow:auto;position:sticky;top:18px;align-self:start;padding:5px}
aside button{display:flex;align-items:baseline;justify-content:space-between;gap:8px;text-align:left;width:100%;padding:6px 9px;line-height:1.35;font-size:15px}
aside button[aria-pressed=true]{background:#164e50;color:white}aside small{display:block;margin:16px 0 3px 9px;color:#536975}
aside .tiny{padding:8px 0}aside button span{font-variant-numeric:tabular-nums;font-size:13px}
#detail{min-width:0}.label{color:#06665b;margin-bottom:5px}.muted,.tiny{color:#536975;font-size:14px}
.box,.item{background:white;border:1px solid #d4dfe4;border-radius:9px;margin:15px 0;padding:18px}
.box{padding:16px;background:#eaf0f1;border:0}.box.probe{background:#fff6e2;border-left:4px solid #c8831a}
.line{display:flex;align-items:center;flex-wrap:wrap;gap:8px;font-size:14px}
.badge{background:#e7f3ee;color:#125b51;border-radius:5px;padding:3px 7px;font-weight:600;font-size:13px}
button.badge{border:1px solid #b0d4c6}button.badge:hover{background:#d6eee7}
.context{background:#fcedd4;color:#764614}.item p{margin:9px 0}mark{background:#fbe5ad;color:inherit}
.line+.muted{margin:5px 0 12px}.controls{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:15px 0}
.controls>*{flex:1 1 175px}.controls label{display:flex;align-items:center;gap:5px;font-size:14px}
input[type=checkbox]{accent-color:#006253;width:17px;height:17px}.bar{border-top:1px solid #d7e1e4;padding:10px 0 0;margin-top:12px}
pre{padding:17px;background:#173345;color:#e0f3f2;border-radius:6px;overflow:auto;font:14px/1.65 monospace}
table{border-collapse:collapse;background:white;min-width:100%;font-size:14px;text-align:left}
th,td{border-bottom:1px solid #d2dde1;padding:7px 11px}th{background:#e0edef}.scroll{overflow:auto}
footer{padding-top:26px;padding-bottom:28px;font-size:13px;color:#536975}
@media(max-width:780px){header>div,main,nav,footer{padding-left:15px;padding-right:15px}
header>div{display:block}header a{display:inline-block;margin-top:12px}main{grid-template-columns:1fr;gap:19px}
aside{position:static;max-height:240px;border-bottom:1px solid #c9d6db}nav{gap:14px}nav button{font-size:14px}
h2{font-size:27px}.item{padding:13px}aside button{padding:8px}.line{overflow-wrap:anywhere}}
@media print{aside,nav,header a,.controls{display:none}main{display:block}.item,.box{break-inside:avoid}pre{white-space:pre-wrap}}
</style></head><body>
<header><div><div><div class="label">HQI &nbsp; / &nbsp; Quantum key distribution</div>
<h1>Requirements explorer</h1></div><a href="hqi.ttl" download>Download OWL / Turtle</a></div></header>
<nav aria-label="View"><button data-view="classes">25 subclasses</button>
<button data-view="prompts">47 prompts + 4 follow-ups</button>
<button data-view="queries">8 queries</button></nav>
<main><aside id="sidebar" aria-label="Selection"></aside><section id="detail" tabindex="-1"></section></main>
<footer>HQI research supplement &nbsp; · &nbsp; <a href="README.md">Methods and reproduction</a> &nbsp; · &nbsp;
<a href="links.csv" download>Annotation table</a> &nbsp; · &nbsp; <a href="results/covers.csv" download>Cover comparison</a></footer>
<script type="application/json" id="data">@@DATA@@</script>
<script>
'use strict';
const D=JSON.parse(document.getElementById('data').textContent),$=id=>document.getElementById(id);
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const facets={FR:'Functional requirements',QR:'Quality requirements',DC:'Design constraints',PR:'Performance requirements'};
const qnames=['Security and key rate','Mitigation candidates','Roles and stages','Support relations',
'Question links','Coverage gaps','Conflict expansion','Worked trace'];
let view='classes',topic='Security',query='01_conflict',scope='primary',filter='',role='',explicit=false,expand=false;
const cl=c=>D.classes[c].label;
function topicBtn(c){return '<button type="button" class="badge" data-topic="'+esc(c)+'">'+esc(cl(c))+'</button>'}
function navBtn(action,id,text,sel,n=''){return '<button type="button" data-'+action+'="'+esc(id)+'" aria-pressed="'+(sel===id)+'">'+esc(text)+'<span>'+n+'</span></button>'}
function side(){
 let html='';
 if(view==='classes'){
  html='<div class="tiny">Counts include explicit and contextual links to primary prompts in the revised mapping.</div>';
  for(const [f,label] of Object.entries(facets)){
   html+='<small>'+label+'</small>';
   for(const [k,r] of Object.entries(D.classes).filter(([k,r])=>r.facet===f).sort((a,b)=>a[1].label.localeCompare(b[1].label))){
    html+=navBtn('topic',k,r.label,topic,D.links.filter(m=>m.class===k).length)
   }
  }
 }
 if(view==='prompts'){
  html='<small>Instrument</small>'+navBtn('scope','primary','Primary prompts',scope,47)+navBtn('scope','follow-up','Follow-up occurrences',scope,4)+
  '<div class="tiny">The archive preserves original wording, including assumptions that warrant careful review before reuse.</div>';
 }
 if(view==='queries'){
  html='<small>SPARQL 1.1</small>';
  Object.keys(D.queries).forEach((id,i)=>html+=navBtn('query',id,(i+1)+'. '+qnames[i],query,D.queries[id].rows.length));
  html+='<div class="tiny">Each table reproduces the checked output of its accompanying SPARQL query.</div>';
 }
 $('sidebar').innerHTML=html;
}
function controls(){
 const roles=[...new Set(Object.values(D.items).flatMap(r=>r.roles.split(', ')))].sort();
 return '<div class="controls"><input id="filter" type="search" placeholder="Find a prompt or ID" aria-label="Search prompts" value="'+esc(filter)+'">'+
 '<select id="role" aria-label="Filter by role"><option value="">All stakeholder roles</option>'+
 roles.map(r=>'<option '+(role===r?'selected':'')+'>'+esc(r)+'</option>').join('')+'</select></div>'+
 (view==='classes'?'<div class="controls"><label><input type="checkbox" id="explicit" '+(explicit?'checked':'')+'> Explicit links only</label>'+
 '<label><input type="checkbox" id="expand" '+(expand?'checked':'')+'> Include one conflict step</label></div>':'')+
 '<div id="total" class="muted" aria-live="polite"></div><div id="cards"></div>';
}
function cards(){
 const also=new Set([topic]);
 if(expand) for(const r of D.relations){
  if(r.relation==='conflictsWith' && (r.from===topic||r.to===topic))also.add(r.from===topic?r.to:r.from);
 }
 const visible=Object.values(D.items).filter(r=>r.kind===(view==='classes'?'primary':scope)).filter(r=>
  (!role||r.roles.split(', ').includes(role))&&(r.id+' '+r.prompt).toLowerCase().includes(filter.toLowerCase())).sort((a,b)=>a.id.localeCompare(b.id));
 let html='',n=0;
 for(const item of visible){
  const maps=D.links.filter(m=>m.id===item.id);
  const link=maps.find(m=>m.class===topic&&(!explicit||m.basis==='explicit'))||maps.find(m=>also.has(m.class)&&(!explicit||m.basis==='explicit'));
  if(view==='classes'&&!link)continue;
  n++;
  let prompt=esc(item.prompt);
  if(view==='classes')prompt=prompt.replace(esc(link.cue),v=>'<mark>'+v+'</mark>');
  html+='<article class="item"><div class="line"><strong>'+esc(item.id)+'</strong><span class="muted">'+esc(item.section)+'</span></div>'+
   '<p>'+prompt+'</p><div class="muted">'+esc(item.roles)+' &nbsp; · &nbsp; '+esc(item.stage||'Follow-up')+'</div>'+
   '<div class="muted">Appendix D, ¶'+esc(item.source_paragraph)+(item.annex_row?' &nbsp; · &nbsp; Annex '+esc(item.annex_row):'')+'</div>';
  if(view==='classes'){
   html+='<div class="line bar"><span class="badge '+(link.basis==='context'?'context':'')+'">'+(link.basis==='context'?'Contextual':'Explicit')+'</span>'+
    (link.class!==topic?'<span>via '+esc(cl(link.class))+'</span>':'')+'<span>'+esc(link.interpretation)+'</span></div>';
  }
  if(maps.length)html+='<div class="line bar">'+maps.map(m=>topicBtn(m.class)).join('')+'</div>';
  html+='</article>';
 }
 $('total').textContent=n+' matching '+(n===1?'prompt':'prompts');
 $('cards').innerHTML=html;
}
function detail(){
 let html='';
 if(view==='classes'){
  const row=D.classes[topic],p=D.probes[topic];
  html='<div class="label">'+facets[row.facet]+'</div><h2>'+esc(row.label)+'</h2>'+
   '<div class="muted">hqi:'+esc(topic)+' &nbsp; · &nbsp; hqi:topic'+esc(topic)+'</div>';
  if(p)html+='<div class="box probe"><div class="label">'+esc(p.id)+' &nbsp; · &nbsp; Proposed extension</div><p>'+esc(p.proposed_probe)+'</p>'+
   '<div class="tiny">This new probe sits outside the original instrument and all coverage calculations.</div></div>';
  const edges=D.relations.filter(r=>r.from===topic||r.to===topic);
  if(edges.length) html+='<div class="box"><h3>Relations for review</h3>'+edges.map(r=>
    '<div class="line">'+topicBtn(r.from)+' <strong>'+esc(r.relation)+'</strong> '+topicBtn(r.to)+'</div>'+
    '<div class="muted">'+esc(r.interpretation)+' &nbsp; · &nbsp; '+esc(r.source)+'</div>').join('')+'</div>';
  html+='<h3 style="margin-top:20px">Candidate prompts</h3><p class="tiny">Highlighted words identify the source cue for each proposed question mapping.</p>'+controls();
 }
 if(view==='prompts'){
  html='<div class="label">Submitted Appendix D</div><h2>'+(scope==='primary'?'Primary prompts':'Follow-up occurrences')+'</h2>'+
   '<p class="tiny">Original question wording and role assignments accompany the revised topic links below.</p>'+controls();
 }
 if(view==='queries'){
  const out=D.queries[query],fields=Object.keys(out.rows[0]);
  html='<div class="label">Verified query outputs</div><h2>'+qnames[Object.keys(D.queries).indexOf(query)]+'</h2>'+
    '<div class="line"><a href="queries/'+query+'.rq" download>SPARQL file</a> · <a href="results/'+query+'.csv" download>CSV result</a></div>'+
    '<pre>'+esc(out.query)+'</pre><h3>'+out.rows.length+' result '+(out.rows.length===1?'row':'rows')+'</h3>'+
    '<div class="scroll"><table><thead><tr>'+fields.map(f=>'<th>'+esc(f)+'</th>').join('')+'</tr></thead><tbody>'+
    out.rows.map(row=>'<tr>'+fields.map(f=>'<td>'+esc(row[f])+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
 }
 $('detail').innerHTML=html;
 if(view!=='queries'){
  cards();
  $('filter').oninput=e=>{filter=e.target.value;cards()};
  $('role').onchange=e=>{role=e.target.value;cards()};
  if(view==='classes'){
   $('explicit').onchange=e=>{explicit=e.target.checked;cards()};
   $('expand').onchange=e=>{expand=e.target.checked;cards()};
  }
 }
}
function render(){
 document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===view));
 side();detail();
}
document.addEventListener('click',e=>{
 const btn=e.target.closest('button');if(!btn)return;
 const d=btn.dataset;
 if(d.view)view=d.view;
 if(d.topic){topic=d.topic;view='classes'}
 if(d.scope)scope=d.scope;
 if(d.query)query=d.query;
 role=filter='';explicit=expand=false;
 render();
 $('detail').focus({preventScroll:true});
 if(window.innerWidth<=780)$('detail').scrollIntoView({block:'start'});
 else window.scrollTo({top:0});
});
render();
</script></body></html>'''
