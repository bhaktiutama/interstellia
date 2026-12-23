// Ekspor dua rumah pemain (38h): tiap mesh dengan nama bahan dan simpul induk (pintu, kabin lift, tirai), kerangka lokal rumah.
const ev=window.__ev; const HM=ev('HOME38.M'), FM=ev('HOME38.FM'); const nama=new Map(); for(const k in HM) nama.set(HM[k],'H_'+k); for(const k in FM) nama.set(FM[k],'F_'+k);
nama.set(ev('HOME38.tvMat2'),'F_tv2');
const daftar=[], bin=[]; let o=0; const put=(a)=>{const f=a instanceof Uint32Array?a:new Float32Array(a); bin.push(new Uint8Array(f.buffer.slice(f.byteOffset,f.byteOffset+f.byteLength))); const p=o; o+=f.byteLength; return p;};
const rumah=[];
for(const H of ev('HOME38.list')){
  const inv=H.G.matrix.clone().invert(); const peran=new Map();
  ev('HOME38.doors').forEach((D,i)=>{ if(D.H===H) peran.set(D.D,'pintu'+i); }); (H.liftDoor||[]).forEach((D,i)=>peran.set(D,'lift'+i)); if(H.car) peran.set(H.car,'kabin'); if(H.gdoor) peran.set(H.gdoor,'garasi');
  (H.curtains||[]).forEach((c,i)=>peran.set(c.G,'tirai'+i)); if(H.food)peran.set(H.food,'makanan'); if(H.pan)peran.set(H.pan,'panci'); if(H.fridge) peran.set(H.fridge.G||H.fridge,'kulkas');
  const simpul={};
  H.G.updateMatrixWorld(true);
  const jalan=(n,p)=>{ if(peran.has(n)){ p=peran.get(n); const m=inv.clone().multiply(n.matrixWorld); simpul[p]=m.toArray(); }
    if(n.isMesh && !(n.userData&&n.userData.shadowProxy) && n.geometry.attributes.position){ const g=n.geometry; const m=p?new (n.matrixWorld.constructor)().fromArray(simpul[p]).invert().multiply(inv).multiply(n.matrixWorld):inv.clone().multiply(n.matrixWorld);
      const q=g.clone(); q.applyMatrix4(m); const P=q.attributes.position,N=q.attributes.normal,U=q.attributes.uv; const idx=q.index?new Uint32Array(q.index.array):Uint32Array.from({length:P.count},(_, i)=>i);
      const mt=Array.isArray(n.material)?n.material[0]:n.material;
      daftar.push({r:H.id,p:p||'',m:nama.get(mt)||('?'+(mt.name||'')+mt.color?.getHexString?.()+(mt.transparent?'T':'')),n:P.count,i:idx.length,op:put(P.array),on:put(N?N.array:new Float32Array(P.count*3)),ou:put(U?U.array:new Float32Array(P.count*2)),oi:put(idx),vis:n.visible,anak:n.name}); }
    for(const c of n.children) jalan(c,p); };
  jalan(H.G,'');
  rumah.push({id:H.id,s:H.s,za:H.za,lv:H.lv.map(l=>({y:l.y,walls:l.walls})),spots:H.spots,simpul,lot:{hs:H.lot.hs,hz:H.lot.hz},switches:H.switches,fp:H.fp,curtains:(H.curtains||[]).map(c=>({len:c.len,lvi:c.lvi})),liftY:H.liftY,liftDoor:(H.liftDoor||[]).map(d=>d.userData.cd),liftDoorBox:H.liftDoorBox,fridgeAt:H.fridgeAt});
}
const pintu=ev('HOME38.doors').map((D,i)=>({i,r:D.H.id,axis:D.axis,dir:D.dir,w:D.w,lv:D.lv,near:D.near}));
const fc=ev('HOME38.furnCol');
await fetch('/save?name=rumah38.bin',{method:'POST',body:new Blob(bin)});
await fetch('/save?name=rumah38.json',{method:'POST',body:JSON.stringify({daftar,rumah,pintu,furnCol:fc,warna:Object.fromEntries([...nama].map(([m,k])=>[k,m.color?m.color.getHex():null]))})});
return {n:daftar.length,b:o};
