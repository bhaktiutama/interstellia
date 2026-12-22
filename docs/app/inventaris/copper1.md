# Copper Corn Station, inventaris bagian 1 (baris 1 sampai 3298)

Sumber: `experiences/cooper-station/index.html` commit f8e49ba. "luar" = kodenya di atas baris 3298; di bagian ini hanya ada tombol, teks, atau saklarnya, jadi angka di baris itu berasal dari teks UI dan perlu dicocokkan dengan bagian lain. Angka bertanda (hitung) saya hitung ulang dari rumus.

Kolom game: **sekarang** = wajib untuk duplikat tahap awal, **nanti** = setelah peta dan jalan kaki beres, **tidak** = khusus web.

## 1. Tabel fitur

### 1a. Dunia, cahaya, langit

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Silinder stasiun | R 1.000 m, L 8.000 m, keliling 6.283,185 m; tanah = sisi dalam; end cap di z = -4000 (A) dan +4000 (B) | `CONFIG` 1331-1364 | sekarang | dasar semua koordinat |
| Gravitasi dari putaran | omega = sqrt(g/R) = 0,0990454 rad/s, periode 63,4374 s, 0,9458 rpm, lantai 99,045 m/s; g(h) = 9,81 x (1 - h/1000) | 1365-1367 | sekarang | arah "bawah" radial per benda |
| Zona sepanjang sumbu | 7 zona, lihat bagian 3 | `CONFIG.zones` 1355-1363 | sekarang | tata letak |
| Titik mulai | za 625, theta 0,014 rad (s = 14 m), heading 0, pitch 4 derajat; boulevard dekat halte Pusat kota | `CONFIG.spawn` 1353 | sekarang | sama dengan web |
| Cahaya sunline (garis di sumbu) | siang 0,9 x max(0,55 + 0,45 dot(n, atas), 0,1) x bayangan; warna (1, 0,97, 0,92) | `stationLight` 1824-1850 | sekarang | ciri utama tampilan; Godot tidak punya lampu garis, tulis di shader |
| Ambient sisi seberang | (0,17, 0,2, 0,25) x (0,7 + 0,3 d) x (1 - 0,75 atap) x ambVis x ambTint | 1832 | sekarang | tanpa ini bayangan hitam |
| Rona ambient dari daratan seberang (36e) | peta lahan mip 7,5 di titik antipoda, dinormalkan, clamp 0,6-1,6 | `ambTint` 1817-1823 | nanti | halus, murah (1 sampel) |
| Peta cahaya sekitar bakar (36d) | r = visibilitas di 1 m, g = di 20 m, b = tinggi penghalang/255, a = dasar/255; lantai 0,2 | `ambVis` 1803-1814 | nanti | SSAO Godot menutup jarak dekat; peta ini untuk gang kota |
| Cincin lampu end cap keemasan | radius 700 m di kedua cap, (1, 0,7, 0,36), 1/(1 + (d/2200)^2), bayangan 1 cap | `LIGHT.uL_Cap*` 1434-1439, 1834-1842 | sekarang | cahaya pagi dan senja |
| Sinar Matahari lewat kaca end cap | hanya titik yang garis ke Matahari menembus kaca (r < 950-1000 m), intensitas 0,12 x ECL.k, arah 25 derajat dari +z, jangkauan sekitar 4,3 km dari cap B | 1843-1848, `SUN_DIR` 2053-2054 | sekarang | arah Matahari berputar di kerangka stasiun |
| Bayangan sunline berpenumbra | peta ortografis 300 m (2048 px, 14,6 cm) + dekat 40 m (2 cm); penumbra setengah lebar 0,75 x tinggi penghalang searah sumbu, tajam ke arah keliling | `sunShMap`, `sunlineShadow` 1692-1788 | sekarang (disederhanakan) | pakai DirectionalLight3D radial di posisi pemain; penumbra anisotropik nanti |
| Bayangan dibuka ke silinder datar | titik kaster dan penerima dipindah ke bidang singgung sudut th0 (tolak > 0,8 rad) supaya bayangan tidak bergeser saat pemain jalan | `SH_UNROLL_VS`, `shUnrollP` 1466-1507 | nanti | efek salah arah di Godot sekitar 5,7 derajat pada 100 m ke samping |
| Lampu jalan malam (kolam cahaya) | analitik, jarak 45 m, sisi berselang 22,5 m, offset 13,5 m (boulevard 21,5 m), gauss RR 81 m^2 | `lampPoolL` 1597-1632 | sekarang | ribuan lampu tanpa Light3D |
| Lampu cincin struktur | tiap 40 m di za = 1000k + 9, k 1..7, bobot 0,8 | 1624-1630 | sekarang | sama |
| Cahaya objek malam | (1, 0,72, 0,42) x 1,5 x malam x kolam x muka x (1 - smoothstep(6, 18, h)); pantulan dinding (0,9, 0,66, 0,42) x 0,22 | `nightLight` 1668-1688 | sekarang | dinding ikut terang |
| Cahaya kabin dan lampu trem | sorot depan 10-26 m + pendar sisi 1,9 m | `tramPoolL` 1633-1642, `CABIN_LIGHT` 1891 | nanti | bisa SpotLight3D satu buah |
| Lampu depan motor / mobil | kolam jangkauan 48 m + kerucut 13-30 derajat, 70/(d^2 + 6), warna (1, 0,94, 0,84) | `headPoolL`, `headSpotL` 1643-1666 | nanti | ganti SpotLight3D |
| Kabut | FogExp2 0,00015: f = 1 - exp(-(d x 0,00015)^2); 2 km = 8,6%, 8 km = 76% (hitung); warna #a9b6c4 | `CONFIG.fog*` 1345-1346, 1420 | sekarang | fog bawaan Godot eksponensial biasa, bukan kuadrat; tulis lewat `FOG` di shader |
| Pantulan "langit" (daratan seberang) | sinar pantul kena silinder / cap / sunline / awan / kabut, tanpa cubemap | `farEnv` 1515-1559 | nanti | ReflectionProbe tidak tepat di silinder; untuk kaca dan air saja |
| Pantulan ruang layar (SSR) | 22 langkah, 0,3 m x 1,3^i sampai 320 m, 5 bagi dua, tepi 7% | `ssrReflJ` 1560-1595 | tidak (pakai SSR Godot) | fitur bawaan |
| Awan (dalam cahaya dan pantulan) | lapisan tinggi 260-420 m, muka awan R - 340 | 1541-1557, `uL_Cloud`; model awan luar | sekarang | terlihat dari semua tempat |
| Kilap material (Fresnel) | F0 + (1 - F0)(1 - cos)^5 (1 - 0,7 rough); logam mewarnai pantulan | `SPEC_GLSL`, `specMat` 1892-1922 | tidak (pakai PBR) | StandardMaterial3D lebih baik |
| Kaca jendela dari dalam | dari dalam alpha maks 0,35 (rumah) atau 0,3 (trem), memantulkan ruangan 0,35; kaca kereta polos #9fb8c6 alpha 0,16 | 1895-1928 | sekarang | aturan 41d: kaca dari dalam tidak boleh tertutup pantulan |
| Detail material prosedural dekat | noise 0,6 m / 14 cm / 2,5 cm, pudar 20-60 m | `matDetail` 1868-1889 | tidak (tekstur Blender) | diganti normal dan roughness map |
| Klas kayu / beton / cat logam | urat, pori, noda, debu, cat terkelupas; pudar 20-50 m | `matDetailK` 1938-1991 | tidak (tekstur Blender) | jadikan acuan tekstur |
| Pohon ikut lengkung angin | `treeBend(pos, akar, flex)` | `patchLit` 1997-2005; fungsi luar | sekarang | pasangkan dengan shader pohon |

### 1b. Planet, bulan, orbit, kamera luar

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Pilihan planet Saturnus / Jupiter | tabel `PLANETS`; ganti = muat ulang | 409-436 | sekarang Saturnus, Jupiter nanti | satu shader dulu |
| Scene jauh terpisah | 1 satuan = 1.000 km, kamera jauh di titik asal, q_far = rotZ(omega t) x q_kamera | 2030-2065, `updateFar` 2495-2506 | sekarang | di Godot: shader sky atau SubViewport; jangan pakai skala dunia |
| Saturnus prosedural | pita 15 warna, noise, jet ekuator 4%, heksagon kutub, Minnaert k 0,9, bayangan cincin | 2113-2137, 2260-2309 | sekarang | latar utama |
| Cincin Saturnus | profil tau 4096 sampel 66.900-141.000 km, hamburan tunggal, bayangan planet | 2078-2112, 2310-2348 | sekarang | bakar ke PNG 4096 x 1 |
| Cahaya tepi atmosfer saat gerhana | cangkang 1,012; rim^3 x back^24 x 1,6 | 2349-2371 | nanti | hanya tampak saat gerhana |
| Jupiter peta NASA / prosedural | peta 4k / 8k / 14k, `?jres`; Bintik Merah Besar, 3 oval, 20 pita | `JRES` 437-446, `JUP_FS` 2174-2253 | nanti | 8k = 180 MB VRAM; di 6 GB pakai 4k (45 MB) |
| Matahari dan silau | titik 9 px + silau 150 px, exp(-9r) x 1,6 + exp(-3r) x 0,18 | 2372-2385, 2483-2484 | sekarang | padam x ECL.k |
| Bintang | 4.000 titik, jarak 9000, terang rnd^3 x 0,9 + 0,1, benih 12345 | 2469-2482 | sekarang | terlihat di Skyway dan end cap |
| Bulan (8 Saturnus, 5 Jupiter) | orbit lingkaran periode NASA, ukuran sebenarnya, 9 jenis permukaan prosedural, bayangan di planet | `MOONS` 2387-2468, `updateMoons` 2522-2544 | nanti | sebagian besar hanya titik (Titan 0,3 derajat) |
| Tombol lompat ke bulan + penanda | pindai 60 s sampai konjungsi (maks 40 hari), kamera luar jarak 12 km, lingkaran kuning 3 menit | `jumpToMoon`, `moonLook`, `moonMark` 2545-2595 | nanti | fitur pelengkap |
| Orbit stasiun | r 260.000 km, T = 37,570 jam (hitung); sumbu stasiun 65 derajat dari normal orbit, planet miring 15 derajat | `ORBIT`, `T_ORB` 2036-2040 | sekarang | menentukan posisi Saturnus |
| Percepat orbit (T) | 1x, 100x, 1.000x, 10.000x; Jupiter bawaan 30x | 188, 2486; `cycleOrbitSpeed` luar | sekarang | satu variabel |
| Gerhana planet | setengah sudut asin(rEq/r) = 13,40 derajat, lama 2,80 jam, penumbra 0,0557 derajat, k = smoothstep | `ECL`, `updateEclipse` 2602-2651 | sekarang | sinar cap padam, momen utama |
| Lompat ke gerhana (I) | orbit += eclipseIn() - 120 s | `jumpToEclipse` 2652-2658 | sekarang | dipakai demo |
| Pemberitahuan gerhana | 10 menit sebelum, mulai, selesai; hanya bila orbit <= 100x | 2641-2650 | nanti | teks saja |
| Kamera luar (V) | awal yaw 212, pitch 12, jarak 6.500 m, pusat (0, 0, -2400); stasiun diputar rotasi z = omega t | `ext`, `toggleExterior` 2659-2673 | sekarang | tampilan ikonik; kabut 0, near 5, far 120.000 |
| Kontrol kamera luar | orbit otomatis 0,035 rad/s (C), WASD 0,9 / 0,6 rad/s, zoom 1,5-60 km, fokus 1-5 | 2674-2704 | sekarang | peredaman per frame, lihat rumus |

### 1c. Tanah (shader lahan)

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Peta tata guna lahan | 1 tekstur keliling x panjang (sekitar 3,07 m per piksel); jenis permukaan dibaca dari warna | `groundMat.uLand` 2801-2985 | sekarang | di Godot simpan ID jenis di kanal terpisah, jangan tebak dari warna |
| Celah jendela Skyway | buang piksel abs(theta) > PI - uGapHalf | 2932 | sekarang | kaca ke angkasa |
| Jaringan jalan arteri | 26 garis searah sumbu tiap 241,661 m; arteri keliling tiap 250 m, k 1..10 kecuali 4 dan 8 | 3052-3058, `SIDEWALK` 2749-2761 | sekarang | rumus sama untuk mesh, tabrakan, AI |
| Boulevard tengah (s = 0) | setengah lebar 20 m, median 9,1 m, garis lajur 12,9 m, tepi 19,3 m | 3058, 3115-3118 | sekarang | jalur trem |
| Marka jalan | garis tengah lebar 16 cm putus 12 m (50%), tepi 0,7 m dari kerb | `roadMarks` 2886-2890, 3110-3119 | sekarang | decal atau shader |
| Trotoar kota | pita 5 m dari kerb, za 225-2517, kerb terang 0,3 m, lajur pohon 0,3-1,8 m | `sidewalkD` 2717-2735, 3059-3066 | sekarang | analitik dan tajam |
| Kerb jalan berbatasan rumput | beton 0,3 m | 3068-3072 | sekarang | mesh kerb Blender lebih baik |
| Aspal dipakai | jalur ban, tetes oli, tambalan 9% per 7 m, retak, tutup saluran 45% per 24 m, talang kotor | 3107-3178 | sekarang (tekstur + decal) | dari jauh pudar pada fp 0,12-0,25 m |
| Beton dan paving | petak 1,5-3 m per wilayah 60 m, noda, permen karet 6%, retak 12% petak | 3179-3213 | sekarang (tekstur) | sama |
| Halaman beton dan parkir | masker 1 m per piksel, r beton, g aspal | `YARDM` 2788-2800, 2935-2949 | sekarang | perlu data sama |
| Jalur taman | medan jarak 2 m per piksel, tepi bergelombang, kerikil | `PATHSDF` 2772-2787, 3074-3088 | sekarang | rumput tidak tumbuh di jalur |
| Tepi sungai (tebing batu) | alur turun; air bila tinggi < -3,3 m, tebing dari -0,25 m; bata 1,1 x 0,45 m | 2986-2994, 3042-3049 | sekarang | mesh tebing |
| Tepi danau berpasir | elips, pasir basah 1,6-3 m, kerikil, pudar 14 m | `lakeSD` 2895-2910, 3024-3040 | sekarang | 3 danau |
| Bukit | lereng > 7 derajat tanah terbuka, puncak kekuningan 2-12 m, garis kontur | 3000-3020 | sekarang | ganti triplanar terrain |
| Petak ladang | tekstur data per petak: arah, jarak baris, jenis; baris 0,7-1,6 m, jagung 0,76 m, jejak traktor 18 m | 3090-3101, 3229-3266 | sekarang | inti gameplay tani |
| Siklus tanam gandum | fase 0-0,45 tumbuh 0,3 ke 1, 0,45-0,72 menguning, >= 0,82 panen (tinggi 0,14); 1 siklus 96 jam stasiun (teks tur) | `wheatStage` 2837-2839 | sekarang | potongan main pertama tanam sampai panen |
| Jalan tanah ladang | tiap arteri genap (bukan boulevard), setengah lebar 3 m, alur roda 1 m | 3092-3094, 3223-3225 | sekarang | akses ladang |
| Dek cincin struktur tiap 1 km | za 1000..7000, setengah lebar 8 m + strip bahaya sampai 10,2 m, pelat 4 x 2,667 m, paku 0,5 m | 3269-3287 | sekarang | penanda tiap km, jalan motor 150 km/h |
| Padang rumput bukit berombak | hembusan noise 0,03/m, geser terintegrasi CPU | `meadowGust` 2762-2771, 3294-3301 | sekarang | gelombang sama di rumput 3D |
| Tanah basah dan genangan | dimulai baris 3302 | 3302 ke atas | nanti | lanjutan di bagian 2 |

### 1d. Gerak, kendaraan, tempat (sebagian besar kode di luar)

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Jalan kaki | bawaan lari 5 m/s, Shift jalan 1,4 m/s, X turbo 50 m/s (debug), mata 1,7 m, fisika 120 Hz, FOV 70, mouse 0,0022 rad/px | `CONFIG` 1335-1341 | sekarang | angka sama |
| Lompat, jalan otomatis (O), reset (R) | Space, O, R | 295-304 | sekarang | dasar |
| Gerak kepala | halus / normal / mati | 197, 1029-1032 | sekarang | aksesibilitas |
| Berenang dan mengarung | status "berenang", `uSwimP` (s, za, kuat, berenang) | 887-888, 2845 | nanti | danau dan sungai harus ada dulu |
| Berat terasa | (omega R +- v)^2 / R / 9,81: lari 1,10 / 0,90; 150 km/h 2,02 / 0,34 (hitung) | 523-524, 556 | sekarang | HUD fisika |
| Uji bola: lempar (B), jatuh (G) | 1-100 m/s, elevasi 0-90, jatuh 1-500 m; garis prediksi tahan B; tiang biru dan merah | 203-215 | sekarang | bukti Coriolis; rumus di bagian 2 |
| Motor (C) | W gas, S rem, Shift sport 150 km/h, klakson, turun < 10 km/h | 201, 314, 1022-1053 | nanti | model CC BY harus diganti atau dikreditkan |
| Mobil parkir bisa dikemudikan | `CAR36`, W/S/A/D, Shift sport, V kamera belakang | 869-881, 1313 | nanti | setelah motor |
| Trem boulevard | duduk di jendela, turun di halte | 299, 697-715 | nanti | rel dan halte (geometri) sekarang |
| Ekspres Skyway | 3 stasiun, 360 km/h, a 1,5 m/s^2, 12 m di atas jendela; A ke B 139 s (hitung) | `RAIL37.SX` 1291-1292 | nanti | struktur sekarang, naik nanti |
| Lingkar Nol-G | rel r 985 m di za 7994, 351,2 km/h melawan putaran = 0 g, lepas sabuk melayang | `RAIL37.LK` 1293-1294 | nanti | fitur khas |
| Bus kota | jalur Merah, Biru, Hijau; naik, duduk, kamera luar | `BUS38` 1300-1303, 1138-1175 | nanti | jalur dan halte sekarang |
| Rumah pemain | apartemen lantai 7 New York dan rumah tapak Galileo: duduk, tidur sampai 07.00, TV, masak 4 menu, tirai, lampu, keran, toilet, pancuran, garasi | `HOME38` 1304-1308, 1176-1242 | nanti (tidur dan lampu sekarang) | perlu simpan permainan |
| TV memutar YouTube | lubang alfa di kanvas | 1225-1232, 1380-1383 | tidak | lisensi dan teknis web; ganti saluran buatan sendiri |
| Lift ke sumbu (L) dan hub nol-g | naik 994 m, Shift 5x, melayang | 313, 938 | sekarang | skala stasiun terasa |
| Terminal, gerbang B1, terowongan, dermaga despun | kapsul 766 m, 3 wahana, sandar jarak < 400 m dan < 30 m/s | 316, 339, 916-950 | nanti | KS-07S v2 dipakai di berth 1 |
| Terbang shuttle | W/S gas bertahan, guling, rudder, boost 10x, rem, kamera belakang | 339, 946 | nanti | setelah dermaga |
| Dek pandang menara 175 m | g 0,825, bola jatuh melenceng 85,7 m (cocok, hitung) | 165, 545, 892-897 | sekarang | tujuan ikonik dan uji fisika |
| Air mancur Coriolis (9) dan plakat | 10 m/s: tinggi 5,1 m, geser 1,37 m; 6 m/s: 0,30 m (hitung) | 914, 1003 | sekarang | bukti fisika paling mudah dilihat |
| Museum rumah Cooper dan plakat | replika, rak buku kamar Murph | 1002 | sekarang | lokasi inti cerita |
| Pindah lokasi 1-9, 0 | daftar di bagian 3 | 162-177, 315 | sekarang | juga untuk uji |
| Pohon, daun gugur | 8 jenis, 22-35 m di hutan; suasana hijau / campur / gugur; daun jatuh | 227-228, 845-850, 984 | sekarang | mengisi pemandangan |
| Pejalan kaki, burung | model Quaternius (CC BY / CC0), nyala / mati | 229-230, 341 | nanti | instansi animasi tekstur |
| Lampu lalu lintas, mobil antre, perlintasan trem | teks "12b-1" | 341 | nanti | setelah AI mobil |
| Mesin panen di ladang | "12d" | 341, 587 | sekarang | gameplay tani |
| Akuaduk dan pompa | 2 pipa 3,6 m, 4,2 dan 4,3 km, 15,7 MW | 549-552 | sekarang (geometri) | bagian tata letak |

### 1e. Waktu, cuaca, suara, antarmuka

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Jam stasiun ([ ]) dan kecepatan (Z) | 1 menit, 10 s, atau 1 s = 1 jam, atau berhenti | 185-187, 837-840 | sekarang | menggerakkan cahaya dan tanam |
| Cuaca (N) | otomatis, cerah, berawan, mendung; berubah 1-2 menit; mendung tebal = hujan miring 8 derajat melawan putaran | 190, 329, 841-844 | sekarang (awan), hujan nanti | awan membentuk langit, hujan butuh partikel |
| Panel kontrol (`) | 8 tab: Lokasi, Waktu, Gerak, Fisika, Foto, Grafik, Suara, Lainnya | 158-255 | sekarang (menu jeda) | satukan jadi menu game |
| Layar mulai dan bilah muat | 26 tahap dengan bobot `BOOT_W`; pilih bahasa, planet, wahana, preset; "Lanjutkan dari tempat terakhir" | 257-288, 1257-1266 | sekarang | muat threaded di Godot |
| Bantuan (?) 7 tab | daftar tombol lengkap | 289-343 | sekarang | daftar tombol acuan |
| HUD | ringkas / lengkap: zona, sudut theta, z, tinggi, arah, g lokal, putaran, fase orbit, jam, FPS; H sembunyikan | 18-23, 679-721 | sekarang | info g dan jam bagian dari gameplay |
| Bidik tengah, petunjuk aksi (E), toast | bidik 14 px | 25-28, 139, 344-345 | sekarang | antarmuka dasar |
| Peta silinder dibuka (M) | kiri-kanan sumbu 8 km, atas-bawah keliling (tengah = trem, tepi = Skyway); zoom, geser, klik = pindah; tab Tempat, Fisika, Distrik, Legenda, Paspor | 153-157, 535-562 | sekarang | hologram 3D nanti |
| Hologram 3D stasiun di peta | seret putar, geser, zoom | 540-543 | nanti | setelah peta datar jadi |
| Paspor cap tempat | cap otomatis saat berkunjung, kartu, jumlah n dari m | 123-127, 516-519 | nanti | jadi achievement Steam |
| Mode foto (F) dan kamera rangefinder | jam, FOV 15-100, fokus, blur, eksposur 0,6-3, jeda waktu, PNG | 97-106, 140-150, 771-772 | nanti | pelengkap Steam |
| Tur sinematik (Y) | sekitar 5 menit, judul dan teks fisika, Spasi lewati | 107-122, 151, 952-1000, 1066-1175 | nanti | jadi intro atau trailer |
| Preset grafik (Q) | Ultra, Tinggi, Sedang, Rendah, Hemat; turun otomatis < 30 FPS | 216-233, 334 | sekarang | target GTX 1060 |
| Resolusi dinamis | skala min 0,5, turun < 50 FPS, naik > 57 FPS, jendela 2 s | `CONFIG.dynRes` 1344 | sekarang | pakai FSR2 / scaling_3d_scale |
| Efek layar | bloom, AO, sunrays, adaptasi mata, 5 rona warna, kurva ACES / AgX, TAA, pantulan air | 220-226, 857-886 | sekarang | bawaan Environment |
| Suara (U) dan musik (J) | lagu tema, generatif, file sendiri | 234-241, 898-904 | sekarang (suara), file sendiri tidak | suasana wajib, musik perlu lisensi jelas |
| Dwibahasa ID / EN | kunci = teks Indonesia; desimal koma untuk ID | `t`, `I18N` 393-1255 | sekarang | impor ke CSV terjemahan Godot |
| Gamepad | peta tombol lengkap | 301, 521 | sekarang | Steam Deck |
| Layar sentuh dan VR (WebXR) | joystick, 11 tombol, menu VR | 35-46, 137-138, 307, 528-533, 1422-1424 | tidak | VR bisa dinilai ulang nanti |
| Penjaga galat WebGL, pencatat patah-patah, parameter URL | konteks hilang ke Hemat, frame > 33 ms, `?t35` sampai `?t38` | 349-359, 1271-1330, 1384-1405 | tidak | khusus web; saklar jadi feature flag debug bila perlu |

## 2. Rumus untuk disalin

### 2.1 Koordinat, arah, berat
```
R=1000; L=8000; HALF_L=4000; CIRC=6283.185307; ART=CIRC/26=241.660973
theta = atan2(y,x); s = theta*R  (-3141.59..3141.59, bungkus CIRC); za = z + 4000; h = R - length(xy)
posisi(s,za,h) = ((R-h)*cos(s/R), (R-h)*sin(s/R), za-4000)
atas = -(x,y,0)/r ; searah putaran = (-sin,cos,0)*(+) = +s ; sumbu = +z menuju end cap B
wrapS(d) = d - CIRC*floor(d/CIRC+0.5)
OMEGA = sqrt(9.81/1000)=0.0990454441 rad/s ; g(r)=OMEGA^2*r
berat terasa(g) = (OMEGA*r + v_s)^2/r/9.81   (v_s positif searah +s; gerak sejajar z tidak mengubah)
kerangka berputar: a = OMEGA^2*(x,y,0) + 2*OMEGA*(vy,-vx,0)
bola bebas = garis lurus di kerangka inersia: v_in = v + OMEGA*(-y,x,0); p_in(t)=p0+v_in*t; p_stasiun = rotZ(-OMEGA*t)*p_in; mendarat saat |xy|=R
  jatuh dari tinggi h: r0=R-h; t=sqrt(R^2-r0^2)/(OMEGA*r0); geser = R*(OMEGA*t - acos(r0/R)) melawan putaran (h 176,7 m = 85,7 m, cocok dengan teks)
semburan air tegak v: geser = (4/3)*OMEGA*v^3/g^2 searah putaran
```
Baris kerangka berputar dan jatuh adalah turunan saya (integrator bola ada di luar bagian ini), sudah dicek terhadap angka 85,7 m di baris 545.

Tabel cepat: g pada h 10/30/100/175/500/900 m = 0,99/0,97/0,90/0,825/0,50/0,10 g. Berat terasa v searah / melawan: 1,4 m/s 1,03/0,97; 5 m/s 1,10/0,90; 100 km/h 1,64/0,52; 150 km/h 2,02/0,34; 50 m/s 2,26/0,25.

### 2.2 Cahaya: nilai awal uniform
```
Sunline 0.9, warna (1,0.97,0.92) | Amb (0.17,0.2,0.25) | Cap 0.3, warna (1,0.7,0.36), radius 700
Sun 0.12, warna (1,0.96,0.9) | FogCol (0.66,0.71,0.77), FogD 0.00015 | LandAvg (0.311,0.351,0.14) | FarAvg (0.3,0.33,0.2)
K peta bayangan: jauh (469,300,2048), dekat (469,40,2048) = (rentang near-far m, lebar m, piksel); kaster cap 2048 px bias 0.0005
```
Nilai ini ditimpa tiap frame oleh jadwal siang malam di luar bagian ini (sekitar baris 10162-10201). Contoh dari sana: Sunline = (0,04 + 0,9 siang)(1 - 0,5 mendung); Cap = 0,05 + 0,25 siang + 1,1 golden(1 - 0,35 mendung); Sun = 0,12 x ECL.k. Warna akhir objek = albedo linear x (stationLight + nightLight), lalu kabut, lalu tone mapping. Tidak ada BRDF difus dibagi PI.

Saran Godot: satu berkas `stasiun_cahaya.gdshaderinc` berisi fungsi di Lampiran A, dipakai semua shader spatial. Isi EMISSION = ALBEDO x cahaya dengan render_mode `ambient_light_disabled`, atau hitung di `light()` dengan satu DirectionalLight3D (arah = -atas pemain) hanya sebagai sumber bayangan. Uniform global (`global uniform`) untuk Night, Sunline, Amb, Cap, SunDir, SunI, FogCol. Shader mengalikan kabut kuadrat lewat `FOG = vec4(FogCol, 1.0 - exp(-FogD*FogD*d*d))`.

### 2.3 Matahari, orbit, gerhana
```
SUN_DIR inersia = (0, sin25deg, cos25deg) = (0, 0.422618, 0.906308)
arah ke Matahari di kerangka stasiun = rotZ(-OMEGA*t)*SUN_DIR   (berputar 1 kali per 63,44 s)
Q_ORBIT = rotX(65deg);  phi = TAU*t_orbit/T_ORB;  T_ORB = TAU*sqrt(r^3/GM)
dir Saturnus inersia = Q_ORBIT*(-cos phi, -sin phi, 0);  posisi = dir*260 (1.000 km)
q_planet = Q_ORBIT*rotY(tilt)*rotX(90deg)   (kutub +Y lokal; tilt 15 Saturnus, 12 Jupiter)
spin = TAU*t_orbit/spinS (mod TAU*spinWrap)
gerhana: phiC = 270deg (fase Saturnus tepat menutup Matahari); half = asin(rEq/r)
eclipseIn = ((phiC-half-phi) mod TAU)/TAU*T_ORB
k: P=(-pos planet) dan S=SUN_DIR di lokal planet; bila dot(P,S)<0: skala tiap sumbu /(rEq,rPole,rEq);
   t=-dot(p,s)/dot(s,s); d=|p+t s|; w=-dot(P,S)*sunAng/rEq; x=clamp((d-(1-0.5w))/(w+0.004),0,1); k=x*x*(3-2x); selain itu k=1
lampu dermaga = 2.2*(0.3+0.7k)
```
| Planet | GM m^3/s^2 | rEq, rPole (1.000 km) | orbit (1.000 km) | T orbit | gerhana | spin s | sunAng derajat | warna tepi | diameter tampak |
|---|---|---|---|---|---|---|---|---|---|
| Saturnus | 3,7931e16 | 60,268, 54,364 | 260 | 37,570 jam | 2,80 jam (mulai 26,78 jam dari fase 0) | 38018 | 0,0557 | (1, 0,62, 0,34) | 26,8 |
| Jupiter | 1,26687e17 | 71,492, 66,854 | 82,55 | 3,678 jam | 1,23 jam (mulai 2,15 jam) | 35730 | 0,1026 | (0,86, 0,7, 0,52) | 120 |

Pantulan planet ke stasiun (satCol, dipakai di luar): Saturnus (0,09, 0,068, 0,04); Jupiter (0,38, 0,286, 0,168). spinWrap: Jupiter 100, Saturnus 25 (kelipatan putaran saat laju ekuator 1% / 4% menutup, jadi tidak ada lompatan).

### 2.4 Bulan
```
M = M0 + TAU*t_orbit/(P*86400);  M0(i) = (i*2.39996+0.7) mod TAU
lokal planet = (a cos M, a sin M sin inc, a sin M cos inc);  rotasi y objek = -M (sinkron)
ambang titik: px = 2*R/jarak*(tinggi layar/(2 tan(fov/2))); titik memudar 1.5..4 px
terang titik = min(1,(0.12+0.88*fase)*sqrt(k)*k_gerhana)*0.9; cahaya balik planet = min(0.1, 0.5*(rEq/a)^2)
```
Urutan i dan (a 1.000 km, R km, P hari, inklinasi derajat, jenis, k):
Saturnus: Mimas (185,52, 199, 0,9424218, 1,53, 0, 1,25); Enceladus (238,02, 252, 1,370218, 0, 4, 1); Tethys (294,66, 530, 1,887802, 1,86, 1, 0,95); Dione (377,4, 561, 2,736915, 0,02, 1, 0,85); Rhea (527,04, 763, 4,5175, 0,35, 1, 0,85); Titan (1221,87, 2575, 15,945421, 0,33, 5, 1); Iapetus (3560,85, 735, 79,330183, 14,72, 6, 1); Hyperion (1500,93, 139, 21,2766, 0,43, 7, 0,6).
Jupiter: Io (421,8, 1821,5, 1,769138, 0,04, 3, 1); Europa (671,1, 1560,8, 3,551181, 0,47, 1, 0,95); Ganymede (1070,4, 2631,2, 7,154553, 0,18, 2, 1); Callisto (1882,7, 2410,3, 16,689017, 0,19, 0, 0,55); Amalthea (181,4, 83, 0,4982, 0,38, 8, 0,35).

### 2.5 Kamera luar
```
pos = target + dist*(cos p sin y, sin p, cos p cos y), up (0,1,0); scene.rotation.z = OMEGA*t (hanya di kamera luar)
f(k,dt) = 1-(1-k)^(60 dt); vyaw += (kx*0.9-vyaw)*f(.08); vpitch += (ky*0.6-vpitch)*f(.08); yaw += (vyaw + auto*0.035)*dt; pitch clamp 1.45
zoom +: distT*0.985^(60dt) min 1500; -: 1.015^(60dt) maks 60000; dist halus f(.06); target halus f(.04)
fokus 1: (0,0,-2400) 6500 | 2: cap A 2600 | 3: cap B 2600 | 4: (0,0,0) 14000 | 5: dermaga (0,0,-4780) 700
```
Bintang: LCG seed = (seed*1664525+1013904223) mod 2^32, awal 12345; u=2r-1, a=r*TAU; warna m*(0,85+0,15w, 0,9, 1-0,2w), m = r^3*0,9+0,1.

### 2.6 Rel cepat
```
SX: s = 3141.59+11 = 3152.6, rel h 12 m, lantai 12.45 m, z 325..7675, v 100 m/s, a 1.5, berhenti 22 s (tengah 8 s), 3 gerbong 25 m celah 1 m
jarak percepatan v^2/2a = 3333 m; Tengah ke B (3750 m) puncak hanya sqrt(a*d) = 75 m/s
LK: r 985 (h 15 m), za 7994, a 2.0, berhenti 20 s, gerbong 8 m celah 0.8 m, v nol-g = OMEGA*985 = 97.56 m/s = 351.2 km/h melawan putaran
```

### 2.7 Tanah
```
trotoar: Lampiran B sidewalkD ; jalan: |dS|<12 (boulevard 20) , |dZ|<12 (cincin struktur 8.5)
jarak ke tepi jalan dari peta cakupan: rEd = (r+g-0.5)*3.07 m
klasifikasi dari sqrt(warna): blueX=b-max(r,g); air=smoothstep(.06,.12,blueX); abu=1-smoothstep(.145,.165,sat); aspal=abu*(1-smoothstep(.38,.46,lum)); sisanya vegetasi
warna linear: plaza (.485,.456,.392) | aspal arteri (.0685,.0742,.0844)=#4b4e53 | jalan lokal #55585d | trotoar (.60,.59,.56) | kerb (.74,.73,.70)
 marka (.62,.62,.58) bobot .85 | tanah ladang (.16,.11,.07) | jalur taman (.50,.44,.34) | tebing (.42,.40,.36) | pasir (.40,.35,.26) kerikil (.34,.33,.31) | tanah lereng (.27,.20,.13) | dek baja (.40,.42,.45) strip (.75,.55,.08)/(.06,.06,.07)
wheatStage(g): ph=fract(uCropT+g); tinggi = ph<.82 ? mix(.3,1,clamp(ph/.45,0,1)) : .14; kuning=smoothstep(.45,.72,ph); dipanen=ph>=.82
 warna gandum: dipanen x(.95,.85,.68), selain itu mix((.6,1,.5),(1,1,1),kuning)
```


## 3. Data peta

**Sumbu.** three.js dan Godot sama-sama tangan kanan, jadi (x, y, z) bisa disalin apa adanya. Sumbu stasiun = z dunia. za = 0 di end cap A (spaceport, dermaga, z = -4000), za = 8000 di end cap B (sisi Matahari, z = +4000). s = 0 di sumbu +x = boulevard dan rel trem; s = +-3141,59 (k arteri 13) = jendela Skyway. +s = searah putaran = theta naik. Lokal bangunan (`surfaceMatrix(s, za, 0)`): x searah +s, y ke atas (menurut komentar baris 23689, di luar bagian ini). Semua jarak meter, sudut radian kecuali nama berakhiran Deg.

**Larik dan objek di bagian ini**

| Nama (baris) | Isi dan arti field |
|---|---|
| `CONFIG.zones` (1355) | `{name, from, to, color}` za meter: Spaceport 0-150 #8f949b; Kota 150-2600 #bfae93; Taman & sungai 2600-3200 #6f9f55; Pertanian 3200-6400 #a3b061; Utilitas 6400-6900 #8b9094; Museum Cooper 6900-7850 #c79d5c; Engineering 7850-8000 #737a85 |
| `CONFIG.spawn` (1353) | za 625, theta 0,014, heading 0, pitch 4 (derajat) |
| `RAIL37.SX.st` (1292) | `{za, name}`: Skyway A 375, Skyway Tengah 3875, Skyway B 7625; `ds` geser dari jendela Skyway 11 m, `hb` tinggi rel, `fl` tinggi lantai, `a`, `vmax`, `dwell`, `z0/z1` ujung rel, `carL`, `gap`, `cars` |
| `RAIL37.LK.st` (1294) | `{ds, sky?, name}`: Cap B Barat s = 25; Cap B Skyway s = 3141,59 + 30 |
| `HOME38.lots` (1308) | `{id, plaza, s, za}`: apt s 6078 (= -205), za 535, plaza New York; tapak s 2106, za 425, taman Galileo |
| `PLANETS` (413) | GM, rEq, rPole, orbitR, tiltDeg, spinS, spinWrap, sunAngDeg, limbCol, satCol, moons[] |
| `RINGS` (2041) | radius ringkas D, C, B, Cassini, A, F (1.000 km) + warna + alpha; tampilan memakai profil tau di Lampiran C, bukan larik ini |
| `EXT_FOCUS` (2675) | [pusat, jarak] kamera luar |
| `SIDEWALK` (2749) | `in` 12, `w` 5, `blvdIn` 20; `d(s, za)` = jarak dari kerb, -1 bila bukan trotoar |
| `PATHSDF` (2775) | R8, 3142 x 1650, 2 m per piksel, za 0-3300, jarak bertanda = (nilai - 0,5) x 12 m, negatif di dalam jalur; `pathD(P)` di shader = pembacaan ini (di luar rentang za = 6); diisi di blok PARK_PATHS (luar) |
| `YARDM` (2791) | RG8, 1 m per piksel, `z` = rentang za, r beton, g parkir, ambang 0,5; diisi blok TERAS (luar) |
| `uLand` (2805) | peta lahan sRGB, u = theta/TAU (0-1), v = za/8000 |
| `uRoadM` (2834) | r = cakupan arteri, g = jalan lokal, resolusi sama dengan peta lahan (3,07 m per piksel) |
| `uFieldTex` (2806, 3095) | v = (za - 3200)/(7850 - 3200); r = arah baris / PI, g = acak per petak (jarak baris 0,7 + 0,9g, fase tanam), b = jenis: 0,784 jagung, 0,627 gandum, 0,502 dibajak, 0,690 dan 0,878 tanaman rendah lain, < 0,2 bukan ladang |
| `uLakes` (2808) | (s, za, rs, rz) tiga elips; isi di luar: (900, 2950, 90, 60), (1800, 4300, 180, 110), (4100, 5600, 220, 140) (baris 4344) |
| `uL_Tram` (1450) | (s, za, arah +-1, kuat malam) |
| `uL_HeadG`, `uL_Head` (1457) | (s, za, cos, sin arah), (posisi, kuat) |

**Kisi jalan.** Garis searah sumbu: s = k x 241,661, k 0..25, k 0 boulevard, k 13 Skyway (tanpa jalan). Garis keliling: za = 250k, k 1..10, k 4 dan 8 = cincin struktur. Cincin struktur (dek baja) za 1000, 2000, ..., 7000. Kota berjalan za 250-2500, marka searah sumbu za 150-3200 (boulevard 150-7850). Jalan tanah ladang: k genap bukan 0, za 3200-6400 dan 6900-7850.

**Tempat yang disebut teks** (posisi tepat ada di bagian lain): Rumah Cooper (1), Puncak bukit (2), Ladang jagung (3), Ladang gandum (4), Skyway (5), Lapangan baseball (6), Terminal spaceport (7), Kokpit shuttle (8), Air mancur Coriolis (9), Hutan lebat (0), Dek pandang 175 m, Hub nol-g, Akuaduk dan rumah pompa, Danau terbesar (lebar 440 m), Taman Nil, Taman Mekong, Pasar New York, Galileo, balai distrik, sekolah, rumah sakit, masjid, gereja, menara ikon.

## 4. Cakupan baca

- Dibaca penuh baris demi baris: 1-483, 1244-3298 (sampai 3305 agar potongan genangan tidak terputus).
- Dibaca cepat: 484-1243 (kamus I18N Indonesia ke Inggris). Semua baris ditampilkan dan dilihat, tetapi terjemahan Inggrisnya tidak diperiksa; hanya dipakai untuk menemukan fitur dan angka.
- Di luar bagian saya hanya dicari dengan grep, tidak dibaca utuh: 4343-4344 (sungai, danau), 10162-10201 (jadwal cahaya), 23689 (kerangka lokal rumah). Baris tabel yang menyebut "luar" harus dicocokkan dengan inventaris bagian lain.
- Belum dibuktikan: tidak ada shader yang dijalankan atau dirender ulang. Angka bertanda (hitung) dihitung dengan Python, bukan diukur dari web.


## Lampiran kode (bagian dari "Rumus untuk disalin")

Disalin mesin dari source, hanya komentar dan indentasi yang dipangkas. Ke Godot: `texture2D` jadi `texture`; `cameraPosition` jadi `CAMERA_POSITION_WORLD`; `gl_FragCoord` jadi `FRAGCOORD`; `discard`, `dFdx`, `dFdy`, `fwidth` hanya di fragment(); posisi dan normal harus posisi dunia. `smoothstep(besar, kecil, x)` (tebing sungai, garis basah, warna kerb) tidak terdefinisi menurut spesifikasi GLSL: tulis ulang jadi `1.0 - smoothstep(kecil, besar, x)`. `stationShadow` = PCF 4 sampel peta bayangan cap. Yang tidak disalin: `stationShadow` (1789-1799), SSR (1570-1595) dan `SPEC_GLSL` (1900-1914), karena digantikan fitur bawaan.

### A. Cahaya stasiun (GLSL, disalin dari 1492-1890; `stF` = identitas di dalam stasiun, `uL_*` = uniform di 2.2)

Lampu jalan, trem, lampu depan, cahaya malam (1597-1688)
```glsl
float lampPoolL(float s, float za) {
 const float SP = 45.0, OFF = 13.5, RR = 81.0, CIRC = 6283.185307;
 float pool = 0.0, sp = s < 0.0 ? s + CIRC : s, skyS = CIRC * 0.5;
 if (za > 110.0 && za < 2640.0) {
  float kS = floor(sp / uL_Art + 0.5), dS = sp - kS * uL_Art, km = mod(kS, 26.0);
  bool bl = km < 0.5 || km > 25.5;
  float offK = bl ? 21.5 : OFF;
  if (abs(km - 13.0) > 0.5) for (int i = 0; i < 2; i++) {
   float side = i == 0 ? 1.0 : -1.0, d = dS - side * offK;
   if (abs(d) > 30.0) continue;
   float ph = side > 0.0 ? 0.0 : SP * 0.5;
   float zl = 150.0 + ph + floor((za - 150.0 - ph) / SP + 0.5) * SP;
   float dz = abs(zl - floor(zl / 250.0 + 0.5) * 250.0);
   if (dz >= 16.0 && zl >= 150.0 && zl < 2600.0) pool += exp(-(d * d + (za - zl) * (za - zl)) / RR);
  }
  float kZ = floor(za / 250.0 + 0.5), dZ = za - kZ * 250.0;
  if (kZ >= 1.0 && kZ <= 10.0 && abs(kZ - 4.0) > 0.5 && abs(kZ - 8.0) > 0.5) for (int i = 0; i < 2; i++) {
   float side = i == 0 ? 1.0 : -1.0, d = dZ - side * OFF;
   if (abs(d) > 30.0) continue;
   float ph = side > 0.0 ? 0.0 : SP * 0.5;
   float sl = ph + floor((sp - ph) / SP + 0.5) * SP;
   float dsA = abs(sl - floor(sl / uL_Art + 0.5) * uL_Art), dsk = abs(mod(sl - skyS + CIRC * 1.5, CIRC) - CIRC * 0.5);
   if (dsA >= 16.0 && dsk >= 40.0) pool += exp(-(d * d + (sp - sl) * (sp - sl)) / RR);
  }
 }
 float kR = floor(za / 1000.0 + 0.5);
 if (kR >= 1.0 && kR <= 7.0) {
  float zl = kR * 1000.0 + 9.0, sl = floor(sp / 40.0 + 0.5) * 40.0;
  if (sl < 0.5) sl = -9.0;
  float dsk = abs(mod(sl - skyS + CIRC * 1.5, CIRC) - CIRC * 0.5);
  if (dsk >= 20.0 && sl < CIRC - 20.0) pool += 0.8 * exp(-((za - zl) * (za - zl) + (sp - sl) * (sp - sl)) / RR);
 }
 return pool;
}
float tramPoolL(float s, float za) {
 const float CIRC = 6283.185307;
 float ds = mod(s - uL_Tram.x + CIRC * 1.5, CIRC) - CIRC * 0.5, dz = za - uL_Tram.y;
 if (abs(ds) > 8.0 || abs(dz) > 40.0) return 0.0;
 float along = dz * uL_Tram.z - 9.0, w = 0.9 + 0.12 * max(along, 0.0);
 float beam = exp(-ds * ds / (w * w)) * smoothstep(-0.5, 2.0, along) * (1.0 - smoothstep(10.0, 26.0, along));
 float side = abs(ds) - 1.9;
 float glow = exp(-side * side / 1.6) * (1.0 - smoothstep(8.0, 10.0, abs(dz)));
 return 1.3 * beam + 0.55 * glow;
}
uniform vec4 uL_Head, uL_HeadG;
uniform vec3 uL_HeadDir;
float headPoolL(float s, float za) {
 const float CIRC = 6283.185307;
 float ds = mod(s - uL_HeadG.x + CIRC * 1.5, CIRC) - CIRC * 0.5, dz = za - uL_HeadG.y;
 float al = dz * uL_HeadG.z + ds * uL_HeadG.w, lat = dz * uL_HeadG.w - ds * uL_HeadG.z;
 if (al < -3.0 || al > 55.0 || abs(lat) > 20.0) return 0.0;
 float w = 0.8 + 0.3 * max(al, 0.0);
 float beam = exp(-lat * lat / (w * w)) * smoothstep(0.6, 4.0, al) * (1.0 - smoothstep(20.0, 48.0, al)) / (1.0 + 0.05 * max(al, 0.0));
 beam *= 1.0 - smoothstep(12.0, 20.0, abs(lat));
 float spill = exp(-((al - 1.8) * (al - 1.8) + lat * lat) / 5.0);
 return 1.7 * beam + 0.2 * spill;
}
vec3 headSpotL(vec3 p, vec3 n) {
 vec3 d = p - uL_Head.xyz;
 float d2 = dot(d, d);
 if (d2 > 3600.0 || d2 < 0.04) return vec3(0.0);
 vec3 L = d * inversesqrt(d2);
 float cone = smoothstep(0.87, 0.975, dot(L, uL_HeadDir));
 float face = 0.3 + 0.7 * max(-dot(n, L), 0.0);
 return vec3(1.0, 0.94, 0.84) * (uL_Head.w * cone * face * 70.0 / (d2 + 6.0));
}
vec3 nightLight(vec3 p, vec3 n) {
 if (uL_Night < 0.01 && uL_Tram.w < 0.01 && uL_Head.w < 0.01) return vec3(0.0);
 p = stF(p); n = stF(n);
 float r = length(p.xy);
 if (r < 1.0) return vec3(0.0);
 vec3 up = vec3(-p.xy / r, 0.0);
 float h = uL_R - r, s = atan(p.y, p.x) * uL_R, za = p.z + uL_HalfL;
 float face = 0.45 + 0.55 * max(dot(n, up), 0.0);
 vec3 c = vec3(0.0);
 if (uL_Night > 0.01) {
  float pool = lampPoolL(s, za);
  c += vec3(1.0, 0.72, 0.42) * 1.5 * uL_Night * pool * face * (1.0 - smoothstep(6.0, 18.0, h));
  c += vec3(0.9, 0.66, 0.42) * 0.22 * uL_AmbK.w * uL_Night * pool * smoothstep(3.0, 10.0, h) * (1.0 - smoothstep(16.0, 40.0, h));
 }
 #ifndef NO_TRAM_LIGHT
 if (uL_Tram.w > 0.01) c += vec3(1.0, 0.9, 0.75) * uL_Tram.w * tramPoolL(s, za) * face * (1.0 - smoothstep(2.0, 6.0, h));
 #endif
 if (uL_Head.w > 0.01) c += headSpotL(p, n);
 return c;
}
```

Bayangan sunline (1702-1788); `shUnrollP` 1501-1507
```glsl
vec3 shUnrollP(vec3 w, float th0) {
 float r = length(w.xy);
 if (r < 1.0) return w;
 float d = atan(w.y, w.x) - th0; d -= 6.2831853 * floor((d + 3.14159265) / 6.2831853);
 vec2 er = vec2(cos(th0), sin(th0));
 return vec3(er * r + vec2(-er.y, er.x) * (d * uL_R), w.z);
}
float sunShCmp(sampler2D T, float N, vec2 uv, float zr) {
 float px = 1.0 / N;
 vec2 t = uv * N - 0.5, f = fract(t), b = (floor(t) + 0.5) * px;
 float a = step(zr, textureLod(T, b, 0.0).r), q = step(zr, textureLod(T, b + vec2(px, 0.0), 0.0).r);
 float c = step(zr, textureLod(T, b + vec2(0.0, px), 0.0).r), d = step(zr, textureLod(T, b + vec2(px, px), 0.0).r);
 return mix(mix(a, q, f.x), mix(c, d, f.x), f.y);
}
float sunShMap(sampler2D T, mat4 M, float th, vec3 K, float dith, vec3 p, vec3 n, vec3 up, out float roof) {
 roof = 0.0;
 vec3 c = (M * vec4(shUnrollP(p + n * 0.25, th), 1.0)).xyz * 0.5 + 0.5;
 float e = min(min(c.x, 1.0 - c.x), min(c.y, 1.0 - c.y));
 if (e <= 0.0 || c.z <= 0.0 || c.z >= 1.0) return 1.0;
 float bias = 0.3 / K.x, sr = min(45.0, 0.4 * K.y) / K.y, zr = c.z - bias, bs = 0.0, bn = 0.0, fe = smoothstep(0.0, 0.08, e);
 vec3 cr = (M * vec4(shUnrollP(p + n * 1.0, th), 1.0)).xyz * 0.5 + 0.5;
 float zrr = cr.z - bias;
 {
  float px = 1.0 / K.z;
  vec2 t = cr.xy * K.z - 0.5, f = fract(t), b = (floor(t) + 0.5) * px;
  vec4 dq = vec4(textureLod(T, b, 0.0).r, textureLod(T, b + vec2(px, 0.0), 0.0).r,
         textureLod(T, b + vec2(0.0, px), 0.0).r, textureLod(T, b + vec2(px, px), 0.0).r);
  vec4 rq = step(dq, vec4(zrr)) * (1.0 - smoothstep(12.0, 40.0, (zrr - dq) * K.x));
  roof = mix(mix(rq.x, rq.y, f.x), mix(rq.z, rq.w, f.x), f.y) * fe;
 }
 #ifdef SUNSH_CHEAP
 const int NB = 3, NP = 3;
 #else
 const int NB = 7, NP = 8;
 #endif
 float cx0 = (floor(c.x * K.z - 0.5) + 0.5) / K.z;
 for (int i = 0; i < NB; i++) {
  float o = i == 0 ? 0.0 : (mod(float(i), 2.0) < 0.5 ? -1.0 : 1.0) * (i < 3 ? 0.12 : i < 5 ? 0.4 : 1.0);
  if (NB == 3 && i > 0) o *= 2.5;
  for (int j = 0; j < 2; j++) {
   float d = textureLod(T, vec2(cx0 + float(j) / K.z, c.y + o * sr), 0.0).r;
   if (d < zr) { bs += d; bn += 1.0; }
  }
 }
 if (bn < 0.5) return 1.0;
 float hb = (c.z - bs / bn) * K.x;
 float w = max(0.75 * hb, 0.25) / K.y, vis = 0.0, ws = 0.0;
 bool nearM = dith >= 0.0;
 int np = nearM ? 16 : NP;
 for (int k = 0; k < np; k++) {
  float u = (float(k) + (nearM ? dith : 0.5)) / float(np) * 2.0 - 1.0;
  vec3 Lu = up + vec3(0.0, 0.0, 0.75 * u);
  float wt = max(dot(n, Lu), 0.0) * inversesqrt(dot(Lu, Lu)) / (1.0 + 1.7 * u * u);
  vec2 q = c.xy + vec2(0.0, u * w);
  vis += (nearM ? step(zr, textureLod(T, q, 0.0).r) : sunShCmp(T, K.z, q + vec2((float(k - 2 * (k / 2)) - 0.5) / K.z, 0.0), zr)) * wt; ws += wt;
 }
 float v0 = ws > 1e-3 ? vis / ws : sunShCmp(T, K.z, c.xy, zr);
 return mix(1.0, v0, fe);
}
float sunlineShadow(vec3 p, vec3 n, out float roof) {
 roof = 0.0;
 if (uL_SunShOn < 0.5) return 1.0;
 float rr = length(p.xy);
 vec3 up = rr > 1.0 ? vec3(-p.xy / rr, 0.0) : vec3(0.0, 0.0, 1.0);
 float kn = 0.0;
 #if !defined(SUNSH_CHEAP) && !defined(ROOM_LIT)
 if (uL_SunShNOn > 0.5) {
  vec2 cn = (uL_SunShNMat * vec4(shUnrollP(p, uL_SunShNTh), 1.0)).xy * 0.5 + 0.5;
  kn = smoothstep(0.03, 0.2, min(min(cn.x, 1.0 - cn.x), min(cn.y, 1.0 - cn.y)));
 }
 #endif
 float v = 1.0, rf = 0.0;
 if (kn < 0.999) v = sunShMap(uL_SunSh, uL_SunShMat, uL_SunShTh, uL_SunShK, -1.0, p, n, up, rf);
 #if !defined(SUNSH_CHEAP) && !defined(ROOM_LIT)
 if (kn > 0.001) {
  uvec2 iq = uvec2(gl_FragCoord.xy); uint hn = iq.x * 1597334677u ^ iq.y * 3812015801u; hn = (hn ^ (hn >> 15u)) * 2246822519u; hn ^= hn >> 13u;
  float ig = float(hn) * (1.0 / 4294967295.0);
  float rn, vn = sunShMap(uL_SunShN, uL_SunShNMat, uL_SunShNTh, uL_SunShNK, ig, p, n, up, rn);
  v = mix(v, vn, kn); rf = mix(rf, rn, kn);
 }
 #endif
 roof = rf;
 return v;
}
```

ambVis, ambTint, stationLight (1803-1850)
```glsl
float ambVis(vec3 p, vec3 n) {
 if (uL_AmbK.x < 0.001) return 1.0;
 float r = length(p.xy);
 if (r < uL_R - 400.0 || r > uL_R + 2.0 || abs(p.z) > uL_HalfL) return 1.0;
 vec3 up = vec3(-p.xy / r, 0.0);
 vec3 q = p + (n - up * dot(n, up)) * 3.5;
 float rq = max(length(q.xy), 1.0);
 vec4 m = texture2D(uL_AmbMap, vec2(atan(q.y, q.x) * uL_R * uL_AmbK.y, (q.z + uL_HalfL) * uL_AmbK.z));
 float h = max(uL_R - rq - m.a * 255.0, 0.0), hs = m.b * 255.0;
 float v = h < 20.0 ? mix(m.r, m.g, clamp((h - 1.0) / 19.0, 0.0, 1.0)) : mix(m.g, 1.0, clamp((h - 20.0) / max(hs - 20.0, 1.0), 0.0, 1.0));
 return mix(1.0, max(v, 0.2), uL_AmbK.x);
}
vec3 ambTint(vec3 p, float r) {
 if (uL_AmbTint < 0.001 || r < 1.0) return vec3(1.0);
 vec2 uv = vec2(fract(atan(-p.y, -p.x) / 6.2831853 + 1.0), clamp((p.z + uL_HalfL) / (2.0 * uL_HalfL), 0.0, 1.0));
 vec3 q = textureLod(uL_Land, uv, 7.5).rgb / max(uL_LandAvg, vec3(0.02));
 q /= max(dot(q, vec3(0.2126, 0.7152, 0.0722)), 0.05);
 return mix(vec3(1.0), clamp(q, vec3(0.6), vec3(1.6)), uL_AmbTint);
}
vec3 stationLight(vec3 p, vec3 n) {
 p = stF(p); n = stF(n);
 float r = length(p.xy);
 vec3 up = r > 1.0 ? vec3(-p.xy / r, 0.0) : vec3(0.0, 0.0, 1.0);
 float d = dot(n, up);
 float roof, vis = sunlineShadow(p, n, roof);
 vec3 col = uL_SunlineCol * uL_Sunline * max(0.55 + 0.45 * d, 0.1) * vis;
 float av = ambVis(p, n);
 col += uL_AmbCol * (0.7 + 0.3 * d) * (1.0 - 0.75 * roof) * av * ambTint(p, r);
 vec2 rim = r > 1.0 ? p.xy / r : vec2(1.0, 0.0);
 for (int k = 0; k < 2; k++) {
  float sz = k == 0 ? -uL_HalfL : uL_HalfL;
  vec3 dv = vec3(rim * uL_CapRingR, sz) - p;
  float dist = length(dv);
  vec3 L = dv / dist;
  float fall = 1.0 / (1.0 + (dist / 2200.0) * (dist / 2200.0));
  float sh = (uL_ShadowOn > 0.5 && abs(float(k) - uL_ShadowCap) < 0.5) ? stationShadow(p) : 1.0;
  col += uL_CapCol * uL_CapI * fall * max(dot(n, L), 0.0) * sh * (1.0 - 0.6 * roof) * (0.5 + 0.5 * av);
 }
 if (abs(uL_SunDir.z) > 1e-3) {
  float capZ = uL_SunDir.z > 0.0 ? uL_HalfL : -uL_HalfL;
  float t = (capZ - p.z) / uL_SunDir.z;
  float lit = 1.0 - smoothstep(uL_R * 0.95, uL_R, length(p.xy + uL_SunDir.xy * t));
  col += uL_SunCol * uL_SunI * lit * max(dot(n, uL_SunDir), 0.0) * (1.0 - 0.8 * roof);
 }
 return col;
}
```

Pantulan silinder farEnv (1509-1559)
```glsl
vec2 landUVL(vec3 H) { return vec2(fract(atan(H.y, H.x) / 6.2831853 + 1.0), clamp((H.z + uL_HalfL) / (2.0 * uL_HalfL), 0.0, 1.0)); }
vec3 farEnv(vec3 P, vec3 Rd, float rough, float lineK) {
 P = stF(P); Rd = stF(Rd);
 float a = dot(Rd.xy, Rd.xy), b = dot(P.xy, Rd.xy), c = dot(P.xy, P.xy) - uL_R * uL_R;
 float tW = a > 1e-6 ? (-b + sqrt(max(b * b - a * c, 0.0))) / a : 1e7;
 float tC = abs(Rd.z) > 1e-5 ? ((Rd.z > 0.0 ? uL_HalfL : -uL_HalfL) - P.z) / Rd.z : 1e7;
 float t = max(min(tW, tC), 0.0);
 vec3 H = P + Rd * t, col;
 if (tW <= tC) {
  float u = fract(atan(H.y, H.x) / 6.2831853 + 1.0), v = clamp((H.z + uL_HalfL) / (2.0 * uL_HalfL), 0.0, 1.0);
  vec3 land = textureLod(uL_Land, vec2(u, v), 2.0 + 5.0 * rough).rgb;
  float sat = max(land.r, max(land.g, land.b)) - min(land.r, min(land.g, land.b));
  col = land * uL_FarLight + vec3(1.0, 0.7, 0.4) * 0.05 * uL_Night * (1.0 - smoothstep(0.03, 0.12, sat));
 } else {
  float rr = length(H.xy), wr = 25.0 + 300.0 * rough, dr = (rr - uL_CapRingR) / wr;
  col = vec3(0.003, 0.004, 0.007) + uL_CapCol * uL_CapI * 1.5 * (25.0 / wr) * exp(-dr * dr);
  float shn = mix(4000.0, 40.0, rough), glassK = 1.0 - smoothstep(uL_R * 0.9, uL_R * 0.95, rr);
  col += uL_SunCol * uL_SunI * 40.0 * glassK * pow(max(dot(Rd, uL_SunDir), 0.0), shn) * shn / 4000.0;
 }
 if (a > 1e-6 && lineK > 0.0) {
  float tm = clamp(-b / a, 0.0, t);
  vec2 q = P.xy + Rd.xy * tm;
  float d2 = dot(q, q), w = 6.0 + 400.0 * rough * rough, w2 = w * w;
  col += uL_SunlineCol * uL_Sunline * lineK * (1.5 * (36.0 / w2) * exp(-d2 / w2) + 0.12 * exp(-d2 / (w2 + 2500.0)));
 }
 float f = 1.0 - exp(-uL_FogD * uL_FogD * t * t);
 col = mix(col, uL_FogCol, f);
 float Rc = uL_R - 340.0, c2 = dot(P.xy, P.xy) - Rc * Rc;
 if (a > 1e-6) {
  float dc = b * b - a * c2;
  if (dc > 0.0) {
   float sq = sqrt(dc), t1 = (-b - sq) / a, t2 = (-b + sq) / a, lod = 1.0 + 4.0 * rough;
   if (t2 > 0.0 && t2 < t) {
    float cv = textureLod(uL_Cloud, landUVL(P + Rd * t2), lod).r;
    col = mix(col, mix(uL_CloudCol, uL_FogCol, 1.0 - exp(-uL_FogD * uL_FogD * t2 * t2)), clamp(cv * 1.3, 0.0, 0.9));
   }
   if (c2 > 0.0 && t1 > 0.0 && t1 < t) {
    float cv = textureLod(uL_Cloud, landUVL(P + Rd * t1), lod).r;
    col = mix(col, mix(uL_CloudCol, uL_FogCol, 1.0 - exp(-uL_FogD * uL_FogD * t1 * t1)), clamp(cv * 1.3, 0.0, 0.9));
   }
  }
 }
 return col;
}
```

Detail material dekat (1854-1889) dan klas kayu, beton, cat (1941-1990)
```glsl
float mdHash(vec2 p) {
 uvec2 q = uvec2((ivec2(floor(p)) + 65536) & ivec2(0x7fffffff));
 uint n = q.x * 1597334677u ^ q.y * 3812015801u;
 n = (n ^ (n >> 15u)) * 2246822519u; n ^= n >> 13u;
 return float(n) * (1.0 / 4294967295.0);
}
vec3 mdNoiseD(vec2 p) {
 vec2 i = floor(p), f = p - i, u = f * f * (3.0 - 2.0 * f), du = 6.0 * f * (1.0 - f);
 float a = mdHash(i), b = mdHash(i + vec2(1.0, 0.0)), c = mdHash(i + vec2(0.0, 1.0)), d = mdHash(i + vec2(1.0, 1.0));
 float k = a - b - c + d;
 return vec3(a + (b - a) * u.x + (c - a) * u.y + k * u.x * u.y, du * vec2(b - a + k * u.y, c - a + k * u.x));
}
vec2 matDetail(vec3 p, inout vec3 n, float amt, float fp) {
 if (uL_Detail < 0.5 || amt < 0.01) return vec2(0.0);
 vec3 dv = p - cameraPosition; float d2 = dot(dv, dv);
 if (d2 > 3600.0) return vec2(0.0);
 float fade = amt * (1.0 - smoothstep(400.0, 3600.0, d2));
 vec3 w = n * n; w *= w; w /= (w.x + w.y + w.z);
 float fineK = 1.0 - smoothstep(0.008, 0.025, fp), midK = 1.0 - smoothstep(0.03, 0.09, fp);
 vec3 g = vec3(0.0); float r = 0.0, gr = 0.0;
 for (int k = 0; k < 3; k++) {
  vec2 q = k == 0 ? p.yz : k == 1 ? p.xz : p.xy;
  vec3 c = mdNoiseD(q * 1.6 + float(k) * 17.0);
  vec3 e = mdNoiseD(q * 7.0 + float(k) * 31.0);
  vec3 f = mdNoiseD(q * 40.0 + float(k) * 57.0);
  vec2 s = f.yz * (40.0 * 0.0008) * fineK + e.yz * (7.0 * 0.002) * midK;
  vec3 sw = k == 0 ? vec3(0.0, s) : k == 1 ? vec3(s.x, 0.0, s.y) : vec3(s, 0.0);
  float wk = k == 0 ? w.x : k == 1 ? w.y : w.z;
  g += sw * wk; r += (c.x * 2.0 - 1.0) * wk; gr += smoothstep(0.55, 0.85, 0.6 * e.x + 0.4 * c.x) * wk;
 }
 vec3 nb = n - (g - dot(g, n) * n) * fade;
 n = nb * inversesqrt(max(dot(nb, nb), 1e-8));
 return vec2(r, gr) * fade;
}
vec3 matDetailK(float kl, vec3 loc, vec3 p, vec3 n, vec3 col) {
 if (uL_Detail < 0.5) return vec3(1.0);
 vec3 dv = p - cameraPosition; float d2 = dot(dv, dv);
 if (d2 > 2500.0) return vec3(1.0);
 float fade = 1.0 - smoothstep(400.0, 2500.0, d2);
 float fpx = 0.0012 * sqrt(d2);
 float mx = max(col.r, max(col.g, col.b)), mn = min(col.r, min(col.g, col.b));
 float sat = (mx - mn) / max(mx, 1e-3);
 float h = loc.y;
 float hz = loc.x + loc.z;
 vec3 m = vec3(1.0);
 if (kl < 1.5) {
  float wood = smoothstep(0.3, 0.45, sat);
  float ac = h + loc.z;
  float kM = 1.0 - smoothstep(0.012, 0.04, fpx), kF = 1.0 - smoothstep(0.004, 0.012, fpx);
  float g1 = mdNoiseD(vec2(loc.x * 1.3, ac * 24.0)).x - 0.5;
  float g2 = mdNoiseD(vec2(loc.x * 3.7 + 9.0, ac * 90.0)).x - 0.5;
  float gr = g1 * kM + 0.7 * g2 * kF;
  float kn = smoothstep(0.86, 0.95, mdNoiseD(vec2(loc.x * 9.0 + 3.0, ac * 22.0)).x);
  m = vec3(1.0 + 0.62 * gr, 1.0 + 0.7 * gr, 1.0 + 0.88 * gr);
  m *= 1.0 - 0.32 * kn * kM;
  m = mix(vec3(1.0), m, wood);
 } else if (kl < 2.5) {
  float conc = (1.0 - smoothstep(0.12, 0.28, sat)) * (1.0 - smoothstep(0.72, 0.85, mx));
  vec3 an = abs(n);
  vec2 uvp = an.z > max(an.x, an.y) ? p.xy : (an.x > an.y ? p.yz : p.xz);
  float kM = 1.0 - smoothstep(0.02, 0.07, fpx), kF = 1.0 - smoothstep(0.006, 0.02, fpx);
  float agg = (mdNoiseD(uvp * 13.0).x - 0.5) * kM + 0.6 * (mdNoiseD(uvp * 41.0 + 5.0).x - 0.5) * kF;
  float pore = smoothstep(0.8, 0.92, mdNoiseD(uvp * 47.0 + 11.0).x) * kF;
  float rr = max(length(p.xy), 1.0);
  float side = 1.0 - smoothstep(0.35, 0.75, abs(dot(n, vec3(p.xy / rr, 0.0))));
  float stain = smoothstep(0.52, 0.85, mdNoiseD(vec2(hz * 8.0 + 13.0, h * 0.8)).x) * side;
  m = vec3(1.0 + 0.22 * agg);
  m *= 1.0 - 0.22 * pore;
  m *= mix(vec3(1.0), vec3(0.8, 0.82, 0.78), 0.8 * stain);
  m = mix(vec3(1.0), m, conc);
 } else {
  float low = 1.0 - smoothstep(0.0, 0.5, h);
  float dust = low * (0.4 + 0.6 * mdNoiseD(vec2(hz * 6.0, h * 10.0)).x);
  m = mix(vec3(1.0), vec3(0.6, 0.58, 0.52), 0.6 * dust);
  float kF = 1.0 - smoothstep(0.006, 0.02, fpx);
  float zone = 1.0 - smoothstep(0.4, 1.6, h);
  float chip = smoothstep(0.9, 0.97, mdNoiseD(vec2(hz * 37.0, h * 37.0 + hz * 3.0)).x) * zone * kF;
  m = mix(m, vec3(0.3) / max(col, vec3(0.04)), 0.5 * chip);
 }
 return mix(vec3(1.0), m, fade);
}
```

### B. Tanah (GLSL, 2718-3301). `mdNoiseD` di Lampiran A, `mdG`/`mdRough`/`mdK` dipakai kilap di bagian 2

Trotoar, angin padang, jalur taman, halaman
```glsl
float sidewalkD(vec2 P, float art) {
 const float CIRC = 6283.185307;
 float s = P.x, za = P.y;
 if (za < 225.0 || za > 2517.0) return -1.0;
 float sw = mod(s + CIRC * 0.5, CIRC) - CIRC * 0.5;
 if (abs(sw) > CIRC * 0.5 - 30.0) return -1.0;
 float kS = floor(s / art + 0.5), dS = s - kS * art, km = mod(kS, 26.0);
 bool bl = km < 0.5 || km > 25.5;
 float kZ = floor(za / 250.0 + 0.5), dZ = za - kZ * 250.0;
 bool ringZ = abs(kZ - 4.0) < 0.5 || abs(kZ - 8.0) < 0.5;
 bool artZ = kZ >= 1.0 && kZ <= 10.0 && !ringZ;
 float roadS = bl ? 20.0 : 12.0;
 if (abs(dS) < roadS || (artZ && abs(dZ) < 12.0) || (ringZ && abs(dZ) < 8.5)) return -1.0;
 float d = 1e3, dA = abs(dS) - roadS, dB = abs(dZ) - 12.0;
 if (dA < 5.0) d = dA;
 if (artZ && dB < 5.0) d = min(d, dB);
 return d < 5.0 ? d : -1.0;
}`;
float meadowMask(float h) { return smoothstep(0.8, 2.5, h); }
float meadowGust(vec2 P, vec2 off) {
 vec2 q = (P - off) * 0.03;
 float g = 0.6 * vnoise(q) + 0.4 * vnoise(q * 2.3 + 11.0);
 return smoothstep(0.42, 0.8, g);
}
```

Noise dan bantuan garis
```glsl
float hash2(vec2 p) {
 uvec2 q = uvec2(ivec2(floor(p)) + 32768);
 uint n = q.x * 1597334677u ^ q.y * 3812015801u;
 n = (n ^ (n >> 15u)) * 2246822519u; n ^= n >> 13u;
 return float(n) * (1.0 / 4294967295.0);
}
float vnoise(vec2 p) {
 vec2 i = floor(p), f = fract(p), u = f * f * (3.0 - 2.0 * f);
 return mix(mix(hash2(i), hash2(i + vec2(1, 0)), u.x), mix(hash2(i + vec2(0, 1)), hash2(i + vec2(1, 1)), u.x), u.y);
}
float fbm2(vec2 p) { return 0.62 * vnoise(p) + 0.38 * vnoise(p * 2.31 + 17.0); }
float grainN(vec2 p) {
 vec2 q = mat2(0.8, -0.6, 0.6, 0.8) * p * 2.17 + 7.3;
 return clamp(0.5 + 1.7 * (0.55 * vnoise(p) + 0.45 * vnoise(q) - 0.5), 0.0, 1.0);
}
float lineAA(float d, float hw, float fp) {
 float cov = 1.0 - smoothstep(hw - fp, hw + fp, abs(d));
 return cov * clamp(2.0 * hw / max(fp, 1e-4), 0.0, 1.0);
}
float dashAA(float x, float period, float duty, float fp) {
 float f = fract(x / period);
 float on = smoothstep(0.0, 0.04, f) * (1.0 - smoothstep(duty, duty + 0.04, f));
 return mix(on, duty, smoothstep(period * 0.1, period * 0.4, fp));
}
float roadMarks(float d, float x, float hwRoad, float fp) {
 float c = lineAA(d, 0.08, fp) * dashAA(x, 12.0, 0.5, fp);
 float e = lineAA(abs(d) - (hwRoad - 0.7), 0.08, fp);
 return max(c, e);
}
float laneTracks(float d, float c) { float x = abs(abs(d - c) - 0.8); return 1.0 - smoothstep(0.12, 0.42, x); }
float boxSD(vec2 p, vec2 c, vec2 h) { vec2 q = abs(p - c) - h; return max(q.x, q.y); }
#ifdef REAL33
uniform vec4 uLakes[3];
float lakeSD(float s, float za) {
 float C = 2.0 * PI * uR, sd = 1e4;
 for (int i = 0; i < 3; i++) {
  vec4 L = uLakes[i]; vec2 ab = max(L.zw, vec2(1.0));
  float ds = s - L.x; ds -= C * floor(ds / C + 0.5);
  vec2 d = vec2(ds, za - L.y), e = d / ab;
  float rho = length(e), g = length(d / (ab * ab)) / max(rho, 1e-4);
  sd = min(sd, (rho - 1.0) / max(g, 1e-5));
 }
 return sd;
}
```

main() sampai sebelum genangan
```glsl
float a = atan(vPos.y, vPos.x);
float za = vPos.z + uHalfL;
vec2 uv = vec2(fract(a / (2.0 * PI) + 1.0), za / uL);
vec2 dx = dFdx(vPos.xy), dy = dFdy(vPos.xy);
float r2 = dot(vPos.xy, vPos.xy);
vec2 gx = vec2((vPos.x * dx.y - vPos.y * dx.x) / r2 / (2.0 * PI), dFdx(za) / uL);
vec2 gy = vec2((vPos.x * dy.y - vPos.y * dy.x) / r2 / (2.0 * PI), dFdy(za) / uL);
vec3 base = textureGrad(uLand, uv, gx, gy).rgb;
#ifdef DECK
{
 vec3 sb0 = sqrt(max(base, 0.0));
 float mx0 = max(sb0.r, max(sb0.g, sb0.b)), sat0 = (mx0 - min(sb0.r, min(sb0.g, sb0.b))) / max(mx0, 1e-3);
 if (sb0.b - max(sb0.r, sb0.g) > 0.02 || sat0 > 0.2) base = vec3(0.05, 0.055, 0.062);
}
#endif
float fpA = length(fwidth(vPos.xy)), fpZ = fwidth(za);
float fp = max(fpA, fpZ);
float s = a * uR;
vec2 P = vec2(s, za);
if (abs(a) > PI - uGapHalf) discard;
float eyeDist = length(vWorld - cameraPosition);
float rEd = 9.0, rLoc = 0.0;
#if !defined(TEKS_LAMA) && !defined(DECK)
if (za >= uYardZ.x && za <= uYardZ.y && fp < 3.0) {
 float yk = (uL / (uYardZ.y - uYardZ.x));
 vec2 ym = textureGrad(uYardTex, vec2(uv.x, (za - uYardZ.x) / (uYardZ.y - uYardZ.x)), vec2(gx.x, gx.y * yk), vec2(gy.x, gy.y * yk)).rg;
 if (max(ym.r, ym.g) > 0.02) {
  float w = clamp(fp * 0.5, 0.03, 0.5), cC = smoothstep(0.5 - w, 0.5 + w, ym.r), cA = smoothstep(0.5 - w, 0.5 + w, ym.g);
  vec2 rmY = textureGrad(uRoadM, uv, gx, gy).rg;
  vec3 bY = pow(max(base, 0.0), vec3(1.0 / 2.2));
  float k = (1.0 - smoothstep(0.3, 0.7, rmY.r + rmY.g)) * (1.0 - step(0.06, bY.b - max(bY.r, bY.g))) * (1.0 - smoothstep(2.0, 3.0, fp));
  base = mix(base, vec3(0.485, 0.456, 0.392), cC * k);
  base = mix(base, vec3(0.0685, 0.0742, 0.0844), cA * k);
 }
}
#endif
#if !defined(TEKS_LAMA) && !defined(DECK)
{
 vec2 rm = textureGrad(uRoadM, uv, gx, gy).rg;
 float rc = rm.r + rm.g, kR = 1.0 - smoothstep(0.8, 2.0, fp);
 rEd = rc > 0.97 ? 9.0 : rc < 0.003 ? -9.0 : (rc - 0.5) * 3.07;
 rLoc = rm.g / max(rc, 1e-3);
 if (kR > 0.0 && rc > 0.003) {
  vec3 artS = vec3(0.294, 0.306, 0.325), locS = vec3(0.333, 0.345, 0.365);
  vec3 aS = mix(artS, locS, rLoc), bS = pow(max(base, 0.0), vec3(1.0 / 2.2));
  float inR = rc > 0.97 ? 1.0 : smoothstep(-fp, fp, rEd);
  float r = min(rc, 0.8);
  vec3 outS = clamp((bS - r * aS) / (1.0 - r), 0.0, 1.0);
  vec3 nb = mix(pow(outS, vec3(2.2)), pow(aS, vec3(2.2)), inR);
  base = mix(base, nb, kR * (rc > 0.97 ? 0.0 : 1.0));
 }
}
#endif
vec3 sb = sqrt(max(base, 0.0));
float mx = max(sb.r, max(sb.g, sb.b)), mn = min(sb.r, min(sb.g, sb.b));
float sat = (mx - mn) / max(mx, 1e-3);
float lum = dot(sb, vec3(0.299, 0.587, 0.114));
float blueX = sb.b - max(sb.r, sb.g);
float wetM = smoothstep(0.06, 0.12, blueX);
float waterM = wetM * (1.0 - smoothstep(0.52, 0.60, sb.g));
float shoreM = wetM - waterM;
float grayM = (1.0 - smoothstep(0.145, 0.165, sat)) * (1.0 - wetM);
float asphM = grayM * (1.0 - smoothstep(0.38, 0.46, lum));
float concM = grayM - asphM;
float vegM = max(0.0, 1.0 - grayM - wetM);
#ifdef TERRAIN
float hgC = uR - length(vWorld.xy);
if (hgC < -0.25) {
 waterM = smoothstep(-3.0, -3.6, hgC); wetM = 1.0; shoreM = 1.0 - waterM;
 grayM = 0.0; asphM = 0.0; concM = 0.0; vegM = 0.0;
}
#endif
vec3 col = base;
float big = fbm2(P / 38.0);
col *= mix(1.0, 0.86 + 0.28 * big, vegM);
#if defined(TERRAIN) && defined(REAL33)
if (uL_Detail > 0.5 && vegM > 0.01) {
 float rw0 = max(length(vWorld.xy), 1.0);
 float cs0 = clamp(dot(vNrm, vec3(-vWorld.xy / rw0, 0.0)) / max(length(vNrm), 1e-4), 0.0, 1.0);
 float sinA = sqrt(max(1.0 - cs0 * cs0, 0.0));
 float sl = smoothstep(0.04, 0.12, sinA);
 float hh0 = uR - length(vWorld.xy);
 col *= mix(vec3(1.0), vec3(1.09, 1.03, 0.80), 0.55 * smoothstep(2.0, 12.0, hh0) * vegM);
 if (sinA > 0.04) {
  float soilN = 0.6 * vnoise(P / 6.0 + 2.0) + 0.4 * vnoise(P / 1.7 + 9.0);
  float soilM = smoothstep(0.5, 0.8, soilN + 3.2 * (sinA - 0.12)) * smoothstep(0.07, 0.13, sinA) * (1.0 - smoothstep(60.0, 260.0, eyeDist));
  float strata = smoothstep(0.35, 0.65, fract(hh0 * 1.6 + 0.9 * vnoise(P / 14.0))) - 0.5;
  col *= 1.0 + 0.07 * strata * sl * vegM * (1.0 - smoothstep(30.0, 140.0, eyeDist));
  col = mix(col, vec3(0.27, 0.20, 0.13) * (0.8 + 0.4 * grainN(P * 2.4)) * (0.9 + 0.2 * vnoise(P / 3.0)), soilM * vegM);
  vegM *= 1.0 - 0.8 * soilM;
 }
}
#endif
col *= mix(1.0, 0.94 + 0.12 * vnoise(P / 9.0), concM + asphM);
bool bankNew = false;
#ifdef REAL33
float sdLk = 1e4;
if (uL_Detail > 0.5 && (shoreM > 0.01 || waterM > 0.01)) sdLk = lakeSD(s, za);
if (uL_Detail > 0.5 && shoreM > 0.01 && sdLk > -3.0 && sdLk < 14.0) {
 float wetB = 1.0 - smoothstep(0.0, 1.6 + 1.4 * vnoise(P * 0.45), sdLk);
 float fq = 1.0 - smoothstep(0.04, 0.35, fp);
 float gN = mix(0.5, grainN(P * 7.0), fq), pebN = mix(0.5, grainN(P * 13.0 + 8.0), fq), pebM = smoothstep(0.55, 0.75, grainN(P * 3.1 + 5.0));
 vec3 sand = vec3(0.40, 0.35, 0.26) * (0.78 + 0.44 * gN);
 vec3 peb = vec3(0.34, 0.33, 0.31) * (0.6 + 0.8 * pebN);
 vec3 bank = mix(sand, peb, pebM * 0.65);
 bank = mix(bank, bank * vec3(0.52, 0.50, 0.46), wetB);
 float smk = shoreM * smoothstep(0.15, 0.5, shoreM + (vnoise(P * 0.55) - 0.5) * 0.7);
 col = mix(col, bank, smk);
 bankNew = true;
}
#endif
if (!bankNew) col = mix(col, vec3(0.30, 0.28, 0.25) * (0.85 + 0.3 * vnoise(P * 0.8)), shoreM);
#ifdef TERRAIN
if (hgC < -0.25) {
 float rowI = floor(hgC / 0.45), jx = fract(s / 1.1 + 0.5 * rowI);
 float jn = max(1.0 - smoothstep(0.0, 0.04, abs(fract(hgC / 0.45) - 0.5) - 0.44), 1.0 - smoothstep(0.0, 0.03, min(jx, 1.0 - jx)));
 vec3 stn = vec3(0.42, 0.40, 0.36) * (0.8 + 0.35 * hash2(vec2(floor(s / 1.1 + 0.5 * rowI), rowI)));
 col = mix(col, mix(stn, stn * 0.55, jn * (1.0 - smoothstep(30.0, 90.0, eyeDist))), shoreM);
 col = mix(col, col * 0.55, smoothstep(-2.6, -3.2, hgC) * shoreM);
}
#endif
float kS = floor(s / uArt + 0.5);
float dS = s - kS * uArt;
float kZ = floor(za / 250.0 + 0.5);
float dZ = za - kZ * 250.0;
float kSm = mod(kS, 26.0);
bool blvd = kSm < 0.5 || kSm > 25.5;
float swd = wetM < 0.5 ? sidewalkD(vec2(s, za), uArt) : -1.0;
if (swd >= 0.0) {
 float curbM = 1.0 - smoothstep(0.25, 0.35, swd);
 vec3 pav = vec3(0.60, 0.59, 0.56) * (0.94 + 0.12 * vnoise(P / 7.0)) * (swd > 0.3 && swd < 1.8 ? 0.88 : 1.0);
 col = mix(pav, vec3(0.74, 0.73, 0.70), curbM);
 concM = 1.0; asphM = 0.0; vegM = 0.0; grayM = 1.0;
}
#ifndef TEKS_LAMA
if (uL_Detail > 0.5 && swd < 0.0 && rEd < 0.0 && rEd > -0.32 && waterM < 0.5) {
 float kb = (1.0 - smoothstep(-0.3 - fp, -0.3 + fp, -rEd)) * (1.0 - smoothstep(1.0, 2.0, fp));
 col = mix(col, vec3(0.66, 0.65, 0.62) * (0.93 + 0.12 * vnoise(P * 4.0)) * mix(1.0, 0.8, smoothstep(-0.12, -0.3, rEd)), kb);
 concM = mix(concM, 1.0, kb); vegM *= 1.0 - kb; asphM *= 1.0 - kb; grayM = mix(grayM, 1.0, kb);
}
#endif
if (waterM < 0.5) {
 float pdr = pathD(P);
 if (pdr < 1.2) {
  float pdn = pdr + (vnoise(P * 1.3) - 0.5) * 0.4 + (vnoise(P * 5.3 + 2.0) - 0.5) * 0.14;
  float pm = 1.0 - smoothstep(-0.04, 0.14, pdn);
  float rim = (1.0 - smoothstep(0.14, 1.1, pdn)) * (1.0 - pm);
  float gr = grainN(P * 13.0), pb = smoothstep(0.78, 0.86, grainN(P * 6.5 + 3.0));
  vec3 pc = vec3(0.50, 0.44, 0.34) * (0.86 + 0.26 * gr) * (0.94 + 0.12 * vnoise(P / 2.7));
  pc = mix(pc, vec3(0.64, 0.58, 0.48), pb * 0.6);
  col = mix(col, col * vec3(1.12, 1.0, 0.78), rim * 0.45 * vegM);
  col = mix(col, pc, pm);
  vegM *= 1.0 - max(pm, rim * 0.5);
 }
}
float inFarm = step(uFieldZ.x, za) * step(za, uFieldZ.y);
float farmRoadZ = inFarm * (1.0 - step(6400.0, za) * step(za, 6900.0));
float dirtM = farmRoadZ * (!blvd && mod(kS, 2.0) < 0.5 ? 1.0 : 0.0) * (1.0 - smoothstep(2.7, 3.3, abs(dS)));
vegM *= 1.0 - dirtM;
vec4 fd = inFarm > 0.5 ? textureLod(uFieldTex, vec2(uv.x, (za - uFieldZ.x) / (uFieldZ.y - uFieldZ.x)), 0.0) : vec4(0.0);
float fieldM = step(0.2, fd.b) * vegM;
bool corn = abs(fd.b - 0.784) < 0.05;
if (fieldM > 0.5 && abs(fd.b - 0.627) < 0.03) {
 vec3 ws = wheatStage(fd.g);
 col *= ws.z > 0.5 ? vec3(0.95, 0.85, 0.68) : mix(vec3(0.6, 1.0, 0.5), vec3(1.0), ws.y);
}
float detail = 1.0 - smoothstep(1.2, 3.0, fp);
vec2 mdG = vec2(0.0); float mdRough = 0.8, mdK = 0.0;
if (detail > 0.0) {
 float spk = grainN(P * 18.0) - 0.5;
 float asph = 1.0 + (0.10 * spk) * (1.0 - smoothstep(0.02, 0.08, fp)) + 0.06 * (vnoise(P / 2.5) - 0.5);
 float mark = 0.0;
 if (!blvd && za > 150.0 && za < 3200.0 && abs(dS) < 13.0 && !(abs(dZ) < 13.0 && za > uCityZ.x - 13.0 && za < uCityZ.y + 13.0))
  mark = roadMarks(dS, za, 12.0, fp);
 if (za > uCityZ.x - 13.0 && za < uCityZ.y + 13.0 && abs(dZ) < 13.0 && abs(dS) > (blvd ? 21.0 : 13.0))
  mark = max(mark, roadMarks(dZ, s, 12.0, fp));
 if (blvd && za > 150.0 && abs(dS) < 21.0) mark = max(mark, lineAA(abs(dS) - 19.3, 0.1, fp));
 if (blvd && za > 150.0 && za < 7850.0 && !(abs(dZ) < 13.0 && za < uCityZ.y + 13.0)) {
  mark = max(mark, lineAA(abs(dS) - 9.1, 0.1, fp));
  mark = max(mark, lineAA(abs(dS) - 12.9, 0.07, fp) * step(0.45, fract(za / 9.0)));
 }
 vec3 asphCol = col * asph;
 float trk = 0.0;
 #ifndef TEKS_LAMA
 float fD = 1.0 - smoothstep(0.12, 0.25, fp);
 if (uL_Detail > 0.5 && asphM > 0.01 && fD > 0.0) {
  vec3 a0 = asphCol; float mk0 = mark;
  float fK = 1.0 - smoothstep(0.03, 0.12, fp), fF = 1.0 - smoothstep(0.006, 0.025, fp);
  asphCol *= 1.0 + (0.08 * (grainN(P * 55.0) - 0.5) + 0.22 * smoothstep(0.8, 0.92, grainN(P * 41.0 + 3.0))) * fF;
  bool cityZ = za > uCityZ.x - 13.0 && za < uCityZ.y + 13.0;
  float dl = -1.0, oil = 0.0;
  if (!blvd && za > 150.0 && za < 2600.0 && abs(dS) < 12.0 && !(abs(dZ) < 13.0 && cityZ)) dl = abs(dS);
  else if (cityZ && abs(dZ) < 12.0 && abs(dS) > (blvd ? 21.0 : 13.0)) dl = abs(dZ);
  if (dl >= 0.0) {
   trk = laneTracks(dl, 2.75) + laneTracks(dl, 8.25);
   oil = (1.0 - smoothstep(0.15, 0.55, abs(dl - 2.75))) + (1.0 - smoothstep(0.15, 0.55, abs(dl - 8.25)));
  } else if (blvd && za > 150.0 && abs(dS) > 9.3 && abs(dS) < 21.0) {
   trk = laneTracks(abs(dS), 11.0) + laneTracks(abs(dS), 16.1);
   oil = (1.0 - smoothstep(0.15, 0.55, abs(abs(dS) - 11.0))) + (1.0 - smoothstep(0.15, 0.55, abs(abs(dS) - 16.1)));
  } else if (rEd > 0.0 && rEd < 2.0) trk = 1.0 - smoothstep(0.15, 0.45, abs(rEd - 0.95));
  trk *= 0.75 + 0.5 * vnoise(P * vec2(0.13, 0.13) + 4.0);
  oil *= smoothstep(0.5, 0.8, vnoise(P * 0.7 + 21.0)) * fK;
  asphCol *= (1.0 - 0.1 * trk) * (1.0 - 0.18 * oil);
  vec2 pcl = floor(P / 7.0);
  if (hash2(pcl + 41.0) < 0.09) {
   vec2 pc = (pcl + 0.3 + 0.4 * vec2(hash2(pcl + 5.0), hash2(pcl + 9.0))) * 7.0;
   vec2 ph = 0.6 + vec2(hash2(pcl + 13.0), hash2(pcl + 17.0)) * 1.8;
   float sd = boxSD(P, pc, ph);
   float pm = 1.0 - smoothstep(-fp, fp, sd), seam = (1.0 - smoothstep(0.02, 0.05 + fp, abs(sd))) * fK;
   asphCol *= mix(1.0, 0.78 + 0.08 * vnoise(P * 3.0), pm) * (1.0 - 0.4 * seam);
  }
  float cn = abs(vnoise(P * 0.9) - 0.5) + 0.35 * abs(vnoise(P * 2.7 + 5.0) - 0.5);
  float crack = (1.0 - smoothstep(0.0, 0.012 + fwidth(cn), cn)) * smoothstep(0.6, 0.76, vnoise(P * 0.045 + 3.0)) * (1.0 - smoothstep(0.02, 0.06, fp));
  asphCol *= 1.0 - 0.5 * crack;
  if (rEd > 0.0 && rEd < 0.6) asphCol *= 1.0 - (0.2 + 0.1 * vnoise(P * 2.0)) * (1.0 - smoothstep(0.08, 0.45, rEd));
  vec2 mcl = floor(P / 24.0);
  if (hash2(mcl + 71.0) < 0.45 && rEd > 1.0) {
   vec2 mp = (mcl + 0.2 + 0.6 * vec2(hash2(mcl + 3.0), hash2(mcl + 8.0))) * 24.0;
   float rr = length(P - mp);
   if (rr < 0.5) {
    float disc = 1.0 - smoothstep(0.33 - fp, 0.33 + fp, rr);
    float grid = max(lineAA(fract((P.x - mp.x) / 0.08 + 0.5) - 0.5, 0.12, fp / 0.08), lineAA(fract((P.y - mp.y) / 0.08 + 0.5) - 0.5, 0.12, fp / 0.08));
    vec3 iron = vec3(0.055, 0.052, 0.05) * (1.0 + 0.6 * grid * fK) * (1.0 - 0.4 * (1.0 - smoothstep(0.02, 0.045 + fp, abs(rr - 0.3))));
    asphCol = mix(asphCol, iron, disc);
    asphCol *= 1.0 - 0.25 * (1.0 - smoothstep(0.33, 0.45, rr)) * (1.0 - disc);
   }
  }
  mark *= (0.55 + 0.45 * smoothstep(0.25, 0.7, vnoise(P * 1.7 + 2.0))) * mix(1.0, 0.75 + 0.25 * grainN(P * 30.0), fF) * (1.0 - 0.35 * min(trk, 1.0));
  asphCol = mix(a0, asphCol, fD); mark = mix(mk0, mark, fD); trk *= fD;
 }
 #endif
 asphCol = mix(asphCol, vec3(0.62, 0.62, 0.58), mark * 0.85 * detail);
 col = mix(col, asphCol, asphM);
 #ifndef TEKS_LAMA
 vec2 tS = vec2(3.0);
 if (uL_Detail > 0.5) { vec2 tw = floor(P / 60.0); float hz = hash2(tw + 77.0), t0 = hz < 0.3 ? 1.5 : hz < 0.6 ? 2.0 : hz < 0.8 ? 2.5 : 3.0;
  tS = hash2(tw + 78.0) < 0.5 ? vec2(t0) : (hash2(tw + 79.0) < 0.5 ? vec2(t0, t0 * 1.5) : vec2(t0 * 1.5, t0)); }
 #else
 const vec2 tS = vec2(3.0);
 #endif
 vec2 tid = floor(P / tS);
 float tv = 0.94 + 0.12 * hash2(tid + 101.0);
 vec2 tf = abs(fract(P / tS + 0.5) - 0.5) * tS;
 float joint = max(lineAA(tf.x, 0.03, fp), lineAA(tf.y, 0.03, fp));
 col = mix(col, col * mix(tv, 0.72, joint) * (1.0 + 0.05 * spk * (1.0 - smoothstep(0.02, 0.08, fp))), concM * detail);
 #ifndef TEKS_LAMA
 if (uL_Detail > 0.5 && concM > 0.01 && fD > 0.0) {
  float fK = 1.0 - smoothstep(0.03, 0.12, fp), fF = 1.0 - smoothstep(0.006, 0.025, fp);
  vec3 cc = vec3(1.0) + (vec3(hash2(tid + 7.0), hash2(tid + 11.0), hash2(tid + 13.0)) - 0.5) * 0.04;
  cc *= 1.0 - 0.12 * smoothstep(0.6, 0.85, vnoise(P * 0.35 + 9.0));
  cc *= 1.0 - 0.25 * joint * (0.4 + 0.6 * vnoise(P * 1.3));
  cc *= 1.0 + 0.06 * (grainN(P * 48.0) - 0.5) * fF;
  vec2 gc = floor(P / 0.7);
  if (hash2(gc + 31.0) < 0.06) { vec2 gp = (gc + 0.2 + 0.6 * vec2(hash2(gc + 2.0), hash2(gc + 4.0))) * 0.7;
   cc *= 1.0 - 0.45 * (1.0 - smoothstep(0.02, 0.03 + fp, length(P - gp) - 0.012 * hash2(gc + 6.0))) * fK; }
  if (hash2(tid + 3.0) < 0.12) {
   vec2 fr = fract(P / tS) - 0.5, cd = vec2(hash2(tid + 21.0), hash2(tid + 23.0)) - 0.5;
   float an = hash2(tid + 25.0) * 3.1416, d = dot(fr - cd * 0.5, vec2(-sin(an), cos(an))) * tS.x + 0.03 * (vnoise(P * 9.0) - 0.5);
   cc *= 1.0 - 0.45 * (1.0 - smoothstep(0.003, 0.006 + fp, abs(d))) * (1.0 - smoothstep(0.02, 0.05, fp));
  }
  if (swd >= 0.0) cc *= (1.0 - 0.14 * (1.0 - smoothstep(0.3, 0.9, swd))) * (1.0 - 0.12 * smoothstep(4.2, 4.9, swd) * (0.5 + vnoise(P * 1.1)));
  if (rEd < 0.0 && rEd > -1.6) cc *= 1.0 - 0.1 * smoothstep(-1.0, -1.5, rEd);
  col = mix(col, col * mix(vec3(1.0), cc, fD), concM * detail);
 }
 #endif
 if (uL_Detail > 0.5) {
  mdK = (asphM + concM * 0.7) * detail;
  vec3 nA = mdNoiseD(P * 22.0 + 5.0), nB = mdNoiseD(P * 5.0 + 19.0), nC = mdNoiseD(P * 0.35 + 3.0);
  float fineK = 1.0 - smoothstep(0.01, 0.03, fp), midK = 1.0 - smoothstep(0.04, 0.12, fp);
  mdG = mdK * (nA.yz * (22.0 * 0.0016) * fineK + nB.yz * (5.0 * 0.008) * midK);
  mdRough = mix(0.9, 0.55, smoothstep(0.45, 0.85, nC.x)) * (1.0 - 0.06 * joint);
  col *= 1.0 - 0.1 * mdK * smoothstep(0.5, 0.85, 0.55 * nB.x + 0.45 * nC.x);
  mdRough = mix(mdRough, 0.42, min(trk, 1.0) * 0.6 * asphM);
 }
 float ruts = max(lineAA(abs(dS) - 1.0, 0.28, fp), 0.0);
 col = mix(col, col * (0.92 + 0.16 * grainN(P * 9.0) * (1.0 - smoothstep(0.03, 0.12, fp))) * (1.0 - 0.2 * ruts), dirtM * detail);
 float gN = vnoise(P * 3.3) * 0.6 + grainN(P * 11.0) * 0.4 * (1.0 - smoothstep(0.03, 0.1, fp));
 col *= mix(1.0, 0.86 + 0.28 * gN, vegM * (1.0 - fieldM) * detail);
 if (fieldM > 0.0) {
  float ang = corn ? 0.5 * PI : fd.r * PI;
  vec2 dir = vec2(cos(ang), sin(ang));
  float per = corn ? 0.76 : 0.7 + fd.g * 0.9;
  float u = dot(P, vec2(-dir.y, dir.x));
  float along = dot(P, dir);
  float row = 1.0 - smoothstep(0.18, 0.42, abs(fract(u / per) - 0.5) * 2.0);
  row *= 0.8 + 0.4 * vnoise(vec2(along * 1.7, u / per * 3.0));
  float rowAmp = 1.0 - smoothstep(0.2 * per, 0.55 * per, fp);
  bool plow = abs(fd.b - 0.502) < 0.03;
  vec3 soil = vec3(0.16, 0.11, 0.07);
  vec3 cropCol = plow ? col * (0.8 + 0.35 * row) : mix(soil * (0.8 + 0.4 * big), col * 1.12, row);
  vec3 avg = plow ? col * 0.98 : mix(soil, col * 1.12, 0.45);
  vec3 fcol = mix(mix(col, avg, 0.6), cropCol, rowAmp);
  float tr = abs(fract(u / 18.0) - 0.5) * 18.0;
  fcol *= 1.0 - 0.25 * max(lineAA(tr - 0.9, 0.22, fp), lineAA(tr + 0.9, 0.22, fp));
  if (corn) fcol = mix(fcol, vec3(0.13, 0.10, 0.065) * (0.7 + 0.6 * vnoise(P * 2.3)) + vec3(0.05, 0.05, 0.02) * grainN(P * 7.0), 1.0 - smoothstep(uCornR * 0.85, uCornR, eyeDist));
  col = mix(col, fcol, fieldM * detail);
 }
}
col = mix(col, col * (abs(fd.b - 0.502) < 0.03 ? 0.98 : 0.86), fieldM * (1.0 - detail));
#ifdef REAL33
if (uL_Detail > 0.5 && fieldM > 0.01) {
 float ang2 = corn ? 0.5 * PI : fd.r * PI;
 vec2 dir2 = vec2(cos(ang2), sin(ang2));
 float u2 = dot(P, vec2(-dir2.y, dir2.x)), al2 = dot(P, dir2);
 float st = 0.6 * vnoise(vec2(al2 / 110.0, u2 / 7.0 + 31.0 * fd.g)) + 0.4 * vnoise(vec2(al2 / 45.0, u2 / 3.1 + 7.0));
 float mt = fbm2(P / 23.0 + 17.0 * fd.g);
 float fk = 1.0 - smoothstep(1.2, 4.0, fp);
 col *= mix(1.0, 0.86 + 0.3 * mt, fieldM) * mix(1.0, 0.8 + 0.4 * st, fieldM * fk);
}
#endif
{
 float kRg = floor(za / 1000.0 + 0.5), dRz = za - kRg * 1000.0, dR = abs(dRz);
 if (kRg >= 1.0 && kRg <= 7.0 && dR < 10.6) {
  float pz = (dRz + 8.0) / (16.0 / 6.0);
  vec2 plId = vec2(floor(s / 4.0), floor(pz));
  vec3 deck = vec3(0.40, 0.42, 0.45) * (0.9 + 0.2 * hash2(plId + 7.0)) * (0.96 + 0.08 * vnoise(P * 1.7));
  float seam = max(lineAA((fract(s / 4.0 + 0.5) - 0.5) * 4.0, 0.025, fp), lineAA((fract(pz + 0.5) - 0.5) * (16.0 / 6.0), 0.025, fp));
  float rivet = lineAA((fract(s / 0.5 + 0.5) - 0.5) * 0.5, 0.03, fp) * lineAA((fract(pz + 0.5) - 0.5) * (16.0 / 6.0), 0.12, fp);
  deck *= 1.0 - 0.45 * seam; deck += vec3(0.12) * rivet;
  float edge = smoothstep(8.0, 8.2, dR);
  float haz = step(0.5, fract((s + dRz * sign(dRz)) / 1.2));
  vec3 edgeC = mix(vec3(0.06, 0.06, 0.07), vec3(0.75, 0.55, 0.08), haz * (1.0 - smoothstep(9.6, 9.8, dR)) * step(8.4, dR));
  vec3 ringC = mix(deck, edgeC, edge);
  col = mix(ringC, col, smoothstep(10.2, 10.6, dR));
  vegM *= smoothstep(10.2, 10.6, dR); fieldM *= smoothstep(10.2, 10.6, dR);
 }
}
{
 bool tuftCrop = abs(fd.b - 0.627) < 0.03 || abs(fd.b - 0.690) < 0.03 || abs(fd.b - 0.878) < 0.03;
 float underM = vegM * (1.0 - dirtM) * (fieldM > 0.5 ? (tuftCrop ? 1.0 : 0.0) : 1.0);
 col = mix(col, col * vec3(0.62, 0.58, 0.46), underM * (1.0 - smoothstep(uGrassR * 0.7, uGrassR, eyeDist)));
}
{
 float mm = meadowMask(uR - length(vWorld.xy)) * vegM * (1.0 - fieldM) * uMeadowOn;
 if (mm > 0.01) {
  float w = meadowGust(vec2(s < 0.0 ? s + 2.0 * PI * uR : s, za), uGustOff) * (1.0 - smoothstep(250.0, 700.0, eyeDist));
  col = mix(col, col * vec3(1.02, 1.05, 0.94) * (0.95 + 0.12 * w), mm);
  col = mix(col, col * vec3(0.55, 0.6, 0.48), mm * (1.0 - smoothstep(uMeadowR * 0.6, uMeadowR, eyeDist)));
 }
}
```

### C. Planet, cincin, bulan, silau

Profil cincin, pita warna (JavaScript, bakar jadi tekstur) (2074-2109, 2114-2135)
```glsl
const sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const h1 = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const n1 = (x) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return h1(i) * (1 - u) + h1(i + 1) * u; };
const fbm1 = (x) => 0.5 * n1(x) + 0.3 * n1(x * 2.7 + 13) + 0.2 * n1(x * 7.3 + 71);
const RN = 4096, RR0 = 66.9, RR1 = 141.0, TAU_MAX = 2.5, ringData = new Uint8Array(RN * 4);
for (let k = 0; k < RN; k++) {
 const r = RR0 + (k + 0.5) / RN * (RR1 - RR0);
 let tau = 0, alb = 0.3, c = [0.8, 0.75, 0.7];
 if (r < 74.51) { tau = 1e-5; }
 else if (r >= 74.658 && r < 91.975) {
  tau = 0.05 + 0.09 * fbm1(r * 9) + (fbm1(r * 1.3 + 5) > 0.68 ? 0.2 : 0);
  if (Math.abs(r - 77.871) < 0.025) tau = 0.35;
  if (r > 87.34 && r < 87.61) tau = Math.abs(r - 87.491) < 0.03 ? 0.35 : 0.005;
  alb = 0.16 + 0.12 * fbm1(r * 3); c = [0.78, 0.72, 0.66];
 } else if (r >= 91.975 && r < 117.507) {
  const x = (r - 91.975) / (117.507 - 91.975);
  const base = x < 0.27 ? 0.8 + 0.7 * x / 0.27 : x < 0.72 ? 2.5 : 1.8;
  tau = Math.min(2.5, Math.max(0.4, base * (0.72 + 0.56 * fbm1(r * 14))));
  alb = 0.42 + 0.16 * fbm1(r * 5 + 2); c = [1.0, 0.9, 0.76];
 } else if (r >= 117.507 && r < 122.34) {
  tau = r < 117.8 ? 0.004 : 0.06 + 0.1 * fbm1(r * 20);
  alb = 0.22; c = [0.74, 0.7, 0.66];
 } else if (r >= 122.34 && r < 136.78) {
  const x = (r - 122.34) / (136.78 - 122.34);
  tau = Math.min(1.0, Math.max(0.4, (1.0 - 0.45 * x) * (0.85 + 0.3 * fbm1(r * 12))));
  if (r > 133.41 && r < 133.735) tau = 0.01;
  if (r > 136.487 && r < 136.529) tau = 0.01;
  alb = 0.47 + 0.08 * fbm1(r * 4); c = [0.96, 0.88, 0.78];
 } else if (Math.abs(r - 139.826) < 0.25) {
  tau = 0.1 * Math.exp(-(((r - 139.826) / 0.08) ** 2)); alb = 0.6; c = [0.95, 0.92, 0.88];
 }
 const k4 = k * 4, b = Math.min(1, alb * 1.7);
 ringData[k4] = Math.round(255 * c[0] * b); ringData[k4 + 1] = Math.round(255 * c[1] * b); ringData[k4 + 2] = Math.round(255 * c[2] * b);
 ringData[k4 + 3] = Math.round(255 * Math.sqrt(Math.min(1, tau / TAU_MAX)));
}
const SAT_BANDS = [
 [-78, '#9c8c6e'], [-62, '#b39a73'], [-52, '#c9ae80'], [-40, '#d6bf8e'], [-30, '#c4a372'], [-20, '#e0c996'],
 [-9, '#c8a676'], [9, '#ecdcb2'], [20, '#c9a878'], [30, '#e2cc98'], [40, '#c6a574'], [52, '#d5bd8c'],
 [62, '#b59d74'], [76, '#a3a192'], [91, '#8e979b'],
];
const JUP_BANDS = [
 [-80, '#8b7b6b'], [-66, '#a39078'], [-58, '#c2b090'], [-50, '#9b7e63'], [-44, '#d8c9ad'], [-37, '#a98163'], [-31, '#dfd0b3'], [-26, '#b98a66'],
 [-20, '#e7d9bf'], [-8, '#a9714f'], [7, '#efe2c2'], [18, '#a8684a'], [25, '#e8dbc0'], [31, '#b08a6a'], [38, '#e1d3b8'], [46, '#a98a6e'],
 [56, '#d6c8ad'], [66, '#a69177'], [80, '#8f8070'], [91, '#7f7a74'],
];
const BANDS = PLANET.key === 'jupiter' ? JUP_BANDS : SAT_BANDS;
const BN = 1024, bandData = new Uint8Array(BN * 4), cA = new THREE.Color(), cB = new THREE.Color();
for (let k = 0; k < BN; k++) {
 const lat = -90 + (k + 0.5) / BN * 180;
 let i = BANDS.findIndex((b) => lat < b[0]); if (i < 0) i = BANDS.length - 1;
 cA.set(BANDS[i][1]);
 const lo = i > 0 ? BANDS[i - 1][0] : -90, hi = BANDS[i][0];
 if (i > 0 && lat - lo < 2) { cB.set(BANDS[i - 1][1]); cA.lerp(cB, 0.5 * (1 - sm(0, 2, lat - lo))); }
 if (i < BANDS.length - 1 && hi - lat < 2) { cB.set(BANDS[i + 1][1]); cA.lerp(cB, 0.5 * (1 - sm(0, 2, hi - lat))); }
 const fine = 0.94 + 0.12 * fbm1(lat * 1.9 + 40);
 bandData.set([cA.r * fine * 255, cA.g * fine * 255, cA.b * fine * 255, 255].map((v) => Math.min(255, Math.round(v))), k * 4);
}
```

Bayangan bulan dan tau cincin (2154-2172)
```glsl
const float PI = 3.141592653589793;
float moonShadow(vec3 P) {
 float sh = 1.0;
 for (int i = 0; i < 8; i++) {
  if (i >= uMoonN) break;
  vec3 d = uMoonS[i].xyz - P; float t = dot(d, uSunL);
  if (t <= 0.0) continue;
  float dist = length(d - t * uSunL), R = uMoonS[i].w, pen = 0.5 * t * uSunAng + 0.004;
  sh *= 1.0 - (1.0 - smoothstep(R - pen, R + pen, dist)) * min(1.0, R * R / (pen * pen));
 }
 return sh;
}
float ringTau(float r, float lod) {
 float u = (r - uRing.x) / (uRing.y - uRing.x);
 if (u <= 0.0 || u >= 1.0) return 0.0;
 float a = textureLod(uRingTex, vec2(u, 0.5), lod).a;
 return a * a * uRing.z;
}
```

Saturnus (2263-2303); vP = posisi bola satuan, vL = vP x (rEq, rPole, rEq), uSunI 0,95
```glsl
float h3(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float noise3(vec3 x) {
 vec3 i = floor(x), f = fract(x), u = f * f * (3.0 - 2.0 * f);
 return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), u.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), u.x), u.y),
      mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), u.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), u.x), u.y), u.z);
}
void main() {
 vec3 p = normalize(vP);
 float lat = asin(clamp(p.y, -1.0, 1.0));
 float spin = uSpin * (1.0 + 0.04 * exp(-pow(lat / 0.3, 2.0)));
 float c = cos(spin), s = sin(spin);
 vec3 q = vec3(c * p.x + s * p.z, p.y, -s * p.x + c * p.z);
 float wob = (noise3(q * vec3(3.0, 16.0, 3.0)) - 0.5) * 0.012 + (noise3(q * vec3(11.0, 60.0, 11.0) + 7.0) - 0.5) * 0.004;
 float latP = lat + wob;
 vec3 col = texture2D(uBands, vec2(latP / PI + 0.5, 0.5)).rgb;
 col *= 0.95 + 0.08 * noise3(q * vec3(2.5, 140.0, 2.5)) + 0.04 * (noise3(q * vec3(22.0, 90.0, 22.0)) - 0.5);
 if (lat > 1.1) {
  float lon = atan(q.z, q.x), colat = PI * 0.5 - lat;
  float R6 = 0.2094 / cos(mod(lon, PI / 3.0) - PI / 6.0);
  float inside = 1.0 - smoothstep(R6 - 0.006, R6 + 0.006, colat);
  col = mix(col, vec3(0.30, 0.34, 0.38), inside * 0.55);
  col *= 1.0 - 0.25 * exp(-pow((colat - R6) / 0.008, 2.0));
  col *= 1.0 - 0.4 * exp(-pow(colat / 0.03, 2.0));
 }
 vec3 n = normalize(vP / uScale);
 vec3 V = normalize(uCamL - vL);
 float mu0 = dot(n, uSunL), mu = max(dot(n, V), 1e-3);
 float k = 0.9;
 float I = pow(max(mu0, 0.0), k) * pow(mu, k - 1.0) * smoothstep(-0.02, 0.06, mu0);
 if (vL.y * uSunL.y < 0.0) {
  float t = -vL.y / uSunL.y;
  vec3 hit = vL + t * uSunL;
  I *= exp(-ringTau(length(hit.xz), 2.0) / max(abs(uSunL.y), 0.02));
 }
 I *= moonShadow(vL);
 vec3 outc = col * I * uSunI + col * 0.012;
 outc += col * vec3(1.0, 0.95, 0.85) * 0.06 * pow(1.0 - mu, 4.0) * max(mu0, 0.0);
 gl_FragColor = vec4(outc, 1.0);
```

Cincin (2319-2339), campuran premultiplied
```glsl
void main() {
 float r = length(vL.xz);
 float u = (r - uRing.x) / (uRing.y - uRing.x);
 if (u <= 0.0 || u >= 1.0) discard;
 vec4 tx = texture2D(uRingTex, vec2(u, 0.5));
 float tau = tx.a * tx.a * uRing.z;
 if (tau < 1e-3) discard;
 vec3 V = normalize(uCamL - vL);
 float mu = max(abs(V.y), 0.02), mu0 = max(abs(uSunL.y), 0.02);
 float I;
 if (V.y * uSunL.y > 0.0) I = 2.0 * mu0 / (mu0 + mu) * (1.0 - exp(-tau * (1.0 / mu0 + 1.0 / mu)));
 else {
  float d = mu0 - mu;
  I = abs(d) < 1e-3 ? 2.0 * (tau / mu) * exp(-tau / mu) : 2.0 * mu0 / d * (exp(-tau / mu0) - exp(-tau / mu));
 }
 vec3 q0 = vL / uScale, dd = uSunL / uScale;
 float tc = -dot(q0, dd) / dot(dd, dd), sh = 1.0;
 if (tc > 0.0) sh = smoothstep(0.99, 1.01, length(q0 + tc * dd));
 float alpha = 1.0 - exp(-tau / mu);
 gl_FragColor = vec4(tx.rgb * I * sh * uSunI, alpha);
```

Tepi atmosfer (2360-2365; LIMB_COL = warna tepi di 2.3), silau Matahari (2376-2378)
```glsl
  vec3 n = normalize(vP / uScale);
  vec3 V = normalize(uCamL - vL);
  float rim = 1.0 - clamp(abs(dot(n, V)), 0.0, 1.0);
  float back = max(-dot(V, uSunL), 0.0);
  float g = pow(rim, 3.0) * pow(back, 24.0) * 1.6 * uSunI;
  gl_FragColor = vec4(LIMB_COL * g, 1.0);
uniform float uK; void main() { vec2 d = gl_PointCoord - 0.5; float r = length(d) * 2.0; if (r > 1.0) discard;
 float g = (exp(-r * 9.0) * 1.6 + exp(-r * 3.0) * 0.18) * uK;
 gl_FragColor = vec4(pow(max(vec3(1.0, 0.95, 0.85) * g, vec3(0.0)), vec3(2.2)), 1.0);
```

Jupiter (2210-2251); `JUP_MAP` = memakai peta NASA
```glsl
float dlon(float a, float b) { return atan(sin(a - b), cos(a - b)); }
void main() {
 vec3 p = normalize(vP);
 float lat = asin(clamp(p.y, -1.0, 1.0));
 float lq = lat / 0.32;
 #ifdef JUP_MAP
 float spin = -uSpin;
 #else
 float spin = uSpin * (1.0 + 0.0105 * exp(-lq * lq));
 #endif
 float c = cos(spin), s = sin(spin);
 vec3 q = vec3(c * p.x + s * p.z, p.y, -s * p.x + c * p.z);
 float lon = atan(q.z, q.x + 1e-6);
 #ifdef JUP_MAP
 float ua = -lon / (2.0 * PI), ub = fract(ua);
 vec3 col = texture2D(uJupMap, vec2(fwidth(ua) <= fwidth(ub) ? ua : ub, lat / PI + 0.5)).rgb;
 col *= 0.97 + 0.06 * noise3(q * vec3(60.0, 160.0, 60.0));
 #else
 float t1 = noise3(q * vec3(5.0, 14.0, 5.0)), t2 = noise3(q * vec3(16.0, 44.0, 16.0) + 9.0), t3 = noise3(q * vec3(40.0, 120.0, 40.0) + 3.0);
 float fq = (lat - 0.13) / 0.07;
 float latP = lat + (t1 - 0.5) * 0.045 + (t2 - 0.5) * 0.016 + (t3 - 0.5) * 0.006 + 0.018 * sin(lon * 11.0 + 6.0 * t1) * exp(-fq * fq);
 vec3 col = texture2D(uBands, vec2(latP / PI + 0.5, 0.5)).rgb;
 col *= 0.93 + 0.14 * noise3(q * vec3(3.0, 150.0, 3.0)) + 0.06 * (t2 - 0.5);
 vec2 g = vec2(dlon(lon, 2.2) * cos(lat), lat + 0.384) / vec2(0.112, 0.084);
 float gd = length(g), sw = noise3(vec3(g * 4.0, 2.0));
 vec3 grs = mix(vec3(0.60, 0.24, 0.15), vec3(0.72, 0.38, 0.26), sw) * (1.0 - 0.25 * smoothstep(0.0, 0.7, gd));
 col = mix(col, vec3(0.93, 0.86, 0.76), smoothstep(0.88, 1.0, gd) * (1.0 - smoothstep(1.0, 1.25, gd)) * 0.5);
 col = mix(col, grs, (1.0 - smoothstep(0.82, 1.0, gd)) * 0.92);
 for (int i = 0; i < 3; i++) {
  vec2 o = vec2(dlon(lon, 0.5 + float(i) * 2.1) * cos(lat), lat + 0.575 - 0.02 * float(i)) / vec2(0.035, 0.026);
  col = mix(col, vec3(0.95, 0.92, 0.86), (1.0 - smoothstep(0.7, 1.0, length(o))) * 0.85);
 }
 #endif
 col = mix(col, col * vec3(0.78, 0.84, 0.95), smoothstep(1.0, 1.45, abs(lat)));
 vec3 n = normalize(vP / uScale);
 vec3 V = normalize(uCamL - vL);
 float mu0 = dot(n, uSunL), mu = max(dot(n, V), 1e-3);
 float k = 0.85;
 float I = pow(max(mu0, 0.0), k) * pow(mu, k - 1.0) * smoothstep(-0.02, 0.06, mu0) * moonShadow(vL);
 vec3 outc = col * I * uSunI + col * 0.01;
 outc += col * vec3(1.0, 0.95, 0.85) * 0.06 * pow(1.0 - mu, 4.0) * max(mu0, 0.0);
 gl_FragColor = vec4(outc, 1.0);
```

Permukaan bulan (2404-2441); uPlW = arah ke planet, uPl = cahaya balik, uK = gerhana, uBr = k
```glsl
vec3 surfaceCol(vec3 p) {
 float f1 = noise3(p * 6.0), f2 = noise3(p * 18.0 + 3.0), f3 = noise3(p * 50.0 + 7.0), cr = f1 * 0.5 + f2 * 0.3 + f3 * 0.2;
 int t = int(uType + 0.5);
 vec3 c;
 if (t == 0) c = vec3(0.42, 0.38, 0.34) * (0.7 + 0.6 * cr);
 else if (t == 1) {
  float li = smoothstep(0.62, 0.8, noise3(p * vec3(9.0, 3.0, 9.0) + 11.0));
  c = vec3(0.86, 0.86, 0.84) * (0.88 + 0.2 * f2) * mix(vec3(1.0), vec3(0.72, 0.55, 0.42), li * 0.7);
 } else if (t == 2) {
  float tp = smoothstep(0.45, 0.58, noise3(p * 3.5 + 5.0));
  c = mix(vec3(0.32, 0.29, 0.27), vec3(0.62, 0.6, 0.57), tp) * (0.8 + 0.35 * f2);
 } else if (t == 3) {
  vec3 sc = mix(vec3(0.78, 0.68, 0.22), vec3(0.88, 0.82, 0.62), noise3(p * 5.0 + 1.0));
  c = mix(sc, vec3(0.12, 0.1, 0.08), smoothstep(0.7, 0.78, f2) * 0.8);
  c = mix(c, vec3(0.75, 0.35, 0.12), smoothstep(0.72, 0.8, noise3(p * 9.0 + 4.0)) * 0.5);
 } else if (t == 4) {
  c = vec3(0.93, 0.95, 0.98) * (0.9 + 0.1 * f2);
  float sp = 1.0 - smoothstep(-0.95, -0.8, p.y);
  c = mix(c, vec3(0.55, 0.7, 0.85), sp * (0.5 + 0.5 * sin(p.x * 60.0 + f1 * 6.0)) * 0.6);
 } else if (t == 5) c = vec3(0.62, 0.38, 0.14) * (0.9 + 0.12 * f1);
 else if (t == 7) {
  float pit = smoothstep(0.5, 0.75, noise3(p * 7.0 + 21.0));
  c = vec3(0.46, 0.38, 0.33) * (0.75 + 0.4 * cr) * (1.0 - 0.35 * pit);
 } else if (t == 8) c = vec3(0.5, 0.26, 0.16) * (0.7 + 0.5 * cr);
 else {
  float lead = smoothstep(-0.15, 0.15, p.z);
  c = vec3(0.7, 0.66, 0.6) * mix(1.0, 0.12, lead) * (0.85 + 0.3 * cr);
 }
 return c;
}
void main() {
 vec3 n = normalize(vN), V = normalize(-vW), p = normalize(vP);
 vec3 alb = surfaceCol(p) * uBr;
 float mu0 = dot(n, uSunW), mu = max(dot(n, V), 1e-3);
 float lit = smoothstep(-0.03, 0.12, mu0) * uK;
 vec3 col = alb * (max(mu0, 0.0) * 0.95 * lit + max(dot(n, uPlW), 0.0) * uPl);
 if (uType > 4.5 && uType < 5.5) col += vec3(0.9, 0.5, 0.2) * pow(1.0 - mu, 3.0) * (0.15 + 0.85 * max(mu0, 0.0)) * 0.12 * uK;
 gl_FragColor = vec4(col, 1.0);
```
