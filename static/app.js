const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const say=(t,bad)=>{$("msg").textContent=t;$("msg").className=bad?"bad":""};
const when=t=>new Date(t*1000).toLocaleString(undefined,{dateStyle:"medium",timeStyle:"short"});
const plural=(n,w)=>`${n} ${w}${n===1?"":"s"}`;
// "20 (1 wrong, 0:00)": penalty, wrong answers, minute of the accept
const pen=p=>p.wrong==null?"":p.time!=null?`${p.penalty} <span class="dim">(${plural(p.wrong,"wrong")}, ${p.time} min)</span>`:p.wrong?`<span class="dim">${plural(p.wrong,"wrong")}</span>`:"";

// Codeforces ranks: lower bound, title, color
const RANKS=[[3000,"Legendary Grandmaster","legend"],[2600,"International Grandmaster","red"],[2400,"Grandmaster","red"],
  [2300,"International Master","orange"],[2100,"Master","orange"],[1900,"Candidate Master","violet"],
  [1600,"Expert","blue"],[1400,"Specialist","cyan"],[1200,"Pupil","green"],[-Infinity,"Newbie","gray"]];
const rank=n=>RANKS.find(([lo])=>n>=lo);
const rc=n=>n==null?"–":`<span class="rt-${rank(n)[2]}" title="${rank(n)[1]}">${n}</span>`;  // a rating in its rank color
const hc=(h,n)=>`<span class="handle${n==null?"":` rt-${rank(n)[2]}`}">${esc(h)}</span>`;
// a rating change, from muted near 0 to full green (gain) or red (loss) at ±80 and beyond
const change=d=>`<span style="color:color-mix(in oklab,var(--${d>=0?"ok":"bad"}) ${Math.round(30+70*Math.min(1,Math.abs(d)/80))}%,var(--dim))">${d>=0?"+":"−"}${Math.abs(d)}</span>`;
const delta=(a,b)=>`${rc(a)} → ${rc(b)} (${change(b-a)})`;
const signed=n=>`${n<0?"−":"+"}${Math.abs(n)}`;
// what a performance is made of, e.g. "1758 for solves, +100 speed, −8 wrong answers"
const parts=p=>p?`${p.solves} for solves, ${signed(p.speed)} speed, ${signed(p.wrongs)} wrong answers`:"";
const shortDelta=(a,b)=>`${rc(a)}→${rc(b)} ${change(b-a)}`;
const day=t=>new Date(t*1000).toLocaleDateString(undefined,{dateStyle:"medium"});
const shortDay=t=>new Date(t*1000).toLocaleDateString(undefined,{month:"short",day:"numeric"});

async function api(path,body){
  const res=await fetch(path,body===undefined?undefined:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
  let data={};try{data=await res.json()}catch{}
  if(!res.ok) throw Error(data.error||"Request failed.");
  return data;
}

// ---------- play ----------
let ready=false,wasRound=false,shownHandle;
function render(s){
  if(!ready){
    for(const [v,t] of [["none","None (any topic)"],["random","Random theme"],...s.topics.map(t=>[t,t])]) $("topic").add(new Option(t,v));
    ready=true;
  }
  if(s.handle!==shownHandle){  // logged in or out
    shownHandle=s.handle;
    $("level").value=s.level||"";
    for(const n of ["profile","history","upsolve"]) $("n-"+n).hidden=!s.handle;
    if(!s.handle&&location.hash&&location.hash!=="#play") location.hash="#play";
  }
  $("who").hidden=!s.handle;
  if(s.handle) $("who").innerHTML=`${hc(s.handle,s.estimate)}${s.estimate?` ${rc(s.estimate)}`:""} <button id="logout">Log out</button>`;
  $("badge").textContent=s.todo?` (${s.todo})`:"";
  const r=s.round,l=s.last;
  if(wasRound&&!r&&s.level) $("level").value=s.level;  // round just ended: next level
  wasRound=!!r;
  $("login").hidden=!!s.handle;
  $("setup").hidden=!s.handle||!!r;$("round").hidden=!r;$("result").hidden=!s.handle||!l;
  if(r){
    $("clock").textContent=`${Math.floor(r.left/60)}:${String(r.left%60).padStart(2,"0")}`;
    $("info").textContent=`Level ${r.level}. Theme: ${r.topic||"none"}.${r.hard?" Hardcore mode.":""} Penalty: ${r.penalty}.`;
    $("list").innerHTML=r.problems.map((p,i)=>`<li><a href="${esc(p.url)}" target="_blank" rel="noopener">Problem ${"ABCD"[i]}</a><span>${pen(p)} <span class="ok">${p.solved?"Solved":""}</span></span></li>`).join("");
  }
  if(l) $("result").innerHTML=`<h2>${l.busted?"Wrong submission, round over":"Round over"}</h2><p>${l.solved}/4 solved${l.penalty!=null?`, penalty ${l.penalty}`:""}. ${l.hard?" Hardcore round: level and rating unchanged.":` Level ${l.from} is now ${l.to}.`}</p>`+
    (l.performance!=null?`<p>Performance ${rc(l.performance)} <span class="dim">(${parts(l.parts)})</span>. Estimated rating ${delta(l.estimate_before,l.estimate_after)}.</p>`:"")+(l.solved<4?`<p><a class="button" href="#upsolve">Upsolve</a></p>`:"");
}
async function call(path,body){
  try{render(await api(path,body));if(body!==undefined) say("")}catch(e){say(e.message,true)}
}
async function start(hard){
  $("start").disabled=$("start-hard").disabled=true;say("Picking problems…");
  await call("/api/start",{level:$("level").value,minutes:$("time").value,topic:$("topic").value,hard});
  $("start").disabled=$("start-hard").disabled=false;
}
$("start").onclick=()=>start(false);
$("start-hard").onclick=()=>start(true);
async function login(){
  $("login-btn").disabled=true;say("Checking the handle on Codeforces…");
  await call("/api/login",{handle:$("handle").value});
  $("login-btn").disabled=false;
}
$("login-btn").onclick=login;
$("handle").onkeydown=e=>{if(e.key==="Enter") login()};
$("who").onclick=e=>{if(e.target.id==="logout") call("/api/logout",{})};
$("check").onclick=()=>call("/api/check",{});
$("end").onclick=()=>{if(confirm("End the round now? Unsolved problems count as missed.")) call("/api/end",{})};

// ---------- history ----------
async function showHistory(){
  const box=$("v-history");
  try{
    const rounds=(await api("/api/history")).rounds;
    if(!rounds.length){box.innerHTML=`<p class="dim">No rounds yet. Finished rounds show up here.</p>`;return}
    const ak=rounds.filter(r=>r.solved===4&&!r.hard).length;
    const rows=rounds.map(r=>{
      const probs=r.problems.map((p,i)=>{
        const [cls,mark,label]=p.solved?["ok","✓","solved"]:p.upsolved?["up","↺","upsolved"]:["bad","✗","unsolved"];
        const tip=[`${"ABCD"[i]}. ${p.name}`,label];
        if(p.solved) tip.push(`penalty ${p.penalty} (${plural(p.wrong,"wrong")}, ${p.time} min)`);
        else if(p.wrong) tip.push(plural(p.wrong,"wrong"));
        if(p.typical!=null) tip.push(`took ${p.spent} min, typical at your rating ${p.typical}`);
        return `<a class="pb" href="${esc(p.url)}" target="_blank" rel="noopener" title="${esc(tip.join(" · "))}"><b class="${cls}">${mark}</b>${rc(p.rating)}</a>`;
      }).join("");
      const notes=[r.topic,r.hard&&(r.busted?"hardcore, busted":"hardcore")].filter(Boolean);
      return `<tr><td title="${esc(`${when(r.start)}, ${r.minutes} minutes`)}">${shortDay(r.start)}${notes.length?` <span class="dim">${esc(notes.join(", "))}</span>`:""}</td>
        <td>${r.level}${r.to&&!r.hard?`→${r.to}`:""}</td><td>${probs}</td><td class="num">${r.solved}/4</td>
        <td class="num">${r.penalty??"–"}</td><td class="num" title="${parts(r.parts)}">${r.performance==null?"–":`<span class="rt-${rank(r.performance)[2]}">${r.performance}</span>`}</td>
        <td>${r.estimate_after!=null?shortDelta(r.estimate_before,r.estimate_after):"–"}</td></tr>`;
    }).join("");
    box.innerHTML=`<p>${plural(rounds.length,"round")} played, ${ak} with all four solved. <span class="dim">Hardcore rounds don't count toward level or rating.</span> <span class="dim">Hover a problem for its name, penalty and pace, a performance for its parts, a date for the time.</span></p>
      <div class="card scroll"><table class="compact"><tr><th>Date</th><th>Level</th><th>Problems</th><th class="num">Solved</th>
      <th class="num">Pen.</th><th class="num">Perf.</th><th>Rating</th></tr>${rows}</table></div>`;
  }catch(e){say(e.message,true)}
}

// ---------- profile ----------
function graph(points){
  // estimated rating as a line and each round's performance as a dot, over rank-colored bands
  if(points.length<2) return `<p class="dim">Play a round to start the graph.</p>`;
  const W=1000,H=260,L=44,R=10,T=10,B=22;
  const vals=points.flatMap(p=>[p.estimate,p.performance]).filter(v=>v!=null);
  const lo=Math.floor((Math.min(...vals)-100)/100)*100,hi=Math.ceil((Math.max(...vals)+100)/100)*100;
  const x=i=>L+i*(W-L-R)/(points.length-1),y=v=>T+(hi-v)*(H-T-B)/(hi-lo);
  let svg="";
  const bounds=[...RANKS].reverse();
  bounds.forEach(([from,,c],i)=>{
    const to=i+1<bounds.length?bounds[i+1][0]:Infinity,a=Math.max(lo,from),b=Math.min(hi,to);
    if(a<b) svg+=`<rect x="${L}" width="${W-L-R}" y="${y(b)}" height="${y(a)-y(b)}" fill="var(--r-${c==="legend"?"red":c})" opacity=".13"/>`;
    if(from>lo&&from<hi) svg+=`<text x="${L-6}" y="${y(from)+4}" text-anchor="end">${from}</text><line x1="${L}" x2="${W-R}" y1="${y(from)}" y2="${y(from)}" stroke="var(--line)"/>`;
  });
  svg+=`<text x="${L-6}" y="${y(hi)+10}" text-anchor="end">${hi}</text><text x="${L-6}" y="${y(lo)}" text-anchor="end">${lo}</text>`;
  svg+=`<polyline fill="none" stroke="var(--fg)" stroke-width="2" points="${points.map((p,i)=>`${x(i)},${y(p.estimate)}`).join(" ")}"/>`;
  points.forEach((p,i)=>{
    const tip=`${when(p.t)}\nEstimated rating ${p.estimate}${p.performance!=null?`\nPerformance ${p.performance}`:""}`;
    if(p.performance!=null) svg+=`<circle cx="${x(i)}" cy="${y(p.performance)}" r="3.5" fill="none" stroke="var(--r-${rank(p.performance)[2]==="legend"?"red":rank(p.performance)[2]})" stroke-width="1.5"><title>${tip}</title></circle>`;
    svg+=`<circle cx="${x(i)}" cy="${y(p.estimate)}" r="4" fill="var(--r-${rank(p.estimate)[2]==="legend"?"red":rank(p.estimate)[2]})"><title>${tip}</title></circle>`;
  });
  svg+=`<text x="${L}" y="${H-6}">${day(points[0].t)}</text><text x="${W-R}" y="${H-6}" text-anchor="end">${day(points.at(-1).t)}</text>`;
  return `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Estimated rating over time">${svg}</svg>
    <p class="dim">Line: estimated rating after each round. Rings: that round's performance.</p>`;
}
async function showProfile(){
  try{
    const d=await api("/api/profile"),pct=(a,b)=>b?Math.round(100*a/b)+"%":"–";
    const est=d.estimate,stat=(k,v)=>`<div><dt>${k}</dt><dd>${v}</dd></div>`;
    $("v-profile").innerHTML=`<div class="grid"><section class="card">
      <p class="rank ${est!=null?`rt-${rank(est)[2]}`:"dim"}">${est!=null?rank(est)[1]:"Unrated"}</p>
      <h2 class="big">${hc(d.handle,est)}</h2>
      <p>Estimated rating: ${rc(est)} <span class="dim">(max ${rc(d.max_estimate)})</span><br>
      Codeforces rating: ${rc(d.cf_rating)}${d.cf_max_rating?` <span class="dim">(max ${rc(d.cf_max_rating)})</span>`:""}<br>
      Level: ${d.level??"–"}${d.max_level?` <span class="dim">(highest fully solved ${d.max_level})</span>`:""}</p></section>
    <section class="card"><dl class="stats">
      ${stat("Rounds",d.rounds)}${stat("All four solved",d.all_solved)}${stat("Problems solved",`${d.solved}/${d.tried} <span class="dim">${pct(d.solved,d.tried)}</span>`)}
      ${stat("Upsolved",d.upsolved)}${stat("Avg. penalty",d.avg_penalty??"–")}${stat("Avg. performance",rc(d.avg_performance))}
      ${stat("Best performance",d.best?`${rc(d.best.performance)} <span class="dim">${shortDay(d.best.t)}</span>`:"–")}${stat("Days played",d.days)}
      ${stat("Hardcore rounds",d.hardcore?`${d.hardcore} <span class="dim">${d.hardcore_survived} survived</span>`:0)}
    </dl></section></div>
    <section class="card">${graph(d.graph)}</section>
    <div class="grid">
      <section class="card"><h2>By problem rating</h2><table class="compact"><tr><th>Rating</th><th class="num">Solved</th><th class="num">Rate</th><th class="num">Avg. time</th></tr>
        ${d.by_rating.map(r=>`<tr><td>${rc(r.rating)}</td><td class="num">${r.solved}/${r.tried}</td><td class="num">${pct(r.solved,r.tried)}</td><td class="num">${r.avg_minutes!=null?r.avg_minutes+" min":"–"}</td></tr>`).join("")}</table></section>
      <section class="card"><h2>By tag</h2><table class="compact"><tr><th>Tag</th><th class="num">Solved</th><th class="num">Rate</th></tr>
        ${d.by_tag.map(r=>`<tr><td>${esc(r.tag)}</td><td class="num">${r.solved}/${r.tried}</td><td class="num">${pct(r.solved,r.tried)}</td></tr>`).join("")}</table></section>
    </div>`;
  }catch(e){say(e.message,true)}
}

// ---------- upsolve ----------
let lastUp={todo:[],done:0,checked:null},upBusy=false;
function drawUpsolve(checking){
  const d=lastUp,t=d.todo;
  let h=`<p>${t.length?`${plural(t.length,"problem")} left to upsolve.`:"Nothing left to upsolve."}${d.done?` ${d.done} already upsolved.`:""}</p>`;
  h+=`<p><button id="recheck"${checking?" disabled":""}>${checking?"Checking Codeforces…":"Check Codeforces for new solves"}</button> ${d.checked?`<span class="dim">Last checked ${when(d.checked)}.</span>`:""}</p>`;
  if(t.length) h+=`<div class="card"><table><tr><th>Problem</th><th class="num">Rating</th><th>Missed in</th></tr>`+t.map(p=>
    `<tr><td><a href="${esc(p.url)}" target="_blank" rel="noopener">${esc(p.name)}</a></td><td class="num">${rc(p.rating)}</td><td class="dim">${when(p.start)}, level ${p.level}</td></tr>`).join("")+`</table></div>`;
  else if(!d.checked) h+=`<p class="dim">Problems you miss in a round show up here until you solve them on Codeforces.</p>`;
  $("v-upsolve").innerHTML=h;
  $("recheck").onclick=refreshUpsolve;
}
async function refreshUpsolve(){
  if(upBusy) return;
  upBusy=true;drawUpsolve(true);
  try{lastUp=await api("/api/upsolve/refresh",{});say("")}catch(e){say(e.message,true)}
  drawUpsolve(false);upBusy=false;
}
async function showUpsolve(){
  try{lastUp=await api("/api/upsolve")}catch(e){say(e.message,true);return}
  drawUpsolve(false);
  refreshUpsolve();
}

// ---------- pages ----------
const views=["play","profile","history","upsolve"];
function route(){
  const v=views.includes(location.hash.slice(1))?location.hash.slice(1):"play";
  for(const n of views){
    $("v-"+n).hidden=n!==v;
    n===v?$("n-"+n).setAttribute("aria-current","page"):$("n-"+n).removeAttribute("aria-current");
  }
  say("");
  if(v==="history") showHistory();
  if(v==="profile") showProfile();
  if(v==="upsolve") showUpsolve();
}
addEventListener("hashchange",route);
async function poll(){await call("/api/state");setTimeout(poll,1000)}
route();poll();
