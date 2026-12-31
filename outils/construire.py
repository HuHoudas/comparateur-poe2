#!/usr/bin/env python3
"""Reconstruit l'exe et le zip, puis note leur version et leur empreinte dans le manifeste.
À lancer après publier.py, seulement si app/main.go a changé (penser à augmenter « numero »)."""
import hashlib,json,os,re,subprocess,zipfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=R+'/app';Z=R+'/telecharger/ComparateurPoE2.zip'
num=int(re.search(r'numero\s*=\s*"(\d+)"',open(A+'/main.go').read())[1])
subprocess.check_call(['go','build','-trimpath','-ldflags','-s -w -H windowsgui','-o',R+'/ComparateurPoE2.exe','.'],cwd=A,env={**os.environ,'CGO_ENABLED':'0','GOOS':'windows','GOARCH':'amd64','GOTOOLCHAIN':'local'})
z=zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=9);z.write(R+'/ComparateurPoE2.exe','ComparateurPoE2.exe')
for n in sorted(os.listdir(R+'/images')):
    if os.path.isdir(R+'/images/'+n): z.writestr('images/'+n+'/','')
z.writestr('images/LISEZMOI.txt',open(R+'/outils/LISEZMOI.txt',encoding='utf-8').read().replace('\n','\r\n').encode('utf-8-sig'));z.close()
p=A+'/www/manifest.json';m=json.load(open(p));m['exe']={'version':num,'sha256':hashlib.sha256(open(Z,'rb').read()).hexdigest()};json.dump(m,open(p,'w'),indent=1);print('Exe version',num)
