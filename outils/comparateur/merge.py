import re,shutil
c=open('../cata/index.html').read(); s=open('base.html').read()
def r(t,a,b,n=1):
    assert t.count(a)==n,(t.count(a),a[:90]); return t.replace(a,b)
# --- extraire la page catalysts
body=c[c.index('</head><body>')+13:c.index('</body>')]
js=body[body.index('<script>')+8:body.rindex('</script>')].strip(); html=body[:body.index('<script>')]
html=re.sub(r'<footer.*?</footer>','',html,flags=re.S)
css='\n'.join(re.findall(r'<style>(.*?)</style>',html,re.S)); html=re.sub(r'<style>.*?</style>','',html,flags=re.S)
html=html.replace('<h1>','<h2 class="ti">').replace('</h1>','</h2>').replace('<main class="w">','<div class="w lst">').replace('</main>','</div>').replace('<h2>','<h3 class="h">')
html=re.sub(r'(<h3 class="h">[^<]*)</h2>',r'\1</h3>',html)
css=css.replace('h1{','.ti{').replace('~main','~.lst').replace('#dz h2','#dz h3')
ids=set(re.findall(r'\bid="([\w-]+)"',html))|{'un'}
print(sorted(ids))
html=re.sub(r'\b(id|for)="',r'\1="k-',html); js=re.sub(r'\b(id|for)="',r'\1="k-',js)
css=re.sub(r'#([a-zA-Z][\w-]*)',lambda m:'#k-'+m[1] if m[1] in ids else m[0],css)
js=r(js,"const $=i=>document.getElementById(i)","const $=i=>document.getElementById('k-'+i)")
js=r(js,"e.target.id==='un'","e.target.id==='k-un'")
js=r(js,"addEventListener('paste',e=>{","const away=()=>document.getElementById('t-catalysts').hidden;\naddEventListener('paste',e=>{if(away())return;")
js=r(js,"addEventListener(v,e=>{e.preventDefault();","addEventListener(v,e=>{if(away())return;e.preventDefault();")
js=r(js,"const old=oq>=0&&","const old=!o.raw&&oq>=0&&")
assert js[0]=='{' and js.rstrip()[-1]=='}'
js='async function cataTab(){\n'+js.strip()[1:-1].rstrip()+'\nreturn L=>{ctl?.abort();ctl=null;return show(L)};\n}'
# --- insérer
html=html.replace('<div class="stl">','<div id="fromb"></div><div class="stl">')
html=r(html,'Colle un screen de ta bague, de ton amulette ou de ton joyau, et la page te donne le bon.','Clique sur un objet d’un de tes builds, ou colle un screen, et la page te donne le bon.')
assert 'id="fromb"' in html
sec='''<style>
#t-catalysts{padding-top:14px}#t-catalysts section{padding:0;min-height:0;border:0}#t-catalysts .w{padding-inline:0}#t-catalysts h3.h{font-size:28px}
#fromb{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px 28px;margin:16px 0 8px}#fromb h3{margin-bottom:8px}#fromb div div{display:flex;flex-wrap:wrap;gap:8px}#fromb button{min-height:44px;border-color:var(--line);background:var(--pan);text-align:left;line-height:1.15;padding:6px 12px}#fromb small{display:block;color:var(--mut);font-size:13px}#fromb .all{background:none;border-color:var(--mut)}
@media(max-width:700px){#fromb{grid-template-columns:minmax(0,1fr)}}
#t-catalysts{
'''+css+'''
#k-bar{top:58px;z-index:4;margin-inline:0}@media(max-width:700px){#k-bar{position:static}}
}
</style>
<section id="t-catalysts" hidden>'''+html+'</section>\n'
i=s.index('</main></div>'); s=s[:i]+sec+s[i:]
s=r(s,'Crafting</a></div>','Crafting</a><a href="#catalysts">Catalysts</a></div>')
s=r(s,"const TABS=['stats','stuff','mods','passifs','gemmes','builder','perso','craft'];","const TABS=['stats','stuff','mods','passifs','gemmes','builder','perso','craft','catalysts'];let cat=null;\n"+r'''
// bagues, amulettes et joyaux des deux builds, analysables sans screen
const CQ={Flesh:'life',Neural:'mana',Carapace:'defences',"Uul-Netol's":'physical',"Xoph's":'fire',"Tul's":'cold',"Esh's":'lightning',"Chayula's":'chaos',Reaver:'attack',Sibilant:'caster',Skittering:'speed',Adaptive:'attribute',Necrotic:'minion'};
const kind=s=>/^Ring/.test(s)?'ring':s==='Amulet'?'amulet':/^Jewel/.test(s)?'jewel':null;
const toCat=(k,s)=>{const it=S[k].items[s],q=it.raw.match(/^CatalystQuality: (\d+)/m),c=it.raw.match(/^Catalyst: (.+)$/m);return{class:kind(s),name:it.name,base:it.base,corrupted:it.flags.some(f=>/Corrupted/.test(f)),mirrored:it.flags.includes('Mirrored'),quality:q&&c&&CQ[c[1]]?{tag:CQ[c[1]],percent:+q[1]}:null,raw:true,mods:it.mods.map(m=>({text:m.t,en:m.t,kind:m.f}))}};
const cataSlots=k=>Object.keys(S[k].items).filter(kind).sort((a,b)=>['ring','amulet','jewel'].indexOf(kind(a))-['ring','amulet','jewel'].indexOf(kind(b))||a.localeCompare(b,'en',{numeric:true}));
function fromBuilds(){if(!S.a||!S.b)return;$('fromb').innerHTML=['a','b'].map(k=>{const L=cataSlots(k);return`<div><h3 class="c${k}">${esc(S[k].name)}${tg(k)}</h3><div>${L.map(s=>`<button data-fk="${k}" data-fs="${esc(s)}"><small>${esc(lab(s))}</small><b class="R-${esc(S[k].items[s].rar)}">${esc(S[k].items[s].name)}</b></button>`).join('')||'<span class="mut">Aucune bague, amulette ni joyau.</span>'}${L.length>1?`<button class="all" data-fk="${k}">Tout analyser</button>`:''}</div></div>`}).join('')}
$('fromb').onclick=async e=>{const d=e.target.closest('button')?.dataset;if(!d)return;const f=await(cat??=cataTab());await f((d.fs?[d.fs]:cataSlots(d.fk)).map(s=>toCat(d.fk,s)));$('k-st').scrollIntoView({block:'start',behavior:'smooth'})};
''')
s=r(s,"if(h==='builder')builder();if(h==='perso')perso();if(h==='craft')craft(1);if(cg)","if(h==='builder')builder();if(h==='perso')perso();if(h==='craft')craft(1);if(h==='catalysts')cat??=cataTab();$('only').parentElement.style.visibility=h==='stats'||h==='mods'||h==='gemmes'||h==='passifs'?'':'hidden';if(cg)")
s=r(s,"stats(a,b);gear(a,b);tryon();","stats(a,b);gear(a,b);tryon();fromBuilds();")
s=r(s,"/* ---------- rendu ---------- */",js+"\n\n/* ---------- rendu ---------- */")
s=r(s,'arbre de passifs superposé.','arbre de passifs superposé, plus un onglet Catalysts pour bagues, amulettes et joyaux.')
s=r(s,'/*ART*/',open('art.js').read())
s=r(s,'/*BUILDER*/',open('builder.js').read().replace('/*COMPAT*/',open('compat.js').read()))
s=r(s,'/*PERSO*/',open('perso.js').read())
s=r(s,'/*CRAFT*/',open('craft.js').read())
open('index.html','w').write(s)
for f in('mods.json','dict.json','icons.json'): shutil.copy('../cata/'+f,f)
