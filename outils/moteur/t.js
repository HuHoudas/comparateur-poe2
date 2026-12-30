const fs=require('fs'),path=require('path'),mk=require('./host.js');const used=new Set;
class F{get(k){for(const p of['src/'+k,k]){if(fs.existsSync(p)&&fs.statSync(p).isFile()){used.add(p);return fs.readFileSync(p)}}}}
const T=()=>performance.now();let t=T();
const L=mk(new WebAssembly.Module(fs.readFileSync('w/lua.wasm')),new F,s=>/missing node/.test(s)||console.log('  |',s.slice(0,600)));
console.log(L.run("return string.format('%5.2f|%d|%g|%s|%-5d|%05d|%x|%+d',3.14159,42.9,1e20,'abc',7,42,255,5)..tostring(0.1)..' '..tostring(1e15)..' '..tostring(-7)..' '..tostring(1/3)..tostring(1/0)"));
L.run("dofile'boot2.lua'".replace(/dofile'boot2.lua'/,fs.readFileSync('boot2.lua','utf8')));L.run(fs.readFileSync('boot.lua','utf8'));
L.run("dofile('HeadlessWrapper.lua')");console.log('init',T()-t,L.mem.buffer.byteLength/1e6);
L.run(fs.readFileSync('api.lua','utf8'));
const calc=(x,s)=>{const t=T();const r=JSON.parse(L.run(`return __calc([====[${x}]====],${s?JSON.stringify(s):'nil'})`));console.log('calc',Math.round(T()-t),s,r.found,r.out.CombinedDPS,r.out.TotalEHP,r.out.Life,L.mem.buffer.byteLength/1e6);return r};
const x=fs.readFileSync('real.xml','utf8');let r=calc(x);console.log(r.skills.join(','));calc(x,'Radiance');calc(x,'Flameblast');calc(x,'Frost Bomb');
for(const s of['Weapon 1','Ring 2','Helmet','Belt','Body Armour'])calc(x.replace(new RegExp(`itemId="\\d+" itemPbURL="" name="${s}"`),`itemId="0" itemPbURL="" name="${s}"`),'Radiance');
calc(x,'Radiance');
fs.writeFileSync('used.json',JSON.stringify([...used]));
