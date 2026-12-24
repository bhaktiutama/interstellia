import re
D='docs/app/inventaris/copper%d.md'
S={ # sebagian: catatan ; B: belum ; L: diganti cara lain
1:{'J':{77:'lewat pengaya peramban Godot CEF (docs/app/tv-youtube.md); tanpa pengaya video dibuka di peramban PC',108:'VR lewat OpenXR di PC (docs/app/vr.md); layar sentuh tidak dibuat'},'S':{},'L':{8:'keterbukaan langit dari tinggi gedung (T_Teduh) dan keterbukaan per model, bukan peta bakar',104:'SMAA, pendar, rona, vignette, noda lensa, TAA pilihan; pantulan layar hanya di Ultra, mutu lain dihitung per bahan',12:'bayangan memakai peta bayangan Godot dua lapis',32:'peta awan buatan sendiri (langit/jupiter.py), tanpa peta foto'}},
2:{'S':{},'L':{119:'kaca gedung terdekat memantulkan jalan dan gedung sungguhan di depannya (mutu Tinggi dan Ultra); kaca lain memantulkan daratan dan langit',10:'bayangan pohon jauh ditiru lewat gelap tanah di bawah tajuk'}},
3:{'B':{},'S':{75:'garis sumbu dianggap satu arah cahaya di sekitar pemain'}},
4:{'L':{8:'tanah satu jala besar dengan tinggi dari shader'}},
5:{'J':{41:'video digambar langsung di layar TV, tanpa lubang',42:'TAA, SSR, dan kaca cermin mati di headset'},'B':{},'S':{},'L':{35:'pantulan stasiun dihitung per bahan'}},
6:{'S':{},'B':{},'L':{}},
7:{'B':{},'S':{}},
8:{'J':{44:'',45:'',88:'docs/app/vr.md; mutu bawaan Rendah',89:'ditambah setelan kenyamanan'},'B':{},'S':{}}}
out=['# Cocok fitur Copper: web dan Godot','','Tiap baris di bawah adalah satu baris inventaris (`docs/app/inventaris/copper1.md` sampai `copper8.md`). Isinya diperiksa dari kode Godot dan foto dalam game, bukan dari FPS di PC pemain.','',
'| Tanda | Arti |','|---|---|','| jadi | ada dan mengikuti rumus versi web |','| cara lain | ada, hasilnya sama untuk pemain, caranya berbeda |','| sebagian | ada tetapi kurang dari versi web |','| belum | belum ada |','| khusus web | hanya berlaku di peramban, tidak dipindah |','']
tot={}; badan=[]
for i in range(1,9):
    badan+=[f'## Bagian {i}','','| No | Fitur | Keadaan | Catatan |','|---|---|---|---|']; n=0
    for l in open(D%i):
        c=[x.strip() for x in l.strip().strip('|').split('|')]
        if l.startswith('|') and len(c)>=5 and not c[0].startswith('---') and c[0]!='Fitur' and re.match(r'(\*\*)?(sekarang|nanti|tidak)',c[-2]):
            n+=1; q=S.get(i,{})
            if n in q.get('J',{}): k,nt='jadi',q['J'][n]
            elif n in q.get('B',{}): k,nt='belum',q['B'][n]
            elif n in q.get('S',{}): k,nt='sebagian',q['S'][n]
            elif n in q.get('L',{}): k,nt='cara lain',q['L'][n]
            elif c[-2].strip('*').startswith('tidak'): k,nt='khusus web',''
            else: k,nt='jadi',''
            tot[k]=tot.get(k,0)+1; badan.append(f'| {n} | {c[0]} | {k} | {nt} |')
    badan.append('')
out+=['| Keadaan | Jumlah baris |','|---|---|']+[f'| {k} | {tot.get(k,0)} |' for k in ('jadi','cara lain','sebagian','belum','khusus web')]+['']
open('docs/app/cocok-cooper.md','w').write('\n'.join(out+badan)); print(tot)
