#!/usr/bin/env python3
"""Prépare une mise à jour : python3 outils/publier.py <dossier de la page>
Compresse les fichiers dans app/www et réécrit app/www/manifest.json. Il reste à commit et push."""
import gzip,hashlib,json,os,sys,datetime
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));src=sys.argv[1];W=R+'/app/www/'
s=open(src+'/index.html',encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]);s=s.replace(a,b)
i=s.index('<p class="mut" style="margin-top:6px">Fais un screen');j=s.index('</p>',i)
s=s[:i]+'<p class="mut" style="margin-top:6px">En jeu (client anglais), passe la souris sur l’objet, fais Ctrl + C, puis Ctrl + V ici. La lecture des screens n’existe que dans la version en ligne, car c’est Claude qui lit l’image.</p>'+s[j+4:]
i=s.index('<div style="position:relative"><input type="file" id="k-file"');s=s[:i]+'<div style="position:relative" hidden>'+s[i+len('<div style="position:relative">'):]
r('Clique sur un objet d’un de tes builds, ou colle un screen, et la page te donne le bon.','Clique sur un objet d’un de tes builds, ou colle un objet copié en jeu, et la page te donne le bon.')
r("images_unavailable:'La lecture d’image n’est pas disponible ici. Colle plutôt l’objet copié en jeu avec Ctrl + C.'","images_unavailable:'Je ne reconnais pas cet objet. Il faut le client du jeu en anglais, et copier avec Ctrl + C. Les screens ne marchent que dans la version en ligne.'")
r('<head>','<head><script>window.EXE=1</script>')
r('</body>','''<div id="maj" role="status" hidden style="position:fixed;inset:auto 0 0;z-index:20;background:#f3e9e4;color:#150d0f;padding:12px 20px;display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;justify-content:center"><b></b><button style="border-color:#150d0f">Recharger</button></div>
<script>{const m=document.getElementById('maj'),B=m.lastChild;let f=()=>location.reload();const show=(t,b,g)=>{m.firstChild.textContent=t;B.hidden=!b;B.textContent=b||'';f=g||f;m.style.display='flex';m.hidden=false};m.style.display='none';B.onclick=()=>f();const v=new EventSource('/_vivant');v.addEventListener('maj',()=>show('Une nouvelle version est prête. Tes builds sont gardés.','Recharger',()=>location.reload()));v.addEventListener('exe',()=>show('Une nouvelle version de l’app est disponible.','Mettre à jour',()=>{m.style.display='none';window.__maj()}));v.addEventListener('lanceur',()=>show('Cette version de l’exe est trop ancienne pour les mises à jour. Retélécharge-la sur github.com/HuHoudas/comparateur-poe2'))}</script></body>''')
F={'index.html':s.encode(),'icons.json':b'{"n":[],"r":[]}'}  # icônes du jeu : pas dans le dépôt public
for f in('engine.js','example.json','tree.json','mods.json','dict.json','gemmes.json','craft.json','pob0.json','pob1.json','pob2.json'): F[f]=open(src+'/'+f,'rb').read()
F['licences.txt']=open(R+'/LICENCES.md','rb').read()
old={};
try: old=json.load(open(W+'manifest.json'))
except OSError: pass
m={}
for k,v in F.items():
    z=gzip.compress(v,9,mtime=0);open(W+k+'.gz','wb').write(z);m[k]={'sha256':hashlib.sha256(z).hexdigest(),'taille':len(z)}
exe=old.get('exe',{'version':0,'sha256':''})  # complété par outils/construire.py
if old.get('fichiers')==m: print('Page inchangée, version',old['version']);sys.exit()
n=int(datetime.date.today().strftime('%Y%m%d'))*100+1
json.dump({'version':max(n,old.get('version',0)+1),'lanceur':2,'exe':exe,'fichiers':m},open(W+'manifest.json','w'),indent=1);print('Page version',json.load(open(W+'manifest.json'))['version'])
