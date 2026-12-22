"""Mengubah hasil ekspor_peta.js menjadi game/godot/data/peta.bin (dibaca scripts/peta.gd).
Pakai: python -I olah_peta.py <folder hasil ekspor> <layout.json dari ekstrak.mjs> <keluaran peta.bin>
Isi berkas: 'IPT1', panjang header (uint32), header JSON, lalu blok-blok DEFLATE."""
import sys, json, zlib, struct, pathlib
import numpy as np
src=pathlib.Path(sys.argv[1]); layout=json.load(open(sys.argv[2])); keluar=pathlib.Path(sys.argv[3])
R=1000.0; C=2*np.pi*R; CS=C/26; CZ=250.0
J=json.load(open(src/'geo.json')); B=(src/'geo.bin').read_bytes()
fl=lambda e:np.frombuffer(B,np.float32,e[1],e[0]); ui=lambda e:np.frombuffer(B,np.uint32,e[1],e[0])
blok={}; data=[]; off=0; H={'blok':blok,'set':[],'dasar':[],'tekstur':[],'gedung':{}}
def tulis(nama,b,**k):
    global off
    b=b.tobytes() if isinstance(b,np.ndarray) else b
    z=zlib.compress(b,9); blok[nama]=dict(o=off,z=len(z),n=len(b),**k); data.append(z); off+=len(z)
def geo(g):
    n=g['position'][1]//3; p=fl(g['position']).reshape(-1,3); nr=fl(g['normal']).reshape(-1,3) if 'normal' in g else None
    ix=ui(g['index']) if 'index' in g else np.arange(n,dtype=np.uint32); ix=ix[:len(ix)//3*3].reshape(-1,3)
    if nr is None:
        p=p[ix].reshape(-1,3); a=p.reshape(-1,3,3); f=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-9); nr=np.repeat(f,3,0); ix=np.arange(len(p),dtype=np.uint32).reshape(-1,3); pisah=True
    else: pisah=False
    amb=lambda k,m:(fl(g[k]).reshape(-1,m) if not pisah else fl(g[k]).reshape(-1,m)[ui(g['index'])] if 'index' in g else fl(g[k]).reshape(-1,m)) if k in g else None
    return p,nr,ix[:,[0,2,1]],amb('color',g['color'][2] if 'color' in g else 3),amb('uv',2),amb('aPart',1)
def srg(x): return np.asarray(x,np.float32)
def sel(P):                                              # sel peta (kolom arteri, baris 250 m) dari posisi dunia
    s=(np.arctan2(P[:,1],P[:,0])*R)%C; return np.clip((s/CS).astype(int),0,25)*40+np.clip(((P[:,2]+4000)/CZ).astype(int)+1,0,39)
def matdunia(M,I):                                       # matriks kolom three.js -> n x 4 x 4
    I=I.reshape(-1,4,4).transpose(0,2,1); return np.array(M,np.float64).reshape(4,4).T@I
def buf12(T): return T[:,:3,:].reshape(-1,12).astype(np.float32)
def sifat(m):
    sp=m['sp']; return (sp[0] if sp else 0.85),(sp[2] if sp else 0.0),(0.0 if m['lit'] else 1.0)
def set_instans(nama,e,T,warna,jarak,custom=None):
    p,nr,ix,vc,uv,part=geo(e['geo']); m=e['mat']; r,mt,em=sifat(m)
    w=np.ones((len(p),4),np.float32); w[:,:3]=srg(m['c']); w[:,3]=em
    if vc is not None: w[:,:3]*=vc[:,:3]
    u=np.zeros((len(p),2),np.float32); u[:,0]=part[:,0] if part is not None else r; u[:,1]=mt
    k=sel(T[:,:3,3]); o=np.argsort(k,kind='stable'); T=T[o]; k=k[o]
    q=np.ones((len(T),4),np.float32)
    if warna is not None: q[:,:3]=warna[o]
    kol=[buf12(T),q]+([custom[o].astype(np.float32)] if custom is not None else [])
    a,mulai,n=np.unique(k,return_index=True,return_counts=True)
    for t,x in (('v',p),('n',nr),('w',w),('u',u)): tulis(f'{nama}.{t}',x.astype(np.float32))
    tulis(f'{nama}.i',ix.astype(np.int32)); tulis(f'{nama}.b',np.hstack(kol))
    d=dict(nama=nama,n=len(T),jarak=jarak,alfa=m['o'] if m['tr'] else 1.0,custom=custom is not None,sel=np.stack([a,mulai,n],1).tolist(),tri=len(ix)); H['set'].append(d); return d
# Diganti aset Blender (game/blender/scripts/distrik_cooper): s0, s1, za0, za1 yang tidak ikut diekspor
GANTI=[(283,316,7283,7309),(262,274,7320,7328),(332,368,7324,7328)]
def diganti(P):
    s=(np.arctan2(P[:,1],P[:,0])*R)%C; z=P[:,2]+4000; m=np.zeros(len(P),bool)
    for a,b,c,d in GANTI: m|=(s>a)&(s<b)&(z>c)&(z<d)
    return m
# --- pohon-pohon mesh di scene ---
GED=['gable','gablez','gambrel','hip','flat','silo']; ember={}; lewat=0
def bucket(kelas,w): return ember.setdefault((kelas,int(w[0]),int(w[1])),dict(v=[],n=[],w=[],u=[],i=[],c=0))
for e in J['mesh']:
    if 'n' in e and e['n']==0: continue
    if e['h']>985 and 3900<e['za']<4100: lewat+=1; continue           # model yang belum ditempatkan (kendaraan dll.)
    i=e['i']; m=e['mat']; T=matdunia(e['M'],fl(e['inst'])) if 'inst' in e else np.array(e['M'],np.float64).reshape(1,4,4).transpose(0,2,1)
    ic=fl(e['ic']).reshape(-1,3) if 'ic' in e else None
    if e['city']:
        ada=~diganti(T[:,:3,3]); T=T[ada]; ic=ic[ada]
        st=fl(e['st']).reshape(-1,2)[ada]; g=np.floor(st[:,0]); d=np.floor(st[:,1])
        H['gedung'][GED[i-52]]=set_instans('gedung_'+GED[i-52],e,T,ic,0,np.stack([g,d,(st[:,0]-g)/0.99,(st[:,1]-d)/0.99],1))['n']; continue
    tri=(e['geo']['index'][1] if 'index' in e['geo'] else e['geo']['position'][1]//3)//3
    if len(T)>1000 or (len(T)>1 and tri*len(T)>30000):
        ada=~diganti(T[:,:3,3]); T=T[ada]; ic=ic[ada] if ic is not None else None
        set_instans('i%d'%i,e,T,ic,{58:0,413:600,414:900,415:0}.get(i,700)); continue
    p,nr,ix,vc,uv,_=geo(e['geo']); r,mt,em=sifat(m); tx=m['map']; tx=tx if tx>=0 and uv is not None else -1
    kelas=('t%d'%tx if tx>=0 else 'kaca' if m['tr'] else 'padat')+('' if not (tx>=0 and m['tr']) else 'x')
    if m['tr'] and m['o']<0.02: continue
    for k in range(len(T)):
        A=T[k]; q=p@A[:3,:3].T+A[:3,3]; N=np.linalg.inv(A[:3,:3]+np.eye(3)*1e-12).T; nn=nr@N.T; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
        w=np.ones((len(p),4),np.float32); w[:,:3]=srg(m['c'])
        if vc is not None: w[:,:3]*=vc[:,:3]
        if ic is not None: w[:,:3]*=ic[k]
        w[:,3]=m['o'] if kelas=='kaca' else em
        if diganti(q.mean(0)[None])[0]: continue
        c=q.mean(0); s=(np.arctan2(c[1],c[0])*R)%C; besar=np.ptp(q,axis=0).max()>1200
        E=bucket(kelas,(-1,-1) if besar else (s//(C/8),(c[2]+4000)//1000))
        u=uv.copy() if tx>=0 else np.tile(np.array([[r,mt]],np.float32),(len(p),1))
        if tx>=0:
            t=J['tex'][tx]; u=u*t['rep']+t['off']; u[:,1]=1-u[:,1] if t['flipY'] else u[:,1]
        jj=ix[:,[0,2,1]] if np.linalg.det(A[:3,:3])<0 else ix
        E['v'].append(q);E['n'].append(nn);E['w'].append(w);E['u'].append(u);E['i'].append(jj+E['c']);E['c']+=len(p)
pakai=set()
for (kelas,a,b),E in ember.items():
    n=f'd_{kelas}_{a}_{b}'
    for t in 'vnwu': tulis(f'{n}.{t}',np.concatenate(E[t]).astype(np.float32))
    ii=np.concatenate(E['i']).astype(np.int32); tulis(f'{n}.i',ii); H['dasar'].append(dict(nama=n,kelas=kelas,tri=len(ii)))
    if kelas[0]=='t': pakai.add(int(kelas[1:].rstrip('x')))
for t in sorted(pakai): tulis(f'tex{t}',(src/f'tex_{t}.png').read_bytes()); H['tekstur'].append(t)
# --- perabot kota ---
nper=0
for k,f in J['furn'].items():
    if f['n']==0: continue
    T=fl(f['inst']).reshape(-1,4,4).transpose(0,2,1).astype(np.float64); nper+=len(T)
    set_instans('p_'+k,f,T,fl(f['ic']).reshape(-1,3) if f['ic'] else None,f['range'])
# --- pohon: transform + warna daun, jenis di custom ---
P=np.frombuffer((src/'pohon.f32').read_bytes(),np.float32).reshape(-1,11); tpl=J['tpl']; jenis=sorted({t[0] for t in tpl})
th=P[:,1]/R; up=np.stack([-np.cos(th),-np.sin(th),0*th],1); ta=np.stack([-np.sin(th),np.cos(th),0*th],1); zz=np.tile([0,0,1.0],(len(P),1))
c,s=np.cos(P[:,5]),np.sin(P[:,5]); tt=np.array([[t[1],t[3],t[4]] for t in tpl])[P[:,0].astype(int)]
X=(ta*c[:,None]-zz*s[:,None]); Z=(ta*s[:,None]+zz*c[:,None]); sc=P[:,4:5]
T=np.zeros((len(P),4,4)); T[:,3,3]=1; T[:,:3,0]=X*sc; T[:,:3,1]=up*sc; T[:,:3,2]=Z*sc; T[:,:3,3]=np.stack([(R-P[:,3])*np.cos(th),(R-P[:,3])*np.sin(th),P[:,2]-4000],1)
k=sel(T[:,:3,3]); o=np.argsort(k,kind='stable'); a,mu,n=np.unique(k[o],return_index=True,return_counts=True)
cu=np.stack([P[:,0],tt[:,0],tt[:,1],P[:,6]],1)
tulis('pohon.b',np.hstack([buf12(T),P[:,7:11],cu])[o].astype(np.float32)); H['pohon']=dict(n=len(P),tpl=tpl,sel=np.stack([a,mu,n],1).tolist())
# --- kolisi: tinggi dari bangunan yang pusatnya sama, selain itu 2,5 m ---
K=np.frombuffer((src/'col.f32').read_bytes(),np.float32).reshape(-1,4); ting={}
for tp in layout['BUILD'].values():
    for b in tp:
        kk=(round(b[0]),round(b[1])); ting[kk]=max(ting.get(kk,0),b[4]+b[5])
hh=np.array([[ting.get((round(float(q[0])),round(float(q[1]))),2.5)] for q in K],np.float32); tulis('kolisi',np.hstack([K,hh])); H['kolisi']=dict(n=len(K),gedung=int((hh!=2.5).sum()))
# --- tanah ---
t=np.frombuffer((src/'ter.f32').read_bytes(),np.float32); H['tanah']=dict(ns=1568,nz=2001); assert len(t)==1568*2001
tulis('tinggi',t.astype(np.float16)); tulis('pijak',(src/'ter_hh.u16').read_bytes())
for g in ('lahan','jalan','ladang'): tulis(g,(src/(g+'.png')).read_bytes())
H['spots']=J['spots']; H['distrik']=J['dist']; H['jumlah']=dict(gedung=sum(H['gedung'].values()),perabot=nper,pohon=len(P),kolisi=len(K),dasar_tri=sum(d['tri'] for d in H['dasar']),lewat=lewat)
hj=json.dumps(H,separators=(',',':')).encode(); keluar.parent.mkdir(parents=True,exist_ok=True)
with open(keluar,'wb') as f:
    f.write(b'IPT1'+struct.pack('<I',len(hj))+hj); [f.write(z) for z in data]
print(H['jumlah'],'berkas',round(keluar.stat().st_size/1e6,1),'MB; set',len(H['set']),'dasar',len(H['dasar']),'header',len(hj))
top=sorted(blok.items(),key=lambda x:-x[1]['z'])[:8]; print([(a,round(b['z']/1e6,2)) for a,b in top])
