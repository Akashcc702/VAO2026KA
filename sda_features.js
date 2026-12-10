// SDA extra features: Notes, Planner, OMR Mock, Smart Revision, PYQ (UI text kept ASCII; emoji as HTML entities)
(function(){
const {LS,esc,$,TOPICS,toast,shuf,allQs,EXAM}=SDA;
const today=()=>new Date().toLocaleDateString('en-CA');
const tl=k=>(TOPICS.find(t=>t.k===k)||{}).l||k;
const pad=x=>String(x).padStart(2,'0');
const fmt=l=>pad(Math.floor(l/3600))+':'+pad(Math.floor(l%3600/60))+':'+pad(l%60);
const notesAll=()=>(window.SDA_NOTES||[]).map((n,i)=>({...n,id:n.topic+'_'+i}));

/* 1. NOTES */
const N={f:'all',q:''};
function renderNotes(){const bm=LS.get('sda_bm',[]),my=LS.get('sda_mynotes',[]);
const list=notesAll().filter(n=>(N.f==='all'||n.topic===N.f)&&(!N.q||(n.title+n.points.join(' ')).toLowerCase().includes(N.q.toLowerCase())));
$('p-notes').innerHTML=`<div class="card"><div class="row noprint" style="margin-bottom:10px"><input type="search" placeholder="Search notes" value="${esc(N.q)}" onchange="SDA.nq(this.value)" style="flex:1;min-width:160px"><button class="btn gold" onclick="SDA.sheet()">&#128424; Revision sheet</button></div><div class="noprint"><span class="chip ${N.f==='all'?'on':''}" onclick="SDA.nf('all')">All</span>${TOPICS.map(t=>`<span class="chip ${N.f===t.k?'on':''}" onclick="SDA.nf('${t.k}')">${t.l}</span>`).join('')}</div></div>
${list.map(n=>`<div class="card"><h3>${esc(n.title)} <span class="chip" style="float:right;margin:0" onclick="SDA.bm('${n.id}')">${bm.includes(n.id)?'&#9733;':'&#9734;'}</span></h3><ul>${n.points.map(p=>`<li>${esc(p)}</li>`).join('')}</ul></div>`).join('')||'<div class="card mut">No notes match.</div>'}
<div class="card"><h3>&#9997; My notes</h3><input type="text" id="mt" placeholder="Title" style="margin-bottom:8px"><textarea id="mb" placeholder="Write your own note..."></textarea><div class="row" style="margin-top:8px"><button class="btn gold" onclick="SDA.addMy()">Save note</button></div>${my.map((m,i)=>`<div class="line" style="display:block"><b>${esc(m.t)}</b> <span class="mut" style="float:right;cursor:pointer" onclick="SDA.delMy(${i})">&#128465;</span><div style="white-space:pre-wrap;font-size:.85rem">${esc(m.b)}</div></div>`).join('')}</div>`}
SDA.nf=f=>{N.f=f;renderNotes()};SDA.nq=v=>{N.q=v;renderNotes()};
SDA.bm=id=>{let b=LS.get('sda_bm',[]);b=b.includes(id)?b.filter(x=>x!==id):[...b,id];LS.set('sda_bm',b);renderNotes()};
SDA.addMy=()=>{const t=$('mt').value.trim()||'Note',b=$('mb').value.trim();if(!b)return toast('Write something first');const m=LS.get('sda_mynotes',[]);m.unshift({t,b});LS.set('sda_mynotes',m);renderNotes()};
SDA.delMy=i=>{const m=LS.get('sda_mynotes',[]);m.splice(i,1);LS.set('sda_mynotes',m);renderNotes()};
SDA.sheet=()=>{const bm=LS.get('sda_bm',[]),my=LS.get('sda_mynotes',[]),ns=notesAll().filter(n=>bm.includes(n.id));
$('p-notes').innerHTML=`<div class="row noprint" style="margin-bottom:10px"><button class="btn" onclick="SDA.go('notes')">&larr; Back</button><button class="btn gold" onclick="window.print()">&#128424; Print / Save PDF</button></div><div class="card"><h3>One-page Revision Sheet</h3><p class="mut">Starred notes + your own notes</p></div>${ns.map(n=>`<div class="card"><h3>${esc(n.title)}</h3><ul>${n.points.map(p=>`<li>${esc(p)}</li>`).join('')}</ul></div>`).join('')||'<div class="card mut">Star notes in the Notes tab to add them here.</div>'}${my.map(m=>`<div class="card"><h3>${esc(m.t)}</h3><div style="white-space:pre-wrap;font-size:.85rem">${esc(m.b)}</div></div>`).join('')}`};

/* 2. PLANNER */
const UNITS=(()=>{const u=[];TOPICS.forEach(t=>{u.push({id:t.k+'_n',t:t.l+': read notes',a:['notes']});u.push({id:t.k+'_d',t:t.l+': topic drill',a:['drill',t.k]});u.push({id:t.k+'_r',t:t.l+': revise mistakes',a:['vault']})});
[['m1','Paper 1 full mock #1',['mock','p1']],['m2','Paper 2 full mock #1',['mock','p2']],['m3','Kannada qualifying test mock',['mock','kq']],['m4','Paper 1 full mock #2',['mock','p1']],['m5','Paper 2 full mock #2',['mock','p2']],['m6','Read revision sheet',['sheet']]].forEach(x=>u.push({id:x[0],t:x[1],a:x[2],mock:1}));return u})();
function plan(){const P=LS.get('sda_plan',{done:{}}),left=Math.max(1,Math.ceil((EXAM-new Date())/864e5)),T=today();
const inc=u=>!P.done[u.id]||P.done[u.id]===T,pend=u=>!P.done[u.id];
const L0=UNITS.filter(u=>!u.mock&&inc(u)),M0=UNITS.filter(u=>u.mock&&inc(u));
const nl=Math.ceil(L0.length/Math.max(1,left>8?left-8:left)),nm=(left<=8||!L0.some(pend))?Math.ceil(M0.length/left):0;
const dl=L0.filter(u=>!pend(u)),dm=M0.filter(u=>!pend(u));
const todo=[...L0.filter(pend).slice(0,Math.max(0,nl-dl.length)),...M0.filter(pend).slice(0,Math.max(0,nm-dm.length))];
return {P,left,shown:[...dl,...dm,...todo],doneN:UNITS.filter(u=>P.done[u.id]).length}}
function streak(P){const ds=new Set([...LS.get('sda_sessions',[]).map(s=>new Date(s.d).toLocaleDateString('en-CA')),...Object.values(P.done)]);let st=0,d=new Date();if(!ds.has(today()))d.setDate(d.getDate()-1);while(ds.has(d.toLocaleDateString('en-CA'))){st++;d.setDate(d.getDate()-1)}return st}
function renderPlan(){const p=plan(),st=streak(p.P),pct=Math.round(p.doneN/UNITS.length*100);
$('p-planner').innerHTML=`<div class="card"><h3>Today's plan (${p.left} days left)</h3><div class="line"><span>Overall progress</span><div class="bar"><i style="width:${pct}%;background:var(--gold)"></i></div><b>${pct}%</b></div><p class="mut" style="margin:8px 0">&#128293; Streak: <b>${st}</b> day(s). Missed work is automatically redistributed over the remaining days; the last 8 days are reserved for mocks.</p>
${p.shown.map(u=>`<div class="line"><input type="checkbox" ${p.P.done[u.id]?'checked':''} onchange="SDA.tick('${u.id}')"><span style="flex:1">${esc(u.t)}</span><button class="btn" onclick="SDA.act('${u.id}')">Open</button></div>`).join('')||'<span class="mut">All done for now &#127881;</span>'}</div>
<div class="card"><h3>&#127813; Pomodoro</h3><div style="font-size:1.6rem;font-family:monospace;margin-bottom:8px" id="pm"></div><div class="row"><button class="btn gold" onclick="SDA.pmStart()">Start</button><button class="btn" onclick="SDA.pmStop()">Pause</button><button class="btn" onclick="SDA.pmReset()">Reset</button></div></div>`;pmShow()}
SDA.tick=id=>{const P=LS.get('sda_plan',{done:{}});if(P.done[id])delete P.done[id];else P.done[id]=today();LS.set('sda_plan',P);renderPlan()};
SDA.act=id=>{const a=UNITS.find(x=>x.id===id).a;if(a[0]==='notes')SDA.go('notes');else if(a[0]==='drill')SDA.startQuiz(a[1]);else if(a[0]==='vault')SDA.startQuiz('vault');else if(a[0]==='mock')SDA.mock(a[1]);else if(a[0]==='sheet'){SDA.go('notes');SDA.sheet()}};
let pm={t:null,left:1500,work:true};
function pmShow(){const e=$('pm');if(e)e.textContent=(pm.work?'Focus ':'Break ')+pad(Math.floor(pm.left/60))+':'+pad(pm.left%60)}
SDA.pmStart=()=>{if(pm.t)return;pm.t=setInterval(()=>{pm.left--;if(pm.left<=0){pm.work=!pm.work;pm.left=pm.work?1500:300;toast(pm.work?'Focus 25 min':'Break 5 min')}pmShow()},1000)};
SDA.pmStop=()=>{clearInterval(pm.t);pm.t=null};SDA.pmReset=()=>{SDA.pmStop();pm={t:null,left:1500,work:true};pmShow()};

/* 3. OMR FULL MOCK */
let M=null;
const CFG={p1:['Paper 1 - GK',7200,q=>SDA.tp(q.topic)===1,35],p2:['Paper 2 - Kannada+English+Computer',7200,q=>SDA.tp(q.topic)===2,35],kq:['Kannada Qualifying Test',5400,q=>q.topic==='kannada',33.3]};
function mockHome(){if(M&&!M.fin)return renderMock();if(M&&M.fin)return renderResult();
const all=allQs(),past=LS.get('sda_sessions',[]).filter(s=>String(s.m).startsWith('mock-')).slice(0,8);
$('p-mock').innerHTML=`<div class="card"><h3>OMR-style Full Mock</h3><p class="mut" style="margin-bottom:10px">Question palette, mark-for-review, auto-submit, -0.25 negative marking. The real paper has 100 questions; here you get as many as are available (max 100).</p><div class="row">${Object.keys(CFG).map(k=>`<button class="btn gold" onclick="SDA.mock('${k}')">${CFG[k][0]} (${Math.min(100,all.filter(CFG[k][2]).length)}Q, ${CFG[k][1]/60} min)</button>`).join('')}</div><p class="mut" style="margin-top:8px">Cut-off: Paper 1+2 aggregate 35% (70/200); Kannada test 50/150 (about 33%).</p></div>
<div class="card"><h3>Past mocks</h3>${past.map(s=>`<div class="line"><span>${new Date(s.d).toLocaleDateString('en-IN')} - ${esc(s.m)}</span><span style="margin-left:auto">Net <b>${s.net.toFixed(2)}</b>/${s.n} - ${s.acc}%</span></div>`).join('')||'<span class="mut">No mocks yet</span>'}</div>`}
SDA.mock=kind=>{const c=CFG[kind],qs=shuf(allQs().filter(c[2])).slice(0,100);if(!qs.length)return toast('No questions for this paper yet');
if(M)clearInterval(M.t);M={kind,name:c[0],qs,a:{},f:{},i:0,left:c[1],fin:false,t:setInterval(mTick,1000)};SDA.go('mock')};
function mShow(){const e=$('mtm');if(e)e.textContent=fmt(M.left)}
function mTick(){if(!M||M.fin)return;M.left--;mShow();if(M.left<=0)submitMock()}
function renderMock(){const q=M.qs[M.i],sel=M.a[M.i];
$('p-mock').innerHTML=`<div class="card"><div class="row" style="justify-content:space-between;align-items:center"><b>${esc(M.name)}</b><span class="timer" id="mtm" style="display:block"></span><button class="btn red" onclick="SDA.mSubmit()">Submit</button></div></div>
<div class="two"><div class="card"><div class="mut">Q ${M.i+1}/${M.qs.length} - ${esc(tl(q.topic))}</div><div class="qt">${esc(q.question)}</div>${['A','B','C','D'].map(k=>`<div class="opt" style="${sel===k?'border-color:var(--blue);background:rgba(79,195,247,.12)':''}" onclick="SDA.mAns('${k}')"><b>${k}</b><span>${esc(q['option'+k])}</span></div>`).join('')}<div class="row" style="margin-top:10px"><button class="btn" onclick="SDA.mNav(-1)">&larr; Prev</button><button class="btn" onclick="SDA.mNav(1)">Next &rarr;</button><button class="btn" onclick="SDA.mClr()">Clear</button><button class="btn" onclick="SDA.mFlag()">${M.f[M.i]?'Unmark review':'&#128681; Mark review'}</button></div></div>
<div class="card"><h3>OMR palette</h3><div class="pal">${M.qs.map((_,i)=>`<div class="pb ${M.a[i]?'a':''} ${M.f[i]?'f':''} ${i===M.i?'c':''}" onclick="SDA.mGo(${i})">${i+1}</div>`).join('')}</div><p class="mut" style="margin-top:8px">Green = answered, orange = marked for review</p></div></div>`;mShow()}
SDA.mAns=k=>{M.a[M.i]=k;renderMock()};SDA.mClr=()=>{delete M.a[M.i];renderMock()};SDA.mFlag=()=>{M.f[M.i]=!M.f[M.i];renderMock()};
SDA.mNav=d=>{M.i=Math.max(0,Math.min(M.qs.length-1,M.i+d));renderMock()};SDA.mGo=i=>{M.i=i;renderMock()};
SDA.mSubmit=()=>{if(!M||M.fin)return;if(!confirm('Submit the test?'))return;submitMock()};
function submitMock(){if(M.fin)return;M.fin=true;clearInterval(M.t);let c=0,w=0,u=0;
M.qs.forEach((q,i)=>{const a=M.a[i];if(!a)u++;else if(a===q.correct){c++;SDA.stat(q.topic,true);SDA.vaultOk(q)}else{w++;SDA.stat(q.topic,false);SDA.vaultAdd(q)}});
M.r={c,w,u,net:c-w*.25};SDA.saveSession({m:'mock-'+M.kind,c,w,s:u,net:M.r.net,acc:c+w?Math.round(c/(c+w)*100):0,n:M.qs.length});if($('p-mock').classList.contains('on'))renderResult()}
function renderResult(){const r=M.r,n=M.qs.length,pct=Math.max(0,r.net)/n*100,need=CFG[M.kind][3],ok=pct>=need,bad=[];
M.qs.forEach((q,i)=>{if(M.a[i]!==q.correct)bad.push(i)});
$('p-mock').innerHTML=`<div class="card" style="text-align:center"><div style="font-size:3rem;font-weight:800;color:var(--gold)">${r.net.toFixed(2)}</div><p class="mut">Net / ${n} - ${pct.toFixed(1)}% - cut-off ${need}%</p><p style="margin:10px 0">${ok?'&#9989; Above cut-off':'&#9888; Below cut-off'} &nbsp; Correct ${r.c} &nbsp; Wrong ${r.w} &nbsp; Skipped ${r.u}</p><div class="row" style="justify-content:center"><button class="btn gold" onclick="SDA.mNew()">New mock</button></div></div>
<div class="card"><h3>OMR sheet</h3><div class="pal">${M.qs.map((q,i)=>`<div class="pb ${!M.a[i]?'':M.a[i]===q.correct?'r':'w'}">${i+1}</div>`).join('')}</div></div>
<div class="card"><h3>Review (${bad.length})</h3>${bad.map(i=>{const q=M.qs[i];return `<div class="line" style="display:block"><div>${i+1}. ${esc(q.question)}</div><div class="mut">Yours: ${esc(M.a[i]||'-')} | Correct: ${esc(q.correct)} - ${esc(q['option'+q.correct])}</div><div class="mut">${esc(q.explanation||'')}</div></div>`}).join('')||'<span class="mut">All correct!</span>'}</div>`}
SDA.mNew=()=>{M=null;mockHome()};

/* 4. SMART REVISION */
const BOX=[0,1,2,4,7];let R={queue:[],show:false};
function cardList(){const c=LS.get('sda_cards',{});return LS.get('sda_vault',[]).map(x=>{const id=x.q.id||x.q.question;return {q:x.q,id,s:c[id]||{b:0,d:''}}})}
function renderRev(){const cs=cardList(),due=cs.filter(c=>c.s.d<=today()),st=LS.get('sda_stats',{});
const weak=TOPICS.map(t=>({t,s:st[t.k]||{c:0,t:0}})).filter(x=>x.s.t>=5).map(x=>({...x,p:Math.round(x.s.c/x.s.t*100)})).sort((a,b)=>a.p-b.p).slice(0,3);
const et=LS.get('sda_err',{}),cnt={};Object.values(et).forEach(v=>cnt[v]=(cnt[v]||0)+1);
let main;
if(R.queue.length){const c=cs.find(x=>x.id===R.queue[0]);if(!c){R.queue.shift();return renderRev()}
main=`<div class="card"><h3>Flashcard (${R.queue.length} left)</h3><span class="tag" style="color:#FFD700">${esc(tl(c.q.topic))}</span><div class="qt">${esc(c.q.question)}</div>${R.show?`<div class="exp on">&#9989; ${esc(c.q.correct)} - ${esc(c.q['option'+c.q.correct])}<br>${esc(c.q.explanation||'')}</div><div class="row" style="margin-top:10px"><button class="btn gold" onclick="SDA.rAns(true)">I remembered</button><button class="btn red" onclick="SDA.rAns(false)">I forgot</button></div>`:`<button class="btn gold" onclick="SDA.rShow()">Show answer</button>`}</div>`}
else main=`<div class="card"><h3>Spaced-repetition flashcards</h3><p class="mut" style="margin-bottom:10px">Mistake Vault questions return after 1-2-4-7 days. Due now: <b>${due.length}</b> of ${cs.length}</p><button class="btn gold" onclick="SDA.rStart()" ${due.length?'':'disabled'}>Start revision</button></div>`;
$('p-revise').innerHTML=main+`<div class="card"><h3>Weak topics - auto drill</h3>${weak.map(x=>`<div class="line"><span style="flex:1">${x.t.l}</span><b>${x.p}%</b><button class="btn" onclick="SDA.startQuiz('${x.t.k}')">Drill</button></div>`).join('')||'<span class="mut">Answer at least 5 questions in a topic and your weakest topics will show here.</span>'}</div>
<div class="card"><h3>Why you got it wrong</h3><div class="line"><span>Careless</span><b>${cnt.careless||0}</b><span class="mut">read slowly, check all options</span></div><div class="line"><span>Concept gap</span><b>${cnt.concept||0}</b><span class="mut">re-read the notes</span></div><div class="line"><span>Guess</span><b>${cnt.guess||0}</b><span class="mut">skip when unsure (-0.25)</span></div><p class="mut" style="margin-top:8px">Tap a reason chip after a wrong answer in any quiz.</p></div>`}
SDA.rStart=()=>{R.queue=shuf(cardList().filter(c=>c.s.d<=today()).map(c=>c.id));R.show=false;renderRev()};
SDA.rShow=()=>{R.show=true;renderRev()};
SDA.rAns=ok=>{const id=R.queue.shift(),c=LS.get('sda_cards',{}),s=c[id]||{b:0,d:''};
if(ok){s.b=Math.min(4,s.b+1);const d=new Date();d.setDate(d.getDate()+BOX[s.b]);s.d=d.toLocaleDateString('en-CA')}else{s.b=0;s.d=today();R.queue.push(id)}
c[id]=s;LS.set('sda_cards',c);R.show=false;renderRev()};
SDA.hooks.wrong=q=>{const a=$('acts');if(!a)return;const id=q.id||q.question,d=document.createElement('div');d.className='row noprint';d.style.margin='10px 0 0';d.innerHTML='<span class="mut">Why wrong?</span>';
[['careless','Careless'],['concept','Concept gap'],['guess','Guess']].forEach(([k,l])=>{const b=document.createElement('span');b.className='chip';b.textContent=l;b.onclick=()=>{const e=LS.get('sda_err',{});e[id]=k;LS.set('sda_err',e);d.querySelectorAll('.chip').forEach(x=>x.classList.remove('on'));b.classList.add('on')};d.appendChild(b)});a.parentNode.insertBefore(d,a)};

/* 5. PYQ */
function renderPYQ(){const all=allQs().filter(q=>q.year),years=[...new Set(all.map(q=>String(q.year)))].sort().reverse(),cnt={};all.forEach(q=>cnt[q.topic]=(cnt[q.topic]||0)+1);
const top=Object.entries(cnt).sort((a,b)=>b[1]-a[1]),max=top.length?top[0][1]:1;
$('p-pyq').innerHTML=all.length?`<div class="card"><h3>Year-wise PYQ</h3><div class="row">${years.map(y=>`<button class="btn gold" onclick="SDA.pyq('${y}')">${y} (${all.filter(q=>String(q.year)===y).length}Q)</button>`).join('')}<button class="btn" onclick="SDA.pyq('all')">All years</button></div></div>
<div class="card"><h3>Which topics repeat most?</h3>${top.map(([k,n])=>`<div class="line"><span style="width:190px">${esc(tl(k))}</span><div class="bar"><i style="width:${n/max*100}%;background:var(--gold)"></i></div><b>${n}</b></div>`).join('')}</div>`
:`<div class="card"><h3>Previous Year Questions</h3><p class="mut" style="line-height:1.7">No PYQs added yet. Paste past KEA SDA/FDA questions as JSON in the <b>Import</b> tab (add <code>"year":2024</code> to each question). Year-wise tests and topic-frequency analysis will then appear here automatically.</p><p class="mut" style="margin-top:10px">Sources: official KEA website; careerpower.in/blog/kea-sda-fda-previous-year-question-papers</p></div>`}
SDA.pyq=y=>{const qs=allQs().filter(q=>q.year&&(y==='all'||String(q.year)===y));SDA.runQuiz(y==='all'?shuf(qs):qs,'pyq-'+y,null,false)};

SDA.addPage('notes','&#128221; Notes',10,renderNotes);SDA.addPage('planner','&#128467; Planner',20,renderPlan);SDA.addPage('mock','&#9201; Mock',30,mockHome);SDA.addPage('revise','&#129504; Revision',40,renderRev);SDA.addPage('pyq','&#128218; PYQ',50,renderPYQ);
})();
