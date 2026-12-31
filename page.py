"""Turns a model into one animated reading page (docs/index.html). Standard library only."""
import json
import translate
from pathlib import Path
HERE = Path(__file__).resolve().parent
CSS = '''body{margin:0;font:18px/1.6 Arial,Helvetica,sans-serif;color:#1d2733;background:#fff}main{max-width:860px;margin:0 auto;padding:44px 20px 70px}
h1{font-size:clamp(29px,5vw,46px);line-height:1.14;margin:0 0 14px;color:#1f5fa8;text-wrap:balance}h2{font-size:clamp(23px,3vw,30px);line-height:1.25;margin:0 0 8px;text-wrap:balance}p{margin:8px 0 14px;max-width:68ch}a{color:#1f5fa8}
#bar{position:fixed;top:0;left:0;height:4px;width:100%;background:#d9730d;transform-origin:0 0;transform:scaleX(0)}section{padding:44px 0 0}.fig{min-height:400px}
details{border-left:4px solid #d9730d;padding:4px 0 4px 16px;margin:24px 0}summary{cursor:pointer;font-weight:bold}button{font:inherit;font-size:15px;color:#1f5fa8;background:none;border:1px solid #9db8d9;border-radius:5px;padding:5px 12px;cursor:pointer}button:hover{background:#f1f5fa}
label{display:block;margin:0 0 18px;max-width:520px}output{float:right;font-weight:bold}input{width:100%;accent-color:#1f5fa8}#ans{font-size:22px;border-left:4px solid #d9730d;padding-left:14px}
.wide{overflow-x:auto}table{border-collapse:collapse;font-size:15px;width:100%}td,th{text-align:left;vertical-align:top;padding:7px 12px 7px 0;border-bottom:1px solid #dde4ec}small{color:#52606d}
button,.dock{background:rgba(214,229,246,.45);-webkit-backdrop-filter:blur(16px) saturate(180%);backdrop-filter:blur(16px) saturate(180%);border:1px solid rgba(255,255,255,.8);box-shadow:inset 0 1px 1px #fff,0 0 0 1px rgba(31,95,168,.16),0 5px 18px rgba(31,95,168,.18);border-radius:999px}
button{min-height:44px;padding:8px 20px;font-weight:bold;color:#174a85;transition:transform .25s cubic-bezier(.3,1.6,.5,1),background .2s;touch-action:manipulation}button:hover{background:rgba(190,214,241,.6)}button:active{transform:scale(.94)}
.dock{position:fixed;z-index:9;left:50%;bottom:calc(14px + env(safe-area-inset-bottom));transform:translateX(-50%);display:flex;padding:5px}.dock a{position:relative;z-index:1;display:flex;align-items:center;min-height:44px;padding:0 17px;border-radius:999px;font-size:15px;font-weight:bold;color:#1d2733;text-decoration:none;white-space:nowrap}.dock a[aria-current]{color:#174a85}
.dock i{position:absolute;top:5px;bottom:5px;left:0;width:0;border-radius:999px;background:rgba(255,255,255,.75);box-shadow:0 1px 5px rgba(31,95,168,.25);transition:transform .4s cubic-bezier(.3,1.3,.5,1),width .4s}
main{padding-bottom:130px}section{scroll-margin-top:0}a:focus-visible,button:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid #d9730d;outline-offset:3px}
input[type=range]{height:44px;margin:0;touch-action:pan-y}
@media (max-width:420px){.dock a{padding:0 13px;font-size:14px}}@media (prefers-reduced-transparency:reduce){button,.dock{background:#e6eff9;-webkit-backdrop-filter:none;backdrop-filter:none}}@media (prefers-reduced-motion:reduce){button,.dock i{transition:none}}@media print{.dock{display:none}}
.ref{border-left:3px solid #1f5fa8;padding:.2rem 0 .2rem .9rem;margin:1rem 0}
@media (prefers-reduced-motion:no-preference){.js .ref{opacity:0;transform:translateX(-24px);transition:opacity .7s,transform .7s}.js .ref.on{opacity:1;transform:none}}
'''
JS = '''document.documentElement.classList.add('js');const refs=new IntersectionObserver(e=>e.forEach(q=>{if(q.isIntersecting)q.target.classList.add('on')}),{threshold:.2});document.querySelectorAll('.ref').forEach((q,i)=>{q.style.transitionDelay=(i%4)*.12+'s';refs.observe(q)});
const C=['#1f5fa8','#d9730d','#2e8b57','#7a7a7a'],still=matchMedia('(prefers-reduced-motion: reduce)').matches,$=i=>document.getElementById(i),cfg={responsive:true,displayModeBar:false};
const lay=(c,extra)=>Object.assign({height:400,margin:{l:64,r:12,t:34,b:56},font:{family:'Arial',size:14},legend:{orientation:'h',y:1.02,yanchor:'bottom',x:0},barmode:'group',hovermode:'x unified',xaxis:{title:{text:c.x},range:c.xr,type:c.bar?'category':'linear',automargin:true,...(c.bar?{tickangle:0}:{})},yaxis:{title:{text:c.y},range:c.yr,type:c.log?'log':'linear',...(c.log?{dtick:1}:{})}},extra||{});
// narrow screens: bar labels on several lines, and the 3D camera further away so that the axis names stay visible
const wrap=v=>innerWidth>760?v:v.replace(/(.{1,9})(\\s|$)/g,'$1<br>').replace(/<br>$/,''),far=()=>Math.min(2.2,Math.max(1,620/$('c3').clientWidth));
function frame(k,f){const c=S.chapters[k],t=c.traces.map((q,i)=>{const n=Math.max(1,Math.round(f*q.x.length));
  return c.bar?{type:'bar',name:q.name,x:q.x.map(wrap),y:q.y.map(v=>v*f),text:f<1?undefined:q.y.map(v=>v.toFixed(c.dec??2)),textposition:'outside',textfont:{size:innerWidth>760?14:c.traces.length>2?9:12},cliponaxis:false,marker:{color:C[i]}}:{mode:'lines',name:q.name,x:q.x.slice(0,n),y:q.y.slice(0,n),line:{color:C[i],width:3,dash:q.dash||'solid'}};});
  Plotly.react('c'+k,t,lay(c,{showlegend:c.traces.length>1}),cfg);}
function play(k){if(still)return frame(k,1);const a=performance.now();(function go(b){const f=Math.min(1,(b-a)/1500);frame(k,f);if(f<1)requestAnimationFrame(go);})(a);}
S.chapters.forEach((c,k)=>frame(k,still?1:.02));
const seen=new IntersectionObserver(e=>e.forEach(q=>{if(q.isIntersecting){seen.unobserve(q.target);play(+q.target.id.slice(1));}}),{threshold:.45});
S.chapters.forEach((c,k)=>{seen.observe($('c'+k));$('b'+k).onclick=()=>play(k);});
addEventListener('scroll',()=>{const d=document.documentElement;$('bar').style.transform='scaleX('+d.scrollTop/Math.max(1,d.scrollHeight-d.clientHeight)+')';},{passive:true});
const T=S.tool;function tool(){const i=+$('s0').value,j=+$('s1').value;[i,j].forEach((v,n)=>$('o'+n).textContent=T.s[n].v[v]+' '+T.s[n].unit);$('ans').textContent=T.text[i][j];
  Plotly.react('ct',[{mode:'lines',x:T.s[0].v,y:T.val.map(r=>r[j]),line:{color:C[0],width:3},hoverinfo:'x+y'},{mode:'markers',x:[T.s[0].v[i]],y:[T.val[i][j]],marker:{color:C[1],size:14},hoverinfo:'skip'}],lay(T,{showlegend:false,height:340}),cfg);}
['s0','s1'].forEach(i=>$(i).addEventListener('input',()=>{tool();dot();}));tool();
// the same results as a surface; the orange point follows the sliders
const full=s=>s.name+(s.unit?', '+s.unit:''),Z=T.val.map(r=>r.map(v=>v===null||v>T.yr[1]?null:v)),ax=t=>({title:{text:t,font:{size:12}},tickfont:{size:11}});
Plotly.newPlot('c3',[{type:'surface',x:T.s[1].v,y:T.s[0].v,z:Z,colorscale:[[0,'#dbe8f6'],[.5,'#6fa3d8'],[1,'#123e6e']],showscale:false,hovertemplate:T.s[1].name+' %{x} '+T.s[1].unit+'<br>'+T.s[0].name+' %{y} '+T.s[0].unit+'<br>%{z:.2f}<extra></extra>',contours:{z:{show:true,color:'#ffffff',width:1}}},{type:'scatter3d',mode:'markers',x:[0],y:[0],z:[0],marker:{size:7,color:C[1]},hoverinfo:'skip'}],
 {height:520,margin:{l:0,r:0,t:0,b:0},showlegend:false,font:{family:'Arial'},scene:{aspectmode:'cube',xaxis:ax(full(T.s[1])),yaxis:ax(full(T.s[0])),zaxis:ax(T.y),camera:{eye:{x:1.5*far(),y:-1.6*far(),z:.8*far()}}}},cfg);
function dot(){const i=+$('s0').value,j=+$('s1').value;Plotly.restyle('c3',{x:[[T.s[1].v[j]]],y:[[T.s[0].v[i]]],z:[[Z[i][j]]]},[1]);}dot();
function turn(){if(still)return;const a=performance.now();(function go(b){const f=Math.min(1,(b-a)/6000),w=-.82+f*2*Math.PI;Plotly.relayout('c3',{'scene.camera.eye':{x:2.2*far()*Math.cos(w),y:2.2*far()*Math.sin(w),z:.8*far()}});if(f<1)requestAnimationFrame(go);})(a);}
$('t3').onclick=turn;
let wide=innerWidth;addEventListener('resize',()=>{if(innerWidth===wide)return;wide=innerWidth;S.chapters.forEach((c,k)=>{if(c.bar)frame(k,1);});Plotly.relayout('c3',{'scene.camera.eye':{x:1.5*far(),y:-1.6*far(),z:.8*far()}});});
(()=>{const calm=matchMedia('(prefers-reduced-motion: reduce)').matches,at=q=>{const e=document.querySelector(q);if(!e)return;let h=e.closest('section')||e;if(h===e)while(h.parentElement&&h.parentElement.tagName!=='MAIN')h=h.parentElement;while(h.tagName!=='SECTION'&&h.tagName!=='H2'&&h.previousElementSibling)h=h.previousElementSibling;return h};
const stops=[['Charts','#c0'],['Try it','#s0'],['3D','#c3'],['Sources','.wide'],['Prices','#land'],['Try it','#cost'],['Programs','.cards'],['Good to know','#know']].map(([n,q])=>[n,at(q)]).filter(q=>q[1]);
const dock=document.createElement('nav');dock.className='dock';dock.setAttribute('aria-label','Parts of this page');const pill=document.createElement('i');dock.append(pill);
const links=stops.map(([n,e],k)=>{e.id=e.id||'part'+k;const a=document.createElement('a');a.href='#'+e.id;a.textContent=n;a.onclick=v=>{v.preventDefault();e.scrollIntoView({behavior:calm?'auto':'smooth'});history.replaceState(null,'',a.href)};dock.append(a);return a});document.body.append(dock);
let now=-1;const mark=()=>{let k=-1;stops.forEach((q,n)=>{if(q[1].getBoundingClientRect().top<innerHeight*.45)k=n});if(k===now)return;now=k;links.forEach((a,n)=>n===k?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'));pill.style.width=k<0?'0':links[k].offsetWidth+'px';if(k>=0)pill.style.transform=`translateX(${links[k].offsetLeft}px)`};
addEventListener('scroll',mark,{passive:true});addEventListener('resize',()=>{now=-2;mark()});mark();
const ct=document.getElementById('ct'),s0=document.getElementById('s0');if(ct&&ct.on&&s0)ct.on('plotly_click',v=>{const q=v.points.find(w=>w.curveNumber===0);if(q){s0.value=q.pointIndex;s0.dispatchEvent(new Event('input',{bubbles:true}))}});})();'''

def line(name, x, y, dash=None):
    r = lambda v: [None if w is None else round(float(w), 4) + 0.0 for w in v]; return dict(name=name, x=r(x), y=r(y), **({'dash': dash} if dash else {}))
def bars(name, x, y): return dict(name=name, x=list(x), y=[round(float(v), 4) + 0.0 for v in y])

def build(s):
    ch = ''.join(f'<section><h2>{c["h"]}</h2><p>{c["t"]}</p><div class="fig" id="c{k}" role="img" aria-label="Chart: {c["h"]}. {c["y"]}."></div><button id="b{k}" type="button">Play again</button></section>' for k, c in enumerate(s['chapters']))
    sl = ''.join(f'<label>{q["name"]} <output id="o{n}"></output><input id="s{n}" type="range" min="0" max="{len(q["v"]) - 1}" step="1" value="{q["start"]}"></label>' for n, q in enumerate(s['tool']['s']))
    link = lambda t: f'<a href="{t[1]}">{t[0]}</a>' if isinstance(t, tuple) else t
    rows = ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{link(c)}</td></tr>' for a, b, c in s['inputs'])
    refs = ''.join(f'<div class="ref"><b>{a}</b><br><a href="{u}">{w}</a><br><small>{d}</small></div>' for a, w, d, u in s['refs'])
    data = json.dumps({k: s[k] for k in ('chapters', 'tool')}, separators=(',', ':'), ensure_ascii=False)
    html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{s["title"]}</title><meta name="description" content="{s["lead"]}"><link rel="canonical" href="https://errajat060.github.io/solar-hydrogen-microgrid-sizing/"><meta property="og:type" content="article"><meta property="og:title" content="{s["title"]}"><meta property="og:description" content="{s["lead"]}"><meta property="og:url" content="https://errajat060.github.io/solar-hydrogen-microgrid-sizing/"><meta property="og:image" content="https://errajat060.github.io/energy-modelling-projects/previews/solar-hydrogen-microgrid-sizing.png"><meta name="twitter:card" content="summary_large_image">
<script src="https://cdn.plot.ly/plotly-3.0.1.min.js" charset="utf-8"></script><style>{CSS}</style></head><body><div id="bar"></div><main>
<h1>{s["title"]}</h1><p>{s["lead"]}</p><p><small>By <a href="https://github.com/errajat060">Rajat Kumar</a>, M.Sc. student in Power Engineering, BTU Cottbus-Senftenberg. I built this small model to learn the topic. The inputs are made up and I have not checked it against measurements.</small></p>
<details><summary>Guess first: {s["guess"][0]}</summary><p>{s["guess"][1]}</p></details>
{ch}<section><h2>Try it yourself</h2><p>{s["tool"]["t"]}</p>{sl}<p id="ans" aria-live="polite"></p><div class="fig" id="ct" role="img" aria-label="Chart of your slider choice. {s["tool"]["y"]}."></div></section>
<section><h2>All results in 3D</h2><p>This surface shows all slider settings at once. You can drag it around. The orange point is your current setting.</p><div id="c3" role="group" aria-label="3D chart of all slider combinations" style="height:520px"></div><button id="t3" type="button">Turn once</button></section>
<section><h2>Input values and where they come from</h2><div class="wide"><table><tr><th>Input</th><th>Value</th><th>Source</th></tr>{rows}</table></div></section>
<section><h2>Whose work inspired this</h2><p>{s["thanks"]}</p>{refs}</section>
<section><h2>What the model leaves out</h2><p>{s["limits"]}</p><p>I made this on my own, outside my courses. Nobody has peer reviewed it and it is not a university publication, so please do not use it for design or investment decisions.</p>
<p><a href="https://github.com/errajat060/{s["repo"]}">Code and references</a> · <a href="https://errajat060.github.io/energy-modelling-projects/">All projects and case studies</a> · <a href="https://www.linkedin.com/in/rajat-k-914028201/">LinkedIn</a> · <a href="https://www.researchgate.net/profile/Rajat-Kumar-88">ResearchGate</a> · <a href="https://orcid.org/0009-0009-8115-8099">ORCID</a></p><small>Text, figures and code: MIT licence.</small></section>
</main><script>const S={data};
{JS}</script></body></html>'''
    (HERE/'docs').mkdir(exist_ok=True); translate.write(html, s["repo"], HERE/'docs'); print('docs/index.html', round(len(html)/1e3), 'kB')
