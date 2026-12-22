# Inventaris Copper Corn Station, bagian 2 (index.html baris 3299 sampai 6840)

Isi: akhir shader tanah (genangan, cahaya, air), tanah silinder dan Skyway, end cap, lambung luar, lift dan hub nol-g, tata letak kota sampai ladang, generator bangunan, shader fasad. Tidak ada kode suara di rentang ini. Kode memakai benih tetap, jadi tata letak selalu sama.

Verifikasi: baris 4335 sampai 6839 dijalankan ulang di Node dengan tiruan THREE (tanpa mengubah repo). Semua angka jumlah dan koordinat hasil di bawah berasal dari keluaran itu, bukan dari tebakan. Skrip `game/ekspor/ekstrak.mjs`, keluaran `/tmp/copper2/layout.json` (8,6 MB: BUILD, fieldList, cityCells, localRoads, SITES, BRIDGES, COL, dan lain-lain). Ulangi: `node game/ekspor/ekstrak.mjs <index.html> layout.json`.

## 1. Tabel fitur

"sekarang" = perlu untuk duplikat peta yang layak main, "nanti" = tahap berikut, "tidak" = jangan diport (diganti cara Godot).

### 1a. Tanah, air, cahaya di tanah

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Tanah silinder | R 1.000, L 8.000, 512 x 32 segmen, celah jendela 30 m di theta = pi | groundGeo, ground 3469-3480 | sekarang | dasar dunia; mesh berbukit 8 m menggantinya di dekat (TER, bagian lain) |
| Tanah basah saat hujan | gelap 18% + 27% x keras, bobot awan hujan | groundMat 3302-3307 | nanti | ikut sistem cuaca |
| Genangan | derau 3 oktaf 0,22 / 0,9 / 3,7, ambang 0,74 sampai 0,80 | 3308-3311 | nanti | ikut cuaca |
| Pantulan genangan, aspal basah | Fresnel F0 0,02, langit + lampu jalan x 2,2 | 3339-3344 | nanti | pakai SSR Godot + rumus farEnv |
| Riak tetes hujan | cincin di sel 0,5 m, 1,4 siklus/detik | 3345-3351 | nanti | murah, ikut cuaca |
| Kilap kering aspal dan beton | F0 0,04, kasar 0,42 sampai 0,9 | 3331-3338 | sekarang | cukup ROUGHNESS + normal di Godot |
| Kolam lampu jalan di tanah | warna (1; 0,72; 0,42) x 1,5 x malam x lampPoolL | 3321 (fungsi 1597) | sekarang | ribuan lampu tanpa Light3D |
| Kolam lampu trem | (1; 0,9; 0,75) x tramPoolL | 3322 (1633) | sekarang | trem malam |
| Sorot lampu motor | (1; 0,94; 0,84) x headPoolL | 3323 (1647) | nanti | ganti SpotLight3D saat motor ada |
| Bayangan tajuk pohon jauh | tekstur uShadeTex, -(0,7 sunline + 0,35 ambient) | 3324-3327 | nanti | dekat memakai bayangan asli |
| Bayangan awan | -sunline x 0,2 x tutupan | 3328-3329 | nanti | satu tekstur |
| Sungai mengalir | 12 gelombang, 2 fase aliran 5 detik, arus 0,15 sampai 0,75 m/s | 3359-3414 | sekarang | air paling terlihat di peta |
| Danau tenang | gelombang 1,8 m, petak kaca 0,12 | cabang rivK = 0, 3382-3384 | sekarang | shader sama |
| Kedalaman dan warna air | sungai 3,4 m, danau 3,0 m, dasar pasir, keruh di tepi | 3428-3443 | sekarang | bisa diganti tekstur kedalaman |
| Buih tepi | pita waterM 0,50 sampai 1,0, pudar 50 sampai 200 m | 3444-3449 | nanti | hiasan |
| Riak perenang | 0,09 x exp(-0,45 r) cos(5r - 6t), sampai 12 m | uSwimP 3415-3419 | nanti | butuh berenang |
| Pantulan daratan seberang dan kilau sunline | Fresnel 0,02, pangkat 900 dan 40 | 3451-3458, farEnv 1515 | sekarang | ciri dunia silinder, tidak ada langit |

### 1b. Skyway, end cap, lambung luar

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Kaca Skyway | lebar 30 m sepanjang 8 km, alfa 0,06 sampai 0,97 mengikuti kabut | glassMat, glass 3482-3510 | sekarang | jendela ke angkasa |
| Rangka jendela Skyway | 2 rel 1,2 x 0,35 m, 161 balok lintang tiap 50 m, 31 x 0,25 x 0,6 m, #5d6570 | beams 4307-4325 | sekarang | ganti mesh Blender |
| End cap kaca | cakram R 1.000 di z +-4.000 | capGlassGeo 3517 | sekarang | ujung dunia |
| Jari-jari, cincin tepi, hub end cap | 12 jari-jari 955 x 10 x 6 m, 96 segmen cincin, hub r 45 x 40 m | CAP 3514, 3525-3580 | sekarang | terlihat dari mana pun |
| Garis tipis dilebarkan dari jauh | minimal 1,6 piksel, warna ke abu 0,3 | capMat 3545-3569 | tidak | Godot: MSAA/TAA + LOD |
| Batang dermaga dan cincin tengah | r 16 x 700 m di luar cap A; torus r 55 tabung 6 di 45% batang | dock 3581, mid 3995-4000 | nanti | hanya kamera luar |
| Penampang lambung berlapis | tebal 80 m: tanah 5, 3 dek 17,66, perisai 58 sampai 76, kulit 76+ | layerMat 3608-3648 | nanti | terlihat di tepi cap dan lubang Skyway |
| Dinding lubang Skyway | miring 30 m di dalam ke 88 m di luar | walls 3649-3660 | sekarang | terlihat dari dalam lewat kaca |
| Kulit lambung berblok | 5 tipe segmen 500 m, BSP, 3 kelas warna, bevel | hullMatX, HULLX_FS 3663-3836 | nanti | pemandangan luar; bake di Blender |
| Jendela lambung menyala, ventilasi, palka gambar | modul 3,2 m, 70% menyala | 3784-3805 | nanti | detail kulit |
| Lampu navigasi lambung | kisi 40 x 60 m, peluang 0,3%, (0,9; 0,5; 0,3) x 2 | 3814-3819 | nanti | detail kulit |
| Lambung lama | ?lambung=lama | hullMat 3890-3915 | tidak | versi banding |
| Kerah end cap | R 1.080 + 18, menonjol 22 m, panjang 62 m | 3923-3937 | nanti | luar |
| Rel memanjang luar | 24 posisi (minus dekat celah), 9 x 7 m + lintasan 4 x 1,5 m | EXT.list 3951-3957 | nanti | luar |
| Kendaraan perawatan (crawler) | 7 x 5 x 18 m, v 12 sampai 24 m/s bolak-balik, #e0a93a | updateCrawlers 3981-3994 | nanti | gerak hidup di luar |
| Rangka melingkar | tiap 500 m, 96 ruas, tinggi 12 m, lebar 16 m | 3958-3965 | nanti | luar |
| Sirip radiator | 6 posisi, 3 per 500 m, 0,8 x 34 x 120 m, #c9ced4 | 3966-3973 | nanti | luar |
| Zona industri luar | za 6.414 sampai 6.890, 5 jenis: tangki 30%, radiator 20%, rumah pompa 28%, palka 10%, tiang 12% | 4037-4091 | nanti | model Blender per jenis |
| Rak pipa keliling luar | za 6.650, h 15 m, d 3 dan 2 m, penyangga tiap 20 m | 4092-4099 | nanti | luar |
| Modul kecil, palka, tangki, tiang, pod RCS | 7.000 percobaan x kepadatan tipe; 260; 90; 12; 6 per rangka | 4100-4144 | nanti | scatter MultiMesh |
| Lampu kedip merah lambung | menyala 160 ms tiap 1.700 ms | HX.blink 3702 | nanti | satu shader waktu |
| Cahaya luar | Matahari 2,1 + pantulan planet + bintang | EXT_LIGHT 3677-3703 | nanti | DirectionalLight di scene luar |

### 1c. Lift dan hub nol-g

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Menara lift 994 m | theta 0,06 (s 60), za 4, rangka 4,8 x 4,8 m, cincin tiap 10 m | liftTower 4207-4257 | sekarang | ikon dekat spaceport |
| Lampu penanda menara | bola 0,35 m tiap 50 m, 2 per level, #ff3a2a | 4224, 4230 | sekarang | murah |
| Lobi kaca dan papan nama | 12 x 10,5 x 4,2 m, pintu 2 x 2,4 m di +z; "LIFT KE SUMBU · 994 m · 0 g" | 4234-4250 | sekarang | teks dibuat ulang sama |
| Kabin kapsul | 3,1 x 3,1 x 2,6 m, bangku, panel, pegangan, pintu 1,4 x 2,2 m | cabin 4258-4276 | sekarang | bisa dinaiki |
| Gerak lift dan sisa waktu | a 1 m/s2, v maks 20 m/s | LIFT 4179, liftETA 4297 | sekarang | sekitar 70 detik |
| Hub nol-g | sangkar r 25 m, za 2 sampai 60, 7 cincin, 16 batang, 6 kabel kuning di r 12 | HUB 4180, hub 4277-4296 | sekarang | tempat 0 g |
| Lompat, lempar bola, terbang di hub | lompat 3 m/s, tinggi tangan 1,5, dorong 1,2, hambat 0,3 | PHYS 4181 | sekarang | nilai fisika pemain (kode di bagian lain) |

### 1d. Peta: jalan, air, ladang, kawasan

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Kisi arteri | 26 jalan searah sumbu tiap 241,66 m, 10 jalan keliling tiap 250 m (za 250 sampai 2.500) | ART, ART_Z, ROAD 4335-4338, 4660-4669 | sekarang | kerangka kota |
| Boulevard trem | s 0, lebar 40 m, za 150 sampai 7.970 | 4663-4666 | sekarang | poros utama |
| Halte trem | 8 halte bernama, kereta 18 m, 25 m/s, diam 12 s | TRAM 4346-4349 | sekarang | nama dan za harus sama |
| Jalan lokal dan trotoar cat | lebar 10 m + tepi 1,5 m, 268 ruas searah sumbu tercatat | blocksOfCell, localRoads 4599-4616 | sekarang | pembagi blok |
| Gang permukiman | lebar 6 m + tepi 1 m, 430 gang | GANGS 5268-5271 | sekarang | akses rumah |
| Jalan tanah ladang | lebar 6 m, arteri genap | 4667 | sekarang | akses ladang |
| Belokan jalan di danau | busur elips danau + 12 m + setengah lebar, 3 busur | roadZ, ROAD_DETOURS 4633-4659 | sekarang | tanpa ini jalan masuk air |
| Sungai melingkar | lebar 40 m, z = 2500 + 110 sin(3t+0,7) + 55 sin(7t+2,1), dalam 4 m, tebing 7 m | RIVER, riverZ 4343, 4391, 4409 | sekarang | batas kota |
| 3 danau elips | lihat bagian 3 | LAKES 4344 | sekarang | data tetap |
| 31 jembatan | 25 searah sumbu + 6 di jalan za 2.500 | BRIDGES, bridgeAt 4410-4437 | sekarang | dek tinggi 0 di atas sungai -4 |
| Kepadatan kota | 4 pusat gauss, lantai 0,34, turun ke sungai | cityDensity 4440 | sekarang | penentu tinggi dan tipe |
| 20 distrik bernama | 14 kota, 2 taman, 4 pertanian | DISTRICTS, districtAt 4460-4486 | sekarang | HUD, peta, tujuan |
| Peta lahan dan peta jalan | kanvas 2.048 x 2.608 (3,07 m per piksel) | landCanvas, roadCanvas, ROADM 4489-4797 | sekarang | ekspor PNG sekali |
| Petak ladang | 886 petak, 5 tanaman + padang rumput | fieldList 4530-4564 | sekarang | inti gameplay tani |
| Data baris tanam | sudut, fase, jenis di RGB, sampler terdekat | fieldTex 4800-4839 | sekarang | menggerakkan shader dan tanaman 3D |
| Baris pohon penahan angin | 207 ruas (peluang 0,22) | windbreaks 4542 | nanti | pohon |
| Hutan dan jalan setapak | 467 x 680 m, setapak 3,2 m berkelok | FOREST, forestTrail 4565-4572 | nanti | tujuan jelajah |
| 23 bukit | gauss tinggi 8 sampai 17,7 m | HILLS 4355-4375 | sekarang | medan |
| Rumah Cooper, halaman | s 300, za 7.300, 14 x 10 x 3 m; halaman 160 x 105 m | COOPER 4350, 4573 | sekarang | lokasi utama |
| Area realisme | s 60 sampai 760, za 7.030 sampai 7.830 | REAL 4353 | sekarang | rumput dan jagung 3D di sini |
| Lapangan baseball | sel s 4.349,9 sampai 4.591,6, za 1.500 sampai 1.750 | BALLPARK, FIELD 4588-4597, 4768-4779 | nanti | tujuan jelajah |
| Cincin struktur | tiap 1 km, 16 m + tepi 2 m | RINGS_Z 4674-4686 | sekarang | jalan dan penanda jarak |
| Promenade Skyway | pita taman 90 m, setapak 4 m di +-24 m | 4670-4672 | sekarang | taman jendela |
| Jembatan jalan di atas Skyway | 8 lintasan, dek 24 m, pagar kaca 0,8 m, pegangan 1,05 m | SKY_ROADS, SKYX 4687-4738 | sekarang | jalan keliling tidak putus |
| Akuaduk kaca | 34 m, lebar 40 m, air mengalir alfa 0,72 | 4739-4766 | sekarang | pemandangan unik |
| Pelataran dan parkir stasiun Ekspres | 3 stasiun, 38 petak masing-masing, 68 mobil (peluang 0,6) | STA40 4691-4723 | nanti | setelah Skytrain |
| Tabrakan | 17.193 kotak sejajar sumbu, kisi 32 m | COL, addCollider, collide 4841-4870 | sekarang | ganti StaticBody per sel atau kisi sendiri |
| AO titik, gabung mesh, pemusnah, proksi bayangan | kisi 96, 16 sinar, maks 0,4 m | aoBake, G33, mergeByMaterial, enableCull, shadowProxy 4892-5125 | tidak | bake AO di Blender, pemusnahan bawaan Godot |

### 1e. Bangunan

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| 6 bentuk atap instans | pelana x/z, lumbung, perisai, datar, silo | GEO, partsGeo 5139-5207 | sekarang | ganti mesh Blender dengan kotak ukuran sama |
| Rumah deret, tunggal, besar | 5.655 deret, 4.273 tunggal, 1.745 besar (termasuk sayap) | fillHomes 5254-5330 | sekarang | 11.700 rumah |
| Garasi dan gudang kebun | 5,5 x 6 x 3 m; 3 x 3 x 2,4 m; 433 buah | 5301, 5314 | sekarang | gaya 9 |
| Pohon halaman | 4.608 titik | YARD_TREES 5286, 5302, 5315 | sekarang | titik dari JSON |
| Pusat kota: menara di CBD | dalam 380 m dari (0, 480): 60 sampai 150 m x (1 - 0,45 d/380) | 5633-5647 | sekarang | siluet New York |
| Dinding jalan kota | 46 blok, 500 kavling lebar 6 sampai 26 m | ragamWall 5575-5624 | sekarang | jalan terasa kota |
| Menara batu bertingkat | 22 menara, 3 tingkat 100 / 78 / 56% | ragamTower 5562-5574 | sekarang | keragaman |
| Lis atap | lebar +0,9 m, tinggi 0,7 m, 723 buah | ragamCornice 5557 | sekarang | jadikan bagian mesh gedung |
| Gedung menengah dan bata | 8 sampai 22 m, 40% bata bertoko | 5658-5676 | sekarang | |
| 31 menara kaca di atas atap | 45 sampai 85 m, target 31 | KACA 6764-6805 | nanti | padatkan siluet |
| 11 mahkota menara | puncak > 90 m; mundur 45%, penyekat 30%, rangka 25% | MAHKOTA 6806-6839 | nanti | hiasan |
| Menara ikon, dek pandang, antena | 185 m + antena sampai 221 m, dek 175 m lebar 16 m | buildSite 5517-5537, DECK, LANDMARK | sekarang | tujuan utama kota |
| Lampu penanda pesawat | bola 0,6 m di h 221 m | LANDMARK.beacon 5700-5704 | sekarang | |
| Alun-alun New York | blok di (40,7; 657,4) | 5516 | sekarang | tempat air mancur (bagian lain) |
| 14 balai distrik | aula 40 x 26 x 11 m, 6 pilar, kubah di megacity | 5539-5548 | sekarang | penanda distrik |
| 15 pasar, 592 lapak | gedung atap lengkung di 5 megacity + lapak kisi 3,4 x 6 m | buildMarket, marketStalls 5440-5489, 5692 | sekarang | calon tempat jual panen |
| 14 taman distrik, 80 taman dan plaza | parkBlocks | 5492, 5497, 5632 | sekarang | |
| 9 sekolah berlapangan | gedung 46 x 16 x 8 m, lintasan merah 52 x 34 m | 5498-5504 | nanti | |
| 2 rumah sakit | 52 x 22 x 24 m + 2 sayap 16 x 12 x 9 m | 5505-5509 | nanti | |
| 7 masjid, 3 gaya | Utsmani, Maroko, Saudi | mosque 5331-5385 | sekarang | bangunan khas, model Blender |
| 8 gereja | badan 16 x 30 x 11 m, menara 6 x 6 x 26 m | 5681-5685 | sekarang | |
| 25 hanggar spaceport | 60 sampai 110 x 40 sampai 60 x 10 sampai 18 m di za 205 | 5705-5713 | sekarang | 25 tersisa |
| Terminal kaca (hanya tapak di sini) | s 110, za 196, 120 x 64 x 11 m | TERM 5706 | sekarang | bangunannya di bagian lain |
| Kompleks utilitas | 2.888 modul, 1.155 tangki, 165 ruas pipa, cerobong 30 sampai 48 m | UTIL_PLAN 5715-5791 | sekarang | za 6.414 sampai 6.886 |
| Rumah pompa sungai (rute) | gudang (2.979,3; 6.481,9), pipa D 3,6 m, belok za 6.487,5 | PIPE 5793-5818 | nanti | geometri pipa di bagian lain |
| 27 rumah pertanian + lumbung + 2 silo | rumah 12 x 9 x 7,5; lumbung 14 x 20 x 10; silo d 6 x 14 | 5820-5829 | sekarang | |
| Museum Cooper: 5 silo, lumbung | silo d 6,5 x 16 di (334 + 8q; 7.326), lumbung 16 x 12 x 9 di (268; 7.324) | 5831-5833 | sekarang | |

### 1f. Fasad (shader)

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| 15 gaya fasad | tabel gaya di bagian 2 | BUILD_FS 5888-6762 | sekarang | satu material untuk 22.288 instans |
| LOD fasad di shader | fwidth, ax / ay 0,12 sampai 0,35 | 6222-6229 | sekarang | mencegah kedip, salin |
| Bahan dinding (bata, papan, seng, batu, lis) | periode 0,075 / 0,2 / 0,25 / 0,55 m | 6170-6194 | sekarang | bisa dari tekstur PBR |
| Atap: kerikil, genteng, seng | 5 warna atap | 6047-6082 | sekarang | |
| Pintu, garasi, lumbung X putih | ukuran per gaya | 6352-6383 | sekarang | bagus sebagai mesh dekat |
| Balkon apartemen | muka depan, ruangan genap | 6389-6395 | sekarang | |
| Ceruk jendela paralaks | mundur 0,05 sampai 0,3 m, pudar 60 sampai 120 m | 6396-6434 | nanti | geometri asli lebih baik di dekat |
| Pelapukan, plint, ambang, noda, lumut | hanya < 110 m | 6195-6299 | nanti | hiasan dekat |
| Ruangan di balik jendela | interior mapping, dalam 2,5 sampai 12 m | 6560-6653 | nanti | mahal; aktif < 60 m saja di GTX 1060 |
| Papan nama toko 32 kata | atlas 1.024 x 512, sel 512 x 32 | SIGN 5839-5852, 6308-6336 | sekarang | kata harus sama |
| Isi toko 7 kelas dan toko tutup malam | kedalaman 3,5 m, tutup 40% | shopBack, shopFloor 5913-6031, 6661-6700 | nanti | hiasan dekat |
| Jendela menyala bertingkat | peluang lantai^0,4 x blok^0,35 x jendela^0,25 | 6524-6558 | sekarang | kota malam |
| Jendela bergantian menyala | periode 3 sampai 12 menit simulasi, < 300 m | JENDELA 5858, 6537-6546 | nanti | halus |
| Neon toko | 50% papan berhuruf terang | 6334, 6736 | sekarang | |
| Lampu merah atap > 90 m | 30 kedip per menit | 6057-6061 | sekarang | |
| Lampu mahkota menara > 120 m | 30% menara, 12 m teratas | 6731-6735 | sekarang | |
| Lampu sorot dinding (uplight) | batu 45%, bata 20%, gaya 7 70%, kantor 12% | 6743-6753 | nanti | |
| Pantulan ngarai kota dan deret rumah | gedung maya 28 m, rumah maya 21 m di depan | 6442-6495 | nanti | pakai ReflectionProbe dulu |
| SSR kaca dan probe kubus di kamera | < 60 m, < 55 m, paralaks bola 30 m | 6496-6517 | tidak | SSR dan ReflectionProbe Godot |
| Saklar URL (?ragam ?kaca ?gedung ?tekstur ?realisme ?lambung ?parkir ?jendela ?ao) | banding sebelum/sesudah | tersebar | tidak | alat pengembang web |

## 2. Rumus untuk disalin

Semua warna vec3 di shader = linear. Warna heksa = sRGB, three.js mengubahnya ke linear sebelum dikirim (di Godot: `Color.srgb_to_linear()` untuk warna MultiMesh, `source_color` untuk uniform).

### 2.1 Kerangka

```
theta = s/R; CIRC = 2*PI*1000 = 6283.185; ART = CIRC/26 = 241.661; SKY_S = PI*R = 3141.593
posisi(s, za, h) = ((R-h)*cos th, (R-h)*sin th, za-4000)
basis permukaan: X = (-sin, cos, 0) [+s], Y = (-cos, -sin, 0) [atas], Z = (0,0,1) [+za, menjauhi cap A]
basis luar lambung: X = (sin, -cos, 0), Y = (cos, sin, 0) [keluar], Z = (0,0,1)
wrapS(d) = fposmod(d + CIRC/2, CIRC) - CIRC/2      modS(s) = fposmod(s, CIRC)
smoothstep(a,b,x), band(x,a,b,fw) = clamp(min(x-a, b-x)/max(fw,1e-4)+0.5, 0, 1)
lines(x,per,w,fw): d = abs(fract(x/per+0.5)-0.5)*per; (1-smoothstep(w-fw,w+fw,d))*(1-smoothstep(per*0.25,per*0.6,fw))
```

three.js dan Godot sama-sama tangan kanan dengan Y atas, jadi matriks bisa disalin apa adanya. Beda: muka depan Godot searah jarum jam, jadi balik urutan indeks bila membuat ArrayMesh.

### 2.2 Acak

```
utama: sd = 20260926; sd = (sd*1664525 + 1013904223) & 0xFFFFFFFF; rnd = sd/4294967296
semua yang lain (benih sendiri): sd = sd*16807 % 2147483647; r = sd/2147483647
benih: bukit 97531 | fase ladang 4242 | parkir 40404 | ragam 20261006 | utilitas 20260928 | kaca atap 22061 | mahkota 34044 | segmen lambung 70113 | utilitas luar 90421
vnoiseH(i,j): n = int32(i*374761393 + j*668265263); n = int32(double((n ^ (n>>>13)) * 1274126177)); (uint32(n ^ (n>>>16)))/2^32
vnoise = value noise 2D, bobot f*f*(3-2f)
```

Jebakan: di JS hasil kali 1274126177 dibulatkan ke double (53 bit) sebelum dipotong 32 bit. GDScript int 64 bit memberi angka lain; tiru dengan `int(float(a*b)) & 0xFFFFFFFF`. Urutan panggilan rnd() juga harus persis (loop utilitas lama 5718-5722 hanya membuang angka). Lebih aman: impor JSON hasil ekstraksi, jangan port generator.

### 2.3 Cahaya stasiun (stationLight 1824, dipakai tanah dan semua objek)

```
up = (-p.xy/r, 0); d = dot(n, up)
c  = sunCol*sun * max(0.55 + 0.45*d, 0.1) * bayangan
c += amb * (0.7 + 0.3*d) * (1 - 0.75*atap) * langitTerlihat
untuk cap z = -4000 dan +4000: v = (p.xy/r*700, z) - p; dist = |v|
  c += (1, 0.7, 0.36)*capI / (1 + (dist/2200)^2) * max(dot(n, v/dist), 0)
sinar Matahari lewat cap: t = (capZ - p.z)/S.z; lit = 1 - smoothstep(950, 1000, |p.xy + S.xy*t|)
  c += (1, 0.96, 0.9)*0.12*gerhana * lit * max(dot(n, S), 0)
```

Nilai per jam h (updateLighting 10154): `day = ss(5.5,7.5,h)*(1-ss(17.5,19.5,h))`; `golden = min(1, exp(-((h-18.2)/1.1)^2) + 0.6*exp(-((h-6.6)/0.9)^2))`; `sun = (0.04+0.9*day)*(1-0.5*mendung)`; `sunCol = (1, 0.97-0.14*golden, 0.92-0.32*golden)`; `capI = 0.05+0.25*day+1.1*golden*(1-0.35*mendung)`; ambient malam (0,02; 0,025; 0,045), siang luminans 0,197 berona daratan, senja menuju (0,2; 0,14; 0,09) sebesar 0,6 golden; `uNight = 1 - ss(5.8,7.2,h)*(1-ss(17.8,19.4,h))`. Kabut: `f = 1 - exp(-(0.00015*jarak)^2)`, warna sRGB malam (0,05; 0,06; 0,09), siang (0,68; 0,76; 0,86), senja (0,86; 0,66; 0,46) sebesar 0,75 golden. Mulai jam 15.00, 1 menit nyata = 1 jam.

Saran Godot: sumber cahaya adalah garis di sumbu, jadi satu DirectionalLight3D hanya benar di sekitar pemain (sisi seberang akan gelap). Pakai rumus di atas di `.gdshaderinc` (hasil ke EMISSION atau light() kustom) untuk semua material, dan DirectionalLight3D yang selalu mengarah ke bawah pemain hanya sebagai penghasil bayangan dalam sekitar 150 m.

Kolam lampu jalan (lampPoolL 1597), RR = 81, SP = 45 m:

```
searah sumbu (za 110..2640, k arteri = round(s/ART), kecuali k = 13): sisi +1/-1, d = dS - sisi*off (off 13.5, boulevard 21.5), |d| <= 30
  ph = sisi>0 ? 0 : 22.5; zl = 150 + ph + round((za-150-ph)/45)*45
  bila |zl - round(zl/250)*250| >= 16 dan 150 <= zl < 2600: pool += exp(-(d^2 + (za-zl)^2)/81)
keliling (kZ = round(za/250) 1..10 kecuali 4 dan 8): sama dengan d = dZ - sisi*13.5, sl = ph + round((s-ph)/45)*45, jarak arteri >= 16, jarak Skyway >= 40
cincin km 1..7: lampu di za = 1000k + 9, tiap 40 m keliling, pool += 0.8*exp(...)
trem: ds = s - tremS, along = dz*arah - 9, w = 0.9 + 0.12*max(along,0)
  1.3*exp(-ds^2/w^2)*ss(-0.5,2,along)*(1-ss(10,26,along)) + 0.55*exp(-(|ds|-1.9)^2/1.6)*(1-ss(8,10,|dz|))
```

Pada benda (nightLight 1668): `(1,0.72,0.42)*1.5*uNight*pool*(0.45+0.55*max(dot(n,up),0))*(1-ss(6,18,h))`.

### 2.4 Tanah: basah, genangan, urutan cahaya (3302-3353)

P = (s, za) meter; col = warna permukaan (masker aspal, beton, vegetasi, air ada di bagian 1, baris 2911-3298).

```
sat = (maks-min)/maks dari col; hard = 1 - ss(0.12, 0.3, sat)
wetL = uWet * mix(0.3, 1, ss(0.02, 0.12, awan)); col *= 1 - wetL*(0.18 + 0.27*hard)
pn = 0.7*vnoise(P*0.22) + 0.25*vnoise(P*0.9+13) + 0.05*vnoise(P*3.7+7)
puddle = hard * ss(0.74-0.14*wetL, 0.80-0.14*wetL, pn) * ss(0.05, 0.3, wetL); col = mix(col, col*0.3, puddle)
light = stationLight + lampu jalan + trem + motor
light -= (sunCol*sun*0.7 + amb*0.35)*bayanganPohon*(1-dekatPemain); light -= sunCol*sun*0.2*awan; col *= max(light, 0)
kilap kering: om = 1 - dot(V,nD); sm = (1-rough)^2; F = 0.04*(0.4+sm) + 0.96*om^5*sm; col += env*F*0.5*mdK*(1-wetL)
basah: F = 0.02 + 0.98*(1-cosT)^5; refl = env + (1,0.72,0.42)*2.2*uNight*pool
riak hujan: g = P*2; hc = hash(floor g); tt = fract(t*1.4 + hc); rr = |fract(g)-0.5 - acak*0.5|
  ring = ss(0.035, 0, |rr - tt*0.42|)*(1-tt)*hujan
col += refl*(F*(0.9*puddle + 0.12*wetL) + 0.05*puddle + 0.35*ring*puddle)
```

### 2.5 Air (3356-3459)

```
a = s/R; rz = 2500 + 110*sin(3a+0.7) + 55*sin(7a+2.1); rdz = (330*cos(3a+0.7) + 385*cos(7a+2.1))/R
rivK = 1 - ss(22, 32, |za-rz|); rInv = 1/sqrt(1+rdz^2); flowD = (1, rdz)*rInv
across = clamp(|za-rz|*rInv/20, 0, 1); flow = flowD*mix(0.15, 0.75, 1-across^2)*rivK
Pw = P + 9*(vn(P*0.021), vn(P*0.021+7.3)) - 4.5 + 1.6*(vn(P*0.09+3.1), vn(P*0.09+11.7))
wsp = clamp(|angin|/3, 0.3, 1.7); rough = ss(0.25, 0.8, fbm2(P*0.018 - gust*0.06))     fbm2 = 0.62*vn(p)+0.38*vn(2.31p+17)
ampK = mix(mix(0.12,1,rough), mix(0.45,1,rough), rivK)*wsp; regA = (vn(P*0.006+2)-0.5)*mix(1.6,0.5,rivK)
L0 = mix(1.8, 3.2, rivK); A0 = mix(0.012, 0.024, rivK)          (danau, sungai)
2 lapis (danau 1): ph0 = fract(t/5), lapis 2 = +0.5; bobot lapis1 = 1-|1-2ph0|; Pf = Pw - flow*ph*5 + lapis*(13.7, 5.3)
 panjang i=0..5: L = L0*0.68^i, k = 2pi/L, w = sqrt(9.81k), amp = A0*ampK*bobot*(1-ss(0.15L,0.5L,fp))
   an = mix(wAng+(i-2.5)*0.5, fAng+(i-2.5)*0.55+(i%2-0.5)*1.2, rivK)+regA; d = (cos an, sin an)
   grad += amp*d*cos(k*dot(d,Pf) - w*t + 1.7i + 6*vn(P*0.05+i))
 pendek i=0..5: L = 0.9*0.78^i, amp = mix(0.010,0.016,rivK)*ampK*rough*bobot*(...sama)
   an = mix(wAng+(i-2.5)*0.7+0.9i^2, fAng+(i-2.5)*0.8+0.9i^2, rivK)+1.7*regA; fase - w*t + 2.9i
perenang: grad += arah*0.09*kuat*exp(-0.45r)*cos(5r-6t), r < 12
N = normalize(up - tS*grad.x - Z*grad.y); F = 0.02+0.98*(1-dot(N,V))^5
kedalaman: sungai dmR = 3.4*ss(0,0.6,1-across); danau dmL = 3*ss(0,24,-jarakTepi); lain 3
body = mix((0.060,0.150,0.115), (0.012,0.045,0.07), ss(0.15,2.6,dm))*light*2.2
body = mix(body, (0.20,0.17,0.12)*(0.6+0.8*grain(P*5+3))*light*1.6, 0.5*(1-ss(0,1,dm)))
keruh: mix ke (0.12,0.105,0.065)*light*1.7 sebesar 0.35*rivK*ss(0.45,1,across)
pola: body *= mix(1, (0.88,1.14,0.94), ss(0.35,0.8,vn(P*0.035+11))*(1-0.6*ss(0.5,3,dm)))
buih: ss(.50,.78,waterM)*(1-ss(.84,1,waterM))*ss(.32,.72,0.6*vn(P*2.2+(0.09t,0))+0.4*vn(P*6.3-(0,0.06t)))*(0.7+0.3*sin(0.8t+8vn(P*.35)))*(1-ss(50,200,jarak))*0.8, warna (0.68,0.72,0.73)*light
g = dot(normalize(Rf.xy), up.xy); kilau = 6*g^900 + 0.25*g^40
warna = mix(body, env, F) + sunCol*sun*kilau*(0.3+F), lalu mix buih
```

Lingkungan pantul farEnv (1515): sinar dari P dipotong silinder R (ambil warna peta lahan x cahaya seberang) atau end cap (gelap + cincin lampu r 700 lebar 25 + 300 rough), tambah sunline `1.5*(36/w2)*exp(-d2/w2) + 0.12*exp(-d2/(w2+2500))` dengan w = 6 + 400 rough^2 (d2 = jarak kuadrat sinar ke sumbu), lalu kabut. Di Godot cukup sekali per material (tanah, air, kaca).

### 2.6 Kaca Skyway, end cap, lambung

- Kaca: warna = warna kabut, alfa = mix(0.06, 0.97, f), f kabut di atas. Tidak menulis kedalaman, urutan gambar 10.
- CAP: 12 jari-jari di sudut 30 derajat x i, panjang 955, tengah r 522,5, z = +-(4000 + 3,5), warna #2a2e35 x bayangan sisi; cincin 96 segmen di r 1.005, 14 x (keliling/96 + 1) x 10 m; hub r 45 panjang 40 #3a3f47; batang r 16 panjang 700 dari z -4.040 #4a5059.
- Penampang (d = r - 1000): <5 tanah (0,36; 0,29; 0,22); 5 sampai 58 = 3 dek 17,66 m, lantai 2 m (0,30; 0,31; 0,33), sel 9 m, 65% menyala (0,55; 0,50; 0,38) di antara 35% dan 80% tinggi dek, dek ketiga berpipa tiap 3 m; 58 sampai 76 perisai (0,23; 0,24; 0,25), bata 6 x 3 m; >76 kulit (0,10; 0,105; 0,115).
- Dinding lubang: sudut dalam pi +- 15/1000, sudut luar pi +- 44/1080.
- Kulit luar R 1.080, albedo linear: putih (0,70; 0,71; 0,72), abu (0,34; 0,36; 0,385), gelap (0,085; 0,09; 0,10). Tipe segmen 0 sampai 15 (tiap 500 m): `1,0,2,0,1,0,1,0,1,0,1,3,4,4,1,0` (0 polos, 1 padat, 2 pita gelap zl 190 sampai 270, 3 modul 22%, 4 industri). Blok 120 x 80 m (polos) atau 60 x 40 m, dibelah BSP 3 kali (peluang 0,28 atau 0,92, lalu 0 atau 0,62; titik potong 0,3 sampai 0,7; berhenti bila sisi <= 12 m). Derau makro `0.6 vn3(q/1400) + 0.3 vn3(q/520+7) + 0.1 vn3(q/260+13)`: < 0,58 putih, < 0,80 abu, selebihnya gelap. Industri gelap za 6.400 sampai 6.900 dengan tepi berderau +-65 m. Jendela: modul 3,2 m, lebar 22 sampai 66%, tinggi 1,6 m, 70% menyala (1; 0,70; 0,36) x 0,9. Alur 0,12 sampai 0,3 m, bevel 0,9 m.
- Cahaya luar: `alb*(2.1*max(n.S,0) + planet*max(n.P,0) + (0.016,0.018,0.024)) + spek^48`, planet Saturnus (0,09; 0,068; 0,04), Jupiter (0,38; 0,286; 0,168). S = (0, sin 25, cos 25 derajat).

### 2.7 Lift dan hub

Lokal menara: x = +s, y = atas, z = +za, asal di s 60, za 4. Tiang sudut +-2,4 (0,35 m), rel di x +-1,75 z -1,9 (0,2 x 0,25), cincin tiap 10 m (0,2 m), silang 0,12 m di sisi belakang dan samping, sisi depan terbuka, warna #7d858e. Lobi x -6 sampai 6, z -3,5 sampai 7, tinggi 4,2; atap #5b626b, tiang #3b4148, kaca #9fb6c4 alfa 0,22. Papan 5 x 0,95 m di y 4,9, latar #15181c, teks #e8b765. Kabin: lantai 3,1 x 0,15, atap y 2,6, bangku 2,2 x 0,45 di z -1,15 (#26466e), pegangan y 1,0, panel di (1,2; 1,0; 1,19) layar #4fd1a5, lampu #fff1d8. Hub: cincin r 25 tabung 0,35 di za 2, 12, 22, 32, 42, 52, 60; 16 batang 0,4 m; 6 kabel r 0,05 di jari-jari 12 (#e0b020); lampu cincin r 24,2 di za 31 (#cfe6ff); dinding cakram r 3,2 sampai 25 di za 2 (#4c535b).

```
sisa waktu: dAcc = (400-v0^2)/2, dDec = 200; bila dAcc+dDec <= rem: t = (20-v0) + (rem-dAcc-dDec)/20 + 20
selain itu: vp = sqrt(max(v0^2, (2*rem+v0^2)/2)); t = (vp-v0) + vp
```

### 2.8 Kepadatan dan pengisian kota

```
core(cs,cz,rs,rz,w) = w*exp(-((wrapS(s-cs)/rs)^2 + ((za-cz)/rz)^2))
d = max(0.34, core(0,480,850,420,1), core(.42C,1150,650,450,.78), core(.75C,900,700,420,.72), core(.22C,1750,550,380,.6))
d += (vnoise(s/260, za/260)-0.5)*0.22; d *= 1-0.55*clamp((za-1900)/600,0,1); clamp 0..1; 0 bila za < 150 atau > 2600
kelas: > 0.72 pusat, > 0.5 menengah, > 0.26 permukiman, selain itu tepi. Sel dibagi 4, 3, 2, 2 (ballpark 1); potongan digeser +-12%.
homeDensity: jari-jari x 1.6, tanpa lantai 0.34, vnoise(s/260+7.3, ..)*0.12
blok = sel - setengah jalan (arteri 12+3, boulevard 20+3, lokal 5) - 2 m; dilewati bila < 12 m
```

- Pusat: 8% taman plaza. CBD (< 380 m dari (0,480)) atau 40%: podium 70 sampai 90% blok tinggi 7 sampai 10 + menara 45 sampai 65% podium; tinggi U(60,150)(1-0,45 d/380), luar CBD U(22,40)+38 t U(0,5;1). 70% blok diganti dinding jalan. Lainnya 2 sampai 3 gedung berjajar tinggi U(14,30)+25 t.
- Dinding jalan: lebar kavling 6 sampai 10 (55%), 10 sampai 16 (33%), 16 sampai 26 (12%); dalam 10 sampai 16; mundur 3,6 m di arteri; lantai 3 sampai 6 + cbdK x 0 sampai 8 (8% ditambah 5 sampai 10). Gaya 12 50%, 13 18%, 2 16%, 0 10%, 11 6%. Tinggi: g12 = 4,2+(n-1)3,2+1,2; g13 = 5+(n-1)3,6+1,2; g2 = 3,2n+0,6; g0 = 4,4+(n-1)3,4; g11 = 4,6+3,6(min(n,2)-1)+0,6.
- Menara batu: 35% menara >= 45 m; tinggi 45 sampai 60%, lalu 55 sampai 70% sisa.
- Menengah: dua baris, lebar 14 sampai 26, dalam 12 sampai 18, tinggi 8 sampai 22, jeda 2 sampai 6; 40% jadi bata gaya 12.
- Permukiman: 3% ibadah (gereja, masjid bergantian), selain itu fillHomes menurut homeDensity: > 0,47 deret (4 sampai 6 unit 7 sampai 9 m, dalam 10 sampai 12, tinggi 7,5 sampai 11, 70% pelana); > 0,33 kavling 16 sampai 20; > 0,21 kavling 20 sampai 26 (10% kosong); > 0,07 besar 26 sampai 34 (20% kosong); sisanya 36 sampai 50 (35% kosong). Rumah tunggal 9 sampai 13 x 8 sampai 11, tinggi 5 sampai 6,5 (2 lantai 7,5 sampai 9, 45%), mundur 4 sampai 6.

### 2.9 Fasad: parameter per gaya

u = koordinat mendatar dari tengah muka (m), y = tinggi dari dasar instans, W lebar muka, H tinggi, fz = muka +-z. seed = fract(sin(dot(floor(asal*4), (12.9898, 78.233, 37.719)))*43758.5453). hash1(p) = fract(sin(dot(p,(127.1,311.7)))*43758.5453).

| Gaya | Isi | lantai fh | bay | jendela x0-x1, y0-y1 | dasar toko | bahan | peluang nyala |
|---|---|---|---|---|---|---|---|
| 0 | kantor, plester | 3,2+0,8k2 | 2,4/3/4,2/6 | 0,2-0,8, 0,3-0,82 (50%); 0,1-0,9 (25%); pita (25%) | 4,4 bila H>12 | 0 plester | 0,4 |
| 1 | menara kaca | 3,6+0,8k2 | 1,2/1,5/1,8/2,4/3/4,5 | penuh, pita, lubang, sirip (25% masing-masing) | 0 | 5 kaca | 0,35 |
| 2 | apartemen balkon | 3,0+0,5k2 | 3/3,4/4,2/5 | 0,2-0,8, 0,28-0,86; lebar; pita | 3,6 | 0 | 0,5 |
| 3 | rumah | 2,9 | 3,4 | 0,3-0,7, 0,32-0,8 | 0 | 1 papan 0,2 | 0,45 |
| 4, 10 | gudang, hanggar | H | 6 | pita H-2,6 sampai H-1, 0,08-0,92 | 0 | 2 seng | 0,2 |
| 5 | lumbung | H | W | tanpa | 0 | 3 papan tegak 0,3 | 0 |
| 6 | silo | | | tanpa, cincin tiap 0,8 m | 0 | 2 | 0 |
| 7 | gereja, masjid, balai | H | 4 | 0,36-0,64, 0,22-0,85 | 0 | 0 | 0,7 |
| 8 | sekolah, pasar | 3,8 | 3,2 | 0,1-0,9, 0,3-0,85 | 0 | 4 bata | 0,3 |
| 9 | garasi | H | W | tanpa | 0 | 1 | 0 |
| 11 | podium toko | 3,6+0,6k2 | 2,8/3,6/4,5 | pita 0,2-0,85 (50%), 0,1-0,9 | 4,6 | 0 | 0,4 |
| 12 | bata klasik | 3,2 | 2,5+0,9 p1 | tengah, lebar 1+0,3 p2 m, 0,2-0,8 | 4,2 | 4 | 0,45 |
| 13 | batu | 3,6 | 1,6+0,7 p1 | 0,18-0,82, 0,16-0,84 | 5 (0 di tingkat atas) | 6 | 0,4 |
| 14 | lis atap | H | W | tanpa | 0 | 7 | 0 |

```
nB = max(1, round(W/bay)); bx = (u/W+0.5)*nB; fx = fract(bx); bi = floor(bx); yy = y-dasar; fy = fract(yy/fh); fi = floor(yy/fh)
fwx = fwidth(u)*nB/W; fwy = fwidth(y)/fh; ax = ss(0.12,0.35,fwx); ay = ss(0.12,0.35,fwy); detail = 1-max(ax,ay)
ada jendela: yy > 0 dan y < H-0.5 (g12/g13: fi < floor((H-1.2-dasar)/fh)), bukan segitiga atap
win = mix(band(fx,x0,x1,fwx), x1-x0, ax) * mix(band(fy,y0,y1,fwy), y1-y0, ay); bingkai = pelebaran 0.04 - win
```

- k1 sampai k7 = hash1(seed*53,1.3), (29,5.7), (71,9.1), (17,2.9), (43,7.7), (67,4.1), (37,8.3); pola = floor(4 k3); mullion 0,012+0,03 k4.
- Warna kaca per gedung (k5): biru (0,75; 0,88; 1), hijau (0,78; 1; 0,9), abu (0,92; 0,92; 0,94), perunggu (1; 0,86; 0,7). Rangka: (0,2; 0,22; 0,24), (0,62; 0,64; 0,66), (0,28; 0,2; 0,14), (0,78; 0,78; 0,76). Rangka bata/batu: putih 0,62, hitam 0,02, hijau tua, cokelat, batu.
- Bata: baris 0,075 m, bata 0,22 m berselang 0,11 m, nat 6 mm, rona per bata 0,82 sampai 1,18. Batu: 0,55 x 1,1 m. Seng: 0,25 m. Pita batu (0,55; 0,5; 0,42) di H-1,2 sampai H-0,95 dan di atas toko. Ambang jendela bata sama warnanya. g13: spandrel di antara jendela 50% lebih gelap.
- Pintu (muka depan): g3 1 x 2,1; g9 3 x 2,3; g7 2,2 x 3,4; g5 0,4W x 0,62H merah (0,32; 0,06; 0,05) rangka X putih; g10 0,6W x 0,8H. Lis putih (0,86; 0,85; 0,82) selebar 0,14 m di sudut g3, g5, g7. Warna pintu rumah: 6 pilihan (cokelat 25%, hijau 20%, biru 17%, merah 16%, putih 12%, hitam 10%).
- Balkon g2: muka depan, yy > 0,9 fh, nomor ruangan genap; pelat 5% lantai, pagar sampai 36% lantai, bay 8 sampai 92%.
- Atap datar: (0,44) x kerikil, pembatas 0,45 m (0,62; 0,61; 0,58), g1 x 0,8. Miring per seed: (0,42; 0,14; 0,08), (0,13; 0,14; 0,16), (0,28; 0,18; 0,12) genteng 0,2 x 0,3 m; (0,36; 0,08; 0,05), (0,25; 0,27; 0,28) seng 0,45 m. g5 (0,33; 0,07; 0,05), g7 (0,12; 0,13; 0,15), g6 (0,55; 0,56; 0,57).
- AO kaki: x mix(0,65; 1; ss(0; 1,2; y)), Ultra/Tinggi juga mix(0,84; 1; ss(0; 3; y)) dan bawah lis 0,8.
- Pelapukan wk = 0,55+0,9 hash (g1 x 0,25; g12, g13 x 1,2), pudar 70 sampai 110 m: plint beton 0,45 m, noda bawah ambang 0,9 sampai 1,7 m, noda atap 4,5 m, kaki kotor 0,55 sampai 1,2 m, karat 8% jendela 3 sampai 6 m.

Kaca dan malam:

```
F = (1-|N.V|)^4; inner = 0.06*(0.6+0.9*id); glass = inner*light + env*tint*(0.18+0.7F)*(g1 ? 1.2 : 0.8)
ruangan rm = clamp(round(rwT/bayAsli),1,nB) bay (rwT: g0 5-10, g1 6-14, g2 6-12, g11 8-16; lantai terbuka 20/30/20/40%)
litB = clamp(peluang*jamK*(0.3+1.4*hash1(seed*41,3.7)),0,0.95); nyala = [hash lantai<litB^0.4]*[hash blok<litB^0.35]*[hash jendela<litB^0.25]
blok = 4 bay (g0,1,2,11: zona sekitar 4.5 m). Jauh: ganti faktor biner dengan peluangnya (jendela, blok, lantai).
jam kantor (g0,1,8,13) = 0.25+0.75*ss(5,7.5,h)*(1-ss(21,23.5,h)); hunian = 0.25+0.75*ss(16,19,hl)*(1-ss(23,25.5,hl))+0.3*ss(5,6.5,h)*(1-ss(7.5,9,h)), hl = h<12 ? h+24 : h
warna kantor (1,.93,.8) 45% / (.8,.9,1); hunian (1,.72,.42) 85% / (.85,.9,1); x (0.75+0.5 hash)
emisi = warna*nyala*uNight*win*1.6 * mix(1, 0.55, ax*ay); lobi g1 lantai 0 selalu nyala; lantai mesin gelap tiap 14-22 lantai (H > 60)
bergantian (<300 m): periode 3+9*hash menit; peluang padam 0.35(1-qW), menyala 0.35qW
lampu merah atap (>90 m): 4 sudut r >= 0.6 m, (1,.06,.03)*8, menyala bila fract(t*0.5+7 seed) >= 0.55
mahkota (g1, H>120, 30%): 12 m teratas, 1.1*(1-k)^2, putih hangat 80%, biru 10%, ungu 10%
```

Ruangan maya: sinar dari kaca di ruang objek dipotong dinding samping, lantai/plafon, belakang (D: kantor 0,45 x dalam gedung dijepit 5 sampai 12; hunian g2 3,5 sampai 8; lain 2,5 sampai 5,5). Dinding 6 warna, meja kantor tiap 2,6 m, perabot hunian 64% lebar 30% tinggi, gambar 28 x 20%, lampu plafon r 0,28 (kantor kisi 3 m), tirai 30% sisi, kerai 12% (kantor 40%). Terang siang = 0,45 x luminans light x (1 sampai 0,45 ke belakang). Bobot pantul = min(0,95, mix(0,1+0,5F, 0,55+0,4F, jarak 12 sampai 70 m; varW 15 sampai 60 m)); g0, 1, 2, 11 hilang di 35 sampai 100 m.

Toko:

```
g12: nS = max(1, round(W/(3.2+1.8*fract(7.31 p1)))) toko; pintu kiri/kanan lebar 22% tinggi 2.4; etalase y 0.55 sampai 2.95, x 7-93%
papan y 3.1-3.9, x 3-97%; 6 warna: hijau, merah, biru, hitam, krem, oranye; huruf (0.85,0.8,0.6) atau hitam di papan terang
kata = floor(hash1(si*1.37+seed*53, 41)*32); tulisan lebar 8 m x 0.5 m, tengah toko; neon bila papan gelap dan 50%, x 2
gaya lain dengan dasar > 0: modul kaca 2.6 m, toko tiap 5.2 m, kanopi (0.16) y dasar-0.8 sampai dasar-0.3
malam: 40% toko (hash >= 0.6) tutup, pintu gulung bilah 0.08 m (0.42,0.43,0.44)
```

Kata (urut 0 sampai 31): TOKO, ROTI, KOPI, DELI, BAKERY, APOTEK, BOOKS, 24 JAM, CAFE, MARKET, WARUNG, FLORIST, BARBER, OPTIK, LAUNDRY, PIZZA, NOODLES, SUSHI, MIE, BENGKEL, TAILOR, HARDWARE, BANK, POS, SALON, GROCER, DINER, TEA, BAKSO, SEPATU, JEWELRY, MUSIK.
Kelas isi: `0,2,1,1,2,0,0,0,1,0,1,5,3,3,3,1,1,1,1,6,4,0,3,3,3,0,1,1,1,4,4,4` (0 rak, 1 makan, 2 roti, 3 jasa, 4 busana, 5 bunga, 6 bengkel). Sub: `0,0,0,0,0,2,1,0,0,0,0,0,4,7,5,0,0,0,0,0,11,3,6,6,4,0,0,0,0,8,9,10` (1 buku, 2 apotek, 3 perkakas, 4 cukur, 5 laundry, 6 bank, 7 optik, 8 sepatu, 9 perhiasan, 10 musik, 11 penjahit). Untuk Godot: buat 17 tekstur interior toko dari Blender, sama kelasnya, lalu tempel di bidang 3,5 m di belakang kaca. Pola prosedural asli (jarak rak 0,42 m, buku 4,5 cm, mesin cuci 0,7 x 0,93 m, dan seterusnya) tidak saya salin lengkap di sini, ada di 5913-6031.

Uplight: jarak lampu 5 sampai 7 m, lebar 0,35+0,28y, pudar exp(-y/(0,35H+4)), x 1,4, H > 9 m, (1; 0,82; 0,6) 75% atau (0,85; 0,9; 1).

Ceruk (m): g1 0,05; g3 0,1; g4/10 0,12; g8 0,2; g12 0,24; g13 0,28; g7 0,3; pita 0,1; lain 0,15; x (0,8 sampai 1,3).

Pantulan ngarai: bidang 28 m di depan, segmen 28 m, tinggi clamp(0,9H; 12; 60) x (0,55+0,9 hash), 12% celah. Rumah: bidang 21 m, segmen 12 m, dinding 5,6 atau 8,5 m, atap +2,4 m, pohon 70% setinggi 4,5 sampai 8,5 m.

### 2.10 Warna

- Lahan (PAL 4517): spaceport #8f949b, util #8b9094, eng #737a85, pusat #a9a69e, menengah #a2a98c, permukiman #8fae6b, tepi #96b169, park #6f9f55, grass #9cb468, water #3d74a3, shore #79a6c4, road #55585d, art #4b4e53, farmRoad #8f7d5b, ring #b4b9c0, ringEdge #4a4f56, plaza #b9b4a8, promenade #7fae62, path #c9c2b0. Lantai hutan #4b5733, setapak hutan #8a7355, halaman Cooper #a9b86c, padang rumput #93b062, pelataran Ekspres #aaa79f, lapak usang #a8a57a dan #a3957a.
- Ladang: #7fa84a, #6e9442, #98b852 jagung; #a7b86a kedelai; #c9b85a, #d8c26a, #b7a24f gandum; #c98f45 sorgum; #8b6f4e baru dibajak; jagung area Cooper #5b863a, #66903e, #557f37.
- Gedung: house #ece6d8 #dccfb6 #cdd6da #e8d6b6 #c3cbbb #dabda3 #f2eee6 #d6c7c0; mid #d3ccc0 #bdb6ab #dcd6ca #aeb4b9 #c8b8a0 #c9c2b6; tower #a3b4c3 #bcc6d0 #93a0ad #cdd2d7 #aabacb #b5bcc4; ind #a0a6ac #8f969c #b3b7bb #9da3a0; barn #8e3b2f #7d3a2c #9a4a34; bata #8c4a37 #9a573f #7b3e2d #a0654a #6f4434 #b07a58 #874f3c #c19a76; batu #cdbfa5 #d8ccb4 #bfae92 #a89c88 #c9b79a #e0d6c2 #b9a587; lis #ddd5c4 #5b5650 #8f8a80 #e8e2d6 #3f4a44.

## 3. Data peta

### 3.1 Sumbu dan satuan

Meter. s = busur keliling 0 sampai 6.283 (membungkus), za = 0 (cap A, spaceport) sampai 8.000 (cap B). z dunia = za - 4.000. s = 0 di sumbu +X, bertambah ke +Y. Boulevard trem s 0, Skyway s 3.141,6. Lebar w = searah s, dalam d = searah za, h = menuju sumbu. Bangunan tidak pernah diputar; arah hadap hanya lewat kode `depan`. Tekstur peta: u = s/CIRC, v = za/8000 (kanvas: y = (1 - za/8000) x 2.608).

Zona za: spaceport 0-150, plaza 150-250, kota 250-2.500, sungai sekitar 2.335-2.665, taman 2.600-3.200, ladang 3.200-6.400, utilitas 6.400-6.900, museum dan ladang 6.900-7.850, engineering 7.850-8.000.

### 3.2 Bangunan

`BUILD[tipe][i] = [s, za, w, d, h, elev, warnaHex, gaya, depan, p1, p2, tanda]`
- s, za = pusat; elev = tinggi dasar (0 tanah, > 0 di atas gedung lain); p1, p2 = 0 sampai 1; tanda (indeks 11) 1 = menara kaca atap, 2 = mahkota (keduanya tanpa tabrakan, tanpa peralatan otomatis).
- depan: 0 tidak ada, 1 muka -za, 2 muka +za, 3 muka -s, 4 muka +s.
- Jumlah: gable 3.896, gablez 3.273, gambrel 28, hip 4.547, flat 9.330, silo 1.214 = 22.288. Per gaya: 0:72, 1:117, 2:541, 3:11.700, 4:5.439, 5:28, 6:1.214, 7:40, 8:20, 9:433, 10:1.142, 11:64, 12:545, 13:178, 14:755.
- Bentuk satuan (x, z -0,5 sampai 0,5; y 0 sampai 1, diskalakan w, h, d): gable bubungan searah x, puncak 1,34 h, teritis 0,06; gablez bubungan searah z, puncak 1,30 h; gambrel puncak 1,47 h; hip puncak 1,30 h bubungan +-0,18; silo 16 segi, kerucut 1,30 h. Jadi tinggi asli atap = h x puncak.

Atribut: `aPart` per titik (0 dinding, 1 atap). `aStyle` per instans vec2: x = gaya + 0,99 p1, y = depan + 0,99 p2 (floor = kode, fract / 0,99 = parameter; 6843-6850). `instanceColor` = warna dinding linear. Skala diambil dari panjang kolom matriks, bukan atribut. Di Godot: MultiMesh dengan use_colors + use_custom_data (gaya, depan, p1, p2 langsung di 4 kanal, tanpa kemasan), aPart di UV2.x atau dua surface.

`cityMeshes[tipe]` = InstancedMesh; `cityMeshes.equipment` = kotak peralatan atap dan cerobong (dibuat di 6860-6905, di luar bagian ini). MultiMesh Godot tidak dimusnahkan per instans: pecah per sel 241,66 x 250 m dan per gaya.

### 3.3 Larik lain

| Nama | Isi |
|---|---|
| houseList | [s, za, w, d, h, tipe] semua yang elev 0 (17.192), dipakai peta mini dan perataan tanah |
| cityCells | {i kolom 0-25, s0, z0, d, cls, grid{n, sCuts, zCuts}}, 234 sel |
| CITY_BLOCKS / SITES | blok {s0,s1,z0,z1,bw,bd,bs,bz,key "i\|z0\|a\|b"} / {type, q blok, district, big, name, spot, hall} |
| parkBlocks | [s0, z0, s1, z1, plaza?, tamanDistrik?], 80 |
| localRoads | [s0, z0, s1, z1] hanya jalan lokal searah sumbu, 268 (yang keliling tidak tercatat, ambil dari grid.zCuts) |
| GANGS | [s0, z0, s1, z1], 430 |
| fieldList | {s0,s1,z0,z1,col,crop,corn,per,meadow,forest,lake,noFarm}, 886: gandum 287, jagung 280, sorgum 101, dibajak 94, kedelai 80, padang rumput 44; 21 di hutan, 17 kena danau |
| fieldTex | za 3.200-7.850, 2.048 x 1.516; R = sudut baris / 180 derajat (0 keliling, 0,5 searah sumbu), G = fase tanam 0-1, B = jenis: 128 bajak, 160 gandum, 176 kedelai, 200 jagung, 224 sorgum, 0 bukan ladang |
| windbreaks | [s0, za, s1], 207 |
| BRIDGES | {dir 'z' atau 's', c, hw, a0, len, blvd}, hw 13,5 (boulevard 21,5) |
| ROAD_DETOURS | {width, pts 49 titik [s, za]} |
| STA40.list / slots | {za, dir, lot, drv, plaza, stalls} / [s, za, sudut, warna 0-9, false, acakJenis] |
| COL.items | [s, za, setengahLebarS, setengahDalamZa], 17.193 |
| TERAS_H / TERAS_G / TERAS_T | rumah, garasi, pohon per halaman {axis, e, dir, u, set, w, dd, D, kind, h, tp} |
| RAGAM.faces | muka toko bata {s, za, w, d, h, front, p1, p2}, 545 |
| MOSQUE.list, MARKET.list / stalls / aisles | [s, za, gaya 0-2] / {name, s, za, big, farm, spot}, titik lapak, lorong |
| UTIL_PLAN.foot | [s, za, w, d, h, jenis], 2.888 |
| EXT.list, HX.lists | [theta, z, radius, sx, sy, sz, warna] basis luar |

### 3.4 Nilai hasil yang penting

- Kelas sel per baris za (kolom 0 sampai 25; P pusat, M menengah, H permukiman, T tepi):
```
 250 PPMHHHHHHHHHHHHHHHHHHHHMPP    1500 HHHTHMHHHHHHHHHHHHTHTHHTHH
 500 PPMHHHHHHHHHHHHHHHHHHHHMPP    1750 HHHTHMMHHHHHHHHHHHTHHHHHHH
 750 HHHHHHHHHHHMHHHHHHMMMHHHHH    2000 HHHHTTTHHTHHHHHTHHHTHTHHHH
1000 HHTHHHHHHMPMMHHHHHHHMHHHTH    2250 TTTTTTTTTTTTTTTTTTTTTTTTTT
1250 HHHTHHHHHHMMHHHHHHHHHHHHHH
```
- Danau (s, za, rs, rz): (900; 2.950; 90; 60), (1.800; 4.300; 180; 110), (4.100; 5.600; 220; 140).
- Halte: Spaceport 120, New York 625, Pasar New York 1.125, Kairo 2.125, Taman Nil 2.950, Pampas 4.800, Utilitas 6.650, Museum Cooper 7.250.
- Distrik (kolom arteri, za 150-1.250 / 1.250-2.600): 24..2 New York / Kairo; 2-6 Kepler / Delhi; 6-10 Galileo / Copernicus; 10-13 Tokyo / Tsiolkovsky; 13-16 Hypatia / Sagan; 16-20 Shanghai / Chandrasekhar; 20-24 Ulugh Beg / Al-Battani. Megacity: New York, Tokyo, Shanghai, Delhi, Kairo. Taman Nil (s < 3.141,6), Taman Mekong. Tani: Punjab 3.200, Pampas 4.000, Iowa 5.000, Ukraina 6.000 sampai 6.400.
- Bukit (s, za, h, rs, rz): 640,7560,16,85,120 | 150,7680,8,70,80 | 5923,5119,10.2,106,71 | 2229,4694,12.9,79,92 | 5537,5827,8.2,81,84 | 5101,5997,8.5,71,131 | 2327,5772,16.7,113,100 | 2960,5869,17,61,131 | 4973,4953,9.4,117,78 | 2331,5320,14.3,68,138 | 1981,6179,17.7,97,107 | 2963,5107,8.5,103,114 | 409,4898,16.3,88,124 | 4656,4090,16.7,112,120 | 990,3743,10.4,120,120 | 5455,3660,17.7,104,131 | 5454,4465,15.1,118,90 | 3481,4632,9.5,83,130 | 4654,7690,15.5,85,74 | 2065,7266,14.9,65,136 | 837,7093,9.1,86,128 | 5721,2957,9.7,82,110 | 2693,2980,8.6,75,95. Bentuk h exp(-((ds/rs)^2+(dza/rz)^2)), ditambah gelombang tanah 0 sampai 3,2 m.
- Hutan: s 2.424,6 sampai 2.891,9, za 4.260 sampai 4.940; setapak = tengah + 55 sin((za-4260)/680 x 2pi x 1,1) + 16 sin((za-4260)/95).
- Baseball: home plate (4.389,9; 1.625), menghadap +s; pagar r = 91 + 16 cos(2 sudut), sudut +-45 derajat; mound 18,44 m, tanah r 29 m.
- Skyway: jalan melintas di za 250, 500, 750, 1.250, 1.500, 1.750, 2.250, 2.500 (1.000 dan 2.000 = cincin).
- Menara ikon (95,6; 539,3): tingkat lebar x tinggi 34x70, 28x45, 22x35, 16x25, 10x10; podium 46,4 x 40,5 x 9; cincin baja r 7 di 179 m; pagar dek 1,1 m, 5 kabel.
- Masjid (s, za, gaya): (64; 1.190; Utsmani), (1.145; 1.438; Maroko), (1.763; 1.061; Saudi), (2.829; 430; Utsmani), (3.803; 934; Maroko), (4.289; 1.687; Saudi), (5.864; 1.679; Utsmani). Utsmani: badan 24 x 24 x 10 + serambi 24 x 8 x 6 di -16, kubah r 9 di y 12,2, 2 setengah kubah r 6, 4 kubah r 2,8, 2 menara r 1,3 x 38 + kerucut 9 di (+-14,5; -20,5). Maroko: 28 x 22 x 8, limas hijau 3,6, menara persegi 5,6 x 30 di (11; -14) + lentera sampai 37,7. Saudi: 26 x 26 x 9, kubah r 8 di y 11, 4 kubah r 2,2, 2 menara segi delapan 30 + 6 di (+-15,5; -14). Pintu di -za.
- Gereja: (183; 929), (69; 1.436), (1.392; 430), (2.247; 937), (3.205; 571), (3.693; 934), (3.800; 1.811), (4.412; 1.322); menara di za - 17.
- Balai (s; za): New York 92; 460. Kairo 73; 2.188. Kepler 1.035; 684. Delhi 1.405; 1.793. Galileo 2.000; 687. Copernicus 1.996; 1.929. Tokyo 2.701; 1.198. Tsiolkovsky 2.832; 1.934. Hypatia 3.553; 689. Sagan 3.559; 1.925. Shanghai 4.783; 951. Chandrasekhar 4.415; 1.937. Ulugh Beg 5.388; 681. Al-Battani 5.383; 1.930.
- Pasar: New York 64; 1.075 (besar). Kairo 6.215; 2.065 (besar). Delhi 1.330; 1.702 (besar). Tokyo 2.568; 1.094 (besar). Shanghai 4.637; 869 (besar). Kepler 898; 685. Galileo 1.869; 682. Copernicus 1.873; 1.823. Tsiolkovsky 2.721; 1.819. Hypatia 3.442; 689. Sagan 3.448; 1.925. Chandrasekhar 4.288; 1.931. Ulugh Beg 5.258; 679. Al-Battani 5.255; 1.821. Pasar tani Taman Nil 50; 2.949.
- Rumah sakit: New York 391; 660. Delhi 1.405; 1.867. Alun-alun 40,7; 657,4. Plaza lain: (156; 460), (96; 713), (280; 462), (5.951; 404), (6.078; 535), (6.134; 535), (6.243; 535).
- Lapak: meja 2,4 x 0,9 x 1,1, tenda limas 3,0 x 2,2 di y 2,3 sampai 2,9, 6 warna.
- Lumbung pertanian ada 28 (27 ladang + museum), tepat di samping rumah (rumah = lumbung - 22 s, - 4 za).

## 4. Cakupan baca

- Dibaca penuh, berurutan dengan Read: 3299 sampai 6840 (seluruh bagian), tanpa ada yang dilompati.
- Di luar bagian, dibaca penuh karena jadi sandaran: 1286-1895 (CONFIG, cahaya), 2736-3298 (awal shader tanah), 6843-6935, 10085-10360 (cahaya per jam, peta tinggi, groundH), 18555-18575, 405-446, 2040-2056. Selain itu tidak dibaca.
- Dijalankan: 4335 sampai 6839 di Node. Yang tidak terverifikasi lewat eksekusi: geometri (THREE ditiru), shader, dan keluaran visual; tidak ada tangkapan layar yang dibandingkan.
- Diringkas, bukan disalin penuh: pola prosedural isi toko (5913-6031), sebagian detail interior jendela (6586-6643), dan HX (4001-4169). Bila ingin identik per piksel, salin GLSL dari baris itu.
