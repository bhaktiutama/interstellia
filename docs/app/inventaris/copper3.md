# Copper Corn Station, bagian 3 (index.html baris 6841 sampai 10244)

Isi bagian ini: instans gedung dan pohon, rel dan halte, rumah Cooper, lapangan baseball, trem, bola, fisika putar, pemain, motor, dek menara, lift, hub nol-g, aksi E, peta dan hologram, paspor, kamera, input, HUD, sunline, awan, bayangan, siklus hari. Angka baris = `experiences/cooper-station/index.html`. "(luar)" = didefinisikan di luar rentang ini, saya buka karena rumusnya tidak lengkap tanpa itu. Nilai bertanda [jalan] diambil dari dunia web yang sedang berjalan (WebKit lokal), bukan ditebak dari kode; perlu karena letaknya hasil RNG berantai.

## 1. Tabel fitur

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Gedung kota per tipe atap | 6 tipe, instans [jalan]: gable 3.896, gablez 3.273, gambrel 28, hip 4.547, flat 9.330, silo 1.214. Skala (w, h, d), dasar di elev, warna per instans, aStyle = gaya + 0,99 x p1, depan + 0,99 x p2 | `cityMeshes`, `BUILD` 6843-6857 | sekarang | Siluet kota di atas kepala adalah ciri dunia; MultiMesh per tipe dan per petak |
| Peralatan atap dan cerobong | [jalan] 15.074 kotak. Atap datar gaya selain 9, 11, 14 dan w x d >= 120: 1-3 AC (1,5-4 x 1-2,2 x 1,5-4 m); gaya 1 dan luas > 250: ruang mesin 0,35w x 3,5 x 0,35d; gaya 2 / 12 peluang 25%: tangki kayu 2,6 x 3,2 x 2,6; rumah gaya 3 peluang 60%: cerobong 0,7 x 0,55h x 0,7 di elev + 0,85h | 6859-6891, seed 13579 dan 22062 | nanti | Pengisi; ganti 3-4 model Blender |
| Pohon (tata letak) | [jalan] 14.926 pohon, `treeList` = [s, za, k skala 0,65-1,3]. Kerucut di sini hanya cadangan; bentuk dari modul realisme (10245+). Kolisi 0,4k x 0,4k | `tree()` 6902-6986 | sekarang | Ekspor daftar jadi data, jangan ulang RNG |
| Aturan larangan pohon | Tolak: koridor trem jarak s < 8 m, jalan Skyway +3, air +3, area REAL +3, ballpark +1, stasiun Ekspres +3, pipa +3,5, jendela Skyway < 25 m, busur jalan danau | 6903-6918 | sekarang | Perlu bila menanam ulang |
| Pohon trotoar arteri | Tiap 24 m dari za 270 sampai 2.500, offset lebar/2 + 1 (13 m; boulevard 21 m), bukan < 16 m dari simpang, digeser 4 m bila < 3,5 m dari tiang lampu (jarak lampu 45 m, fase sisi - 22,5) | 6952-6961, `STREET_TREES` [jalan] 4.037 | sekarang | Ciri jalan kota |
| Taman dan plaza kota | [jalan] 80 blok. Kepadatan 1 pohon / 350 m2 taman, / 900 m2 plaza; jalur silang dikosongkan 3 m | `parkBlocks` 6962-6971 | sekarang | Titik kumpul pemain |
| Pohon taman sungai, promenade, penahan angin, danau, halaman | Noise vnoise(s/120, za/120) >= 0,55; promenade SKY_S +-36 m tiap 25 m; penahan angin tiap 12 m; danau tiap 0,09 rad peluang 50% di rs + 16 | 6972-6982 | sekarang | Tata letak sama dengan web |
| Kavling rumah pemain | Apartemen plaza (tengah s 6.077,53, za 534,78) dan rumah tapak bergarasi (s 2.097,57, za 382,59) [jalan]; jalan masuk garasi, setapak, teras dicat | `HOME38.lots` 6935-6950, 6987-6989 | nanti | Rumah pemain cocok untuk game bertani; bangunan ada di modul 38 |
| Lokasi air mancur Coriolis | Plaza terdekat ke (14, 625) = s 40,70, za 657,39 [jalan], radius bebas 7 m | `FOUNT`, `fountPush` 6921-6932 | sekarang | Landmark dekat spawn; kolam dibangun di bagian lain |
| Rel trem | Ballast 2,8 x 0,12 m, rel 0,08 x 0,16 m di +-0,7175 m (sepur 1.435 mm), za 30 sampai 7.970 | 7008-7009 | sekarang | Sepanjang stasiun |
| Peron dan halte | Lihat bagian 3; lampu strip 0,3 x 0,03 x 7,5 di h 2,93, kolam cahaya 4,6 x 16 m aditif malam | 7010-7103 `STOPX`, `STOP_LIGHT` | sekarang | 8 halte, satu model Blender |
| Tiang lampu cincin struktur | Tiap 40 m keliling di za = 1.000k + 9, tinggi 9 m, 0,4 m; kosong dekat Skyway; di as rel digeser ke s -9 | `RING_LAMP_S` 7111-7115 | sekarang | Membaca lengkung dunia malam hari |
| Rumah Cooper (museum) | 14 x 10 m, dinding 3,0 + 2,8 m, atap 35 derajat; rinci di bagian 3 | `COOPER_HOUSE` 7126-7365 | sekarang | Pusat cerita, bangunan yang bisa dimasuki |
| Interior Cooper | Rak buku Murph 3,5 x 2,2 x 0,6, meja 2 x 0,8 x 1,2, lantai papan, plester; lantai 2 tidak bisa dicapai | 7104-7109, 7237-7242 | sekarang | Slice panen dimulai dari sini |
| Truk pickup Cooper | 5,2 m, lokal (-15, -12), kolisi 2,1 x 5,2, tidak bisa dikemudikan | 7318-7328 | sekarang | Jadikan aset Blender, nanti bisa dikendarai |
| Plakat museum (baca) | E dalam 4 m dari (s 303, za 7.291) | `PLAQUE_TEXT` 7108, 8577-8594 | sekarang | Pola teks interaksi |
| Lapangan baseball | Base 27,43 m, pagar 91-107 m, rinci di bagian 3 | `ballparkModel` 7373-7538 | sekarang | Adegan film; model ditekuk mengikuti lantai |
| Papan skor | 12 x 5,2 m, "COPPER CORN STATION", GUEST 5, HOME 4 (R) | 7515-7523 | sekarang | Tekstur 512 x 220 |
| Lampu stadion | 6 tiang 22 m, kepala 3,2 x 1,6 x 0,4 menyala malam | 7508-7514 | nanti | Tanpa cahaya nyata di web |
| Kereta trem | 18 x 2,65 x 2,95 m, hidung lengkung, rinci bagian 3 | 7553-7753 | sekarang | Angkutan utama sumbu |
| Jadwal dan gerak trem | v = min(25, sqrt(2a(tempuh + 0,5)), sqrt(2a sisa)), a 1, berhenti 12 s, bolak-balik 8 halte; ujung ke ujung sekitar 460 s jalan + 72 s berhenti | `stepTram` 7792-7806 | sekarang | Salin persis |
| Trem ekspres | Bergantian tiap ujung: hanya halte indeks 0, 4, 7 (Spaceport, Taman Nil, Museum Cooper) | `TRAM_EXP` 7755, 7802-7804 | nanti | Tergantung RAIL37.tremEx |
| Pintu trem dan papan tujuan | Hanya sisi +s, buka 1,2 s; papan "> New York" kuning di hitam | `tramDoors`, `updateTramVisual` 7757-7790 | sekarang | Umpan balik naik turun |
| Lampu trem dan kabin malam | Depan putih, belakang merah menurut arah; kabin (0,95; 0,82; 0,62) x 0,85 night | 7773-7781 | sekarang | Kolam cahaya: bagian 2.13 |
| Naik, duduk, turun trem | Naik saat berhenti dan jarak < 14 m; kursi jendela terdekat; 52 kursi; turun di s +3,6 | 8583, 8591, 8611-8639 | sekarang | Tanpa menembus badan trem |
| Bola (lempar, jatuh, jejak, penanda) | Maks 24 bola (visual diameter 1 m), 48 tiang penanda 25 m, jejak 4.000 titik; biru = lepas, merah = mendarat | 7812-7846, 8407-8531 | sekarang | Alat memahami Coriolis; perkecil visual bola |
| Fisika benda di udara | Inersia, garis lurus, waktu mendarat eksak; tanpa hambatan dan tanpa pantulan | 7849-7892 | sekarang | Inti dunia |
| Prediksi lemparan (tahan B) | 72 titik, 10 Hz, kuning = nyata, abu putus-putus = tanpa Coriolis, tanda silang 3 m | `PRED` 8464-8508 | sekarang | Murah dan mendidik |
| Uji diri fisika | 6 kasus acuan + 30 lawan 144 FPS | `TESTS` 8537-8571 | sekarang | Pakai sebagai unit test GDScript |
| Bola menabrak menara, bukit, kabin | Lihat 2.5 | 8377-8419 | sekarang | Gedung lain ditembus bola di web |
| Jalan, lari, turbo | Lari 5,0 (bawaan), Shift = jalan 1,4, turbo 50 (X, debug) | `stepGround`, `readMoveInput` 7956-8024 | sekarang | Turbo hanya build debug |
| Jalan otomatis | O = maju terus; di motor S membatalkan | 7962, 9357 | nanti | Kenyamanan |
| Lompat | 3 m/s ke atas + kecepatan jalan, benda inersia; tegak: 0,611 s, puncak 0,458 m; tanpa kendali udara | `jump`, `stepAir` 8241-8268 | sekarang | |
| Mengarung dan berenang | Ambang 1,25 m; renang 1,1 / 1,7 m/s; tidak bisa lompat | `waterAt`, `waterH` 7973-8033 | sekarang | Tanpa tenggelam |
| Kolisi pemain | AABB di (s, za), radius 0,35, dorong sumbu terpendek; [jalan] 61.216 kotak | `collide` (luar 4854) | sekarang | Pakai data ini, bukan fisika Godot, untuk kota |
| Motor pribadi | C di mana pun di tanah: motor datang; rinci 2.7 | `MOTO` 7921-7928, 8034-8195 | sekarang | Free roaming dan kendaraan masuk visi game |
| Mobil parkir dikemudikan | Kode fisika sama dengan motor, cabang `M.car`, V = kamera belakang | 8057-8131, 8588, 8602 | nanti | Model dan kabin di modul 36m |
| Berat terasa (HUD) | g' = (omega r + vT)^2 / r; lari searah 1,104, melawan 0,902; motor 150 km/h 2,02 / 0,34 | `gFeltNow` 9598-9620 | sekarang | Pembeda utama game |
| Klakson, benturan | Klakson dua nada sekitar 415 + 498 Hz, merpati dalam 30 m terbang 1,5 s; benturan dentum rendah | `motoHorn`, `motoCrash` 8186-8195 | nanti | Suara disintesis di modul lain |
| Dek pandang menara 175 m | s 95,61, za 539,26 [jalan]; teras 16 m, badan 10 m; E langsung naik turun | 8196-8239 | sekarang | Landmark |
| Condong di pagar dek | Mata +0,85 m keluar, -0,15 m turun | `deckLean` 8215-8226 | nanti | Detail kecil |
| Lift ke sumbu | 994 m, maks 20 m/s, a 1; 69,7 s, Shift 5x = 13,9 s | `stepLift` 8270-8309 | sekarang | Pengalaman 1 g ke 0 g |
| Kabin lift padat | 3,0 x 2,6 x 3,0 m, pintu 1,4 x 2,2 di +za | `CABIN` 8311-8325 | nanti | Relevan saat melayang dan untuk bola |
| Hub nol-g (melayang) | Dorong 1,2 m/s2, sentrifugal, Coriolis, redaman 0,3; radius 25 m, za 2-60 | `stepFloat` 8326-8356 | sekarang | |
| Terowongan ke dermaga, gerbang B1, wahana | Picu E di hub (za < 7 m, r < 5,5) atau gerbang terminal; hanya kaitannya di sini | 8582, 8586, 8599, 8625-8627 | nanti | Ekspedisi = tahap berikut |
| Tombol E kontekstual | Urutan prioritas di 2.12 | `availableAction`, `doAction` 8581-8634 | sekarang | |
| Duduk di bangku, kafe | E "Duduk / Berdiri" | 8590, 8600, 8610 (modul 43b) | nanti | |
| Bus kota | 3 rute melingkar za 500, 1.250, 1.750; 4 bus per arah; 72 halte [jalan]; menepi 7,0 ke 10,38 m | `BUS` 8645-8650 | nanti | Simulasi di modul lalu lintas |
| Peta besar (M) | Datar 8.000 x 6.283 m, zoom 1-10, keliling berulang | 8641-8800, 9030-9079 | sekarang | Perlu untuk navigasi |
| Penanda peta dan teleport | 22 penanda, tombol 1-9, 0; koordinat bagian 3 | `MAP_MARKS` 8652-8678 | sekarang | Di game teleport = perjalanan cepat atau debug |
| Lapisan distrik dan fasilitas | 14 distrik kota + 2 taman + 4 tani; 8 ikon fasilitas | 8679-8694, 8751-8776 | nanti | |
| Hologram silinder di peta | Garis 3D perspektif, putar sendiri 0,18 rad/s, sorot tempat | `HOLO` 8918-9018 | nanti | Mudah dengan SubViewport |
| Tab peta (Tempat, Fisika, Distrik, Paspor, Legenda) | | 8801-8916 | nanti | |
| Paspor stasiun | 30 cap dengan fakta fisika, cek 0,5 s | `PASPOR_LIST` 8803-8866 | nanti | Kerangka pencapaian Steam |
| Kamera orang pertama | Mata 1,7 m, duduk trem 1,2 m, FOV 70 vertikal, near 0,25 | `updateCamera` 9149-9192 | sekarang | |
| Gerak kepala | Langkah 0,72 / 1,3 m; level mati, halus, normal | `headBob` 9085-9116 | sekarang | Wajib bisa dimatikan |
| Kamera motor | Miring 0,65 x lean, menoleh 110 derajat, getar jalan | `motoCamera` 9117-9137 | sekarang | |
| FOV dinamis | +4 lari, +9 motor kencang | `updateFov` 9138-9148 | sekarang | |
| Kamera luar stasiun (V) | Orbit, zoom 1.500-60.000 m, fokus 1-5, geser | 9152, 9300-9338 | nanti | Mode foto / trailer |
| Input papan ketik, tetikus, sentuh | Sens 0,0022 rad/px; joystick 50 px (sentuh 0,0045) | 9194-9451 | sekarang (sentuh: tidak) | Tambah gamepad |
| Layar mulai, bantuan, tawaran tur, petunjuk | Petunjuk 8 s | 9216-9235, 9270-9284 | sekarang | Desain ulang UI |
| Simpan dan lanjutkan | Tiap 10 s, hanya saat berdiri di tanah | `saveGame`, `loadGame` 9236-9269 | sekarang | Perluas dengan data tani |
| Respawn (R) | s 14, za 625, heading 0, pitch 4 derajat | 7930-7935 | sekarang | |
| Panel uji fisika | Lempar 1-100 m/s (40), elevasi 0-90 (45), jatuh 1-500 m (100), jam, bayangan | 9453-9540 | nanti | Jadikan menu debug / lab |
| HUD ringkas dan lengkap | Zona, distrik, jam, g terasa, trem, Saturnus, bulan, FPS | 9549-9592, 9655-9715 | sekarang (ringkas) | |
| Notifikasi dan baris petunjuk | Toast 4 s + pudar 0,5 s; prompt konteks | `setLabText`, `updatePrompt` 9482-9491, 9625-9652 | sekarang | |
| Resolusi dinamis | Turun 0,1 bila < 50 FPS 2 s, naik bila > 57 FPS 8 s dan 12 s sejak turun, min 0,5 | 9660-9671 | nanti | Di Godot: `scaling_3d_scale` + FSR |
| Sunline dan pendar | Silinder r 6 m, z +-3.920, pendar aditif r 38 | 9721-9763 | sekarang | Sumber cahaya utama |
| Tulang sumbu | 5 modul: torus R 34 r 6 + silinder r 14 x 30 | 9754-9763 | sekarang | |
| Cincin lampu end cap, halo, tepi | Torus R 700 r 10; halo r 55; pita tepi r 0,985 R | 9764-9808 | sekarang | Cahaya senja |
| Awan dinamis | 130 gugus, 638 gumpalan [jalan], h 260-420 m | 9810-9893, 9974-10016 | sekarang | MultiMesh + shader |
| Cuaca | cerah 0,14, berawan 0,5, mendung 0,93; transisi 120 s; N | `WEATHER` 9863-9869, 10017-10029 | sekarang | Hujan di modul 12c membaca peta awan |
| Bayangan awan di tanah | Peta 512 x 1.024, tiap 1,5 s | `CLOUD.drawShadow` 9895-9953 | sekarang | Viewport atau hitung di shader |
| Bayangan cincin end cap | Ortografis 640 m, 2.048 px | `shadowPass` 10032-10071 | sekarang | Lampu arah kedua |
| Bayangan sunline | Jauh 300 m dan dekat 40 m, 2.048 px, penumbra memanjang za | 10073-10142 | sekarang | Lampu arah utama |
| Siklus hari dan laju waktu | Mulai 15:00; 1 menit = 1 jam (bawaan), 10 s, 1 s, berhenti | 10144-10147, 10227-10232 | sekarang | Untuk game bertani mungkin perlu lebih lambat |
| Warna cahaya, kabut, lampu jendela | Rumus 2.10 | `updateLighting` 10157-10226 | sekarang | Salin persis |
| Kabut pagi lapisan tanah | Jam 4,8-9,5, H 30 m, rho 0,0038 | `ATMO` 10149-10156, 10184-10191 | sekarang | Volumetric fog atau pass sendiri |
| Gerhana, percepatan orbit, lompat bulan | T: 1, 100, 1.000, 10.000x; I = lompat gerhana; hanya kaitan di sini | 9366-9367, 9497-9503, 9595-9596 | nanti | Rumus orbit di bagian 2.000-2.700 |
| Tur sinematik, mode foto, musik, suara, kualitas | Tombol Y, F, J, U, Q, K, P | 9351-9391, 9504-9535 | nanti | Isi di modul lain |

## 2. Rumus untuk disalin

### 2.1 Konstanta dan sumbu
R = 1.000, L = 8.000, HALF_L = 4.000, g = 9,81, OMEGA = sqrt(g/R) = 0,09904544 rad/s (0,945814 rpm, periode 63,4374 s, laju lantai 99,045 m/s). CIRC = 6.283,185 m. ART = CIRC/26 = 241,661 m. ART_Z = 250 m. Langkah fisika 1/120 s, paling banyak 12 per frame (lebih dari itu sisa waktu dibuang).

Kerangka dunia = kerangka stasiun yang ikut berputar, tangan kanan, sama dengan Godot (Y ke atas dunia hanya kebetulan; atas lokal berubah menurut theta):
```
theta = s / R ; r = R - h
pos  = ( r cos th, r sin th, za - 4000 )
up   = (-cos th, -sin th, 0)
tan  = (-sin th,  cos th, 0)      # +s, searah putaran
axis = (0, 0, 1)                  # +za
Basis(x = tan, y = up, z = axis)  # surfaceMatrix, tangan kanan, det +1
OMEGA vektor = (0, 0, +OMEGA)
balik: theta = fposmod(atan2(y, x), TAU), za = z + 4000, h = R - hypot(x, y)
wrapS(d) = fposmod(d + CIRC/2, CIRC) - CIRC/2 ; modS(s) = fposmod(s, CIRC)
```
Heading: 0 = +za (ke end cap B), +90 derajat = +s. forward (za, s) = (cos H, sin H). right (za, s) = (sin H, -cos H). Jadi menghadap +za, kanan = -s. Menoleh ke kanan = heading berkurang.

Kamera:
```
flat = axis cos H + tan sin H
fwd = flat cos P + up sin P ; camUp = -flat sin P + up cos P ; right = fwd x camUp
Basis kamera Godot = (right, camUp, -fwd)
look: H -= dx * 0.0022 ; P = clamp(P - dy * 0.0022, -89, 89 derajat)
```

### 2.2 Benda di udara (lompat dan bola)
```
launch(p, v):                                  # kerangka stasiun
  p0 = p
  vin = ( v.x - OMEGA p.y, v.y + OMEGA p.x, v.z )
  a = vin.x^2 + vin.y^2 ; b = 2 (p.x vin.x + p.y vin.y) ; c = p.x^2 + p.y^2 - R^2
  tl = (-b + sqrt(max(0, b^2 - 4ac))) / (2a)   # INF bila a < 1e-12
  tw = waktu z mencapai +-(4000 - 0.5)         # dinding end cap
  tEnd = min(tl, tw) ; hitWall = tw < tl ; t = 0
posAt(t):
  x = p0.x + vin.x t ; y = p0.y + vin.y t ; z = p0.z + vin.z t
  C = cos(OMEGA t) ; S = sin(OMEGA t)
  return ( x C + y S, -x S + y C, z )
tiap langkah: t = min(t + dt, tEnd) ; pos = posAt(t) ; selesai bila t >= tEnd
hasil: busur = wrapPi(atan2(p.y, p.x) - thetaLepas) R (+ = searah putaran), aksial = p.z - z awal
```
Solusi analitik, jadi tidak tergantung FPS. Pakai float ganda (float GDScript sudah 64 bit; Vector3 32 bit, simpan p0 dan vin sebagai float terpisah).

Uji: tegak 20 m/s = 3,92 s, +10,46 m. Jatuh 10 m = 1,439 s, -0,953 m. Jatuh 100 m = 4,89 s, -33,30 m. 40 m/s 45 derajat searah = 3,33 s, +107,8 m; melawan = 9,74 s, -204,3 m. Lompat 2 m/s = 0,408 s, +0,011 m. Toleransi 1% atau 0,005. Semua lulus di web [jalan].

Lompat: p = titik kaki, v = up * 3 + tan * vT + axis * vA. Mendarat bila t > 0,05 dan h <= groundH > 0 (bukit), atau h <= tinggi dek dan onDeck(margin 0,3), atau lantai rumah pemain, atau tEnd. Kena dinding end cap: ambil kecepatan dari selisih 1 ms, nolkan z, launch ulang.

### 2.3 Lempar, jatuhkan
Lempar: p di h pemain + 1,5 m. v = (axis cos H + tan sin H) speed cos(el) + up speed sin(el); di tanah tambah tan vT + axis vA. Pitch kamera TIDAK dipakai, elevasi dari panel (45).
Jatuhkan: 5 m di depan pemain, h = min(tinggi panel, 995), v = 0 (relatif lantai).
Dari dek: h0 = 175 + 1,5; along = |sin H| >= |cos H|; ext = max setengah lebar kotak menara di bawah dek + 2; k = ext / max(|cos H|, |sin H|); s = DECK.s + sin H k R/(R - h0), za = DECK.za + cos H k. Hasil 6,955 s, melenceng -85,67 m (angka 85,7 di peta).
Dari hub: p = mata + 0,8 fwd, v = F.vel, lempar tambah fwd * speed (arah pandang penuh). Dari lift: di za + 1,0, h kabin + 1,5, v = up * v * dir.

### 2.4 Garis prediksi
Nyata: 72 titik posAt(tE i/71), tE = min(tEnd, 60). Pembanding: g0 = OMEGA^2 r0, vu = v . up, tF = (vu + sqrt(vu^2 + 2 g0 h0)) / g0, titik = p + v t - 0,5 up g0 t^2, gambar separuh tiap ruas (putus-putus), berhenti saat hypot(x, y) > R + 0,05. Perbarui tiap 0,1 s selama B ditahan; lepas = lempar. Warna #ffd24a dan #b8bcc4.

### 2.5 Tumbukan bola
- Bukit: t > 0,05 dan h <= groundH(s, za) = selesai.
- Menara ikon: dth = wrapPi(atan2(y, x) - DECK.s/R), x' = |r sin dth|, h' = R - r cos dth, z' = |za - DECK.za|; kena bila di dalam salah satu DECK.boxes (bagian 3).
- Kabin lift diam: wilayah 0 dalam, 1 pintu, 2 luar, 3 dinding; perpindahan sah 0-0, 0-1, 1-1, 1-2, 2-2; selain itu komponen lokal yang menembus dikali -0,5 lalu launch ulang. Diam bila v < 0,05 dan tinggi < 0,4.
- Gedung lain, pohon, trem: tidak ada tumbukan di web. Untuk game sebaiknya ditambah (raycast antara pos lama dan baru).

### 2.6 Pemain di tanah
```
f, s dari WASD/panah + joystick ; bila |(f,s)| > 1 normalisasi ; auto: f = max(f, 1)
speed = turbo ? 50 : Shift ? 1.4 : 5.0
air: depth > 1.25  -> renang: Shift 1.1, tanpa Shift 1.7
     depth > 0.15  -> speed *= 1 - 0.55 depth / 1.25
vA = (f cosH + s sinH) speed ; vT = (f sinH - s cosH) speed      # langsung, tanpa percepatan
za = clamp(za + vA dt, 1, 7999) ; theta += vT dt / R             # di dek: / (R - 175)
collide(0.35) ; h = tinggi tanah atau air
```
Air: `waterAt` sungai: dd = |za - riverZ(s)| / sqrt(1 + riverZ'^2); bila dd < 20 dan bukan di jembatan: surf = groundH0, depth = min(2.5, (20 - dd) 0.35). Danau: q = hypot(ds/rs, dz/rz) < 1: surf 0, depth = min(3, (1 - q) min(rs, rz) 0.15). Renang: h = surf - (1,7 - 0,3) (mata 0,3 m di atas air), mengarung: h = surf - depth. Near kamera 0,1 di air dan kabin mobil, selain itu 0,25.
Sungai: riverZ(s) = 2500 + 110 sin(3 t + 0,7) + 55 sin(7 t + 2,1), t = TAU s / CIRC, lebar 40, permukaan -4 m, tebing 7 m (luar 4343, 4427, 4452).

collide(radius) (luar 4854): sel 32 m, kunci (cs mod 1000) x 1000 + cz. Dua putaran; tiap kotak [cs, cz, hs, hz]: px = hs + radius - |ds|, pz = hz + radius - |dz|; bila keduanya > 0 dorong di sumbu yang lebih kecil. Kotak selalu sejajar sumbu dan tanpa tinggi: pemain tidak bisa berjalan di bawah atau di atas benda.

g lokal = OMEGA^2 (R - h) / g. Berat terasa = (OMEGA r + vT)^2 / r / g, 0 di udara dan saat melayang. HUD kuning bila selisih dari 1 > 0,05.

### 2.7 Motor (dt = 1/120, urutan persis)
Konstanta: WB 1,34 m, vMax 16,9 m/s, vSport 42,3, mundur 1,6, gigi [11, 17, 24, 31, 37, 43,5]. Mobil memakai kode yang sama, nilai dalam kurung siku.
```
sport = Shift ; tiap 0.25 s surf = surfaceAt(s, za) ; paved = hard atau wood
r = R - h ; gF = (OMEGA r + v sin hd)^2 / r / 9.81 ; gA = gF * 9.81
mu = (paved ? 0.85 : 0.55) * (1 - 0.35 basah)
vmax = sport ? 42.3 : 16.9 ; thr = max(f,0) ; brk = max(-f,0)
M.thr += (thr - M.thr)(1 - exp(-dt/0.12)) ; a = 0
bila v >= -0.1:
  push = min( sport ? 5.0 : 3.2 [4.0 : 2.7], 190 [75] / max(v,1) ) * clamp((vmax - v)/1.5, 0, 1)
  a += M.thr * min(push, mu gA)
  brk > 0: a -= v > 0.3 ? brk 0.9 mu gA : brk 1.2
  thr < 0.05 dan v > 1: a -= 0.5
selain itu: thr > 0: a += thr 0.9 mu gA ; brk > 0: a -= brk 1.2
a -= sign(v) * ( (paved ? 0.012 : 0.05) gA + 0.00095 [0.0005] v^2 )
v0 = v ; v += a dt
tanpa gas dan rem: v tidak boleh berganti tanda (jadi 0) ; v0 > 0.3 dan v < 0 dan rem: v = 0
v = clamp(v, -1.6, 44.415) ; tanpa input dan |v| < 0.15: v = 0 ; acc = (v - v0)/dt
steer += (s - steer)(1 - exp(-dt/0.12)) ; av = |v|
yawMax = min( av/WB tan 0.6, 0.75 mu gA / max(av, 0.5), 1.4 )
yaw = -steer yawMax (v < 0 ? -1 : 1) ; hd += yaw dt
leanT = clamp(atan(-v yaw / gA), -0.8, 0.8)      [mobil: clamp(0.012 v yaw, +-0.045)]
lean += (leanT - lean)(1 - exp(-dt/0.18))
za = clamp(za + v cos hd dt, 2, 7998) ; s = modS(s + v sin hd dt)
collide(0.45) [mobil: tiga titik di sumbu, radius 0.95]
  dorongan (ps, pz): into = -(ps sin + pz cos)/len * tanda ; into > 0.3: v *= 1 - into ;
  |v| > 3.5 dan into > 0.6: tabrakan (v = 0, shake = min(1, v/12))
masuk air (margin 0.6 [1.4]): kembali ke posisi lama, v = 0 ; ujung za: v = 0
h = groundH ; hf, hb = groundH di +-0.67 m [WB/2]
dive = acc < 0 ? -0.035 min(1, -acc/8) : 0.012 min(1, acc/4)
pitch += (atan2(hf - hb, WB) + dive - pitch)(1 - exp(-dt/0.12))
vh = dh/dt ; vhS halus 0.08 s ; ag = clamp(dvhS/dt, -8, 8)
svy += (-180 sy - 20 svy - ag) dt ; sy = clamp(sy + svy dt, +-0.04)
look: kembali ke 0 (exp(-dt/0.5)) setelah 1.2 s tetikus diam dan av > 1.5
gigi: naik bila av > 0.95 GEARS[g-1], turun bila av < 0.7 GEARS[g-2], 0 bila diam
rpmT = g==0 ? 1100 + 3800 thr : min(7800, 1800 + 6000 av/GEARS[g-1] (0.85 + 0.15 thr))
       [mobil: 800 + 2600 thr ; min(6400, 1300 + 4800 ...)] ; rpm halus 0.09 s
```
Model motor: surfaceMatrix(s/R, za, h) x RotY(hd) x RotX(-pitch) x RotZ(lean), maju = +z lokal, +x lokal = kiri. Mata (0; 1,36; -0,16) + 0,5 sy. Kamera memakai 0,65 lean, look + = menoleh kiri, maks 110 derajat, pitch -70..60. Parkir lean -0,13. Turun hanya bila |v| < 2,8, ke kiri 0,95 m, kanan bila terhalang. Naik: motor parkir < 4 m dipakai, selain itu motor muncul di posisi pemain. Pitch awal -12 derajat.
Permukaan (luar 15833): warna peta lahan; saturasi < 0,15 = hard, r > g dan sat > 0,3 = dirt, selain itu grass; rumah Cooper = wood. Di Godot lebih baik peta jenis permukaan 8 bit.

### 2.8 Lift dan hub
```
tempuh = naik ? 1000 - r : r - 6 ; sisa = naik ? r - 6 : 1000 - r       # topR = 6
v = min(20, sqrt(2 (tempuh + 0.5)), sqrt(2 max(sisa, 0))) * (Shift ? 5 : 1)
r -= dir * min(v dt, sisa) ; h = 1000 - r ; theta 0.06 ; za 4
```
Naik selesai: melayang di h = 994 + 1,7, up dan tan DIKUNCI pada nilai lift. Turun selesai: h 0, za 7. L dari mana pun di tanah memindahkan pemain ke lift.
```
a = clampLen(fwd f + right s + camUp u, 1) * 1.2                         # u: Space +1, C / Ctrl -1
a.x += OMEGA^2 x + 2 OMEGA vy ; a.y += OMEGA^2 y - 2 OMEGA vx ; a -= 0.3 v
v += a dt ; p += v dt                                                   # Euler semi-implisit
kabin: perpindahan wilayah tidak sah (radius 0.35): p batal, v *= -0.3
r > 24: p dijepit ke 24, komponen v keluar dibuang ; za dijepit 3..59
```

### 2.9 Trem dan pintu
```
dwell > 0: dwell -= dt, v = 0, selesai
v = min(25, sqrt(2 (|za - from| + 0.5)), sqrt(2 |goal - za|)) ; za += tanda * min(v dt, sisa)
tiba (sisa <= 1e-6): from = goal, dwell = 12, balik arah di ujung, target += dir
awal: za 625, target 2, dir +1, dwell 12
open = dwell > 0 ? smoothstep(0, 1, min(12 - dwell, dwell - 0.6) / 1.2) : 0
daun e = +-1 di pintu d: x = sx (1.335 + 0.07 min(1, 4 open)), z = d + e (0.325 + open 0.6)  # hanya sx = +1
```
Lampu ujung: searah gerak (1,2 + 2,5n; 1,15 + 2,3n; 1 + 2n), belakang (0,5 + 1,2n; 0,04; 0,03). Strip kabin (1 + 2,2n; 0,96 + 2n; 0,88 + 1,6n). n = uNight.

### 2.10 Siklus hari (h = jam, ov = mendung, cov = tutupan)
ss = smoothstep(a, b, x). mix(a, b, t) per kanal. Jam awal 15; jam += dt x laju (1/60, 1/10, 1, 0 jam per detik).
```
day    = ss(5.5,7.5,h) (1 - ss(17.5,19.5,h))
golden = min(1, exp(-((h-18.2)/1.1)^2) + 0.6 exp(-((h-6.6)/0.9)^2))
sunline  = (0.04 + 0.9 day)(1 - 0.5 ov) ; sunCol = (1, 0.97 - 0.14 golden, 0.92 - 0.32 golden)
land = (0.3104, 0.3504, 0.1388) linear   # rata-rata peta lahan
tint[i] = 0.7 land[i]/lum(land) + 0.3 [0.8,1.024,1.353][i] ; ambDay = tint * 0.197 / lum(tint)   # lum = 0.2126,0.7152,0.0722
amb = mix(mix((0.02,0.025,0.045), ambDay, day), (0.2,0.14,0.09), 0.6 golden (1 - 0.6 ov))
amb = mix(amb, (0.16,0.17,0.19)(0.15 + day), 0.6 ov)
capI = 0.05 + 0.25 day + 1.1 golden (1 - 0.35 ov) ; capCol = (1, 0.7, 0.36)
sunI = 0.12 * ECL.k (0 saat gerhana penuh) ; sunCol2 = (1, 0.96, 0.9)
sunDir stasiun = Rz(-OMEGA t) * (0, sin 25, cos 25 derajat)
fog(sRGB) = mix(mix((0.05,0.06,0.09),(0.68,0.76,0.86),day),(0.86,0.66,0.46), min(1,0.75 golden)(1 - 0.5 ov))
fog = mix(fog, (0.08+0.5day, 0.085+0.52day, 0.1+0.53day), 0.7 ov)
mist = ss(4.8,6,h)(1 - ss(7.2,9.5,h))(1 - ov) ; fog = mix(fog, (0.80,0.78,0.74)(0.25+0.75day), 0.6 mist)
density = 0.00015 (1 + 0.25 cov + 0.9 ov) + 0.00015 (lapisanTanah ? 1 : 4) mist
faktor kabut = 1 - exp(-(jarak density)^2)
uNight = 1 - ss(5.8,7.2,h)(1 - ss(17.8,19.4,h))
```
Lampu jendela, porsi menyala: kantor 0,25 + 0,75 ss(5; 7,5; h)(1 - ss(21; 23,5; h)); hunian dengan hl = h < 12 ? h + 24 : h: 0,25 + 0,75 ss(16,19,hl)(1 - ss(23; 25,5; hl)) + 0,3 ss(5; 6,5; h)(1 - ss(7,5; 9; h)).
Warna visual, I = 0,04 + 0,9 day: inti sunline (0,25 + 1,2I; 0,24 + 1,15I(1 - 0,1 golden); 0,22 + 1,05I(1 - 0,3 golden)); uI pendar 0,15 + 1,1I; cincin cap (0,3 + 1,6c; 0,2 + c; 0,08 + 0,45c) dengan c = capI; halo cap 0,15 + 0,85c.

Nilai periksa (ov 0, cov 0,5): jam 0 sunline 0,04, capI 0,05, night 1. Jam 6,5 day 0,5, golden 0,593, capI 0,827, mist 1. Jam 12-15 sunline 0,94, amb (0,178; 0,208; 0,139), capI 0,30. Jam 18,2 sunline 0,686, amb (0,173; 0,147; 0,099), capI 1,33. Mendung penuh (ov 0,935) siang: sunline 0,501, kabut (0,615; 0,659; 0,709), density 3,11e-4.

Persamaan cahaya permukaan (luar, `stationLight` sekitar 1780-1810), n normal, d = n . up:
```
col  = sunCol sunline max(0.55 + 0.45 d, 0.1) * bayanganSunline
col += amb (0.7 + 0.3 d)(1 - 0.75 atap) * AO
tiap cincin cap k: dv = (rim * 700, +-4000) - p ; fall = 1/(1 + (|dv|/2200)^2)
  col += capCol capI fall max(n . L, 0) * bayanganCap (1 - 0.6 atap)(0.5 + 0.5 AO)
col += sunCol2 sunI * (sinar lewat kaca cap: r di cap < 0.95-1.0 R) * max(n . sunDir, 0)(1 - 0.8 atap)
```
Tidak ada lampu mesin di web, semua bahan unshaded dikalikan col. Di Godot: DirectionalLight3D A = -up di posisi pemain tiap frame (sunline), DirectionalLight3D B = arah ke cincin cap terdekat, ambient lewat WorldEnvironment; atau `light()` khusus untuk benda jauh karena arah atas berubah per benda (kota di atas kepala harus terang dari sumbu, bukan dari arah lokal pemain). Untuk dunia jauh shader sendiri dengan rumus di atas lebih benar.

### 2.11 Awan dan cuaca
Data: LCG sd = sd x 16807 mod 2147483647, rr = sd/2147483647, seed 99, 130 gugus. Urutan panggilan: th = rr TAU, za = 300 + 7500 rr, h = 260 + 160 rr, rank = rr, ph = rr TAU, rate = TAU/(360 + 540 rr), vs = (rr - 0,5) 1,2; n = 4 + floor(3 rr) gumpalan: ds = (rr - 0,5)150, dz = (rr - 0,5)190, dh = (rr - 0,5)30, size = 80 + 70 rr, ph, var = floor(4 rr).
```
k = clamp(lajuJam * 60, 1, 20) ; wdt = dt k ; T += wdt
cover menuju target maks wdt/120 per langkah ; ov = ss(0.55, 1, cover) ; grow = 1 + 0.9 ov
auto: tiap 240-480 s; cerah -> berawan, mendung -> berawan, berawan -> cerah / mendung 50:50
za += (1.8 + 0.6 sin(3 th + 0.002 T)) wdt ; za > 7800: za -= 7500
th += (vs + 0.5 sin(za/1200 + 0.001 T)) / (R - h) wdt
q = 0.65 rank + 0.35 (0.5 + 0.5 sin(T rate + ph))
w = ss(q - 0.1, q + 0.1, cover) * ss(300,700,za)(1 - ss(7400,7800,za))
gumpalan: br = 0.85 + 0.15 sin(0.004 T + ph) ; ukuran = w > 0.005 ? size grow br (0.55 + 0.45 w) : 0
  alfa = w (0.8 + 0.2 br) ; th' = th + ds grow/(R - h) ; za' = za + dz grow ; r = R - h - dh
```
Billboard menghadap kamera, atlas 2 x 2 (4 bentuk). shade = offset . up (-0,5..0,5): warna = uCol mix(uBase; 1,06; ss(-0,45; 0,4; shade)), uBase = 0,62 - 0,26 ov; alfa global 0,9 + 0,08 ov; kabut f: mix(col, fog, 0,8f), alfa x (1 - 0,5f) x ss(20, 120, jarak). uCol: rgb = sunCol (0,25 + 0,9I) + amb + golden(1 - 0,6 ov)(0,25; 0,12; 0), saturasi 1 - 0,7 ov terhadap lum (0,3; 0,55; 0,15), x (1 - 0,5 ov), biru x 1,02.
Bayangan awan: peta u = theta/TAU, v = 1 - za/L, 512 x 1.024, cakram aditif gradien 90/255 pusat ke 0 tepi, jari-jari 0,35 ukuran keliling dan 0,35 ukuran (1 + h/300) sepanjang za; catatan: web tidak memakai grow di sini. Peta pantulan: jari-jari 0,42, putih 255 / 190 di 0,55 / 0. Diperbarui tiap clamp(3/k; 0,25; 1,5) s.

### 2.12 Bayangan dan prioritas aksi E
Sunline: kamera ortografis di titik kaki + up x 420, menghadap lantai, up kamera = +za, near 1, far 470. Jauh: kotak 300 m, 2.048 px. Dekat: 40 m, 2.048 px. Pusat dibulatkan ke kelipatan texel (0,146 m dan 0,0195 m) di s dan za. Aktif bila sunline >= 0,15 dan bukan kamera luar. Penumbra: tajam di arah keliling, kabur searah za setengah lebar max(0,75 x tinggi penghalang; 0,25) m; bobot elemen garis u: max(n . (up + 0,75 u za), 0) / |..| / (1 + 1,7 u^2).
Cap: titik kaki + arah ke (rim 700, za cap terdekat) x 1.200, kotak 640 m, near 1, far 2.600, aktif bila capI >= 0,15.
"Unroll": sebelum render kedalaman tiap vertex dipindah ke bidang singgung: er(th0) r + tan(th0)(dth R), z tetap; |dth| > 0,8 rad dibuang. Di Godot bayangan bawaan tidak bisa di-unroll tanpa mengubah vertex; untuk radius 40-150 m kesalahan arah cahaya 2,3-8,6 derajat, bisa diterima.
Prioritas E: lewati perjalanan, turun trem, kereta, bus, terowongan (melayang), turun motor / mobil, rumah pemain, berdiri dari kursi, naik trem (< 14 m), stasiun, bus, plakat Cooper (< 4), plakat air mancur (< 3,5), lift (< 8), naik menara (|ds| < 6, |dz| < 4 dari pintu za DECK.za - 20,26), turun menara, gerbang B1 (< 4), duduk, motor (< 2,5), mobil.
Dek: ds nyata = wrapS(s - DECK.s) x 0,825; pemain dijepit |.| <= 7,5 dan di luar 5,35.

### 2.13 Kamera jalan, FOV, kolam lampu
```
fase += jarak / (v > 3 ? 1.3 : 0.72) ; langkah kaki (suara) saat fase melewati bilangan bulat
run halus 0.25 s ; amp halus 0.15 s (mulai) / 0.22 s (berhenti)
pegas mendarat: vy -= level min(2.2, 0.35 + 1.1 lamaUdara) ; vy += (-140 y - 16.5 vy) h ; y += vy h
a = level amp ; ph = TAU (fase - 0.12 run) ; sw = sin(PI fase)
oy = -a (0.018 + 0.018 run) cos ph + napas 0.004 sin(TAU 0.23 t) + y
ox = a (0.012 + 0.006 run) sw ; roll = a (0.35 + 0.4 run) derajat sw
pitch = -a (0.12 + 0.28 run) derajat cos ph + 0.25 y
renang: L = level (0.6 + 0.4 min(1, v)) ; oy = L (0.035 sin(TAU 0.42 t) + 0.02 sin(TAU 1.1 t min(1, 0.3 + v))) ; roll = 1.4 derajat L sin(TAU 0.31 t)
FOV target = 70 + 4 run amp + 9 mv^2 ; mv = clamp((|v| - 6)/22, 0, 1) ; halus 0.35 s ; kabin mobil dasar 54.6, +4
```
Kolam trem di tanah (luar, `tramPoolL`): along = dz dir - 9, w = 0,9 + 0,12 max(along, 0); berkas exp(-ds^2/w^2) ss(-0,5; 2; along)(1 - ss(10, 26, along)) x 1,3 + pendar sisi 0,55 exp(-(|ds| - 1,9)^2 / 1,6)(1 - ss(8, 10, |dz|)); warna (1; 0,9; 0,75) x night.
Pendar sunline (aditif, silinder r 38, sisi dalam bila kamera r < 40): dist = jarak terdekat garis pandang ke sumbu; g = (0,85 exp(-(dist/11)^2) + 0,3 exp(-dist/26)) x pudar 60 m di ujung; warna = pow((1; 0,95; 0,85) g uI 0,55; 2,2).
Halo cap: pow(max(n . v, 0); 2,5) uI 0,5 warna (1; 0,72; 0,38), lalu pow 2,2. Pita tepi (cincin 0,9R-R di za 1,5 dan 7.998,5): r = |p|/R, g = exp(-((r - 0,985)/0,012)^2) + 0,35 exp(-((r - 0,96)/0,04)^2), x (0,75 + 0,25 cos(96 sudut)) x uI 0,9.

## 3. Data peta

Konvensi: s = busur keliling di lantai (m, 0..6.283,185, + = searah putaran), za = jarak dari end cap A (0..8.000), h = tinggi ke arah sumbu. Lokal model: x = +s, y = atas, z = +za, asal di permukaan lantai. Untuk Blender (Z atas) ekspor glTF: X Blender = s, Z Blender = atas, Y Blender = -za. Warna string = sRGB, larik angka = linear.

Larik:
- `BUILD[tipe]`: [s, za, w (s), d (za), h, elev, warna, gaya, depan, p1, p2, kaca]. kaca 1 = menara kaca, 2 = mahkota.
- `propList`: [s, za, sx, sy, sz, h dasar, warna, kolisi]; [jalan] 1.130 isi. `eq`: [s, za, sx, sy, sz, h, warna].
- `treeList`: [s, za, skala]. `STREET_TREES` subset. Pohon yang tergambar masih disaring nearRing (14 m) dan homeClear.
- `parkBlocks`: [s0, za0, s1, za1, plaza, jalurSilang]. `COL.items`: [s, za, setengah s, setengah za].
- `TRAM.stops`: {za, name}. `TRAM_SEATS`: [x, z, hadap za]. `HILLS`: {s, za, h, rs, rz}, gauss h exp(-((ds/rs)^2 + (dz/rz)^2)).
- `SPOTS`: {s, za, heading derajat, pitch derajat, name}. `DECK.boxes`: {hs, hz, h0, h1}.
Saran: ekspor larik ini dari web yang berjalan ke JSON atau biner. RNG kota berantai (rnd() dipanggil ribuan kali lintas modul), jadi menulis ulang urutannya di GDScript berisiko meleset.

**Halte trem** (as rel s = 0; peron di +s): Spaceport 120, New York 625, Pasar New York 1.125, Kairo 2.125, Taman Nil 2.950, Pampas 4.800, Utilitas 6.650, Museum Cooper 7.250. Peron 4,7 x 0,35 x 26 m, pusat s 3,8 (1,45-6,15). Garis kuning s 1,55 lebar 0,2; jalur pemandu 0,6 m mulai 0,2 m dari tepi; pelat 1,2 x 1,0 m. Atap 3,1 x 0,05 x 9,2 miring -0,04 rad pusat (4,9; 3,0); kasau di za -4,2, -2,1, 0, 2,1, 4,2; tiang 0,12 di (6,0; +-4) tinggi 0,35-2,95 (berkolisi); bangku 3,2 m, 5 papan di s 5,415-5,775, h 0,78, sandaran miring 0,14 rad, menghadap rel; papan nama 0,5 x 2,0 biru di (3,38; 2,68).

**Trem**: badan 2,65 lebar x 18 panjang, lantai 0,35, atap 2,95, pintu di z -3,8 dan 3,8 lebar 1,3. Panel bawah 0,35-1,05, strip emas #d8a24a di 0,97, kaca 1,05-2,53, pita atas 2,53-2,95, tiang jendela tiap 1,9 m. Bogie z +-5,8, roda r 0,33 di x +-0,72. Hidung: tonjolan bawah 0,04 + 0,34(1 - |u|^2,3)(0,55 + 0,45 ss) untuk y 0,30-1,10, visor atas 0,05 + 0,15(1 - |u|^2,3) untuk y 2,45-3,07; kaca depan 2,55 x 1,45 miring 0,12 rad. Unit atap 1,6 x 0,35 x 3,2 di z -2,5 dan x 2,2 di 3,5. Kursi: baris z -7,9, -7,0, -6,1, -5,2, -2,5, -1,6, -0,7, 0,2, 1,1, 2,0, 5,6, 6,5, 7,4; x +-1,025 (jendela) dan +-0,585 (lorong); hadap ke tengah. Bodi #e9e7e2, atap #b9bcc0, kursi #26466e, pegangan #e0b020. Tidak ada kolisi badan trem dan trem tidak menabrak apa pun.

**Rumah Cooper**: pusat s 300, za 7.300, tidak diputar; depan menghadap -za (ke end cap A), pintu di za 7.295. Lebar w 14 (s), d 10 (za), tebal dinding 0,3. Koordinat lokal:
- Lantai 1 tinggi 3,0; lantai 2 sampai 5,8. Pintu lubang 1,6 x 2,2 di x 0. Kusen 0,12.
- Jendela lantai 1 (1,0 x 1,5, pusat y 1,75): depan x -4,8, -2,6, 2,6, 4,8; belakang x 2,4, 5,0; samping z +-2,2. Lantai 2 (0,9 x 1,3, y 4,45): depan dan belakang x -4,5, 0, 4,5; samping z +-2,2. Loteng 0,7 x 0,9 di kedua pelana, y 6,9.
- Atap pelana seng merah, bubungan sejajar s, 35 derajat, tinggi 3,50 (puncak 9,30), tritis 0,55 (za) dan 0,5 (s). Cerobong bata 0,9 x 5,2 x 0,9 di (4,5; 1,4), pusat y 7,4, tudung di 10,05.
- Beranda depan dan sisi +s: dalam 2,45, lantai y 0,25, tiang 0,16 tinggi 2,75. Tiang depan x -7,05, -3,9, -1,3, 1,3, 3,9, 9,5 di z -7,5; samping x 9,5 di z -2,2, 0,6, 3,4. Pagar 0,92 m dengan celah x -1,3..1,3 di tangga (2 anak tangga). Beranda samping berakhir z 3,4. Atap beranda y sekitar 3,2, miring 0,06 rad.
- Interior: rak buku Murph pusat (-3; 4,4) 3,5 x 2,2 x 0,6; meja pusat (2; 1) 2 x 0,8 x 1,2; plafon 3,0; daun pintu terbuka di (0,78; -4,4). Plakat (3; -9) 1,2 x 1,4 x 0,2.
- Truk (-15; -12): 2,0 x 5,2 m, moncong ke -za, warna #46677f.
- Kolisi: dinding belakang, dua samping, dua ruas depan (celah 1,6 m), tiang 0,1, pagar 0,05, truk 1,05 x 2,6, rak, meja, plakat, semuanya setengah ukuran. Lantai dan beranda TIDAK menaikkan pemain (h tetap 0, kaki menembus lantai beranda 0,25 m); perbaiki di Godot.
- Warna: siding putih (sekitar 232-242), trim #f2f0ea, batu #8c877d, seng #8a2a1e, pintu #6a4a32. Halaman s 230-390, za 7.255-7.360. Lumbung dan silo dibuat di modul lain.

**Lapangan baseball**: konstanta awal `FIELD` (520, 2.990) TIDAK terpakai, ditimpa. Home plate sebenarnya s 4.389,90, za 1.625 [jalan], sel s 4.349,90-4.591,56, za 1.500-1.750. u = +s dari home, v = +za; lapangan menghadap +s. Base di (19,40; -19,40), (38,79; 0), (19,40; 19,40); pitcher 18,44, gundukan r 2,74 tinggi 0,25; infield r 28,96 dari pitcher; home r 3,96. Pagar r(th) = 91 + 16 cos(2 th) untuk |th| <= 45 derajat, kayu 2,4 m, 36 ruas; tiang foul 12 m kuning; warning track 4,5 m. Backstop r 17, sudut 129,6-230,4 derajat, 12 ruas, 6 m. Pagar samping 1,2 m, 10 m di luar garis foul, t 4-86. Dugout t 14, 11 x 2,4 m; tribun 5 tingkat 14 m di t 28 (0,45 x 0,75 per tingkat). Tiang lampu 22 m di (-16; +-26), (46; +-64), (100; +-44). Papan skor (114; 6,2). Tribun hanya kolisi kotak 11 x 11 m, tidak bisa dinaiki. Tekuk model: a = u/R, posisi ((R - y) sin a, R - (R - y) cos a, v), diputar a di sumbu za; di pagar tengah lantai naik 5,7 m.

**Menara ikon / dek**: pusat s 95,605, za 539,261 [jalan]. Kotak (setengah s, setengah za, h0-h1): podium 23,21 x 20,26 0-9; 17 0-70; 14 70-115; 11 115-150; 8 150-175; 5 175-185; antena sampai 221. Dek h 175, setengah 8, badan 5, naik muncul di za DECK.za - 6,5 menghadap -za. Turun muncul di za DECK.za - 22,76.
**Lift**: theta 0,06 (s 60), za 4, kabin +-1,5 x 2,6 x +-1,5. **Air mancur**: s 40,70, za 657,39, plakat za 663,79, kolisi +-4,6; geser pancuran 10 m/s 1,37 m. **Pompa**: s 2.979,35, za 6.481,89; akuaduk za 2.381,66 di s 3.141,59.

**Tempat (s, za, heading, pitch)** [jalan]: spawn 14, 625, 0, 4. Cooper 300, 7.281, 0, 3. Bukit 640, 7.560, -127,4, -4. Jagung 238,64, 7.374,11, 0, 2. Gandum 5.872,78, 4.949,04, 16,4, 3. Skyway 3.143,59, 1.400, 0, -62. Baseball 4.382,90, 1.625, 90, 1. Spaceport 110, 218, 180, 4. Air mancur 40,70, 669,39, 180, 8. Hutan 2.634,50, 4.600, -34,4, 6. New York 40,70, 657,39, 155,1, 18. Pasar New York 64,16, 1.053,5, 90, 0. Pasar tani 50, 2.931,5, 90, 0. Akuaduk 3.071,59, 2.347,27, 63,8, 4. Pompa 3.007,35, 6.494,5, -100, 5. Danau 4.100, 5.426, 0, -3. Cincin 600, 5.000, 90, 2. End cap B 300, 7.800, 0, 28. Pusat New York persis di pusat kolam air mancur (web hanya mendorong keluar lewat kolisi saat bergerak): geser di Godot.

**Bukit area Cooper**: (640, 7.560) h 16, rs 85, rz 120; (150, 7.680) h 8, rs 70, rz 80; (837,09, 7.092,61) h 9,13, rs 85,5, rz 127,7. Total 23 bukit. Tinggi akhir dikalikan masker rata (jalan, sungai, halaman), jadi ambil dari `TER.h`, bukan dari daftar ini.

**Peta (M)**: x = za, y = s relatif rel trem; pemain segitiga #ff5a3c arah heading (0 = kanan, 90 = bawah). Batas distrik: k = 2, 6, 10, 13, 16, 20, 24 x ART untuk za 150-2.600 dan za 1.250. Hologram: a = s/R + rot, x = za - 4.000, y = -r cos a, z = r sin a, yaw 0,22, pitch 0,42.

## 4. Cakupan baca
- Dibaca penuh berurutan: 6841 sampai 10244 (3.404 baris), tidak ada yang dilewati.
- Dibaca di luar bagian, sebagian baris panjang terpotong saat ditampilkan: 1331-1412, 1435-1890, 2660-2716, 4179-4210, 4297-4303, 4335-4480, 4560-4635, 4842-4899, 5408-5475, 5500-5540, 5797-5820, 10245-10360, 13237-13275, 15833-15850, 20185-20194, 20776-20794, 20994-21012, 25177-25210, 26146-26200.
- Tidak dibaca (hanya dipanggil dari bagian ini): model motor dan mobil, kereta 37, bus 38, rumah pemain 38h, PORT dan wahana, suara, tur, mode foto, bangunan menara lift, terminal, lalu lintas, hujan, pejalan kaki, orbit dan gerhana.
- Diverifikasi dengan menjalankan: nilai [jalan], enam uji fisika, dan nilai periksa 2.10 (hitung ulang Node). Belum diuji di Godot. Mobil, prediksi, dan kabin hanya dibaca, tidak dimainkan.
