// Ekspor geometri statis, instans, perabot, kolisi, tinggi tanah, dan kanvas lahan. Hasil dibaca olah_peta.py.
const ev=window.__ev, THREE=ev('THREE'), S=ev('scene'), R=1000; window.requestAnimationFrame=()=>0; S.updateMatrixWorld(true);
const save=(n,b)=>fetch('/save?name='+n,{method:'POST',body:b});
const FURN=ev('FURN'), furnM=new Set(Object.values(FURN.kinds).map(k=>k.mesh)); const ext=ev('exteriorGroup');
const bin=[]; let off=0; const put=(arr)=>{ const u=new Uint8Array(arr.buffer,arr.byteOffset,arr.byteLength), o=off; bin.push(u.slice()); off+=u.byteLength; return [o,arr.length]; };
const tex=new Map(); const texId=async(m)=>{ const im=m.image; if(!im) return -1; if(tex.has(m.uuid)) return tex.get(m.uuid).id; const id=tex.size; let c=im;
  if(!(im instanceof HTMLCanvasElement)) { c=document.createElement('canvas'); c.width=im.width; c.height=im.height; try{ c.getContext('2d').drawImage(im,0,0);}catch(e){ return -1; } }
  tex.set(m.uuid,{id,w:c.width,h:c.height,rep:m.repeat.toArray(),off:m.offset.toArray(),wrap:[m.wrapS,m.wrapT],flipY:m.flipY,srgb:m.colorSpace}); await save('tex_'+id+'.png',await (await fetch(c.toDataURL('image/png'))).arrayBuffer()); return id; };
const matInfo=async(m)=>({c:m.color?[m.color.r,m.color.g,m.color.b]:[1,1,1],vc:!!m.vertexColors,o:m.transparent?m.opacity:1,tr:!!m.transparent,side:m.side,lit:!!m.userData.lit,sp:m.userData.spec?[m.userData.spec.r,m.userData.spec.f0,m.userData.spec.metal,+m.userData.spec.glass]:null,map:m.map?await texId(m.map):-1,at:m.alphaTest||0});
const geoInfo=(g)=>{ const a=g.attributes, r={}; const f=(x)=>{ if(x.isInterleavedBufferAttribute||!(x.array instanceof Float32Array)||x.normalized){ const o=new Float32Array(x.count*x.itemSize); for(let i=0;i<x.count;i++) for(let k=0;k<x.itemSize;k++) o[i*x.itemSize+k]=x.getComponent(i,k); return o;} return x.array; };
  for(const k of ['position','normal','uv','color','aPart']) if(a[k]) r[k]=[...put(f(a[k])),a[k].itemSize]; if(g.index) r.index=put(new Uint32Array(g.index.array)); r.groups=g.groups&&g.groups.length?g.groups:null; return r; };
const out={mesh:[],furn:{},skip:[]}; let id=-1; const list=[]; S.traverse(o=>{ if(o.isMesh||o.isPoints||o.isLine||o.isSprite){ id++; if(o.isMesh) list.push([id,o]); } });
const treesG=ev('TREES').group; const v=new THREE.Vector3(), M=new THREE.Matrix4();
for(const [i,o] of list){
  if(furnM.has(o)) continue; let anc=[],bad=false,vis=true; for(let p=o;p;p=p.parent){ if(p===ext) bad=true; vis=vis&&p.visible; if(p!==o&&p!==S&&p.parent) anc.push(p.id); }
  const g=o.geometry, m=Array.isArray(o.material)?o.material[0]:o.material; if(bad||g.isInstancedBufferGeometry||!g.attributes.position) continue;
  const city=i>=52&&i<=57; if(m.type!=='MeshBasicMaterial'&&!city&&!/Standard|Physical|Lambert/.test(m.type)) { out.skip.push([i,m.type]); continue; }
  if(!vis&&!(g.attributes.position.count>0&&anc.length)) continue;
  if(!g.boundingSphere) g.computeBoundingSphere(); if(o.isInstancedMesh){ o.getMatrixAt(0,M); M.premultiply(o.matrixWorld);} else M.copy(o.matrixWorld);
  v.copy(g.boundingSphere.center).applyMatrix4(M); const r=Math.hypot(v.x,v.y), h=R-r, za=v.z+4000;
  const e={i,g:anc.reverse(),vis,mat:await matInfo(m),geo:geoInfo(g),M:M.copy(o.matrixWorld).toArray(),h,za,s:((Math.atan2(v.y,v.x)*R)+2*Math.PI*R)%(2*Math.PI*R),city};
  if(Array.isArray(o.material)) e.mats=await Promise.all(o.material.map(matInfo));
  if(o.isInstancedMesh){ e.n=o.count; e.inst=put(o.instanceMatrix.array.slice(0,o.count*16)); if(o.instanceColor) e.ic=put(o.instanceColor.array.slice(0,o.count*3)); const st=g.attributes.aStyle; if(st) e.st=put(st.array.slice(0,o.count*st.itemSize)); }
  out.mesh.push(e); }
for(const [k,K] of Object.entries(FURN.kinds)) out.furn[k]={n:K.n,range:K.range,mat:await matInfo(K.mesh.material),geo:geoInfo(K.mesh.geometry),inst:put(K.mats.slice(0,K.n*16)),ic:K.cols?put(K.cols.slice(0,K.n*3)):null};
out.tex=[...tex.values()];
const T=ev('TER'); out.ter={n:T.h.length}; await save('ter.f32',T.h.slice().buffer);
const col=ev('COL').items; out.col=col[0]; const cf=[]; for(const c of col) if(Array.isArray(c)) cf.push(c[0],c[1],c[2],c[3]); else { const q=Object.values(c).filter(x=>typeof x==='number'); cf.push(q[0],q[1],q[2],q[3]); } await save('col.f32',new Float32Array(cf).buffer);
for(const [n,x] of [['lahan','landCanvas'],['jalan','roadCanvas']]) await save(n+'.png',await (await fetch(ev(x).toDataURL('image/png'))).arrayBuffer());
{ const f=ev('groundMat').uniforms.uFieldTex.value.image; await save('ladang.png',await (await fetch(f.toDataURL('image/png'))).arrayBuffer()); await save('ter_hh.u16',ev('TER').hh.slice().buffer); }
const tr=ev('TREES').list; const ta=new Float32Array(tr.length*11); tr.forEach((t,i)=>ta.set([t.tpl,t.s,t.za,t.h,t.sc,t.rot,t.forest?1:0,...(t.c||[0,0,0,0])],i*11)); await save('pohon.f32',ta.buffer); out.tpl=ev('TREES').templates.map(t=>[t.kind,t.height,t.halfW,t.crownR,t.trunkR]);
out.sites=ev('SITES').length; out.spots=Object.entries(ev('SPOTS')).map(([k,q])=>({k,name:q.name,s:q.s,za:q.za,hd:q.heading,pt:q.pitch,h:ev('groundH')(q.s,q.za)})); out.dist=ev('DISTRICTS'); 
await save('geo.bin',new Blob(bin)); await save('geo.json',JSON.stringify(out));
return {mesh:out.mesh.length,furn:Object.keys(out.furn).length,tex:out.tex.length,mb:off/1e6,col:cf.length/4,trees:tr.length,ter:T.h.length,skip:out.skip.length,col0:out.col};
