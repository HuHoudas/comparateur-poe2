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
    o['d']=re.sub(r'(?i)^metadata/items/','',b['n'])
    key=json.dumps({k:v for k,v in o.items() if k!='d'},sort_keys=True)
    if key in seen:seen[key]['d']+='|'+o['d'];continue
    seen[key]=o;B.append(o)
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
# identifiants des runes dans les liens Craft of Exile
RK={}
for k,n in dict(Fire='Desert',Cold='Glacial',Lightning='Storm',Enhance='Iron',Life='Body',Mana='Mind',LifeRecovery='Rebirth',ManaRecovery='Inspiration',Stun='Stone',Accuracy='Vision',Strength='Robust',Dexterity='Adept',Intelligence='Resolve',Physical='Tempered').items():
    for t in('','Lesser','Greater','Perfect'):RK['Rune'+k+t]=(t+' ' if t else '')+n+' Rune'
for i,n in((1,'Ward'),(2,'Charging')):
    for t in('Normal','Lesser','Greater','Perfect'):RK[f'RuneWard{i}{t}']=(t+' ' if t!='Normal' else '')+n+' Rune'
RK.update({'SoulCore'+k:'Soul Core of '+n for k,n in zip('Vision Chaos Bleed MaxLife MaxMana Enlighten Ignite Freeze Shock Light Elemental Speed Crit Strength Dexterity Intelligence'.split(),'Vizoma Tacati Opiloti Jiquani Zalatl Citaqualotl Puhuarte Tzamoto Xopec Azcapa Topotante Quipolatl Ticaba Atmohua Cholotl Zantipi'.split())})
N=lambda pre,L:RK.update({pre+str(i+1):n for i,n in enumerate(L) if n})
N('RuneSpecial',['Greater Rune of Leadership','Greater Rune of Tithing','Greater Rune of Alacrity','Greater Rune of Nobility',"Hedgewitch Assandra's Rune of Wisdom","Saqawal's Rune of the Sky","Fenumus' Rune of Agony","Farrul's Rune of Grace","Farrul's Rune of the Chase","Craiceann's Rune of Warding","Saqawal's Rune of Memory","Saqawal's Rune of Erosion","Farrul's Rune of the Hunt","Craiceann's Rune of Recovery","Courtesan Mannan's Rune of Cruelty","Thane Grannell's Rune of Mastery","Fenumus' Rune of Spinning","Countess Seske's Rune of Archery","Thane Girt's Rune of Wildness","Fenumus' Rune of Draining","Thane Myrk's Rune of Summer","Lady Hestra's Rune of Winter","Thane Leld's Rune of Spring","The Greatwolf's Rune of Claws","The Greatwolf's Rune of Willpower"])
RK.update({'Talisman'+(k if k!='Primate' else 'Monkey'):k+' Idol' for k in 'Snake Primate Owl Cat Wolf Stag Boar Bear Ox Rabbit Fox'.split()});RK.update({'Idol'+k:k+' Idol' for k in 'Panther Hawk Stoat Bat'.split()})
N('TalismanSpecial',['Idol of '+x for x in 'Sirrius Thruldana Grold Eeshta Egrin Maxarius Ralakesh'.split()]);N('IdolSpecial',['Idol of '+x for x in 'Greust Yeena Eramir Oak Alira Kraityn Silk'.split()]);N('IdolCorrupted',['Idol of the '+x for x in 'Sycophant Martyr Pharisee'.split()])
N('SoulCoreSpecial',[a+"'s Soul Core of "+b for a,b in (x.split(':') for x in 'Hayoxi:Heatproofing Zalatl:Insulation Topotante:Dampening Atmohua:Retreat Quipolatl:Flow Tzamoto:Ferocity Uromoti:Attenuation Opiloti:Assault Guatelitzi:Endurance Xopec:Power Estazunti:Convalescence Tacati:Affliction Cholotl:War Citaqualotl:Foulness Xipocado:Dominion Jiquani:Automation Jiquani:Malediction Jiquani:Targeting Jiquani:Rallying Jiquani:Radiance Jiquani:Severing Jiquani:Rippling Jiquani:Quaking Jiquani:Munitions Jiquani:Snares Jiquani:Abundance Jiquani:Squalls Jiquani:Thundering Atziri:Devotion Atziri:Vitality Atziri:Alacrity Atziri:Inoculation'.split())])
RK.update({x+'sGaze':x+"'s Gaze" for x in 'Amanamu Tecrod Kurgal Ulaman'.split()});RK.update(dict(ThesisOfBlood="Guatelitzi's Thesis",ThesisOfSacrifice="Citaqualotl's Thesis",ThesisOfSouls="Jiquani's Thesis",ThesisOfExperiments="Quipolatl's Thesis",AugmentAnoint='Raven-Touched Shard',RuneUpgrade='Masterwork Rune',RuneConvertFire='Passion of Aldur',RuneConvertCold='Breath of Aldur',RuneConvertLightning='Ire of Aldur',RuneConvertChaos='Betrayal of Aldur'))
RK.update({a+b:a+' '+b for a,L in(('Emergent','Vigour Possibility Protection Instinct'),('Carved','Cunning Majesty Mischief Tenacity')) for b in L.split()})
RK.update({'RuneWardSpecial'+str(i):'Warding Rune of '+n for i,n in {1:'Reinforcement',2:'Protection',3:'Disintegration',4:'Desperation',8:'Symbiosis',9:'Courage',10:'Stability',13:'Glancing',14:'Heart',15:'Nourishment',16:'Annihilation',18:'Armature',19:'Obsession',20:'Equinox',21:'Salvaging',23:'Bodyguards',24:'Hollowing'}.items()})
A='Ancient Rune of ';N('RuneOfTheAncients',[A+x for x in ['Splinters','Dueling','the Titan','Shattering','Prowess','Control','Discovery','Decay','Witchcraft','the Horde','Animosity','Detonation','Retaliation']]+['Rune of '+x for x in ['Vitality','the Hunt','Liberation','Culmination','Renown','Accumulation','Foundations','the Prism','the Blossom','Consistency','Reach','Vital Flame','Confrontation']]+[A+x for x in ['Extraction','Blades','Mechanism']])
RK.update({'RuneWarping'+k:n for k,n in dict(AdditionalSuffix="Serle's Triumph",CreateJewelSocket="Cadigan's Epiphany",AdditionalCraftedMod="Astrid's Creativity",TimeInfluence="Uhtred's Sidereus",MarksmanInfluence="Kolr's Hunt",BerserkerInfluence="Vorana's Carnage",DestructionInfluence="Thrud's Might",SoulInfluence="Medved's Tending",DecayInfluence="Katla's Gloom",OlrothsLegacy="Aldur's Legacy").items()})
sq=lambda t:re.sub(r"[^a-zà-ÿ-]","",t.lower())
RK.update({'~'+sq(n[10:]):n for n in R if n.startswith('Legacy of ')})
print('runes sans nom connu',[n for n in RK.values() if n not in R],'oubliées',[n for n in R if n not in RK.values()])
RK={k:v for k,v in RK.items() if v in R}
# type de chaque objet à socketer (tout ce qui n'est pas une rune)
RT={};n=None
for l in open('/home/claude/eng/src/Data/ModRunes.lua',encoding='utf-8'):
    m=re.match(r'\t\["(.+)"\] = \{',l)
    if m:n=m[1]
    m=re.match(r'\t+type = "(\w+)"',l)
    if m and m[1]!='Rune' and n in R:RT[n]=re.sub(r'(?<=[a-z])(?=[A-Z])',' ',m[1])
print('types',len(RT),sorted(set(RT.values())))
s=json.dumps({'B':B,'RK':RK,'RT':RT,'M':M,'E':E,'L':EM,'R':R,'U':U},ensure_ascii=False,separators=(',',':'));open('/home/claude/cmp/craft.json','w').write(s);import gzip;print(len(M),len(s),len(gzip.compress(s.encode())))
