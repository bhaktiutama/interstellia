# Inventaris Copper Corn Station, bagian 4 (index.html baris 10245 sampai 13720)

Isi bagian: peta tinggi tanah, pipa pompa, mesh tanah, dek jembatan, tekstur daun/kulit/jagung, rumput, gandum, jagung, pohon, daun jatuh, angin, LOD, teleport, lampu lalu lintas, perlintasan trem, bentuk mobil.
Angka bertanda [halaman] dibaca dari halaman web yang sedang jalan (port 8801, WebKitGTK); angka [node] dari menjalankan fungsi sumber (makeTree, carShape) di Node dengan three 0.186.1. Sisanya langsung dari source.

Berkas data hasil ekspor di folder yang sama:
- `copper4_trees.json`: semua 21.910 pohon final (jenis, posisi, tinggi alas, skala, rotasi) + ukuran 42 template.
- `copper4_ter_h.f32`: TER.h mentah, float32 little endian, 1568 x 2001 (baris = za, kolom = s).

## 1. Tabel fitur

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Peta tinggi tanah global | Kisi 1568 x 2001, ds 4,00716 m, dz 4 m; gelombang 0 sampai 3,2 m, bukit gauss, rentang [halaman] -4 sampai 20,27 m | `TER` (10259-10334) | sekarang | Dasar semua objek; salin biner, jangan hitung ulang |
| 23 bukit | gauss h 8 sampai 17,7 m, rs 60-120, rz 70-140 m | `HILLS` (4355-4374, dipakai 10270) | sekarang | Bentuk lahan pertanian dan museum |
| Pijakan rata bangunan luar kota | kotak bangunan + 8 m rata, transisi smoothstep 35 m | langkah 3 (10277-10290) | sekarang | Sudah ada di biner |
| Zona rata (kota, boulevard, Skyway, cincin, danau, baseball, halaman Cooper) | lihat rumus 2.1 | langkah 4 (10296-10317) | sekarang | Sudah ada di biner |
| Alur sungai turun 4 m | tebing miring 7 m, naik ke 0 di akuaduk Skyway (60-120 m dari tengah) | langkah 5 (10319-10334) | sekarang | Perahu lewat di bawah jembatan |
| Tinggi tanah untuk fisika | interpolasi segitiga sel 8 m, 0 di atas dek | `groundH`, `groundH0` (10335-10346) | sekarang | Harus sama dengan mesh dan shader |
| Tekstur tinggi GPU | half float R, nearest, dek = 0 | `heightTex`, `TER.hh` (10347) | sekarang | Rumput, jagung, mobil menempel tanah |
| Kelompok mesh tanah | 8 kolom keliling x 8 pita za, 1.005.088 segitiga, 642 baris [halaman]; baris rata hanya tiap 256 m | (10485-10532) | sekarang | Potongan bisa di-cull |
| Pipa pompa sungai | 2 pipa baja diameter 3,6 m, warna (0,50 0,56 0,52), dari sungai ke rumah pompa utilitas, panjang 4.206 dan 4.305 m, pelana beton tiap 9 m (691), 22 dinding tembus jalan | `PIPE` (10350-10483) | sekarang | Penanda kuat di promenade; model Blender modular |
| Kolider pipa | kotak tiap ruas sekitar 8 m + jari-jari 1,8 m, dilewati di bawah tanah dan air | (10462-10469) | sekarang | Pemain tidak menembus |
| Jembatan sungai (31 dek) | 25 dek arteri + 6 ruas jalan lingkar za 2500; pelat 1,1 m, trotoar 1,5 m x 0,2 m | `BRIDGE_G` (10534-10651) | sekarang | Jalur utama kota ke ladang |
| Pagar, tiang, pilar jembatan | sandaran 0,5 m, pegangan baja h 1,05 m, palang 0,8 m, tiang tiap 2,5 m, pilar 1,1 m tiap 18 m, tidak dalam 6 m as sungai | (10594-10621) | sekarang | Ditingkatkan sebagai modul 5 m |
| Mulut jalan terbuka di dek | tanpa trotoar/pagar bila 3 m di luar tepi ada jalan atau dek lain | `mouth` (10550) | sekarang | Kalau tidak, jalan terhalang pagar |
| Dinding tepi dek sampai air | tinggi min(6, 0,3 - tanah) bila > 1,15 m | `edgeLow` (10589-10601) | sekarang | Air tidak menyatu dengan trotoar |
| Atlas daun 1 (4 sel) | lebar, poplar bulat, jarum pinus, untaian willow; 2048 x 512 | `leafTex` (10656) | nanti | Ganti tekstur daun resolusi tinggi, urutan sel tetap |
| Atlas daun 2 (12 sel) | aspen, beech, basswood, chestnut, ash/hickory, walnut, black locust, honey locust, fir, hemlock, arborvitae, redcedar | `leafTex2` (10713) | nanti | Referensi bentuk daun per jenis untuk Blender |
| 8 tekstur kulit pohon | alur, putih, aspen, halus, jala, sisik, serat, lentisel; ulangan 0,5 m x 1,2 m | `barkTex`, `BARK_TEX` (10797-10874) | sekarang | Ganti set PBR per jenis |
| Tekstur baris jagung | 8 tanaman per 2 m, malai kuning, tongkol | `cornTex` (10875) | sekarang | Panggang ulang dari model jagung Blender |
| Rumput pendek (taman, halaman, tepi jalan) | 3 LOD mesh FluffyGrass, 66/32/16 segitiga per rumpun, jangkauan 8/25/38 m di Tinggi, tinggi sekitar 0,11-0,25 m | `FLUFF.lawn`, `FG_VS(0)` (11253-11375, 11582) | sekarang | Kesan utama saat berjalan |
| Rumput halaman Cooper dan baseball | tinggi x 0,35, lebar x 0,8; kosong di infield, warning track, gundukan | `FG_VS(0)` (11295-11304) | sekarang | Identitas dua lokasi |
| Rumput tinggi bukit (meadow) | tumbuh bila tinggi tanah > 0,8-2,5 m; 15/50 m di Tinggi (18/60 Ultra); tinggi sekitar 0,5-1,1 m | `MEADOW`, `FG_VS(1)` (11179-11251, 11592) | sekarang | Padang bukit luas |
| Rumput merunduk dekat pemain | radius 1,2 m, dorong 0,35 m di ujung | (11347) | sekarang | Murah, terasa hidup |
| Gelombang angin di padang | `meadowGust`: bercak 20-60 m bergeser | (2762, 11211, 11500) | sekarang | Ciri visual padang |
| Bercak rumput kering | vnoise(P/9+3) smoothstep 0,55-0,85 | (11139, 11305) | sekarang | Variasi warna |
| Rumput lama berupa helai | `GRASS` sel 0,3/0,55 m; kini hanya kedelai dan sorgum | `GRASS_VS` (11050-11177), skip rumput+gandum (11693) | sekarang | Tetap perlu untuk kedelai dan sorgum |
| Kedelai | tinggi 0,42-0,56 m, lebar helai x 2,4, hijau | (11118, 11144) | sekarang | 80 petak [halaman] |
| Sorgum | tinggi 1,2-1,5 m, malai merah bata | (11118, 11146) | sekarang | 101 petak |
| Gandum dekat (batang 3D) | 5 batang + 2 daun + bulir + 6 sekam per rumpun, 410 segitiga, sel 0,2 m, sampai 7 m | `wheatGeo`, `WHEAT_NEAR_VS` (11595-11692) | sekarang | 287 petak, permainan bertani |
| Gandum menengah (kartu) | 3 kartu silang 0/60/120 derajat, lebar 0,6 m, sel 0,45 m, 5-34 m | `FLUFF_VS(2)`, `fluffAtlas(1)` (11376-11589) | sekarang | LOD |
| Siklus tanam 4 hari | tumbuh, menguning, masak, tunggul; fase acak per petak | `wheatStage` (10965), `uCropT` (20620) | sekarang | Dasar sistem tanam sampai panen |
| Jagung 3D dekat | 145 segitiga, 10 daun, malai, tongkol; baris 0,76 m, jarak 0,25 m; H 2,0-2,9 m; sampai 12 m | `cornPlantGeo`, `CORN_NEAR_VS` (11697-11798) | sekarang | 280 petak, ikon stasiun |
| Dinding baris jagung | kartu 2,1 m searah baris + kartu silang 0,8 m, 12-90 m | `cornCardGeo`, `CORN_CARD_VS` (11799-11858) | sekarang | LOD tengah |
| Jagung diperluas saat foto lensa panjang | radius sampai 268 m digeser ke arah bidik | `cornCapture` (13131) | tidak | Hanya mode foto web |
| 21.910 pohon, 21 jenis x 2 bentuk | tabel 2.7; tinggi dunia 4,7-35,0 m [halaman] | `TREE_SPECIES`, `makeTree`, `TREES` (11875-12722) | sekarang | Letak dan jenis harus sama |
| Tajuk padat per bentuk | oval, kubah, vas, payung, kolom, kerucut, juntai | `ENV_R`, `ENV_B`, `envTree` (11942-12138) | sekarang | Panduan siluet Blender |
| Jenis pohon per zona | kota, taman, tani, tepi air, promenade elm, penahan angin per sel 80 m, maks 30 persen per distrik | (12551-12621) | sekarang | Sudah final di JSON |
| Hutan lebat | s 2424,6-2892; za 4260-4940; 5.222 pohon, tinggi 22-35 m, sel 7,2 m, jalan setapak 3,2 m | (12537-12550, 4567) | sekarang | Lokasi jelajah |
| Halaman Cooper | 3 pohon besar + barisan poplar jalan tanah tiap 8-11 m | (12495-12502) | sekarang | Lokasi cerita |
| Pohon di bukit dan pohon soliter | sampai 90 per bukit (80 dan 32 di bukit Cooper), jarak min 7,5 m | (12524-12536) | sekarang | Di JSON |
| Kolisi batang | kotak trunkR x sc + 0,1 m; pohon kota 0,4 x k | (12473; 6985) | sekarang | CollisionShape hanya dekat pemain |
| Pohon melengkung tertiup angin | `treeBend`, puncak bergeser 0,08-0,45 m | `TREE_BEND_GLSL` (12247) | sekarang | Shader vertex murah |
| Goyang daun dan getar aspen | per jenis `flex` | `LEAF_VS` (12266) | sekarang | Idem |
| Cahaya tembus daun | dari bawah tajuk, kekuatan 0,45 | (12309, 12360) | sekarang | Pakai BACKLIGHT Godot |
| Variasi hijau per pohon dan per gugus | tint hash + vnoise | (12316) | sekarang | Hindari pohon kembar |
| Suasana daun Hijau / Campur / Gugur | bawaan Campur; 4.860 pohon berwarna [halaman]; pohon bunga selalu merah muda | `LEAF`, `leafColorFor` (12967-13006) | sekarang | Warna per pohon ditentukan hash |
| Daun jatuh | sampai 3.000 partikel, 48 pohon terdekat, 110-120 m, siklus 45 s, turun 0,8-1,4 m/s | `FALL` (13026-13109) | nanti | GPUParticles3D |
| Angin global | arah dan hembusan acak pelan, dasar 1,4 m/s | `WIND`, `updateWind` (13009) | sekarang | Dipakai semua tanaman dan suara |
| Impostor pohon jauh | > 130/85/50 m, hutan 70 m; 1 gambar samping 256 px | `IMP_VS`, `IMPM` (12373-12721) | sekarang | Wajib, seluruh silinder terlihat |
| Impostor oktahedral | 8 x 8 arah, 1024 px, campur 3 arah, hanya Ultra | `OCT`, `octBake` (12723-12905) | sekarang | Pohon di atas kepala dilihat dari atas; paling cocok untuk silinder |
| Pangkal batang lebih gelap | x 0,6 di bawah 0,3 m ke 1,0 di 1,2 m | (12653) | sekarang | Vertex color Blender |
| Bayangan tajuk dipanggang | 3142 x 4000 px, 2 m per piksel, tepat di bawah pohon | `shadeTex` (12628-12642) | sekarang | Cahaya sunline dari sumbu, bayangan jauh murah |
| Bayangan pohon dekat | material kedalaman ikut angin, template disaring per kotak | `castAlpha`, `treeShadowSet` (11028, 12939) | sekarang | Godot menangani; jangkauan dibatasi |
| Batas tempat tumbuh | tidak di trotoar, jalur taman, dek, halaman beton, rumah, 17 m dari as Skyway | (11087-11108, 11287-11294) | sekarang | Pakai masker yang sama |
| Kualitas vegetasi (tombol K) | Tinggi / Sedang / Rendah | `VEG_Q`, `applyVegQuality` (13113-13188) | sekarang | Menu grafis; GTX 1060 mulai dari Tinggi |
| Gerbang jagung dan gandum | digambar hanya bila petak dalam radius + 20 m | `cornGate`, `wheatGate` (13122, 13148) | sekarang | Hemat GPU |
| Vegetasi sembunyi dari kamera luar | `realGroup.visible = !ext.active`; mati di atas 200 m | `updateReal` (13190) | sekarang | Hemat GPU |
| Zoom lensa menggeser pusat LOD | radius x (k + 1) / 2 | `lodShift` (14894) | nanti | Baru perlu bila ada teropong |
| Teleport cepat | 14 lokasi di rentang ini + 10 ditambah modul lain, tabel 3.8 | `SPOTS`, `teleport` (13225-13268) | sekarang | Titik uji dan perjalanan cepat |
| Motor ikut teleport | posisi, arah, laju 0 | (13266) | nanti | Bila motor sudah ada |
| Lampu lalu lintas | siklus 60 s, hijau 26, kuning 3, semua merah 1; gelombang hijau | `SIG`, `sigQ`, `sigState` (13281-13292) | sekarang | Rumus tertutup, murah |
| Perlintasan trem boulevard | 8 perlintasan (m = 1,2,3,5,6,7,9,10), menutup bila trem < 30 m atau tiba < 10 s | `XING`, `updateCrossings` (13293-13303) | sekarang | Keselamatan di jalan |
| Palang dan bel perlintasan | palang 5 s, sudut 1,45 rad; bel 1.850 Hz tiap 0,55 s, < 150 m | (17416-17430, 16098-16100, di luar rentang) | sekarang | Perilaku terdengar dari `XING.arm/bell` |
| Lampu jalan (aturan letak) | tiap 45 m, 13,5 m dari as arteri, za 150-2600, sisi berseling | `LAMP` (13279, 14486-14506) | sekarang | Letak dari rumus |
| Boulevard | lajur 11,0 dan 14,8 m dari as rel, za 160-7850, lampu 21,5 m | `BLVD` (13280) | sekarang | Tulang punggung kota |
| 7 jenis kendaraan | sedan 34, hatchback 22, SUV 18, van 8, pickup 8, taksi 10 persen; bus terpisah | `CAR_TYPES`, `carPick` (13304-13344) | sekarang | Ukuran acuan model Blender |
| Mobil jauh (kotak) | bodi 1,78 x 0,62 x 4,4 m dibentuk ulang per jenis | `carRemap`, `CAR_EXTRA` (13323-13342) | sekarang | LOD jauh |
| Mobil detail dekat | 1.574-1.792 segitiga per jenis [node], 16 bahan, roda berputar, sirip antena, celah panel | `CAR_SHAPE`, `carShape`, `CARGEO` (13345-13716) | sekarang | Diganti model Blender dengan dimensi sama |
| Radius mobil detail | 150/120/80/40/0 m per preset | `MOBIL.nearR` (13311) | sekarang | LOD |
| Bus kota 12 m | lantai rendah, papan tujuan, 2 pintu kiri; 3 jalur, 8 bus per jalur | (13319, 13436; 8646) | sekarang | Kendaraan umum |
| Taksi | cat #e9b10e, lampu atap 0,48 x 0,21 m menyala malam | `CAR_TAXI` (13322, 13435, 13646) | sekarang | Variasi lalu lintas |
| Pesan layar kemajuan muat | "Peta tinggi tanah...", "Mesh tanah...", "Rumput dan gandum...", "Pohon..." | `bootStep` (10255 dst.) | nanti | Layar muat |
| Parameter URL pembanding lama | ?rumput, pohon, daun, mobil = lama; impgabung, octkopi, lentur = 0 | (11262, 11882, 11926, 13311) | tidak | Alat pengembang web |

## 2. Rumus untuk disalin

### 2.0 Sumbu dan dunia
R = 1000, L = 8000, CIRC = 2 pi R = 6283,185307, ART = CIRC / 26 = 241,660973 (jalan arteri k = 0..25 di s = k ART), SKY_S = 3141,59 (jendela), trem di s = 0.
```
theta = s / R;  r = R - h
posisi = (r cos theta, r sin theta, za - 4000)     # three.js, sama di Godot (tangan kanan)
atas   = (-cos theta, -sin theta, 0)               # lokal +Y, menuju sumbu
tangen = (-sin theta,  cos theta, 0)               # lokal +X, arah +s
sumbu  = (0, 0, 1)                                 # lokal +Z, arah +za
Transform3D(Basis(tangen, atas, sumbu), posisi)    # = surfaceMatrix; determinan +1
modS(s) = s mod CIRC (0..CIRC);  wrapS(d) = beda terpendek (-CIRC/2..CIRC/2)
heading 0 = +za, 90 derajat = +s
```

### 2.1 Peta tinggi TER (indeks k = j * 1568 + i; s = i * 4,007159; za = j * 4)
```
ss(a,b,x): t = clamp((x-a)/(b-a),0,1); t*t*(3-2t)
A(za) = ss(2650,2800,za)*(1-ss(6300,6400,za)) + ss(6900,7000,za)*(1-ss(7760,7850,za))
1) bila A>0: h = 3.2*(0.65*vn(s/150+3.1, za/150+7.7) + 0.35*vn(s/60+11, za/60+5))
2) tiap bukit, kotak 3 sigma: h += H.h * exp(-((wrapS(s-H.s)/rs)^2 + ((za-H.za)/rz)^2))
3) pad = 1; tiap houseList za >= 2550: pad *= ss(0,35, hypot(max(0,|ds|-(w/2+8)), max(0,|dz|-(d/2+8))))
4) f = A * ss(14,50, jarak ke cincin 1000..7000) * pad * ss(25,70,|wrapS(s)|) * ss(50,100,|wrapS(s-SKY_S)|)
   za<2950:  f *= ss(40,120,|za-riverZ(s)|)
   danau:    q = hypot(wrapS(s-L.s)/rs,(za-L.za)/rz);  f *= ss(10,70,(q-1)*min(rs,rz))
   baseball: f *= ss(110,170, hypot(wrapS(s-FIELD.s), za-FIELD.za-50)) bila |za-FIELD.za-50|<180
   (home baseball kini di za 1625, amplitudo 0, jadi baris di atas tidak berefek)
   za>7100:  f *= ss(0,45, hypot(max(0,|wrapS(s-310)|-95), max(0,|za-7307|-68)))
   h = half_float(h*f);  A=0 -> h=0
5) za 2290..2710: sl = (riverZ(s+1)-riverZ(s-1))/2; dd = |za-riverZ(s)|/sqrt(1+sl^2)
   k = (1-ss(19,27,dd)) * ss(60,120,|wrapS(s-SKY_S)|);  h = half(h*(1-k) - 4k);  tekstur GPU: 0 bila di dek + 8 m
riverZ(s) = 2500 + 110 sin(3t+0.7) + 55 sin(7t+2.1), t = s/R;  lebar 40, kedalaman 4, tebing 7
```
Noise CPU (vn). PERHATIAN: perkalian kedua di JS lewat double 53 bit, jadi perkalian integer biasa memberi hasil lain pada 98 persen titik (diuji). GDScript yang benar (diuji sama dengan halaman):
```
func _s32(n:int)->int: n &= 0xffffffff; return n - 0x100000000 if n >= 0x80000000 else n
func h2(i:int,j:int)->float:
    var n := _s32(i*374761393 + j*668265263)
    var a := _s32(n ^ ((n & 0xffffffff) >> 13))
    n = _s32(int(float(a) * 1274126177.0))      # wajib lewat float 64 bit
    return float((n ^ ((n & 0xffffffff) >> 16)) & 0xffffffff) / 4294967296.0
vn(x,y): i=floor, u=f*f*(3-2f), bilinear h2(i,j) h2(i+1,j) h2(i,j+1) h2(i+1,j+1)
```
Uji: vn(1,1)=0.6638511983; vn(-3,7)=0.0310096703; vn(41.2,37.9)=0.2594101089. Rekonstruksi langkah 1 dan 2 cocok dengan TER sampai galat half float di 5 dari 6 puncak bukit yang diuji; titik keenam (4973, 4952) lebih rendah 0,10 m, dugaan karena pijakan bangunan.
Saran: pakai `copper4_ter_h.f32` langsung, karena langkah 3 butuh 17.194 bangunan.

Tinggi untuk fisika (sama di mesh dan shader):
```
x = modS(s)/8.014318; y = clamp(za/8, 0, 1000-1e-6); cx,cy=floor; fx,fy=sisa
i0=(cx%784)*2; i1=((cx+1)%784)*2; j0=cy*2; j1=min(2000,j0+2)
a=h[j0,i0] b=h[j0,i1] c=h[j1,i0] d=h[j1,i1]
fx+fy<=1 ? a+fx(b-a)+fy(c-a) : d+(1-fx)(c-d)+(1-fy)(b-d)
groundH = 0 bila hasil < 0 dan titik di atas dek jembatan
```
Titik uji groundH [halaman]: (640, 7560) = 16,4598; (1981, 6179,3) = 20,2114; (409, 4898) = 17,6403; (1234,5, 3456,7) = 1,1699; (3000, 2500) = 0.

Mesh tanah: ambil sampel genap (8,014 x 8 m), 8 potongan keliling x pita 1.000 m. Baris disimpan hanya bila ada |h|>0 dalam +-3 baris, atau j % 64 = 0. Segitiga (a,c,b),(b,c,d), diagonal b-c wajib sama. Normal = normalize(-cos+gs sin, -sin-gs cos, -gz), gs dan gz beda tengah jarak 1 sampel.

### 2.2 Data tetap medan
Bukit (h, rs, rz meter; no 2-22 dari generator benih 97531):
| No | s | za | h | rs | rz |
|---|---|---|---|---|---|
| 0 | 640.00 | 7560.00 | 16.000 | 85.00 | 120.00 |
| 1 | 150.00 | 7680.00 | 8.000 | 70.00 | 80.00 |
| 2 | 5923.03 | 5119.27 | 10.179 | 105.80 | 70.84 |
| 3 | 2228.65 | 4693.76 | 12.927 | 78.50 | 91.59 |
| 4 | 5536.56 | 5826.71 | 8.167 | 80.47 | 83.87 |
| 5 | 5100.69 | 5996.96 | 8.473 | 71.37 | 130.94 |
| 6 | 2326.74 | 5771.49 | 16.658 | 113.44 | 99.94 |
| 7 | 2960.04 | 5869.00 | 16.997 | 60.74 | 131.05 |
| 8 | 4973.44 | 4952.59 | 9.355 | 116.97 | 77.84 |
| 9 | 2330.79 | 5319.46 | 14.330 | 67.61 | 137.60 |
| 10 | 1980.99 | 6179.29 | 17.693 | 96.83 | 106.88 |
| 11 | 2962.56 | 5107.12 | 8.494 | 103.24 | 113.57 |
| 12 | 408.81 | 4898.04 | 16.310 | 87.82 | 123.75 |
| 13 | 4655.94 | 4090.34 | 16.655 | 111.95 | 120.11 |
| 14 | 990.36 | 3742.76 | 10.375 | 119.95 | 119.92 |
| 15 | 5454.78 | 3659.69 | 17.685 | 103.78 | 131.22 |
| 16 | 5453.77 | 4464.46 | 15.117 | 117.93 | 90.04 |
| 17 | 3481.39 | 4632.07 | 9.530 | 82.71 | 129.96 |
| 18 | 4653.96 | 7689.98 | 15.485 | 84.88 | 74.31 |
| 19 | 2065.25 | 7265.63 | 14.939 | 65.18 | 135.50 |
| 20 | 837.09 | 7092.61 | 9.125 | 85.46 | 127.69 |
| 21 | 5721.12 | 2956.60 | 9.700 | 81.69 | 109.91 |
| 22 | 2693.39 | 2979.98 | 8.562 | 75.01 | 95.45 |

Lain: danau (s, za, rs, rz) = (900, 2950, 90, 60), (1800, 4300, 180, 110), (4100, 5600, 220, 140). Baseball home (4389,90, 1625), sel s 4349,90-4591,56, za 1500-1750. Cooper (300, 7300) 14 x 10 m. Halaman Cooper s 230-390, za 7255-7360. Cincin za 1000..7000 (lebar 16).

### 2.3 Jembatan
Deck dir z: c = k ART (k 0..25 kecuali 13), hw 13,5 (boulevard 21,5), a0 = min(riverZ) - 36, panjang [halaman] 74-90 m. Dir s: za 2500, hw 13,5, (a0, panjang) = (831,183) (1584,650) (2803,144) (3972,184) (4726,650) (5944,145). Permukaan jalan di h = +0,04, lebar 2(hw-1,5).
Bagian per ruas 5 m [lebar, tinggi, dasar h, warna]: pelat 2hw x 1,1 @ -1,1 #8c8f93; trotoar 1,5 x 0,2 @ 0 #a4a6a5; sandaran 0,3 x 0,5 @ 0,2 #989a9a; pegangan 0,07 @ 1,05 dan palang 0,04 @ 0,8 #6a7178; tiang 0,07 x 0,5 @ 0,55; pilar 1,1 x 1,1 (arteri 2, boulevard 3 per baris, v = +-(hw-3)), balok kepala 1,3 x 0,5 @ -1,6 #85888b. Pagar hanya bila tanah di luar tepi < -0,2 m. Kolider pagar 0,4 m.

### 2.4 Pipa pompa
D 3,6; pusat di tanah + 2,25 m; sudut dibulatkan radius 6 m; sampel 3 m; 16 sisi. zT = 6487,5, muka gudang s = 2993,35.
Pipa dorong (akhir di sungai, mulut gelap): (sA, rz+20,6, h 0,35) (sA, rz+23, 1,25) (sA, rz+27) (sA, zT+2,35) (2993,35, zT+2,35), sA = SKY_S - 25,5.
Pipa isap: (sI, rz+19,6, h -3,7) (sI, rz+22,5) (sI, rz+25), lalu tiap 5 m menyusuri riverZ+28,5 sampai sB, (sB, zT-2,35), (2993,35, zT-2,35); sI = SKY_S - 135, sB = SKY_S - 30,2.
Masuk tanah di tiap jalan (lebar jalan + 2 sampel 3 m tiap sisi). Pelana beton 4,0 x 2,25 x 0,9 m tiap 9 m; dinding 5,2 x 4,55 x 1,4 m; dinding mulut 6,5 x 1,1 x 2,2 m; warna #9a9c98.

### 2.5 Pola sebar tanaman (rumput, gandum, jagung)
Kisi mengikuti kamera: MultiMesh dengan daftar sel (i, j) terurut jarak, INSTANCE_CUSTOM.xy = sel; jumlah tampil = sel dalam radius. uCenter = floor(mata / jarak sel).
```
idx = uCenter + sel; h1 = hash2(idx); h2 = hash2(idx+(71,13)); h3 = hash2(idx+(5,97))
P = (idx + (h1,h2)) * jarak            # (s, za) meter
k = ss(in0,in1,d) * (1 - ss(out0,out1,d))   # d = jarak ke mata; buang bila k < 0.02; tepi lewat dither ign
ign(p) = fract(52.9829189 * fract(0.06711056 p.x + 0.00583715 p.y))
hash2(p): uvec2 q = uvec2(ivec2(floor(p)) + 32768); uint n = q.x*1597334677u ^ q.y*3812015801u;
          n = (n ^ (n>>15u))*2246822519u; n ^= n>>13u; return float(n)/4294967295.0   # aritmetika uint32, beda dari vn CPU
vnoise GPU = bilinear smooth dari hash2
buang vertex: POSITION = vec4(0,0,2,1)
```
Syarat rumput: bukan rumah Cooper (s 291-309, za 7291,6-7306), |jarak Skyway| >= 17, bukan dek, bukan kode ladang > 0,2, warna lahan hijau: sb = sqrt(lin); veg = ss(.15,.2,(max-min)/max) * (sb.r <= 1.02 sb.g) * (1 - ss(.04,.1, sb.b - max(sb.r,sb.g))) >= 0,5; bukan trotoar (5 m di luar kerb: 12 m dari as arteri, 20 m boulevard, za 225-2517); jarak jalur taman >= 0,2 m (tinggi naik ss(0,2, 1,1)); bukan jalan tanah ladang (k genap, |ds| < 3,8 m, za > 3200); halaman beton masker <= 0,35. Baseball kosong: q = P - home, fair |th| <= 45 derajat; |q-(18,44,0)| < 29,6; |q| < 4,6; warning track rf-4,9..rf+0,5 dengan rf = 91+16 cos 2th; gundukan |q.x-18,44|<3 dan |q.y|<3.
Kode ladang (kanal B tekstur ladang): gandum 0,627; kedelai 0,690; jagung 0,784; sorgum 0,878 (toleransi 0,03). Kanal G = fase acak petak. Di Godot boleh ganti ID petak.

LOD per kualitas (Tinggi / Sedang / Rendah), radius meter: rumput dekat 11/8/0, jauh 38/24/16; jagung dekat 12/8/0, tengah 90/60/40; pohon mesh 130/85/50; gandum dekat 7/5/0, kartu 34/24/16.
| Lapisan | Mesh | Jarak sel | Pudar masuk, keluar (Tinggi) | Lebar kx, tinggi ky | Instans Tinggi |
|---|---|---|---|---|---|
| Rumput 0 | LOD00 66 tri | 0,28 | awal, 6-8 | 0,34; 0,11 | 2.749 |
| Rumput 1 | LOD01 32 tri | 0,42 | 6-8, 21,25-25 | 0,50; 0,11 | 11.513 |
| Rumput 2 | LOD02 16 tri | 0,62 | 23-25, 32,3-38 | 0,75; 0,073 | 12.209 |
| Bukit dekat | LOD00 | 0,45 | awal, 13-15 | 0,55; 0,50 | 3.705 |
| Bukit tengah | LOD01 | 0,85 | 12-15, 37,5-50 | 0,80; 0,50 | 11.237 |
| Gandum batang | 410 tri | 0,20 | awal, 5-7 | nyata | 4.053 |
| Gandum kartu | 3 kartu x 4 baris | 0,45 | 4,5-6,5, 24,5-34 | lebar 0,6 | 18.433 |
| Jagung 3D | 145 tri | 0,76 x 0,25 | -, 9,5-12 | nyata | 2.667 |
| Jagung kartu | 4 tri | 0,76 x 2,0 | 9,5-12, 78-90 | nyata | 17.483 |
| Kedelai/sorgum dekat | 7 helai, 3 ruas, lebar 0,022, radius 0,13 | 0,30 | awal, 9-11 | - | GRASS.near |
| Kedelai/sorgum jauh | 4 helai, 2 ruas, 0,05, radius 0,22 | 0,55 | 9-11, 27,4-38 | - | GRASS.far |
Radius bukit per preset Ultra..Hemat: dekat 18/15/12/9/7, tengah 60/50/38/26/0.

### 2.6 Rumus tanaman
Rumput FluffyGrass (MIT, wajib kredit Ebenezer). Mesh lokal x,z +-0,8, y 0-0,65 (dari assets/rumput.data.js, base64 pos/nrm/uv/idx):
```
g = (100 - P/kx)/100;  n = noise(g + time*0.001);  tip = 1 - uv.y;  wd = normalize(uWindSlow)
sinW = sin(50*dot(wd,g) + n.g*5.5 + time) * 0.1 * tip * windK * (0.75 + 0.5*windAt(P))   # windK 0.2 rumput, 1 bukit
lift = exp(noise(g*1.5).r) * 0.5 * tip
sx = kx*wk*(0.85+0.35 h1);  sy = ky*hk*(0.85+0.3 h2);  putar h3*2pi
push = dl<1.2 ? dp/dl*(1-dl/1.2)*0.35*tip : 0
pos = tanah + xz*sx + sinW*sx + push + atas*(y+lift)*sy
warna = mix(pangkal, mix(ujung1, ujung2, noise(g*1.5).r), 1-uv.y) * cahaya; buang bila grass.r < 0.1
pendek: pangkal land*(.42,.50,.28)*(.85+.3h2); ujung1 land*(1.50,1.62,1.12), kering x(1.2,1,.65)*0.6; ujung2 land*(.50,.64,.50); hk 1 (halaman .35)
bukit:  pangkal land*(.38,.46,.28)*(.9+.2h2); ujung1 land*(1.45,1.55,1.10), kering x(1.18,1.05,.7)*0.5; ujung2 land*(.52,.64,.50); hk = ss(0.8,2.5,tinggi tanah)
windAt(P) = vnoise(P/14 + (time*.35, time*.12))
meadowGust(P,off): q=(P-off)*.03; ss(.42,.8, .6*vnoise(q)+.4*vnoise(q*2.3+11))
normal = normalize(atas*1.4 + normal mesh diputar)
```
Warna `land` = warna linear peta lahan di titik itu, jadi rumput menyatu dengan tanah.

Gandum: H = mix(0,8, 1,0, h3) * k * tumbuh. Tahap, ph = fract(uCropT + fase petak), uCropT = fract((15 + jam total)/96):
```
tumbuh = ph<.82 ? mix(.3, 1, clamp(ph/.45,0,1)) : .14;  masak = ss(.45,.72,ph);  tunggul = ph>=.82
bulir tampil bila !tunggul dan masak > .15
warna stg = tunggul ? (1.05,.95,.78) : mix((.55,1,.45), (1,1,1), masak);  dasar = land*stg*(.9+.2h2)
batang x(1,.95,.72)*mix(.55,1.05,t); daun x(.85,1,.7)*mix(.5,1,t); bulir x(1.2,.97,.58); sekam x(1.3,1.1,.72)
lengkung = wd*(.08+.34*gust)*clamp(.6+.2|W|,.6,1.2) + wd*.04*sin(dot(wd,P)*1.3 + vnoise(P/7)*5.5 + time*1.6 + h1*2)
geser = lengkung*t^2 (rebah dekat pemain < 0,9 m: 0,6)
```
Model satu rumpun: 5 batang radius sebar 0,12, tinggi 0,88-1,0; batang setengah lebar 0,0035 sampai t 0,82; 2 daun panjang 0,30-0,42, setengah lebar 0,009; bulir 0,10-0,12, 7 cincin radius 0,0075 selang x0,74; 6 sekam 0,05-0,075.

Kedelai: H mix(.42,.56,h3), warna land*(.8,.95,.75). Sorgum: H mix(1.2,1.5,h3), batang mix(land,(.2,.3,.1),.6), malai land*(.95,.62,.45). ao = mix(.28,1.15,t). Goyang: ((.2+.8 windAt)*.45+.08 sin(2.3 time+6.28 h1))*.45*(.7+.22|uWind|), geser (.6,.8)*goyang*t^2*H.

Jagung: baris searah za, antar baris 0,76 m, dalam baris 0,25 m:
```
P = ((i+.5)*.76 + (h1-.5)*.08, (j+.5)*.25 + (h2-.5)*.1)
H = (2.2 + .45 h3) * (.92 + .16 vnoise(P/18));  putar = (h3-.5)*1.2 +- pi/2 (tanda h1>.5)
goyang = ((.3+.7 windAt)*.18 + .03 sin(1.9 time + 6.28 h1)) * (.7+.22|uWind|);  geser (.6,.8)*goyang*t^2 (meter)
gelap bawah = mix(.22, 1, t^.8);  warna x(.88+.24 h2)
kartu: P = ((i+.5)*.76, (j + hash2(i,7))*2); syarat jagung juga di za +-1; H = (2.2+.4h3)*(...)*susut
```
Model (dinormalkan tinggi 1): batang radius 0,0065 ke 0,003 sampai y 0,93, warna (.42,.52,.24); 10 daun berselang y 0,1-0,82, panjang 0,26-0,38, setengah lebar 0,034, naik 0,5-0,8 lalu terkulai 0,9-1,4 (y = y0 + L(naik t - terkulai t^2)), hijau (.24-.30,.42-.50,.14), 2 daun terbawah cokelat (.42,.38,.2); malai 5 helai y 0,92-1,0 (.62,.55,.3); tongkol y 0,5 miring 0,45 rad panjang 0,09 (.3,.36,.15).

### 2.7 Pohon
Jenis (H tinggi rancangan m, cb pangkal tajuk/H, W jari-jari tajuk/H, d kepadatan; jumlah dan tinggi dunia dihitung dari JSON):

| Jenis | tpl | Jumlah | Tinggi dunia min/median/maks m | env s | H | cb | W | d | lob/tier timpa | atlas | kulit | warna kulit lin | r batang | flex | daun [sat, alb, hangat] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| oak | 0,1 | 2640 | 4.7/7.2/28.3 | oval | 9.87 | 0.28 | 0.42 | 3 | fork:3,lr:0.36,asym:0.3,sub:0.6,fy:0.7 | 0 | alur | 0.4, 0.35, 0.29 | 0.34 | 0.8, 0 | 1, 0.9, 0 |
| elm | 2,3 | 3235 | 7.0/11.6/35.0 | vas | 14.75 | 0.32 | 0.36 | 3 |  | 0 | alur | 0.44, 0.4, 0.34 | 0.3 | 1, 0 | 1, 0.95, 0 |
| poplar | 4,5 | 1236 | 13.7/16.1/22.4 | kolom | 19.2 | 0.1 | 0.12 | 4 |  | 1 | alur | 0.52, 0.5, 0.44 | 0.3 | 1.4, 0.6 | 1, 1, 0.02 |
| maple | 6,7 | 2851 | 8.0/11.1/21.5 | oval | 8.39 | 0.25 | 0.46 | 3 | cov:1.25 | 0 | alur | 0.38, 0.34, 0.3 | 0.33 | 1, 0 | 1, 1, 0 |
| birch | 8,9 | 2974 | 8.7/12.8/35.0 | oval | 18.49 | 0.32 | 0.22 | 3 | fork:1,lr:0.45,fy:0.9 | 1 | putih | 0.88, 0.87, 0.83 | 0.2 | 1.2, 0.3 | 1.05, 1.05, 0.03 |
| pine | 10,11 | 2196 | 10.7/25.0/35.0 | payung | 15.39 | 0.55 | 0.3 | 3 | fork:1,lr:0.4,fy:0.45,cov:0.9,asym:0.3,sub:0.3 ; varian1 {s:kerucut,cb:0.15,W:0.3,lob:{wh:9}} | 2 | sisik | 0.36, 0.28, 0.22 | 0.32 | 0.4, 0 | 0.9, 0.9, -0.04 |
| willow | 12,13 | 155 | 6.7/10.4/16.4 | juntai | 11.97 | 0.22 | 0.5 | 3 |  | 3 | alur | 0.42, 0.38, 0.32 | 0.42 | 1.5, 0 | 1, 1.05, 0.04 |
| bunga | 14,15 | 715 | 5.2/7.2/13.8 | kubah | 6.42 | 0.3 | 0.5 | 3 |  | 1 | lentisel | 0.34, 0.28, 0.25 | 0.24 | 1, 0 | 1, 1, 0 |
| aspen | 16,17 | 386 | 8.6/10.4/15.2 | oval | 14 | 0.35 | 0.2 | 3 | fork:1,lr:0.45 | 4 | aspen | 0.78, 0.8, 0.72 | 0.2 | 1.6, 1 | 1.05, 1.05, 0.04 |
| beech | 18,19 | 571 | 7.5/10.5/19.8 | oval | 14 | 0.15 | 0.36 | 3 | lr:0.38,cov:1.25 | 5 | halus | 0.56, 0.56, 0.53 | 0.36 | 0.9, 0 | 1, 0.95, 0 |
| basswood | 20,21 | 1022 | 6.8/9.1/16.2 | oval | 14 | 0.12 | 0.34 | 3 | fork:1,cov:1.2 | 6 | alur | 0.42, 0.38, 0.33 | 0.32 | 1, 0 | 1, 1, 0 |
| chestnut | 22,23 | 134 | 9.9/13.6/16.9 | oval | 12 | 0.25 | 0.48 | 3 |  | 7 | jala | 0.36, 0.31, 0.27 | 0.4 | 0.8, 0 | 1, 0.95, 0 |
| ash | 24,25 | 975 | 6.7/9.4/18.3 | oval | 14 | 0.3 | 0.38 | 3 | cov:0.85 | 8 | jala | 0.5, 0.48, 0.44 | 0.3 | 1.2, 0.15 | 1, 0.95, -0.01 |
| walnut | 26,27 | 190 | 9.1/13.3/16.5 | kubah | 12 | 0.3 | 0.5 | 3 | cov:0.85 | 9 | jala | 0.3, 0.27, 0.24 | 0.36 | 1.2, 0.15 | 1.05, 1.05, 0.04 |
| hickory | 28,29 | 91 | 11.0/15.2/19.3 | oval | 15 | 0.3 | 0.3 | 3 | fork:1 | 8 | jala | 0.48, 0.46, 0.42 | 0.3 | 1.1, 0.15 | 1, 0.92, 0 |
| blacklocust | 30,31 | 88 | 9.2/12.7/16.3 | oval | 13 | 0.4 | 0.36 | 2.6 | asym:0.35,cov:0.8 | 10 | jala | 0.38, 0.33, 0.27 | 0.28 | 1.2, 0.15 | 1.05, 1.05, 0.03 |
| honeylocust | 32,33 | 452 | 6.1/8.1/15.2 | payung | 11 | 0.42 | 0.5 | 2.6 |  | 11 | sisik | 0.33, 0.3, 0.27 | 0.3 | 1.3, 0.2 | 1.1, 1.08, 0.06 |
| fir | 34,35 | 861 | 12.4/24.5/35.0 | kerucut | 16 | 0.05 | 0.24 | 3 | asym:0.06,irr:0.15,wh:10 | 12 | halus | 0.46, 0.44, 0.42 | 0.3 | 0.35, 0 | 0.9, 0.9, -0.05 |
| hemlock | 36,37 | 500 | 12.0/28.0/35.0 | kerucut | 15 | 0.06 | 0.3 | 3 |  droop:0.12 | 13 | sisik | 0.4, 0.33, 0.28 | 0.3 | 0.6, 0 | 0.9, 0.9, -0.04 |
| arborvitae | 38,39 | 185 | 5.9/7.0/10.3 | kolom | 9 | 0.04 | 0.2 | 4.2 | lr:0.6,cov:1 | 14 | serat | 0.45, 0.33, 0.26 | 0.22 | 0.3, 0 | 1, 0.95, 0.02 |
| redcedar | 40,41 | 453 | 7.5/8.8/13.4 | kerucut | 11 | 0.06 | 0.25 | 3 | wh:8,per:5,irr:0.5,asym:0.3,fy:0.7 | 15 | serat | 0.48, 0.32, 0.24 | 0.26 | 0.4, 0 | 0.9, 0.9, -0.02 |

Atlas 0-3 = leafTex (lebar, poplar, jarum, willow); 4-15 = leafTex2.
Template [node], format indeks jenis: tinggi / setengah lebar / jari-jari tajuk m; sekitar 750-1.056 segitiga daun + 510-1.564 kulit (mesh penuh hanya dekat):
0 oak 10.09/5.37/4.59; 1 oak 9.97/4.92/4.27; 2 elm 15.62/6.95/6.23; 3 elm 14.99/6.47/5.82; 4 poplar 19.44/2.80/2.35; 5 poplar 19.60/3.16/2.67; 6 maple 8.58/4.50/4.18; 7 maple 8.63/4.33/3.88; 8 birch 18.58/5.43/4.67; 9 birch 18.96/5.02/4.36; 10 pine 15.65/5.38/4.59; 11 pine 15.25/4.84/5.24; 12 willow 12.40/8.85/6.33; 13 willow 12.27/10.21/7.19; 14 bunga 6.77/4.02/3.61; 15 bunga 6.57/3.93/3.36; 16 aspen 14.21/4.17/3.33; 17 aspen 14.21/3.74/3.11; 18 beech 14.15/5.80/5.21; 19 beech 14.28/7.31/5.93; 20 basswood 14.26/6.46/5.23; 21 basswood 14.30/5.04/4.86; 22 chestnut 12.95/7.13/6.70; 23 chestnut 12.53/7.20/6.25; 24 ash 14.62/5.24/5.37; 25 ash 14.21/7.00/6.12; 26 walnut 12.64/7.74/6.44; 27 walnut 12.20/6.32/5.97; 28 hickory 15.11/6.01/5.12; 29 hickory 14.90/4.72/4.77; 30 blacklocust 13.20/6.86/5.63; 31 blacklocust 13.55/5.84/5.27; 32 honeylocust 11.50/6.65/5.77; 33 honeylocust 11.50/6.97/6.55; 34 fir 16.10/3.98/4.28; 35 fir 16.01/3.85/3.98; 36 hemlock 14.99/5.25/5.30; 37 hemlock 14.91/4.82/4.95; 38 arborvitae 9.20/1.93/1.84; 39 arborvitae 9.12/2.19/2.10; 40 redcedar 11.05/3.38/2.99; 41 redcedar 10.97/3.68/2.78

Amplop tajuk, t 0 pangkal ke 1 puncak, hasil x R (R = W H (0,9..1,1), pangkal y0 = cb H (0,88..1,12)):
```
u(c) = t<c ? (t-c)/c : (t-c)/(1-c)
oval sqrt(1-(2t-1)^2); kubah sqrt(1-u(.38)^2); vas sqrt(1-u(.66)^2); payung sqrt(1-u(.6)^2)*(.55+.45 min(1,2t))
kolom (1-|2t-1|^4)^.25*(1-.3t); kerucut (1-t)^.95*min(1,.35+5t); juntai sqrt(1-u(.32)^2), sisi bawah u x .7
asimetri x (1 + A(.6 sin(2ph+p2) + .4 sin(3ph+p3)))
```
Isi tajuk: mode lob (gumpalan elipsoid di ujung cabang; radius lr R; pipih fy; fork batang cabang; sub peluang gumpalan anak; cov kerapatan; 5-28 gumpalan, sudut emas 2,39996 rad), tier (konifer: wh karangan x per cabang), hang (willow: 9 cabang x 8 untaian). Bawaan: oval lr.4 fy.78 fork2 sub.5 asym.22 cov1.05; kubah .42 .7 3 .5 .25 1.0; vas .42 .75 3 .4 .2 1.0; payung .45 .5 3 .4 .25 .95; kolom .75 1.1 1 0 .15 .9; kerucut wh8 per4 fy.5 asym.1 up.06 irr.25; juntai .42 .7 3 .3 .2 .9 nh9 ns8. Batas kartu 380 (kerucut 440). AO daun = (.42+.58rho)(.58+.42(ny*.5+.5))(.72+.28t)*1.12, simpan di warna vertex.
Batang mulai -0,4 m, dan alas pohon = tanah - 0,3 m, jadi pangkal masuk tanah.

Penempatan (urutan TREES.list): pohon treeList tanpa nearRing 14 m dan tanpa kavling rumah pemain, skala awal: promenade elm 0,8k; kota 0,72k (za < 2450) atau 0,85k; taman dan tepi danau 0,9k; sisanya poplar 0,78k. Lalu Cooper, bukit (0,8-1,25), soliter (0,9-1,3), hutan (tinggi 22-35 m, skala 0,8-2,8; pinus 45, ek 20, elm 20, birch 15 persen, kemudian 40 persen pinus jadi fir/hemlock). Skala jenis sesudahnya: maple x2,0; bunga x1,7; willow x1,15; jenis baru x hRel x tinggi elm / tinggi jenis. Semua sudah termasuk di `sc` JSON.

Angin:
```
hk = clamp(y/14,0,1)^2; ph = dot(posisi pohon, (.13,.07,.11)); a = (.08+.37*gust)*flex.x
bend = (sin(.83t+ph)+.35 sin(1.9t+1.7ph), 0, .6 cos(.71t+1.3ph)) * a*hk          # batang dan daun
daun += (sin(1.7t+p), .6 sin(2.3t+1.3p), cos(1.9t+p))*(.05+.2 gust)*hk2*flex.x;  p = dot(lokal,(1.3,.7,1.1)) + dot(pohon,.1); hk2 = clamp(y/12)*(.7+.5 clamp(|xz|/4))
getar += (sin(11t+3.7p), .5 sin(13t+2.3p), cos(12t+3.1p))*.035*flex.y*(.4+gust)*hk2
```
Warna daun: tint pohon mix((.88,.98,.94),(1.08,1.04,.84),hash) * mix(.82,1.12,vnoise); grade: saturasi x0,5 x sat jenis (minimum 0,85 untuk daun berwarna), albedo x0,9 x alb, R x(1+hangat), B x(1-2 hangat); bagian dalam x mix(1,(.9,.98,1.14), .35(1-ao)); tembus cahaya x(1 + ss(.05,.7,-dot(arah mata, atas))*.45*(1,.95,.72)). Alfa buang 0,5 dekat, 0,3 di 120 m.
Warna musim (sRGB): kuning 232,180,30; jingga 228,112,26; merah 170,38,24; cokelat 150,92,40; kuningHijau 172,190,62; perunggu 178,104,46; pink 242,190,208; api 222,128,166 (linear = pangkat 2,2). Warna baru = target x lum/0,2 hanya di piksel daun.
h = fract(sin(s*7.123 + za*3.917)*91731.37). Bunga: h<.6 pink, lainnya api, selalu. Campur | Gugur (kekuatan):
- maple h<.7 (.85) | semua (.95): <.32 kuning, <.56 jingga, <.7 merah, sisanya jingga
- birch h<.5 kuning (.8) | semua (.95); elm <.1 kuning (.7) | <.4 kuning, <.7 jingga (.85); oak <.05 cokelat (.6) | <.3 jingga, <.6 cokelat (.8)
- poplar - | <.5 kuning (.85); willow - | <.5 kuningHijau (.6)
- jenis baru: h < campur atau gugur, warna cols[floor(h/lim*n)], kekuatan .85k atau k: aspen kuning,jingga .1/.85 k.9; beech jingga,perunggu,cokelat .08/.8 .85; basswood kuning .06/.7 .8; chestnut kuning,cokelat .06/.7 .8; ash kuning,kuningHijau .08/.75 .85; walnut kuning,cokelat .06/.7 .8; hickory kuning .06/.8 .9; blacklocust kuning,kuningHijau .05/.65 .8; honeylocust kuning .08/.8 .9. Konifer selalu hijau.

LOD pohon: mesh penuh bila jarak 3D < 130/85/50 m (hutan 70/60/45/35/25 per preset), selain itu impostor; kisi pencarian 64 m, hitung ulang tiap mata pindah 1,5 m. Impostor oktahedral: 64 arah hemi, bola radius hypot(tinggi/2, halfW)+0,4, pusat tinggi/2, d = octDec(i,j / 7*2-1), d.x=.5(gx+gy), d.z=.5(gx-gy), d.y=1-|x|-|z|.
Bayangan tajuk: radius crownR*sc*1,05; nilai 0-255: d<.6 ? 150-40d/.6 : 110(1-(d-.6)/.4), dijumlah; piksel 2 m.

Angin global per frame:
```
ang += (rand-.5)*dt*.03; gust = clamp(gust+(rand-.5)*dt*.4,0,1); sp = 1.4*(.5+gust); uWind = (cos,sin)*sp, z=gust   # awal ang .6, gust .45
uWindSlow menuju (cos,sin)*1.33, konstanta 10 s;  uGustOff += uWindSlow*dt*1.2;  angin rata-rata daun jatuh 1.4, konstanta 120 s
```
Daun jatuh: jumlah 3000/2200/1500/900/0 per preset; sumber (s, za, .62 tinggi, crownR); siklus 45 s; vf .8-1.4 m/s; zigzag (sin 1.7t, cos 1.3t)*.7; Coriolis s -2 omega vf^2/9,81; ukuran 0,16 x 0,11 m; diam di tanah lalu hilang 4 s terakhir.

### 2.8 Lalu lintas dan lampu
Lajur KIRI (komentar baris 13274 "lajur kanan" sudah usang; rumus posisi menaruh mobil di kiri):
```
arah dir = +-1; along = awal + (dir>0 ? u : L-u)
arteri keliling (s tetap): P = (garis + lat*dir, along);  arteri melingkar (za tetap): P = (along, garis - lat*dir)
lat 3.2 dan 7.0 m; boulevard 11.0 dan 14.8 m
```
Lampu simpang (k, m) = (s = k ART, za = 250 m); axis 0 = mobil searah za, 1 = mobil searah s:
```
p = posmod(t - m*18.5 - k*17.9, 60);  q = axis==1 ? fmod(p+30,60) : p
q<26 hijau; q<29 kuning; selain itu merah
mobil berhenti dengan pusat 18.5 m sebelum pusat simpang (perlintasan trem 25.5 m)
```
Tidak ada simpang berlampu di m = 4 dan 8 (cincin za 1000, 2000). Penyeberang boleh jalan 12 s pertama hijau (`sigQ` < 12). t = clock.sim (jam simulasi).
Perlintasan trem: d = max(0, |za trem - zc| - 9); tutup bila d < 30 atau (mendekat dan tidak di halte dan (d-30)/max(v,2) < 10). Tiang palang 21,5 m dari as.
IDM (baris 14761, 14795, dibaca cepat): a 1,4; b 2,2; s0 2,0; T 1,3; pandang 160 m; batas rem -9; langkah maks 0,05 s; v0 acak 11-16 m/s (boulevard 12-17). Merah direm bila jarak > v^2/14, kuning bila > v^2/7 + 1. [halaman]: 3.479 mobil, 132 lajur, 24 bus. Kepadatan jam: 0,3 + 0,7 ss(5,7) (1-ss(21,23,5)) - 0,25 ss(9,10)(1-ss(15,16)); preset 1/1/0,6/0,35/0,25.

Kendaraan (m): h setengah panjang, bt atas bodi, c0/c1 z kabin, ct atap, af/ar jarak poros, ws skala roda (jari-jari 0,3 ws), wx skala lebar (lebar 1,82 wx):
| Jenis | h | bt | c0 | c1 | ct | af | ar | ws | wx | Peluang | Segitiga | Ukuran luar x, y, z [node] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sedan | 2,2 | 0,93 | -1,4 | 0,9 | 1,45 | 1,35 | 1,35 | 1 | 1 | 0,34 | 1.594 | 1,96 x 1,44 x 4,40 |
| hatchback | 2,0 | 0,93 | -1,78 | 0,55 | 1,48 | 1,25 | 1,3 | 1 | 0,98 | 0,22 | 1.574 | 1,92 x 1,47 x 4,00 |
| suv | 2,3 | 1,08 | -2,05 | 0,8 | 1,8 | 1,45 | 1,45 | 1,18 | 1,05 | 0,18 | 1.650 | 2,04 x 1,80 x 4,60 |
| van | 2,5 | 1,0 | -2,42 | 1,35 | 2,08 | 1,6 | 1,7 | 1,05 | 1,08 | 0,08 | 1.616 | 2,10 x 2,08 x 5,00 |
| pickup | 2,65 | 1,0 | -0,45 | 0,95 | 1,78 | 1,75 | 1,8 | 1,15 | 1,06 | 0,08 | 1.584 | 2,06 x 1,78 x 5,30 |
| taksi | 2,2 | 0,93 | -1,4 | 0,9 | 1,45 | 1,35 | 1,35 | 1 | 1 | 0,10 | 1.594 | 1,96 x 1,60 x 4,40 |
| bus | 6,0 | 1,15 | -5,92 | 5,92 | 2,42 | 3,3 | 2,6 | 1,5 | 1,4 | 0 | 1.792 | 2,74 x 3,10 x 12,0 |
Lokal mobil: +x = kiri pengemudi (sisi trotoar), +y atas, +z depan. Cat: #e8e8e6 #1d1f22 #8c9196 #9a1c1c #1f3a66 #c9c3b5 #2f5a3a #d8a23a #5a6470 #f2f2f0; taksi #e9b10e; bus #c8312a (za 500), #2a5fc4 (za 1250), #2f9a4a (za 1750). Tabel bentuk lengkap ada di Lampiran A.
Lampu jalan: arteri k (tanpa 0 dan 13) s = k ART +- 13,5, za = 150 + 45n (sisi -: + 22,5), dilewati < 16 m dari jalan melingkar dan dekat air; boulevard +-21,5; arteri melingkar za = 250m +- 13,5, s tiap 45 m, tidak 40 m dari Skyway. Kepala lampu (0, 7,77, 1,5) lokal, lengan mengarah ke jalan.

## 3. Data peta

### 3.1 Pohon: cara simpan
Tiga tingkat, jangan tertukar:
1. `treeList` (6902-6985, 7548): 14.926 larik `[s, za, k]`, k = faktor ukuran sekitar 0,65-1,3. Belum ada jenis, tinggi, rotasi. Ditulis oleh tree() memakai generator acak global kota (`rnd`, benih 20260926), jadi urutannya tergantung semua kode sebelumnya. Ini TIDAK cukup untuk port: pohon bukit, hutan, dan halaman Cooper tidak ada di sini.
2. `TREES.list` (12470): 21.910 objek final, inilah peta pohon. Field:
   - `tpl` indeks 0-41 ke `TREES.templates` (jenis = `templates[tpl].kind`, dua bentuk per jenis: indeks genap bentuk 0, ganjil bentuk 1);
   - `s` meter busur 0..CIRC; `za` meter dari cap A;
   - `h` tinggi ALAS pohon di atas silinder R = 1000 = groundH(s, za) - 0,3 (bukan tinggi pohon);
   - `sc` skala seragam; tinggi pohon = `templates[tpl].height * sc`;
   - `rot` radian mengelilingi sumbu atas lokal (sesudah surfaceMatrix);
   - `forest` true untuk hutan lebat (radius LOD lebih kecil); `imp` indeks impostor dalam templatenya; `c` [r,g,b,kekuatan] linear warna musim atau null.
3. `TREES.grid`: Map kunci floor(s/64)*1000 + floor(za/64) ke daftar objek yang sama (99 sel keliling, sel terakhir tidak penuh). `TREES.templates[i]`: kind, barkGeo, leafGeo, height, halfW, crownR, trunkR, mesh bark/leaf/imp.
Sebaran [halaman]: kota 10.690, taman 972, tani 3.790, museum 1.236, hutan 5.222.
Matriks: surfaceMatrix(s/R, za, h) x RotY(rot) x Skala(sc). Godot:
```
var T := Transform3D(Basis(tangen, atas, Vector3(0,0,1)), posisi(s, za, h)) * Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE*sc), Vector3.ZERO)
```
Ambil dari halaman yang sedang jalan. Di situs asli `__station` tersedia di konsol peramban:
```
const T = __station.TREES;
JSON.stringify({ templates: T.templates.map(t=>[t.kind,t.height,t.halfW,t.crownR,t.trunkR]),
  trees: T.list.map(t=>[t.tpl,t.s,t.za,t.h,t.sc,t.rot,t.forest?1:0]) })
```
Di peramban lokal proyek (peramban.py) pakai `const T = window.__ev('TREES')`. Sudah dijalankan; hasilnya `copper4_trees.json`, urutan field trees = [tpl, s, za, h, sc, rot, hutan]. `TREES`, `TER`, `HILLS`, `BRIDGES`, `TRAFFIC`, `SPOTS`, `fieldList`, `houseList` semuanya diekspor di `__station` (26541).
Bila model Blender punya tinggi berbeda: skala Godot = sc * height_web / height_blender (height_web dari templates[tpl][1]).

### 3.2 TER
`TER.h` Float32Array 1568 x 2001 (mesh, alur sungai -4 m), `TER.hh` Uint16 half float (untuk objek, dek = 0). i memutar keliling, j sumbu. Export: `__station.TER.h`.

### 3.3 fieldList (886 petak [halaman])
`{ s0, s1, z0, z1, col, crop, corn, meadow, lake, forest, noFarm, per }`: meter; crop: plow 94, corn 280, soy 80, wheat 287, sorghum 101; meadow 44 (petak di bukit, tanpa crop). Celah 3 m di tiap tepi. s1 bisa lebih dari CIRC, bungkus dengan modS. forest = tertimpa hutan. col = warna lahan: corn #7fa84a #6e9442 #98b852 (dekat Cooper #5b863a #66903e #557f37); soy #a7b86a; wheat #c9b85a #d8c26a #b7a24f; sorghum #c98f45; plow #8b6f4e; meadow #93b062.

### 3.4 houseList (17.194 [halaman])
`[s, za, w, d, h, tipe]`, w searah s, d searah za; dipakai untuk pijakan dan jarak pohon.

### 3.5 Kisi rumput dan jagung
Tidak disimpan di peta. `sortedCells(spS, spZ, maxR)` menghasilkan pasangan (i, j) relatif kamera di atribut `aCell`; posisi mutlak = floor(kamera/jarak) + sel, jadi tanaman tetap di tempat karena hash memakai indeks mutlak.

### 3.6 Atribut instance
Pohon: instanceMatrix, `aLeafC` vec4, `aTpl` (impostor gabungan); mesh daun: `aCn` normal gumpalan, `aAo`, `aFlex` (goyang, getar). Daun jatuh `aSeed`. Mobil (di luar rentang, dibaca cepat): `aLane` = (jenis 0/1, garis, lat, dir), `aMove` = (u awal, v0, awal ruas, panjang ruas), `aSim` = (u, rem, tampil), `aPaint`, `aBody` 0-6. Mesh mobil: `aMat` id bahan, `aUV2`, `aWheel` (x muka ban, y, z pusat, jari-jari).

### 3.7 Jalur lalu lintas (14232-14262, dibaca cepat)
Arteri keliling k 1..25 tanpa 13: awal za 160, panjang 3.030, 4 lajur. Boulevard k 0: za 160-7850, 4 lajur. Arteri melingkar m 1..10 tanpa 4 dan 8: satu keliling penuh, awal s = SKY_S + 30, 4 lajur. Total 24x4 + 4 + 8x4 = 132 lajur. Bus: 4 per arah per jalur.

### 3.8 Lokasi SPOTS (s, za, arah derajat, pitch, tinggi tanah) [halaman]
| Kunci | Nama | s | za | Arah | Pitch | h |
|---|---|---|---|---|---|---|
| cooper | Rumah Cooper | 300 | 7281 | 0 | 3 | 0 |
| hill | Puncak bukit | 640 | 7560 | -127.4 | -4 | 16.46 |
| corn | Tengah ladang jagung | 238.64 | 7374.11 | 0 | 2 | 0 |
| wheat | Ladang gandum dekat bukit | 5872.78 | 4949.04 | 16.4 | 3 | 1.36 |
| skyway | Skyway (jendela ke angkasa) | 3143.59 | 1400 | 0 | -62 | 0 |
| baseball | Lapangan baseball | 4382.9 | 1625 | 90 | 1 | 0 |
| nyc | Pusat New York | 40.7 | 657.39 | 155.1 | 18 | 0 |
| market | Pasar New York | 64.16 | 1053.5 | 90 | 0 | 0 |
| farmmarket | Pasar tani Taman Nil | 50 | 2931.5 | 90 | 0 | 0.87 |
| aqueduct | Akuaduk Skyway dan pipa pompa | 3071.59 | 2347.27 | 63.8 | 4 | 0 |
| pump | Rumah pompa utilitas | 3007.35 | 6494.5 | -100 | 5 | 0 |
| lake | Danau terbesar | 4100 | 5426 | 0 | -3 | 0.74 |
| ring | Jalan cincin struktur (C = motor) | 600 | 5000 | 90 | 2 | 0 |
| capB | Tepi end cap B | 300 | 7800 | 0 | 28 | 0.91 |
| spaceport | Terminal spaceport | 110 | 218 | 180 | 4 | 0 |
| fountain | Air mancur Coriolis | 40.7 | 669.39 | 180 | 8 | 0 |
| forest | Hutan lebat | 2634.5 | 4600 | -34.4 | 6 | 1.14 |
| r37sx0 | Skyway A | 3163.19 | 405 | -90 | 0 | 0 |
| r37sx1 | Skyway Tengah | 3163.19 | 3905 | -90 | 0 | 0 |
| r37sx2 | Skyway B | 3163.19 | 7655 | -90 | 0 | 0 |
| r37lk0 | Cap B Barat | 25 | 7981.2 | 0 | 0 | 0 |
| r37lk1 | Cap B Skyway | 3171.59 | 7981.2 | 0 | 0 | 0 |
| h38apt | Apartemen (rumahmu) | 6072.53 | 525.28 | 0 | 0 | 0 |
| h38tapak | Rumah tapak (rumahmu) | 2095.07 | 374.09 | 0 | 0 | 0 |

## 4. Cakupan baca
- Dibaca penuh berurutan dengan Read: 10245-13724, semua baris tanpa lompatan (rentang tugas 10245-13720).
- Dibaca cepat di luar rentang, hanya untuk nilai yang dirujuk: 1277-1280, 1355-1366, 2717-2830, 4186-4205, 4335-4725, 6895-6990, 7535-7552, 8646-8650, 14195-14262, 14290-14345, 14395-14447, 14484-14512, 14765-14850, 14893-14900, 16138-16160 (sebagian baris terpotong lebar), serta baris tunggal hasil grep.
- Diuji: rumus noise dan bukit, tinggi template pohon, ukuran mobil, ekspor pohon dan TER. Belum diuji: shader di Godot dan FPS di GTX 1060.
- Tidak dinilai: cahaya stasiun (`LIGHT_GLSL`), shader tanah, dan shader mobil dekat (bagian lain).

## Lampiran A. Tabel bentuk mobil (CAR_SHAPE, 13366-13449)
Id bahan: 0 cat, 1 kaca, 2 list, 3 plastik, 4 ban, 5 velg, 6 lampu depan, 7 lampu belakang, 8 plat, 9 lampu taksi, 10 papan bus, 11 putih bus, 12 gelap, 13 krom, 14 spion, 15 sirip.
Arti: wf setengah lebar (x wx); xo muka luar ban; tw lebar ban; yb bawah sisi; bump bawah bumper [depan, belakang]; crown cembung; rc radius sudut denah; ag celah roda; n sisi roda; top profil atas bodi [z, y]; sh garis bahu [z, y]; lampF/lampR [panjang di sisi, ruas]; capF/capR bahan per ruas x kolom; plate tinggi plat; mold list pintu; hz z gagang; mir spion; gh kabin (tum menyempit ke atas, ry atap, zF/zR kaca depan/belakang [bawah, atas], side tiang [z bawah, z atas, kolom]); seams celah panel (door z pintu, hood, trunk, fuel, slide, busDoor). Taksi = sedan tanpa sirip + lampu atap.
```
sedan: {wf:0.912,xo:0.9,tw:0.2,yb:0.3,bump:[0.26,0.3],rmin:0.06,crown:0.02,rc:[0.36,0.3],ag:0.065,n:14,top:[[2.185,0.7],[2.16,0.745],[2.1,0.77],[1.95,0.79],[1,0.93],[-1.5,0.93],[-2,0.93],[-2.12,0.915],[-2.17,0.88],[-2.185,0.84]],sh:[[2.185,0.7],[1.6,0.76],[0.9,0.79],[-1.4,0.82],[-2.185,0.84]],lampF:[0.26,[3]],lampR:[0.17,[3,4]],clad:0,capX:[0.4,0.64],capF:[[3,3,3],[12,0,0],[12,12,0],[12,6,6],[0,0,0],[0,0,0],[0,0,0],[0,0,0]],capR:[[3,3,3],[0,0,0],[0,0,7],[7,7,7],[7,7,7],[0,0,0],[0,0,0],[0,0,0]],plate:[0.43,0.52],bars:[0.55,0.59],barW:0.33,mold:0.47,hz:[0.02,-0.9],mir:{y0:0.03,y1:0.14,x:0.975},fin:true,gh:{tum:0.1,crown:0.02,rup:0.03,rin:0.05,zF:[1,0.24],zR:[-1.5,-0.7],rcF:[0.24,0.12],rcR:[0.24,0.12],bF:[0.08,0.05],bR:[0.06,0.04],side:[[-0.1,-0.16,B],[-0.17,-0.23,S2],[-1.02,-0.46,C]],ry:1.405,rows:[[0.955,[3,0,2,2,2,0,2,0]],[1.33,[1,0,1,3,1,0,1,1]],[0,[1,0,2,2,2,0,2,1]]],roll:0,roof:0},seams:{door:[0.95,-0.135,-1.05],hood:[1.03,0.66],trunk:[-1.56,0.66,0.62],fuel:[-1.38,0.79,-1]}}
hatchback: {wf:0.912,xo:0.9,tw:0.2,yb:0.3,bump:[0.26,0.3],rmin:0.06,crown:0.02,rc:[0.34,0.26],ag:0.065,n:14,top:[[1.985,0.7],[1.96,0.745],[1.9,0.77],[1.75,0.79],[0.62,0.93],[-1.8,0.93],[-1.9,0.925],[-1.95,0.9],[-1.985,0.86]],sh:[[1.985,0.7],[1.4,0.76],[0.6,0.79],[-1.985,0.83]],lampF:[0.24,[3]],lampR:[0.15,[3,4]],clad:0,capX:[0.4,0.64],capF:[[3,3,3],[12,0,0],[12,12,0],[12,6,6],[0,0,0],[0,0,0],[0,0,0],[0,0,0]],capR:[[3,3,3],[0,0,0],[0,0,7],[7,7,7],[7,7,7],[0,0,0],[0,0,0],[0,0,0]],plate:[0.43,0.52],bars:[],barW:0,mold:0.47,hz:[-0.385,-1.05],mir:{y0:0.03,y1:0.14,x:0.975},fin:true,gh:{tum:0.1,crown:0.02,rup:0.03,rin:0.05,zF:[0.62,-0.14],zR:[-1.8,-1.5],rcF:[0.24,0.12],rcR:[0.2,0.12],bF:[0.08,0.05],bR:[0.05,0.04],side:[[-0.5,-0.55,B],[-0.57,-0.62,S2],[-1.25,-1.1,C]],ry:1.435,rows:[[0.955,[3,0,2,2,2,0,2,0]],[1.36,[1,0,1,3,1,0,1,1]],[0,[1,0,2,2,2,0,2,1]]],roll:0,roof:0},seams:{door:[0.88,-0.535,-1.2],hood:[0.65,0.64],trunk:[null,0.58,0.62],fuel:[-1.3,0.79,-1]}}
suv: {wf:0.912,xo:0.9,tw:0.24,yb:0.36,bump:[0.33,0.36],rmin:0.06,crown:0.02,rc:[0.34,0.26],ag:0.077,n:14,top:[[2.285,0.86],[2.25,0.92],[2.15,0.95],[1.95,0.97],[0.95,1.08],[-2.12,1.08],[-2.2,1.07],[-2.285,1.02]],sh:[[2.285,0.86],[1.5,0.93],[0.95,0.95],[-2.285,0.98]],lampF:[0.26,[3]],lampR:[0.15,[3,4]],clad:1,capX:[0.4,0.64],capF:[[3,3,3],[3,3,3],[12,12,0],[12,6,6],[0,0,0],[0,0,0],[0,0,0],[0,0,0]],capR:[[3,3,3],[3,0,0],[0,0,7],[7,7,7],[7,7,7],[0,0,0],[0,0,0],[0,0,0]],plate:[0.54,0.62],bars:[0.69,0.75],barW:0.36,mold:0,hz:[-0.18,-1.07],mir:{y0:0.03,y1:0.15,x:0.975},rails:[0.05,-1.84],fin:true,gh:{tum:0.1,crown:0.015,rup:0.03,rin:0.05,ry:1.75,zF:[0.95,0.2],zR:[-2.12,-1.96],rcF:[0.24,0.12],rcR:[0.18,0.12],bF:[0.08,0.05],bR:[0.05,0.04],side:[[-0.3,-0.36,B],[-0.38,-0.44,S2],[-1.25,-1.18,C],[-1.33,-1.26,Q]],rows:[[1.105,[3,0,2,2,2,0,2,0]],[1.68,[1,0,1,3,1,0,1,1]],[0,[1,0,2,2,2,0,2,1]]],roll:0,roof:0},seams:{door:[1,-0.34,-1.22],hood:[0.98,0.7],trunk:[null,0.62,0.74],fuel:[-1.45,0.92,-1]}}
van: {wf:0.912,xo:0.9,tw:0.21,yb:0.32,bump:[0.28,0.32],rmin:0.06,crown:0.02,rc:[0.3,0.16],ag:0.068,n:14,top:[[2.485,0.8],[2.45,0.86],[2.3,0.92],[1.45,1],[-2.47,1],[-2.485,0.98]],sh:[[2.485,0.8],[1.45,0.88],[-2.485,0.9]],lampF:[0.24,[3]],lampR:[0.1,[2,3,4]],clad:0,capX:[0.4,0.64],capF:[[3,3,3],[3,0,0],[12,0,0],[12,6,6],[0,0,0],[0,0,0],[0,0,0],[0,0,0]],capR:[[3,3,3],[0,0,0],[0,0,7],[0,0,7],[0,0,7],[0,0,0],[0,0,0],[0,0,0]],plate:[0.48,0.58],bars:[],barW:0,mold:0.5,hz:[0.42,0.1],mir:{y0:0.05,y1:0.2,x:0.975},gh:{tum:0.08,crown:0.02,rup:0.04,rin:0.06,zF:[1.45,0.75],zR:[-2.47,-2.42],rcF:[0.28,0.2],rcR:[0.12,0.1],bF:[0.1,0.07],bR:[0.03,0.03],side:[[0.3,0.25,B],[0.22,0.17,S2],[-1.2,-1.2,C],[-1.27,-1.27,Q]],rows:[[1.03,[3,0,2,2,2,0,2,0]],[1.7,[1,0,1,3,1,0,1,1]],[1.73,[1,0,2,2,2,0,2,0]],[0,[1,0,0,0,0,0,0,0]]],roll:0,roof:0},seams:{door:[1.2,0.26],slide:[0.22,-1.2],hood:[1.48,0.72],trunk:[null,0.78,0.66],fuel:[-1.65,0.86,-1]}}
pickup: {wf:0.912,xo:0.9,tw:0.24,yb:0.36,bump:[0.33,0.36],rmin:0.035,crown:0.02,rc:[0.32,0.12],ag:0.075,n:14,top:[[2.635,0.86],[2.6,0.92],[2.45,0.96],[1.05,1],[-2.6,1],[-2.635,0.97]],sh:[[2.635,0.86],[1.05,0.88],[-0.45,0.89],[-0.62,0.965],[-2.635,0.965]],lampF:[0.26,[3]],lampR:[0.1,[2,3,4]],clad:0,capX:[0.4,0.64],capF:[[3,3,3],[12,0,0],[12,12,0],[12,6,6],[0,0,0],[0,0,0],[0,0,0],[0,0,0]],capR:[[3,3,3],[0,0,0],[0,0,7],[0,0,7],[0,0,7],[0,0,0],[0,0,0],[0,0,0]],plate:[0.55,0.62],bars:[0.69,0.74,0.79],barW:0.36,mold:0.52,hz:[-0.05],mir:{y0:0.04,y1:0.18,x:0.975},bed:{z0:-0.59,z1:-2.625,h:0.3,t:0.05},gh:{tum:0.08,crown:0.02,rup:0.03,rin:0.05,zF:[1.05,0.4],zR:[-0.5,-0.42],rcF:[0.24,0.14],rcR:[0.1,0.08],bF:[0.08,0.05],bR:[0.02,0.02],side:[[-0.2,-0.17,C]],rows:[[1.03,[3,0,2,0,0,0,0,0]],[1.7,[1,0,1,0,0,0,0,1]],[0,[1,0,2,0,0,0,0,1]]],roll:0,roof:0},seams:{door:[1.3,-0.22],hood:[1.08,0.74],trunk:[null,0.8,0.7],fuel:[-1.2,0.85,-1]}}
taksi: = sedan, fin false, taxi [0.24,0.2,1.39,1.6,-0.41,-0.19]
bus: {wf:0.912,xo:0.9,tw:0.3,yb:0.3,bump:[0.28,0.3],rmin:0.02,crown:0.005,rc:[0.28,0.24],ag:0.0975,n:16,top:[[5.985,1.11],[5.95,1.15],[-5.95,1.15],[-5.985,1.11]],sh:[[5.985,1.13],[-5.985,1.13]],lampF:[0.2,[1]],lampR:[0.12,[1,2]],clad:1,capX:[0.55,0.8],capF:[[3,3,3],[0,0,6],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0]],capR:[[3,3,3],[0,0,7],[0,0,7],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0]],plate:[0.62,0.62],bars:[],barW:0,mold:0,hz:[],mir:{z:5.5,y0:0.8,y1:1.2,x:0.975},doors:[[4.3,5.4],[-1.5,-0.4]],gh:{tum:0.04,crown:0.02,rup:0.05,rin:0.06,ry:3.1,zF:[5.94,5.84],zR:[-5.94,-5.9],rcF:[0.26,0.22],rcR:[0.24,0.2],bF:[0.06,0.05],bR:[0.04,0.04],side:[[4.1,4.1,B],[4.02,4.02,S2],[1.2,1.2,C],[1.12,1.12,Q]],rows:[[1.19,[3,3,3,3,3,3,3,3]],[2.4,[1,1,1,3,1,3,1,1]],[2.52,[11,11,11,11,11,11,11,11]],[2.9,[10,11,11,11,11,11,11,11]],[0,[11,11,11,11,11,11,11,11]]],roll:11,roof:11},seams:{door:[],busDoor:[[4.3,5.4],[-1.5,-0.4]],hood:null,trunk:[null,0.9,0.4],fuel:null}}
```
