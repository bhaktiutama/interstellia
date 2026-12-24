import re
D='docs/app/inventaris/copper%d.md'
S={ # sebagian: catatan ; B: belum ; L: diganti cara lain
1:{'S':{7:'ambien satu warna rata, belum ikut warna daratan seberang',8:'SSAO dan keterbukaan per model, bukan peta bakar',104:'SMAA, pendar, rona, dan vignette ada; pantulan layar dan noda lensa tidak'},'L':{12:'bayangan memakai peta bayangan Godot dua lapis',92:'dibagi ke menu jeda, Setelan, Langit dan waktu, serta Lab fisika',32:'hanya peta NASA/JPL, tanpa versi prosedural'}},
2:{'S':{8:'kolam lampu trem hanya lampu biasa di dekat trem',84:'bentuk dari peta, belum dimodel ulang di Blender',85:'bentuk dari peta, belum dimodel ulang di Blender',86:'bentuk dari peta dengan fasad baru; dek pandang bisa dinaiki',92:'bangunan dan lapangan ada, belum punya model khusus',93:'bangunan ada, belum punya model khusus',119:'pantulan daratan dan langit ada, deret rumah di seberang jalan belum'},'L':{10:'bayangan pohon jauh ditiru lewat gelap tanah di bawah tajuk'}},
3:{'B':{41:'mata belum maju saat bersandar di pagar dek'},'S':{75:'garis sumbu dianggap satu arah cahaya di sekitar pemain'}},
4:{'L':{8:'tanah satu jala besar dengan tinggi dari shader'}},
5:{'B':{20:'bus berhenti di lajurnya, belum menepi ke kerb',37:'noda lensa belum ada'},'S':{29:'hanya di hutan dan menurut jam',36:'SMAA dan FXAA, tanpa TAA',63:'letak dan bentuk sama, model tangga masih sederhana'},'L':{35:'pantulan stasiun dihitung per bahan',30:'rona otomatis menurut jam dan cuaca, bisa dimatikan'}},
6:{'S':{98:'papan plakat dan Lab fisika ada, papan kolom belum'},'B':{},'L':{}},
7:{'B':{44:'pintu antargerbong belum',45:'kursi putar belum'},'S':{77:'penunggu dan penumpang ada, naik turunnya belum satu per satu'}},
8:{'B':{84:'pilihan wahana di layar awal belum; hanya KS-07S yang bisa diterbangkan',28:'belum dipindah ke depan lobi'},'S':{1:'penumpang ada, naik turunnya belum satu per satu',2:'satu pose duduk dan satu pose berdiri',74:'getar saat tabrakan, belum untuk mendarat dan sandar',69:'bola dan kamera kejar ada, efek lain belum',78:'pantulan dari peta stasiun, bukan probe'}}}
out=['# Cocok fitur Copper: web dan Godot','','Tiap baris di bawah adalah satu baris inventaris (`docs/app/inventaris/copper1.md` sampai `copper8.md`). Isinya diperiksa dari kode Godot dan foto dalam game, bukan dari FPS di PC pemain.','',
'| Tanda | Arti |','|---|---|','| jadi | ada dan mengikuti rumus versi web |','| cara lain | ada, hasilnya sama untuk pemain, caranya berbeda |','| sebagian | ada tetapi kurang dari versi web |','| belum | belum ada |','| khusus web | hanya berlaku di peramban, tidak dipindah |','']
tot={}; badan=[]
for i in range(1,9):
    badan+=[f'## Bagian {i}','','| No | Fitur | Keadaan | Catatan |','|---|---|---|---|']; n=0
    for l in open(D%i):
        c=[x.strip() for x in l.strip().strip('|').split('|')]
        if l.startswith('|') and len(c)>=5 and not c[0].startswith('---') and c[0]!='Fitur' and re.match(r'(\*\*)?(sekarang|nanti|tidak)',c[-2]):
            n+=1; q=S.get(i,{})
            if n in q.get('B',{}): k,nt='belum',q['B'][n]
            elif n in q.get('S',{}): k,nt='sebagian',q['S'][n]
            elif n in q.get('L',{}): k,nt='cara lain',q['L'][n]
            elif c[-2].strip('*').startswith('tidak'): k,nt='khusus web',''
            else: k,nt='jadi',''
            tot[k]=tot.get(k,0)+1; badan.append(f'| {n} | {c[0]} | {k} | {nt} |')
    badan.append('')
out+=['| Keadaan | Jumlah baris |','|---|---|']+[f'| {k} | {tot.get(k,0)} |' for k in ('jadi','cara lain','sebagian','belum','khusus web')]+['']
open('docs/app/cocok-cooper.md','w').write('\n'.join(out+badan)); print(tot)
