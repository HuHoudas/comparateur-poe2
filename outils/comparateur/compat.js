// règles de compatibilité support / compétence, les mêmes que Path of Building
const tmatch=(x,t,m)=>{const s=[];for(const k of x){if(k===73){const o=s.pop();s.push(s.pop()||o)}else if(k===74){const o=s.pop();s.push(s.pop()&&o)}else if(k===75)s.push(!s.pop());else s.push(t.has(k)||!!m?.includes(k))}return s.some(Boolean)};
const tcan=(F,E,t)=>!E.x&&!(F.e&&tmatch(F.e,t))&&(!F.r||tmatch(F.r,t,F.im?null:E.m));
// types de la compétence une fois les supports posés (certains supports en ajoutent)
const ttypes=(E,Fs)=>{const t=new Set(E.t),left=new Set(Fs);let go=true;while(go){go=false;for(const F of left)if(tcan(F,E,t)){left.delete(F);(F.a||[]).forEach(k=>t.add(k));go=true}}return t};
const fits=(g,s,others)=>(g.E||[]).some(E=>{const Fs=[...others,s].flatMap(x=>x.F||[]),t=ttypes(E,Fs);return(s.F||[]).some(F=>tcan(F,E,t))});
const famOf=s=>(s.F||[]).flatMap(F=>F.f||[]),clash=(s,o)=>s.i===o.i||famOf(s).some(f=>famOf(o).includes(f));
