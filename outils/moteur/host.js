// Hôte JS de l'interpréteur Lua (WebAssembly)
function makeLua(mod,files,log){
  let I,U8,mem,sp,cur=null;const te=new TextEncoder,td=new TextDecoder,THROW={};
  const u8=()=>U8&&U8.length&&U8.buffer===mem.buffer?U8:(U8=new Uint8Array(mem.buffer));
  const cs=p=>{const u=u8();let e=p;while(u[e])e++;return td.decode(u.subarray(p,e))};
  const put=(p,s)=>{const u=u8();for(let i=0;i<s.length;i++)u[p+i]=s.charCodeAt(i);return s.length};
  function fmt(f,v){const m=/^%([-+ #0]*)(\d*)(?:\.(\d*))?([a-zA-Z])$/.exec(f)||['','','',undefined,'g'];const F=m[1],c=m[4];let P=m[3]===undefined?-1:+m[3]||0,s,neg=v<0||Object.is(v,-0)&&!'diuxXo'.includes(c);let a=Math.abs(v),up=/[A-Z]/.test(c),l=c.toLowerCase();
    const ex=s=>s.replace(/e([+-])(\d)$/,'e$10$2');
    if(!isFinite(v)){s=isNaN(v)?'nan':'inf';if(isNaN(v))neg=false}
    else if(l==='d'||l==='i'||l==='u'){a=Math.trunc(a);s=BigInt(a).toString();if(!a)neg=false;if(P>=0)s=s.padStart(P,'0')}
    else if(l==='x'||l==='o'){let b=BigInt(Math.trunc(a));if(neg){b=BigInt.asUintN(32,-b);neg=false}s=b.toString(l==='x'?16:8);if(P>=0)s=s.padStart(P,'0')}
    else{if(P<0)P=6;if(l==='f')s=a>=1e21?BigInt(a).toString()+(P?'.'+'0'.repeat(P):''):a.toFixed(Math.min(P,100));
      else if(l==='e')s=ex(a.toExponential(P));
      else{P=P||1;if(!a)s='0';else{const e=+a.toExponential(P-1).split('e')[1];if(e<-4||e>=P){s=a.toExponential(P-1);if(!F.includes('#'))s=s.replace(/\.?0+e/,'e');s=ex(s)}else{s=a.toFixed(Math.max(0,P-1-e));if(!F.includes('#')&&s.includes('.'))s=s.replace(/\.?0+$/,'')}}}}
    if(up)s=s.toUpperCase();const sg=neg?'-':F.includes('+')&&'difeg'.includes(l)?'+':F.includes(' ')&&'difeg'.includes(l)?' ':'';const w=+m[2]||0;
    if(F.includes('-'))return(sg+s).padEnd(w);if(F.includes('0')&&isFinite(v)&&!('diuxo'.includes(l)&&m[3]!==undefined))return sg+s.padStart(w-sg.length,'0');return(sg+s).padStart(w)}
  const enc=new Map;
  const imp={m:Object.assign(Object.fromEntries(['sin','cos','tan','asin','acos','atan2','atan','sinh','cosh','tanh','exp','log','log10','log2','pow'].map(k=>[k,Math[k]])),{fmod:(a,b)=>a%b}),
    e:{fmt:(b,f,v)=>put(b,fmt(cs(f),v)),num:(p,n)=>Number(td.decode(u8().subarray(p,p+n)))||0,
      file:(p,n)=>{const k=td.decode(u8().subarray(p,p+n));const f=files.get(k);if(f===undefined)return-1;cur=typeof f==='string'?te.encode(f):f;return cur.length},copy:p=>{u8().set(cur,p);cur=null},
      print:(p,n)=>log(td.decode(u8().subarray(p,p+n))),now:()=>performance.now()+performance.timeOrigin,
      try:(f,L,ud)=>{const s=sp.value;try{I.exports.__indirect_function_table.get(f)(L,ud);return 0}catch(e){if(e!==THROW)throw e;sp.value=s;return 1}},throw:()=>{throw THROW}}};
  I=new WebAssembly.Instance(mod,imp);mem=I.exports.memory;sp=I.exports.__stack_pointer;I.exports.init();
  return{mem,run(code){const b=te.encode(code),p=I.exports.alloc(b.length+1);u8().set(b,p);const r=I.exports.run(p,b.length),n=I.exports.rlen();I.exports.release(p,b.length+1);const s=td.decode(u8().subarray(r,r+(n&0x3fffffff)));if(n&0x40000000)throw Error(s);return s},fmt}}
if(typeof module!=='undefined')module.exports=makeLua;
