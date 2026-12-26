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
const profileOf=h=>`#profile/${encodeURIComponent(h)}`;
const hl=(h,n)=>`<a href="${esc(profileOf(h))}" title="Open ${esc(h)}'s profile" class="handle${n==null?"":` rt-${rank(n)[2]}`}">${esc(h)}</a>`;  // a handle that opens its profile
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
let ready=false,wasRound=false,shownHandle,deadline=null;  // deadline: when the open round ends, by this clock
function render(s){
  if(!ready){
    for(const [v,t] of [["none","None (any topic)"],["random","Random theme"],...s.topics.map(t=>[t,t])]) $("topic").add(new Option(t,v));
    ready=true;
  }
  if(s.handle!==shownHandle){  // logged in or out
    shownHandle=s.handle;
    $("level").value=s.level||"";
    for(const n of ["group","profile","history","upsolve"]) $("n-"+n).hidden=!s.handle;
    if(!s.handle&&location.hash&&location.hash!=="#play") location.hash="#play";
  }
  $("n-roadmap").hidden=!s.roadmap||!s.handle;
  $("who").hidden=!s.handle;
  if(s.handle) $("who").innerHTML=`${hl(s.handle,s.estimate)}${s.estimate?` ${rc(s.estimate)}`:""} <button id="logout">Log out</button>`;
  $("badge").textContent=s.todo?` (${s.todo})`:"";
  const r=s.round,l=s.last;
  if(wasRound&&!r&&s.level) $("level").value=s.level;  // round just ended: next level
  wasRound=!!r;
  $("login").hidden=!!s.handle;
  $("setup").hidden=!s.handle||!!r;$("round").hidden=!r;$("result").hidden=!s.handle||!l;
  deadline=r?Date.now()+r.left*1000:null;
  if(r){
    drawClock();
    $("info").textContent=`Level ${r.level}. Theme: ${r.topic||"none"}.${r.hard?" Hardcore mode.":""} Penalty: ${r.penalty}.`;
    $("list").innerHTML=r.problems.map((p,i)=>`<li><a href="${esc(p.url)}" target="_blank" rel="noopener">Problem ${"ABCD"[i]}</a><span>${pen(p)} <span class="ok">${p.solved?"Solved":""}</span></span></li>`).join("");
  }
  if(l) $("result").innerHTML=`<h2>${l.busted?"Wrong submission, round over":"Round over"}</h2><p>${l.solved}/4 solved${l.penalty!=null?`, penalty ${l.penalty}`:""}. ${l.hard?" Hardcore round: level and rating unchanged.":` Level ${l.from} is now ${l.to}.`}</p>`+
    (l.performance!=null?`<p>Performance ${rc(l.performance)} <span class="dim">(${parts(l.parts)})</span>. Estimated rating ${delta(l.estimate_before,l.estimate_after)}.</p>`:"")+(l.solved<4?`<p><a class="button" href="#upsolve">Upsolve</a></p>`:"");
}
function drawClock(){
  const left=Math.max(0,Math.round((deadline-Date.now())/1000));
  $("clock").textContent=`${Math.floor(left/60)}:${String(left%60).padStart(2,"0")}`;
  return left;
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
async function showProfile(handle){
  try{
    const d=await api("/api/profile"+(handle?"?handle="+encodeURIComponent(handle):"")),pct=(a,b)=>b?Math.round(100*a/b)+"%":"–";
    const est=d.estimate,stat=(k,v)=>`<div><dt>${k}</dt><dd>${v}</dd></div>`;
    $("v-profile").innerHTML=`<div class="grid"><section class="card">
      <p class="rank ${est!=null?`rt-${rank(est)[2]}`:"dim"}">${est!=null?rank(est)[1]:"Unrated"}</p>
      <h2 class="big">${hc(d.handle,est)} <a class="cf" href="https://codeforces.com/profile/${encodeURIComponent(d.handle)}" target="_blank" rel="noopener" title="Open ${esc(d.handle)} on Codeforces"><img src="/static/codeforces.png" alt="Codeforces profile"></a></h2>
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

// ---------- group ----------
const ago=t=>{const m=Math.max(0,Math.round((Date.now()/1000-t)/60));return m<60?`${m} min ago`:m<1440?`${Math.round(m/60)} h ago`:`${plural(Math.round(m/1440),"day")} ago`};
const share=(a,b)=>b?Math.round(100*a/b)+"%":"–";
function groupGraph(members,color){
  // everyone's estimated rating over time, each line named at its end
  const lines=members.filter(m=>m.graph.length>1);
  if(!lines.length) return `<p class="dim">The graph starts after the first round.</p>`;
  const W=1000,H=300,L=44,R=170,T=12,B=24,all=lines.flatMap(m=>m.graph);
  const t0=Math.min(...all.map(p=>p.t)),t1=Math.max(...all.map(p=>p.t),t0+1),v=all.map(p=>p.estimate);
  const lo=Math.floor((Math.min(...v)-50)/100)*100,hi=Math.ceil((Math.max(...v)+50)/100)*100;
  const x=t=>L+(t-t0)/(t1-t0)*(W-L-R),y=e=>T+(hi-e)*(H-T-B)/(hi-lo),step=hi-lo>800?200:100;
  let svg="";
  for(let e=lo;e<=hi;e+=step) svg+=`<line x1="${L}" x2="${W-R}" y1="${y(e)}" y2="${y(e)}" stroke="var(--line)"/><text x="${L-6}" y="${y(e)+4}" text-anchor="end">${e}</text>`;
  let floor=-Infinity;  // keeps the names from overlapping
  for(const m of [...lines].sort((a,b)=>b.graph.at(-1).estimate-a.graph.at(-1).estimate)){
    const c=color(m.handle),end=m.graph.at(-1),ly=Math.max(y(end.estimate)+4,floor+16);floor=ly;
    svg+=`<polyline fill="none" stroke="${c}" stroke-width="2" stroke-linejoin="round" points="${m.graph.map(p=>`${x(p.t)},${y(p.estimate)}`).join(" ")}"/>`;
    svg+=m.graph.map(p=>`<g><title>${esc(m.handle)}\n${when(p.t)}\nEstimated rating ${p.estimate}</title><circle cx="${x(p.t)}" cy="${y(p.estimate)}" r="4" fill="${c}" stroke="var(--panel)" stroke-width="2"/><circle cx="${x(p.t)}" cy="${y(p.estimate)}" r="12" fill="transparent"/></g>`).join("");
    svg+=`<line x1="${x(end.t)+7}" y1="${y(end.estimate)}" x2="${W-R+14}" y2="${ly-4}" stroke="${c}" opacity=".5"/><a href="${esc(profileOf(m.handle))}"><text class="name" x="${W-R+18}" y="${ly}">${esc(m.handle)}</text></a>`;
  }
  svg+=`<text x="${L}" y="${H-6}">${day(t0)}</text><text x="${W-R}" y="${H-6}" text-anchor="end">${day(t1)}</text>`;
  return `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Estimated rating of each member over time">${svg}</svg>`;
}
function drawGroup(d){
  if(!d.members.length){$("v-group").innerHTML=`<p class="dim">Nobody has played yet. Everyone who starts a round shows up here.</p>`;return}
  const names=d.members.map(m=>m.handle).sort(),color=h=>names.indexOf(h)<3?`var(--s${names.indexOf(h)+1})`:"var(--dim)";
  const swatch=h=>`<i class="swatch" style="background:${color(h)}"></i>`,est=Object.fromEntries(d.members.map(m=>[m.handle,m.estimate]));
  const who=h=>hl(h,est[h]);
  const playing=d.playing.length?`<section class="card"><h2>Playing now</h2>${d.playing.map(p=>`<p>${who(p.handle)}: level ${p.level}${p.topic?`, ${esc(p.topic)}`:""}${p.hard?", hardcore":""}. ${p.solved}/4 solved, ${Math.ceil(p.left/60)} min left.</p>`).join("")}</section>`:"";
  const table=`<table class="compact"><tr><th>Member</th><th class="num">Est. rating</th><th class="num">Level</th><th class="num">Rounds</th><th class="num">Last 7 days</th><th class="num">Solved</th><th class="num">Rate</th><th class="num">Upsolved</th><th>Last round</th></tr>
    ${d.members.map(m=>`<tr><td>${swatch(m.handle)}${who(m.handle)}</td><td class="num">${rc(m.estimate)}</td><td class="num">${m.level??"–"}</td><td class="num">${m.rounds}</td><td class="num">${m.week}</td><td class="num">${m.solved}/${m.tried}</td><td class="num">${share(m.solved,m.tried)}</td><td class="num">${m.upsolved}</td><td class="dim">${m.last?ago(m.last):"–"}</td></tr>`).join("")}</table>`;
  const cell=v=>v?`<td class="num" style="background:color-mix(in oklab,var(--heat) ${Math.round(45*v.solved/v.tried)}%,transparent)">${share(v.solved,v.tried)} <span class="dim">${v.solved}/${v.tried}</span></td>`:`<td class="num dim">–</td>`;
  const tags=`<table class="compact"><tr><th>Topic</th>${names.map(n=>`<th class="num">${esc(n)}</th>`).join("")}<th class="num">Together</th><th></th></tr>
    ${d.tags.map(t=>`<tr><td>${esc(t.tag)}</td>${names.map(n=>cell(t.by[n])).join("")}<td class="num">${share(t.solved,t.tried)}</td><td>${t.weak?`<span class="bad">▼ weak</span>`:""}</td></tr>`).join("")}</table>`;
  const recent=`<table class="compact"><tr><th>When</th><th>Member</th><th class="num">Level</th><th class="num">Solved</th><th class="num">Perf.</th><th>Rating</th></tr>
    ${d.recent.map(r=>`<tr><td title="${esc(when(r.start))}">${ago(r.start)}</td><td>${who(r.handle)}</td><td class="num">${r.level}</td><td class="num">${r.solved}/4${r.hard?` <span class="dim">hardcore</span>`:""}</td><td class="num">${rc(r.performance)}</td><td>${r.estimate_after!=null?shortDelta(r.estimate_before,r.estimate_after):"–"}</td></tr>`).join("")}</table>`;
  $("v-group").innerHTML=`${playing}<section class="card"><h2>Members</h2><div class="scroll">${table}</div></section>
    <section class="card"><h2>Estimated rating</h2><div class="scroll">${groupGraph(d.members,color)}</div></section>
    <section class="card"><h2>Topics</h2><p class="dim">Share of problems solved in rounds. ▼ weak: everyone who has tried it at least twice solves less than half.</p><div class="scroll">${tags}</div></section>
    <section class="card"><h2>Recent rounds</h2><div class="scroll">${recent}</div></section>`;
}
async function showGroup(){
  try{
    drawGroup(await api("/api/group"));
    drawGroup(await api("/api/group/refresh",{}));  // scores rounds that ended while their player was away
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

// ---------- roadmap ----------
let road=null;
const openUnits=new Set();  // unit numbers unfolded in the list, kept across redraws
const dm=s=>new Date(s+"T00:00").toLocaleDateString(undefined,{month:"short",day:"numeric"});
const daysTo=(a,b)=>Math.round((new Date(b+"T00:00")-new Date(a+"T00:00"))/864e5);
const link=p=>p.url?`<a href="${esc(p.url)}" target="_blank" rel="noopener">${esc(p.name)}</a>`:esc(p.name);
const size=p=>p.rating?rc(p.rating):p.level?`<span class="dim">${esc(p.level)}</span>`:"";
const tickBox=p=>`<input type="checkbox" data-tick="${esc(p.id)}" aria-label="${esc(p.name)}"${p.done?" checked":""}>`;
const starBox=(p,what)=>`<button type="button" class="star${p.core?" on":""}" data-move="${esc(p.id)}" data-core="${p.core?0:1}" aria-pressed="${p.core}" aria-label="${what}: ${esc(p.name)}" title="${p.core?`${what}. Click to make it optional`:`Optional. Click to make it ${what.toLowerCase()}`}">${p.core?"★":"☆"}</button>`;
// Hints name the trick, so they stay hidden until asked for: one at a time, or all of them (remembered in this browser).
let allHints=localStorage.getItem("hints")==="1";
const flipped=new Set();  // problems whose hint is not in the state "all" gives it
const hintShown=id=>allHints!==flipped.has(id);
const hint=(p,html)=>`<div class="hint"><button type="button" class="small" data-hint="${esc(p.id)}" aria-label="Hint: ${esc(p.name)}" aria-expanded="${hintShown(p.id)}">${hintShown(p.id)?"Hide hint":"Show hint"}</button><div${hintShown(p.id)?"":" hidden"}>${html}</div></div>`;
const hintsButton=()=>`<button type="button" class="small" data-hints>${allHints?"Hide all hints":"Show all hints"}</button>`;
// Changes the page in place: a redraw would lose a note or link being typed.
function updateHints(){
  for(const b of $("v-roadmap").querySelectorAll("[data-hint]")){
    const on=hintShown(b.dataset.hint);
    b.textContent=on?"Hide hint":"Show hint";b.setAttribute("aria-expanded",on);b.nextElementSibling.hidden=!on;
  }
  for(const b of $("v-roadmap").querySelectorAll("[data-hints]")) b.outerHTML=hintsButton();
}
function unitBody(u){
  const sites={};
  for(const r of u.reading) (sites[r.site]??=[]).push(`<span class="doc${r.core?"":" optional"}${r.done?" done":""}">${tickBox(r)} ${starBox(r,"Must read")} ${link(r)}</span>`);
  const row=p=>`<tr class="${p.core?"core":"optional"}${p.done?" done":""}"><td>${tickBox(p)}</td>
    <td>${starBox(p,"Core")}</td>
    <td>${p.own?`<span class="dim">Added by you</span>`:hint(p,`${esc(p.variation)}<br><span class="dim">${esc(p.sign)}</span>`)}</td>
    <td>${link(p)}${p.before?` <span class="dim" title="Solved before the roadmap started. Redo it only if you can't say how.">solved before</span>`:""}</td><td class="num">${size(p)}</td>
    <td class="num">${p.own?`<button class="small" data-remove="${esc(p.id)}">Remove</button>`:""}</td></tr>`;
  const group=(title,ps)=>ps.length?`<tr class="group"><th></th><th></th><th>${title}</th><th>Problem</th><th class="num">Rating</th><th></th></tr>${ps.map(row).join("")}`:"";
  return `<p>${esc(u.why)}</p>
    ${u.reading.length?`<p><b>Reading</b> <span class="dim">★ must read: ${u.docs_done}/${u.docs_total} &nbsp; ☆ optional</span></p>`:""}
    ${Object.entries(sites).map(([s,l])=>`<p class="ticks"><span class="dim">${esc(s)}</span>${l.join("")}</p>`).join("")}
    <p>${hintsButton()}</p>
    <div class="scroll"><table>${group("★ Core: solve these before marking the unit done",u.problems.filter(p=>p.core))}${group("☆ Optional: extra practice",u.problems.filter(p=>!p.core))}</table></div>
    ${u.tasks.map(t=>`<p class="ticks"><label class="tick">${tickBox(t)} ${esc(t.name)}</label></p>`).join("")}
    <form class="add" data-add="${esc(u.title)}"><input name="url" placeholder="Link to a problem to add" aria-label="Link"><input name="name" placeholder="Its name" aria-label="Name"><button>Add</button></form>
    <p class="buttons">${u.n!==road.current?`<button data-choose="${esc(u.title)}">Work on this unit</button>`:""}
    ${u.status==="open"?`<button data-finish="${esc(u.title)}" data-on="1">Mark this unit done</button> <button data-skip="${esc(u.title)}" data-on="1">Skip this unit</button>`
      :`<button data-${u.status==="done"?"finish":"skip"}="${esc(u.title)}" data-on="0">Reopen this unit</button>`}</p>`;
}
function nextStep(s){
  const what={return:["Return problem, topic hidden on purpose",`${link(s)} ${size(s)}`],read:["Read",`${link(s)} <span class="dim">${esc(s.site||"")}</span>`],
    solve:["Solve",`${link(s)} ${size(s)}`],task:["Do",esc(s.name||"")],
    finish:["Everything is ticked. When you're ready, finish the unit",`${s.n}. ${esc(s.name||"")}`],
    unit:["Unit finished. Next",`${s.n}. ${esc(s.name||"")}`],end:["All done","Every unit is finished or skipped."]}[s.kind];
  const button=s.kind==="finish"?`<button class="primary" data-finish="${esc(s.name)}" data-on="1">Mark done</button>`:s.kind==="unit"?`<button class="primary" data-choose="${esc(s.name)}">Start it</button>`:s.kind==="end"?"":`<button class="primary" data-tick="${esc(s.id)}">Done</button>`;
  return `<div class="next"><div><span class="dim">${what[0]}</span><br><b>${what[1]}</b>${s.sign?hint(s,`<span class="dim">${esc(s.sign)}</span>`):""}</div>${button}</div>`;
}
const STAGES={new:"not started",started:"started",read:"read",done:"done",skipped:"skipped"};
const pill=s=>`<span class="pill s-${s}">${STAGES[s]}</span>`;
const unitState=u=>`${pill(u.stage)} <span class="count" title="Core problems solved">★ ${u.core_done}/${u.core_total}</span>`;
function drawRoadmap(){
  const d=road;
  if(!d.units.length){$("v-roadmap").innerHTML=`<p class="dim">There is no roadmap.</p>`;return}
  const u=d.units.find(x=>x.n===d.current),left=daysTo(d.today,u.end),gap=d.finished-d.planned;
  const pace=d.today<d.starts?`The calendar starts on ${dm(d.starts)}.`:`${plural(d.finished,"unit")} finished, the calendar says ${d.planned}: ${gap>0?`<span class="ok">${gap} ahead</span>`:gap<0?`<span class="bad">${-gap} behind</span>`:`<span class="ok">on track</span>`}.`;
  const days=u.status!=="open"?"":d.today<u.start?`planned for ${dm(u.start)} to ${dm(u.end)}`:left<0?`planned until ${dm(u.end)}`:left===0?"last day":`${plural(left,"day")} left`;
  let block="",list=`<p class="legend">${Object.keys(STAGES).map(s=>`${pill(s)} ${d.units.filter(x=>x.stage===s).length}`).join(" &nbsp; ")}</p>`;
  for(const x of d.units){
    if(x.block!==block){block=x.block;list+=`<h2 class="block">${esc(block)}</h2>`}
    list+=`<details class="s-${x.stage}" data-unit="${x.n}"${openUnits.has(x.n)?" open":""}><summary><span class="t">${x.n}. ${esc(x.title)}${x.n===d.current?` <span class="now">current</span>`:""}</span><span class="dim">${dm(x.start)} – ${dm(x.end)}</span><span class="num">${unitState(x)}</span></summary>${openUnits.has(x.n)?unitBody(x):""}</details>`;
  }
  $("v-roadmap").innerHTML=`<section class="card"><label class="note">Note for next time${d.note_at?` <small>written ${shortDay(d.note_at)}</small>`:""}<input id="note" maxlength="500" value="${esc(d.note||"")}" placeholder="Where you stopped, and what to try first"></label>
      ${nextStep(d.next)}
      ${d.returns.length>1?`<p>Other return problems waiting:</p>${d.returns.slice(1).map(r=>`<p class="ticks"><label class="tick">${tickBox(r)} ${link(r)} ${size(r)}</label></p>`).join("")}`:""}
      <p class="dim">${pace}${d.pause?` Now on the calendar: ${esc(d.pause.title)}.`:""}${d.next_return?` Next return problem: ${dm(d.next_return)}.`:""}</p></section>
    <section class="card"><h2>${u.n}. ${esc(u.title)} <span class="dim">${unitState(u)} ${days}</span></h2>${unitBody(u)}</section>
    <section class="card units">${list}</section>`;
}
async function roadmapCall(action,body,redraw=true){
  try{road=await api("/api/roadmap"+(action?"/"+action:""),body);say("");if(redraw) drawRoadmap();return true}
  catch(e){say(e.message,true);if(redraw&&road) drawRoadmap();return false}
}
const showRoadmap=()=>roadmapCall("");
$("v-roadmap").addEventListener("click",e=>{
  const b=e.target.closest("button,input[type=checkbox]"),s=b&&b.dataset;
  if(!b) return;
  if(s.hint){flipped.has(s.hint)?flipped.delete(s.hint):flipped.add(s.hint);updateHints()}
  else if("hints" in s){allHints=!allHints;flipped.clear();localStorage.setItem("hints",allHints?"1":"0");updateHints()}
  else if(s.tick) roadmapCall("tick",{id:s.tick,done:b.type==="checkbox"?b.checked:true});
  else if(s.move) roadmapCall("move",{id:s.move,core:s.core==="1"});
  else if(s.remove) roadmapCall("remove",{id:s.remove});
  else if(s.choose) roadmapCall("choose",{unit:s.choose}).then(ok=>ok&&scrollTo(0,0));
  else if(s.skip) roadmapCall("skip",{unit:s.skip,skipped:s.on==="1"});
  else if(s.finish) roadmapCall("finish",{unit:s.finish,done:s.on==="1"});
});
$("v-roadmap").addEventListener("submit",async e=>{
  e.preventDefault();
  const f=e.target,body={unit:f.dataset.add,url:f.elements.url.value,name:f.elements.name.value};
  try{road=await api("/api/roadmap/add",body);say("");drawRoadmap()}catch(x){say(x.message,true)}  // keeps what was typed
});
// No redraw: leaving the note by clicking a button must not replace that button mid-click.
$("v-roadmap").addEventListener("change",e=>{if(e.target.id==="note") roadmapCall("note",{text:e.target.value},false)});
$("v-roadmap").addEventListener("toggle",e=>{
  const n=Number(e.target.dataset.unit),u=road.units.find(x=>x.n===n);
  if(!u||e.target.open===openUnits.has(n)) return;
  if(e.target.open){openUnits.add(n);e.target.insertAdjacentHTML("beforeend",unitBody(u))}
  else{openUnits.delete(n);while(e.target.children.length>1) e.target.lastChild.remove()}
},true);

// ---------- pages ----------
const views=["play","roadmap","group","profile","history","upsolve"];
function route(){
  const [page,...rest]=location.hash.slice(1).split("/"),v=views.includes(page)?page:"play";
  for(const n of views){
    $("v-"+n).hidden=n!==v;
    n===v?$("n-"+n).setAttribute("aria-current","page"):$("n-"+n).removeAttribute("aria-current");
  }
  say("");
  if(v==="roadmap") showRoadmap();
  if(v==="group") showGroup();
  if(v==="history") showHistory();
  if(v==="profile") showProfile(rest.length?decodeURIComponent(rest.join("/")):null);  // #profile/handle: someone else's
  if(v==="upsolve") showUpsolve();
}
addEventListener("hashchange",route);
// During a round: look at Codeforces every 10 seconds, and as soon as time is up or you come back to
// this tab. Otherwise once a minute, in case a round was started on another device.
let checked=0,busy=false;
async function poll(now){
  if(busy||document.hidden||shownHandle===null&&!now) return;
  if(!now&&Date.now()-checked<(deadline?1e4:6e4)) return;
  busy=true;
  if(deadline) await call("/api/check",{}); else await call("/api/state");
  checked=Date.now();busy=false;
}
let left=null;
setInterval(()=>{
  const before=left;
  left=deadline?drawClock():null;
  poll(left===0&&before>0);
},1000);
document.addEventListener("visibilitychange",()=>poll(!document.hidden));
(async()=>{await call("/api/state");route();poll(!!deadline)})();
