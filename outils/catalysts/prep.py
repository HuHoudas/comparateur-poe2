import json,re,collections
r=json.load(open('raw.json'))
CAT=[('Flesh',['life']),('Neural',['mana']),('Carapace',['defences','armour','evasion','energy_shield']),('Adaptive',['attribute']),("Xoph's",['fire']),("Tul's",['cold']),("Esh's",['lightning']),("Uul-Netol's",['physical']),("Chayula's",['chaos']),('Reaver',['attack']),('Sibilant',['caster']),('Skittering',['speed']),('Necrotic',['minion'])]
VIS=['life','mana','defences','armour','evasion','energy_shield','attribute','fire','cold','lightning','physical','chaos','attack','caster','speed','minion','elemental','resistance','damage','critical','ailment','bleed','poison','curse','aura','gem','block','flask','charm','drop']
num=r'\d+(?:\.\d+)?'
def rng(lo,hi):
    b=re.findall(num,hi);it=iter(b)
    if len(re.findall(num,lo))!=len(b): return hi
    return re.sub(num,lambda m:(lambda h:m[0] if m[0]==h else f'({m[0]}–{h})')(next(it)),lo)
core=['Ring','Amulet','Ruby','Emerald','Sapphire','Time-Lost Ruby','Time-Lost Emerald','Time-Lost Sapphire']
skip={'Diamond','Time-Lost Diamond','Timeless Jewel','Charm','Flask','Transcendent Limb',"Prospero's Coin",'Fishing Rod'}
norm=lambda s:re.sub(r'\d+','#',re.sub(r'\(-?[\d.]+-+[\d.]+\)|\d+(\.\d+)?','#',s))
K=collections.defaultdict(lambda:collections.defaultdict(list))
for m in r:
    k=(m['src']=='Desecrated',m['p'],' / '.join(norm(l[0]) for l in m['L']),tuple(sorted(m['T'])))
    for t,g in m['I'].items():
        if t not in skip: K[k][(t,g)].append(m)
rows=[]
for k,d in K.items():
    by=collections.defaultdict(list)
    for (t,g),ms in d.items():
        b=max(ms,key=lambda m:(m['lv'],m['id']));by[(b['id'],g,t in core)].append((t,len(ms)))
        by[(b['id'],g,t in core)+('m',)]=[b]
    for kk in [x for x in by if len(x)==3]:
        b=by[kk+('m',)][0];its=by[kk]
        tx=[' / '.join(rng(l[1+2*i],l[2+2*i]) for l in b['L']) for i in range(5)]
        T=[t for t in VIS if t in b['T']]
        o=dict(m=tx[0],q=tx[1:],p=k[1],t=T,i=sorted((t for t,_ in its),key=lambda t:(core+[t]).index(t)),n=max(n for _,n in its),l=b['lv'])
        if k[0]:o['s']='d'
        elif kk[1]:o['s']='g'
        rows.append(o)
seen={};R=[]
for o in rows:
    k=json.dumps(o);
    if k not in seen: seen[k]=1;R.append(o)
order={t:i for i,t in enumerate(VIS)}
R.sort(key=lambda o:(min([order[t] for t in o['t']],default=99),re.sub(r'[\d()–+.% ]','',o['m'])))
isc=lambda o:o['i'][0] in core
print(len(R),sum(map(isc,R)))
cs=[o for o in R if isc(o)]
for n,ts in CAT: print(n,sum(any(t in ts for t in o['t']) for o in cs),sum(any(t in ts for t in o['t']) and any(i in('Ring','Amulet') for i in o['i']) for o in cs))
allc=sum([t for _,t in CAT],[])
print('sans catalyst',[ (o['m'],o['t']) for o in cs if not set(o['t'])&set(allc)][:60])
for t in VIS:
    if t not in allc:
        c=collections.Counter();z=0;a=0
        for o in cs:
            if t in o['t']:
                a+=1;h=[n for n,ts in CAT if set(ts)&set(o['t'])]
                z+=not h
                for n in h:c[n]+=1
        print(t,a,'aucun',z,dict(c))
print('non amplifiés',len([1 for o in cs if o['q'][0]==o['m']]),[o['m'] for o in cs if o['q'][0]==o['m']][:40])
open('mods.json','w').write('[\n'+',\n'.join(json.dumps(o,ensure_ascii=False,separators=(',',':')) for o in R)+'\n]')
