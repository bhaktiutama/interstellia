# Inventaris Millar's World, menu utama, dan modul bersama

Singkatan: `millar` = experiences/millar/index.html, `menu` = index.html (akar), `kestrel`, `vr`, `ui`, `warm`, `prof`, `orang` = shared/*.js. Angka sesudah titik dua = nomor baris. Satuan meter, detik, radian kecuali disebut lain. Sumbu dunia: +x = arah DATANGNYA gelombang (gelombang bergerak ke -x), +y atas, z sepanjang muka gelombang. Hidung wahana di -z model. yaw 0 = menghadap -z, maju = (-sin yaw, -cos yaw).

Arti kolom "Untuk game": sekarang = dipakai fase stasiun juga, nanti = saat Millar digarap, tidak = jangan dibawa.

## 0. Lima hal yang paling mudah salah

1. Gelombang BUKAN tebing tegak. Penampangnya lereng halus sekitar 1,35 km dari kaki ke puncak, paling curam 54 derajat (di 243 m depan puncak). Tinggi 1.200 m adalah maksimum; tinggi nyata berubah menurut z antara 768 dan 1.200 m, di titik awal (z = 0) puncaknya 1.068 m.
2. Tidak ada daratan sama sekali. Laut dangkal setinggi lutut sampai paha (dasar rata-rata -0,66 m), planet melengkung (R 8.282 km), pemain dan KS-07 berdiri di dasar laut.
3. Wahana bawaan di Millar = KS-07 v5 (10,8 x 10,1 x 4,0 m, satu kursi), bukan v1 24 m milik build() dan bukan v3 27,5 m. Model game `KS07S_v2.glb` berukuran 10,6 x 10,2 m, jadi setara, tetapi hidungnya +X dan dasar kakinya di y = -1,68 (web: hidung -z, PAD_Y = -1,9). Titik pintu, mata pilot, kipas, dan nosel harus diambil ulang dari model baru.
4. Titik awal dunia, shuttle, dan pintu punya koordinat tetap (bagian 3). Lokasi pecahan acak tiap misi, tetapi dibatasi jarak dan panjang rute.
5. Dilatasi waktu hanya angka di HUD, layar hasil, dan pesan (x 61.362). Tidak ada mekanik yang memakainya. Bila di game waktu jadi taruhan, itu fitur baru, bukan duplikat.

## 1. Tabel fitur

### 1a. Planet, langit, cahaya

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game | Alasan singkat |
| --- | --- | --- | --- | --- |
| Lengkung planet | turun = d2 / (2 R), R = 8.282.000 m, d = jarak datar ke kamera | curveDrop millar:463, CONFIG.R :170 | nanti | Cakrawala dan kaki gelombang jauh tenggelam karena ini |
| Awan mendung | lapisan 1.500 sampai 3.500 m, skala 2.600 m, angin (6 ; 2,1) m/s; ray march 48 / 32 langkah (Ultra / Tinggi), 2D 1 sampai 2 lapis di bawahnya | SKY_FS millar:718-791 | nanti | Jadi shader `sky` Godot; di GTX 1060 pakai versi 2D atau radiance setengah resolusi |
| Celah awan otomatis | terbuka sekitar 70 s tiap 300 s: smoothstep(0,45 ; 0,8 ; sin(2 pi t / 300 - 1,3)) | updateMood millar:1829 | nanti | Momen Gargantua terlihat jelas |
| Suasana Otomatis / Mendung / Senja | tutupan 0,93 / 0,97 / 0,80, celah otomatis / 0 / 0,85, berpindah halus tau 2,5 s | MOODS :252, PAL :1821, updateMood :1825 | nanti | Tombol N; game bisa memakai cuaca otomatis |
| Gargantua di langit | radius bayangan 9 derajat, azimut 28, elevasi 22, piringan miring 9 derajat; ray tracing Schwarzschild 120 sampai 320 langkah ke cubemap 256 sampai 512 | GARG_FS millar:577-670, LENS :560-571, makeGCube :688 | nanti | Pakai ulang aset Gargantua game: render sekali ke cubemap, 1 sisi per 3 frame bila piringan bergerak |
| Goyangan planet | sudut = (0,35 + 1,4 c^2) x sin(2 pi t / 40) derajat, c naik dari 150 km ke 10 km; sumbu (1 ; 0 ; 0,35) | worldStep millar:3981-3984 | nanti | Langit bergoyang pelan, makin kuat saat gelombang dekat |
| Bayangan dari cahaya Gargantua | ortografik 96 x 96 m, searah GDIR, kuat 0,3 + 0,45 celah, lembut 1,2 + 4 (1 - celah), peta 2048 / 2048 / 1024 / 1024 / 512 | updateShadow millar:2482-2496, SHD :1988, shadowAt :499 | nanti | DirectionalLight3D arah -GDIR, energi dan blur mengikuti celah awan |
| Kabut cakrawala | exp(-jarak / 30.000 m) ke warna langit di cakrawala | seaShadeS millar:539-548 | nanti | Fog Godot dengan sky affect, warna dari langit |
| Kabut garam | jarak kabut dibagi 1 + 0,35 x keadaan laut + 1,2 x exp(-jarak gelombang / 600) | seaShadeS millar:542-547 | nanti | Hanya Ultra dan Tinggi |

### 1b. Laut dekat dan jauh

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal | Untuk game | Alasan singkat |
| --- | --- | --- | --- | --- |
| Dasar laut | -0,66 m + 4 sinus (amplitudo 0,06 ; 0,05 ; 0,03 ; 0,04) | seabed millar:459 dan :1848 | nanti | Dipakai fisika, kaki wahana, dan warna air; wajib identik di CPU dan shader |
| Ombak FFT | petak 37 / 8,3 / 1,9 m (Ultra), 37 / 6,1 (Tinggi), 31 / 5,3 (Sedang), 19 (Rendah); N 256 / 256 / 128 / 64; puncak spektrum 4,5 m, Hs 0,35 m, choppy 0,9 | oceanSpectrum :884, updateOcean :940, M_SPEC sampai M_FOAM :835-883 | nanti | Compute shader Godot; preset Tinggi / Sedang untuk GTX 1060 |
| Ombak Gerstner (cadangan) | 16 gelombang 0,9 sampai 6,5 m + 12 riak 0,2 sampai 1 m, dispersi w = akar(g k tanh(0,6 k)) | CHOP :414, applyChop :428, gerstner :469, chopNormal :480 | nanti | Langkah pertama port: murah, mudah, tinggi air CPU = GPU |
| Kaskade diputar | 0 ; 0,61 ; 1,37 rad agar pola tidak berulang tiap 37 m | SEA_ROT millar:1187 | nanti | Tanpa ini petak terlihat dari drone |
| Variasi makro dan ombak panjang | bercak 260 sampai 1.350 m, ombak 77 sampai 185 m hanya di normal | seaMacro, swellS millar:1228-1237 | nanti | Laut tidak seragam dari atas |
| Keadaan laut | pengali tinggi ombak 0,42 (jauh) sampai 1,5 (dekat), 120 km ke 4 km, pangkat 1,5, tau 4 s waktu simulasi | seaStateTarget millar:1856, :3986 | nanti | Tanda bahaya: laut makin kasar saat gelombang mendekat |
| Buih, buih menua jadi renda | Jacobian < 0,45 = buih baru; memudar tau 2,5 s; jaring Voronoi sekitar 0,3 m, dekat 60 m | M_FOAM :876, foamAge :1296, laceEdge :1288 | nanti | Detail jarak dekat; Ultra sampai Sedang |
| Kaustik dasar | exp(1,1 tanh(-0,35 d x laplasian)), kuat 0,15 + 0,75 celah awan | seaMat fragment millar:1343-1351 | nanti | Ultra dan Tinggi saja |
| Cahaya tembus puncak ombak | hijau (0,05 ; 0,40 ; 0,34) saat menghadap Gargantua | seaShadeS millar:532-537 | nanti | Pakai backlight / transmittance di shader air |
| Arus air surut | 1,6 m/s puncak di 2,5 km depan muka, lebar 3,5 km, 0 di belakang muka; menarik pemain 35% ke arah gelombang | currentAt millar:458 dan :1850, stepPlayer :2800 | nanti | Pemain merasa diseret 0,56 m/s |
| Air surut di depan gelombang | sampai -0,2 m, skala 6 km | drawdown millar:456 dan :1847 | nanti | Tanda awal gelombang |
| Jaring laut | grid persegi 70 sampai 72 m di sekitar kamera (sel 0,35 sampai 1 m, 41 ribu sampai 326 ribu segitiga) + cincin polar 190 x 256 sampai 285 km (97 ribu) | buildSea :1383, polarGeo :1169 | nanti | Di Godot: clipmap atau grid sama, sel Tinggi 0,45 m = 198 ribu segitiga |
| Riak di kaki | persamaan gelombang di grid 16 sampai 32 m (64 sampai 256 sel), c = 1,2 m/s, 60 Hz | updateRipple :1011, M_RIP :982 | nanti | Interaksi air terasa hidup; SubViewport ping-pong atau compute |
| Cipratan tetes | 300 sampai 4.000 partikel, g = 12,75, umur 1,4 s | spawnSplash :1075, stepSplash :1085 | nanti | GPUParticles3D dengan emit manual |
| Mahkota air tiap langkah | 6 cincin bergantian, umur 0,55 s, naik 0,3 sampai 0,5 m | CROWN :1104, spawnCrown :1156 | nanti | Mesh cincin kecil dengan shader |
| Buih garis air di kaki | cincin 0,06 m + 0,04 sampai 0,15 m, menumpuk di depan arah gerak | seaMat fragment millar:1358-1369 | nanti | Mengunci kaki ke air |

### 1c. Gelombang raksasa

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal | Untuk game | Alasan singkat |
| --- | --- | --- | --- | --- |
| Bentuk dan gerak | H 1.200 m, 125 m/s ke -x, penampang di bagian 2a, muka berkelok sampai 3,4 km | frontX, waveHz, waveG millar:449-455, :1844-1846 | nanti | Inti pengalaman, harus identik di CPU dan shader |
| Jaring gelombang | 168 titik penampang x 381 baris z (6 m rapat dekat pemain, sampai 183 km), 127 ribu segitiga; digeser per 12 m mengikuti pemain | US :1399, ZS :1406, waveGeo :1416 | nanti | Satu MeshInstance3D, custom AABB besar |
| Tonjolan air meluncur | sampai 16 m, pola 70 m, turun 33 m/s sepanjang busur | wavePosD millar:1438 | nanti | Tembok terlihat bergerak, bukan statis |
| Urat buih, puncak, air pecah kaki | garis tipis kontur noise, anti kedip lewat fwidth | waveMat fragment millar:1466-1510 | nanti | Sumber skala; jangan diganti tekstur berulang biasa |
| Semburan puncak dan kabut kaki | 3 lapis puncak (tinggi 230 x 1 ; 1,35 ; 0,8 m), 2 lapis kaki (220 x 1 ; 0,7 m) | SPRAY millar:1522-1561 | nanti | Transparan besar: awasi overdraw di GTX 1060 |
| Kemunculan ulang | setelah lewat 60 km, gelombang berikut muncul 150 km (20 menit lagi) | simStep millar:2870 | nanti | Siklus terus berulang di mode Jelajah |
| Panggil gelombang (G) | puncak dipindah ke 20 km di depan pemain (kaki tiba 149 s) | summonWave millar:2618 | tidak | Alat uji web; simpan sebagai perintah debug |
| Tersapu | mulai bila air > mata + 0,2 m; 0 sampai 0,5 s buih putih, sampai 3,4 s terguling di bawah air, sampai 4,3 s memutih | simStep millar:2871-2895, CONFIG.sweep :196 | nanti | Akhir gagal; sediakan opsi tanpa kamera berguling |
| Gelembung dan air hijau gelap | 2 lapis gelembung layar | M_COMP millar:1621-1635 | nanti | Bagian adegan tersapu |

### 1d. Pemain dan astronaut

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal | Untuk game | Alasan singkat |
| --- | --- | --- | --- | --- |
| Berjalan di air | lari bawaan 4,2 m/s, Shift jalan 1,5 m/s, x maks(0,35 ; 1 - 0,9 x kedalaman), tanggap 0,35 s | stepPlayer millar:2782-2815 | nanti | Di titik awal (0,6 m) lari nyata sekitar 1,9 m/s |
| Lompat | v 3,13 m/s, tinggi 0,384 m, melayang 0,49 s, tanpa kendali di udara | CONFIG.jumpV :174, :2760, :2804 | nanti | Berat 1,3 g terasa |
| Gerak kepala | langkah 0,72 / 1,25 m, amplitudo 0,034 / 0,055 m, pegas mendarat (-90 y - 11 v) | headBob :2837, bobDrop :2563, fpCamera :2536 | sekarang | Rumus sama dipakai di stasiun; tingkat Mati / Halus / Normal |
| FOV lari | 70 derajat + 6 x lari | worldStep millar:3994 | sekarang | Kamera orang pertama bersama |
| Tubuh astronaut terlihat | kulit satu mesh 10 tulang, IK kaki 0,45 + 0,45 m, IK lengan 0,30 + 0,33 m, 450 / 1.200 / 3.000 segitiga | BODY millar:2113-2269, bodyPose :2408, legIK :2345, armReach :2354 | nanti | Model diganti dari Blender (Skeleton3D + SkeletonIK / modifier), ukuran sendi dipertahankan |
| Jari sarung tangan | tekuk 0 terbuka, 0,35 santai, 0,65 lari, 0,8 ambil, 0,9 genggam tongkat | handCurl :2303, CONFIG.body.hand :190 | nanti | Blend shape atau tulang jari |
| Kain baju prosedural | lipatan sendi 4,5 cm, jahitan 5 mm, bantalan | clothH millar:2030-2089 | tidak | Diganti normal map hasil panggang Blender |
| Baju basah | basah sampai muka air + 0,12 (jalan) / 0,30 m (lari), kering 0,01 m/s | updateBody millar:2450, :2106 | nanti | Satu uniform tinggi basah |
| Visor helm | bingkai Mati / Tipis / Penuh, tetes air, embun napas, kilau Gargantua | updateVisor :2504, M_COMP :1603-1652 | nanti | CanvasLayer + shader layar; bawaan Tipis |
| Lelah dan napas | ex menuju lari dengan tau 6 s; napas 0,25 sampai 0,6 Hz | updateVisor millar:2507-2509 | nanti | Embun dan suara napas satu fase |
| Tampilan drone 60 m dan 1,5 km (V) | tinggi di atas air, laju x18 / x350 | CONFIG.views :219, cycleView :2617 | nanti | Duplikat fitur; di mode cerita batasi ke drone 60 m |
| Kembali ke titik awal (R) | (0 ; 0), berlaku juga di misi | resetPlayer millar:2569, :2758 | nanti | Di game jadikan anti macet di menu jeda, karena di misi bisa dipakai menipu jarak |
| Tabrakan kaki dan badan KS-07 | lingkaran tapak r + 0,3 m, kotak bagian rendah + 0,3 m | shipPush millar:2518 | nanti | Pakai bentuk -convcolonly model v2 |

### 1e. Misi radar

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal | Untuk game | Alasan singkat |
| --- | --- | --- | --- | --- |
| Mode Misi dan Jelajah | bawaan Misi, tingkat Normal | MIS millar:3096, setMode :3217 | nanti | Misi = isi ekspedisi |
| Tingkat | Santai 420 s, Normal 300 s, Sulit 240 s | CONFIG.mission :3092 | nanti | Gelombang diletakkan supaya kakinya tiba tepat di batas |
| Lokasi 3 pecahan | 50 sampai 130 m dari KS-07, antar lokasi >= 40 m, rute terpendek 250 sampai 330 m, 2.000 percobaan | missionSites millar:3101 | nanti | Adil di semua acakan |
| Tiga jenis pecahan | panel lambung + kantong apung, tangki rebah + kaki patah, potongan kabin + jendela + antena; skala 0,5, tenggelam 0,3 m | wreckGeo millar:3124-3143 | nanti | Tiga aset Blender baru, siluet dan ukuran sama |
| Barang | Modul data navigasi, Modul data sensor, Blackbox (jingga) | ITEMS :3095, itemGeo :3144, WRECK_ITEM :3123 | nanti | Nama dipakai di HUD |
| Lampu dan LED pecahan | suar 0,14 s tiap 1,6 s (< 40 m), LED hijau 2 Hz (< 16 m) | updateMission millar:3284-3287 | nanti | Tanpa radar sulit terlihat, disengaja |
| Radar genggam (M) | jangkauan 250 m, sapuan 2 s, galat acak 5% jarak + 2 m, cincin tiap 50 m, panah tepi di luar jangkauan | drawRadar :3243, radarFix :3238 | nanti | Control `_draw()`; bacaan hanya diperbarui saat tersapu |
| Ping blackbox | nada 1.450 ke 1.380 Hz 0,12 s, selang 0,35 + d / 90 (maks 3 s), keras 0,25 / (1 + d / 60) + 0,02, arah kiri kanan | updateMission millar:3305-3311 | nanti | Petunjuk suara utama |
| Ambil barang (tahan E) | 2 s, radius 2,6 m dari barang, batang kemajuan, tangan kanan menjangkau | updateMission :3301, updateBody :2462 | nanti | |
| Naik KS-07 (E) | 3 m dari titik pintu, semua barang harus sudah diambil di misi | missionAction millar:3187 | nanti | Pesan bila belum lengkap |
| Layar hasil | waktu planet, waktu di luar, barang, tingkat, ketinggian saat lewat; Ulangi / Mode Jelajah | finishMission millar:3194 | nanti | Tiga akhir: lolos, tertelan, tersapu |

### 1f. KS-07 dan penerbangan

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal | Untuk game | Alasan singkat |
| --- | --- | --- | --- | --- |
| Letak pendaratan | (22,3 ; 20,1), yaw -0,736; tinggi = dasar tertinggi di 3 tapak + 1,9 | SHIP millar:1868, placeShip :1872 | nanti | Hidung ke arah datangnya gelombang, kira-kira 48 derajat dari +x |
| Model KS-07 v5 | badan 6 cincin segi delapan, sayap 3,9 m, 2 kipas angkat, 2 nosel, 3 kaki, tangga kiri | buildV5 kestrel:302-467 | tidak | Sudah diganti KS07S_v2.glb |
| Kokpit satu kursi | dasbor 3 layar MFD, tongkat kanan, tuas gas kiri | buildCockpitV5 kestrel:474-576 | tidak (model) | Tata letak dan titik mata dipertahankan di model baru |
| Panel lambung prosedural | alur 11 mm, paku keling 7,5 cm | PANEL_GLSL kestrel:587-684 | tidak | Sudah tekstur panggang |
| Pilihan wahana KS-07 / PR-11 / GX-01 | pengali climb, fwd, acc, yaw, spool (bagian 3) | armada.js:11-107, millar:3321-3325 | nanti | Dua model lain belum dibuat ulang |
| Terbang | bagian 2f | updateFly millar:3353-3421 | nanti | Rasa kendali disetujui pemilik lewat beberapa revisi |
| Kamera belakang dan kokpit (V) | jarak 20 m x zoom 0,2 sampai 5 (roda), klik ganda = ke depan, kepala pilot terdorong percepatan maks 8 cm | flyCamera millar:3488, :3504, :3505, :3381 | nanti | Pandangan tidak kembali sendiri (revisi pemilik) |
| Layar MFD kiri | cakrawala buatan, tinggi, laju tegak, km/h, arah | drawMfdFlight millar:3433 | nanti | SubViewport 10 kali per detik |
| Layar MFD tengah | pindai tinggi air 400 m, 24 x 24 sel, merah = lebih tinggi dari wahana | drawMfdScan millar:3450 | nanti | Alat utama menilai lolos |
| Layar MFD kanan | hitung mundur gelombang, mesin %, barang n/3, kaki naik / turun | drawMfdStatus millar:3475 | nanti | |
| Semburan air di bawah kipas | di bawah 10 m, tiap 0,12 s | updateFly millar:3399-3407 | nanti | |
| Kaki dan tangga ditarik | hilang seketika di atas 6 m | updateFly millar:3397 | nanti | Model v2 punya kaki terpisah: animasikan |
| Mendarat (E) | < 5,9 m di atas air, laju datar dan tegak <= 6 m/s | flyLand millar:3339 | nanti | |
| Lolos atau tertelan | lolos bila 300 m di belakang puncak; tertelan bila air > perut + 0,4 m | updateFly millar:3411-3416 | nanti | Syarat menang misi |
| Lampu navigasi | merah kiri, hijau kanan, strobo 0,07 s tiap 1,3 s | millar:1958, updateShip :2545 | sekarang | Sama untuk KS-07 di stasiun |
| Cahaya nosel dan kipas | nosel (3,2 ; 1,1 ; 0,35) x dorongan, kipas (1,6 ; 0,9 ; 0,5) x dorongan | updateFly millar:3398 | sekarang | Material emisi model v2 |

### 1g. Orbit dan sinematik

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal | Untuk game | Alasan singkat |
| --- | --- | --- | --- | --- |
| Adegan orbit | satuan km, planet 8.282 km, orbit 350 km, laju 10,07 km/s | ORB millar:3530, orbScene :3532 | nanti | Scene terpisah, bukan digabung ke dunia meter |
| Planet dari orbit | awan fbm 3 sampai 5 oktaf, laut gelap, kilau, pinggir atmosfer | orbPlanetMat :3564, orbAtmo :3591 | nanti | |
| Sinematik kedatangan 35,9 s | 0-7 planet jauh, 7-14 KS-07 di orbit, 14-21 masuk atmosfer, 21-35,9 turun dari kursi pilot | cineStep millar:3836-3862, cineArriveWorld :3792 | nanti | Sekali per sesi, bisa dimatikan dan dilewati |
| Sinematik keberangkatan | 0-5 naik, 5-14 keluar atmosfer, sesudahnya pandangan jauh + layar hasil | cineStep millar:3863-3878, cineDepartWorld :3827 | nanti | Setelah misi berhasil |
| Panas masuk atmosfer | badan merah searah aliran + 420 percik, tanpa selubung dan pita jejak | millar:3619-3707 | nanti | Pemilik menolak selubung plasma: terlalu berlebihan |
| Pandangan orbit dari panel | jauh dan dekat bergantian tiap 12 s | cineStep millar:3879 | nanti | Tidak saat misi atau terbang |
| Pita hitam, judul, petunjuk lewati | pita 7% tinggi, teks pudar 0,9 s | CSS millar:47-57, cineCaption :3745 | nanti | |

### 1h. Suara

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal | Untuk game | Alasan singkat |
| --- | --- | --- | --- | --- |
| Angin, laut, kecipak, gemuruh, deru | bagian 2h | audioMix millar:2909, updateAudio :3063 | nanti | Rekam jadi loop WAV, volume dan filter dari rumus sama |
| Suara arus surut | 0,32 x arus / 1,6, bandpass 260 Hz | :2957, :3070 | nanti | Di web TIDAK pernah terdengar: baris pengaturnya ikut tertelan komentar di :3070 |
| Cipratan langkah | 3 lapis desir 0,55 sampai 1 s, serangan 0,07 sampai 0,12 s | sfxSplash millar:3032 | nanti | Pemilik meminta desir, bukan bunyi "tak" |
| Hantaman tersapu, gelembung | lowpass 3.500 ke 220 Hz + sinus 60 ke 30 Hz; gelembung 300 sampai 800 Hz | sfxImpact :3048, sfxBubble :3056 | nanti | |
| Teredam di bawah air | lowpass 22.000 ke 330 Hz | audioMix millar:2922 | nanti | AudioEffectLowPassFilter di bus Dunia |
| Napas dan dengung baju | bandpass 700 (hembus) / 1.400 Hz (tarik); 92 + 184 Hz | updateAudio millar:3080 | nanti | Tidak ikut teredam |
| Mesin KS-07 | noise 120 + 400 k Hz, gergaji 45 + 60 k Hz | flyAudio millar:3506 | sekarang | Sama untuk stasiun bila belum ada rekaman |
| Bip ambil barang, naik wahana, sapuan radar | 660-990 lalu 990-1.320 Hz; 220-440 Hz; 1.800-1.700 Hz | tone2 millar:3227, :3234, :3250, :3337 | nanti | |
| Lagu tema | 2 mp3 karya pemilik, acak bergiliran, J putar / jeda | themeInit millar:2981, music.js | sekarang | Dipakai semua lokasi |
| Musik dari berkas sendiri | pilih file, ulang terus | loadMusicFile millar:2992 | tidak | Fitur web, tidak lazim di Steam |
| Volume utama, lingkungan, musik | tersimpan | setVol :2677, setMusicVol :3009 | sekarang | Menu pengaturan game |

### 1i. Tampilan, kendali, mutu

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal | Untuk game | Alasan singkat |
| --- | --- | --- | --- | --- |
| HUD | misi, hitung mundur, jam planet, waktu di luar, gravitasi, kedalaman, ombak, arus, jarak shuttle, gelombang, goyangan, tampilan, mutu, FPS; diperbarui tiap 0,2 s | updateHud millar:3910 | nanti | Ringkas di game: misi, tiba dalam, dua jam; sisanya di layar data |
| Merah bila gawat | gelombang < 15 km, sisa < 60 s | updateHud millar:3912, :3920 | nanti | |
| Layar mulai | bahasa, mutu, suasana, wahana, mode, tingkat, sinematik | millar:100-135, :3945 | nanti | Pecah: pengaturan di menu utama, mode dan tingkat di layar ekspedisi |
| Panel kontrol 6 tab dan bantuan 5 tab | Misi, Waktu, Gerak, Grafik, Suara, Lainnya | LAB millar:2641, buildHelp :2692 | tidak (bentuk) | Isinya dipindah ke menu jeda / pengaturan |
| Kecepatan waktu 1 / 5 / 20 / 60x (Z) | hanya simulasi dunia, bukan gerak pemain | CONFIG.speeds :220, worldStep :3976 | nanti | Hanya Jelajah; di misi ikut mempercepat hitung mundur |
| Mutu 5 tingkat + turun otomatis | tabel bagian 3; skala 0,7 sampai 1 dulu, preset turun bila < 30 FPS lebih dari 4 s | PRESETS :229, autoPreset :1813, post.js:36 | sekarang | Sistem mutu dipakai seluruh game |
| Pasca proses | bloom ambang 1,1 kuat 0,08, exposure 0,85, ACES, saturasi 0,82 x (0,97 ; 1 ; 1,03), vinyet 0,28, butiran 0,028 | postRender millar:1720, M_COMP :1584, M_FINAL :1658 | nanti | Environment Godot + LUT; FXAA / TAA bawaan |
| Efek layar Tinggi / Sedang / Mati (P) | pengali bloom 1 / 0,5 / 0, butiran 1 / 0 / 0, vinyet 1 / 1 / 0 | POST_MODES millar:1572 | sekarang | |
| Kamera rangefinder (F) | lensa 21 sampai 90 mm, f/1,4 sampai 16, 1/4000 s sampai B, ISO 100 sampai 12.800, fokus patch, foto dan video | millar:4038-4186, camera.js | nanti | Mode foto game; perekam video tidak perlu |
| Foto bebas | sembunyikan UI, Enter simpan PNG | togglePhoto :2619, savePhoto :2630 | sekarang | Tombol F12 Steam juga ada |
| Sembunyikan HUD (H) | kelas ui-hide | millar:2759 | sekarang | |
| VR | tiap mata dirender terpisah, belok patah 30 / 45, vinyet, tinggi mata otomatis | vr.js, millar:4282-4407 | tidak | Di luar lingkup versi pertama dan GTX 1060; bila nanti, pakai OpenXR Godot |
| Bahasa ID / EN | kamus I18N | millar:260-371 | sekarang | TranslationServer, kunci = teks Indonesia |
| Layar muat dan pemanasan shader | persen + label | millarWarm :4198, warm.js | sekarang | Godot 4.4 ke atas: ubershader dan prakompilasi pipeline, tetap uji macet pertama |
| Alat ukur ?prof=1, waktu GPU | | prof.js, GPUT millar:1753 | tidak | Pakai Profiler dan Visual Profiler Godot |

### 1j. Menu utama (index.html) dan modul bersama lain

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal | Untuk game | Alasan singkat |
| --- | --- | --- | --- | --- |
| Judul dan slogan | "Interstellia", "Perjalanan dari Saturnus sampai tepi lubang hitam" | APP menu:358 | sekarang | Layar judul game |
| Peta perjalanan | 3 lingkaran foto dihubungkan lintasan putus-putus, titik putih menempuh rute 9 s; Copper (150 ; 110), Gargantua (450 ; 110), Millar (750 ; 110) di kanvas 900 x 230 | menu:210-239 | sekarang | Cocok jadi peta tujuan ekspedisi di dalam game |
| Latar berganti saat disorot | foto 26% opasitas, pudar 0,8 s, bawaan Copper | heroBg menu:680 | sekarang | Di game: latar 3D langsung |
| Warna tiap dunia | Copper #d9bd62, Gargantua #f3a55a, Millar #8fd3dc | CSS menu:11 | sekarang | Kode warna UI per lokasi |
| Tiga bagian bernomor 01 sampai 03 | judul, kalimat pancing, foto beranotasi, 4 angka, 6 fitur, daftar tombol | menu:245-349, SPOTS :421, STATS :463, FEATS :488 | tidak | Halaman promosi; teksnya bagus untuk halaman toko Steam |
| Kalkulator radius silinder | T = 2 pi akar(R / 9,81), v = akar(9,81 R), kepala lebih ringan 1,8 / R | updCopper menu:588 | nanti | Bahan papan museum / tutorial |
| Kalkulator jam Millar | tahun = jam x 7, langkah 15 menit, 0,25 sampai 24 jam | updMillar menu:601 | nanti | Bahan taklimat ekspedisi |
| Paralaks, hitung naik, gulir halus | easeOutQuart 0,7 sampai 1,6 s | menu:571-754 | tidak | Khusus halaman web |
| Kartu "segera": Penerbangan Kestrel | dermaga ke cincin Saturnus | menu:366 | nanti | Rencana pemilik yang belum dibuat di web |
| Kredit | proyek penggemar, tautan GitHub | menu:353, :393 | sekarang | Perlu teks kredit di game |
| Data orang (pejalan kaki) | 3 LOD, kulit 4 tulang, palet baju 14, celana 8, kulit 6, rambut 6 | orang:1-76 | sekarang | TIDAK dipakai Millar; hanya stasiun. Di Godot cukup glTF + AnimationPlayer, palet lewat warna instance |
| Token UI | aksen #e8b765, tinta #d9dde3, redup #8b929c, peringatan #e7806b | ui:37-43 | sekarang | Tema Godot |
| Petunjuk tombol | muncul 8 s lalu pudar 0,8 s | flash ui:14 | sekarang | |

## 2. Rumus untuk disalin

Shader lengkap dengan semua angka sudah terisi ada di Lampiran (L1 sampai L21). Bagian ini memuat rumus sisi CPU dan nilai uniform.

### 2a. Gelombang raksasa (kembaran CPU, GDScript)

```gdscript
var wave_x := 30000.0   # uWX, posisi puncak acuan (m); berkurang 125 * dt_sim
func front_x(z): return wave_x + 2500.0*sin(z*4e-5 + 1.3) + 900.0*sin(z*1.7e-4)
func wave_hz(z): return 1200.0*(0.82 + 0.18*sin(z*9e-5 + 0.4))
func wave_g(u):   # u = x - front_x(z); negatif = di depan muka
    var r := sqrt(u*u + 130.0*130.0) - 130.0
    if u < 0.0: return pow(max(1.0 - r/1300.0, 1e-6), 2.2)
    return 0.8*exp(-pow(u/800.0, 2)) + 0.2*exp(-r/4500.0)
func drawdown(u): return -0.2*exp(-pow((u + 6000.0)/6000.0, 2))
func wave_top(x, z):
    var u = x - front_x(z)
    return wave_hz(z)*wave_g(u) + drawdown(u)
func seabed(x, z): return -0.66 + 0.06*sin(0.13*x + 0.07*z) + 0.05*sin(-0.05*x + 0.21*z + 1.7) \
    + 0.03*sin(0.61*x + 0.43*z) + 0.04*sin(0.011*x + 0.4)*sin(0.013*z + 1.1)
func current_at(x, z):   # m/s ke +x
    var u = x - front_x(z)
    if u >= 0.0: return 0.0
    var s = clamp(-u/150.0, 0.0, 1.0)
    return 1.6*exp(-pow((u + 2500.0)/3500.0, 2))*s*s*(3.0 - 2.0*s)
func water_at(x, z, t): return max(drawdown(x - front_x(z)) + chop_at(x, z, t), wave_top(x, z))
func dist_foot(x, z): return front_x(z) - x - 1350.0   # jarak KAKI gelombang, dipakai HUD, misi, suara, keadaan laut
```

Condong puncak (hanya bentuk): x dikurangi 0,06 x hz(z) x exp(-((u - 40) / 320)^2). Tonjolan: L10. Arah sebenarnya di jaring: x = front_x + u - condong.

Vektor uji (z = 0): u = -1350 tinggi 1,9 ; -1000 = 89,7 ; -500 = 491,3 ; -200 = 881,7 ; 0 = 1.068,1 ; 500 = 774,2 ; 1000 = 354,9 ; 3000 = 112,8 m. Arus di u -2500 = 1,60, di -1000 = 1,33 m/s. seabed(0,0) = -0,5965 ; seabed(22,3 ; 20,1) = -0,7489 ; seabed(100 ; -50) = -0,6651. front_x(0) = wave_x + 2.408,9.

Jaring gelombang: titik u = -6000, -4500, -3300, -2500, -2000, -1750, lalu -1500 sampai 450 dengan langkah jepit(18 / akar(1 + kemiringan^2), 2, 25), lalu 450, 520, 600, 700, 820, 960, 1120, 1300, 1500, 1720, 1960, 2250, 2600, 3000, 3600, 4800, 6400, 8500, 11500, 15500, 21000, 28000, 37000, 50000 (total 168). Baris z: tanda(i) x (6 / 0,037) x (e^(0,037 |i|) - 1), i = -190..190. Atribut busur = panjang permukaan dari puncak (0 di u = 0) pada tinggi 1.092 m. Jaring digeser ke z = bulat(z_pemain / 12) x 12.

Lapis semburan [jenis, u0, u1, seed, pengali tinggi]: puncak [-30, 260, 0, 1], [40, 380, 3,1, 1,35], [130, 520, 7,7, 0,8]; kaki [-1450, -1050, 1,9, 1], [-1250, -900, 5,3, 0,7].

### 2b. Siklus gelombang, keadaan laut, goyangan

- Tiap langkah: wave_x -= 125 x dt_sim, dt_sim = dt x pengali waktu (1, 5, 20, 60).
- Bila front_x(z_p) - x_p < -60.000: wave_x += (x_p + 150.000) - front_x(z_p).
- Awal misi: wave_x += x_p + 125 x batas + 1350 - front_x(z_p) (puncak mulai 53.850 / 38.850 / 31.350 m untuk 420 / 300 / 240 s). Jelajah setelah layar hasil: puncak 30.000 m.
- Keadaan laut: d = jarak kaki (negatif dikali -2); x = 1 - jepit((d - 4000) / 116000, 0, 1); sasaran = 0,42 + 1,08 x^1,5; nilai += (sasaran - nilai) x min(1, dt_sim / 4). Contoh: 4 km 1,50 ; 38 km 1,06 ; 60 km 0,82 ; 120 km 0,42. Hs tampil = 0,35 x nilai.
- Goyangan langit: c = 1 - jepit((d - 10000) / 140000, 0, 1); sudut derajat = (0,35 + 1,4 c^2) sin(2 pi t / 40), sumbu normal(1 ; 0 ; 0,35).

### 2c. Ombak angin Gerstner (tabel tetap, hasil acak rng(7) milik web)

y = jumlah a x sin(k (dx x + dz z) - w t + ph) x keadaan_laut. Perpindahan datar: q x a x (dx ; dz) x cos(sama). Angin 25 derajat dari +x ke +z. Nilai a dan q di bawah untuk 16 gelombang (Ultra, Tinggi). Untuk preset 14 / 12 / 10 gelombang: ambil n pertama, a = a0 x 0,0875 / akar(jumlah a0^2 / 2), q = 0,72 / (k a n).

| i | dx | dz | k | a | w | ph | q | a0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.9850 | 0.1726 | 1.0713 | 0.06234 | 2.7823 | 6.1381 | 0.6738 | 6.5656 |
| 1 | 0.9316 | 0.3636 | 1.0981 | 0.04585 | 2.8438 | 2.9294 | 0.8938 | 4.8289 |
| 2 | 0.8191 | 0.5737 | 1.2449 | 0.03803 | 3.1706 | 1.6199 | 0.9505 | 4.0051 |
| 3 | 0.8997 | 0.4366 | 1.3635 | 0.04029 | 3.4231 | 1.2386 | 0.8192 | 4.2431 |
| 4 | 0.8923 | 0.4514 | 1.7084 | 0.04494 | 4.1004 | 1.8619 | 0.5862 | 4.7325 |
| 5 | 0.6865 | 0.7271 | 1.9679 | 0.02383 | 4.5570 | 1.1988 | 0.9594 | 2.5103 |
| 6 | 0.9779 | 0.2090 | 2.2899 | 0.03015 | 5.0676 | 3.4426 | 0.6519 | 3.1750 |
| 7 | 0.6095 | 0.7928 | 2.6583 | 0.02408 | 5.5868 | 3.4791 | 0.7030 | 2.5361 |
| 8 | 0.5283 | 0.8490 | 2.6783 | 0.02790 | 5.6133 | 3.9231 | 0.6021 | 2.9389 |
| 9 | 0.9854 | -0.1701 | 2.9710 | 0.01836 | 5.9830 | 1.0992 | 0.8251 | 1.9334 |
| 10 | 0.9724 | -0.2333 | 3.6665 | 0.01889 | 6.7538 | 0.5536 | 0.6498 | 1.9893 |
| 11 | 0.9467 | 0.3220 | 4.2315 | 0.01787 | 7.2995 | 2.9447 | 0.5950 | 1.8824 |
| 12 | 0.7451 | 0.6669 | 4.5175 | 0.01207 | 7.5558 | 2.0775 | 0.8254 | 1.2710 |
| 13 | 0.9864 | -0.1643 | 5.7811 | 0.00922 | 8.5771 | 5.7368 | 0.8442 | 0.9710 |
| 14 | 0.7877 | 0.6161 | 6.5231 | 0.00664 | 9.1161 | 2.1160 | 1.0387 | 0.6995 |
| 15 | 0.3672 | 0.9301 | 6.7332 | 0.01060 | 9.2626 | 3.4424 | 0.6307 | 1.1160 |

Riak halus (hanya normal, tidak ikut keadaan laut), Ultra 12, Tinggi 8, Sedang 6, Rendah 4, Hemat 2 pertama:

| i | dx | dz | k | a | w | ph |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.1264 | 0.9920 | 6.0575 | 0.01321 | 8.7821 | 0.7354 |
| 1 | 0.7008 | 0.7134 | 6.8810 | 0.01163 | 9.3642 | 5.5987 |
| 2 | 0.3178 | 0.9482 | 6.9701 | 0.01148 | 9.4248 | 3.7337 |
| 3 | 0.0124 | 0.9999 | 7.8305 | 0.01022 | 9.9911 | 3.4468 |
| 4 | 0.7317 | -0.6816 | 9.1456 | 0.00875 | 10.7983 | 3.2426 |
| 5 | 0.5615 | 0.8275 | 11.5278 | 0.00694 | 12.1235 | 3.4526 |
| 6 | -0.0102 | 0.9999 | 12.3434 | 0.00648 | 12.5450 | 3.5032 |
| 7 | 0.9642 | 0.2651 | 14.4248 | 0.00555 | 13.5616 | 4.0360 |
| 8 | 0.8470 | 0.5315 | 17.5348 | 0.00456 | 14.9522 | 1.9628 |
| 9 | 0.7376 | -0.6753 | 22.4132 | 0.00357 | 16.9047 | 0.1513 |
| 10 | 0.3282 | 0.9446 | 26.1653 | 0.00306 | 18.2649 | 3.9622 |
| 11 | 0.7507 | 0.6606 | 31.4159 | 0.00255 | 20.0138 | 3.7378 |

Pembangkit acak web (mulberry32): seed = (seed + 0x6D2B79F5) | 0; x = imul(seed ^ (seed >>> 15), 1 | seed); x = (x + imul(x ^ (x >>> 7), 61 | x)) ^ x; hasil = ((x ^ (x >>> 14)) >>> 0) / 2^32.

### 2d. Air: nilai uniform

uScat (0,092 ; 0,128 ; 0,128), uAbs (2,0 ; 1,6 ; 1,45) per m, uBed (0,32 ; 0,29 ; 0,24), uFoamC (0,95 ; 0,97 ; 0,98), uAmb dari suasana, uFogD 30.000, choppy 0,9, ambang Jacobian 0,45 (lebar 0,3), pudar buih exp(-dt / 2,5), uSssK dan uLaceK 1 (Ultra sampai Sedang), uSaltK 1 (Ultra, Tinggi), uPix = 2 tan(fov / 2) / tinggi layar. Semua warna linear. Fresnel: F = 0,02 + 0,98 (1 - nv)^5, lalu F x (1 - 0,55 F). Tinggi FFT di kaki pemain dibaca balik dari GPU 1 sampai 3 frame terlambat (probeOcean millar:965); untuk Godot lebih aman menghitung kaskade pertama atau Gerstner di CPU agar tidak ada stall.

Riak: C2 = min(0,45 ; (1,2 / 60 / sel)^2), redam 0,994, buih pudar exp(-1/60/4). Sumber [x, z, radius, tinggi, buih]: langkah [r 0,26 ; -0,03 p ; 0,75 p] + [0,1 m di depan, r 0,55 ; 0 ; 0,35 p]; saat berjalan tiap kaki [+0,14 m depan, r 0,2 ; a ; 0,03 v] dan [-0,12 m, r 0,18 ; -a ; 0,05 v], a = min(0,006 ; v dt 0,018); kaki wahana tiap 0,6 sampai 0,9 s [-0,006 x laut ; 0,12]; pecahan tiap 0,7 sampai 1,1 s [r 1,2 ; -0,005 x laut ; 0,15].

Cipratan: kecepatan = v_pemain x bawa + acak (0,3 sampai 1,3) x kuat mendatar, (1,2 sampai 3,4) x kuat ke atas; ukuran 0,012 + 0,03 r^2 m; mati saat jatuh ke air. Langkah: jumlah (25 + 45 p) dk x maks / 2500, kuat (0,5 + 0,3 dk) p, bawa 1,1, dk = min(1 ; kedalaman / 0,4). p langkah = min(1,3 ; 0,45 + 0,35 v), mendarat p = 1,6 untuk dua kaki. Mahkota: ukuran 0,75 + 0,6 dk, kuat min(1,3 ; p)(0,6 + 0,6 dk).

### 2e. Langit, suasana, Gargantua

| Uniform | Mendung (PAL 0) | Senja (PAL 1) |
| --- | --- | --- |
| kabut (haze) | 0,56 ; 0,60 ; 0,62 | 0,72 ; 0,52 ; 0,38 |
| puncak langit (zen) | 0,36 ; 0,42 ; 0,50 | 0,22 ; 0,22 ; 0,32 |
| awan terang (hi) | 0,64 ; 0,66 ; 0,68 | 0,95 ; 0,62 ; 0,40 |
| awan gelap (lo) | 0,24 ; 0,26 ; 0,29 | 0,20 ; 0,16 ; 0,18 |
| pendar Gargantua (glow) | 0,45 ; 0,40 ; 0,32 | 0,70 ; 0,46 ; 0,26 |
| cahaya rendah (warm) | 0 ; 0 ; 0 | 1,6 ; 0,8 ; 0,35 |
| ambien (amb) | 0,50 ; 0,53 ; 0,55 | 0,50 ; 0,40 ; 0,34 |

GDIR = (0,81865 ; 0,37461 ; -0,43529). Arah cahaya rendah senja = (0,88080 ; 0,06976 ; -0,46833). Jadi Gargantua ada di sisi datangnya gelombang, 28 derajat ke arah -z.
Lensa: satuan rs = 1, rin 3, rout 9, kamera di jarak D = 16,0835 rs, 6 derajat di atas bidang piringan, uGBright 3,5, waktu piringan = 1,5 x waktu, hanya arah dengan dot(d, GDIR) > 0,6 yang dijejak, AA 4 sampel di sekitar b kritis 2,598 rs. Basis kamera millar:561-571: cam = D (0 ; sin 6 ; -cos 6), fwd = -cam / D, kanan dan atas diputar 9 derajat.

### 2f. Pemain

- Mata 1,7 m di atas dasar. Arah dari WASD terhadap yaw. sasaran v = 4,2 (lari, bawaan) atau 1,5 (Shift) x maks(0,35 ; 1 - 0,9 kedalaman). v += (sasaran - v) min(1 ; dt / 0,35) hanya saat menapak. x += arus x 0,35 x dt.
- Vertikal: y += vy dt - 6,375 dt^2; vy -= 12,75 dt; mendarat: BOB.vy += vy_masuk x 0,35.
- Fase langkah += pi v dt / panjang_langkah (0,72 atau 1,25); langkah tiap kelipatan pi. Turun naik = -amp x ((1 + cos 2 fase) / 2)^0,8 + pegas; samping = 0,55 amp sin fase; guling = 0,22 amp sin fase. amp menuju 0,034 (jalan) / 0,055 (lari) dengan laju 5/s.
- Menunduk: k = smoothstep(0,30 ; 1,05 ; -pitch): mata maju 0,14 k, turun 0,05 k; lari turun 0,06.
- Mouse 0,0022 rad per piksel, pitch jalan +-1,45.
- Tersapu: mulai bila wave_top > y_mata + 0,2. Putaran awal wx 2,5 sampai 4,5, wy +-1,5, wz +-(1,5 sampai 3,5) rad/s, redam 0,4/s; kamera naik 6 m/s. Di Jelajah: kembali ke (0 ; 0), gelombang dianggap 50 km di belakang, jam planet + 400 s (0,78 tahun di luar).

### 2g. Penerbangan KS-07

```gdscript
const CLIMB=120.0; const CLIMB_BOOST=350.0; const SINK=60.0; const FWD=300.0; const FWD_BOOST=1500.0
const ACC=40.0; const VACC=70.0; const YAW_RATE=0.9; const SPOOL=2.0; const GEAR_UP=6.0
const LAND_H=4.0; const LAND_V=6.0; const CAM_DIST=20.0; const CAM_UP=5.0; const PASS_U=300.0
const PAD_DROP=1.9; const BELLY=-0.55   # ganti dengan nilai model v2
func fly(dt):
    spool = min(1.0, spool + dt/SPOOL)
    var calm = drawdown(x - front_x(z)); var in_wave = wave_top(x, z) > calm + 1.0
    water = max(calm, wave_top(x, z))
    if landed and up and spool >= 1.0: landed = false           # R atau Space
    var vt0 = 0.0 if landed else (CLIMB_BOOST if run else CLIMB) if up else (-SINK if down else 0.0)   # F turun, Shift = run
    if landed: tset = 0.0
    else:                                                          # gas BERTAHAN saat tombol dilepas
        tset = clamp(tset + (W - S)*0.55*dt, -0.35, 1.0)
        if X: tset *= exp(-4.0*dt)
    var ft = 0.0 if landed else tset*(FWD_BOOST if run and tset >= 0.0 else FWD)
    var a0 = vf; vf += clamp(ft - vf, -ACC*dt, ACC*dt); vs *= exp(-2.0*dt)   # vf maju, vs samping
    var vt = vt0 + (0.0 if landed else sin(pa)*max(0.0, vf))
    vy += clamp(vt - vy, -VACC*dt, VACC*dt)
    var pin = panah_bawah - panah_atas                             # panah atas = hidung turun
    pa = 0.0 if landed else clamp(pa + pin*0.9*dt, -0.8, 0.8)
    if pin == 0: pa *= exp(-0.5*dt)
    var yr = 0 if landed else (A or panah_kiri) - (D or panah_kanan)
    yaw_v += (yr*YAW_RATE - yaw_v)*min(1.0, dt*3.5); yaw += yaw_v*dt
    # posisi += (maju*vf + kanan*vs, vy)*dt
    var lantai = calm + (PAD_DROP if landed else max(0.9, 0.3 - BELLY))
    if not in_wave and y < lantai: y = lantai; vy = max(0.0, vy)   # gelombang tidak menahan wahana
    pitch_vis += ((a0 - vf)/dt*0.012 - pitch_vis)*min(1.0, dt*3.0)
    roll += (yaw_v/YAW_RATE*(0.12 + 0.3*min(1.0, abs(vf)/30.0)) - roll)*min(1.0, dt*3.0)
    thr = spool*(0.35 + 0.65*min(1.0, abs(vt)/CLIMB_BOOST + abs(ft)/FWD_BOOST))
    # rotasi model: x = clamp(pitch_vis, -0.35, 0.35)*0.5 + pa, y = yaw, z = roll (urutan YXZ)
    if in_wave and water > y + BELLY + 0.4: tertelan()
    elif not passed and x - front_x(z) > PASS_U: passed = true; lolos()
```

Kamera luar: mundur 20 x zoom dari arah (yaw + lookY, lookP), tinggi + 2 x zoom, tidak lebih rendah dari air + 1,5. Mata pilot v5 (0 ; 0,68 ; -1,15), menunduk tambahan +0,12 rad, getar 1,5 mm x dorongan. Kepala: geser -0,006 m per m/s2, maks 0,08 m, tau 0,15 s. Turun dari wahana: di pintu - (cos yaw ; -sin yaw) x 1 m, arah pandang tetap. Komentar kode menyebut naik 40 / 65 m/s: itu nilai lama, yang berlaku 120 / 350.

### 2h. Misi, radar, suara

- Rute = titik awal pemain -> 3 lokasi -> pintu, urutan terpendek dari 6 permutasi. Titik barang dunia: p + R(ry) x (WRECK_ITEM x 0,5), wahana dan pecahan pakai rotasi y yang sama tandanya: X = x c + z s, Z = -x s + z c.
- Radar: skala = R_layar / 250. Sudut sapuan += 2 pi dt / 2. Saat garis sapuan melewati arah sebenarnya: titik = posisi + gauss x (0,05 d + 2) di x dan z. Terang = maks(0,25 ; 1 - umur / 2). Label "~" jarak dibulatkan 10 m. Warna: belum diambil kuning (255 ; 220 ; 80), blackbox jingga (255 ; 150 ; 60) berkedip 2 Hz, sudah diambil abu, KS-07 putih. Atas radar = arah pandang.
- Suara, a = |jarak kaki|: L = 1 / (1 + (a / 8000)^1,5); angin 0,05 + 0,09 s; laut 0,12 k; gemericik (3 + 6 k) per detik; kecipak min(1 ; v / 2,2) x 0,18 (kedalaman > 0,05); gemuruh 0,95 L dengan lowpass 55 + 1500 L^2 Hz; deru 0,75 (1 - (a - 400) / 3600)^1,5 bila a < 4000. k = keadaan laut, s = (k - 0,42) / 1,08. Hembusan = 0,7 + 0,3 sin(0,65 t) sin(0,27 t + 1,1). Pan gelombang = cos(yaw) x tanda jarak, x 0,6 (gemuruh) dan 0,8 (deru). Master 0,85 x volume, kompresor -14 dB rasio 4.

### 2i. Dilatasi waktu

waktu_luar = waktu_planet x 61.362 (= 7 x 365,25 x 24). Tampilan: tahun, hari, jam dengan 1 tahun = 365,25 hari. 1 detik = 17 jam, 5 menit misi = 0,58 tahun (213 hari), 7 menit = 0,82 tahun.

### 2j. Sinematik

- Kedatangan, orbit: 0-7 s kamera jauh D = 62.000 ke 44.000 km sudut 36 derajat; 7-14 s kamera 22 m dari kapal, az 2,0 ke 2,6, el 0,42; 14-21 s ketinggian 350 - 280 u^2 km, sudut serang 0,6 rad, plasma naik 14,5 sampai 18,5 s, kamera 36 m, memutih 19 sampai 21 s.
- Kedatangan, dunia (tt = t - 21): k = 1 - (1 - tt / 10)^2 sampai 10 s; posisi 900 m di belakang titik x (1 - k); tinggi y0 + 25 + 425 (1 - k)^1,5; lalu 25 m turun smoothstep 10 sampai 14 s; putih 14,2 sampai 14,9 s; pemain muncul di samping tangga dengan pandangan yaw kapal + 0,9.
- Keberangkatan: y = y0 + 18 t + 14 t^2, kamera 30 m di belakang naik 12 + 16 t; 5 sampai 14 s orbit 60 ke 320 km; lalu jauh 44.000 + 1.200 t km dan layar hasil. Lewati = lompat ke detik 14.
- FOV orbit 50, warna cahaya (1 ; 0,78 ; 0,58) x 2,2.

## 3. Data

| Nama | Isi dan satuan | Baris |
| --- | --- | --- |
| CONFIG | semua konstanta: R, g, dil, sea, chop, fft, seaState, body, visor, walk, current, sweep, wave, garg, wobble, cloud, fogD, exposure, views, speeds | millar:169-221 |
| CONFIG.mission | levels [[nama, batas s]], rMin / rMax jarak dari kapal m, sep jarak antar lokasi m, tourMin / tourMax panjang rute m, radarR m, sweep s, err pecahan jarak, err0 m, pickR m, hold s, doorR m, wreckR radius tabrakan m, wreckScale, wreckSink m, lampR, ledR m | :3092 |
| MIS | mode 'misi' / 'jelajah', level 0..2, on, t s, limit s, sites[], order urutan terbaik, tour m, hold s, near indeks, radar, sweepA rad, blink s, pingT s, result, seed | :3096 |
| MIS.sites[i] | x, z posisi m; kind 0..2 (= jenis pecahan dan barang); got; ix, iz posisi barang; lamp, item, led simpul; ph fase kedip; blip {x, z, age} bacaan radar; ripT s | :3157-3166 |
| MIS.result | ok, why 'lolos' / 'tertelan' / 'tersapu', t s, got, alt m | :3195 |
| WRECK_ITEM | letak barang di ruang pecahan sebelum skala 0,5: (1,5 ; 0,55 ; -0,7), (-0,5 ; 0,95 ; 0,3), (0,9 ; 1,7 ; -0,3); lampu di (-1 ; 1,55 ; 0,9) | :3123, :3161 |
| SHIP | x, z, yaw, home [22,3 ; 20,1 ; -0,736], padDrop, y, belly, pads[], door | :1868-1880 |
| FLY | x y z, vx vy vz m/s, yaw, yawV, pa sudut hidung, pitch roll tampilan rad, spool 0..1, tset gas -0,35..1, thr dorongan 0..1, lookY lookP rad, view 0 luar / 1 kokpit, water m, passed, zoom | :3326 |
| P | pemain: x z y (mata), vx vz vy, yaw pitch rad, view 0..2, speed indeks pengali waktu, depth m, ground | :2557 |
| CLK / STATE | planet s, swept jeda s, white 0..1 / started, simT s, visT s | :2556, :2565 |
| SWEEP | on, t s, rx ry rz rad, wx wy wz rad/s, under 0..1 | :2566 |
| CINE | kind 'arrive' / 'depart' / 'orbit', t s, orbit, world, played, enabled | :3741 |
| Penyimpanan | lazarus.lang, lazarus.ship, lazarus.vr, lazarus.camera, millar.preset, .mode, .level, .cine, .bob, .body, .visor, .sound, .vol, .amb, .music, .musicVol, .photoKind, .labTab, .helpTab, .panelOpen | tersebar |

Tata letak tetap (m): titik awal (0 ; 0) menghadap yaw -72 derajat (hampir ke +x, ke arah gelombang), pitch +4. KS-07 di (22,3 ; 20,1), tinggi sumbu 1,200, hidung ke (0,671 ; -0,741). Tapak: (24,85 ; 17,28), (19,39 ; 20,70), (21,99 ; 23,05) radius 0,55. Pintu / kaki tangga (22,33 ; 17,16). Muncul setelah sinematik (21,59 ; 16,49).

Titik model v5 (hidung -z): pintu (-1,95 ; -0,2 ; -2,2), nosel (+-1,75 ; 0,45 ; 4,62) r 0,42, kipas (+-2,9 ; -0,3 ; 1,3) r 0,62, lampu merah (-5 ; 0,52 ; 1,3), hijau (5 ; 0,52 ; 1,3), strobo (0 ; 2,1 ; 3,9), layar MFD lebar 0,30 / 0,36 / 0,30 di x -0,47 / 0 / 0,47, tongkat (0,8 ; 0,04 ; -1,5), tuas (-0,8 ; 0,04 ; -1,45).

Pilihan wahana (pengali terhadap 2g):

| Wahana | Ukuran P x L x T | climb | fwd | acc | yaw | spool | Mata pilot |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KS-07 Kestrel (1 awak) | 10,8 x 10,1 x 4,0 | 1 | 1 | 1 | 1 | 1 | 0 ; 0,68 ; -1,15 |
| PR-11 Petrel (2) | 19 x 13,8 x 9,3 | 0,9 | 0,9 | 0,8 | 0,75 | 1,2 | 0 ; 0,68 ; -2,60 |
| GX-01 Ambang (2) | 27,5 x 9,9 x 7,5 | 0,7 | 0,7 | 0,55 | 0,5 | 1,6 | dari data blob |

Jarak kamera luar dan CAM_UP dikali maks(1 ; panjang / 10,8). spool = pengali LAMA menyala (lebih besar = lebih lambat).

Preset mutu (PRESETS millar:229):

| | Ultra | Tinggi | Sedang | Rendah | Hemat |
| --- | --- | --- | --- | --- | --- |
| Skala piksel maks | 2,0 | 1,5 | 1,25 | 1,0 | 0,85 |
| MSAA / tingkat bloom | 4 / 6 | 4 / 6 | 0 / 4 | 0 / 2 | 0 / 2 |
| Cubemap langit / langkah awan / oktaf | 512 / 48 / 5 | 384 / 32 / 4 | 256 / 0 / 5 | 192 / 0 / 5 | 128 / 0 / 4 |
| Lapis awan 2D | - | - | 2 | 1 | 1 |
| Gerstner / riak | 16 / 12 | 16 / 8 | 14 / 6 | 12 / 4 | 10 / 2 |
| Sel laut dekat / radius m | 0,35 / 70 | 0,45 / 70 | 0,6 / 72 | 0,8 / 72 | 1,0 / 70 |
| Lensa: ukuran / langkah / k langkah / oktaf | 512 / 320 / 0,04 / 5 | 384 / 240 / 0,05 / 4 | 384 / 200 / 0,06 / 4 | 256 / 150 / 0,075 / 3 | 256 / 120 / 0,085 / 3 |
| FFT N / kaskade m | 256 / 37 ; 8,3 ; 1,9 | 256 / 37 ; 6,1 | 128 / 31 ; 5,3 | 64 / 19 | tidak |
| Kaustik | ya | ya | tidak | tidak | tidak |
| Riak kaki: sel / lebar m | 256 / 32 | 256 / 32 | 128 / 24 | 64 / 16 | 64 / 16 |
| Cipratan | 4.000 | 2.500 | 1.500 | 600 | 300 |

Bawaan web = Tinggi dengan turun otomatis. FPS di GTX 1060 dari kode ini tidak diketahui; hanya ada catatan macet kompilasi 8,7 s (millar:4231).

Tombol web: WASD jalan, Shift jalan pelan, Space lompat, E ambil / naik / mendarat, M radar, V tampilan, G gelombang, Z waktu, N suasana, Q mutu, P efek layar, U suara, J musik, F kamera, R titik awal, H HUD, ` panel, ? bantuan. Terbang: R / Space naik, F turun, W / S gas, X gas nol, panah hidung dan rudder, A / D belok, Shift cepat, roda zoom, klik ganda pandangan ke depan.

Menu (menu:421-512): SPOTS = titik foto {x, y piksel gambar asli, l = label di kiri, id / en = [judul, teks]}; STATS = {v nilai, d desimal, s satuan, k kunci teks}; FEATS = [ikon, judul ID, judul EN, teks ID, teks EN]; KEYS = [tombol, ID, EN]. Angka Millar di menu: 1,3 g ; 1,2 km ; 125 m/s ; 61.362x.

## 4. Temuan di source yang perlu keputusan

1. millar:3070: pengaturan volume suara arus tertelan komentar, jadi suara arus tidak pernah terdengar. Usul: hidupkan di game sesuai rumus 0,32 x arus / 1,6.
2. Komentar usang: "M = suara" (:2904, sekarang U), naik 40 / 65 m/s (:3317, sekarang 120 / 350), "muka 400 m" dan "tebing". Ikuti angka kode, bukan komentar.
3. Pita jejak dan selubung plasma masih ada sebagai kode mati (:3638-3681), tidak ditambahkan ke adegan. Jangan dibuat.
4. R (kembali ke titik awal) dan V (drone) tetap aktif saat misi. Usul: batasi di game.
5. Pengali waktu Z ikut mempercepat batas misi, tetapi gerak pemain tidak.
6. Tidak ada menu jeda. Esc hanya melepas kursor, gelombang terus datang.

## 5. Catatan port Godot 4 (saran, bukan isi source)

- Skala 0,1 m sampai 285 km: web memakai logarithmic depth. Godot 4.3 ke atas memakai reversed Z, cukup dengan near 0,1 dan far 300.000 m; bila tepi jauh berkedip, pecah laut jauh dan gelombang. Presisi float32 aman karena pemain selalu di dekat asal.
- Kerjakan bertahap: (1) fungsi CPU 2a + mesh gelombang + langit 2D + Gerstner, (2) misi radar dengan aset pecahan, (3) terbang + layar MFD, (4) FFT, riak, buih renda, (5) orbit dan sinematik.
- Shader L1 sampai L16 hampir sama dengan bahasa shader Godot: ganti uCam dengan CAMERA_POSITION_WORLD, texture2D dengan texture, tulis hasil ke EMISSION dengan render_mode unshaded bila ingin tampilan sama persis web, atau pakai ALBEDO / ROUGHNESS / NORMAL bila memakai cahaya Godot.
- Langit: pantulan air di web mengambil cubemap langit. Di Godot pakai radiance dari `sky` shader, atau render cubemap sendiri 256 sampai 384.
- Anggaran segitiga preset Tinggi: laut 198 ribu + 97 ribu, gelombang 127 ribu, jadi 0,42 juta tanpa wahana.

## 6. Cakupan baca

| Berkas | Dibaca penuh, berurutan | Dibaca cepat / tidak dibaca |
| --- | --- | --- |
| experiences/millar/index.html (4.413) | 1-270, 344-4413 | 271-343 kamus terjemahan (dibuka semua, dibaca cepat) |
| index.html (757) | 1-757 | teks EN 395-418 dan 421-507 dibaca cepat |
| shared/kestrel.js (687) | 1-687 | bagian buildV3 122-289 dibaca cepat (tidak dipakai Millar kecuali kaki GX-01) |
| shared/orang_data.js (76) | 1-76 | |
| shared/vr.js (498) | 1-498 | jalur WebGL mentah 412-497 dibaca cepat (khusus Gargantua) |
| shared/prof.js (139), warm.js (68), ui.js (47) | semua | |
| Di luar daftar tugas, karena dimuat Millar | armada.js 1-110, music.js 1-49, post.js 1-211 | camera.js hanya 1-300 dari 741; petrel.js hanya 1-60 dan 180-210 (sebagian baris terpotong); ui.css, gx01.data.js, detail.html, prototipe.html, docs/millar tidak dibaca |

Tidak ada bagian yang dijalankan di browser atau Godot. Vektor uji, tabel Gerstner, jumlah segitiga, koordinat kaki, dan nilai D dihitung ulang dengan Node dari rumus yang disalin. Lampiran diambil otomatis dari source dengan angka CONFIG terisi, belum dikompilasi.

## Lampiran: shader persis dengan angka terisi

NW / NM = jumlah gelombang Gerstner / riak, NC = jumlah kaskade, NEAR = laut dekat, RIP = riak. Baris `#include` khusus three.js (depth log) sudah dibuang. L18 memakai fungsi oh() dan ovn() yang ada di L19 dan hasil gMainOrig = main() di L17.

### L1. Blok COMMON: gelombang raksasa, dasar laut, arus, Gerstner, shading air
Asal: millar:442-551

```glsl
uniform float uT, uR, uWX, uWH, uLean, uFogD, uPix, uChopK;
uniform vec3 uCam, uAmb, uScat, uAbs, uBed, uFoamC;
uniform samplerCube uSky; uniform mat3 uWob;
uniform float uSssK, uLaceK, uSaltK; uniform vec3 uSssL;
float seaCrest = 0.0;                                   // V4 M1: 0..1 puncak ombak tipis (diisi shader laut dekat sebelum seaShadeS; lainnya 0)
uniform vec4 uWA[16], uWB[16], uMA[12], uMB[12];
float frontX(float z) { return uWX + 2500.0 * sin(z * 4.0e-5 + 1.3) + 900.0 * sin(z * 1.7e-4); }
float waveHz(float z) { return uWH * (0.82 + 0.18 * sin(z * 9.0e-5 + 0.4)); }
float waveG(float u) {                                  // M5e: tembok tebal (kembaran JS: waveG)
  float r = sqrt(u * u + 16900.0) - 130.0;
  if (u < 0.0) return pow(max(1.0 - r / 1300.0, 1e-6), 2.200);
  float k = u / 800.0; return 0.800 * exp(-k * k) + 0.200 * exp(-r / 4500.0);
}
float drawdown(float u) { float k = (u + 6000.0) / 6000.0; return -0.20 * exp(-k * k); }
// Arus air surut (m/s) ke arah gelombang (+x): paling kuat sekitar 2,5 km di depan muka
float currentAt(vec2 p) { float u = p.x - frontX(p.y); if (u >= 0.0) return 0.0; float k = (u + 2500.0) / 3500.0; return 1.60 * exp(-k * k) * smoothstep(0.0, 150.0, -u); }
float seabed(vec2 p) {
  return -0.66 + 0.06 * sin(0.13 * p.x + 0.07 * p.y) + 0.05 * sin(-0.05 * p.x + 0.21 * p.y + 1.7)
    + 0.03 * sin(0.61 * p.x + 0.43 * p.y) + 0.04 * sin(0.011 * p.x + 0.4) * sin(0.013 * p.y + 1.1);
}
float curveDrop(vec3 w) { vec2 d = w.xz - uCam.xz; return dot(d, d) / (2.0 * uR); }
float h12(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float vn2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h12(i), h12(i + vec2(1.0, 0.0)), f.x), mix(h12(i + vec2(0.0, 1.0)), h12(i + vec2(1.0, 1.0)), f.x), f.y); }
vec3 skyL(vec3 d) { return texture(uSky, uWob * d).rgb; }      // texture(): juga sah di vertex shader (textureCube hanya di fragment)
// Perpindahan Gerstner (titik grid), gelombang lebih pendek dari 3 sel dibuang agar tidak aliasing
vec3 gerstner(vec2 p, float t, float fade, float cell) {
  vec3 o = vec3(0.0);
  for (int i = 0; i < NW; i++) {
    vec4 A = uWA[i], B = uWB[i];
    float f = fade * (1.0 - smoothstep(1.0, 2.0, A.z * cell));
    float th = A.z * dot(A.xy, p) - B.x * t + B.y, s = sin(th), c = cos(th);
    o += vec3(B.z * A.w * A.x * c, A.w * uChopK * s, B.z * A.w * A.y * c) * f;   // uChopK: keadaan laut (tinggi saja)
  }
  return o;
}
// Normal per piksel dari semua gelombang + riak halus; gelombang di bawah ukuran piksel diredam. J = Jacobian (buih bila kecil)
vec3 chopNormal(vec2 p, float t, float foot, out float J) {
  float nx = 0.0, nz = 0.0, ny = 1.0; J = 1.0;
  for (int i = 0; i < NW; i++) {
    vec4 A = uWA[i], B = uWB[i];
    float th = A.z * dot(A.xy, p) - B.x * t + B.y, s = sin(th), c = cos(th);
    float wa = A.z * A.w * uChopK * (1.0 - smoothstep(0.35, 1.2, A.z * foot));
    nx -= A.x * wa * c; nz -= A.y * wa * c; ny -= B.z * wa * s; J -= B.z * wa * s;
  }
  for (int i = 0; i < NM; i++) {
    vec4 A = uMA[i], B = uMB[i];
    float th = A.z * dot(A.xy, p) - B.x * t + B.y;
    float wa = A.z * A.w * (1.0 - smoothstep(0.35, 1.2, A.z * foot));
    float c = cos(th); nx -= A.x * wa * c; nz -= A.y * wa * c;
  }
  return normalize(vec3(nx, max(ny, 0.05), nz));     // ny >= 1 - q > 0: tidak pernah vektor nol
}
// Shading air: pantulan langit (cubemap), Fresnel, dasar laut samar lewat air keruh, buih, kabut ke warna cakrawala
// Bayangan Gargantua: 1 = terang, 0 = terhalang. Ortografik (w = 1), PCF 3x3, melebar saat mendung (uShSoft)
uniform sampler2D uShTex; uniform mat4 uShM; uniform float uShK, uShPx, uShSoft, uShD;
float shadowAt(vec3 w, float biasM) {                    // biasM: toleransi kedalaman (m); penerima yang bukan penghalang cukup kecil
  if (uShK <= 0.0) return 1.0;
  vec3 p = (uShM * vec4(w, 1.0)).xyz * 0.5 + 0.5;
  if (p.x <= 0.0 || p.x >= 1.0 || p.y <= 0.0 || p.y >= 1.0 || p.z >= 1.0) return 1.0;
  // 8 sampel cakram Vogel, diputar acak per sel 1 cm (bukan kisi 3x3: salinan bergaris pada benda tipis seperti kaki)
  float s = 0.0, rr = uShPx * uShSoft * 1.8, a0 = fract(sin(dot(floor(w.xz * 100.0), vec2(12.9898, 78.233))) * 43758.5453) * 6.2832;
  for (int i = 0; i < 8; i++) {
    float an = a0 + float(i) * 2.39996, rad = sqrt((float(i) + 0.5) / 8.0) * rr;
    s += step(p.z - biasM * uShD, texture(uShTex, p.xy + vec2(cos(an), sin(an)) * rad).r);
  }
  vec2 e = min(p.xy, 1.0 - p.xy);
  return mix(1.0, s / 8.0, smoothstep(0.0, 0.06, min(e.x, e.y)));
}
vec3 seaShadeS(vec3 r, vec3 n, float depth, float foam, vec2 P, float caust, float sh) {   // caust: pengali cahaya di dasar (kaustik); sh: bayangan
  // Kedalaman dijepit: dengan MSAA, varying di tepi segitiga kecil (cakrawala) bisa diekstrapolasi negatif -> exp() meledak
  depth = clamp(depth, 0.03, 100.0);
  float dist = max(length(r), 1e-3); vec3 V = -r / dist;
  float nv = clamp(dot(n, V), 0.0, 1.0);
  vec3 R = reflect(-V, n); R.y = max(R.y, 0.004); R = normalize(R);
  vec3 env = skyL(R);
  float F = 0.02 + 0.98 * pow(1.0 - nv, 5.0);
  // M7: riak lebih kecil dari piksel menutupi sebagian sisi miring (masking): pantulan langit mendung di lereng ombak
  // tidak lagi seputih langit, laut terlihat gelap dan tenang seperti laut mendung sungguhan
  F *= 1.0 - 0.55 * F;
  float cosT = sqrt(max(1.0 - (1.0 - nv * nv) / 1.777, 0.05));
  vec3 tr = exp(-uAbs * (depth / cosT));
  float bn = vn2(P * 0.35) * 0.6 + vn2(P * 1.7) * 0.4;
  float lit = mix(1.0, sh, uShK);                                                // bagian cahaya langsung Gargantua yang terhalang
  vec3 bed = uBed * (0.85 + 0.3 * bn) * uAmb * exp(-uAbs * depth) * mix(1.0, caust, sh) * lit;   // cahaya turun sampai dasar lalu naik lagi; kaustik hanya di bagian terang
  vec3 body = bed * tr + uScat * uAmb * (1.0 - tr) * mix(1.0, lit, 0.6);
  vec3 c = mix(body, env, F);
  // V4 M1: cahaya menembus puncak ombak tipis (hijau-biru): kuat bila penonton menghadap cahaya Gargantua di balik ombak,
  // sedikit dari langit sekitar. Hanya bagian air (bukan pantulan, bukan buih)
  if (seaCrest > 0.0 && uSssK > 0.0) {
    vec3 Lt = uSssL + n * 0.35; Lt *= inversesqrt(max(dot(Lt, Lt), 1e-6));
    float bk = clamp(dot(V, -Lt), 0.0, 1.0); bk *= bk; bk *= bk;
    float th = seaCrest * smoothstep(0.04, 0.22, 1.0 - n.y);           // hanya muka curam dekat puncak (bagian air yang tipis)
    c += vec3(0.05, 0.40, 0.34) * uAmb * (0.07 + 1.6 * bk * uShK * lit) * th * uSssK * (1.0 - F);
  }
  c = mix(c, uFoamC * uAmb * mix(1.0, lit, 0.7), clamp(foam, 0.0, 1.0));
  vec3 hd = normalize(vec3(-V.x, 0.02, -V.z));
  // V4 M3: kabut garam di atas permukaan: lebih rapat saat ombak angin kuat (keadaan laut) dan dalam 600 m dari gelombang
  // raksasa (semburan), warnanya lebih putih (butir garam menghamburkan cahaya sekitar). 0 = kabut lama persis
  float fd = uFogD; vec3 fc = skyL(hd);
  if (uSaltK > 0.0) {
    float wn = exp(-abs(P.x - frontX(P.y)) / 600.0);
    fd /= 1.0 + uSaltK * (0.35 * uChopK + 1.2 * wn);
    fc = mix(fc, uAmb * vec3(0.92, 0.95, 0.97), 0.25 * uSaltK);
  }
  return mix(c, fc, 1.0 - exp(-dist / fd));
}
vec3 seaShade(vec3 r, vec3 n, float depth, float foam, vec2 P, float caust) { return seaShadeS(r, n, depth, foam, P, caust, 1.0); }
```

### L2. Spektrum FFT (CPU)
Asal: millar:884-909

```js
function oceanSpectrum(N, Ls) {
  const C = CONFIG.chop, wind = C.dir * DEG, kp = 2 * Math.PI / C.peak, kcap = 2 * Math.PI / 0.06, r = rng(11);
  const gauss = () => { let u = 0; while (u === 0) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()); };
  const lo = Ls.map((L, c) => (c === 0 ? 0 : 2 * Math.PI / L * 6)), raw = []; let sum = 0;
  Ls.forEach((L, c) => {
    const hi = c + 1 < Ls.length ? lo[c + 1] : Infinity, dk = 2 * Math.PI / L, h = new Float32Array(N * N * 2);
    for (let m = 0; m < N; m++) for (let n = 0; n < N; n++) {
      const kx = (n < N / 2 ? n : n - N) * dk, kz = (m < N / 2 ? m : m - N) * dk, k = Math.hypot(kx, kz);
      if (k <= lo[c] || k >= hi || k === 0) continue;
      const cth = Math.cos(Math.atan2(kz, kx) - wind), spread = cth > 0 ? cth * cth : 0.06 * cth * cth;
      const psi = Math.exp(-1.25 * (kp / k) ** 4) / k ** 4 * spread * Math.exp(-((k / kcap) ** 2));
      const amp = Math.sqrt(psi * dk * dk / 2), i = (m * N + n) * 2;
      h[i] = gauss() * amp; h[i + 1] = gauss() * amp; sum += h[i] * h[i] + h[i + 1] * h[i + 1];
    }
    raw.push(h);
  });
  const sc = Math.sqrt((C.Hs / 4) ** 2 / (2 * sum));                // ragam h(x) = 2 sum |h0|^2  ->  Hs = 4 sigma
  return raw.map((h) => {
    const d = new Float32Array(N * N * 4);
    for (let m = 0; m < N; m++) for (let n = 0; n < N; n++) {
      const i = (m * N + n) * 2, j = (((N - m) % N) * N + (N - n) % N) * 2, o = (m * N + n) * 4;
      d[o] = h[i] * sc; d[o + 1] = h[i + 1] * sc; d[o + 2] = h[j] * sc; d[o + 3] = -h[j + 1] * sc;   // h0(k), conj(h0(-k))
    }
    return d;
  });
}
```

### L3. FFT: evolusi spektrum
Asal: millar:835-851

```glsl
  uniform sampler2D tH0; uniform float uL, uN, uT, uG, uD;
  layout(location = 0) out vec4 oA; layout(location = 1) out vec4 oB;
  void main() {
    vec2 id = floor(gl_FragCoord.xy);
    vec2 nn = vec2(id.x < uN * 0.5 ? id.x : id.x - uN, id.y < uN * 0.5 ? id.y : id.y - uN);
    vec2 k = nn * 6.28318530718 / uL; float kl = length(k);
    vec4 h0 = texelFetch(tH0, ivec2(id), 0);
    float ph = sqrt(uG * kl * tanh(min(kl * uD, 20.0))) * uT;     // dispersi air dangkal
    vec2 e = vec2(cos(ph), sin(ph));
    vec2 h = cm(h0.xy, e) + cm(h0.zw, vec2(e.x, -e.y));
    vec2 kn = kl > 1e-6 ? k / kl : vec2(0.0);
    vec2 dx = ci(h) * kn.x, dz = ci(h) * kn.y, sx = ci(h) * k.x, sz = ci(h) * k.y;
    vec2 jxx = -h * (k.x * kn.x), jzz = -h * (k.y * kn.y), jxz = -h * (k.x * kn.y);
    oA = vec4(h + ci(dx), dz + ci(sx));                           // Z = P + iQ: IFFT memberi P dan Q riil sekaligus
    oB = vec4(sz + ci(jxx), jzz + ci(jxz));
  }
```

### L4. FFT: tahap Stockham radix-2
Asal: millar:852-865

```glsl
  uniform sampler2D tA, tB; uniform int uQ, uHoriz, uN;
  layout(location = 0) out vec4 oA; layout(location = 1) out vec4 oB;
  void main() {                                                   // satu tahap Stockham radix-2, tanda + (IFFT tanpa normalisasi)
    ivec2 p = ivec2(gl_FragCoord.xy);
    int i = uHoriz == 1 ? p.x : p.y, Ls = 1 << uQ;
    int b = (i >> uQ) & 1, k = i & (Ls - 1), t = ((i >> (uQ + 1)) << uQ) + k;
    ivec2 p0 = uHoriz == 1 ? ivec2(t, p.y) : ivec2(p.x, t), p1 = uHoriz == 1 ? ivec2(t + uN / 2, p.y) : ivec2(p.x, t + uN / 2);
    float ang = 3.14159265359 * float(k) / float(Ls), s = b == 1 ? -1.0 : 1.0;
    vec2 w = vec2(cos(ang), sin(ang));
    vec4 a0 = texelFetch(tA, p0, 0), a1 = texelFetch(tA, p1, 0), b0 = texelFetch(tB, p0, 0), b1 = texelFetch(tB, p1, 0);
    oA = vec4(a0.xy + s * cm(a1.xy, w), a0.zw + s * cm(a1.zw, w));
    oB = vec4(b0.xy + s * cm(b1.xy, w), b0.zw + s * cm(b1.zw, w));
  }
```

### L5. FFT: perpindahan, Jacobian, kemiringan
Asal: millar:866-875

```glsl
  uniform sampler2D tA, tB; uniform float uLam, uAmp;
  layout(location = 0) out vec4 oD; layout(location = 1) out vec4 oS;
  void main() {
    ivec2 p = ivec2(gl_FragCoord.xy);
    vec4 A = texelFetch(tA, p, 0) * uAmp, B = texelFetch(tB, p, 0) * uAmp;   // A = (h, Dx, Dz, dh/dx), B = (dh/dz, Jxx, Jzz, Jxz); uAmp = keadaan laut
    float jxx = 1.0 + uLam * B.y, jzz = 1.0 + uLam * B.z, jxz = uLam * B.w;
    oD = vec4(uLam * A.y, A.x, uLam * A.z, jxx * jzz - jxz * jxz);
    oS = vec4(A.w, B.x, 0.0, 1.0);
  }
```

### L6. FFT: buih menumpuk dan memudar
Asal: millar:876-883

```glsl
  uniform sampler2D tD, tPrev; uniform float uDecay, uJ;
  layout(location = 0) out vec4 oF;
  void main() {
    ivec2 p = ivec2(gl_FragCoord.xy);
    float gen = smoothstep(uJ, uJ - 0.3, texelFetch(tD, p, 0).w);        // lipatan ombak (Jacobian kecil) = buih baru
    oF = vec4(max(texelFetch(tPrev, p, 0).r * uDecay, gen), 0.0, 0.0, 1.0);
  }
```

### L7. Blok FFT_GLSL: sampel kaskade, variasi makro, ombak panjang
Asal: millar:1188-1250

```glsl
uniform sampler2D tD0, tD1, tD2, tS0, tS1, tS2, tFoam;
uniform vec3 uLc, uTexel; uniform float uFoamJ, uCaustK, uMacroK;
// M5a-2: kaskade 2 dan 3 diputar 0.61 dan 1.37 rad terhadap kaskade 1 (x uMacroK; 0 = seperti dulu), supaya pola
// gabungan tidak berulang tiap petak 37 m. Vektor (perpindahan datar, kemiringan) diputar balik ke ruang dunia.
vec2 cRot(vec2 p, float a) { float c = cos(a), s = sin(a); return vec2(c * p.x - s * p.y, s * p.x + c * p.y); }
vec3 fftDisp(vec2 p, float cell) {                    // perpindahan di titik grid, mip dipilih dari ukuran sel (tanpa aliasing)
  vec3 o = textureLod(tD0, p / uLc.x, max(0.0, log2(2.0 * cell / uTexel.x))).xyz;
#if NC > 1
  { float a = 0.61 * uMacroK; vec3 d = textureLod(tD1, cRot(p, a) / uLc.y, max(0.0, log2(2.0 * cell / uTexel.y))).xyz; d.xz = cRot(d.xz, -a); o += d; }
#endif
#if NC > 2
  { float a = 1.37 * uMacroK; vec3 d = textureLod(tD2, cRot(p, a) / uLc.z, max(0.0, log2(2.0 * cell / uTexel.z))).xyz; d.xz = cRot(d.xz, -a); o += d; }
#endif
  return o;
}
float fftBm(vec2 p, float far) { return smoothstep(0.3, 0.7, vn2(p / 90.0 + vec2(4.3, 1.7))) * uMacroK * far; }
vec2 fftQ(vec2 p) { return (cRot(p, 2.2) + vec2(13.7, 29.1)) / uLc.x; }   // salinan kaskade utama yang diputar dan digeser
vec2 fftSlope(vec2 p, float far, out float J) {       // kemiringan total dan Jacobian gabungan (1 - jumlah kompresi tiap kaskade)
  vec2 s = texture(tS0, p / uLc.x).xy; float jd = 1.0 - texture(tD0, p / uLc.x).w;
  // M5a-2: kaskade utama (petak 37 m) dicampur dengan salinannya yang diputar dan digeser, topeng noise sekitar 90 m, hanya di
  // luar 35-90 m dari kamera (dekat: shading tetap cocok dengan geometri). Dinormalkan agar kekuatan ombak tidak turun di
  // daerah campuran. Hanya shading: tinggi air (fftDisp, probeOcean) tidak berubah.
  float bm = fftBm(p, far);
  if (bm > 0.001) {
    vec2 q = fftQ(p);
    float nrm = inversesqrt(bm * bm + (1.0 - bm) * (1.0 - bm));
    s = mix(s, cRot(texture(tS0, q).xy, -2.2), bm) * nrm; jd = mix(jd, 1.0 - texture(tD0, q).w, bm) * nrm;
  }
#if NC > 1
  { float a = 0.61 * uMacroK; vec2 q = cRot(p, a) / uLc.y; s += cRot(texture(tS1, q).xy, -a); jd += 1.0 - texture(tD1, q).w; }
#endif
#if NC > 2
  { float a = 1.37 * uMacroK; vec2 q = cRot(p, a) / uLc.z; s += cRot(texture(tS2, q).xy, -a); jd += 1.0 - texture(tD2, q).w; }
#endif
  J = 1.0 - jd;
  return s;
}
// M5a-2: variasi makro 260-1.350 m (x = kekuatan ombak, y = bercak buih) dan ombak panjang 75-185 m (hanya di normal,
// tidak mengubah tinggi air sehingga fisika pemain dan kembaran JS tetap sama)
vec2 seaMacro(vec2 p) {
  float a = vn2(p / 420.0 + vec2(uT * 0.004, 1.3)) * 0.6 + vn2(p / 1350.0 + vec2(3.7, 0.0)) * 0.4;
  float b = vn2(p / 260.0 + vec2(7.1, uT * 0.006)) * 0.55 + vn2(p / 900.0 + vec2(1.9, 5.2)) * 0.45;
  return vec2(a, b);
}
vec2 swellS(vec2 p) {
  const vec2 d1 = vec2(0.80, 0.60), d2 = vec2(0.96, -0.28), d3 = vec2(0.45, 0.89);
  return d1 * cos(dot(p, d1) * 0.052 - uT * 0.13) * 0.012 + d2 * cos(dot(p, d2) * 0.081 - uT * 0.20 + 1.7) * 0.009
       + d3 * cos(dot(p, d3) * 0.034 - uT * 0.085 + 4.1) * 0.011;
}
// Kemiringan permukaan (FFT atau Gerstner) di p; dist = jarak ke kamera (untuk meredam ombak di bawah ukuran piksel)
vec2 surfS(vec2 p, float dist, out float J) {
#if FFT
  return fftSlope(p, smoothstep(35.0, 90.0, dist), J);
#else
  vec3 n = chopNormal(p, uT, dist * uPix, J); return -n.xz / max(n.y, 0.05);
#endif
}
float lapS(sampler2D t, vec2 p, float L, float e) {   // laplasian tinggi = divergensi kemiringan (beda pusat)
  vec2 u = p / L, d = vec2(e / L, 0.0);
  return (texture(t, u + d.xy).x - texture(t, u - d.xy).x + texture(t, u + d.yx).y - texture(t, u - d.yx).y) / (2.0 * e);
}
```

### L8. Laut: vertex
Asal: millar:1259-1279

```glsl
// ... sisipkan blok COMMON
// ... sisipkan blok FFT_GLSL
      uniform vec3 uOff; uniform float uCell, uNearR;
      varying vec3 vR; varying vec2 vP; varying float vDepth, vH;
      void main() {
        vec3 w = vec3(position.x + uOff.x, 0.0, position.z + uOff.z);
      #if NEAR
        float fade = 1.0 - smoothstep(uNearR * 0.45, uNearR * 0.9, length(w.xz - uCam.xz));
      #if FFT
        w += fftDisp(w.xz, uCell) * fade;
      #else
        w += gerstner(w.xz, uT, fade, uCell);
      #endif
      #endif
        vH = w.y;                                                            // V4 M1: tinggi ombak di atas muka rata-rata (m)
        w.y += drawdown(w.x - frontX(w.z));
        vP = w.xz; vDepth = max(w.y - seabed(w.xz), 0.03);
        w.y -= curveDrop(w);
        vR = w - uCam;
        gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.0);
              }
```

### L9. Laut: fragment (buih, renda, kaustik, arus, garis air kaki)
Asal: millar:1280-1377

```glsl
// ... sisipkan blok COMMON
// ... sisipkan blok FFT_GLSL
      uniform float uNearR;
      uniform sampler2D tRip; uniform vec2 uRipO; uniform float uRipS, uRipTx;
      uniform vec4 uLegs; uniform float uLegK; uniform vec2 uLegV;
      varying vec3 vR; varying vec2 vP; varying float vDepth, vH;
      // V4 M2: jaring buih tua. Jarak ke tepi sel Voronoi (sel ~0,3 m, memanjang searah angin): buih baru menutup penuh,
      // makin tua makin tipis menjadi garis-garis renda di tepi sel (umur dari nilai buih sisa: r = exp(-umur / tau))
      vec2 laceH(vec2 c) { return fract(sin(vec2(dot(c, vec2(127.1, 311.7)), dot(c, vec2(269.5, 183.3)))) * 43758.5453); }
      float laceEdge(vec2 p) {
        vec2 i = floor(p), f = p - i; float d1 = 8.0, d2 = 8.0;
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
          vec2 o = vec2(float(x), float(y)), r = o + laceH(i + o) * 0.85 - f; float d = dot(r, r);
          if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d;
        }
        return sqrt(d2) - sqrt(d1);
      }
      float foamAge(float stay, vec2 P, float dist) {
        if (uLaceK <= 0.0 || stay <= 0.001) return stay;
        float k = uLaceK * (1.0 - smoothstep(25.0, 60.0, dist));          // jauh: rata seperti dulu (pola lebih kecil dari piksel)
        if (k <= 0.0) return stay;
        const float WD = 0.4363;
        vec2 q = vec2(dot(P, vec2(cos(WD), sin(WD))) * 0.55, dot(P, vec2(-sin(WD), cos(WD)))) * 2.2;
        float e = laceEdge(q) + 0.35 * laceEdge(q * 2.7 + 7.3);             // jaring besar + gelembung kecil
        float w = mix(0.04, 0.9, smoothstep(0.15, 0.8, stay));              // tebal garis: tua tipis, baru penuh
        float web = 1.0 - smoothstep(w * 0.6, w, e);
        return mix(stay, max(web, 0.0) * mix(0.55, 1.0, stay), k);
      }
      void main() {
              #if NEAR
        if (length(vR.xz) > uNearR) discard;
      #endif
        float dist = length(vR), J, caust = 1.0;
        vec2 rs = vec2(0.0); float rf = 0.0;
      #if RIP
        // Riak dan buih jejak dari simulasi di sekitar kaki
        vec2 ru = (vP - uRipO) / uRipS + 0.5;
        if (all(greaterThan(ru, vec2(0.002))) && all(lessThan(ru, vec2(0.998)))) {
          float e = uRipTx / uRipS;
          rs = vec2(texture(tRip, ru + vec2(e, 0.0)).x - texture(tRip, ru - vec2(e, 0.0)).x,
                    texture(tRip, ru + vec2(0.0, e)).x - texture(tRip, ru - vec2(0.0, e)).x) / (2.0 * uRipTx);
          rf = texture(tRip, ru).z;
        }
      #endif
        // Arus air surut: pola ombak terbawa ke arah gelombang (peta aliran dua fase agar tidak meregang)
        float cur = currentAt(vP), J1, J2;
        vec2 sO;
        if (cur > 0.03) {
          float c1 = fract(uT / 8.0), c2 = fract(uT / 8.0 + 0.5), w1 = 1.0 - abs(2.0 * c1 - 1.0);
          vec2 s1 = surfS(vP - vec2(cur * c1 * 8.0, 0.0), dist, J1), s2 = surfS(vP - vec2(cur * c2 * 8.0, 0.0), dist, J2);
          sO = mix(s2, s1, w1); J = mix(J2, J1, w1);
        } else sO = surfS(vP, dist, J);
        vec2 mc = seaMacro(vP);                                                // M5a-2: bercak ombak kuat/lemah + ombak panjang
        sO = sO * mix(1.0, 0.5 + 0.95 * mc.x, uMacroK) + swellS(vP) * (0.2 + 1.3 * mc.y * mc.x) * uMacroK;   // ombak panjang menguat-melemah per bercak
        // garis buih memanjang searah arus
        float curF = cur > 0.03 ? smoothstep(0.62, 0.82, vn2(vec2((vP.x - uT * cur) * 0.07, vP.y * 0.8))) * smoothstep(0.1, 1.60, cur) * 0.5 : 0.0;
      #if FFT
        vec2 s = sO + rs;
        vec3 n = normalize(vec3(-s.x, 1.0, -s.y));
        float inst = smoothstep(uFoamJ, uFoamJ - 0.3, J), stay = texture(tFoam, vP / uLc.x).r;   // buih baru + buih sisa yang memudar
        { float bmF = fftBm(vP, smoothstep(35.0, 90.0, dist)); if (bmF > 0.001) stay = mix(stay, texture(tFoam, fftQ(vP)).r, bmF); }   // M5a-2: buih sisa ikut dicampur
        stay = foamAge(stay, vP, dist);                                    // V4 M2
        float foam = clamp(max(max(max(inst, stay * 0.55), rf), curF), 0.0, 1.0) * (0.55 + 0.45 * vn2(vP * 3.1)) * 0.8;
      #if CAUST
        // Kaustik: permukaan cembung memfokuskan cahaya ke dasar (1 / (1 + d x laplasian)); kuat saat langit cerah
        float lap = lapS(tS0, vP, uLc.x, uTexel.x * 1.5);
      #if NC > 1
        lap += lapS(tS1, cRot(vP, 0.61 * uMacroK), uLc.y, uTexel.y * 1.5);   // laplasian tidak berubah oleh putaran
      #endif
        // bentuk halus exp(-k d lap) dijepit lembut (dulu 1/x dijepit keras -> petak bertepi tajam)
        caust = mix(1.0, exp(1.1 * tanh(-0.35 * clamp(vDepth, 0.03, 2.0) * lap)), uCaustK * (1.0 - smoothstep(20.0, 120.0, dist)));
      #endif
      #else
        vec3 n = normalize(vec3(-sO.x - rs.x, 1.0, -sO.y - rs.y));
        float foam = max(max(smoothstep(0.5, 0.28, J) * 0.7, rf), curF) * (0.6 + 0.4 * vn2(vP * 2.3));
      #endif
        // M5a-2: buih berkelompok dalam bercak (bukan rata di mana-mana) dan menipis dengan jarak; buih jejak kaki tetap
        foam = max(foam * mix(1.0, (0.25 + 1.1 * smoothstep(0.32, 0.78, mc.y)) * (1.0 - 0.6 * smoothstep(90.0, 900.0, dist)), uMacroK), rf * 0.7);
      #if NEAR
        // M6c: busa garis air melingkari kaki tubuh (tepi dalam di dalam kaki: tertutup kaki, tanpa celah air), menumpuk di depan arah gerak
        if (uLegK > 0.0) {
          float sp = length(uLegV), wv = min(sp / 4.0, 1.0); vec2 dv = sp > 0.05 ? uLegV / sp : vec2(0.0);
          for (int i = 0; i < 2; i++) {
            vec2 e = vP - (i == 0 ? uLegs.xy : uLegs.zw); float d = length(e);
            if (d > 0.4) continue;
            float fr = d > 1e-4 ? max(dot(e / d, dv), 0.0) : 0.0, wd = 0.04 + 0.11 * wv * (0.5 + fr);
            float ring = smoothstep(0.03, 0.06, d) * (1.0 - smoothstep(0.06 + wd * 0.4, 0.06 + wd, d));
            foam = max(foam, ring * uLegK * (0.55 + 0.45 * vn2(vP * 18.0 + vec2(uT * 1.7, -uT * 1.3))));
          }
        }
        float shd = shadowAt(vec3(vP.x, seabed(vP), vP.y), 0.03);
        // V4 M1: puncak = tinggi di atas muka rata-rata relatif ke amplitudo ombak (Hs / 2 x keadaan laut), memudar dengan jarak
        seaCrest = smoothstep(0.15, 0.9, vH / (0.175 * max(uChopK, 0.2))) * (1.0 - smoothstep(30.0, uNearR, dist));
      #else
        float shd = 1.0;
      #endif
        gl_FragColor = vec4(seaShadeS(vR, n, vDepth, foam, vP, caust, shd), 1.0);
      }
```

### L10. Blok WAVE_VS dan vertex gelombang raksasa
Asal: millar:1427-1465

```glsl
  uniform vec3 uOff;
  float waveY(float u, float z, out float hw) {
    hw = waveHz(z) * waveG(u);
    return hw + drawdown(u) - 3.0 * (1.0 - smoothstep(0.5, 3.0, hw));
  }
  float waveLean(float u, float z) { float k = (u - 40.0) / 320.0; return uLean * waveHz(z) * exp(-k * k); }   // puncak sedikit condong ke depan
  vec3 wavePos(float u, float z, out float hw) { return vec3(frontX(z) + u - waveLean(u, z), waveY(u, z, hw), z); }
  float fbmW(vec2 p) { return vn2(p) * 0.5 + vn2(p * 2.07 + 5.3) * 0.3 + vn2(p * 4.3 + 1.7) * 0.2; }
  // Tonjolan air di muka: menonjol ke depan sampai sekitar 16 m, meluncur turun 33 m/s. Koordinat pola = panjang busur
  // profil (meter di permukaan: tidak meregang di kaki yang landai, tidak seperti u atau tinggi)
  vec3 wavePosD(float u, float z, float arc, out float hw) {
    vec3 P = wavePos(u, z, hw);
    float m = smoothstep(-1300.0, -800.0, u) * (1.0 - smoothstep(30.0, 160.0, u)) * smoothstep(0.05, 0.4, hw / uWH);
    float d = (fbmW(vec2(z / 70.0, arc / 70.0 + uT * 0.47)) - 0.5) * 32.0 * m;
    P.x -= d; P.y += d * 0.25;
    return P;
  }
// ---- vertex ----
// ... sisipkan blok COMMON
    attribute float aArc;
    varying vec3 vR, vN, vTu; varying float vG, vU, vZ, vArc;
    void main() {
      float z = position.z + uOff.z, u = position.x, hw, h1, h2;
      float du = max(6.0, abs(u) * 0.02);
      float ds = du * sqrt(1.0 + pow(abs(waveHz(z) * (waveG(u + du) - waveG(u))) / du, 2.0));   // busur untuk langkah du
      vec3 P = wavePosD(u, z, aArc, hw), Pu = wavePosD(u + du, z, aArc + ds, h1), Pz = wavePosD(u, z + 6.0, aArc, h2);
      vec3 cr = cross(Pz - P, Pu - P); float cl = length(cr);
      vN = cl > 1e-9 ? cr / cl : vec3(0.0, 1.0, 0.0);
      vec3 tu = Pu - P; float tl = length(tu); vTu = tl > 1e-9 ? tu / tl : vec3(1.0, 0.0, 0.0);
      vG = hw / uWH; vU = u; vZ = z; vArc = aArc;
      P.y -= curveDrop(P);
      vR = P - uCam;
      gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.0);
          }
```

### L11. Gelombang raksasa: fragment
Asal: millar:1466-1510

```glsl
// ... sisipkan blok COMMON
    varying vec3 vR, vN, vTu; varying float vG, vU, vZ, vArc;
    float fbm2(vec2 p) { return vn2(p) * 0.55 + vn2(p * 2.1 + 3.7) * 0.3 + vn2(p * 4.3 + 1.3) * 0.15; }
    vec2 grad2(vec2 q, float e) { float h0 = fbm2(q); return vec2(fbm2(q + vec2(e, 0.0)) - h0, fbm2(q + vec2(0.0, e)) - h0) / e; }
    void main() {
            float nl = length(vN); vec3 n = nl > 1e-6 ? vN / nl : vec3(0.0, 1.0, 0.0);
      float dist = length(vR);
      if (dot(n, -vR) < 0.0) n = -n;
      // Tekstur dinding air dua skala, meluncur turun 33 m/s (sama dengan tonjolan dan urat buih)
      float fade = exp(-dist / 9000.0), fade2 = exp(-dist / 2500.0);
      float Hh = vArc;                                                         // panjang busur (m di permukaan): koordinat pola di muka
      // Jejak piksel di permukaan (m): dari atas dengan sudut sempit satu piksel mencakup puluhan meter busur, pola halus berkedip
      // bila disampel apa adanya. Tiap lapis pola dipudarkan sebelum panjang gelombangnya mendekati jejak piksel (anti alias analitik)
      float fa = max(fwidth(Hh), fwidth(vZ));
      fade *= 1.0 - smoothstep(0.12, 0.45, fa / 60.0); fade2 *= 1.0 - smoothstep(0.12, 0.45, fa / 16.0);
      vec2 g1 = grad2(vec2(vZ / 60.0, Hh / 60.0 + uT * 0.55), 0.3), g2 = grad2(vec2(vZ / 16.0, Hh / 16.0 + uT * 2.06), 0.3);
      vec3 tz = vec3(0.0, 0.0, 1.0);
      n = n - (tz * g1.x + vTu * g1.y) * 0.55 * fade - (tz * g2.x + vTu * g2.y) * 0.35 * fade2;
      float J; vec3 nc = chopNormal(vec2(vZ, Hh), uT, dist * uPix, J);
      n = normalize(n + (nc - vec3(0.0, 1.0, 0.0)) * 0.6 * fade + vec3(0.0, 1e-4, 0.0));
      // Buih: puncak dan bibir, urat putih tak beraturan yang meluncur turun, air pecah di kaki
      float crest = smoothstep(0.9, 0.99, vG) * (1.0 - smoothstep(120.0, 300.0, vU)) * step(-220.0, vU);
      float gv = vG * (0.75 + 0.5 * vn2(vec2(vZ / 800.0, 7.3)));              // ambang kaki sedikit bergelombang sepanjang muka: tanpa kontur tinggi yang lurus
      float face = smoothstep(0.03, 0.22, gv) * (1.0 - smoothstep(0.0, 120.0, vU));   // muka miring: dari kaki (3% tinggi) sampai dekat puncak
      // M5e: urat buih memanjang searah turunnya air di muka tegak (skala busur 4-5 x skala sepanjang muka)
      vec2 w0 = vec2(vZ / 38.0, Hh / 150.0 + uT * 0.15);                   // muka kini lereng panjang (bukan tebing 400 m): skala busur lebih rapat, lilitan lebih kuat
      vec2 wp = w0 + vec2(fbm2(w0 * 0.7 + 4.1) * 1.2 - 0.3, fbm2(w0 * 0.7 + 8.3) * 2.3);
      // M7: urat buih = garis tipis (kontur noise), lebar dijaga >= 1,2 piksel lewat fwidth dan diredupkan agar tidak berkedip jauh
      float f1 = fbm2(wp * 1.3) - 0.5, w1 = max(0.04, 1.2 * fwidth(f1));
      float ks = 1.0 - smoothstep(0.07, 0.3, max(fwidth(wp.x), fwidth(wp.y)));   // jejak piksel dalam satuan pola: oktaf teratas 5,6 siklus per satuan
      float streak = (1.0 - smoothstep(0.0, w1, abs(f1))) * (0.026 / w1) * smoothstep(0.35, 0.6, fbm2(wp * 0.6 + 2.9)) * face * ks;
      vec2 w2c = vec2(vZ / 9.0, Hh / 45.0 + uT * 0.73);
      float f2 = fbm2(w2c) - 0.5, w2 = max(0.03, 1.2 * fwidth(f2));
      float kf = 1.0 - smoothstep(0.1, 0.4, max(fwidth(w2c.x), fwidth(w2c.y)));
      float fine = (1.0 - smoothstep(0.0, w2, abs(f2))) * (0.03 / w2) * face * fade2 * kf;
      float base = smoothstep(0.012, 0.06, vG) * (1.0 - smoothstep(0.1, 0.28, vG)) * step(vU, 0.0) * smoothstep(0.42, 0.7, fbm2(vec2(vZ / 30.0, Hh / 30.0 + uT * 1.1)));   // air pecah di kaki: petak bergolak, bukan kolom
      float foam = clamp(crest * (0.65 + 0.35 * fbm2(vec2(vZ / 25.0, uT * 0.5))) + streak * 0.75 + fine * 0.4 + base * 0.5 + face * (0.04 * (1.0 - ks) + 0.03 * fade2 * (1.0 - kf)), 0.0, 1.0) * smoothstep(1.0, 30.0, vG * uWH);   // pola yang dipudarkan diganti rata-ratanya
      vec3 c = seaShade(vR, n, 40.0, foam, vec2(vZ, vU), 1.0);
      c += uScat * uAmb * 0.7 * smoothstep(0.7, 0.97, vG) * (1.0 - foam);      // puncak lebih terang: air menipis
      // kaki lebih gelap, tetapi memudar ke 1 di tepi kaki supaya menyatu dengan laut (dulu tepi gelap keras)
      c *= 1.0 - 0.32 * smoothstep(0.0, 0.14, gv) * (1.0 - smoothstep(0.14, 0.8, gv));
      c *= mix(vec3(1.0), vec3(0.78, 0.92, 1.0), face * (1.0 - foam));          // M7: muka air tebal lebih gelap kebiruan, urat buih tetap putih
      gl_FragColor = vec4(c, 1.0);
    }
```

### L12. Semburan puncak (KIND 0) dan kabut kaki (KIND 1); contoh angka untuk lapis seed 3,1 hMul 1,35
Asal: millar:1522-1556

```glsl
// ... sisipkan blok COMMON
// ... sisipkan blok WAVE_VS
      varying float vA, vF; varying vec3 vR; varying vec2 vQ;
      void main() {
        float z = position.z + uOff.z, f = position.y, hw;
      #if KIND == 0
        vec3 P = wavePos(-30.0, z, hw); P.x += position.x + 30.0;
        P.y += f * 310.5 * (1.0 + 0.3 * sin(z * 0.0021 + uT * 0.3 + 3.1));
        vA = 0.5 * smoothstep(100.0, 600.0, hw);
      #else
        vec3 P = wavePos(-700.0, z, hw); P.x += position.x + 700.0;       // kabut di kaki gelombang, bergerak bersama muka
        P.y = f * 297.0;
        vA = 0.26 * smoothstep(300.0, 900.0, waveHz(z) * waveG(0.0));
      #endif
        vF = f; vQ = vec2(z / 90.0 + 3.1, f * 3.0 - uT * 0.25);
        P.y -= curveDrop(P);
        vR = P - uCam;
        gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.0);
              }
// ---- fragment ----
// ... sisipkan blok COMMON
      varying float vA, vF; varying vec3 vR; varying vec2 vQ;
      void main() {
                float n = vn2(vQ) * 0.5 + vn2(vQ * 2.3 + 1.1) * 0.3 + vn2(vQ * 5.1 + 2.7) * 0.2;
        float a = vA * (1.0 - vF) * (1.0 - vF) * smoothstep(0.0, KIND == 0 ? 0.08 : 0.5, vF) * smoothstep(0.35, 0.8, n) * (KIND == 0 ? 1.6 : 2.4);   // gumpalan terpisah, bukan pita rata; kabut kaki naik pelan dari laut (dulu tepi bawah menjadi garis lurus sepanjang kaki)
        vec3 c = uFoamC * uAmb * 1.05;
        vec3 hd = normalize(vec3(vR.x, 0.02 * length(vR), vR.z) + vec3(0.0, 1e-3, 0.0));
        c = mix(c, skyL(hd), 1.0 - exp(-length(vR) / uFogD));
        gl_FragColor = vec4(c, clamp(a, 0.0, 1.0));
      }
```

### L13. Riak di sekitar kaki
Asal: millar:982-1000

```glsl
  uniform sampler2D tPrev; uniform ivec2 uShift; uniform float uC2, uDamp, uFoamDecay, uN; uniform vec4 uSrc[8]; uniform vec2 uSrcA[8]; uniform int uNS;
  layout(location = 0) out vec4 oR;
  vec3 gv(ivec2 q) { int n = int(uN); return (q.x < 0 || q.y < 0 || q.x >= n || q.y >= n) ? vec3(0.0) : texelFetch(tPrev, q, 0).xyz; }
  void main() {
    ivec2 p = ivec2(gl_FragCoord.xy), q = p + uShift;
    vec3 c = gv(q);
    float lap = gv(q + ivec2(1, 0)).x + gv(q - ivec2(1, 0)).x + gv(q + ivec2(0, 1)).x + gv(q - ivec2(0, 1)).x - 4.0 * c.x;
    float h = (2.0 * c.x - c.y + uC2 * lap) * uDamp, f = c.z * uFoamDecay;
    vec2 pf = vec2(p) + 0.5;
    for (int i = 0; i < 8; i++) {
      if (i >= uNS) break;
      float w = max(0.0, 1.0 - distance(pf, uSrc[i].xy) / uSrc[i].z); w *= w;
      h += uSrcA[i].x * w; f = min(1.0, f + uSrcA[i].y * w);
    }
    vec2 e = min(pf, uN - pf) / uN; float edge = smoothstep(0.0, 0.12, min(e.x, e.y));   // tepi menyerap (tanpa pantulan)
    oR = vec4(clamp(h, -0.2, 0.2) * edge, clamp(c.x, -0.2, 0.2) * edge, f * edge, 1.0);
  }
```

### L14. Mahkota air
Asal: millar:1118-1151

```glsl
// ... sisipkan blok COMMON
      attribute float aSlot; uniform vec4 uCr[6], uCd[6];
      varying vec3 vR, vN; varying float vV, vT, vA;
      void main() {
        int s = int(aSlot + 0.5); vec4 c = uCr[s], d = uCd[s];
        float t = c.w, v = position.y, a = atan(position.z, position.x);
        vec2 rd = position.xz, dir = d.xy;
        float ff = 0.5 + 0.5 * dot(rd, dir);                               // 1 = depan langkah
        float brk = 0.7 + 0.3 * sin(a * 7.0 + aSlot * 1.7) * sin(a * 3.0 + aSlot * 4.1);   // tepi atas tidak rata
        float r = d.z * (0.06 + 0.15 * sqrt(clamp(t, 0.0, 1.0))) * (1.0 + 0.6 * v * v) * (0.85 + 0.3 * ff);   // dinding tipis hampir tegak, sedikit mekar di atas
        float hgt = d.w * d.z * (0.12 + 0.26 * ff) * brk * sin(3.14159 * clamp(t, 0.0, 1.0));
        vec3 w = vec3(c.x + rd.x * r + dir.x * 0.12 * t * d.z, c.y + hgt * v * (1.0 - 0.25 * v), c.z + rd.y * r + dir.y * 0.12 * t * d.z);
        vN = normalize(vec3(rd.x, 0.45 - 0.6 * v, rd.y));                  // panjang tidak pernah nol (rd satuan)
        vR = w - uCam; vV = v; vT = t; vA = a;
        gl_Position = (t >= 1.0 || t < 0.0) ? vec4(0.0, 0.0, 2.0, 1.0) : projectionMatrix * viewMatrix * vec4(w, 1.0);
              }
// ---- fragment ----
// ... sisipkan blok COMMON
      varying vec3 vR, vN; varying float vV, vT, vA;
      void main() {
                if (vT >= 1.0 || vT < 0.0) discard;
        float L = length(vR); vec3 V = L > 1e-4 ? vR / L : vec3(0.0, -1.0, 0.0);
        vec3 n = gl_FrontFacing ? vN : -vN;
        float fr = 0.04 + 0.96 * pow(clamp(1.0 - abs(dot(n, V)), 0.0, 1.0), 5.0);
        vec3 col = mix(uScat * uAmb * 3.0, skyL(reflect(V, n)), fr);
        // tepi atas pecah jadi jari-jari buih; badan lembar hampir bening (terlihat dari pantulan Fresnel), menyatu di pangkal
        float rim = smoothstep(0.62, 0.95, vV) * smoothstep(0.25, 0.85, (sin(vA * 23.0 + vV * 4.0 + vT * 3.0) * sin(vA * 9.7 + 2.1) + sin(vA * 41.3 - vT * 5.0) * 0.5) * 0.5 + 0.5);   // jari tidak seragam
        col = mix(col, uFoamC * uAmb, clamp(rim, 0.0, 1.0) * 0.85);
        float fade = pow(1.0 - vT, 1.5) * smoothstep(0.0, 0.08, vT);
        float al = ((0.05 + 0.4 * fr) * smoothstep(0.0, 0.35, vV) * (1.0 - 0.6 * smoothstep(0.85, 1.0, vV)) + 0.5 * rim) * fade;
        if (al < 0.01) discard;
        gl_FragColor = vec4(col, clamp(al, 0.0, 0.9));
      }
```

### L15. Tetes cipratan
Asal: millar:1033-1062

```glsl
    attribute float aLife, aSize; attribute vec3 aVel; uniform float uScale; varying float vA, vStr; varying vec2 vDir;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_Position = projectionMatrix * mv;
      // M5c: tetes diregang searah geraknya di layar (jejak selama sekitar 1/40 s), bukan titik bulat
      vec4 m2 = modelViewMatrix * vec4(position + aVel * 0.025, 1.0), p2 = projectionMatrix * m2;
      float sz = aLife > 0.0 ? clamp(aSize * uScale / max(-mv.z, 0.05), 1.0, 9.0) : 0.0;
      vec2 ds = (p2.xy / max(p2.w, 1e-4) - gl_Position.xy / max(gl_Position.w, 1e-4)) * vec2(uScale, uScale);
      float L = length(ds);
      vDir = L > 1e-3 ? vec2(ds.x, -ds.y) / L : vec2(1.0, 0.0);
      vStr = clamp(L / max(sz, 1.0), 0.0, 2.0);
      gl_PointSize = sz * (1.0 + vStr);
      vA = aLife;
          }
// ---- fragment ----
    uniform vec3 uFoamC, uAmb; varying float vA, vStr; varying vec2 vDir;
    void main() {
            vec2 c = (gl_PointCoord - 0.5) * 2.0;
      vec2 q = vec2(dot(c, vDir), dot(c, vec2(-vDir.y, vDir.x)) * (1.0 + vStr));   // elips: panjang searah gerak
      float d = dot(q, q);
      if (d > 1.0 || vA <= 0.0) discard;
      // warna air diterangi langit (tidak lebih terang dari buih), sebagian tembus pandang
      gl_FragColor = vec4(uFoamC * uAmb * 0.95, smoothstep(1.0, 0.3, d) * clamp(vA * 1.6, 0.0, 1.0) * 0.7);
    }
```

### L16. Langit dan awan
Asal: millar:718-791

```glsl
uniform float uTime, uCover, uBreak, uMood;
uniform vec3 uGDir, uSunL, uHaze, uZen, uCloudHi, uCloudLo, uGlow, uWarm;
uniform samplerCube uGCube;
varying vec3 vDir;
float h13(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float vn3(vec3 p) {
  vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(h13(i), h13(i + vec3(1, 0, 0)), f.x), mix(h13(i + vec3(0, 1, 0)), h13(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(h13(i + vec3(0, 0, 1)), h13(i + vec3(1, 0, 1)), f.x), mix(h13(i + vec3(0, 1, 1)), h13(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float fbm3(vec3 p) { float s = 0.0, a = 0.5; for (int i = 0; i < OCT; i++) { s += a * vn3(p); p = p * 2.03 + vec3(1.7, 9.2, 3.1); a *= 0.5; } return s; }
// Langit di atas awan: kabut atmosfer + Gargantua dari GCUBE (latar hanya terlihat di luar bayangan dan di sela piringan)
vec3 above(vec3 d) {
  vec3 c = mix(uHaze, uZen, sqrt(max(d.y, 0.0)));
  c += uWarm * uMood * pow(max(dot(d, uSunL), 0.0), 6.0);
  float cg = max(dot(d, uGDir), 0.0);
  vec3 glow = uGlow * (pow(cg, 8.0) * 0.6 + pow(cg, 64.0) * 1.5);
  vec4 g = textureCube(uGCube, d);
  float a = clamp(g.a, 0.0, 1.0);
  vec3 col = c * mix(0.06, 1.0, a) + glow * a + max(g.rgb, vec3(0.0));
  return col * 0.9 + (c + glow) * 0.1;                            // tabir tipis atmosfer di depan Gargantua
}
vec3 cloudLight(float n, vec3 d, float thin) {                  // warna bawah awan: tebal gelap, tipis terang, bersinar dekat Gargantua
  vec3 c = mix(uCloudLo, uCloudHi, clamp(n, 0.0, 1.0));
  float cg = max(dot(d, uGDir), 0.0);
  c += uGlow * pow(cg, 6.0) * (0.35 + 0.8 * thin);
  c += uWarm * uMood * pow(max(dot(d, uSunL), 0.0), 3.0) * (0.25 + 0.6 * thin);
  return c;
}
void main() {
  float l = length(vDir); vec3 d = l > 1e-6 ? vDir / l : vec3(0.0, 1.0, 0.0);
  if (d.y < 0.0) { gl_FragColor = vec4(uHaze * (0.92 + 0.08 * exp(d.y * 8.0)), 1.0); return; }
  float dy = max(d.y, 0.015), t0 = 1500.0 / dy;
  vec2 wind = vec2(1.0, 0.35) * uTime * 6.0;
  float cov = uCover - uBreak * 0.5;                              // cerah: tutupan turun merata, awan pecah dan menipis
  vec3 res;
#if STEPS > 0
  // Awan volumetrik: ray-march di lapisan h0-h1, cahaya dari atas (satu sampel ke atas untuk bayangan diri)
  float t1 = min(3500.0 / dy, t0 + 7000.0), dt = (t1 - t0) / float(STEPS);
  float T = 1.0; vec3 acc = vec3(0.0), wind3 = vec3(wind.x, 0.0, wind.y);
  float t = t0 + dt * h13(d * 917.0), dk = 0.004 * mix(1.0, 0.55, uBreak);
  for (int i = 0; i < STEPS; i++) {
    vec3 P = d * t + wind3;
    float hf = clamp((P.y - 1500.0) / 2000.0, 0.0, 1.0);
    float n = fbm3(P / 2600.0);
    float den = clamp((n - (1.0 - cov) * 0.9) * 2.2, 0.0, 1.0) * smoothstep(0.0, 0.15, hf) * (1.0 - smoothstep(0.7, 1.0, hf)) * dk;
    if (den > 0.0) {
      float nu = fbm3((P + vec3(0.0, 300.0, 0.0)) / 2600.0);
      float up = exp(-max(nu - (1.0 - cov) * 0.9, 0.0) * 3.0);
      vec3 S = cloudLight(0.25 + 0.75 * up * (0.5 + 0.5 * hf), d, 1.0 - cov);
      float a = 1.0 - exp(-den * dt);
      acc += T * a * S; T *= 1.0 - a;
      if (T < 0.02) break;
    }
    t += dt;
  }
  res = acc + T * above(d);
#else
  // Awan 2D: satu atau dua lapisan fbm di bidang h0
  vec2 uv = (d.xz * t0 + wind) / 2600.0;
  float n = fbm3(vec3(uv, 0.3));
  float den = smoothstep(1.0 - cov - 0.08, 1.0 - cov + mix(0.28, 0.16, uBreak), n);   // cerah: tepi awan lebih tegas
#if LAYERS > 1
  float n2 = fbm3(vec3(uv * 2.7 + 5.1, 1.7));
  den = clamp(den * 0.8 + smoothstep(1.0 - cov, 1.0 - cov + 0.3, n2) * 0.35, 0.0, 1.0);
  n = n * 0.7 + n2 * 0.3;
#endif
  float T = exp(-den * mix(4.0, 3.2, uBreak) - cov * 0.15);
  res = cloudLight(0.2 + 1.1 * (n - 0.3) * (1.0 - den * 0.4), d, 1.0 - den) * (1.0 - T) + above(d) * T;
#endif
  res = mix(uHaze, res, exp(-t0 / 35000.0));                    // cakrawala berkabut
  gl_FragColor = vec4(max(res, vec3(0.0)), 1.0);
}
```

### L17. Lensa Gargantua (ray tracing Schwarzschild)
Asal: millar:577-670

```glsl
uniform float uTime, uStepK, uGBright;
uniform int uGAA;
uniform vec3 uGDir, uGU, uGV, uBRight, uBUp, uBFwd, uBCam;
varying vec3 vDir;
const float RS = 1.0, M = 0.5, RIN = 3.00, ROUT = 9.00, TURB = 0.75, OPAC = 0.9, FLOWP = 30.0;
uvec3 pcg3d(uvec3 v) {
  v = v * 1664525u + 1013904223u;
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  v ^= v >> 16u;
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  return v;
}
float hash13(vec3 p) { uvec3 u = pcg3d(uvec3(ivec3(floor(p)) + 1048576)); return float(u.x) * (1.0 / 4294967295.0); }
float vnoise(vec3 p) {
  vec3 i = floor(p), f = fract(p), u = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hash13(i), hash13(i + vec3(1, 0, 0)), u.x), mix(hash13(i + vec3(0, 1, 0)), hash13(i + vec3(1, 1, 0)), u.x), u.y),
             mix(mix(hash13(i + vec3(0, 0, 1)), hash13(i + vec3(1, 0, 1)), u.x), mix(hash13(i + vec3(0, 1, 1)), hash13(i + vec3(1, 1, 1)), u.x), u.y), u.z);
}
float fbm(vec3 p) { float s = 0.0, a = 0.5, n = 0.0; for (int i = 0; i < GOCT; i++) { s += a * vnoise(p); n += a; p = p * 2.03 + vec3(1.7, 9.2, 3.1); a *= 0.5; } return s / n; }
vec3 filmRamp(float t) {
  vec3 c = mix(vec3(0.42, 0.11, 0.02), vec3(1.00, 0.46, 0.12), smoothstep(0.30, 0.55, t));
  c = mix(c, vec3(1.00, 0.78, 0.52), smoothstep(0.55, 0.80, t));
  return mix(c, vec3(1.00, 0.95, 0.88), smoothstep(0.80, 1.00, t));
}
// Percepatan foton Schwarzschild: a = -(3/2) rs h^2 r / r^5, h = |r x v| tetap
vec3 accel(vec3 p, float h2) { float r2 = dot(p, p), r = sqrt(r2); return -1.5 * RS * h2 * p / (r2 * r2 * r); }
float diskPattern(float r, float ang, float seed) {
  vec2 cs = vec2(cos(ang), sin(ang));
  float n = fbm(vec3(r * 1.6, cs * 2.2) + seed);
  float f = fbm(vec3(r * 5.5, cs * 4.5) + seed * 1.7 + n * 0.8);
  return clamp(0.45 * n + 0.75 * f - 0.1, 0.0, 1.0);
}
float diskDensity(float r, float phi, float t) {      // rotasi Kepler, dua lapis bergantian agar tidak terpilin tak hingga
  float omega = sqrt(M / (r * r * r)), c1 = fract(t / FLOWP), c2 = fract(t / FLOWP + 0.5), w1 = 1.0 - abs(2.0 * c1 - 1.0);
  return mix(diskPattern(r, phi - omega * c2 * FLOWP, 37.0), diskPattern(r, phi - omega * c1 * FLOWP, 0.0), w1);
}
vec4 shadeDisk(vec3 hit, float r) {
  float x = r / RIN;
  float Tn = pow(x, -0.75) * pow(max(1.0 - 0.85 * inversesqrt(x), 0.0), 0.25) / 0.62233;
  float edge = smoothstep(0.0, 0.3, r - RIN) * (1.0 - smoothstep(ROUT - 0.35 * (ROUT - RIN), ROUT, r));
  float pat = diskDensity(r, atan(hit.z, hit.x), uTime);
  float alpha = clamp(mix(1.0, pow(pat, 1.5) * 2.6, TURB) * OPAC, 0.0, 1.0) * edge;
  float I = (0.05 + 2.2 * pow(Tn, 3.0)) * mix(1.0, pow(pat * 1.7, 2.0), TURB);
  float g = sqrt(max(1.0 - RS / r, 1e-4)) / sqrt(1.0 - RS / length(uBCam));   // pergeseran merah gravitasi
  return vec4(filmRamp(Tn) * I * g * g, alpha);
}
// Satu sinar dari arah langit d (satuan): rgb = cahaya piringan, a = tembus ke langit (0 = bayangan / piringan pejal)
vec4 traceG(vec3 d) {
  float z = dot(d, uGDir);
  vec3 dir = dot(d, uGU) * uBRight + dot(d, uGV) * uBUp + z * uBFwd;
  vec3 pos = uBCam, vel = normalize(dir);
  vec3 Lm = cross(pos, vel); float h2 = dot(Lm, Lm);
  vec3 col = vec3(0.0); float trans = 1.0; int state = 0;
  for (int i = 0; i < GSTEPS; i++) {
    float r = length(pos);
    float dt = min(uStepK * r * mix(0.4, 1.0, clamp(abs(r - 1.5) / 1.5, 0.0, 1.0)), 2.5);
    vec3 prev = pos, a0 = accel(pos, h2);
    pos += vel * dt + 0.5 * a0 * dt * dt;
    vel += 0.5 * (a0 + accel(pos, h2)) * dt;
    if (prev.y * pos.y < 0.0) {                                    // melintas piringan (bidang y = 0)
      vec3 hit = mix(prev, pos, prev.y / (prev.y - pos.y));
      float rh = length(hit.xz);
      if (rh > RIN && rh < ROUT) {
        vec4 dc = shadeDisk(hit, rh);
        col += trans * dc.rgb * dc.a; trans *= 1.0 - dc.a;
        if (trans < 0.01) { state = 3; break; }
      }
    }
    float rn = length(pos);
    if (rn < RS) { state = 1; break; }
    if (rn > 40.0 && dot(pos, vel) > 0.0) { state = 2; break; }
  }
  if (state == 0 && length(pos) > 4.0 && dot(pos, vel) > 0.0) state = 2;
  return vec4(col * uGBright, state == 2 ? trans : 0.0);
}
void main() {
  float l = length(vDir); vec3 d = l > 1e-6 ? vDir / l : vec3(0.0, 1.0, 0.0);
  float z = dot(d, uGDir);
  // AA (revisi Bhakti: tepi bayangan bergerigi, sama dengan Gargantua AA1): texel yang parameter tumbukannya dekat b kritis
  // 3 akar(3) / 2 rs (tepi bayangan + cincin foton) dijejak ulang uGAA kali dengan geser sub-texel lalu dirata-rata
  vec3 dx = dFdx(d), dy = dFdy(d);
  vec3 dir0 = dot(d, uGU) * uBRight + dot(d, uGV) * uBUp + z * uBFwd;
  float hb = length(cross(uBCam, normalize(dir0))), fwb = fwidth(hb);
  if (z < 0.60) { gl_FragColor = vec4(0.0, 0.0, 0.0, 1.0); return; }
  int nAA = uGAA > 0 && abs(hb - 2.5980762) < max(3.0 * fwb, 0.03) ? uGAA : 0;
  vec4 acc = vec4(0.0);
  for (int s = 0; s <= uGAA; s++) {
    if (s > nAA) break;
    vec2 o = s == 0 ? vec2(0.0) : s == 1 ? vec2(0.375, 0.125) : s == 2 ? vec2(-0.375, -0.125) : s == 3 ? vec2(-0.125, 0.375) : vec2(0.125, -0.375);
    acc += traceG(s == 0 ? d : normalize(d + o.x * dx + o.y * dy));
  }
  gl_FragColor = acc / float(nAA + 1);
}
```

### L18. Orbit: bintang (setelah gMainOrig)
Asal: millar:3549-3559

```glsl
    void main() {
      gMainOrig();
      vec4 g = gl_FragColor;
      float l = length(vDir); vec3 d = l > 1e-6 ? vDir / l : vec3(0.0, 1.0, 0.0);
      vec3 q = d * 420.0, i = floor(q), f = fract(q) - 0.5;
      float h = oh(i), s = 0.0;
      if (h > 0.985) { vec3 o = vec3(oh(i + 3.1), oh(i + 7.7), oh(i + 1.3)) - 0.5; s = smoothstep(0.22, 0.0, length(f - o * 0.5)) * (0.4 + 6.0 * pow(oh(i + 9.9), 6.0)); }
      vec3 star = s * mix(vec3(1.0, 0.85, 0.7), vec3(0.75, 0.85, 1.0), oh(i + 4.4));
      gl_FragColor = vec4(g.rgb + star * g.a * 0.6, 1.0);
    }
```

### L19. Orbit: planet
Asal: millar:3564-3588

```glsl
float oh(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float ovn(vec3 p) {
  vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(oh(i), oh(i + vec3(1, 0, 0)), f.x), mix(oh(i + vec3(0, 1, 0)), oh(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(oh(i + vec3(0, 0, 1)), oh(i + vec3(1, 0, 1)), f.x), mix(oh(i + vec3(0, 1, 1)), oh(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
    uniform vec3 uL, uLc, uCam; uniform float uTime; varying vec3 vW;
    float ofbm(vec3 p) { float s = 0.0, a = 0.5, n = 0.0; for (int i = 0; i < POCT; i++) { s += a * ovn(p); n += a; p = p * 2.07 + vec3(3.1, 1.7, 5.3); a *= 0.5; } return s / n; }
    void main() {
            float lw = length(vW); vec3 n = lw > 1e-6 ? vW / lw : vec3(0.0, 1.0, 0.0);
      vec3 dv = uCam - vW; float lv = length(dv); vec3 V = lv > 1e-6 ? dv / lv : n;
      float ndl = dot(n, uL), day = smoothstep(-0.12, 0.3, ndl);
      float a = uTime * 0.004, ca = cos(a), sa = sin(a);
      vec3 q = vec3(ca * n.x - sa * n.z, n.y, sa * n.x + ca * n.z) * 9.0;
      float w = ofbm(q * vec3(1.0, 2.4, 1.0) + vec3(0.0, 0.0, uTime * 0.01));
      float cloud = smoothstep(0.40, 0.62, ofbm(q * vec3(1.0, 2.4, 1.0) * 1.7 + w * 1.4));   // mendung tebal dengan celah
      vec3 ocean = vec3(0.010, 0.026, 0.034), cl = vec3(0.34, 0.37, 0.40);
      vec3 alb = mix(ocean, cl, cloud);
      vec3 H = uL + V; float lh = length(H); H = lh > 1e-6 ? H / lh : n;
      float spec = pow(max(dot(n, H), 0.0), 90.0) * (1.0 - cloud) * day;
      vec3 col = alb * uLc * max(ndl, 0.0) + alb * uLc * 0.02 * (0.3 + day) + uLc * spec * 0.8;
      float mu = clamp(dot(n, V), 0.0, 1.0), rim = (1.0 - mu) * (1.0 - mu) * (1.0 - mu) * (1.0 - mu);
      col += vec3(0.32, 0.44, 0.55) * uLc * rim * 0.5 * (0.1 + 0.9 * smoothstep(-0.3, 0.3, ndl));
      gl_FragColor = vec4(col, 1.0);
    }
```

### L20. Orbit: selubung atmosfer
Asal: millar:3591-3607

```glsl
    uniform vec3 uL, uLc, uCam; varying vec3 vW;
    void main() {
            vec3 dv = vW - uCam; float ld = length(dv); vec3 dir = ld > 1e-6 ? dv / ld : vec3(0.0, 1.0, 0.0);
      float tca = dot(-uCam, dir), b;
      vec3 pc;
      if (tca > 0.0) { pc = uCam + dir * tca; b = length(pc); } else { pc = uCam; b = length(uCam); }
      float hgt = max(b - 8282.0, 0.0), dens = exp(-hgt / 38.0);
      float lb = length(pc); vec3 pn = lb > 1e-6 ? pc / lb : vec3(0.0, 1.0, 0.0);
      float lit = smoothstep(-0.35, 0.3, dot(pn, uL)), fwd = pow(max(dot(dir, uL), 0.0), 6.0);
      gl_FragColor = vec4(vec3(0.42, 0.56, 0.7) * uLc * dens * (lit * 0.55 + fwd * 1.6 * lit), 1.0);
    }
```

### L21. Visor helm, tetes, embun, dan pandangan di dalam gelombang (potongan pass komposit)
Asal: millar:1599-1652

```glsl
  uniform float uVis, uAsp, uFog, uWet, uSeed; uniform vec2 uGlint;   // M6d visor: tingkat (0 mati), aspek, embun, basah, pola tetes, kilau (kuat, x layar)
    vec2 uv = vUv; float dSh = 1.0, dSp = 0.0;
    if (uVis > 0.0 && uWet > 0.01) {                                  // M6d: tetes air di visor: lensa kecil membalik gambar, jarang di tengah
      vec2 g = vec2(vUv.x * uAsp, vUv.y) * 9.0 + vec2(uSeed * 0.731, uSeed * 0.377), cl = floor(g);
      float h = h12(cl), dens = 0.35 + 0.65 * smoothstep(0.15, 0.5, length(vUv - 0.5));
      if (h < uWet * 0.55 * dens) {
        vec2 ctr = 0.5 + (vec2(h12(cl + 7.1), h12(cl + 3.9)) - 0.5) * 0.5, d = fract(g) - ctr;
        float rad = (0.10 + 0.14 * h12(cl + 11.3)) * (0.6 + 0.4 * uWet), dl = length(d);
        if (dl < rad) {
          uv -= d / 9.0 * vec2(1.0 / uAsp, 1.0) * 1.6;
          dSh = 1.0 - 0.35 * smoothstep(rad * 0.65, rad, dl);
          vec2 sp = d - vec2(-0.3, 0.3) * rad; dSp = smoothstep(rad * 0.3, 0.0, length(sp)) * 0.8;
        }
      }
    }
// ... ambil HDR + bloom ...
    c = c * dSh + dSp;
    if (uUnder > 0.0) {                                               // R4: di dalam gelombang: hijau-abu gelap, terang ke atas, gelembung naik
      float l = dot(c, vec3(0.3, 0.5, 0.2));
      vec3 uw = vec3(0.025, 0.07, 0.075) * (0.5 + 0.8 * l) + vec3(0.06, 0.13, 0.13) * smoothstep(0.2, 1.0, vUv.y);
      float b = 0.0;
      for (int k = 0; k < 2; k++) {                                   // dua lapis gelembung: posisi dan ukuran acak per sel, naik bergoyang
        float sc = k == 0 ? 1.0 : 1.9;
        vec2 g = vUv * vec2(40.0, 22.5) * sc + vec2(sin(vUv.y * 18.0 + uTime * (1.3 + float(k))) * 0.35, -uTime * (2.2 + 1.4 * float(k)));
        vec2 cl = floor(g); float r = h12(cl + float(k) * 17.0);
        if (r > 0.955) {
          vec2 ctr = 0.5 + (vec2(h12(cl + 7.1), h12(cl + 3.9)) - 0.5) * 0.6; float rad = 0.07 + 0.22 * h12(cl + 11.3);
          b += smoothstep(rad, rad * 0.35, length(fract(g) - ctr)) * (0.45 + 0.55 * h12(cl + 5.7)) / sc;
        }
      }
      c = mix(c, uw + vec3(0.35, 0.45, 0.45) * b, uUnder);
    }
// ... exposure, ACES, grading, gamma ...
    if (uVis > 0.0) {                                                 // M6d: embun napas, bingkai helm, kilau Gargantua di tepi atas
      float lv = dot(c, vec3(0.299, 0.587, 0.114));
      vec2 fq = (vUv - vec2(0.5, -0.15)) * vec2(uAsp * 0.6, 1.0);
      float fm = smoothstep(0.55, 0.0, length(fq)) * (0.8 + 0.2 * sin(vUv.x * 23.0 + uTime * 0.3) * sin(vUv.y * 17.0 - uTime * 0.2));
      c = mix(c, vec3(0.80, 0.82, 0.84) * (0.6 + 0.4 * lv), uFog * fm);
      float full = step(0.75, uVis); vec2 p = (vUv - 0.5) * 2.0; p.x *= uAsp / 1.7778; p.y *= 1.0 + 0.1 * full;   // Tipis: hanya sudut gelap
      float e = pow(pow(abs(p.x), 4.0) + pow(abs(p.y), 4.0), 0.25), e0 = mix(1.02, 0.93, full), de = e - e0;
      c = mix(c, vec3(0.025, 0.027, 0.03), smoothstep(0.0, 0.08, de) * mix(0.85, 0.97, full));
      c += vec3(0.08) * full * exp(-de * de / 0.00015);               // garis tepi dalam helm (Penuh)
      float gx = (vUv.x - 0.5) * 2.0 - uGlint.y, ge = de + 0.03;
      c += vec3(1.0, 0.9, 0.75) * uGlint.x * exp(-gx * gx / 0.08) * exp(-ge * ge / 0.0009) * step(0.0, p.y);
      c = clamp(c, 0.0, 1.0);
    }
```
