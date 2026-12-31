import json,math,zlib,base64,collections,random
t=json.load(open('/home/claude/pathofbuildingcommunity/pathofbuilding-poe2/src/TreeData/1_0/tree.json'))
N=t['nodes'];C=t['constants'];G=t['groups']
rows=[]
opt=collections.Counter()
for k,n in N.items():
    if n.get('isOnlyImage'): continue
    g=G[n['group']-1]; o=n['orbit'];
    a=C['orbitAnglesByOrbit'][o][n['orbitIndex']]; r=C['orbitRadii'][o]
    x=round(g['x']+math.sin(a)*r); y=round(g['y']-math.cos(a)*r)
    ty='key' if n.get('isKeystone') else 'jewel' if n.get('isJewelSocket') else 'attr' if n.get('isAttribute') else 'start' if n.get('classesStart') or n.get('isAscendancyStart') else 'quest' if n.get('isQuestReward') or n.get('isQuestFlagNode') else 'not' if n.get('isNotable') else 'small'
    d=dict(i=int(k),n=n['name'],t=ty,x=x,y=y,s=n['stats'],c=[c['id'] for c in n['connections']])
    if n.get('ascendancyName'): d['a']=n['ascendancyName']
    op=n.get('options')
    if ty!='attr' and op:
        if isinstance(op,list): d['v']={str(q.get('effectId',q.get('id'))):[q['name'],q['stats']] for q in op}; opt['list']+=1
        else:
            w={c:[q.get('name',n['name']),q.get('stats',n['stats'])] for c,q in op.items()}; d['w']=w; opt.update(op.keys())
    if n.get('classesStart'): d['cs']=n['classesStart']
    # règles de placement : u=nœuds requis, ua=ascendance requise, mc/mo=choix unique, mv=variante, fr=gratuit, ow=set d'arme seulement, vr=variante requise
    u=n.get('unlockConstraint')
    if u: d['u']=u['nodes']; d.update({'ua':u['ascendancy']} if u.get('ascendancy') else {})
    for q,z in(('isMultipleChoice','mc'),('isMultipleChoiceOption','mo'),('isMultipleChoiceVariant','mv'),('isFreeAllocate','fr'),('isOnlyWeaponSet','ow')):
        if n.get(q): d[z]=1
    if n.get('variantRequirement'): d['vr']=[n['variantRequirement']['nodeId'],n['variantRequirement'].get('effectId',0)]
    rows.append(d)
print(opt,collections.Counter(d['t'] for d in rows))
open('tree.json','w').write('[\n'+',\n'.join(json.dumps(d,separators=(',',':'),ensure_ascii=False) for d in rows)+'\n]')
# builds d'exemple
B={d['i']:d for d in rows}; adj=collections.defaultdict(set)
for d in rows:
    for c in d['c']:
        if c in B and not d.get('a') and not B[c].get('a') and 'quest' not in (d['t'],B[c]['t']): adj[d['i']].add(c);adj[c].add(d['i'])
start=[d['i'] for d in rows if 'Druid' in d.get('cs',[])][0]
def grow(goals,limit):
    S={start}
    while len(S)<limit:
        prev={s:None for s in S};q=collections.deque(S);hit=None
        while q:
            u=q.popleft()
            if u not in S and B[u]['t'] in('not','key') and goals(B[u]): hit=u;break
            if B[u]['t']=='start' and u!=start: continue
            for v in sorted(adj[u]):
                if v not in prev: prev[v]=u;q.append(v)
        if hit is None: break
        while hit is not None and hit not in S: S.add(hit);hit=prev[hit]
    return S-{start}
def txt(*w): return lambda d:any(x in ' '.join(d['s']) for x in w)
a=grow(txt('Fire','Ignite','Energy Shield'),95); b=grow(txt('Life','Armour','Fire'),108)
asc=[d['i'] for d in rows if d.get('a')=='Shaman' and d['t']=='not']
print(len(a),len(b),len(a&b),len(asc))
def xml(cls,lvl,stats,items,slots,skills,nodes,jew=()):
    from xml.sax.saxutils import escape,quoteattr as q
    X=f'<?xml version="1.0" encoding="UTF-8"?>\n<PathOfBuilding2>\n<Build ascendClassName="{cls}" className="Druid" level="{lvl}" mainSocketGroup="1" targetVersion="0_1">'
    X+=''.join(f'<PlayerStat stat="{k}" value="{v}"/>' for k,v in stats.items())+'</Build><Items activeItemSet="1">'
    for i,it in enumerate(items,1): X+=f'<Item id="{i}">\n{escape(it.strip())}\n<ModRange id="1" range="0.5"/></Item>'
    X+='<ItemSet id="1">'+''.join(f'<Slot itemId="{i}" name="{s}"/>' for i,s in enumerate(slots,1) if s)+'</ItemSet></Items><Skills activeSkillSet="1"><SkillSet id="1">'
    for g in skills:
        X+='<Skill enabled="true">'+''.join(f'<Gem enabled="true" {'skillId="Support"' if l==0 else ""} level="{l or 1}" quality="{qu}" nameSpec={q(n)}/>' for n,l,qu in g)+'</Skill>'
    at=[n for n in nodes if B[n]['t']=='attr']
    X+=f'</SkillSet></Skills><Tree activeSpec="1"><Spec treeVersion="1_0" classId="11" classInternalId="11" ascendClassId="2" ascendancyInternalId="Druid2" secondaryAscendClassId="nil" nodes="{",".join(map(str,sorted(nodes)))}"><Sockets>'+''.join(f'<Socket itemId="{i}" nodeId="{n}"/>' for i,n in jew)+f'</Sockets><Overrides><AttributeOverride strNodes="{",".join(map(str,at[::2]))}" dexNodes="" intNodes="{",".join(map(str,at[1::2]))}"/></Overrides></Spec></Tree></PathOfBuilding2>'
    return base64.urlsafe_b64encode(zlib.compress(X.encode(),9)).decode()
def it(r,n,b,imp,mods,q=20,d=''): return f'Rarity: {r}\n{n}\n{b}\n{d}Item Level: 80\nQuality: {q}\nLevelReq: 60\nImplicits: {len(imp)}\n'+'\n'.join(imp+mods)
sA=dict(**{'Spec:ArmourInc':60,'Spec:EnergyShieldInc':90,'FireResistOverCap':22},CombinedDPS=1480000,IgniteDPS=1420000,TotalDPS=60000,Speed=2.1,CritChance=0,HitChance=100,AreaOfEffectRadiusMetres=3.6,TotalEHP=17800,PhysicalMaximumHitTaken=4900,FireMaximumHitTaken=24100,ColdMaximumHitTaken=15800,LightningMaximumHitTaken=15800,ChaosMaximumHitTaken=5900,Life=1640,EnergyShield=1210,Mana=890,Spirit=150,Armour=3900,Evasion=900,PhysicalDamageReduction=31,EvadeChance=9,EffectiveBlockChance=20,FireResist=80,ColdResist=75,LightningResist=75,ChaosResist=28,ManaRegenRecovery=41.5,LifeRegenRecovery=0,Str=120,Dex=48,Int=190,EffectiveMovementSpeedMod=1.25)
sB=dict(**{'Spec:ArmourInc':120,'Spec:LifeInc':18,'FireResistOverCap':14,'ColdResistOverCap':6},CombinedDPS=1130000,IgniteDPS=1090000,TotalDPS=40000,Speed=1.8,CritChance=0,HitChance=100,AreaOfEffectRadiusMetres=4.1,TotalEHP=29600,PhysicalMaximumHitTaken=8200,FireMaximumHitTaken=31000,ColdMaximumHitTaken=19400,LightningMaximumHitTaken=19400,ChaosMaximumHitTaken=9700,Life=2510,EnergyShield=240,Mana=720,Spirit=130,Armour=9800,Evasion=400,PhysicalDamageReduction=55,EvadeChance=4,EffectiveBlockChance=38,FireResist=82,ColdResist=76,LightningResist=75,ChaosResist=52,ManaRegenRecovery=29,LifeRegenRecovery=48,Str=212,Dex=48,Int=121,EffectiveMovementSpeedMod=1.3)
belt=it('RARE','Ash Clasp','Heavy Belt',['{range:0.5}(20-30)% increased Stun Threshold'],['{prefix}{range:0.4}+(120-140) to maximum Life','{suffix}{range:0.5}+(36-40)% to Fire Resistance'])
iA=[it('RARE','Cinder Song','Ashen Staff',['{enchant}{rune}Gain 20% of Damage as Extra Fire Damage'],['{prefix}{range:0.8}(90-104)% increased Fire Damage','{suffix}+4 to Level of all Fire Skills','{suffix}{range:0.3}(20-24)% increased Cast Speed']),
 it('RARE','Dusk Shroud','Conjurer Mantle',[],['{prefix}{range:0.5}+(60-79) to maximum Energy Shield','{prefix}{range:0.5}+(80-99) to maximum Life','{suffix}{range:0.4}+(36-40)% to Cold Resistance','{suffix}{fractured}{range:0.2}+(16-19)% to Chaos Resistance','Corrupted'],d='Armour: 610\nEnergy Shield: 318\n'),
 belt, it('RARE','Rift Circle','Sapphire Ring',['{range:0.5}+(20-30)% to Cold Resistance'],['{prefix}{range:0.6}(30-34)% increased Fire Damage','{suffix}{range:0.2}+(26-30)% to Lightning Resistance']),
 it('RARE','Swift Stride','Totemic Greaves',[],['{prefix}25% increased Movement Speed','{suffix}{range:0.5}+(31-35)% to Lightning Resistance'])]
iB=[it('RARE','Ember Will','Ashen Staff',['{enchant}{rune}Gain 20% of Damage as Extra Fire Damage'],['{prefix}{range:0.2}(75-89)% increased Fire Damage','{suffix}+4 to Level of all Fire Skills','{suffix}{range:0.5}+(28-30) to Strength']),
 it('RARE','Oak Bastion','Warlord Cuirass',[],['{prefix}{range:0.8}+(150-174) to maximum Life','{suffix}{range:0.4}+(36-40)% to Cold Resistance','{suffix}{desecrated}{range:0.7}+(20-23)% to Chaos Resistance'],d='Armour: 2140\n'),
 belt, it('RARE','Rift Loop','Amethyst Ring',['{range:0.5}+(7-13)% to Chaos Resistance'],['{prefix}{range:0.6}+(70-84) to maximum Life','{suffix}{range:0.9}+(36-40)% to Lightning Resistance']),
 it('RARE','Swift March','Totemic Greaves',[],['{prefix}30% increased Movement Speed','{suffix}{range:0.5}+(31-35)% to Lightning Resistance'])]
sl=['Weapon 1','Body Armour','Belt','Ring 1','Boots']
kA=[[('Flameblast',19,20),('Ignite III',0,0),('Searing Flame III',0,0),('Rapid Casting II',0,0)],[('Frost Bomb',18,5),('Potent Exposure',0,0)],[('Mana Remnants',18,0),('Abundant Remnants II',0,0)]]
kB=[[('Flameblast',18,20),('Ignite III',0,0),('Searing Flame III',0,0),('Magnified Area II',0,0)],[('Frost Bomb',18,0),('Potent Exposure',0,0)],[('Barkskin',18,0)]]
json.dump([dict(name='Exemple bouclier',code=xml('Shaman',91,sA,iA,sl,kA,a|set(asc[:4]))),dict(name='Exemple tank',code=xml('Shaman',93,sB,iB,sl,kB,b|set(asc[2:6])))],open('example.json','w'),indent=0)
