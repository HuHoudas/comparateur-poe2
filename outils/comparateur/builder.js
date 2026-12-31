/* ---------- builder : comparer plusieurs sorts sur le même perso ---------- */
/*COMPAT*/
let BD=LS.get('bld'),byI=null,TY={},bres=new Map,brun=false,bmsg='',bauto=false,pk=null,bkey0='';if(!BD||!Array.isArray(BD.c))BD=null;
const gof=i=>byI?.get(i),bkeep=()=>LS.set('bld',BD),ncol=(s='',g=[])=>({s,l:20,q:0,g:[...g,null,null,null,null,null].slice(0,5),p:-1});
// compétences du build : gemme, niveau, qualité et supports déjà posés
function mine(k){const O=[];for(const g of[...(S[k]?.groups||[])].sort((a,b)=>b.main-a.main))for(const a of g.act){const G=CG.find(x=>x.n===a.n&&x.k!=='s'&&x.E);if(G&&!O.some(o=>o.s===G.i))O.push({s:G.i,l:a.l,q:a.q,g:g.sup.map(x=>CG.find(y=>y.k==='s'&&y.n===x.n)?.i).filter(Boolean).slice(0,5),r:g.main?0:G.k==='a'?1:g.sup.length?2:3})}return O.sort((a,b)=>a.r-b.r)}
const from=m=>({...ncol(m.s,m.g),l:m.l,q:m.q});
// un support posé est-il accepté ? renvoie la raison du refus, ou ''
function why(c,s,i){const g=gof(c.s);if(!g)return'';const O=c.g.map((x,j)=>j!==i&&gof(x)).filter(Boolean),k=O.find(o=>clash(s,o));if(k)return k.i===s.i?'déjà posé sur ce sort':`même famille que ${k.n}`;if(fits(g,s,O))return'';
  const nm=L=>[...new Set(L.filter(x=>x<73||x>75).map(x=>(TY[x]||'').replace(/([a-z])([A-Z])/g,'$1 $2')).filter(Boolean))],E=g.E.find(e=>!e.x);if(!E)return'ce sort n’accepte aucun support';const t=ttypes(E,O.flatMap(o=>o.F||[])),F=s.F[0];
  if(F.e&&tmatch(F.e,t)){const b=nm(F.e.filter(x=>t.has(x)));return'incompatible avec : '+(b.join(', ')||'ce type de sort')}return'demande : '+(nm(F.r||[]).slice(0,5).join(', ')||'un autre type de sort')}
const okS=c=>c.g.filter((x,i)=>gof(x)&&!why(c,gof(x),i));
function bxml(k,c,skip){const d=new DOMParser().parseFromString(S[k].xml,'text/xml'),at=(e,n)=>e?.getAttribute(n),ss=[...d.querySelectorAll('SkillSet')],set=ss.find(e=>at(e,'id')===at(d.querySelector('Skills'),'activeSkillSet'))||ss[0]||d.querySelector('Skills'),g=gof(c.s);
  // le groupe d'origine du même sort est coupé, pour ne pas compter le sort deux fois
  let K=null;const gems=e=>[...e.children].filter(x=>x.nodeName==='Gem'),sup=x=>/Support/.test((at(x,'gemId')||'')+(at(x,'skillId')||''));
  for(const e of set.children)if(e.nodeName==='Skill'&&at(gems(e).find(x=>!sup(x)),'nameSpec')===g.n){if(at(e,'source'))K??=e;else e.setAttribute('enabled','false')}
  const N=(n,o)=>{const e=d.createElement(n);for(const a in o)e.setAttribute(a,o[a]);return e},G=(x,l,q,o)=>N('Gem',{count:1,enableGlobal1:'true',enableGlobal2:'true',enabled:'true',gemId:x.g,variantId:x.v,level:l,nameSpec:x.n,quality:q,skillId:x.i,...o});
  // sort donné par un objet : on garde son groupe (et le niveau de l'objet), on ne change que les supports
  if(K){gems(K).filter(sup).forEach(x=>x.remove());if(BD.max)gems(K)[0].setAttribute('skillStageCount',99);K.setAttribute('enabled','true')}else{K=N('Skill',{enabled:'true',label:'__b',mainActiveSkill:1,mainActiveSkillCalcs:1,set1:'true',set2:'true'});K.appendChild(G(g,c.l,c.q,BD.max?{skillStageCount:99}:{}));set.appendChild(K)}
okS(c).filter(x=>x!==skip).forEach(x=>K.appendChild(G(gof(x),1,0)));d.querySelector('Build').setAttribute('mainSocketGroup',[...set.children].filter(e=>e.nodeName==='Skill').indexOf(K)+1);return new XMLSerializer().serializeToString(d)}
const bk1=(c,skip)=>JSON.stringify([S[BD.k].code.length,S[BD.k].code.slice(-60),BD.max,c.s,c.l,c.q,okS(c).filter(x=>x!==skip).sort()]);
// total = coups + dégâts continus ; Path of Building affiche parfois le coup moyen à la place, qu'on écarte
const bt=o=>{const t=(o.TotalDPS||0)+(o.TotalDotDPS||0),C=o.CombinedDPS||0;return Math.max(t,(o.mCombinedDPS||0),C&&Math.abs(C-(o.AverageDamage||0))>.5?C:0)};
const best=(c,r)=>{const own=r.parts.map((p,i)=>i).filter(i=>gof(c.s).E.some(e=>e.i===r.parts[i].id));return own.reduce((a,i)=>a<0||bt(r.parts[i].o)>bt(r.parts[a].o)?i:a,-1)};
const part=c=>{const r=bres.get(bk1(c));if(!r||r.err)return null;const i=c.p>=0&&r.parts[c.p]?c.p:best(c,r);return r.parts[i]?{r,i,...r.parts[i],v:bt(r.parts[i].o)}:null};
async function bget(c,skip){const k=bk1(c,skip);if(bres.has(k))return bres.get(k);await engine();const r=await call('build',{xml:bxml(BD.k,c,skip)});if(!r.parts?.length)throw Error('Path of Building ne sait pas calculer ce sort');bres.set(k,r);if(bres.size>300)bres.delete(bres.keys().next().value);return r}
const bfail=e=>/WebAssembly|wasm/i.test(e.message)?'Ce navigateur bloque le moteur de calcul. Essaie dans Chrome ou Edge à jour.':'Calcul impossible : '+e.message.split('\n')[0];
async function bcalc(only){if(brun)return;brun=true;bauto=true;try{for(;;){const L=BD.c.filter(c=>gof(c.s)&&!bres.has(bk1(c))&&(only===undefined||BD.c[only]===c));if(!L.length)break;const c=L[0],k=bk1(c);bmsg=`Calcul de ${gof(c.s).n}…`;bres2();try{await bget(c)}catch(e){bres.set(k,{err:bfail(e)})}bres2()}
  }finally{brun=false;bmsg='';bres2()}}
async function beach(i){if(brun)return;const c=BD.c[i];brun=true;bauto=true;try{await bget(c);const L=okS(c);for(let j=0;j<L.length;j++){bmsg=`${gof(c.s).n} : support ${j+1} sur ${L.length}`;bres2();await bget(c,L[j])}}catch(e){bres.set(bk1(c),{err:bfail(e)})}finally{brun=false;bmsg='';bres2()}if(BD.c.some(c=>gof(c.s)&&!bres.has(bk1(c))))bcalc()}
const bres2=()=>{if(!$('t-builder').hidden)builder()};
const BR=[['Total',o=>bt(o),0,'',1],['DPS des coups',o=>o.mCombinedDPS?0:o.TotalDPS,0,'',1],['DPS des dégâts continus',o=>(o.TotalDotDPS||0),0,'',1],['DPS des sbires',o=>o.mCombinedDPS,0,'',1],['Dégâts moyens d’un coup',o=>o.AverageHit||o.mAverageHit,0,'',1],['Chance de crit',o=>o.CritChance||o.mCritChance,1,' %',1],['Multiplicateur de crit',o=>o.CritChance?o.CritMultiplier*100:0,0,' %',1],['Vitesse',o=>o.mSpeed||o.Speed,2,' par s',1],['Projectiles',o=>o.ProjectileCount,0,'',1],['Rayon de zone',o=>o.AreaOfEffectRadiusMetres,1,' m',1],['Durée',o=>o.Duration,1,' s',1],['Recharge',o=>o.Cooldown,1,' s',-1],['Coût en mana',o=>o.ManaCost,0,'',-1],['Mana par seconde',o=>o.ManaPerSecondCost,0,'',-1],['Coût en vie',o=>o.LifeCost,0,'',-1]];
function builder(){if(!S.a||!S.b)return;if(!CG){$('bw').innerHTML='<p class="mut">Chargement des gemmes…</p>';loadCG().then(ok=>{if(ok)builder();else $('bw').innerHTML='<p class="err">La liste des gemmes n’a pas pu se charger. Recharge la page.</p>'});return}
  if(!BD){const k=RL.b==='moi'?'b':'a',m=mine(k);BD={k,max:true,c:m[0]?[from(m[0]),ncol()]:[ncol(),ncol()]}}
  if(!S[BD.k])BD.k='a';bkeep();
  const F=document.activeElement?.closest?.('#bw')&&document.activeElement.dataset.f,P=BD.c.map(part),mx=Math.max(0,...P.map(p=>p?.v||0)),stale=BD.c.some(c=>gof(c.s)&&!bres.has(bk1(c))),any=BD.c.some(c=>gof(c.s));
  const col=(c,i)=>{const g=gof(c.s),p=P[i],r=g&&bres.get(bk1(c)),b=p?.why;
    const sl=c.g.map((x,j)=>{const s=gof(x);if(!s)return`<button class="bs add" data-f="g${i}-${j}" data-g="${i},${j}" ${g?'':'disabled'}>+ Support</button>`;const w=why(c,s,j),el=s.r===6&&g&&S[BD.k].groups.find(q=>!q.act.some(a=>a.n===g.n)&&q.sup.some(x=>x.n===s.n)),z=p&&!w&&bres.get(bk1(c,x)),zv=z&&!z.err?bt((z.parts.find(q=>q.id===p.id&&q.p===p.p)||z.parts[0]).o):null,d=zv>0?(p.v/zv-1)*100:null;
      return`<div class="bs${w?' ko':''}"><button data-f="g${i}-${j}" data-g="${i},${j}" title="Changer ce support">${gshape('s',s.c)}<span><b class="${s.r===6?'li':''}">${esc(s.n)}</b>${w?`<small>Ne va pas : ${esc(w)}</small>`:d!==null?`<small class="${d>.05?'up':d<-.05?'dn':''}">${Math.abs(d)<.05?'aucun effet sur le DPS':(d>0?'+':'−')+fmt(Math.abs(d),1)+' % de DPS'}</small>`:''}${el&&!w?`<small class="wa">Déjà sur ${esc(el.act[0].n)} : une seule copie par perso</small>`:''}</span></button><button class="rm" data-rg="${i},${j}" aria-label="Retirer ${esc(s.n)}">×</button></div>`}).join('');
    return`<article class="bc${p&&mx&&p.v===mx&&P.filter(Boolean).length>1?' win':''}"><button class="bsk" data-f="s${i}" data-s1="${i}">${g?gshape(g.k,g.c):''}<span>${g?esc(g.n):'Choisir un sort'}</span></button>
    ${g&&g.k!=='a'&&g.k!=='e'?'<div class="bl"><label>Niveau donné par l’objet</label></div>':`<div class="bl"><label>Niveau <input type="number" min="1" max="40" value="${c.l}" data-f="l${i}" data-l="${i}"></label><label>Qualité <input type="number" min="0" max="40" value="${c.q}" data-f="q${i}" data-q1="${i}"></label></div>`}
    <button class="opt" data-f="o${i}" data-o1="${i}" ${brun||!g?'disabled':''}>${g?'Trouver les meilleurs supports':'Meilleurs supports : choisis d’abord un sort'}</button>
    <div class="bg">${sl}</div>
    <div class="br">${!g?'<span class="mut">Choisis un sort pour commencer.</span>':r?.err?`<p class="err">${esc(r.err)}</p>`:b?`<p class="ko2">${/not usable|weapon/i.test(b)?'Ton arme ne va pas avec ce sort.':'Inutilisable : '+esc(b)}</p>`:p?`<span class="mut">DPS</span><strong>${fmt(p.v)}</strong><i class="bbar"><i style="width:${mx?Math.max(1,p.v/mx*100):0}%"></i></i><span>${mx&&p.v<mx?`<span class="dn">−${fmt((1-p.v/mx)*100,1)} %</span> face au meilleur`:mx&&P.filter(Boolean).length>1?'<b>Le meilleur</b>':p.v?'':'Path of Building ne compte pas de dégâts directs pour ce sort.'}</span>`:`<span class="mut">${brun?'En attente…':'Pas encore calculé'}</span>`}</div>
    ${p&&!b&&new Set(r.parts.map(q=>Math.round(bt(q.o)))).size>1?`<label class="bp">Partie mesurée <select data-f="p${i}" data-p1="${i}">${r.parts.map((q,j)=>`<option value="${j}"${j===p.i?' selected':''}>${esc(q.n===g.n?q.p||q.n:q.p&&q.p!==q.n?q.n+' : '+q.p:q.n)} (${fmt(bt(q.o))})</option>`).join('')}</select></label>`:''}
    <div class="ba">${g&&okS(c).length?`<button data-e1="${i}" ${brun?'disabled':''}>Mesurer chaque support</button>`:''}${g&&BD.c.length<4?`<button data-dup="${i}">Dupliquer</button>`:''}${BD.c.length>1?`<button data-del="${i}">Retirer</button>`:''}</div></article>`};
  const H=P.map((p,i)=>[p,i]).filter(([p])=>p&&!p.why),rows=H.length>1?BR.map(([l,f,dg,u,s])=>{const V=H.map(([p])=>f(p.o)||0);if(V.every(v=>!v))return'';const nz=V.filter(v=>v),bv=s>0?Math.max(...V):Math.min(...nz),dif=new Set(V.map(v=>fmt(v,dg))).size>1;return`<tr><td>${l}</td>${V.map(v=>`<td class="${dif&&v===bv?'bv':''}">${v?fmt(v,dg)+u:'·'}</td>`).join('')}</tr>`}).join(''):'';
  $('bw').innerHTML=`<div class="btop"><div class="row" role="group" aria-label="Perso utilisé">${['a','b'].map(k=>`<button data-f="k${k}" data-k1="${k}" aria-pressed="${BD.k===k}">${esc(S[k].name)}${tg(k)}</button>`).join('')}</div><label><input type="checkbox" data-f="mx" data-mx ${BD.max?'checked':''}> Compter les paliers au maximum (Flameblast chargé à fond, etc.)</label></div>
  <div class="bcs n${BD.c.length}">${BD.c.map(col).join('')}</div>
  <div class="row bgo">${BD.c.length<4?'<button data-f="add" data-add>+ Ajouter un sort</button>':''}<button class="go" data-f="go" data-go1 ${brun||!stale||!any?'disabled':''}>${any&&!stale&&!brun?'À jour':'Calculer'}</button><span class="mut" role="status">${brun?esc(prog||bmsg):any&&stale&&!bauto?'Le premier calcul télécharge le moteur, ensuite c’est automatique.':''}</span></div>${brun?'<progress></progress>':''}
  ${rows?`<h3 style="margin-top:34px">Côte à côte</h3><div style="overflow-x:auto;margin-top:10px"><table class="btb"><thead><tr><th></th>${H.map(([p,i])=>`<th>${esc(gof(BD.c[i].s).n)}${H.filter(([,j])=>BD.c[j].s===BD.c[i].s).length>1?` (${i+1})`:''}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div>`:''}`;
  if(F)$('bw').querySelector(`[data-f="${F}"]`)?.focus({preventScroll:true})}
let bto;const bch=()=>{bkeep();builder();if(bauto){clearTimeout(bto);bto=setTimeout(()=>bcalc(),350)}};
$('bw').onclick=e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;if(d.s1)return pick(+d.s1,-1);if(d.g)return pick(...d.g.split(',').map(Number));if('go1'in d)return void bcalc();if(d.e1)return void beach(+d.e1);if(d.o1)return oopen(+d.o1);
  if(d.rg){const[i,j]=d.rg.split(',');BD.c[i].g[j]=null}else if(d.dup)BD.c.splice(+d.dup+1,0,structuredClone(BD.c[d.dup]));else if(d.del)BD.c.splice(+d.del,1);else if('add'in d)BD.c.push(ncol());else if(d.k1)BD.k=d.k1;else return;bch()};
$('bw').onchange=e=>{const d=e.target.dataset,v=(lo,hi)=>Math.min(hi,Math.max(lo,Math.round(+e.target.value)||lo));if(d.l)BD.c[d.l].l=v(1,40);else if(d.q1)BD.c[d.q1].q=v(0,40);else if(d.p1)BD.c[d.p1].p=+e.target.value;else if('mx'in d)BD.max=e.target.checked;else return;bch()};
// fenêtre de choix : j=-1 pour le sort, sinon l'emplacement du support
const PK={q:'',c:0,all:false};
function pick(i,j){pk={i,j};PK.q='';PK.c=0;$('bq').value='';plist();$('bd').showModal();$('bq').focus()}
function plist(){const{i,j}=pk,c=BD.c[i],sk=j<0,W=PK.q.toLowerCase().split(/\s+/).filter(Boolean),u=mine(BD.k),mi=new Set(u.map(m=>m.s)),hit=g=>(!PK.c||g.c===PK.c)&&W.every(w=>g.h.includes(w));
  $('bh').textContent=sk?'Choisir un sort':`Support pour ${gof(c.s).n}`;$('bq').placeholder=sk?'Nom, effet ou tag (en anglais)':'Nom, effet ou tag (en anglais), par exemple ignite';
  let G=CG.filter(g=>sk?(g.k==='a'||g.k==='e')&&g.r:g.k==='s'&&(g.r||g.i===c.g[j])),no=0;const w=new Map;if(!sk)for(const g of G){const x=why(c,g,j);w.set(g,x);if(x)no++}
  const tot=G.length-no;G=G.filter(g=>hit(g)&&(sk||PK.all||!w.get(g)));
  $('bf').innerHTML=[1,2,3].map(v=>`<button data-pc="${v}" aria-pressed="${PK.c===v}"><span class="gc${v}" aria-hidden="true">◆</span> ${CC[v]}</button>`).join('')+(sk?'':`<label><input type="checkbox" id="ba" ${PK.all?'checked':''}> Voir aussi les ${no} qui ne vont pas</label>`);
  $('bn').textContent=sk?`${G.length} sort${G.length>1?'s':''}`:`${tot} supports vont avec ce sort`+(W.length||PK.c?`, ${G.filter(g=>!w.get(g)).length} affichés`:'');
  const li=g=>{const x=w.get(g);return`<button class="bi${x?' ko':''}" data-pi="${esc(g.i)}" ${x?'disabled':''}>${gshape(g.k,g.c)}<span><b class="${g.k==='s'&&g.r===6?'li':''}">${esc(g.n)}</b><small>${x?'Ne va pas : '+esc(x):esc(g.t.join(', '))}</small><span>${esc(g.k==='s'?g.x.join(' · '):g.d)}</span></span></button>`};
  const grp=(t,L)=>L.length?`<h3>${t}</h3><div>${L.map(li).join('')}</div>`:'';
  $('bx').innerHTML=(sk?grp('Dans ce build',u.map(m=>gof(m.s)).filter(hit))+grp('Compétences',G.filter(g=>g.k==='a'&&!mi.has(g.i)))+grp('Esprit',G.filter(g=>g.k==='e'&&!mi.has(g.i))):[6,5,4,3,2,1,0].map(r=>grp(r&&r<6?'Niveau '+RO[r]:RO[r],G.filter(g=>g.r===r).sort((a,b)=>!!w.get(a)-!!w.get(b)))).join(''))||'<p class="mut" style="padding:20px 0">Rien ne correspond. Change ta recherche.</p>';$('bx').scrollTop=0}
$('bq').oninput=e=>{PK.q=e.target.value;plist()};
$('bd').onclick=e=>{if(e.target===$('bd')||e.target.closest('[data-x]'))return $('bd').close();const b=e.target.closest('button');if(!b)return;if(b.dataset.pc){PK.c=PK.c===+b.dataset.pc?0:+b.dataset.pc;plist();$('bf').querySelector(`[data-pc="${b.dataset.pc}"]`).focus();return}
  const id=b.dataset.pi;if(!id)return;const{i,j}=pk,c=BD.c[i];if(j<0){c.p=-1;const m=mine(BD.k).find(m=>m.s===id);if(m&&!c.g.some(Boolean))BD.c[i]=from(m);else c.s=id}else c.g[j]=id;$('bd').close();bch();$('bw').querySelector(`[data-f="${j<0?'s'+i:`g${i}-${j}`}"]`)?.focus({preventScroll:true})};
$('bd').onchange=e=>{if(e.target.id==='ba'){PK.all=e.target.checked;plist();$('ba').focus()}};


/* ---------- recherche des meilleurs supports ---------- */
// Path of Building ne chiffre presque aucun effet défensif des supports : classement fait à la main d'après leur texte.
// nom : [type, intérêt, tag demandé sur le sort pour que l'effet serve]
const DT={v:'Te soigne',e:'T’aide à encaisser',f:'Freine les ennemis'},DF={'Vitality I':['v',7],'Vitality II':['v',8],'Cannibalism I':['v',4],'Cannibalism II':['v',5],'Life Drain':['v',5],'Life Leech I':['v',6,'Physical'],'Life Leech II':['v',7,'Physical'],'Life Leech III':['v',8,'Physical'],'Second Wind III':['v',6],'Bounty':['v',3],'Herbalism I':['v',3],'Herbalism II':['v',4],'Font of Blood':['v',6,'Physical'],"Guatelitzi's Ablation":['v',5],'Deatheater':['v',5],
'Refraction I':['e',8],'Refraction II':['e',9],'Loyalty':['e',8],"Romira's Requital":['e',9],'Steadfast I':['e',6],'Steadfast II':['e',7],'Vanguard I':['e',5],'Vanguard II':['e',6],'Defensive Stance':['e',6],'Warm Blooded':['e',3],'Enduring Impact I':['e',2],'Enduring Impact II':['e',3],
'Reprieve':['f',8],'Freeze':['f',8,'Cold'],'Deep Freeze':['f',4,'Cold'],'Frost Nexus':['f',5,'Cold'],'Electrocute':['f',8,'Lightning'],'Knockback':['f',6],'Maim':['f',5],'Surprise Attack':['f',4],'Slow Potency':['f',2],'Pin':['f',6,'Physical'],"Kalisa's Crescendo":['f',6],'Cloud Of Vipers':['f',5],'Opening Move':['f',4],"Catha's Brilliance":['f',5]};
const RISK=/Lose \d+% of maximum|Sacrifice \d+% of Life|Cost \d+% of maximum Life|Corrupted Blood equal to \d+% of your|only Damage Low Life/i;
const OG={dps:['Plus de DPS','Les supports qui font le plus de dégâts.',0],mix:['Un peu des deux','2 supports de défense, le reste en DPS.',2],def:['Plus de défense','4 supports de défense, 1 en DPS.',4]};
let O={goal:'',keep:false,lin:true},ob=null,ostop=false;
const obase=c=>c.g.filter((x,i)=>gof(x)&&!why(c,gof(x),i));
function oopen(i){ob={i,st:'ask'};O.keep=false;O.goal='';odraw();$('bo').showModal()}
const oeff=s=>`<small>${esc(s.x.join(' · ')||s.d)}</small>`;
function odraw(){const c=BD.c[ob.i],g=gof(c.s),n=obase(c).length,F=document.activeElement?.closest?.('#bo')&&document.activeElement.dataset.f;let h='';
  if(ob.st==='ask')h=`<h3>Tu veux quoi en priorité ?</h3><div class="oq">${Object.entries(OG).map(([k,[t,d]])=>`<button data-f="${k}" data-og="${k}" aria-pressed="${O.goal===k}"><b>${t}</b><span>${d}</span></button>`).join('')}</div>
    ${n&&n<5?`<label><input type="checkbox" data-ok ${O.keep?'checked':''}> Garder mes ${n} support${n>1?'s':''} et remplir les places vides</label>`:''}<label><input type="checkbox" data-ol ${O.lin?'checked':''}> Inclure les gemmes Lineage (rares, une seule copie par perso)</label>
    <div class="row"><button class="go" data-osta ${O.goal?'':'disabled'}>Lancer la recherche</button><span class="mut">Compte 1 à 3 minutes.</span></div>`;
  else if(ob.st==='run')h=`<p role="status">${esc(prog||ob.msg)}</p><progress ${ob.tot?`value="${ob.done}" max="${ob.tot}"`:''}></progress><div class="row"><button data-osto>Arrêter</button></div>`;
  else if(ob.st==='err')h=`<p class="err">${esc(ob.err)}</p><div class="row"><button data-oag>Recommencer</button></div>`;
  else{const R=ob.res,T=new Set(R.top.map(x=>x[0].i)),row=s=>{const D=DF[s.n],v=R.single.get(s.i);return`<label class="or" data-or="${esc(s.i)}"><input type="checkbox" data-pk="${esc(s.i)}">${gshape('s',s.c)}<span><b class="${s.r===6?'li':''}">${esc(s.n)}</b> <em>${[D?DT[D[0]]:'',v>=0&&R.base>0?(Math.abs(v/R.base-1)<.0005?(D?'':'DPS inchangé'):'seul : '+pc(v,R.base)):''].filter(Boolean).join(', ')}</em><small class="on"></small>${D?.[2]&&!g.t.includes(D[2])?`<small class="wa">Sert surtout avec des dégâts ${{Cold:'de froid',Lightning:'de foudre',Physical:'physiques'}[D[2]]}</small>`:''}${oeff(s)}</span></label>`},
      inS=x=>!R.set.includes(x.i),dl=R.defs.map(x=>x[0]).filter(inS),tl=R.top.map(x=>x[0]).filter(s=>inS(s)&&!DF[s.n]),ot=R.C.filter(s=>inS(s)&&!DF[s.n]&&!T.has(s.i)),grp=(t,L,op)=>L.length?`<details class="og" ${op?'open':''}><summary>${t} (${L.length})</summary><div class="ol">${L.map(row).join('')}</div></details>`:'',G=[grp('Autres supports de DPS',tl,O.goal!=='def'),grp('Supports de défense',dl,O.goal!=='dps')];if(O.goal==='def')G.reverse();
    h=`<div class="olv"><div class="big"><div><span>DPS maintenant</span><strong>${fmt(R.now)}</strong></div><div><span>DPS de ta sélection</span><strong id="olv"></strong> <em id="olp"></em></div></div><p id="olm" class="mut" role="status"></p><div class="row"><button class="go" data-oap>Mettre sur ce sort</button>${BD.c.length<4?'<button data-onew>Nouvelle colonne</button>':''}<button data-orst>Revenir à la proposition</button></div></div>
    ${R.v||R.top.length?'':'<p class="cap">Path of Building ne compte pas de dégâts directs pour ce sort : le tri au DPS ne sert à rien ici.</p>'}
    <h3>Supports proposés</h3><div class="ol">${R.set.map(x=>row(gof(x))).join('')||'<p class="mut">Aucun support utile trouvé.</p>'}</div>
    <input type="search" id="oqs" placeholder="Filtrer les autres supports (en anglais)" aria-label="Filtrer les autres supports">
    ${G.join('')}${grp('Sans effet mesuré sur le DPS',ot,false)}
    <p class="cap">La défense n’est pas chiffrée : Path of Building ne calcule presque pas ces effets, je les ai classés d’après leur texte. « Seul » veut dire testé sans les autres supports.</p>
    <div class="row"><button data-oag>Changer de priorité</button></div>`}
  $('bob').innerHTML=h;$('boh').textContent=`Meilleurs supports pour ${g.n}`;if(F)$('bob').querySelector(`[data-f="${F}"]`)?.focus();if(ob.st==='res')olive()}
const pc=(v,b)=>b>0&&Math.abs(v/b-1)<.0005?'identique':b>0?`${v>=b?'+':'−'}${fmt(Math.abs(v/b-1)*100,1)} %`:'';
// sélection à la main : mise à jour sur place (la liste ne bouge pas), puis recalcul
const ocol=()=>({s:ob.res.s,g:[...ob.sel,null,null,null,null,null].slice(0,5)});
function olive(){const R=ob.res,c=ocol(),n=ob.sel.length,ok=okS(c),v=R.m.get([...ok].sort().join(','));
  for(const e of $('bob').querySelectorAll('.or')){const id=e.dataset.or,s=gof(id),i=ob.sel.indexOf(id),b=e.querySelector('input'),on=e.querySelector('.on');b.checked=i>=0;let t='',k='';
    if(i>=0){const w=why(c,s,i);if(w){t='Ne compte pas : '+w;k='dn'}else{const z=R.m.get(ok.filter(x=>x!==id).sort().join(','));if(v>0&&z>=0){t=Math.abs(v/z-1)<.0005?'Ne change pas le DPS de ta sélection':`Dans ta sélection : ${z>0?pc(v,z):'tout le DPS'}`;k=v>z*1.0005?'up':v<z*.9995?'dn':''}}b.disabled=false}
    else{const w=why({...c,g:[...ob.sel.slice(0,4),null]},s,4)||(n>3?ob.sel.length>4&&why({s:c.s,g:[...ob.sel,null]},s,5):'');if(w){t='Impossible : '+w;k='mut'}b.disabled=!!w||n>4}
    on.textContent=t;on.className='on '+k;e.classList.toggle('sel',i>=0);e.classList.toggle('no',b.disabled)}
  $('olv').textContent=v===undefined?'…':fmt(v);$('olp').textContent=v===undefined?'':pc(v,R.now);$('olp').className=Math.abs(v/R.now-1)<.0005?'mut':v>=R.now?'up':'dn';
  $('olm').textContent=ob.lerr||`${n} support${n>1?'s':''} sur 5${v===undefined?', calcul en cours…':n>4?'. Décoche-en un pour en essayer un autre.':''}`;$('olv').classList.toggle('mut',v===undefined);$('bob').querySelector('[data-oap]').disabled=!n}
// un seul calcul à la fois, toujours sur la dernière sélection
async function olcalc(){const me=ob,R=me.res;if(me.lb)return;me.lb=true;me.lerr='';try{for(;;){const ok=okS(ocol()),L=[ok,...ok.map(x=>ok.filter(y=>y!==x))].filter(a=>!R.m.has([...a].sort().join(',')));if(!L.length||ob!==me||!$('bo').open)break;await R.one(L[0]);if(ob===me&&$('bo').open)olive()}}catch(e){me.lerr=bfail(e)}finally{me.lb=false;if(ob===me&&$('bo').open&&me.st==='res')olive()}}
async function osearch(){const c=structuredClone(BD.c[ob.i]),g=gof(c.s),me=ob,k=BD.k;brun=true;bauto=true;ostop=false;me.st='run';me.msg='Préparation…';me.tot=0;odraw();builder();
  try{const cur=await bget(c),cp=c.p>=0&&g.E.some(e=>e.i===cur.parts[c.p]?.id)?c.p:Math.max(0,best(c,cur)),P=cur.parts[cp],now=P.why?0:bt(P.o),keep=O.keep?obase(c):[];if(P.why&&/usable|weapon/i.test(P.why))throw Error('ton arme ne va pas avec ce sort');
    const xml=bxml(k,{...c,g:[]}),M=new Map,ky=a=>[...a].sort().join(','),ok=a=>{const G=a.map(gof);return G.every((s,i)=>{const o=G.filter((_,j)=>j!==i);return!o.some(x=>clash(s,x))&&fits(g,s,o)})};
    const run=async(L,t)=>{L=L.filter(a=>!M.has(ky(a)));me.tot=L.length;me.done=0;for(let i=0;i<L.length;i+=5){if(ostop)throw Error('stop');const B=L.slice(i,i+5);me.msg=`${t} (${i} sur ${L.length})`;me.done=i;if(ob===me&&$('bo').open)odraw();bmsg='Recherche en cours…';
      let r=null;for(let n=0;n<4&&!r;n++){r=await call('try',{lots:B.map(a=>a.join(',')).join(';'),eid:P.id,ss:P.ss});if(!r)await call('open',{xml})}if(!r)throw Error('un autre calcul tourne, réessaie');B.forEach((a,j)=>M.set(ky(a),bt(r[j])))}},V=a=>M.get(ky(a))??-1;
    // une gemme Lineage déjà utilisée sur un autre sort du build n'est pas proposée
    const el=new Set(S[k].groups.filter(q=>!q.act.some(a=>a.n===g.n)).flatMap(q=>q.sup.map(x=>x.n)));await call('open',{xml});
    const C=CG.filter(s=>s.k==='s'&&s.r&&!keep.includes(s.i)&&(s.r<6||O.lin&&!el.has(s.n))&&ok([...keep,s.i]));
    await run([keep,...C.map(s=>[...keep,s.i])],'Test de chaque support');const base=V(keep),single=new Map(C.map(s=>[s.i,V([...keep,s.i])])),top=C.map(s=>[s,single.get(s.i)]).filter(x=>x[1]>base*1.0005).sort((a,b)=>b[1]-a[1]);
    const defs=C.filter(s=>DF[s.n]).map(s=>[s,single.get(s.i)]),score=(s,L)=>DF[s.n][1]-2.5*L.filter(x=>DF[gof(x).n]?.[0]===DF[s.n][0]).length-(base>0?12*Math.max(0,1-single.get(s.i)/base):0);defs.sort((a,b)=>score(b[0],[])-score(a[0],[])||a[0].n.localeCompare(b[0].n));
    let set=[...keep],fix=[...keep];let nd=0;const want=Math.min(OG[O.goal][2],5-set.length);
    while(nd<want){const L=defs.map(d=>d[0]).filter(s=>!set.includes(s.i)&&(!DF[s.n][2]||g.t.includes(DF[s.n][2]))&&ok([...set,s.i])).map(s=>[s,score(s,set)]).filter(x=>x[1]>1).sort((a,b)=>b[1]-a[1]);if(!L.length)break;set.push(L[0][0].i);nd++}
    fix=[...set];const solo=s=>/if (no|exactly \w+) other Supports?/i.test(s.x.join(' ')),cand=top.filter(([s])=>O.goal==='dps'||!RISK.test(s.x.join(' '))),alone=cand.filter(([s])=>solo(s)).map(x=>x[0].i),mine0=obase(c).filter(x=>C.includes(gof(x))&&!solo(gof(x)));
    const pool=[...new Set([...cand.filter(([s])=>!solo(s)).slice(0,24).map(x=>x[0].i),...(O.goal==='dps'?mine0:[])])];if(set.length)await run([set],'Mesure');
    while(set.length<5&&pool.length){const L=pool.filter(x=>!set.includes(x)&&ok([...set,x])).map(x=>[...set,x]);if(!L.length)break;await run(L,`Support ${set.length+1} sur 5`);const b=L.reduce((a,x)=>V(x)>V(a)?x:a);if(V(b)<=V(set)*1.0005)break;set=b}
    // une passe d'échanges : une bonne paire peut battre le meilleur choix un par un
    const swap=async()=>{for(let i=fix.length;i<set.length;i++){const L=pool.slice(0,16).filter(x=>!set.includes(x)).map(x=>set.map((y,j)=>j===i?x:y)).filter(ok);await run(L,`Vérification ${i+1} sur ${set.length}`);set=L.reduce((a,x)=>V(x)>V(a)?x:a,set)}};
    if(O.goal==='dps'){const m0=obase(c);if(m0.length&&m0.every(x=>keep.includes(x)||C.includes(gof(x)))){await run([m0],'Tes supports actuels');if(V(m0)>V(set))set=m0}}
    let v0=V(set);await swap();if(V(set)>v0*1.0005)await swap();
    // supports qui veulent 0, 1 ou 2 autres supports : essayés à part
    {const f=set.slice(fix.length),L=alone.flatMap(x=>[0,1,2].filter(n=>n<=f.length).flatMap(n=>n===2?f.flatMap((a,i)=>f.slice(i+1).map(b=>[...fix,x,a,b])):n?f.map(a=>[...fix,x,a]):[[...fix,x]])).filter(a=>a.length<6&&ok(a));await run(L,'Derniers essais');set=L.reduce((a,x)=>V(x)>V(a)?x:a,set)}
    const one=async a=>{let r=null;for(let n=0;n<5&&!r;n++){r=await call('try',{lots:a.join(','),eid:P.id,ss:P.ss});if(!r)await call('open',{xml})}if(!r)throw Error('un autre calcul tourne, réessaie');M.set(ky(a),bt(r[0]))};
    me.res={s:c.s,set,v:V(set),now,base,top,defs,single,m:M,one,C:[...C,...keep.map(gof)]};me.sel=[...set];me.st='res'}
  catch(e){if(e.message==='stop')me.st='ask';else{me.st='err';me.err=bfail(e)}}
  finally{brun=false;bmsg='';if(ob===me&&$('bo').open){odraw();if(me.st==='res')olcalc()}bres2()}}
$('bo').onclick=e=>{if(e.target.closest('[data-x]')||e.target===$('bo')&&ob.st!=='run')return $('bo').close();const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.og){O.goal=d.og;odraw()}else if('osta'in d)osearch();else if('osto'in d){ostop=true;b.disabled=true;b.textContent='Arrêt…'}else if('oag'in d){ob.st='ask';odraw()}
  else if('oap'in d||'onew'in d){const c=BD.c[ob.i],g=[...okS(ocol()),null,null,null,null,null].slice(0,5);if('oap'in d)c.g=g;else BD.c.splice(ob.i+1,0,{...structuredClone(c),g});$('bo').close();bch()}else if('orst'in d){ob.sel=[...ob.res.set];olive();olcalc()}};
$('bo').oninput=e=>{if(e.target.id!=='oqs')return;const W=e.target.value.toLowerCase().split(/\s+/).filter(Boolean);for(const D of $('bob').querySelectorAll('.og')){let n=0;for(const x of D.querySelectorAll('.or')){const y=W.every(w=>gof(x.dataset.or).h.includes(w));x.hidden=!y;n+=y}D.hidden=!n;if(W.length)D.open=true}};
$('bo').onchange=e=>{const d=e.target.dataset;if('ok'in d)O.keep=e.target.checked;if('ol'in d)O.lin=e.target.checked;if(d.pk){ob.sel=e.target.checked?[...ob.sel,d.pk].slice(0,5):ob.sel.filter(x=>x!==d.pk);olive();olcalc()}};$('bo').onclose=()=>{ostop=true};
