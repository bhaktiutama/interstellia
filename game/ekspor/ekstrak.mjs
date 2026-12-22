import fs from 'fs';
const F=process.argv[2], OUT=process.argv[3];
const L=fs.readFileSync(F,'utf8').split('\n'); const seg=(a,b)=>L.slice(a-1,b).join('\n');
const P=()=>{const f=function(){};return new Proxy(f,{get(t,k,r){ if(k===Symbol.toPrimitive) return ()=>0; if(k===Symbol.iterator) return function*(){}; if(k==='then') return undefined; if(k in t.__s) return t.__s[k]; return PX;},set(t,k,v){t.__s[k]=v;return true;},apply(){return PX;},construct(){return PX;},has(){return true}})};
let PX; { const s={}; const f=function(){}; f.__s=s; PX=new Proxy(f,{get(t,k){ if(k===Symbol.toPrimitive) return ()=>0; if(k===Symbol.iterator) return function*(){}; if(k==='then') return undefined; if(k==='prototype') return t.prototype; return PX;},set(){return true;},apply(){return PX;},construct(){return PX;}}); }
const wt5=process.argv[4]||'';
globalThis.location={search:wt5};
const code=`(async()=>{ const THREE=PX,document=PX,groundMat=PX,LIGHT=PX,scene=PX,renderer=PX,specMat=()=>PX,LIGHT_GLSL='',camera=PX,bootStep=async()=>{},BOOT_W=[],depthMat=PX;
${seg(1273,1308)}
${seg(1331,1341).replace(/$/,'')} };
const TAU=Math.PI*2, HALF_L=4000;
const TEKS={lama:false}, REALISME={on:true}, GEDUNG={on:true}, TEKS_DEF='', GEDUNG_DEF='';
${seg(3473,3474)}
const UTIL={za0:6400,za1:6900}; const LATE_COLLIDERS=[]; const _isc2=PX; const player={};
${seg(4178,4198)}
function bakeShadeBox(){return PX}
${seg(4335,6839)}
${seg(18562,18567)}
return {CIRC,ART,HILLS,FIELD,BALLPARK,BRIDGES,DISTRICTS,cityCells,fieldList,windbreaks,FOREST,localRoads,ROAD_DETOURS,SKY_ROADS,STA40:{list:STA40.list,slots:STA40.slots},BUILD,houseList,MOSQUE:{list:MOSQUE.list,parts:MOSQUE.parts.length},parkBlocks,SITES,LANDMARK,DECK,MARKET,GANGS,YARD_TREES,RAGAM,KACA,MAHKOTA,UTIL_PLAN,PIPE,TERAS_H,TERAS_G,COL:COL.items,seedRng}; })()`;
const f=new Function('PX',"return "+code); 
const r=await f(PX);
fs.writeFileSync(OUT,JSON.stringify(r));
const c={}; for(const k in r.BUILD){c[k]=r.BUILD[k].length}
console.log('BUILD',c); const st={}; for(const k in r.BUILD) for(const b of r.BUILD[k]) st[b[7]]=(st[b[7]]||0)+1; console.log('gaya',st);
const cl={}; r.cityCells.forEach(x=>cl[x.cls]=(cl[x.cls]||0)+1); console.log('sel',cl);
const cr={}; r.fieldList.forEach(f=>{const k=f.meadow?'meadow':f.crop; cr[k]=(cr[k]||0)+1}); console.log('ladang',r.fieldList.length,cr,'forest',r.fieldList.filter(f=>f.forest).length,'lake',r.fieldList.filter(f=>f.lake).length,'windbreaks',r.windbreaks.length);
console.log('BALLPARK',r.BALLPARK,'FIELD',r.FIELD); console.log('HILLS',r.HILLS.map(h=>[h.s,h.za,h.h,h.rs,h.rz].map(x=>+x.toFixed(1)).join(',')).join(' | '));
console.log('mosque',r.MOSQUE.list.map(m=>m.map(x=>+x.toFixed(1)).join(',')).join(' | '));
for(const s of r.SITES) console.log(s.type,s.name||s.district?.name||'',[s.q.bs,s.q.bz,s.q.bw,s.q.bd].map(x=>+x.toFixed(1)).join(','),s.q.key);
console.log('LANDMARK',r.LANDMARK.s,r.LANDMARK.za,r.LANDMARK.h,'DECK',JSON.stringify(r.DECK));
console.log('STA40',JSON.stringify(r.STA40.list.map(p=>({za:p.za,dir:p.dir,lot:p.lot,drv:p.drv,plaza:p.plaza,n:p.stalls.length}))),'slots',r.STA40.slots.length);
console.log('BRIDGES',r.BRIDGES.length,r.BRIDGES.filter(b=>b.dir==='s').map(b=>[b.a0,b.len].map(x=>+x.toFixed(1)).join('+')).join(' | '));
console.log('RAGAM',JSON.stringify({...r.RAGAM,faces:r.RAGAM.faces.length}),'KACA',r.KACA.cand,r.KACA.n,r.KACA.n45,'MAHKOTA',r.MAHKOTA.n);
console.log('UTIL',r.UTIL_PLAN.modules,r.UTIL_PLAN.silos,r.UTIL_PLAN.pipes,'PIPE',JSON.stringify(r.PIPE));
console.log('taman',r.parkBlocks.length,'gang',r.GANGS.length,'yard',r.YARD_TREES.length,'localRoads',r.localRoads.length,'kolisi',r.COL.length,'rumah',r.houseList.length,'detour',r.ROAD_DETOURS.length,'pasar',r.MARKET.list.length,'lapak',r.MARKET.stalls.length,'seed akhir',r.seedRng);
console.log('pasar',r.MARKET.list.map(m=>`${m.name} (${m.s.toFixed(0)},${m.za.toFixed(0)}${m.big?',besar':''})`).join('; '));
let tall=r.BUILD.flat.filter(b=>b[5]+b[4]>90&&b[7]!==14).length; console.log('puncak>90',tall,'maks',Math.max(...r.BUILD.flat.map(b=>b[4]+b[5])));
