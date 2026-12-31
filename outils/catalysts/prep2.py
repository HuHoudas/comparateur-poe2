import json,re,collections
r=json.load(open('raw2.json'));V=re.search(r"VIS=(\[.*?\])",open('prep.py').read())[1];VIS=eval(V)
nz=lambda s:re.sub(r'\s+',' ',re.sub(r'[+-]?(?:\(-?[\d.]+-+[\d.]+\)|\d+(?:\.\d+)?)','#',s)).strip().lower()
# un mod à plusieurs lignes porte les tags de toutes ses lignes : on préfère celui d'une seule ligne
rank=lambda x:(x[5]>1,not x[3],['Jewel','Item','Implicit','Desecrated','Corruption','Exclusive'].index(x[2]))
best={}
for x in sorted(r,key=rank):
    k=nz(x[0])
    if k in best or not re.search('[a-z]{3}',k): continue
    a=re.findall(r'\d+(?:\.\d+)?',x[1]);sc=''.join('1' if float(v)>=119 else '0' for v in a)
    best[k]=[sc,[t for t in VIS if t in x[4]]]
print(len(best),{k:best[k] for k in ['# to maximum life','#% to fire resistance','# to level of all spell skills','#% increased cast speed','adds # to # fire damage to attacks','#% increased light radius','#% increased rarity of items found','# to spirit','#% to all elemental resistances','allocates #'] if k in best})
open('dict.json','w').write('{\n'+',\n'.join(json.dumps(k,ensure_ascii=False)+':'+json.dumps([v[0],' '.join(v[1])]) for k,v in best.items())+'\n}')
