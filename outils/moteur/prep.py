import re,glob,os,sys
root='/home/claude/pathofbuildingcommunity/pathofbuilding-poe2/src/'
os.chdir('/home/claude/eng/src')
EX=r'((?:[\w]+)(?:\.\w+|\[(?:[^\[\]]|\[(?:[^\[\]]|\[[^\[\]]*\])*\])*\])*)'
def conv(t):
    out=[]
    for l in t.split('\n'):
        if re.match(r'\s*--',l): out.append(l);continue
        l=re.sub(r'^(\s*)const\b',r'\1local',l)
        l=l.replace("depth += 1 elseif char == \"}\" then depth -= 1 end","depth = depth + 1 elseif char == \"}\" then depth = depth - 1 end")
        l=re.sub(r'\|([\w, ]*)\| -> (.+?)( \}|,)?$',lambda m:'function(%s) return %s end%s'%(m[1],m[2],m[3] or ''),l)
        l=l.replace('do line += 1 end','do line = line + 1 end').replace(' or tradeName)?.:lower()',' or tradeName):lower()')
        l=re.sub(r'\b(do|then|else) (\w+) \+= (\w+) (end|else)\b',r'\1 \2 = \2 + \3 \4',l)
        while True:
            m=re.sub(EX+r'\?\.(\[?)',lambda m:'__o(%s)%s'%(m[1],'[' if m[2] else '.'),l,count=1)
            if m==l: break
            l=m
        m=re.match(r'^(\s*)([^\s"\'=][^"\'=]*?) (\+|-|\*|/|\.\.)= (.+?)\s*$',l)
        if m: l=f'{m[1]}{m[2]} = {m[2]} {m[3]} ({m[4]})'
        out.append(l)
    return '\n'.join(out)
for f in glob.glob('Modules/*.lua')+glob.glob('Classes/*.lua')+['Launch.lua']:
    t=open(root+f,encoding='utf-8',newline='').read().replace('\r\n','\n'); n=conv(t)
    if f=='Launch.lua': n=re.sub(r'^#@.*','',n)
    if re.search(r'^\s*(if .* then )?continue\b( end)?$',n,re.M):
        # continue -> goto, étiquette avant le `end` de la boucle englobante (indentation)
        L=n.split('\n');k=0;i=0
        while i<len(L):
            if re.search(r'(^\s*|then )continue( end)?$',L[i]):
                ind=len(L[i])-len(L[i].lstrip('\t'));j=i
                while not(re.match(r'\t*(for|while)\b',L[j]) and len(L[j])-len(L[j].lstrip('\t'))<ind): j-=1
                li=len(L[j])-len(L[j].lstrip('\t'));e=i
                while not(L[e]=='\t'*li+'end'): e+=1
                k+=1;L[i]=re.sub(r'continue( end)?$',rf'goto __c{k}\1',L[i]);L[j]=L[j]+' do';L[e]='\t'*li+f'end ::__c{k}:: end'
                if False: pass
            i+=1
        n='\n'.join(L)
    open(f,'w',encoding='utf-8',newline='').write(n)
