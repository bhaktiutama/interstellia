# pasang hanya jenis yang dibangun ulang: lapis lain di gambar jauh diambil dari berkas game yang ada
import sys, os, shutil
import numpy as np
from PIL import Image
K,H,T=sys.argv[1:4]
JENIS="oak oak_b elm elm_b poplar maple birch birch_b pine pine_b willow bunga aspen beech basswood chestnut ash walnut hickory blacklocust honeylocust fir fir_b hemlock hemlock_b arborvitae redcedar".split()
sv=lambda im,n,q=90: im.save(os.path.join(T,n),quality=q,method=4,exact=True)
if os.path.exists(K+'/T_Kulit_Warna.png'):
    sv(Image.open(K+'/T_Kulit_Warna.png'),'T_Kulit_Warna.webp'); sv(Image.open(K+'/T_Kulit_Rinci.png'),'T_Kulit_Rinci.webp')
A=np.array(Image.open(T+'/T_Jauh_Warna.webp').convert('RGBA')); B=np.array(Image.open(T+'/T_Jauh_Normal.webp').convert('RGBA')); P=1024
for i,j in enumerate(JENIS):
    f=os.path.join(H,j)
    if not os.path.exists(f+'.bin'): continue
    print(j); shutil.copyfile(f+'.bin',os.path.join(T,j+'.bin')); sv(Image.open(f+'_warna.png'),j+'_warna.webp'); sv(Image.open(f+'_rinci.png'),j+'_rinci.webp')
    r,c=divmod(i,4); t=np.s_[r*P:(r+1)*P,c*P:(c+1)*P]; A[t]=np.asarray(Image.open(f+'_jauh_warna.png').convert('RGBA')); B[t]=np.asarray(Image.open(f+'_jauh_normal.png').convert('RGBA'))
sv(Image.fromarray(A),'T_Jauh_Warna.webp',95); sv(Image.fromarray(B),'T_Jauh_Normal.webp',95)
