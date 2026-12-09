(function(){'use strict';
const R=[{"n": "Węgiel kamienny", "c": "f1", "e": 0.27752514409650086, "w": 0.296773390700088, "g": 326.1683648143855, "d": 279.0615333004242, "u": 47.10683151396205, "x": [["spalanie węgla (CO₂)", 277.0268975197598], ["metan z kopalń", 32.989742627291726], ["wydobycie i przeróbka węgla", 6.072889167201589], ["transport paliwa", 5.017846345428721], ["infrastruktura elektrowni", 0.5267327041584302], ["pozostałe", 4.53425645054586]]}, {"n": "Węgiel brunatny", "c": "f2", "e": 0.16526920311007223, "w": 0.17673174063184308, "g": 214.5641812492071, "d": 203.85576118753679, "u": 10.708420061670266}, {"n": "Gaz ziemny", "c": "f3", "e": 0.12910276491622008, "w": 0.13805691523078856, "g": 65.5542221014809, "d": 52.64202800134396, "u": 12.91219410013696}, {"n": "Inne paliwa kopalne i odpady", "c": "f4", "e": 0.024909279931164412, "w": 0.02663690704183125, "g": 21.394573641263083, "d": 16.805008486166276, "u": 4.589565155096761}, {"n": "Import", "c": "i", "e": 0.09745124707638757, "w": 0.10421015046029561, "g": 26.35610235181487, "d": 21.526349668035554, "u": 4.829752683779321}, {"n": "Energia wiatru", "c": "r", "e": 0.13327580876398148, "w": 0.142519387906092, "g": 2.008312663261482, "d": 0.006140763341562093, "u": 2.0021718999199183}, {"n": "Fotowoltaika", "c": "r", "e": 0.11386897001399447, "w": 0.12176655357335553, "g": 3.7034369875936193, "d": 0.0, "u": 3.703436987593622}, {"n": "Energia wody, biomasa, biogaz", "c": "r", "e": 0.052075947102743526, "w": 0.055687766403701794, "g": 3.7896154669926614, "d": 0.32963443455959685, "u": 3.459981032433061}, {"n": "Magazyny energii", "c": "i", "e": 0.0065216349889353755, "w": 0.006973954503746477, "g": 0.11448749148198108, "d": 0.08609417259556118, "u": 0.028393318886419747}, {"n": "Przesył i dystrybucja", "c": "g", "e": 0.0, "w": 0, "g": 6.37723909126722, "d": 0.0, "u": 6.377239091267206}],VAR=[{"k": "q015", "n": "Alokacja według egzergii, q = 0,15", "o": "dolna granica zakresu współczynnika jakości ciepła", "v": 678.1188163926092}, {"k": "selected", "n": "Alokacja według egzergii, q = 0,20", "o": "wynik główny modelu v5", "v": 670.0305358587492}, {"k": "q026", "n": "Alokacja według egzergii, q = 0,26", "o": "górna granica zakresu współczynnika jakości ciepła", "v": 660.830594786371}, {"k": "q035", "n": "Alokacja według egzergii, q = 0,35", "o": "wartość według Itten i in. (2023)", "v": 647.9677227098615}, {"k": "agm", "n": "Metoda alternatywnego wytwarzania", "o": "PCR 2007:08, wariant uproszczony", "v": 628.5110620271697}, {"k": "econ", "n": "Alokacja ekonomiczna całej produkcji", "o": "według cen energii elektrycznej i ciepła podanych przez URE za 2024 r.", "v": 607.3438084110998}, {"k": "q1_energy", "n": "Alokacja według energii", "o": "1 kWh ciepła = 1 kWh energii elektrycznej", "v": 578.8304844115398}];
const COL={f1:'#11294a',f2:'#2d4a78',f3:'#5f7aa6',f4:'#9db0cf',i:'#b9c3d2',r:'#cfe0f3',g:'#6f7d92'},HL='#bd183d';
const pl=(x,d=1)=>x.toLocaleString('pl-PL',{minimumFractionDigits:d,maximumFractionDigits:d});
const T=R.reduce((a,r)=>a+r.g,0),NS='http://www.w3.org/2000/svg',sk=document.getElementById('sk'),skm=document.getElementById('skm');
const GAP=5,Y0=0,H=34,Y1=206;
function lay(key){let n=R.filter(r=>r[key]>0).length,av=1000-GAP*(n-1),x=0;return R.map(r=>{const w=r[key]>0?Math.max(r[key]/(key=='e'?1:T)*av,2):0,o={x,w};if(w)x+=w+GAP;return o})}
const A=lay('e'),Bt=lay('g');let sel=0;
function el(t,a){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e}
function draw(sk){R.forEach((r,i)=>{const a=A[i],b=Bt[i],c=COL[r.c];
 if(a.w&&b.w){const m=(Y0+H+Y1)/2;sk.append(el('path',{class:'rb',d:`M${a.x},${H}C${a.x},${m} ${b.x},${m} ${b.x},${Y1}L${b.x+b.w},${Y1}C${b.x+b.w},${m} ${a.x+a.w},${m} ${a.x+a.w},${H}Z`,fill:c,'data-i':i}))}
 if(a.w)sk.append(el('rect',{class:'s',x:a.x,y:Y0,width:a.w,height:H,fill:c,'data-i':i}));
 if(b.w)sk.append(el('rect',{class:'s',x:b.x,y:Y1,width:b.w,height:H,fill:c,'data-i':i}))})}
function hl(svg,i){svg.querySelectorAll('[data-i]').forEach(e=>{const on=+e.dataset.i===i,rb=e.classList.contains('rb');e.style.fill=on?HL:'';e.style.opacity=on?(rb?.55:1):(rb?.28:.7)})}
if(skm){draw(skm);const cap=document.getElementById('skm-l'),RM=matchMedia('(prefers-reduced-motion:reduce)').matches,ORD=[0,1,2,5,6,4];let k=0,tm=null;
 const show=i=>{const r=R[i];hl(skm,i);cap.innerHTML=`<b>${r.n}</b>: ${pl(r.e*100)}% energii · ${pl(r.g/T*100)}% śladu węglowego (${pl(r.g,0)} g)`};
 const run=()=>{clearInterval(tm);if(!RM)tm=setInterval(()=>{k=(k+1)%ORD.length;show(ORD[k])},3200)};
 show(ORD[0]);if(!RM)skm.classList.add('anim');run();
 skm.addEventListener('mouseover',e=>{const i=e.target.dataset.i;if(i!=null){clearInterval(tm);show(+i)}});skm.addEventListener('mouseleave',run);
 skm.addEventListener('click',e=>{const i=e.target.dataset.i;if(i!=null&&sk){pick(+i);document.getElementById('hs-title').scrollIntoView({behavior:RM?'auto':'smooth'})}})}
if(!sk)return;draw(sk);document.getElementById('tt').textContent=pl(T,0)+' g';
sk.addEventListener('click',e=>{const i=e.target.dataset.i;if(i!=null)pick(+i)});
const lg=document.getElementById('lg');
lg.innerHTML=R.map((r,i)=>`<li><button data-i="${i}" aria-pressed="false"><i style="background:${COL[r.c]}"></i><span>${r.n}</span><span>${r.e?pl(r.e*100)+'%':'—'}</span><span>${pl(r.g)} g</span></button></li>`).join('');
lg.querySelectorAll('button').forEach(b=>b.onclick=()=>pick(+b.dataset.i));
function pick(i){sel=i;const r=R[i];
 hl(sk,i);
 lg.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.i===i));
 let h=`<h4>${r.n}</h4><dl><dt>Udział w energii sieci krajowej</dt><dd>${r.e?pl(r.e*100)+'%':'—'}</dd><dt>Wkład w ślad węglowy 1 kWh dostarczonej</dt><dd>${pl(r.g)} g</dd><dt>Udział w śladzie węglowym</dt><dd>${pl(r.g/T*100)}%</dd>`;
 if(r.w)h+=`<dt>Ślad węglowy 1 kWh wytworzonej w tym źródle</dt><dd>${pl(r.g/r.w,0)} g</dd>`;
 h+=`</dl><div class="bar" aria-hidden="true"><b style="width:${r.g?r.d/r.g*100:0}%"></b><b style="width:${r.g?r.u/r.g*100:0}%"></b></div><small>Emisje w miejscu wytwarzania: ${pl(r.d)} g · emisje z łańcucha dostaw i infrastruktury: ${pl(r.u)} g</small>`;
 if(r.x)h+=`<h5>Składniki śladu węglowego</h5><dl>${r.x.map(([n,v])=>`<dt>${n}</dt><dd>${pl(v)} g</dd>`).join('')}</dl>`;
 if(r.c=='g')h+=`<small style="margin-top:10px">Wartość obejmuje budowę i likwidację infrastruktury sieci przesyłowej i dystrybucyjnej. Straty sieciowe ujęto w udziałach poszczególnych źródeł.</small>`;
 document.getElementById('pn').innerHTML=h}
pick(0);
const vs=document.getElementById('vs'),S=VAR.find(v=>v.k=='selected').v,MX=Math.max(...VAR.map(v=>v.v));let cur=S,an;
vs.innerHTML=VAR.map((v,i)=>`<button data-i="${i}" aria-pressed="${v.k=='selected'}"><span>${v.n}</span><span class="t"><b style="width:${v.v/MX*100}%"></b></span><em>${pl(v.v,0)} g</em></button>`).join('');
const vn=document.getElementById('vn'),vd=document.getElementById('vd'),vo=document.getElementById('vo');
function setv(i){const v=VAR[i];vs.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.i===i));
 vd.textContent=v.k=='selected'?'':((v.v>S?'+':'−')+pl(Math.abs(v.v/S-1)*100)+'% względem wyniku głównego');vo.textContent=v.o;
 const a=cur,b=v.v,t0=performance.now(),D=matchMedia('(prefers-reduced-motion:reduce)').matches?0:450;cancelAnimationFrame(an);
 (function st(t){const k=D?1:Math.min((t-t0)/D,1),e=1-Math.pow(1-k,3);cur=a+(b-a)*e;vn.textContent=pl(cur,0);if(k<1)an=requestAnimationFrame(st)})(t0)}
vs.querySelectorAll('button').forEach(b=>b.onclick=()=>setv(+b.dataset.i));setv(VAR.findIndex(v=>v.k=='selected'));
})();
