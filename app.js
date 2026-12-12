/* Satzball – Punktezähler, Spielerliste, Auswertung, Datenabgleich */
{
const $=s=>document.querySelector(s);
const SK='satzball-state',DK='satzball-db',CAP={21:30,15:21,11:15},KF=32,MINR=3,MINP=2,DAY=864e5;
const esc=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,8);
const norm=s=>String(s).trim().toLowerCase();
const load=k=>{try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}};
const put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}};
const de=(v,d=0)=>v.toLocaleString('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d});
const pct=v=>de(v*100)+' %';
const sgn=(v,d=0)=>{const r=+v.toFixed(d);return (r>0?'+':r<0?'−':'±')+de(Math.abs(r),d)};
const dstr=ts=>new Date(ts).toLocaleDateString('de-DE',{day:'2-digit',month:'2-digit',year:'2-digit'});
const today=()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
const SH='<svg viewBox="0 0 24 24"><path d="M5 2.5 12 14l7-11.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8.5 2.5 12 14l3.5-11.5" fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="12" cy="18" r="4" fill="currentColor"/></svg>';

/* ---------- Datenbank: Spieler und gespeicherte Spiele ---------- */
let db=load(DK);
if(!db||!Array.isArray(db.players)||!Array.isArray(db.games))db={players:[],games:[],dev:uid().slice(-4)};
const saveDb=()=>put(DK,db);
const player=id=>db.players.find(p=>p.id===id);
const realGames=()=>db.games.filter(g=>!g.del);
function addPlayer(name){
  name=String(name).trim().slice(0,24);if(!name)return null;
  const ex=db.players.find(p=>norm(p.name)===norm(name));
  if(ex){if(ex.arch){ex.arch=false;ex.upd=Date.now();saveDb()}return ex}
  const p={id:uid(),name,upd:Date.now()};db.players.push(p);saveDb();return p;
}
try{navigator.storage&&navigator.storage.persist&&navigator.storage.persist()}catch(e){}

/* ---------- Laufendes Spiel ---------- */
const RULES={dbl:true,best:3,target:21,lock:0.8,theme:'dark',first:0};
const theme=c=>c.theme||(c.ink?'light':'dark');
const fresh=cfg=>({cfg,gid:uid(),sets:[],s:[0,0],srv:cfg.first,pos:[[0,1],[0,1]],swap:false,ral:[],start:null,done:-1,intD:false,ov:null});
const demo=()=>Object.assign(fresh({...RULES,view:'court',teams:[[null,null],[null,null]],names:[['Anna','Ben'],['Clara','David']]}),
  {demo:true,sets:[{s:[21,17],w:0}],s:[12,14],srv:1,pos:[[1,0],[0,1]],swap:true,intD:true,start:Date.now()-31*60000,
   ral:[0,1,1,0,0,1,1,1,0,1,0,0,1,1,0,1,0,1,1,0,0,1,0,1,0,1]});
let st=load(SK);
if(!st||!st.cfg||!st.gid||!Array.isArray(st.s))st=demo();
let undo=[],redo=[],last=0,wl=null,flashing=false,flashT=[];
const nPer=()=>st.cfg.dbl?2:1;
const recIds=()=>st.cfg.teams.map(t=>t.slice(0,nPer()));
const isRec=()=>!st.demo&&recIds().every(t=>t.every(Boolean));
function syncRecord(){
  const i=db.games.findIndex(g=>g.id===st.gid);
  if(i>=0&&db.games[i].del)return;
  if(st.done>=0&&isRec()){
    const c=st.cfg,n=nPer();
    const rec={id:st.gid,start:st.start||Date.now(),end:i>=0?db.games[i].end:Date.now(),dev:db.dev,type:c.dbl?'d':'s',best:c.best,target:c.target,
      t:recIds(),n:c.names.map(t=>t.slice(0,n)),sets:st.sets.map(x=>x.s),w:st.done};
    if(i<0)db.games.push(rec);else db.games[i]=rec;saveDb();
  }else if(i>=0){db.games.splice(i,1);saveDb()}
}
const save=()=>{put(SK,st);syncRecord()};
const snap=()=>{undo.push(JSON.stringify(st));if(undo.length>600)undo.shift();redo=[]};
const won=t=>st.sets.filter(x=>x.w===t).length;
const L=()=>st.swap?1:0;
const team=t=>st.cfg.names[t].slice(0,nPer()).map(esc).join(' / ');
const srvPlayer=t=>st.cfg.dbl?st.pos[t][st.s[t]%2]:0;
const decisive=()=>st.sets.length===st.cfg.best-1;
const mmss=ms=>{ms=Math.max(0,Math.ceil(ms/1000));return Math.floor(ms/60)+':'+String(ms%60).padStart(2,'0')};

function point(t){
  if(st.done>=0)return;
  snap();
  if(!st.start)st.start=Date.now();
  const o=1-t,T=st.cfg.target;
  if(st.srv===t){if(st.cfg.dbl)st.pos[t].reverse()}else st.srv=t;
  st.s[t]++;st.ral.push(t);
  if((st.s[t]>=T&&st.s[t]-st.s[o]>=2)||st.s[t]>=CAP[T]){
    st.sets.push({s:[...st.s],w:t});
    if(won(t)>st.cfg.best/2){st.done=t;st.ov={k:'end'}}
    else st.ov={k:'set',until:Date.now()+120000};
  }else if(!st.intD&&st.s[t]===Math.ceil(T/2)&&st.s[o]<st.s[t]){
    st.intD=true;const sw=decisive();if(sw)st.swap=!st.swap;
    st.ov={k:'int',until:Date.now()+60000,sw};
  }
  cancelFlash();const fl=viewOf(st.cfg)==='court'&&!st.ov;flashing=fl;
  save();render();
  const p=$('#p'+(t^L()));p.classList.add('hit');setTimeout(()=>p.classList.remove('hit'),180);
  if(fl)startFlash(t);
}
function nextSet(){
  snap();const w=st.sets[st.sets.length-1].w;
  Object.assign(st,{s:[0,0],srv:w,pos:[[0,1],[0,1]],swap:!st.swap,intD:false,ral:[],ov:null});
  save();render();
}
function doUndo(){if(!undo.length)return;cancelFlash();redo.push(JSON.stringify(st));st=JSON.parse(undo.pop());save();render()}
function doRedo(){if(!redo.length)return;cancelFlash();undo.push(JSON.stringify(st));st=JSON.parse(redo.pop());save();render()}
function side(sd){
  const now=Date.now();if(now-last<st.cfg.lock*1000)return;last=now;wake();
  if(st.ov){
    if(st.ov.k==='set')return nextSet();
    if(st.ov.k==='end')return;
    st.ov=null;
  }
  point(sd^L());
}
function newGame(cfg){snap();st=fresh(cfg);save();render()}

/* ---------- Anzeige Spielstand ---------- */
function court(){
  const c=st.cfg,par=st.s[st.srv]%2,box=(sd,ct)=>sd===0?(ct?[10,10]:[10,50]):(ct?[125,50]:[125,10]);
  let g='<rect x="10" y="10" width="230" height="80" fill="none" stroke="currentColor" stroke-width="2"/>'+
    '<line x1="125" y1="4" x2="125" y2="96" stroke="currentColor" stroke-width="3"/>'+
    '<line x1="10" y1="50" x2="240" y2="50" stroke="currentColor" stroke-width="1.2"/>';
  if(st.done<0)[0,1].forEach(sd=>{
    const t=sd^L(),isS=t===st.srv;
    [0,1].forEach(ct=>{
      const [x,y]=box(sd,ct),pl=c.dbl?st.pos[t][ct]:(ct===par?0:-1),act=ct===par;
      if(act)g+=`<rect x="${x+2}" y="${y+2}" width="111" height="36" rx="4" fill="${isS?(t?'var(--b)':'var(--a)'):'none'}" stroke="${t?'var(--b)':'var(--a)'}" stroke-width="${isS?0:2.5}"/>`;
      if(pl>=0)g+=`<text x="${x+57}" y="${y+25}" text-anchor="middle" ${act&&isS?'style="fill:var(--on)"':''}>${esc(c.names[t][pl])}${act&&isS?' ●':''}</text>`;
    });
  });
  $('#court').innerHTML=g;$('#court').style.color='var(--mut)';
}
/* ---------- Spielfeld-Ansicht: echtes Badmintonfeld (13,40 × 6,10 m) mit Spielerpositionen ---------- */
const FD=$('#field'),SVGNS='http://www.w3.org/2000/svg';
const viewOf=c=>c.view||'num';
function buildField(){
  const ln=(x1,y1,x2,y2,c='ln')=>`<line class="${c}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"/>`;
  FD.innerHTML=`<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" class="ahd"/></marker></defs>
  <rect class="half" id="h0" x="0" y="0" width="6.7" height="6.1"/><rect class="half" id="h1" x="6.7" y="0" width="6.7" height="6.1"/>
  <rect class="bx s" id="bs" rx=".08"/><rect class="bx r" id="br" rx=".08"/>
  <rect class="ln" x="0" y="0" width="13.4" height="6.1" fill="none"/>`+
  ln(0,.46,13.4,.46)+ln(0,5.64,13.4,5.64)+ln(4.72,0,4.72,6.1)+ln(8.68,0,8.68,6.1)+ln(.76,0,.76,6.1)+ln(12.64,0,12.64,6.1)+
  ln(0,3.05,4.72,3.05)+ln(8.68,3.05,13.4,3.05)+ln(6.7,-.35,6.7,6.45,'net')+
  `<line id="arr" class="arr" marker-end="url(#ah)"/>`+
  [0,1].map(sd=>{const x=sd?13.4-2.6:2.6,h=sd?13.4-3.35:3.35;return `<text class="dg" id="d${sd}" x="${x}" y="3.05" dy=".35em" text-anchor="middle"></text><text class="stl" x="${h-.2}" y="-.55" dy=".35em" text-anchor="end">Sätze</text><g id="dt${sd}" class="fdots"></g><text class="svl" id="sl${sd}" x="${h}" y="6.45" dy=".35em" text-anchor="middle"></text>`}).join('')+
  [0,1].map(t=>[0,1].map(i=>`<g class="pl" id="c${t}${i}"><rect x="-1.65" y="-.56" width="3.3" height="1.12" rx=".56"/><text x="0" y="0" dy=".35em" text-anchor="middle"></text></g>`).join('')).join('');
}
buildField();
function fbox(sd,ct,dbl){ // ct 0 = rechtes, 1 = linkes Aufschlagfeld (aus Sicht des Spielers)
  const x0=sd?8.68:(dbl?.76:0),x1=sd?(dbl?12.64:13.4):4.72,top=[dbl?0:.46,3.05],bot=[3.05,dbl?6.1:5.64];
  const yy=(sd===0)===(ct===0)?bot:top;
  return {x:x0,y:yy[0],w:x1-x0,h:yy[1]-yy[0],cx:(x0+x1)/2,cy:(yy[0]+yy[1])/2};
}
const setR=(el,b)=>{el.setAttribute('x',b.x);el.setAttribute('y',b.y);el.setAttribute('width',b.w);el.setAttribute('height',b.h)};
const short=n=>{n=String(n);return n.length>16?n.slice(0,15)+'…':n};
function fieldRender(){
  const c=st.cfg,dbl=c.dbl,need=Math.ceil(c.best/2),live=st.done<0,par=st.s[st.srv]%2,o=1-st.srv;
  [0,1].forEach(sd=>{
    const t=sd^L(),d=$('#d'+sd);
    d.textContent=st.s[t];d.setAttribute('class','dg '+(t?'tb':'ta'));
    $('#h'+sd).setAttribute('class','half '+(t?'tb':'ta'));
    const x=(sd?13.4-3.35:3.35)+.12;
    $('#dt'+sd).innerHTML=Array.from({length:need},(_,i)=>`<circle cx="${x+.2+i*.5}" cy="-.55" r=".18" class="${i<won(t)?'on':''}"/>`).join('');
    if(!flashing)$('#sl'+sd).textContent=live&&st.srv===t?`Aufschlag von ${par?'links':'rechts'}`:'';
    [0,1].forEach(i=>{
      const g=$('#c'+t+i),show=dbl||i===0;g.style.display=show?'':'none';if(!show||flashing)return;
      const ct=dbl?st.pos[t].indexOf(i):par,b=fbox(sd,ct,dbl);
      const role=!live?'':t===st.srv&&ct===par?'srv':t===o&&ct===par?'rcv':'';
      g.style.transform=`translate(${b.cx}px,${b.cy}px)`;
      g.setAttribute('class',`pl ${t?'tb':'ta'} ${role}`);
      const tx=g.querySelector('text');tx.removeAttribute('textLength');tx.textContent=short(c.names[t][i]);
      try{if(tx.getComputedTextLength()>3){tx.setAttribute('textLength',3);tx.setAttribute('lengthAdjust','spacingAndGlyphs')}}catch(e){}
    });
  });
  if(flashing)return;
  const ss=st.srv^L(),bs=fbox(ss,par,dbl),br=fbox(1-ss,par,dbl),a=$('#arr');
  setR($('#bs'),bs);setR($('#br'),br);
  ['bs','br'].forEach(id=>$('#'+id).style.display=live?'':'none');
  a.style.display=live?'':'none';
  const dx=br.cx-bs.cx,dy=br.cy-bs.cy,len=Math.hypot(dx,dy),ux=dx/len,uy=dy/len;
  a.setAttribute('x1',bs.cx+ux*1.8);a.setAttribute('y1',bs.cy+uy*1.8);a.setAttribute('x2',br.cx-ux*1.9);a.setAttribute('y2',br.cy-uy*1.9);
}
/* Große Punktanzeige nach jedem Punkt (nur Spielfeld-Ansicht); danach startet die Aufschlag-Animation */
function startFlash(t){
  const f=$('#flash'),a=L(),b=1-a,big=x=>`<span class="${x===t?'w':''}">${st.s[x]}</span>`;
  f.innerHTML=`<div class="who">Punkt für ${team(t)}</div><div class="big">${big(a)}<i>:</i>${big(b)}</div>`;
  f.classList.remove('show');void f.offsetWidth;f.classList.add('show');
  flashT.push(setTimeout(()=>f.classList.remove('show'),1500));
  flashT.push(setTimeout(()=>{flashing=false;render();pop($('#d'+(t^L())),'pop');pop($('#arr'),'pop');pop($('#bs'),'pop')},1950));
}
function cancelFlash(){flashT.forEach(clearTimeout);flashT=[];if(flashing){flashing=false;$('#flash').classList.remove('show')}}
function pop(el,cls){el.classList.remove(cls);void el.getBoundingClientRect();el.classList.add(cls)}
function render(){
  const c=st.cfg,need=Math.ceil(c.best/2);
  const th=theme(c);document.body.classList.toggle('mono',th!=='color');document.body.classList.toggle('light',th==='light');
  document.querySelector('meta[name=theme-color]').content=th==='light'?'#ffffff':th==='dark'?'#000000':'#121416';
  [0,1].forEach(sd=>{
    const t=sd^L(),p=$('#p'+sd),isS=st.srv===t&&st.done<0,sp=isS?srvPlayer(t):-1;
    p.className='pan '+(t?'tb':'ta')+(isS?' srv':'');
    p.querySelector('.num').textContent=st.s[t];
    p.querySelector('.nm').innerHTML=c.names[t].slice(0,nPer()).map((n,i)=>`<span class="${i===sp?'me':''}">${esc(n)}</span>`).join('<i>/</i>');
    p.querySelector('.dots').innerHTML=Array.from({length:need},(_,i)=>`<b class="${i<won(t)?'on':''}"></b>`).join('');
    p.querySelector('.sv').innerHTML=isS?`${SH}Aufschlag von ${st.s[t]%2?'links':'rechts'}`:'';
  });
  const no=st.ov&&st.ov.k!=='int'?st.sets.length:st.sets.length+1,l=L();
  $('#info').innerHTML=`<span>Satz ${no}</span>`+st.sets.map(x=>`<span class="chip ${x.w?'tb':'ta'} w">${x.s[l]}:${x.s[1-l]}</span>`).join('');
  $('#ral').innerHTML=st.ral.map(t=>`<span class="${t?'tb':'ta'}"></span>`).join('');
  $('#demo').textContent=st.demo?'Beispielstand, wird nicht gespeichert. Menü › Neues Spiel startet ein echtes Spiel.':'';
  const cv=viewOf(c)==='court';document.body.classList.toggle('cv',cv);
  if(cv)fieldRender();else court();overlay();tick();
}
function overlay(){
  const o=st.ov,ov=$('#ov');ov.classList.toggle('show',!!o);if(!o)return;
  const ls=st.sets[st.sets.length-1];
  if(o.k==='int')$('#ovc').innerHTML=`<h2>Pause</h2><p>Intervall bei ${Math.ceil(st.cfg.target/2)} Punkten${o.sw?' · <b>Seitenwechsel</b>':''}</p><div class="cd" data-u="${o.until}"></div><p>Der nächste Punkt (Klick/Tippen) setzt das Spiel fort.</p>`;
  else if(o.k==='set')$('#ovc').innerHTML=`<h2>Satz ${st.sets.length} an ${team(ls.w)}</h2><p>${ls.s[ls.w]}:${ls.s[1-ls.w]} · Sätze ${won(0)}:${won(1)} · danach Seitenwechsel</p><div class="cd" data-u="${o.until}"></div><p>Klick oder Tippen startet Satz ${st.sets.length+1}. Mausrad ↓ nimmt den letzten Punkt zurück.</p>`;
  else $('#ovc').innerHTML=`<h2>Sieg für ${team(st.done)}</h2><p>${st.sets.map(x=>x.s[st.done]+':'+x.s[1-st.done]).join(' · ')} · ${st.start?Math.round((Date.now()-st.start)/60000)+' min':''}</p>
    <p><b>${isRec()?'Ergebnis gespeichert.':'Beispielspiel, nicht gespeichert.'}</b></p>
    <div class="row"><button class="btn" id="oUndo">Letzten Punkt zurück</button><button class="btn" id="oRev">Revanche</button><button class="btn pri" id="oNew">Neues Spiel</button><button class="btn" id="oStat">Auswertung</button></div>`;
}
function tick(){
  $('#clock').textContent=(st.start?Math.floor((Date.now()-st.start)/60000):0)+' min';
  const cd=$('#ovc .cd');if(cd){const r=+cd.dataset.u-Date.now();cd.textContent=r>0?mmss(r):'Weiter!'}
}
setInterval(tick,1000);

async function wake(){if(wl||!navigator.wakeLock)return;try{wl=await navigator.wakeLock.request('screen');wl.addEventListener('release',()=>{wl=null})}catch(e){}}
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')wake()});

/* ---------- Eingaben: Touch, Maus, Tastatur ---------- */
const menuOpen=()=>$('#menu').classList.contains('show');
document.addEventListener('contextmenu',e=>{if(!menuOpen())e.preventDefault()});
document.addEventListener('pointerup',e=>{
  if(menuOpen()||e.target.closest('header,#ovc .row'))return;
  if(e.pointerType==='mouse'){
    if(e.button===0)side(0);else if(e.button===2)side(1);else if(e.button===1)doUndo();
  }else{
    const p=e.target.closest('.pan'),fd=e.target.closest('#field');
    if(fd&&!st.ov){const r=fd.getBoundingClientRect();side(e.clientX<r.left+r.width/2?0:1)}
    else if(p)side(+p.dataset.side);
    else if(st.ov&&st.ov.k==='set')nextSet();
    else if(st.ov&&st.ov.k==='int'){st.ov=null;save();render()}
  }
});
document.addEventListener('mousedown',e=>{if(e.button===1&&!menuOpen())e.preventDefault()});
let wt=0;
document.addEventListener('wheel',e=>{if(menuOpen())return;e.preventDefault();const n=Date.now();if(n-wt<350)return;wt=n;e.deltaY>0?doUndo():doRedo()},{passive:false});
document.addEventListener('keydown',e=>{
  if(menuOpen()){if(e.key==='Escape')closeMenu();return}
  const k=e.key;
  if(['ArrowLeft','PageUp','a','A'].includes(k))side(0);
  else if(['ArrowRight','PageDown','l','L'].includes(k))side(1);
  else if(['Backspace','ArrowDown','z','Z'].includes(k))doUndo();
  else if(['ArrowUp','y','Y'].includes(k))doRedo();
  else if((k===' '||k==='Enter')&&st.ov&&st.ov.k==='set')nextSet();
  else return;
  e.preventDefault();
});
$('#ovc').addEventListener('click',e=>{
  const id=e.target.id;
  if(id==='oUndo')doUndo();
  if(id==='oRev')newGame({...st.cfg});
  if(id==='oNew')openMenu('spiel');
  if(id==='oStat')openMenu('stat');
});
$('#bUndo').onclick=doUndo;
$('#bSwap').onclick=()=>{snap();st.swap=!st.swap;save();render()};
$('#bFull').onclick=()=>{const d=document;try{const r=d.fullscreenElement?d.exitFullscreen():d.documentElement.requestFullscreen&&d.documentElement.requestFullscreen();r&&r.catch&&r.catch(()=>{})}catch(e){}};
$('#bCfg').onclick=()=>openMenu('spiel');

/* ---------- Menü ---------- */
let tab='spiel';
function openMenu(t){tab=t||tab;$('#menu').classList.add('show');showTab()}
function closeMenu(){$('#menu').classList.remove('show')}
function showTab(){
  document.querySelectorAll('.tab').forEach(b=>b.setAttribute('aria-selected',b.dataset.tab===tab));
  ['spiel','stat','spieler'].forEach(t=>$('#t-'+t).hidden=t!==tab);
  if(tab==='spiel')initSetup();if(tab==='stat')rStats();if(tab==='spieler')rPlayers();
}
document.querySelector('.tabs').addEventListener('click',e=>{const b=e.target.closest('.tab');if(b){tab=b.dataset.tab;showTab()}});
$('#mClose').onclick=closeMenu;

/* ---------- Neues Spiel ---------- */
const f=$('#cf'),radio=(n,v)=>{const r=f.querySelector(`input[name=${n}][value="${v}"]`);if(r)r.checked=true},val=n=>f.querySelector(`input[name=${n}]:checked`)?.value;
let dr=null;
function initSetup(){
  const c=st.cfg;
  dr={teams:st.demo?[[null,null],[null,null]]:c.teams.map(t=>[...t])};
  radio('dbl',c.dbl?1:0);radio('first',c.first);radio('best',c.best);radio('target',c.target);radio('lock',c.lock);radio('theme',theme(c));radio('view',viewOf(c));
  note('');rSetup();
}
const drDbl=()=>val('dbl')==='1';
const order=()=>drDbl()?[[0,0],[0,1],[1,0],[1,1]]:[[0,0],[1,0]];
const chosen=()=>order().map(([t,i])=>dr.teams[t][i]).filter(Boolean);
function note(t){const n=$('#sNote');n.hidden=!t;n.textContent=t}
function rSetup(){
  const n=drDbl()?2:1,used=new Set(chosen()),nx=order().find(([t,i])=>!dr.teams[t][i]);
  $('#teams').innerHTML=[0,1].map(t=>`<div class="team ${t?'b':''}"><b>Team ${t?'B':'A'}</b>`+
    Array.from({length:n},(_,i)=>{const p=player(dr.teams[t][i]);
      return `<button type="button" class="slot ${p?'f':''} ${nx&&nx[0]===t&&nx[1]===i?'next':''}" data-t="${t}" data-i="${i}"><span>${p?esc(p.name):'Spieler '+(i+1)+' wählen'}</span><span>${p?'✕':''}</span></button>`}).join('')+'</div>').join('');
  const act=db.players.filter(p=>!p.arch).sort((a,b)=>a.name.localeCompare(b.name,'de'));
  $('#roster').innerHTML=act.length?act.map(p=>`<button type="button" class="pc" data-id="${esc(p.id)}" ${used.has(p.id)?'disabled':''}>${esc(p.name)}</button>`).join(''):'<p class="note">Noch keine Spieler. Lege unten die Spieler eurer Runde an.</p>';
  const running=!st.demo&&st.done<0&&(st.s[0]+st.s[1]+st.sets.length)>0;
  $('#bStart').textContent=running?'Neues Spiel starten (laufendes verwerfen)':'Spiel starten';
  $('#bBal').disabled=!drDbl();
}
$('#teams').addEventListener('click',e=>{const s=e.target.closest('.slot');if(!s)return;dr.teams[+s.dataset.t][+s.dataset.i]=null;rSetup()});
$('#roster').addEventListener('click',e=>{const b=e.target.closest('.pc');if(!b||b.disabled)return;const nx=order().find(([t,i])=>!dr.teams[t][i]);if(nx){dr.teams[nx[0]][nx[1]]=b.dataset.id;rSetup()}});
f.addEventListener('change',e=>{if(e.target.name==='dbl'){if(!drDbl()){dr.teams[0][1]=null;dr.teams[1][1]=null}rSetup()}});
function quickAdd(){const p=addPlayer($('#qName').value);$('#qName').value='';if(!p)return;const nx=order().find(([t,i])=>!dr.teams[t][i]);if(nx&&!chosen().includes(p.id))dr.teams[nx[0]][nx[1]]=p.id;rSetup()}
$('#qAdd').onclick=quickAdd;
$('#qName').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();quickAdd()}});
$('#bClr').onclick=()=>{dr.teams=[[null,null],[null,null]];note('');rSetup()};
$('#bMix').onclick=()=>{
  const ids=chosen(),o=order();if(ids.length<o.length)return note('Erst alle Plätze füllen, dann mischen.');
  for(let i=ids.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[ids[i],ids[j]]=[ids[j],ids[i]]}
  o.forEach(([t,i],k)=>dr.teams[t][i]=ids[k]);note('Teams zufällig gemischt.');rSetup();
};
$('#bBal').onclick=()=>{
  const ids=chosen();if(!drDbl()||ids.length<4)return note('Für das Ausgleichen vier Doppelspieler wählen.');
  const R=calc(realGames()).R,r=id=>R[id]??1000,[a,b,c,d]=ids;
  const opts=[[[a,b],[c,d]],[[a,c],[b,d]],[[a,d],[b,c]]].map(p=>({p,diff:Math.abs(r(p[0][0])+r(p[0][1])-r(p[1][0])-r(p[1][1]))})).sort((x,y)=>x.diff-y.diff);
  dr.teams=opts[0].p.map(t=>[...t]);
  const av=t=>Math.round((r(t[0])+r(t[1]))/2);
  note(`Teams nach Wertung ausgeglichen: Ø ${av(dr.teams[0])} gegen Ø ${av(dr.teams[1])}.`);rSetup();
};
function cfgFromForm(){
  const dbl=drDbl(),n=dbl?2:1;
  const teams=dr.teams.map(t=>[t[0],dbl?t[1]:null]);
  return {dbl,best:+val('best'),target:+val('target'),lock:+val('lock'),theme:val('theme'),view:val('view'),first:+val('first'),
    teams,names:teams.map((t,ti)=>t.map((id,i)=>i<n?(player(id)?.name||`Team ${ti?'B':'A'}`):''))};
}
f.addEventListener('submit',e=>{
  e.preventDefault();
  if(chosen().length<order().length)return note('Bitte alle Plätze mit Spielern aus der Liste füllen, damit das Ergebnis gespeichert werden kann.');
  newGame(cfgFromForm());closeMenu();
});
$('#bApply').onclick=()=>{
  const c=cfgFromForm();
  if(st.demo||chosen().length<order().length){c.teams=st.cfg.teams;c.names=st.cfg.names;c.dbl=st.cfg.dbl}
  snap();st.cfg=c;save();render();closeMenu();
};

/* ---------- Auswertung ---------- */
function calc(G){
  const R={},P={},pairs={},r=id=>R[id]??(R[id]=1000);
  for(const g of G){
    const ra=g.t.map(tm=>tm.reduce((s,id)=>s+r(id),0)/tm.length);
    const e0=1/(1+10**((ra[1]-ra[0])/400)),E=[e0,1-e0];
    g.t.forEach((tm,i)=>{
      const S=g.w===i?1:0,ws=g.sets.filter(x=>x[i]>x[1-i]).length,ls=g.sets.length-ws;
      const pf=g.sets.reduce((s,x)=>s+x[i],0),pa=g.sets.reduce((s,x)=>s+x[1-i],0);
      tm.forEach(id=>{
        const p=P[id]??(P[id]={id,g:0,w:0,ws:0,ls:0,pf:0,pa:0,h:[]});
        p.g++;p.w+=S;p.ws+=ws;p.ls+=ls;p.pf+=pf;p.pa+=pa;R[id]+=KF*(S-E[i]);p.h.push(R[id]);
      });
      if(tm.length===2){const ids=[...tm].sort(),k=ids.join('|'),q=pairs[k]??(pairs[k]={ids,g:0,w:0,e:0});q.g++;q.w+=S;q.e+=E[i]}
    });
  }
  return {R,P,pairs};
}
function demoData(){
  let seed=11;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
  const names=['Anna','Ben','Clara','David','Eva','Felix','Greta','Hannes','Ida','Jonas','Kim','Lena'];
  const str=[1.0,0.55,0.9,1.25,0.45,0.85,0.7,1.1,0.5,0.95,0.6,0.8],syn={'d1|d4':0.6,'d0|d3':-0.5,'d2|d7':0.35,'d5|d9':-0.3};
  const P=names.map((n,i)=>({id:'d'+i,name:n})),G=[];let t=Date.now()-150*DAY;
  for(let k=0;k<70;k++){
    t+=(0.6+rnd()*2.4)*DAY*0.85;const pool=[...P.keys()].sort(()=>rnd()-.5).slice(0,4);
    const tm=[[pool[0],pool[1]],[pool[2],pool[3]]].map(x=>x.map(i=>'d'+i));
    const sv=tm.map(x=>str[+x[0].slice(1)]+str[+x[1].slice(1)]+(syn[[...x].sort().join('|')]||0));
    const w=rnd()<1/(1+Math.exp(-(sv[0]-sv[1])*2.2))?0:1,three=rnd()<0.35,sets=[];
    const mk=win=>{const lo=rnd()<0.12?[22,20]:[21,8+Math.floor(rnd()*12)];return win===0?lo:[lo[1],lo[0]]};
    if(three){sets.push(mk(w),mk(1-w),mk(w))}else{sets.push(mk(w),mk(w))}
    G.push({id:'g'+k,start:t-40*60000,end:t,type:'d',best:3,target:21,t:tm,n:tm.map(x=>x.map(id=>names[+id.slice(1)])),sets,w});
  }
  return {P,G};
}
let sf={type:'all',range:'all',who:'',demo:false},sure=null;
function rStats(){
  const real=realGames(),dm=sf.demo&&!real.length;
  const src=dm?demoData():{P:db.players,G:real};
  const nm={};src.P.forEach(p=>nm[p.id]=p.name);
  src.G.forEach(g=>g.t.forEach((tm,i)=>tm.forEach((id,j)=>{if(!(id in nm))nm[id]=g.n?.[i]?.[j]||'?'})));
  const since=sf.range==='all'?0:Date.now()-(+sf.range)*DAY;
  const G=src.G.filter(g=>(sf.type==='all'||g.type===sf.type)&&g.end>=since).sort((a,b)=>a.end-b.end);
  const {R,P,pairs}=calc(G);
  const N=id=>esc(nm[id]||'?');
  const ppl=Object.values(P).sort((a,b)=>(b.g>=MINR)-(a.g>=MINR)||R[b.id]-R[a.id]);
  let rank=0;
  const filt=`<div class="filters">
    <label>Spielart<select class="inp" id="fType">${[['all','Alle'],['d','Doppel'],['s','Einzel']].map(([v,l])=>`<option value="${v}" ${sf.type===v?'selected':''}>${l}</option>`).join('')}</select></label>
    <label>Zeitraum<select class="inp" id="fRange">${[['all','Gesamter Zeitraum'],['365','Letzte 12 Monate'],['90','Letzte 3 Monate'],['30','Letzte 30 Tage']].map(([v,l])=>`<option value="${v}" ${sf.range===v?'selected':''}>${l}</option>`).join('')}</select></label>
    <label>Partner von<select class="inp" id="fWho"><option value="">allen Spielern</option>${Object.keys(P).sort((a,b)=>String(nm[a]).localeCompare(nm[b],'de')).map(id=>`<option value="${esc(id)}" ${sf.who===id?'selected':''}>${N(id)}</option>`).join('')}</select></label>
    ${real.length?'':`<button class="btn" id="fDemo">${dm?'Beispieldaten ausblenden':'Beispieldaten ansehen'}</button>`}
  </div>`;
  if(!G.length){
    $('#t-stat').innerHTML=`<h3>Auswertung</h3>${filt}<div class="empty">${real.length?'Keine Spiele in dieser Auswahl.':'Noch keine gespeicherten Spiele. Sobald ein Spiel mit Spielern aus der Liste zu Ende ist, erscheint es hier.'}</div>`;
    return;
  }
  const pl=Object.values(pairs).filter(q=>q.g>=MINP&&(!sf.who||q.ids.includes(sf.who))).sort((a,b)=>(b.w-b.e)-(a.w-a.e));
  const top=ppl.find(p=>p.g>=MINR),bestPair=pl[0];
  $('#t-stat').innerHTML=`<h3>Auswertung${dm?' – Beispieldaten':''}</h3>${dm?'<p class="msg">Erfundene Beispieldaten, damit du siehst, wie die Auswertung aussieht. Sie werden nicht gespeichert.</p>':''}${filt}
  <div class="kpis"><div><b>${G.length}</b>Spiele</div><div><b>${Object.keys(P).length}</b>Spieler</div>
    ${top?`<div><b>${N(top.id)}</b>vorn in der Rangliste</div>`:''}
    ${bestPair&&bestPair.w-bestPair.e>=0.5?`<div><b>${N(bestPair.ids[0])} &amp; ${N(bestPair.ids[1])}</b>passen am besten zusammen</div>`:''}</div>
  <h4>Rangliste</h4>
  <table class="stack"><thead><tr><th>Platz</th><th>Spieler</th><th class="n">Wertung</th><th class="n">Form (5 Sp.)</th><th class="n">Spiele</th><th class="n">Siege</th><th class="n">Sätze</th><th class="n">Punkte</th></tr></thead><tbody>
  ${ppl.map(p=>{const ok=p.g>=MINR,h=p.h,fm=h[h.length-1]-(h.length>5?h[h.length-6]:1000);
    return `<tr class="${ok?'':'dim'}"><td class="rk">${ok?++rank:'–'}</td><td class="who">${N(p.id)}</td><td class="n"><b>${de(R[p.id])}</b></td><td class="n ${fm>0?'pos':fm<0?'neg':''}">${sgn(fm)}</td><td class="n">${p.g}</td><td class="n"><span class="bar">${pct(p.w/p.g)}<i><b style="width:${p.w/p.g*100}%"></b></i></span></td><td class="n">${p.ws}:${p.ls}</td><td class="n">${sgn(p.pf-p.pa)}</td></tr>`}).join('')}
  </tbody></table>
  <p class="note">Wertung nach dem Elo-Prinzip: Alle starten bei 1000. Ein Sieg gegen stärkere Gegner bringt mehr als gegen schwächere, im Doppel zählt der Schnitt beider Partner. Platzierung ab ${MINR} Spielen.</p>
  <h4>Wer passt zusammen? (Doppel)</h4>
  ${pl.length?`<table class="stack"><thead><tr><th>Paar</th><th class="n">Spiele</th><th class="n">Siege</th><th class="n">Erwartet</th><th class="n">Über/unter Erwartung</th></tr></thead><tbody>
  ${pl.map(q=>{const d=q.w-q.e;return `<tr><td class="who">${N(q.ids[0])} &amp; ${N(q.ids[1])}</td><td class="n">${q.g}</td><td class="n">${q.w} (${pct(q.w/q.g)})</td><td class="n">${pct(q.e/q.g)}</td><td class="n ${d>0.05?'pos':d<-0.05?'neg':''}">${sgn(d,1)} Siege</td></tr>`}).join('')}
  </tbody></table>
  <p class="note">„Erwartet“ ist die Siegchance, die sich vor jedem Spiel aus den Wertungen beider Paare ergab. Ein Plus heißt: Die beiden gewinnen zusammen öfter, als ihre Einzelstärke vermuten lässt. Ab ${MINP} gemeinsamen Spielen.</p>`
  :'<div class="empty">Noch keine Paare mit mindestens '+MINP+' gemeinsamen Doppeln in dieser Auswahl.</div>'}
  <h4>Gespielte Spiele</h4>
  <div class="scroll"><table class="stack"><thead><tr><th>Datum</th><th>Sieger</th><th>Gegner</th><th class="n">Ergebnis</th><th></th></tr></thead><tbody>
  ${G.slice().reverse().slice(0,100).map(g=>{const w=g.w,tn=i=>g.t[i].map(N).join(' / ');
    return `<tr><td class="n">${dstr(g.end)}</td><td class="who">${tn(w)}</td><td>${tn(1-w)}</td><td class="n">${g.sets.map(x=>x[w]+':'+x[1-w]).join(' · ')}</td><td class="n">${dm?'':`<button class="del ${sure===g.id?'sure':''}" data-del="${esc(g.id)}">${sure===g.id?'Wirklich löschen?':'Löschen'}</button>`}</td></tr>`}).join('')}
  </tbody></table></div>`;
}
$('#t-stat').addEventListener('change',e=>{
  if(e.target.id==='fType')sf.type=e.target.value;if(e.target.id==='fRange')sf.range=e.target.value;if(e.target.id==='fWho')sf.who=e.target.value;rStats();
});
$('#t-stat').addEventListener('click',e=>{
  if(e.target.id==='fDemo'){sf.demo=!sf.demo;sf.who='';return rStats()}
  const d=e.target.closest('[data-del]');if(!d)return;
  const id=d.dataset.del;
  if(sure!==id){sure=id;return rStats()}
  sure=null;const g=db.games.find(x=>x.id===id);if(g){for(const k of Object.keys(g))if(!['id','end'].includes(k))delete g[k];g.del=true;g.end=Date.now();saveDb()}
  rStats();
});

/* ---------- Spielerliste & Daten ---------- */
function rPlayers(){
  const cnt={};realGames().forEach(g=>g.t.flat().forEach(id=>cnt[id]=(cnt[id]||0)+1));
  const ps=db.players.slice().sort((a,b)=>(!!a.arch-!!b.arch)||a.name.localeCompare(b.name,'de'));
  $('#plist').innerHTML=ps.length?ps.map(p=>`<div class="pl ${p.arch?'arch':''}"><input class="inp" data-ren="${esc(p.id)}" value="${esc(p.name)}" maxlength="24" aria-label="Name"><span class="cnt">${cnt[p.id]||0} Spiele</span>
    ${cnt[p.id]?`<button type="button" class="del" data-arch="${esc(p.id)}">${p.arch?'Einblenden':'Ausblenden'}</button>`:`<button type="button" class="del" data-rm="${esc(p.id)}">Löschen</button>`}</div>`).join(''):'<div class="empty">Noch keine Spieler angelegt.</div>';
  const rg=realGames();
  $('#dInfo').textContent=`Auf diesem Gerät (Kennung ${db.dev}): ${db.players.length} Spieler, ${rg.length} Spiele`+(rg.length?`, letztes am ${dstr(Math.max(...rg.map(g=>g.end)))}.`:'.');
  $('#dShare').hidden=!(navigator.canShare&&navigator.canShare({files:[new File(['{}'],'x.json',{type:'application/json'})]}));
}
function pAdd(){if(addPlayer($('#pName').value))$('#pName').value='';rPlayers()}
$('#pAdd').onclick=pAdd;
$('#pName').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();pAdd()}});
$('#plist').addEventListener('change',e=>{
  const id=e.target.dataset.ren;if(!id)return;const p=player(id),v=e.target.value.trim().slice(0,24);
  if(!p)return;
  if(!v||db.players.some(x=>x!==p&&norm(x.name)===norm(v))){e.target.value=p.name;return dmsg('Dieser Name ist leer oder schon vergeben.')}
  p.name=v;p.upd=Date.now();saveDb();dmsg('');
});
$('#plist').addEventListener('click',e=>{
  const a=e.target.dataset.arch,r=e.target.dataset.rm;
  if(a){const p=player(a);p.arch=!p.arch;p.upd=Date.now();saveDb();rPlayers()}
  if(r){db.players=db.players.filter(p=>p.id!==r);saveDb();rPlayers()}
});
function dmsg(t){const m=$('#dMsg');m.hidden=!t;m.textContent=t}
function exportFile(){
  const data={app:'satzball',v:1,exported:Date.now(),dev:db.dev,players:db.players,games:db.games};
  const name=`satzball-${today()}-${db.dev}.json`;
  return new File([JSON.stringify(data)],name,{type:'application/json'});
}
$('#dExp').onclick=()=>{
  try{const fl=exportFile(),a=document.createElement('a');a.href=URL.createObjectURL(fl);a.download=fl.name;document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(a.href),5000);dmsg(`Export „${fl.name}“ erstellt. Falls kein Download startet: „Teilen …“ verwenden.`)}
  catch(e){dmsg('Export ist in dieser Umgebung nicht möglich.')}
};
$('#dShare').onclick=async()=>{try{await navigator.share({files:[exportFile()],title:'Satzball-Daten'})}catch(e){}};
$('#dFile').addEventListener('change',async e=>{
  const fl=e.target.files[0];e.target.value='';if(!fl)return;
  try{const r=merge(JSON.parse(await fl.text()));dmsg(`Import fertig: ${r.ng} neue Spiele, ${r.np} neue Spieler${r.nd?`, ${r.nd} gelöschte Spiele übernommen`:''}.`);rPlayers()}
  catch(err){dmsg('Diese Datei ist kein gültiger Satzball-Export.')}
});
function merge(inc){
  if(!inc||inc.app!=='satzball'||!Array.isArray(inc.games)||!Array.isArray(inc.players))throw new Error('format');
  const map={};let np=0,ng=0,nd=0;
  for(const p of inc.players){
    if(!p||typeof p.id!=='string'||typeof p.name!=='string')continue;
    let mine=player(p.id)||db.players.find(x=>norm(x.name)===norm(p.name));
    if(!mine){mine={id:p.id,name:p.name.trim().slice(0,24),arch:!!p.arch,upd:+p.upd||0};db.players.push(mine);np++}
    else if(mine.id===p.id&&(+p.upd||0)>(mine.upd||0)&&!db.players.some(x=>x!==mine&&norm(x.name)===norm(p.name))){mine.name=p.name.trim().slice(0,24);mine.arch=!!p.arch;mine.upd=+p.upd}
    map[p.id]=mine.id;
  }
  for(const g of inc.games){
    if(!g||typeof g.id!=='string')continue;
    const ex=db.games.find(x=>x.id===g.id);
    if(g.del){if(ex&&!ex.del){for(const k of Object.keys(ex))if(!['id','end'].includes(k))delete ex[k];ex.del=true;nd++}else if(!ex)db.games.push({id:g.id,del:true,end:+g.end||Date.now()});continue}
    if(ex)continue;
    const okT=Array.isArray(g.t)&&g.t.length===2&&g.t.every(t=>Array.isArray(t)&&t.length>=1&&t.length<=2&&t.every(id=>typeof id==='string'));
    const okS=Array.isArray(g.sets)&&g.sets.length&&g.sets.every(x=>Array.isArray(x)&&x.length===2&&x.every(Number.isFinite));
    if(!okT||!okS||(g.w!==0&&g.w!==1)||!Number.isFinite(+g.end))continue;
    db.games.push({id:g.id,start:+g.start||+g.end,end:+g.end,dev:String(g.dev||'').slice(0,8),type:g.t[0].length===2?'d':'s',best:+g.best||3,target:+g.target||21,
      t:g.t.map(t=>t.map(id=>map[id]||id)),n:Array.isArray(g.n)?g.n.map(t=>Array.isArray(t)?t.map(x=>String(x).slice(0,24)):[]):[[],[]],sets:g.sets.map(x=>[+x[0],+x[1]]),w:g.w});
    ng++;
  }
  saveDb();return {np,ng,nd};
}

render();
}
