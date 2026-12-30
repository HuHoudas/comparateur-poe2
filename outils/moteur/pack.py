import json,os,glob,gzip
used=json.load(open('used.json'));txt={};empty=[]
for f in used:
    k=f[4:] if f.startswith('src/') else f
    if f.endswith(('.zst','.png','.jpg')): empty.append(k)
    else: txt[k]=1
for f in glob.glob('src/Data/**/*.lua',recursive=True)+glob.glob('src/Modules/*.lua')+glob.glob('src/Classes/*.lua')+glob.glob('src/TreeData/legion/*.lua'):
    txt[f[4:]]=1
out={}
for k in txt:
    p='src/'+k if os.path.exists('src/'+k) else k
    out[k]=open(p,encoding='utf-8',errors='surrogateescape').read()
bad=[k for k,v in out.items() if any(0xdc80<=ord(c)<=0xdcff for c in v)];print('nonutf',bad)
for k in bad: out[k]=out[k].encode('utf-8','surrogateescape').decode('latin1')
print(len(out),sum(len(v) for v in out.values())/1e6,len(empty))
print(sorted(((len(v),k) for k,v in out.items()),reverse=True)[:12])
# séparer : noyau + descriptions propres aux compétences
parts=[{},{},{}];sz=[0,0,0]
for k,v in sorted(out.items(),key=lambda x:-len(x[1])):
    i=sz.index(min(sz));parts[i][k]=v;sz[i]+=len(v)
parts[0]['__empty']=empty
for i,p in enumerate(parts):
    s=json.dumps(p,ensure_ascii=False,separators=(',\n',':'));open(f'../cmp/pob{i}.json','w',encoding='utf-8').write(s);print(len(s)/1e6,len(gzip.compress(s.encode()))/1e6)
