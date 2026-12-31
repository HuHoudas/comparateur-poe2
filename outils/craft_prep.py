import json,re
d=json.load(open('/home/claude/cata/craft_raw.json'));P={'Item':'I','Flask':'F','Charm':'C',"Prospero's Coin":'P','Jewel':'J','Corruption':'V','Desecrated':'D','Bloodmarked':'B','Exclusive':'X'}
L=lambda v:v if isinstance(v,list) else [v[k] for k in sorted((k for k in v if k.isdigit()),key=int)]
B=[];seen={}
UB={u['b'] for u in d['U']}
raw=open('/home/claude/eng/src/Data/Bases/ring.lua').read()
import glob
nm={}
for f in glob.glob('/home/claude/eng/src/Data/Bases/*.lua'):
    for i,n in re.findall(r'itemBases\["([^"]+)"\] = \{\s*name = "([^"]*)"',open(f).read()):nm[i]=n
for b in sorted(d['B'],key=lambda b:(b['t'],b.get('s') or '',b['r'][0],nm[b['n']])):
    n=nm[b['n']]
    if 'demigods' in b['g'] or b['t']=='Fishing Rod' or b['t']=='Transcendent Limb':continue
    if b.get('h') and not(n in UB or b['n'] in UB):continue
    im=[l for l in L(b['i']) if l];vl=b.get('vl')
    o={'n':n,'t':b['t'],'g':' '.join(b['g']),'r':b['r']}
    if b.get('s'):o['s']=b['s']
    if b.get('h'):o['h']=1
    if im:o['i']=im;o['it']=[' '.join(x) if x else '' for x in L(b.get('it') or [])]
    for k,z in(('w','w'),('a','a'),('f','f'),('c','c'),('k','k'),('q','q'),('sp','sp'),('cl','cl')):
        if b.get(k):o[z]=b[k]
    key=json.dumps(o,sort_keys=True)
    if key in seen:continue
    seen[key]=1;B.append(o)
from collections import Counter
dup=Counter(b['n'] for b in B);print('bases',len(B),'mêmes noms',[n for n,c in dup.items() if c>1][:30])
M={}
use={i for e in d['E'] if isinstance(e['m'],dict) for i in e['m'].values()}
for k,v in d['M'].items():
    p,i=k.split(':',1);t=v[0];W=L(v[5])
    if p=='Desecrated' and (not t or not any(x in v[6] for x in('ulaman_mod','amanamu_mod','kurgal_mod'))):continue
    if p=='Item' and i not in use and not any(x[0]!='!' for x in W) and not i.startswith('Alloy'):continue
    if t=='SpecialCorrupted':continue
    M[P[p]+i]=[t[:1] if t in('Prefix','Suffix') else '',v[1],'\n'.join(L(v[2])),v[3],v[4],' '.join(W),' '.join(L(v[6])),' '.join(L(v[7])) if len(v)>7 and v[7] else 0]
E=[]
for e in d['E']:
    if not isinstance(e['m'],dict):continue
    m={}
    for s,i in e['m'].items():
        k='I'+i if 'I'+i in M else 'X'+i if 'X'+i in M else None
        if k:m[s]=k
    if m:E.append([e['n'],e['l'],m])
E.sort(key=lambda e:(re.sub(r'^(Lesser|Greater|Perfect) ','',e[0]),e[1]))
EM=[[e['n'],e['l'],1 if e['j'] else 0,{c:{s[0]:'J'+i for s,i in v.items()} for c,v in e['m'].items() if isinstance(v,dict)}] for e in sorted(d['L'],key=lambda e:(e['j'],e['l'],e['n']))]
R={n:{s:[L(v[0]),1 if v[1] else 0,L(v[2]) if v[2] else 0,v[3] or 0,v[4],1 if v[5] else 0,v[7]] for s,v in ((s,(L(v) if False else v)+[None]*9) for s,v in x.items())} for n,x in sorted(d['R'].items())}
U=[]
for u in sorted(d['U'],key=lambda u:u['n']):
    f=lambda x:[[re.sub(r'\{[^}]*\}','',l[0]),' '.join(l[1] or [])] for l in L(x) if l[0]]
    b=u['b'];b=nm.get(b,b)
    U.append([u['n'],b,f(u['i']),f(u['x']),u.get('l') or 0,u['v'] if u.get('v') and u['v']!='Current' else 0,u.get('s') or 0,f(u['e'])])
names={b['n'] for b in B};print('uniques sans base',[(u[0],u[1]) for u in U if u[1] not in names][:20],len(U));print(U[3])
s=json.dumps({'B':B,'M':M,'E':E,'L':EM,'R':R,'U':U},ensure_ascii=False,separators=(',',':'));open('/home/claude/cmp/craft.json','w').write(s);import gzip;print(len(M),len(s),len(gzip.compress(s.encode())))
