# Inventaris Gargantua untuk port Godot 4

Sumber: `experiences/gargantua/index.html` (disingkat `G:`), `shared/camera.js` (`CAM:`), `shared/armada.js` (`ARM:`), `shared/petrel.js` (`PET:`), `shared/gamepad.js` (`PAD:`), `shared/music.js` (`MUS:`), `shared/post.js` (`POST:`). Angka di kolom baris = baris sumber. Dibaca 22 Desember 2026.

Satuan di seluruh berkas: G = c = 1, jari-jari Schwarzschild rs = 1, M = 0,5, massa 1e8 Matahari. 1 rs/c = 985,27 s, 1 rs = 2,954e8 km = 2,954e11 m. Sumbu: kanan +x, atas +y, depan -z, tangan kanan (sama dengan Godot). Piringan di bidang y = 0, berputar dari +x ke +z (momentum sudut menunjuk -y).

Kolom "Untuk game": Gargantua digarap sesudah stasiun, jadi umumnya "nanti". "Sekarang" hanya untuk modul bersama yang juga dipakai stasiun.

## 0. Hal yang mudah salah saat port

1. **Presisi 64 bit wajib untuk fisika misi.** `Vector3` Godot standar 32 bit. Sudah diuji dengan menjalankan kode sumber: skenario `whirl` dengan keadaan dibulatkan ke float32 tiap langkah berakhir "hancur di piringan" di 3,37 rs, padahal versi 64 bit berputar 3,57 kali lalu sampai singularitas. Simpan x, xd, tau, T sebagai `float` GDScript terpisah atau `PackedFloat64Array`, bukan `Vector3`. Tesseract memakai delta sampai 1e-12, lebih peka lagi.
2. **"Lubang hitam berputar" hanya judul.** Bawaan `spin = 0`: sinar dan orbit Schwarzschild murni. Penggeser Spin hanya menambah suku gravitomagnetik perkiraan pada cahaya (bukan Kerr) dan tidak memengaruhi gerak wahana.
3. **Mode sinematik menyala bawaan**, jadi Doppler dan beaming tidak terlihat walau centangnya nyala; piringan simetris kuning-jingga.
4. **Dua dunia berbeda skala.** Ray tracer memakai rs dan titik mata = pusat wahana; wahana digambar dalam meter dengan titik 0 di wahana. Jangan gabungkan ke satu adegan. Di Godot: lubang hitam sebagai langit (shader langit atau layar penuh resolusi rendah), wahana sebagai objek 3D biasa.
5. **Tone map sendiri:** ACES Narkowicz lalu pangkat 1/2,2. ACES bawaan Godot berbeda kurvanya, jadi matikan dan tulis sendiri supaya warna sama.
6. **Misi menghentikan tombol lama:** W S A D R F Shift ditangkap misi (G:3860). Akibatnya F tidak pernah membuka kamera rangefinder selama misi, juga saat jeda, walau teks bantuan bilang bisa. Perbaiki di Godot dengan tombol lain.
7. **KS-07 dan PR-11 punya kokpit lebih miskin daripada GX-01:** hanya 3 layar, tanpa HUD kanopi, panel kaca, label tombol, indikator, tongkat dan tuas bergerak, dan stensil. Semua fitur K3, K4, K6 hanya hidup di GX-01.
8. **72 verteks karet GX-01 (indeks 20.952 sampai 21.023, sarung di pangkal tongkat dan tuas) tidak pernah tergambar** di web karena jatuh di antara `nStatic` dan `parts.stick.start`. Di Blender gambar saja.
9. **Gamepad tidak ada di Gargantua.** `shared/gamepad.js` hanya dimuat Copper Station; Gargantua cuma papan ketik, mouse, sentuh, dan pengendali VR.

## 1. Tabel fitur

### 1a. Lubang hitam, piringan, langit

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game: sekarang / nanti / tidak | Alasan singkat |
| --- | --- | --- | --- | --- |
| Pembelokan cahaya | a = -1,5 h² p / r⁵, h = p x v tetap; Verlet; langkah stepK r (0,4..1), maks 2,5; lihat 2.1 | `accel`, `traceRay` G:263-274, 546-651 | nanti | Inti tampilan |
| Bayangan dan cincin foton | b kritis 3√3/2 = 2,5981 rs; r foton 1,5; sinar habis di r < 1 | `traceRay` G:631 | nanti | Muncul sendiri dari 2.1 |
| Citra ganda piringan (busur atas dan bawah) | tiap potongan y = 0 di rIn..rOut digabung depan ke belakang sampai trans < 0,01 | `traceRay` G:581, 600-627 | nanti | Ciri khas Gargantua |
| Penghalusan tepi bayangan | piksel dengan \|b - 2,5980762\| < maks(3 lebar piksel, 0,03) + 1,2 spin dijejak ulang 2 atau 4 kali | `main` G:653-671 | nanti | Tepi bergerigi pernah dikeluhkan pemilik |
| Piringan akresi | rIn 3 (1,6-6), rOut 12 (6-20), opasitas 0,9, terang 1 (0-3), turbulensi 0,75 (0-1), tebal nol | `shadeDisk` G:358-429, `CONFIG.disk` G:143 | nanti | Inti tampilan |
| Suhu piringan | Tn = x^-0,75 (1 - 0,85/√x)^0,25 / 0,62233, x = r/rIn; 7.500 K di rIn | G:362-363, 2611-2616 | nanti | Dipakai warna, terang, dan MFD |
| Palet sinematik | `filmRamp`: (0,42 0,11 0,02), (1 0,46 0,12), (1 0,78 0,52), (1 0,95 0,88) | G:252-257, 416-421 | nanti | Tampilan bawaan |
| Mode fisik (Doppler, beaming) | T teramati = g D 7.500 Tn; terang x 0,7 (gD)⁴; v = √(M/(r-1)) | G:405-427, `blackbody` G:243 | nanti | Pilihan di panel, murah |
| Pergeseran merah gravitasi | g = √(1-1/r) / √(1-1/rc); mode sinematik terang x g² | G:399-403 | nanti | Satu baris |
| Tekstur piringan berputar | ω = √(M/r³); dua fase berselang periode 30, dicampur segitiga | `diskPattern`, `diskDensity` G:277-297 | nanti | Tanpa ini pola tergulung |
| Lengan spiral dan titik panas | lengan cos(2(φ-ωp t) - 4 ln x) x 0,22; sel 24 x 0,12 ln r, 38% terisi, umur 1,5 orbit | G:369-394 (mati di kualitas Rendah) | nanti | Kehidupan piringan |
| Kecepatan putar piringan | waktu simulasi = dt x 3 x speed (0-4); saat misi = waktu wajar wahana | `tickWorld` G:4093-4107 | nanti | Harus sinkron dengan gas |
| Putaran lubang hitam (perkiraan) | a += 1,5 v x B, B dipol J = (0, -spin M², 0), pudar r 1..2; penggeser 0-1 | G:267-272, 3935 | nanti | Opsional, beri label perkiraan |
| Bintang tiga lapis | skala 55/130/300, kerapatan 0,10/0,08/0,05, terang 0,45/0,30/0,22; warna 3.200-12.200 K | `starLayer`, `sky` G:459-497 | nanti | Langit ikut terlensa |
| Bintang diperkuat lensa | μ = Ω sebelum / sesudah, dijepit 0,05..30; fluks 0,24 h^-0,667 maks 24 | G:472-487, 635-639 | nanti | Kilau dekat cincin Einstein |
| Pita galaksi | normal (0,35 1 -0,45), exp(-14 b²), debu fbm | `sky` G:499-504 | nanti | Latar |
| Terang bintang | pengali 0-3, bawaan 1 | G:3948 | nanti | Setelan |
| Planet Millar mengorbit | bola dipotong tali busur sinar; orbit 13 rs miring 6° atau 4 rs miring 0°; radius tampil 0,06 rs (0,02-0,3); fase awal 2,25 | `shadePlanet` G:434-457, `millarState` G:1608-1615 | nanti | Menyambung ke tahap Millar |
| Jam Millar | dt/dτ = 1/√(1-1,5/r): 1,063 (13 rs), 1,265 (4 rs); periode 114,0 jam dan 19,5 jam; di layar 139 s dan 23,7 s per putaran | G:1613, 3071-3076 | nanti | Kait cerita dilatasi waktu; film 61.362x butuh Kerr |
| Suasana Kelam (N) | debu volume \|y\| < 0,12 r, palet `moodRamp`, langit lebih gelap; bawaan Klasik | G:299-356, 1597-1606 | nanti | Pilihan pemilik |
| Peta kerapatan debu | tekstur kutub 1024 x 512 half float, dipanggang tiap 0,1 satuan waktu | `DUSTMAP_FS` G:973-1019, `dustBake` G:4163 | nanti | Murah, wajib untuk Kelam |
| Kepekatan debu | 0,2-1,5, bawaan 0,6 | `DUSTK` G:1601 | nanti | Setelan |

### 1b. Kamera bebas (di luar misi)

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game: sekarang / nanti / tidak | Alasan singkat |
| --- | --- | --- | --- | --- |
| Seret untuk mengitari | yaw -= 0,005 dx rad; pitch += 0,25 dy derajat, ±89 | G:3749-3751 | nanti | Mode pandang lubang hitam |
| Roda / cubit zoom | jarak x exp(0,001 Δ), 6-60 rs, awal 22 | G:3766-3773, 146 | nanti | Sama |
| Empat sudut pandang (1-4) | film 22/5°/55°, samping 20/0,6°/50°, atas 26/78°/55°, dekat 8/3°/60° dengan yaw +0,7 dan 14 s; lainnya 2,2 s, easing kubik | `CAM_PRESETS`, `setPreset` G:1617-1630, 4099-4104 | nanti | Bagus untuk sinematik |
| Sudut pandang lensa | 25-100°, bawaan 55 vertikal | G:3913 | nanti | Setelan |
| Putar otomatis | 0,035 rad/s, berhenti saat diseret | G:4105 | nanti | Layar judul |
| Atur ulang (R) | jarak 22, yaw 0,35, pitch 5, fov 55 | G:1629 | nanti | Kecil |
| Jeda (Space) | membekukan simulasi, butiran ikut diam | G:3878, 4095, 4274 | sekarang | Jeda dipakai seluruh game |

### 1c. Efek layar dan kualitas

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game: sekarang / nanti / tidak | Alasan singkat |
| --- | --- | --- | --- | --- |
| Bloom 4 tingkat | ambang 1 lutut lembut; bobot 0,30/0,30/0,22/0,18; kuat 0,9 (0-3) | G:673-704, 4227-4245 | nanti | Glow Godot dekat, bobot perlu disamakan |
| Garis anamorfik | 13 tap exp(-0,45\|i\|), langkah 1, 4, 14; kuat 0,25 | `STREAK_FS` G:706-718, 4247-4256 | nanti | Rasa film |
| Tone map ACES | Narkowicz 2,51/0,03/2,43/0,59/0,14, gamma 2,2 | `COMPOSITE_FS` G:743-763 | nanti | Harus sama agar warna sama |
| Eksposur | 0,2-3, bawaan 1 | G:3944 | nanti | Setelan |
| Vinyet dan butiran | vinyet 0,4 smoothstep(0,35 1,15); butiran 0,35 x 0,05 (0,4+0,6(1-c)) | G:756-761 | nanti | Rasa film |
| White balance | 6.500 K netral, rumus Helland | `wb` POST:14-33 | sekarang | Dipakai semua experience |
| Eksposur otomatis misi | rata-rata 43 dari 144 sampel paling terang; sasaran 0,7/L dijepit 0,12-1; laju 3/s; ukur tiap 0,2 s | `autoExposure` G:1697-1731, `LUM_FS` G:882 | nanti | Tanpa ini susur piringan putih total |
| Efek layar (P) | Tinggi 1/1/1/1, Sedang bloom 0,5 tanpa garis dan butiran, Mati 0 | `POST_MODES` G:3777 | sekarang | Setelan umum |
| Preset kualitas (Q) | langkah 120/200/320/500, stepK 0,085/0,060/0,040/0,025, skala 0,6/0,8/1/1 | `CONFIG.presets` G:130-138 | sekarang | Setelan umum; nilai khusus Gargantua nanti |
| Resolusi adaptif | < 30 FPS 2 s turun 0,1 (min 0,4); > 55 FPS 2 s naik 0,1 | `updateStats` G:4071-4090 | nanti | Penting di GTX 1060 |
| Bacaan FPS, resolusi, langkah, jarak, buffer | tiap 0,5 s | G:4019-4022, 4084-4088 | nanti | Panel pengembang |

### 1d. Wahana dan kokpit

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game: sekarang / nanti / tidak | Alasan singkat |
| --- | --- | --- | --- | --- |
| Pilihan wahana | KS-07 Kestrel, PR-11 Petrel, GX-01 Ambang; ganti = muat ulang di web | `FLEET` ARM:11-29, G:109-112, 3907 | sekarang | Hanggar stasiun memakai data yang sama |
| GX-01 Ambang | 27,5 x 9,9 x 7,5 m, dua awak, panggilan AMBANG; 21.216 verteks; bbox x ±5,45, y -2,4..3,7, z -17,2..13,25 | `assets/gx01.data.js`, ARM:61-102 | nanti | Wahana bawaan Gargantua, tingkatkan di Blender |
| KS-07 Kestrel di Gargantua | 10,8 x 10,1 x 4 m, satu kursi, tanpa kaki | `shared/wahana/ks07.data.js`, ARM:44-48 | nanti | Pakai KS-07S v2 yang sudah dibuat |
| PR-11 Petrel | 19 x 13,8 x 9,3 m, dua awak, badan delta, dua pod, 4 kipas, 4 nosel | `buildPetrel` PET:18-200 | nanti | Rincian bentuk di 2.10 |
| Cahaya piringan ke wahana | titik piringan terdekat, r dijepit 4,2-8,4; warna (1 0,62 0,32) x 2,2 k, k = jepit(9/jarak, 0,35 1,6); ambien (0,03 0,026 0,024) | `diskLight` G:2533-2539, 2910 | nanti | Satu DirectionalLight per frame |
| Detail panel lambung | alur 11 mm, paku 5 mm tiap 75 mm, 28% polos, 70% persegi, 20% miring, 10% segi enam | `ksPanel` kestrel.js:587-683, G:870-875 | nanti | Ganti dengan tekstur Blender |
| Stensil nama | 2,4 x 0,6 m di (±4,83 0,55 -3,6) | G:1767-1784 | nanti | Hanya GX-01 |
| Kamera luar (V) | mata (0 0,19 d d), d 40 m (15-400), bidik (0 0 -6), pandang 55° | `chaseEye` G:2463-2468, 2503-2508 | nanti | Tampilan utama misi |
| Seret mengitari wahana, klik ganda kembali | 0,005 rad/px, elevasi ±1,45 | G:3738-3741, 3759 | nanti | Sama |
| Kamera kokpit | mata (0 1 -13), FOV 75 (50-95, roda); di luar misi pakai FOV kamera | G:2494-2502, 3769 | nanti | Tampilan utama misi |
| Menoleh | yaw ±140°, atas 80°, bawah 60°; pegas kritis k 14; leher 0,12 bawah 0,10 belakang; 0,0025 rad/px | `CKP`, `ckpStep`, `ckpHead` G:1655-1681, 3707-3713 | nanti | Rasa kokpit |
| Kunci kursor | klik mengunci, klik atau Esc melepas, klik ganda menghadap depan | G:3699-3727, 3857-3859 | nanti | Di game kursor bisa selalu terkunci |
| Cahaya lewat kanopi | silinder elips 1,45 x 1,5 pusat y 0,6, palang rangka, pelindung silau | `gxCanopy` G:794-815 | nanti | Bayangan asli Godot bisa menggantikan |
| Bahan interior | 2 panel, 4 logam sikat, 5 karet, 6 kain, 7 plastik | G:840-865 | nanti | Jadi bahan PBR Blender |
| Lampu kabin | emisi 1,4 saat misi, 0,6 di luar misi, 0,3 kamera luar | G:831, 2914 | nanti | Suasana |
| Pendar layar ke kabin | 5 lampu bidang warna (0,12 0,26 0,36), dibagi (d² + 0,03) | G:857-865, 2912-2923 | nanti | Pakai OmniLight kecil |
| Tongkat dan tuas bergerak | tongkat ±0,22 rad; tuas maju 0,25 (Shift 0,5), mundur -0,15; laju 10/s | `ckpParts` G:2882-2888, 2927-2938 | nanti | Umpan balik kendali |
| Delapan lampu indikator | AP, CTR, LVL, TRK, FREE, FLR (1,5 s), CANOPY (> 30% redup, > 60% kedip), HORIZON | `ckpInd` G:2890-2899 | nanti | Umpan balik |
| Label tombol | AP CTR LVL TRK FREE FLR, COMMS RELAY, NAV FUNNEL, CANOPY, HORIZON | G:2571-2581 | nanti | Hanya GX-01 |
| MFD 1a TRAJECTORY | r skala log 30..0,005 terhadap waktu, garis 22, 10, ISCO 3, 1,5, horizon, 0,1 | `drawMFD` G:2663-2675 | nanti | SubViewport per layar |
| MFD 1b GRAVITY WELL | peta corong; saat membidik peta orbit | G:2676-2679 | nanti | Sama |
| MFD 2 FLIGHT DATA | r, km, status horizon, waktu wajar, prakiraan, pasang surut, percepatan waktu, skema wahana dengan warna kanopi | G:2680-2695, `mfdSchem` G:2624 | nanti | Data utama |
| MFD 3a MANEUVER | autopilot, sikap, bola sikap, dorongan tiga sumbu, delta-v | G:2696-2715 | nanti | Sama |
| MFD 3b ENVIRONMENT | langit depan / belakang, laju, dr/dτ, pasang surut, gas, tinggi, suhu piringan | G:2716-2726 | nanti | Sama |
| MFD 4 RELAY LINK | jendela relai lengkap | G:2727-2728 | nanti | Hanya GX-01 |
| MFD 5 SYSTEMS | kanopi, delta-v, tumbukan, autopilot, suar, tautan, suara, waktu | G:2729-2741 | nanti | Hanya GX-01 |
| Klik layar ganti halaman | sinar mata ke bidang layar; laju gambar 250/125/125/250/500 ms | `ckpPick` G:2785-2799 | nanti | Interaksi kokpit |
| Panel kaca MISSION dan SYSTEMS | dua bidang 0,4 x 0,24 m aditif, 4 langkah misi, 2 Hz | `drawPanels` G:2751-2768 | nanti | Daftar tujuan misi |
| HUD kanopi | tangga pitch tiap 10°, lingkaran pusat (dengan aberasi), vektor gerak, pita arah tiap 5°, r, v, waktu, dv, sikap | `drawCkHud` G:2805-2876 | nanti | Simbol di tak hingga |
| Bola sikap angguk / guling | pitch = asin(f.r̂), roll = atan2(kanan.r̂, atas.r̂) | `noseAtt` G:2618-2622 | nanti | Data MFD |

### 1e. Misi jatuh

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game: sekarang / nanti / tidak | Alasan singkat |
| --- | --- | --- | --- | --- |
| Mulai / akhiri misi | panel Misi, Esc mengakhiri langsung tanpa tanya | `startMission`, `stopMission` G:1902-1946 | nanti | Tambah konfirmasi di game |
| Geodesik jatuh | x'' = -M x/r³ (1 + 3L²/r²), RK4 langkah adaptif | `misAcc`, `rk4`, `misH` G:1837-1849 | nanti | Persis Schwarzschild |
| Skenario Susur piringan, melawan arus (bawaan) | 16 rs, h 0,05 r, turun 0,1, dv 0,3; gas 0,46-0,78 c dari depan | `SCEN.skim` G:1806 | nanti | Jalur utama, paling cocok jadi ekspedisi |
| Skenario Susur piringan, searah arus | sama, arah +1; gas sekitar 0,11 c | `SCEN.skimPro` G:1808 | nanti | Versi tenang |
| Skenario Lurus lewat kutub | E 1, L 0, dari (0 22 0) | `SCEN.polar` G:1810 | nanti | Paling sederhana, mulai port dari sini |
| Skenario Dilepas diam di 22 rs | E √(1-1/22) | `SCEN.drip` G:1812 | nanti | Mudah |
| Skenario Datang cepat | E 1,3, sudah 0,86 c | `SCEN.fast` G:1814 | nanti | Mudah |
| Skenario Miring lewat celah dalam | L 1,6, inklinasi 35°, ψ0 57,5° | `SCEN.slant` G:1816 | nanti | Menembus bidang di 1,99 rs |
| Skenario Berputar di 2 rs | L 2(1-2e-6), 70°, 30°, dv 0,02 | `SCEN.whirl` G:1818 | nanti | Butuh 64 bit |
| Skenario Nyaris lolos | L 2,05, 60°, 28°, dv 0,04; terdekat 2,56 rs | `SCEN.near` G:1820 | nanti | Pemain harus mengerem |
| Skenario Orbit tak stabil 2,4 rs | L = √(M r²/(r-1,5)), dr/dτ -2e-4, 90° | `SCEN.unstable` G:1822 | nanti | Tantangan bertahan |
| Skenario Bidik tesseract (fiksi) | lihat 1g | `SCEN.tesseract` G:1824 | nanti | Kait cerita |
| Dorongan W S A D R F | 0,0008 c/s, Shift 0,004 c/s; penjumlahan kecepatan relativistik; E dijaga ≥ 0,01 | `misThrust` G:1861-1872, 2424-2429 | nanti | Kendali terbatas |
| Anggaran delta-v | 0 sampai 0,3 c per skenario | G:2424, 2592 | nanti | Bahan bakar |
| Sikap (X) | pusat, mendatar, lintasan, bebas | `misLockAtt` G:1883-1899, 3864 | nanti | Kendali hidung |
| Arahkan hidung | seret kanan atau Ctrl, 0,003 rad/px; sikap lain pindah ke bebas | `noseDrag` G:3684-3697 | nanti | Sama |
| Percepatan waktu (Z) | detik wahana per detik nyata = 985,27 √2 r^1,5/10 x k, dijepit 1..2e5; k 1, 4, 16, 0,25 | `misWarp` G:1992-1995, 1827 | nanti | Mengatur durasi misi 34-114 s |
| Autopilot susur (O) | v sasaran orbit melingkar + turun; R/F tinggi 0,015-0,3 r, W/S turun 0-0,25; lepas di 3 rs | `apVel`, `misAutopilot`, `toggleAP` G:2027-2058, 2419-2423 | nanti | Inti skenario utama |
| Gas piringan relatif | gas orbit melingkar, di dalam rIn menukik; tebal skala 0,025 r | `gasAt`, `gasRel`, `misGas` G:2073-2109 | nanti | Menggerakkan partikel, suara, tumbukan |
| Garis bara | 400/900/1.600/2.500 pita di kotak 300 m, laju 80 + 700 v m/s | `PART_VS` G:895-943, `drawParts` G:2961 | nanti | GPUParticles atau MultiMesh |
| Awan debu melesat | derau terowongan memancar dari arah gas | `DUST_FS` G:1021-1038, `drawDust` G:3007 | nanti | Rasa kecepatan |
| Tumbukan debu di kaca | laju 30 dens (v/0,4)² per detik; kerusakan 0,05 (v/0,5)²% | `spawnImpact` G:2398-2409, 2447-2450 | nanti | Bahaya utama |
| Kilat dan retak kaca menetap | ukuran 12-60 mm, maks 96 retak, umur kilat 0,04 s, pijar 1,2 dan 4 s | `IMP_FS` G:950-967, `drawImps` G:2988 | nanti | Decal di kanopi |
| Guncangan kamera | 0,0035 dens + 0,006 hentakan rad; 37, 61, 43, 71 rad/s; redup 6/s | G:2509-2516, 2451 | nanti | Beri opsi mati |
| Prakiraan akhir | integrasi tanpa dorongan sampai 400 titik, 3.000 rs/c, tiap 0,4 s | `misPredict` G:2015-2026, `predText` G:2601 | nanti | Info keputusan |
| Lewat horizon peristiwa | saat r melewati 1, waktu diinterpolasi; toast, tanpa suara | G:2005, 2433-2437 | nanti | Momen utama |
| Langit di dalam horizon | gamma, beta > 1 tetap sah; langit belakang x 0,5 tepat di horizon | `rainOf` G:1851, `obsVel` G:526-542 | nanti | Menuntut langkah x 1,6 |
| Pasang surut 2 m | 2 c² h/(r³ rs²)/9,81 g dengan h 2 m; 1 g di r 0,006 | G:2592 | nanti | Angka HUD |
| Langit depan / belakang | faktor frekuensi `skyShift` | G:1874-1878 | nanti | Angka HUD |
| Akhir: singularitas | r < 0,006 | G:2010 | nanti | Akhir normal |
| Akhir: hancur di piringan | menembus y = 0 di rIn..rOut | G:2006-2009 | nanti | Gagal |
| Akhir: lolos | r > 70 dan menjauh | G:2011 | nanti | Selamat |
| Akhir: kaca pecah | kerusakan 100% | G:2452 | nanti | Gagal |
| Akhir: tesseract | galat gerbang ≤ 5° | G:2371 | nanti | Rahasia |
| Kartu ringkasan | skenario, bidikan, waktu, relai, pulsa, tumbukan, laju, delta-v; bisa diseret, ditutup, dibuka; Enter terbang lagi; jendela relai tetap hidup | `endMission` G:1949-1986, 3837-3851, 3497 | nanti | Layar hasil |
| Kotak info kiri | wahana, r, status, waktu, prakiraan, laju, langit, pasang surut, delta-v, waktu, piringan, autopilot, kaca, relai, suar; 10 Hz | `drawDash` G:3045-3104 | nanti | HUD misi |
| Baris petunjuk bawah | berganti menurut tampilan, autopilot, bidikan | G:3121-3130 | nanti | HUD misi |

### 1f. Relai, sinyal, peta

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game: sekarang / nanti / tidak | Alasan singkat |
| --- | --- | --- | --- | --- |
| Relai di 22 rs | jam relai = T k, k = √(1-1,5/22) = 0,965307 | `REL` G:2121 | nanti | Saksi dilatasi waktu |
| Jam wahana terlihat relai | balikan waktu tiba dari log; laju 1/(k dTtiba/dτ); membeku di horizon | `relSeen`, `relArrive` G:2122-2148 | nanti | Inti dilatasi waktu |
| Pesan relai ke wahana | TRe = T + Hin(r) - Hin(22); bip tiap 1,6 s nada 880 x laju | `relMsg` G:2149-2153, 3619 | nanti | Tetap masuk di dalam horizon |
| Pulsa | satu per detik waktu wajar: terkirim, tiba, di jalan, tak akan tiba | `relView` G:2154-2158 | nanti | Angka HUD |
| Suar (E) | cahaya radial keluar, maks 4; di dalam horizon jatuh ke 0 | `fireFlare`, `flareAt` G:2160-2179 | nanti | Interaksi bagus |
| Jendela relai (M) | titik cahaya terang f², warna `REL_COL`, empat baris status | `drawRelay` G:3414-3441, 3403-3408 | nanti | HUD misi |
| Diagram ruang-waktu | tv = T + Hin(r) - r; sinar keluar tv = r + 2 ln\|r-1\| + C; 18 kerucut cahaya | `drawDiagram` G:3503-3552 | nanti | Pendidikan, bisa di MFD |
| Pandangan relai (V ketiga) | kamera di bola 22 rs; azimut wahana + 120°, elevasi 20°; seret memutar, roda FOV 25-100 | `relViewInit`, `relPlace` G:2196-2209, 2479-2485 | nanti | Kamera ketiga misi |
| Citra lensa wahana | bisection 42 langkah atas `rayPhi`; tertutup piringan dicek | `imageDir`, `relImage` G:2211-2296 | nanti | Hitung di utas lain |
| Jejak ungu, penanda "sekarang", kilat suar, panah tepi | 4 citra per frame, sisip bila lompat > 0,8° | `relUpdate`, `drawRelayView` G:2267-2288, 3149-3227 | nanti | HUD relai |
| Peta corong | z = 2√r, jarak √(r(r+1)) + asinh √r; elevasi 28-45° | `drawFunnel` G:3277-3385 | nanti | Bisa jadi mesh 3D |
| Tombol ciutkan kotak (info, relai, corong) | diingat antarsesi | `BOX`, `boxBtn` G:3024-3041 | nanti | Kenyamanan |

### 1g. Tesseract (fiksi)

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game: sekarang / nanti / tidak | Alasan singkat |
| --- | --- | --- | --- | --- |
| Membidik dengan waktu beku | d = asin(2(1-δ)√21/22), kritis 24,62°; W/S δ x e^(∓0,3 t), Shift 2,5; A/D ψ 15°/s, Shift 60 | `tesAim`, `tesD` G:2311, 2346-2355 | nanti | Teka-teki |
| Lintasan acuan terkunci (Enter) | RK4 disimpan, Hermite kubik antar langkah | `tesRef`, `tesFollow` G:2317-2334, 2363-2382 | nanti | Hasil harus sama dengan prakiraan |
| Gerbang | r 0,6 arah ψG 25°, φG 200°, toleransi 5° | `TES` G:2304-2310 | nanti | Solusi di 2.7 |
| Peta orbit logaritmik | ln(1+r)/ln 25, lingkaran 1, 1,5, 2, 3, 22 | `drawTesMap` G:3239-3276 | nanti | HUD bidik |
| Penanda gerbang di layar | proyeksi lurus tanpa lensa | `drawGateMark` G:3387 | nanti | HUD bidik |
| Adegan hiperkubus | 16 titik, 32 rusuk, putar xw 0,31, yw 0,23, zw 0,17 rad/s; kisi 26 redup; kartu muncul 10 s | `drawTess` G:3442-3494 | nanti | Bangun ulang sebagai adegan 3D |

### 1h. Suara dan musik

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game: sekarang / nanti / tidak | Alasan singkat |
| --- | --- | --- | --- | --- |
| Suara nyala / mati (U) | master 0,7 + kompresor | `setSound` G:3603 | sekarang | Setelan umum |
| Dengung kabin | sinus 55 (0,5) + 110 Hz (0,25) + derau < 220 Hz (0,35), kuat 0,05 | G:3589-3591 | nanti | Kokpit |
| Desis pendorong | derau pita 1.400 Hz Q 0,7, kuat 0,09 x (0,5 atau 1; autopilot 0,12) | G:3593 | nanti | Umpan balik |
| Mesin utama | gergaji 41 Hz + derau < 160 Hz, kuat 0,35 | G:3594 | nanti | Shift |
| Gemuruh piringan | derau < 180 + 2.200 (v/0,8) Hz, kuat 0,32 x min(1; 1,3 dens) x (0,25 + v/0,5) | G:3596, 3572 | nanti | Rasa bahaya |
| Nada pasang surut | sinus 38 + 260(1-r)² Hz di dalam horizon, kuat 0,12 | G:3598, 3574 | nanti | Ketegangan akhir |
| Akor tesseract | 110 165 220 275 330 Hz, goyang 0,4%, kuat 0,25 | G:3600, 3616-3617 | nanti | Adegan fiksi |
| Bip relai | 0,18 s, jepit 60-4.000 Hz | G:3619 | nanti | Dilatasi waktu lewat telinga |
| Ketukan tumbukan | derau > 2.500-4.500 Hz 50-90 ms; kaca > 60% tambah denting | `sfxImpact` G:3635 | nanti | Umpan balik |
| Suar | derau pita 400 ke 3.000 Hz 0,9 s + nada 300 ke 900 | `sfxFlare` G:3636 | nanti | Umpan balik |
| Kaca pecah | derau 1.800 ke 600 Hz 1,4 s + 6 denting tiap 70 ms | `sfxShatter` G:3637 | nanti | Akhir gagal |
| Lagu tema | tema1 dan tema2 acak tanpa mengulang yang baru selesai, volume 0,6 | `SONGKIT` MUS:5-49, G:3643 | sekarang | Karya pemilik, dipakai stasiun juga |
| Putar / jeda musik (J) dan volume | diingat antarsesi | `setMusic`, `setMusicVol` G:3665-3675 | sekarang | Setelan umum |
| File musik sendiri | menggantikan tema sampai muat ulang | `loadMusicFile` G:3654 | nanti | Opsional di Steam |

### 1i. Antarmuka

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game: sekarang / nanti / tidak | Alasan singkat |
| --- | --- | --- | --- | --- |
| Layar muat berbilah | 3% mulai, 10-90% kompilasi, 92% adegan | `gBoot` G:1417-1422, 1686-1696 | sekarang | Pramuat shader penting di Godot |
| Kartu mulai | bahasa, empat kualitas, Mulai; adegan berjalan di belakang | G:87-102, 4405-4430 | sekarang | Pola menu bersama |
| Bahasa Indonesia / Inggris | kunci teks Inggris, kamus `ID`; nama wahana diganti di teks | G:1046-1054, 1358 | sekarang | Pakai berkas terjemahan Godot |
| Panel kontrol 7 tab | Misi, Kamera, Piringan, Fisika, Grafik, Suara, Lainnya | `UI`, `buildUI` G:3900-4059 | nanti | Pecah: setelan umum dan laboratorium |
| Bantuan bertab (?) | Dasar, Misi, Grafik dan suara, Kamera dan foto, VR | G:1370-1396 | nanti | Isi khusus Gargantua |
| Pesan singkat | 1-9 detik di tengah | `toast` G:3780 | sekarang | Komponen bersama |
| Sembunyikan UI (H) | menyembunyikan semua kotak | G:3879 | sekarang | Bersama |
| Petunjuk awal 8 detik | "seret: putar, roda: zoom ..." | G:75, 4424 | nanti | Khusus |
| Kembali ke menu utama | tautan dan tombol | G:4439, 1399 | sekarang | Alur game |
| Layar penuh | tombol panel | G:3832 | sekarang | Setelan umum |
| Tangkap layar | PNG sekali tekan | G:3917, 4146 | nanti | Steam sudah punya |
| Mode foto bebas | UI hilang, Enter simpan, F atau Esc keluar | `togglePhoto` G:3786-3795 | nanti | Digabung kamera |
| Kotak kesalahan | teks kesalahan shader | G:1414, 4437 | tidak | Khusus browser |
| Tata letak ponsel | satu jendela Relai / Corong / Sembunyikan | `MOBV` G:3042-3044, 3105-3119 | tidak | Game PC |
| Kendali sentuh | satu jari menoleh, dua jari hidung, cubit zoom | G:3743-3756 | tidak | Game PC |
| Mode VR | dua mata, stik dorong, picu suar, menu 6 baris | G:4319-4397 | tidak | Dua kali ray tracing terlalu berat untuk GTX 1060; Godot punya OpenXR bila kelak perlu |
| Parameter alamat ?mood ?millar ?ship ?lang ?v4 ?aa ?prof | uji banding | G:126-127, 1593-1599 | tidak | Khusus web |
| Halaman detail fisika | berkas terpisah `detail.html`, tidak dibaca di sini | menu utama | nanti | Bisa jadi ensiklopedia dalam game |

### 1j. Kamera rangefinder (`shared/camera.js`, dipakai semua experience)

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game: sekarang / nanti / tidak | Alasan singkat |
| --- | --- | --- | --- | --- |
| Masuk / keluar (F) | hanya di luar misi (lihat bagian 0 butir 6) | G:3786, CAM:663-672 | sekarang | Modul bersama stasiun |
| Enam lensa (1-6) | 21 f2,8, 28 f2,8, 35 f1,4, 50 f1,4, 75 f2, 90 f2,4 | `LENSES` CAM:16-23 | sekarang | Sama |
| Aperture, rana, ISO | tabel di 2.9; langkah 1 stop rana, 1/2 stop aperture, 1/3 stop ISO | CAM:24-28, 499-507 | sekarang | Sama |
| Mode A, M, P (M) dan kompensasi ±3 | A: t = N²/2^(EV - komp + log2(ISO/100)); P: t sasaran 1/maks(60, f) | `cur` CAM:118-133 | sekarang | Sama |
| Meter cahaya | EV = EV0 + log2(L/key); Gargantua EV0 10, key 0,7 | CAM:116, `camMeter` G:3812 | sekarang | Tiap adegan punya EV0 |
| Kunci eksposur (tahan klik kanan) | L dibekukan | CAM:712, 719 | sekarang | Sama |
| Jendela bidik optik | tinggi 0,9 layar, rasio 1,62, setengah bidang tan 34°, perbesaran 0,58 / 0,72 / 0,85 | `finderGeo`, `drawFinder` CAM:138, 576-621 | sekarang | Sama |
| Garis bingkai berpasangan + paralaks | 28/90, 35/135, 50/75; lensa 42 mm kanan 22 mm bawah | CAM:590-600 | sekarang | Sama |
| Patch fokus dua gambar | geser 0,05 (1/d - 1/s); di Gargantua d = tak hingga | `camRf` CAM:215-225 | sekarang | Ciri rangefinder |
| Cincin fokus (roda) | 1/s ± (0,015 + 0,04/s) per klik, terdekat 0,7 m (90 mm 1 m) | CAM:721-727 | sekarang | Sama |
| Autofokus (klik tengah) | jarak terdekat 5 x 5 titik di patch, laju 12/s, bip ganda 2.200 Hz | CAM:255-284 | sekarang | Di Gargantua selalu tak hingga |
| Live view (V) | bingkai 3:2, garis pertiga, baris data | `drawLive` CAM:636-660 | sekarang | Sama |
| Kedalaman bidang langsung | 32 tap spiral emas, CoC maks 3,5% tinggi | `camDof` CAM:203-214 | sekarang | Sama |
| Derau ISO | σ = √(1e-4 ISO/100 L + 6e-9 (ISO/100)²) | CAM:31, 241-252 | sekarang | Sama |
| Vinyet lensa | 0,04 x 35/f + 0,15 x terbuka x min(1,3; 35/f) | CAM:185-186 | sekarang | Sama |
| Foto (klik kiri / Enter) | 8/16/24/32 subframe dasar sampai 512, Halton + bukaan 9 bilah + getar; tinggi 1200/1440/1800/2160 px | `plan`, `sub` CAM:296-335, `camCapture` G:4280 | nanti | Berat; mulai dari satu frame |
| Rana B | tahan sampai 30 s | CAM:295, 325-338 | nanti | Jejak bintang |
| Getar tangan, tripod | tremor 0,00055 rad, ayunan 0,0016 rad | CAM:327-331 | nanti | Sama |
| Simpan PNG / JPEG + metadata | nama berkas berisi lensa, f, rana, ISO; tinjau 2,5 s | `finish`, `pngWithText` CAM:340-386 | nanti | `Image.save_png` |
| Rekam video + suara | 24/30/60 fps, 8/16/32 Mbps, maks 10 menit | `recStart` CAM:399-428 | tidak | Steam dan OBS sudah melakukan |
| Bunyi rana | derau pita 3.400 lalu 2.600 Hz, jeda 55 ms | `click` CAM:433-441 | sekarang | Kecil |
| Panel kamera, bantuan, sembunyikan HUD | semua setelan, rentang tajam | `buildPanel` CAM:510-541 | sekarang | Sama |

### 1k. Modul bersama lain

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (berkas:baris) | Untuk game: sekarang / nanti / tidak | Alasan singkat |
| --- | --- | --- | --- | --- |
| Gamepad | zona mati radial 0,15, tepi tombol 0,5, getar ganda; 17 tombol | `PADKIT` PAD:12-73 | sekarang | Bagus untuk Steam Deck; InputMap Godot menggantikan, zona mati sama |
| Noda lensa, TAA, LUT grading, AgX | tidak dipakai Gargantua (hanya `wb`) | POST:51-208 | tidak | Untuk Gargantua tidak ada efeknya; nilai LUT milik Copper |
| Resolusi dinamis umum | 45/57 FPS, langkah 0,1, 2 s | `dynRes` POST:36-49 | sekarang | Bersama; Gargantua memakai versinya sendiri |
| Data terbang wahana (climb, fwd, acc, yaw, spool) | KS-07 1/1/1/1/1; PR-11 0,9/0,9/0,8/0,75/1,2; GX-01 0,7/0,7/0,55/0,5/1,6 | ARM:47, 99, PET:198 | nanti | Dipakai Millar, bukan Gargantua |
| Titik plasma masuk atmosfer | `orb.src` per wahana | ARM:55, 100 | nanti | Dipakai Millar |

## 2. Rumus untuk disalin

Blok kode di bawah adalah salinan persis dari sumber dengan komentar dibuang, jadi bisa diterjemahkan tanpa membuka sumber. Penyesuaian GLSL ke Godot: `texture(uTex, uv)` sama; `gl_FragCoord` menjadi `FRAGCOORD`; `gl_VertexID` / `gl_InstanceID` menjadi `VERTEX_ID` / `INSTANCE_ID`; `uEnc` / `uDec` = 1 (buffer RGBA16F); hapus cabang `uVR`. `fwidth`, `dFdx`, `uvec3`, `sampler3D` tersedia di shader Godot. Turunan layar harus dihitung di alur seragam, jadi sampel utama dipanggil tanpa percabangan.

### 2.1 Lintasan cahaya

- a = -1,5 rs h² p / r⁵, h² = |p x v|² dihitung sekali di awal. Setara u'' = -u + 1,5 u² (φ dalam radian, u = 1/r, laju datar 1 di kamera).
- Integral pertama untuk uji: u'² = 1/h² + u³ - u0³ - u². Tertangkap bila 1/h² - u0³ < 4/27; dari 22 rs sudut kritis datar 6,780°.
- dt = min(stepK r x mix(0,4; 1; jepit(|r-1,5|/1,5)); 2,5). Saat jatuh dt dibagi maks(|v|; 0,05) dan jumlah langkah = min(600; steps x 1,6): 192 / 320 / 512 / 600.
- Selesai: r < 1 terserap (saat jatuh hanya bila bergerak ke dalam atau r < 0,002); r > maks(50; jarak kamera + 5) dan menjauh = langit; habis langkah di r > 4 dan menjauh = langit; selain itu hitam.
- Acuan uji (dihitung dengan rumus sumber, kamera (0; 22 sin 5°; 22 cos 5°), stepK 0,02):

| yaw, pitch dari pusat (derajat) | b | potongan bidang piringan r | akhir |
| --- | --- | --- | --- |
| 0, 0 | 0 | tidak ada | horizon |
| 0, -4 | 1,535 | 9,81 | horizon |
| 0, 6,7 | 2,567 | 1,55 | horizon |
| 0, 6,9 | 2,643 | 1,69 lalu 5,45 | langit (0; 0,482; 0,876) |
| 0, 8 | 3,062 | 2,62 | langit (0; -1,000; -0,019) |
| 0, 12 | 4,574 | 8,63 | langit (0; -0,528; -0,849) |
| 0, -8 | 3,062 | 13,61 lalu 2,80 | langit (0; 0,981; -0,192) |
| 15, 0 | 5,694 | 5,12 | langit (-0,222; -0,085; -0,971) |

Hash (G:168-178):

```glsl
uvec3 pcg3d(uvec3 v) {
  v = v * 1664525u + 1013904223u;
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  v ^= v >> 16u;
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  return v;
}
vec3 hash33(vec3 p) {
  uvec3 u = pcg3d(uvec3(ivec3(floor(p)) + 1048576));
  return vec3(u) * (1.0 / 4294967295.0);
}
```
Derau, benda hitam, palet (G:218-256):

```glsl
float hash13(vec3 p) { return hash33(p).x; }
float vnoise(vec3 p) {
  vec3 i = floor(p), f = fract(p);
  vec3 u = f * f * (3.0 - 2.0 * f);
  float a = hash13(i),                 b = hash13(i + vec3(1,0,0));
  float c = hash13(i + vec3(0,1,0)),   d = hash13(i + vec3(1,1,0));
  float e = hash13(i + vec3(0,0,1)),   f1 = hash13(i + vec3(1,0,1));
  float g = hash13(i + vec3(0,1,1)),   h = hash13(i + vec3(1,1,1));
  return mix(mix(mix(a,b,u.x), mix(c,d,u.x), u.y), mix(mix(e,f1,u.x), mix(g,h,u.x), u.y), u.z);
}
float fbm(vec3 p) {
  float s = 0.0, a = 0.5, n = 0.0;
  for (int i = 0; i < 5; i++) {
    if (i >= uOct) break;
    s += a * vnoise(p); n += a;
    p = p * 2.03 + vec3(1.7, 9.2, 3.1);
    a *= 0.5;
  }
  return s / n;
}
vec3 blackbody(float T) {
  vec3 lam = vec3(610e-9, 550e-9, 465e-9);
  vec3 x = 1.4388e-2 / (lam * T);
  vec3 l5 = pow(lam / 550e-9, vec3(5.0));
  vec3 b = 1.0 / (l5 * (exp(min(x, vec3(80.0))) - 1.0));
  return b / max(max(b.r, b.g), b.b);
}
vec3 filmRamp(float t) {
  vec3 c = mix(vec3(0.42, 0.11, 0.02), vec3(1.00, 0.46, 0.12), smoothstep(0.30, 0.55, t));
  c = mix(c, vec3(1.00, 0.78, 0.52), smoothstep(0.55, 0.80, t));
  c = mix(c, vec3(1.00, 0.95, 0.88), smoothstep(0.80, 1.00, t));
  return c;
```
Percepatan (G:263-273):

```glsl
vec3 accel(vec3 p, vec3 v, float h2) {
  float r2 = dot(p, p);
  float r = sqrt(r2);
  vec3 a = -1.5 * RS * h2 * p / (r2 * r2 * r);
  if (uSpin > 0.0) {
    vec3 J = vec3(0.0, -uSpin * M * M, 0.0);
    vec3 n = p / r;
    vec3 B = (3.0 * dot(J, n) * n - J) / (r2 * r);
    a += 1.5 * cross(v, B) * smoothstep(1.0, 2.0, r);
  }
  return a;
```
Arah sinar dan pengamat jatuh (G:515-542):

```glsl
vec3 rayDir(vec2 fc) {
  vec2 uv = (2.0 * fc - uRes) / uRes.y;
  vec3 dir = normalize(uCamFwd + (uv.x * uCamRight + uv.y * uCamUp) * uTanHalf);
  if (uVR > 0.5) { vec2 tn = uTanC + (2.0 * fc / uRes - 1.0) * uTanS; dir = normalize(uCamFwd + tn.x * uCamRight + tn.y * uCamUp); }
  return dir;
}
bool obsVel(vec3 dir, vec3 pos, out vec3 vel) {
  vel = dir;
  if (uFall > 0.5) {
    vec3 np = -dir;
    float vn = dot(uObsV, np);
    vec3 pr = np + uObsV * (uObsG + uObsG * uObsG / (uObsG + 1.0) * vn);
    float pl = max(length(pr), 1e-6);
    vec3 nr = pr / pl;
    vec3 rh = pos / max(length(pos), 1e-6);
    float ek = 1.0 - uBeta * dot(nr, rh);
    if (ek < 1e-3) return false;
    gObsK = 1.0 / (pl * ek);
    vel = -nr + uBeta * rh;
    vel /= max(length(vel), 1e-6);
  }
  return true;
}
```
Jejak sinar lengkap (G:546-671):

```glsl
vec3 traceRay(vec3 vel, bool ok, bool first, float om0, float jit0) {
  vec3 pos = uCamPos;
  vec3 L = cross(pos, vel);
  float h2 = dot(L, L);
  vec3 col = vec3(0.0);
  float trans = 1.0;
  int state = ok ? 0 : 1;
  for (int i = 0; i < MAX_ITER; i++) {
    if (i >= uMaxSteps || state != 0) break;
    float r = length(pos);
    float dt = uStepK * r * mix(0.4, 1.0, clamp(abs(r - 1.5) / 1.5, 0.0, 1.0));
    dt = min(dt, 2.5);
    if (uFall > 0.5) dt /= max(length(vel), 0.05);
    vec3 prev = pos;
    vec3 a0 = accel(pos, vel, h2);
    pos += vel * dt + 0.5 * a0 * dt * dt;
    vec3 a1 = accel(pos, vel + a0 * dt, h2);
    vel += 0.5 * (a0 + a1) * dt;
    float tP = 2.0;
    if (uPlOn > 0.5) {
      vec3 sd = pos - prev, sf = prev - uPl.xyz;
      float qa = dot(sd, sd), qb = dot(sf, sd), qc = dot(sf, sf) - uPl.w * uPl.w;
      float qd = qb * qb - qa * qc;
      if (qa > 1e-12 && qd >= 0.0) { float tt = (-qb - sqrt(qd)) / qa; if (tt >= 0.0 && tt <= 1.0) tP = tt; }
    }
    float tD = prev.y * pos.y < 0.0 ? prev.y / (prev.y - pos.y) : 2.0;
    bool diskDone = !(tD < tP), opaque = false;
    int ns = 0; float t0 = 0.0, t1 = 0.0;
    if (uMood > 0.5 && uDust > 0) {
      float L0 = length(prev.xz), L1 = length(pos.xz);
      if (min(L0, L1) < uRout + 3.0 && max(L0, L1) > uRin) {
        float a0 = prev.y - DH * L0, a1 = pos.y - DH * L1, b0 = prev.y + DH * L0, b1 = pos.y + DH * L1;
        float lo = 0.0, hi = min(tP, 1.0);
        if (a0 >= 0.0 && a1 >= 0.0) hi = -1.0;
        else if (a0 >= 0.0) lo = max(lo, a0 / (a0 - a1));
        else if (a1 >= 0.0) hi = min(hi, a0 / (a0 - a1));
        if (b0 <= 0.0 && b1 <= 0.0) hi = -1.0;
        else if (b0 <= 0.0) lo = max(lo, b0 / (b0 - b1));
        else if (b1 <= 0.0) hi = min(hi, b0 / (b0 - b1));
        if (hi > lo) { t0 = lo; t1 = hi; ns = max(1, int(ceil(float(uDust) * (hi - lo) - 0.01))); }
      }
    }
    if (ns > 0 || !diskDone) {
      float seg = length(pos - prev) * (t1 - t0) / float(max(ns, 1));
      float jit = fract(jit0 + float(i) * 0.6180340);
      for (int k = 0; k <= ns; k++) {
        float ts = k < ns ? t0 + (float(k) + jit) / float(ns) * (t1 - t0) : 2.0;
        if (!diskDone && tD <= ts) {
          diskDone = true;
          vec3 hit = mix(prev, pos, tD);
          float rh = length(hit.xz);
          if (rh > uRin && rh < uRout) {
            vec4 dcol = shadeDisk(hit, vel, rh);
            col += trans * dcol.rgb * dcol.a;
            trans *= 1.0 - dcol.a;
            if (trans < 0.01) { opaque = true; break; }
          }
        }
        if (k >= ns) break;
        vec3 sp = mix(prev, pos, ts);
        float vz, lt;
        float dn = dustDen(sp, vz, lt);
        if (dn > 0.002) {
          float a = 1.0 - exp(-DSIG * dn * seg);
          col += trans * dustEm(length(sp.xz), dn, vz, lt) * a; trans *= 1.0 - a;
          if (trans < 0.01) { opaque = true; break; }
        }
      }
    }
    if (opaque) { state = 3; break; }
    if (tP <= 1.0) { col += trans * shadePlanet(mix(prev, pos, tP), vel); state = 3; break; }
    float rn = length(pos);
    if (rn < RS && (uFall < 0.5 || dot(pos, vel) < 0.0 || rn < 2e-3)) { state = 1; break; }
    if (rn > uEscape && dot(pos, vel) > 0.0) { state = 2; break; }
  }
  if (first) {
    vec3 nd = vel / max(length(vel), 1e-6);
    float om = max(length(cross(dFdx(nd), dFdy(nd))), 1e-14);
    gSkyPix = sqrt(om); gMu = clamp(om0 / om, 0.05, 30.0); gDx = dFdx(nd); gDy = dFdy(nd);
  }
  if (state == 0 && length(pos) > 4.0 && dot(pos, vel) > 0.0) state = 2;
  if (state == 2) {
    vec3 sc = sky(normalize(vel));
    if (uFall > 0.5 && uRedshift > 0.5) {
      float sk = clamp(gObsK, 0.02, 12.0);
      sc *= uFilm > 0.5 ? vec3(min(sk * sk, 6.0)) : min(pow(vec3(sk), vec3(2.8, 3.6, 4.4)), vec3(40.0));
    }
    col += trans * sc;
  }
  return col;
}
void main() {
  vec3 vel0;
  bool ok0 = obsVel(rayDir(gl_FragCoord.xy), uCamPos, vel0);
  float om0 = length(cross(dFdx(vel0), dFdy(vel0)));
  float jit0 = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
  float hb = length(cross(uCamPos, vel0)), fwb = fwidth(hb);
  vec3 acc = traceRay(vel0, ok0, true, om0, jit0);
  int nAA = uAA > 0 && ok0 && abs(hb - 2.5980762) < max(3.0 * fwb, 0.03) + 1.2 * uSpin ? uAA : 0;
  for (int s = 1; s <= uAA; s++) {
    if (s > nAA) break;
    vec2 o = s == 1 ? vec2(0.375, 0.125) : s == 2 ? vec2(-0.375, -0.125) : s == 3 ? vec2(-0.125, 0.375) : vec2(0.125, -0.375);
    vec3 v1; bool ok1 = obsVel(rayDir(gl_FragCoord.xy + o), uCamPos, v1);
    acc += traceRay(v1, ok1, false, om0, jit0);
  }
  outColor = vec4(acc / float(nAA + 1) * uEnc, 1.0);
}`;
```

Kecepatan wahana jatuh untuk `uObsV`, `uObsG`, `uBeta` berasal dari `rainOf` (2.3): v, g, beta.

### 2.2 Piringan akresi, langit, planet, debu

- Terang I = bright (0,05 + 2,2 Tn³) x campur(1; (1,7 pat)²; turb) x (1 + 2,2 spot). Alfa = jepit(dens x 0,9) x tepi dalam (0,3 rs) x tepi luar (35% lebar).
- Penyebut 0,62233 = (1 - 0,85)^0,25 menormalkan Tn(rIn) = 1.

Pola piringan (G:277-297):

```glsl
float diskPattern(float r, float ang, float seed) {
  vec2 cs = vec2(cos(ang), sin(ang));
  vec3 p = vec3(r * 1.6, cs * 2.2) + seed;
  float n = fbm(p);
  vec3 q = vec3(r * 5.5, cs * 4.5) + seed * 1.7 + n * 0.8;
  float f = fbm(q);
  return clamp(0.45 * n + 0.75 * f - 0.1, 0.0, 1.0);
}
float diskDensity(float r, float phi, float t) {
  float omega = sqrt(M / (r * r * r));
  float P = uFlowPeriod;
  float c1 = fract(t / P);
  float c2 = fract(t / P + 0.5);
  float w1 = 1.0 - abs(2.0 * c1 - 1.0);
  float n1 = diskPattern(r, phi - omega * c1 * P, 0.0);
  float n2 = diskPattern(r, phi - omega * c2 * P, 37.0);
  return mix(n2, n1, w1);
}
```
Palet Kelam (G:300-306):

```glsl
vec3 moodRamp(float t) {
  vec3 c = mix(vec3(0.36, 0.15, 0.05), vec3(0.96, 0.58, 0.20), smoothstep(0.22, 0.48, t));
  c = mix(c, vec3(0.97, 0.80, 0.60), smoothstep(0.52, 0.76, t));
  c = mix(c, vec3(1.00, 0.96, 0.92), smoothstep(0.76, 1.00, t));
  return c;
}
```
Kerapatan debu (G:314-346):

```glsl
uniform sampler2D uDustTex;
precision mediump sampler3D;
uniform sampler3D uNoise;
const float DH = 0.12;
const float DSIG = 2.6;
float dustDen(vec3 p, out float vz, out float lit) {
  float r = length(p.xz);
  vz = 0.0; lit = 1.0;
  if (r < uRin || r > uRout + 3.0) return 0.0;
  float w = smoothstep(uRin, uRin + 1.6, r) * (1.0 - smoothstep(uRout - 1.0, uRout + 3.0, r));
  float h = 0.045 * r, phi = atan(p.z, p.x);
  float tv = (r - 3.0) / 23.0;
  vec4 t = textureLod(uDustTex, vec2(phi / 6.2831853 + 0.5, tv), 0.0);
  float om = sqrt(M / (r * r * r)), P = uFlowPeriod * 2.0;
  float c1 = fract(uTime / P), c2 = fract(uTime / P + 0.5), w1 = 1.0 - abs(2.0 * c1 - 1.0);
  float a1 = phi - om * c1 * P, a2 = phi - om * c2 * P;
  float d3 = mix(texture(uNoise, vec3(cos(a2) * r, p.y * 2.6, sin(a2) * r) * 0.19 + 0.37).r,
                 texture(uNoise, vec3(cos(a1) * r, p.y * 2.6, sin(a1) * r) * 0.19).r, w1);
  float yh = p.y / h;
  float n = mix(t.r, t.g, smoothstep(-1.6, 1.6, yh));
  float F = 0.55 * n + 0.45 * d3;
  float yy = yh * (1.0 + 1.8 * (0.5 - d3));
  float prof = exp(-0.5 * yy * yy);
  float cov = smoothstep(0.36, 0.64, t.b);
  float dens = smoothstep(0.52 - 0.24 * cov, 0.74 - 0.24 * cov, F * (0.45 + 0.65 * prof)) * prof * (0.08 + 1.1 * cov) * w * uDustK;
  if (uFall > 0.5) dens *= smoothstep(0.5, 2.0, distance(p, uCamPos));
  vz = exp(-yy * yy);
  vec4 ts = textureLod(uDustTex, vec2(phi / 6.2831853 + 0.5, tv - 0.4 / 23.0), 0.0);
  lit = exp(-3.0 * smoothstep(0.36, 0.64, ts.b) * ts.r * prof);
  return dens;
}
```
Pancaran debu (G:347-356):

```glsl
vec3 dustEm(float r, float dens, float vz, float lit) {
  float x = max(r / uRin, 1.0);
  float E = uDiskBright * 0.55 / (x * sqrt(x));
  vec3 em = vec3(0.50, 0.24, 0.12) * E * (1.3 - 0.6 * min(dens, 1.0)) * (0.08 + 1.1 * lit * lit);
  float Tn = pow(x, -0.75) * pow(max(1.0 - 0.85 * inversesqrt(x), 0.0), 0.25) / 0.62233;
  vec3 lc = uFilm > 0.5 ? moodRamp(Tn) : blackbody(max(7500.0 * Tn, 800.0));
  em += lc * uDiskBright * (0.05 + 2.2 * Tn * Tn * Tn) * 0.32 * vz * vz * (1.0 - 0.8 * smoothstep(uRout - 2.0, uRout + 3.0, r)) * (0.3 + 0.9 * lit);
  return em;
}
```
Warna piringan (G:358-429):

```glsl
vec4 shadeDisk(vec3 hit, vec3 vel, float r) {
  float phi = atan(hit.z, hit.x);
  float x = r / uRin;
  float Tn = pow(x, -0.75) * pow(max(1.0 - 0.85 * inversesqrt(x), 0.0), 0.25) / 0.62233;
  float edgeIn  = smoothstep(0.0, 0.3, r - uRin);
  float edgeOut = 1.0 - smoothstep(uRout - 0.35 * (uRout - uRin), uRout, r);
  float pat  = diskDensity(r, phi, uTime);
  float spot = 0.0;
  if (uV4 > 0.5) {
    float om = sqrt(M / (r * r * r)), omP = sqrt(M / pow(1.8 * uRin, 3.0));
    float arm = cos(2.0 * (phi - omP * uTime) - 4.0 * log(r / uRin));
    pat = clamp(pat * (1.0 + 0.22 * arm), 0.0, 1.0);
    float lr = log(r / uRin) / 0.12, ir = floor(lr), fr = lr - ir;
    float omc = sqrt(M / pow(uRin * exp((ir + 0.5) * 0.12), 3.0));
    float pc = (phi - omc * uTime) / 6.2831853 * 24.0, ip0 = floor(pc);
    float wr = smoothstep(0.0, 0.3, fr) * smoothstep(1.0, 0.7, fr);
    for (int k = -1; k <= 1; k++) {
      float ip = ip0 + float(k);
      vec3 hs = hash33(vec3(ir, mod(ip, 24.0), 5.0));
      if (hs.x < 0.62) continue;
      float life = 1.5 * 6.2831853 / omc, ph = fract(uTime / life + hs.z);
      float pulse = smoothstep(0.0, 0.25, ph) * (1.0 - smoothstep(0.55, 1.0, ph));
      float len = 0.25 + 0.35 * ph;
      vec2 dd = vec2((fr - 0.35 - 0.3 * hs.y) / 0.11, (pc - ip - 0.5) / len);
      spot += pulse * exp(-dot(dd, dd)) * wr;
    }
    spot = min(spot, 1.0);
  }
  float dens = mix(1.0, pow(pat, 1.5) * 2.6, uTurb) + spot * 0.6;
  float alpha = clamp(dens * uOpacity, 0.0, 1.0) * edgeIn * edgeOut;
  float I = uDiskBright * (0.05 + 2.2 * pow(Tn, 3.0)) * mix(1.0, pow(pat * 1.7, 2.0), uTurb) * (1.0 + 2.2 * spot);
  float rc = length(uCamPos);
  float g;
  if (uFall > 0.5) g = mix(1.0, sqrt(max(1.0 - RS / r, 1e-4)) * gObsK, uRedshift);
  else g = mix(1.0, sqrt(max(1.0 - RS / r, 1e-4)) / sqrt(1.0 - RS / rc), uRedshift);
  float D = 1.0;
  if (uDoppler * (1.0 - uFilm) > 0.5) {
    vec3 tdir = normalize(vec3(-hit.z, 0.0, hit.x));
    float v = min(sqrt(M / max(r - 2.0 * M, 1e-3)), 0.99);
    float gamma = inversesqrt(1.0 - v * v);
    vec3 n = -normalize(vel);
    D = 1.0 / (gamma * (1.0 - dot(v * tdir, n)));
  }
  vec3 col;
  if (uFilm > 0.5) {
    col = uMood > 0.5 ? moodRamp(Tn) : filmRamp(Tn);
    if (uMood > 0.5) I *= 0.45 + 0.85 * pat;
    I *= g * g;
    if (uFall > 0.5) I = min(I, 60.0);
  } else {
    float shift = g * D;
    col = blackbody(max(7500.0 * Tn * shift, 800.0));
    I *= 0.7 * pow(shift, 4.0);
    if (uFall > 0.5) I = min(I, 60.0);
  }
  return vec4(col * I, alpha);
}
```
Planet Millar (G:434-457):

```glsl
vec3 shadePlanet(vec3 hp, vec3 vel) {
  vec3 n = (hp - uPl.xyz) / uPl.w;
  vec3 v = -vel / max(length(vel), 1e-6);
  vec3 t3 = cross(uPlN, uPlR);
  vec3 q = vec3(dot(n, uPlR), dot(n, uPlN), dot(n, t3));
  float cl = fbm(q * 3.2 + vec3(0.0, 0.0, uTime * 0.004) + 21.0);
  float band = 0.5 + 0.5 * sin(q.y * 9.0 + cl * 3.0);
  float cloud = smoothstep(0.45, 0.75, cl * 0.75 + band * 0.35);
  float alb = mix(0.035, 0.16, cloud);
  vec3 base = mix(vec3(0.20, 0.30, 0.36), vec3(0.85, 0.83, 0.80), cloud);
  float rc = length(uPl.xyz);
  vec3 Lb = -uPl.xyz / rc;
  float sy = uPl.y >= 0.0 ? -1.0 : 1.0;
  float side = clamp(1.0 - abs(uPl.y) / (0.5 * rc), 0.0, 1.0);
  float wrapB = clamp((dot(n, Lb) + 0.25) / 1.25, 0.0, 1.0);
  float wrapD = clamp((n.y * sy + 0.3) / 1.3, 0.0, 1.0);
  vec3 lc = uFilm > 0.5 ? filmRamp(0.72) : blackbody(4500.0);
  float E = uDiskBright * (0.9 * wrapB * wrapB + 0.45 * side * wrapD);
  vec3 c = base * alb * lc * E * 3.0;
  float mu = clamp(dot(n, v), 0.0, 1.0);
  float rim = (1.0 - mu) * (1.0 - mu); rim *= rim;
  c += vec3(0.55, 0.62, 0.70) * lc * rim * (0.15 + 0.85 * wrapB) * uDiskBright * 0.25;
  return c;
}
```
Bintang dan langit (G:459-513):

```glsl
vec3 starLayer(vec3 d, float scale, float density, float seed, float bright) {
  vec3 p = d * scale;
  vec3 cell = floor(p);
  vec3 h = hash33(cell + seed);
  if (h.x > density) return vec3(0.0);
  vec3 h2 = hash33(cell + seed + 71.0);
  vec3 sp = normalize(cell + 0.2 + 0.6 * h2) * scale;
  float dist = length(p - sp);
  float sig = (uV4 > 0.5 ? gSkyPix : uPixAngle) * scale * 0.85;
  float fade = smoothstep(0.35, 0.12, sig);
  if (fade <= 0.0) return vec3(0.0);
  sig = min(sig, 0.15);
  float mag = fade * bright * (0.2 + 9.0 * pow(h.y, 16.0));
  if (uV4 > 0.5) mag = fade * bright * min(0.24 * pow(max(h.y, 1e-3), -0.667), 24.0) * gMu;
  float core = exp(-dist * dist / (sig * sig));
  float glow = 0.015 * sig / (dist + sig) * step(0.93, h.y);
  if (uV4 > 0.5) {
    vec3 o = (p - sp) / scale;
    float g00 = dot(gDx, gDx), g01 = dot(gDx, gDy), g11 = dot(gDy, gDy), det = g00 * g11 - g01 * g01;
    if (det < 1e-24) return vec3(0.0);
    float r0 = dot(o, gDx), r1 = dot(o, gDy);
    float a = (g11 * r0 - g01 * r1) / det, b = (g00 * r1 - g01 * r0) / det, pd2 = a * a + b * b;
    core = exp(-pd2 / 0.72);
    glow = 0.015 / (sqrt(pd2) + 1.0) * step(0.93, h.y);
  }
  vec3 tint = mix(vec3(1.0), blackbody(3200.0 + 9000.0 * h.z), 0.55);
  return tint * mag * (core + glow);
}
vec3 sky(vec3 d) {
  vec3 c = vec3(0.0);
  float sk = 1.0;
  c += starLayer(d, 55.0, 0.10 * sk, 0.0, 0.45);
  c += starLayer(d, 130.0, 0.08 * sk, 311.0, 0.30);
  c += starLayer(d, 300.0, 0.05 * sk, 733.0, 0.22);
  vec3 bn = normalize(vec3(0.35, 1.0, -0.45));
  float b = dot(d, bn);
  float band = exp(-b * b * 14.0);
  float neb = fbm(d * 4.0 + 11.0);
  float dust = smoothstep(0.45, 0.75, fbm(d * 9.0 + 3.0));
  c += band * (0.010 + 0.045 * neb * neb) * mix(vec3(0.55, 0.62, 0.85), vec3(0.75, 0.62, 0.5), neb) * (1.0 - 0.7 * dust);
  if (uMood > 0.5) {
    float m = fbm(d * 2.3 + 40.0);
    float ab = smoothstep(0.42, 0.66, m);
    c *= 1.0 - 0.25 * ab;
    c += vec3(0.010, 0.0065, 0.0045) * smoothstep(0.30, 0.50, m) * (1.0 - ab);
  }
  return c * uStars;
}
```

Peta debu (`uDustTex`, 1024 x 512, sumbu x = φ berulang, sumbu y = r 3..26 dijepit), dipanggang ulang saat floor(simTime x 10) berubah:

Peta debu (G:978-1019):

```glsl
const mat3 ROT = mat3(0.00, 0.80, 0.60, -0.80, 0.36, -0.48, -0.60, -0.48, 0.64);
float vn(vec3 p) {
  vec3 i = floor(p), f = fract(p);
  vec3 u = f * f * (3.0 - 2.0 * f);
  float a = hash33(i).x, b = hash33(i + vec3(1,0,0)).x, c = hash33(i + vec3(0,1,0)).x, d = hash33(i + vec3(1,1,0)).x;
  float e = hash33(i + vec3(0,0,1)).x, f1 = hash33(i + vec3(1,0,1)).x, g = hash33(i + vec3(0,1,1)).x, h = hash33(i + vec3(1,1,1)).x;
  return mix(mix(mix(a,b,u.x), mix(c,d,u.x), u.y), mix(mix(e,f1,u.x), mix(g,h,u.x), u.y), u.z);
}
float pat(float r, float phi, float seed) {
  vec3 q = ROT * (vec3(r * 1.05, cos(phi) * 2.6, sin(phi) * 2.6) + seed);
  float wq = vn(q * 0.45 + 17.0) - 0.5;
  q += vec3(2.0, 1.2, -1.4) * wq;
  float s = 0.0, a = 0.55, n = 0.0;
  for (int i = 0; i < 3; i++) {
    if (i >= uOct) break;
    float v = vn(q), x = 2.0 * v - 1.0;
    s += a * (i < 2 ? 1.05 - sqrt(x * x + 0.05) : v); n += a;
    q = ROT * q * 2.07 + vec3(4.1, 1.3, 7.7); a *= 0.5;
  }
  return s / n;
}
void main() {
  vec2 uv = gl_FragCoord.xy / uRes;
  float phi = (uv.x - 0.5) * 6.2831853, r = 3.0 + uv.y * 23.0;
  float om = sqrt(0.5 / (r * r * r)), P = uFlowPeriod * 2.0;
  float c1 = fract(uTime / P), c2 = fract(uTime / P + 0.5), w1 = 1.0 - abs(2.0 * c1 - 1.0);
  vec3 d = vec3(0.0);
  for (int lv = 0; lv < 2; lv++) {
    float sd = float(lv) * 27.4;
    d[lv] = mix(pat(r, phi - om * c2 * P, sd + 41.0), pat(r, phi - om * c1 * P, sd), w1);
  }
  float ph = phi - 0.012 * uTime;
  vec3 qa = vec3(cos(ph) * 1.5, sin(ph) * 1.5, r * 0.20), qb = vec3(cos(ph + 1.7) * 3.1, sin(ph + 1.7) * 3.1, r * 0.42);
  d.b = 0.62 * vn(qa + vec3(0.0, 0.0, 0.018) * uTime + 5.0) + 0.38 * vn(qb - vec3(0.021, 0.0, 0.026) * uTime + 9.0);
  o = vec4(d, 1.0);
}`;
```

Derau 3D `uNoise`: 64³ R8 berulang, 3 oktaf derau nilai halus dengan kisi 4, 8, 16 sel, bobot 1 / 0,5 / 0,25, lalu (n - 0,5) x 1,6 + 0,5 dijepit 0..1. Pembangkit acak mulberry32 benih 1234567 (G:1732-1757). `NoiseTexture3D` mulus cukup bila pola persis tidak perlu.

Planet: φ = 2,25 + √(0,5/r³) t; posisi (r cos φ; r sin φ sin i; r sin φ cos i); radial = posisi/r; normal orbit (0; -cos i; sin i).

### 2.3 Gerak wahana dan dilatasi waktu

- Keadaan: x (Kartesius datar, |x| = r Schwarzschild), xd = dx/dτ, τ, T (waktu Painlevé-Gullstrand).
- Langkah h = min(0,02 r^1,5; 0,04 r/|xd|; 0,5). Batas 4.000 sublangkah per panggilan.
- β = √(1/r); E = √(ur² + (1-β²)(1+ut²)); γ = (1+ur²+ut²)/(E - β ur); U = xt + r̂(ur + βγ); v = U/γ; dT/dτ = γ.
- Laju terhadap pengamat diam (r > 1): γs = E/√(1-1/r), v = √(1-1/γs²). Di dalam horizon tidak ada pengamat diam, tampilkan |v| kerangka jatuh.
- Pasang surut 2 m: 2 x 8,988e16 / (r³ x (2,954e11)²) / 9,81 g.

Geodesik dan dorongan (G:1837-1872):

```js
function misAcc(x, xd) {
  const r2 = v3.dot(x, x), r = Math.sqrt(r2), Lv = v3.cross(x, xd), L2 = v3.dot(Lv, Lv);
  return v3.mul(x, -MM / (r2 * r) * (1 + 3 * L2 / r2));
}
function rk4(x, xd, h) {
  const a1 = misAcc(x, xd);
  const x2 = v3.add(x, v3.mul(xd, h / 2)), v2 = v3.add(xd, v3.mul(a1, h / 2)), a2 = misAcc(x2, v2);
  const x3 = v3.add(x, v3.mul(v2, h / 2)), v3_ = v3.add(xd, v3.mul(a2, h / 2)), a3 = misAcc(x3, v3_);
  const x4 = v3.add(x, v3.mul(v3_, h)), v4 = v3.add(xd, v3.mul(a3, h)), a4 = misAcc(x4, v4);
  return [v3.add(x, v3.mul(v3.add(v3.add(xd, v3.mul(v2, 2)), v3.add(v3.mul(v3_, 2), v4)), h / 6)),
          v3.add(xd, v3.mul(v3.add(v3.add(a1, v3.mul(a2, 2)), v3.add(v3.mul(a3, 2), a4)), h / 6))];
}
const misH = (x, xd) => { const r = Math.hypot(...x); return Math.min(0.02 * Math.pow(r, 1.5), 0.04 * r / Math.max(Math.hypot(...xd), 1e-3), 0.5); };
function rainOf(x, xd) {
  const r = Math.hypot(...x), rh = v3.mul(x, 1 / r), beta = Math.sqrt(1 / r);
  const ur = v3.dot(xd, rh), xt = v3.sub(xd, v3.mul(rh, ur)), ut2 = v3.dot(xt, xt);
  const E = Math.sqrt(Math.max(ur * ur + (1 - beta * beta) * (1 + ut2), 0));
  const g = (1 + ur * ur + ut2) / Math.max(E - beta * ur, 1e-12);
  const U = v3.add(xt, v3.mul(rh, ur + beta * g));
  return { r, rh, beta, ur, E, g, U, v: v3.mul(U, 1 / g), L: Math.sqrt(ut2) * r };
}
const fromRain = (x, U) => { const r = Math.hypot(...x), g = Math.sqrt(1 + v3.dot(U, U)); return v3.sub(U, v3.mul(x, Math.sqrt(1 / r) * g / r)); };
function misThrust(dw) {
  let k = 1;
  for (let it = 0; it < 6; it++, k *= 0.5) {
    const d = v3.mul(dw, k), d2 = v3.dot(d, d); if (d2 >= 0.99) continue;
    const R = rainOf(MIS.x, MIS.xd), gp = 1 / Math.sqrt(1 - d2), wp = v3.mul(d, gp), v = R.v, vw = v3.dot(v, wp);
    const U = v3.add(wp, v3.mul(v, R.g * R.g / (R.g + 1) * vw + R.g * gp));
    const gN = Math.sqrt(1 + v3.dot(U, U)), E = gN - R.beta * v3.dot(U, R.rh);
    if (E < 0.01) continue;
    MIS.xd = fromRain(MIS.x, U); MIS.dvUsed += Math.sqrt(d2); return Math.sqrt(d2);
  }
  return 0;
}
```
Pergeseran langit dan sikap (G:1874-1899):

```js
function skyShift(R, d) {
  const np = v3.mul(d, -1), vn = v3.dot(R.v, np), pr = v3.add(np, v3.mul(R.v, R.g + R.g * R.g / (R.g + 1) * vn));
  const pl = Math.hypot(...pr), ek = 1 - R.beta * v3.dot(v3.mul(pr, 1 / pl), R.rh);
  return ek < 1e-3 ? 0 : 1 / (pl * ek);
}
function attTo(f, upHint) {
  let r = v3.cross(f, upHint); if (Math.hypot(...r) < 1e-4) r = v3.cross(f, Math.abs(f[1]) < 0.9 ? [0, 1, 0] : [0, 0, 1]);
  r = v3.norm(r); return { f, r, u: v3.cross(r, f) };
}
function misLockAtt() {
  const rh = v3.norm(MIS.x), A = MIS.att;
  if (MIS.lock === 'centre') { MIS.att = attTo(v3.mul(rh, -1), A ? A.u : [0, 0, -1]); return; }
  if (MIS.lock === 'track') {
    const ny = [0, MIS.x[1] >= 0 ? 1 : -1, 0], v = rainOf(MIS.x, MIS.xd).v;
    let f = v3.sub(v, v3.mul(ny, v3.dot(v, ny)));
    if (Math.hypot(...f) < 1e-4) f = Math.hypot(MIS.x[0], MIS.x[2]) > 1e-6 ? [-MIS.x[2], 0, MIS.x[0]] : [1, 0, 0];
    const B = attTo(v3.norm(f), ny), L = MIS.look;
    let f2 = v3.add(v3.mul(B.f, Math.cos(L.yaw)), v3.mul(B.r, Math.sin(L.yaw)));
    f2 = v3.norm(v3.add(v3.mul(f2, Math.cos(L.pitch)), v3.mul(B.u, Math.sin(L.pitch))));
    MIS.att = attTo(f2, ny); return;
  }
  let f = A ? v3.sub(A.f, v3.mul(rh, v3.dot(A.f, rh))) : [0, 0, 0];
  if (Math.hypot(...f) < 0.2) { const t = v3.sub(MIS.xd, v3.mul(rh, v3.dot(MIS.xd, rh))); f = Math.hypot(...t) > 1e-6 ? t : v3.cross(rh, Math.abs(rh[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0]); }
  MIS.att = attTo(v3.norm(f), rh);
}
```
Percepatan waktu, langkah, akhir (G:1992-2014):

```js
function misWarp() {
  const r = Math.hypot(...MIS.x), k = WARPS[MIS.warp].k;
  return Math.min(2e5, Math.max(1, MIS_T * Math.SQRT2 * Math.pow(r, 1.5) / 10) * k);
}
function misAdvance(st, dtau, maxSub = 4000) {
  const d = CONFIG.disk; let left = dtau, n = 0;
  while (left > 0 && n++ < maxSub) {
    const h = Math.min(left, misH(st.x, st.xd)), y0 = st.x[1], r0 = Math.hypot(...st.x);
    const g0 = st.T !== undefined ? rainOf(st.x, st.xd).g : 0;
    [st.x, st.xd] = rk4(st.x, st.xd, h); st.tau += h; left -= h;
    if (st.T !== undefined) { st.T += 0.5 * (g0 + rainOf(st.x, st.xd).g) * h; if (st.log) st.log(st); }
    const r = Math.hypot(...st.x);
    if (r0 >= 1 && r < 1 && st.onHorizon) st.onHorizon(st.tau - h * (1 - r) / Math.max(r0 - r, 1e-12));
    if (y0 * st.x[1] < 0) {
      const t = y0 / (y0 - st.x[1]), rc = r0 + (r - r0) * t;
      if (rc > d.rIn && rc < d.rOut) return { kind: 'disk', rc };
    }
    if (r < R_END) return { kind: 'singularity' };
    if (r > 70 && v3.dot(st.x, st.xd) > 0) return { kind: 'escape' };
  }
  return null;
}
```

Keadaan awal per skenario (G:1902-1923): `skim` x = (16; 0,8; 0), xd = apVel. Radial: x = (0; 22; 0), xd = (0; -√(E² - (1-1/22)); 0). Miring: en = (1 0 0), ep = (0 sin i cos i), r̂ = en cos ψ0 + ep sin ψ0, θ̂ = -en sin ψ0 + ep cos ψ0, ur = -√(E² - (1-1/r0)(1+L²/r0²)), x = 22 r̂, xd = ur r̂ + θ̂ L/r0. `unstable`: r0 2,4, L = √(0,5 r0²/(r0-1,5)), ur -2e-4.

Nilai acuan (kode sumber dijalankan 60 langkah per detik, tanpa masukan pemain, piringan 3..12):

| Skenario | Akhir | τ horizon (rs/c) | τ akhir | horizon ke akhir (s wahana) | durasi nyata (s) | putaran | T akhir |
| --- | --- | --- | --- | --- | --- | --- | --- |
| skim dan skimPro | singularitas (dv terpakai 0,1908) | 143,15 | 143,50 | 345,9 | 80,2 | 2,03 | 163,12 |
| polar | singularitas | 68,126 | 68,79 | 656,5 | 49,5 | 0 | 68,79 |
| drip | singularitas | 161,41 | 162,09 | 665,7 | 59,3 | 0 | 163,81 |
| fast | singularitas | 23,17 | 23,73 | 555,7 | 36,5 | 0 | 26,80 |
| slant | singularitas, bidang ditembus di 1,99 | 78,05 | 78,41 | 352,6 | 34,2 | 0,90 | 82,40 |
| whirl | singularitas | 117,31 | 117,63 | 314,4 | 113,8 | 3,57 | 154,47 |
| near | lolos, terdekat 2,56 rs | tidak | 517,0 | tidak | 71,7 | 1,40 | 559,7 |
| unstable | singularitas | 43,62 | 43,97 | 340,2 | 97,3 | 2,87 | 74,67 |

Uji tambahan: `skyShift` di kutub 22 rs = 1,271 depan dan 0,824 belakang; tepat di horizon arah keluar = 0,5. Percepatan waktu Otomatis: 14.378 (22 rs), 4.406 (10), 724 (3), 139 (1), 4,4 (0,1), 1 (0,01) detik per detik.

### 2.4 Autopilot, gas, tumbukan, partikel

- AP: aMax 0,02 per rs/c, konstanta waktu 2, h 0,015-0,3 r, turun 0-0,25 c. Potongan integrasi 0,05 r^1,5. Bisa dinyalakan bila 3 < ρ < 1,6 rOut, |y| < 0,5 ρ, dan dv tersisa.
- R/F: h x exp(±0,5 dt), W/S: turun ± 0,05 dt; Shift 3 kali lebih cepat.

Autopilot (G:2031-2047):

```js
const VOL_H = 0.025, AP = { aMax: 0.02, tau: 2, hMin: 0.015, hMax: 0.3, vMax: 0.25 };
function apVel(x, ap) {
  const r = Math.hypot(...x), rh = v3.mul(x, 1 / r), rxz = Math.max(Math.hypot(x[0], x[2]), 1e-6);
  const ph = [-x[2] / rxz, 0, x[0] / rxz], ut = Math.sqrt(MM / Math.max(r - 1.5, 0.05));
  const s = x[1] >= 0 ? 1 : -1, e = v3.norm(v3.sub([0, 1, 0], v3.mul(rh, rh[1])));
  const vy = Math.max(-0.05, Math.min(0.05, (s * ap.h * rxz - x[1]) / AP.tau));
  return v3.add(v3.add(v3.mul(rh, -ap.vin), v3.mul(ph, ap.dir * ut)), v3.mul(e, vy));
}
function apOff(msg) { MIS.ap.on = false; if (msg) toast(txt(msg), 5); }
function misAutopilot(h) {
  const lim = Math.min(AP.aMax * h, MIS.dvMax - MIS.dvUsed);
  if (lim <= 1e-9) { apOff('Autopilot: delta-v exhausted, the vessel sinks toward the disk'); return; }
  const Rc = rainOf(MIS.x, MIS.xd), Rd = rainOf(MIS.x, apVel(MIS.x, MIS.ap));
  let dw = v3.mul(v3.sub(Rd.U, Rc.U), Math.min(1, h / AP.tau) / Rc.g);
  const m = Math.hypot(...dw); if (m > lim) dw = v3.mul(dw, lim / m);
  if (m > 1e-12) misThrust(dw);
}
```
Gas (G:2075-2109):

```js
function gasAt(x) {
  const d = CONFIG.disk, r = Math.hypot(...x), rxz = Math.hypot(x[0], x[2]);
  if (rxz < 1e-6 || r < 1.05) return null;
  const rh = v3.mul(x, 1 / r), ph = [-x[2] / rxz, 0, x[0] / rxz], H = VOL_H * rxz, ri = Math.max(d.rIn, 1.6);
  let ur = 0, ut = Math.sqrt(MM / Math.max(r - 1.5, 0.05));
  if (r < ri) {
    const Li = ri * Math.sqrt(MM / (ri - 1.5)), Ei = (1 - 1 / ri) / Math.sqrt(1 - 1.5 / ri);
    ut = Li / r; ur = -Math.sqrt(Math.max(Ei * Ei - (1 - 1 / r) * (1 + Li * Li / (r * r)), 0));
  }
  const zy = x[1] / (2.5 * H), out = Math.min(1, Math.max(0, (d.rOut * 1.05 - rxz) / (0.25 * d.rOut)));
  const inner = rxz < d.rIn ? 0.5 * Math.max(0, (rxz - 1) / (d.rIn - 1)) ** 2 : 1;
  return { xd: v3.add(v3.mul(rh, ur), v3.mul(ph, ut)), dens: Math.exp(-zy * zy) * out * inner, H, rxz };
}
function gasRel(x = MIS.x, xd = MIS.xd) {
  const g = gasAt(x), none = { v: 0, dir: [0, 0, -1], dens: 0, H: g ? g.H : 0, y: x[1] };
  if (!g) return none;
  const Rs = rainOf(x, xd), Rg = rainOf(x, g.xd), uu = v3.dot(Rs.U, Rg.U);
  const Up = v3.add(Rg.U, v3.mul(Rs.U, uu / (Rs.g + 1) - Rg.g)), v = v3.mul(Up, 1 / (Rs.g * Rg.g - uu)), sp = Math.hypot(...v);
  return { v: sp, dir: sp > 1e-9 ? v3.mul(v, 1 / sp) : [0, 0, -1], dens: g.dens, H: g.H, y: x[1] };
}
/* G8: arah tampak pusat lubang hitam di kerangka wahana (docs/gargantua/rumus-peta-corong.md bagian 4). Foton radial keluar n = r_hat
   (kerangka rain), wahana v: p' = n + v_hat ((gamma - 1)(n . v_hat) - gamma |v|). Kembali p' / |p'| = arah pancar dari citra lubang hitam. */
function bhRadiant(R) {
  const vm = Math.hypot(...R.v); if (vm < 1e-9) return R.rh.slice();
  const vh = v3.mul(R.v, 1 / vm), p = v3.add(R.rh, v3.mul(vh, (R.g - 1) * v3.dot(R.rh, vh) - R.g * vm));
  return v3.norm(p);
}
function misGas() {
  const G = gasRel(), x = MIS.x, rxz = Math.hypot(x[0], x[2]);
  if (G.dens > 0 && rxz > 1e-6 && v3.dot(MIS.xd, [-x[2] / rxz, 0, x[0] / rxz]) > 0) G.dir = bhRadiant(rainOf(MIS.x, MIS.xd));
  return G;
}
```

- Laju gas relatif pada h 0,05, turun 0,1 (acuan): melawan arus 0,455 (10 rs), 0,580 (6), 0,779 (3,2); searah 0,105, 0,109, 0,120. Kerapatan 0 di 16 rs, 0,46 di 10, 0,53 di 6 ke dalam.
- Tumbukan: akumulator += 30 dens min(1; (v/0,4)²) dt (0,5 + acak). Tiap tumbukan memilih segitiga kaca sebanding luas x hadap arah gas; ukuran 0,012 + 0,03 acak min(1,6; v/0,5) m; kerusakan + 0,05 (v/0,5)²%; hentakan + 0,25 min(1,5; v/0,5).
- Garis bara: laju 80 + 700 v m/s, panjang jepit(0,06 laju; 3; 60) m, kotak 300 m dibungkus di sekitar mata, kerapatan min(1; 1,4 dens), jarak dekat 3,2 m kokpit / 1,5 m luar, tebal jepit(tinggi/450; 0,6; 2) px, penguat 2,5, aditif, warna (1 0,42 0,10) ke (1 0,86 0,62).
- Awan debu: kuat 0,55 dens (0,25 + 0,75 min(1; v/0,4)), waktu = jam x (0,3 + 3v), warna (0,05 0,06 0,08) + 0,05 x cahaya piringan, campur premultiplied.
- Guncangan: amp = 0,0035 dens min(1; v/0,5) + 0,006 shake; yaw amp (sin 37,1t + 0,6 sin(61,7t + 1,3)), pitch amp (sin(43,3t + 0,7) + 0,5 sin(71,9t + 2,1)).

Retak kaca (G:954-967):

```glsl
void main() {
  float r = length(vC);
  if (r > 1.0) discard;
  float age = vD.x, seed = vD.y, rc = r * 3.0;
  float flash = 8.0 * exp(-age / 0.04) * exp(-rc * rc * 3.0);
  float ember = 2.0 * exp(-age / 1.2) * exp(-rc * rc * 6.0) + 0.4 * exp(-age / 4.0) * exp(-rc * rc * 12.0);
  float a = atan(vC.y, vC.x) / 6.2831853, nL = 5.0 + floor(seed * 4.0), u = a * nL + seed * 7.0;
  float g = abs(fract(u) - 0.5) * 6.2831853 / nL * r;
  float len = 0.45 + 0.55 * fract(floor(u) * 0.618 + seed * 3.1);
  float crack = (1.0 - smoothstep(0.0, 0.012, g)) * step(r, len) * smoothstep(0.03, 0.08, r);
  crack = max(crack, (1.0 - smoothstep(0.0, 0.01, abs(r - 0.18 - 0.1 * seed))) * step(0.5, fract(u * 0.5)));
  vec3 c = vec3(1.0) * flash + vec3(1.0, 0.45, 0.12) * ember + (uLCol * 0.06 + 0.04) * crack * min(age / 0.3, 1.0);
  o = vec4(c * uEnc, 1.0);
}`;
```
Awan debu (G:1025-1038):

```glsl
void main() {
  vec2 q = vUv * 2.0 - 1.0;
  vec3 d = normalize(vec3(uTanC.x + q.x * uTanHalf * uAsp, uTanC.y + q.y * uTanHalf, -1.0));
  float c = dot(d, uSrc);
  vec3 e1 = normalize(cross(uSrc, abs(uSrc.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0))), e2 = cross(uSrc, e1);
  vec3 pp = d - uSrc * c;
  float s = length(pp), ang = atan(dot(pp, e2), dot(pp, e1));
  float z = c / max(s, 0.03);
  vec3 tq = vec3(cos(ang) * 4.0, sin(ang) * 4.0, z * 0.2 - uTime);
  float n = 0.65 * texture(uNoise, tq * 0.25).r + 0.35 * texture(uNoise, tq * vec3(0.75, 0.75, 0.4) + 0.5).r;
  float m = smoothstep(0.04, 0.3, s) * smoothstep(-0.3, 0.5, c);
  float k = uDust * smoothstep(0.45, 0.85, n) * m;
  o = vec4(uTint * k * uEnc, clamp(k * 0.45, 0.0, 0.6));
}`;
```
Garis bara (verteks) (G:910-935):

```glsl
void main() {
  vec3 h = vec3(pcg3d(uvec3(uint(gl_InstanceID), 11u, 7u))) * (1.0 / 4294967295.0);
  vec3 h2 = vec3(pcg3d(uvec3(uint(gl_InstanceID), 5u, 3u))) * (1.0 / 4294967295.0);
  int c = gl_VertexID % 6;
  float t = (c == 1 || c == 2 || c == 4) ? 1.0 : 0.0;
  float s = (c == 2 || c == 4 || c == 5) ? 1.0 : -1.0;
  vA = 0.0; vS = s; vHeat = h2.z;
  gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
  if (h2.x >= uDens) return;
  vec3 p = uEye + mod((h - 0.5) * uBox + uFlow * uSpeed * (0.7 + 0.6 * h2.y) * uTime + 0.5 * uBox, uBox) - 0.5 * uBox;
  float d = length(p - uEye);
  float f = smoothstep(uNearR, uNearR * 2.5, d) * (1.0 - smoothstep(0.3 * uBox, 0.5 * uBox, d));
  if (f <= 0.0) return;
  vec4 vh = uMV * vec4(p, 1.0), vt = uMV * vec4(p - uFlow * uLen * (0.6 + 0.8 * h.y), 1.0);
  const float ZN = -0.05;
  if (vh.z > ZN && vt.z > ZN) return;
  if (vh.z > ZN) vh = vt + (vh - vt) * ((ZN - vt.z) / (vh.z - vt.z));
  if (vt.z > ZN) vt = vh + (vt - vh) * ((ZN - vh.z) / (vt.z - vh.z));
  vec4 ch = uProj * vh, ct = uProj * vt;
  vec2 sh = ch.xy / ch.w * uRes * 0.5, st = ct.xy / ct.w * uRes * 0.5, dd = st - sh;
  float L = length(dd);
  vec2 n = L > 1e-3 ? vec2(-dd.y, dd.x) / L : vec2(0.0, 1.0);
  vec4 cc = t > 0.5 ? ct : ch;
  gl_Position = cc + vec4(n * s * uPx / (uRes * 0.5) * cc.w, 0.0, 0.0);
  vA = f * mix(1.0, 0.12, t) * clamp(4.0 / max(L, 1.0), 0.25, 1.0);
}`;
```

### 2.5 Relai dan sinyal

- Keluar: T - Gout(r) tetap, Gout = r + 2√r + 2 ln|√r - 1|, dr/dT = 1 - 1/√r. Masuk: T + Hin(r) tetap, Hin = r - 2√r + 2 ln(√r + 1). Acuan Gout(22) = 33,9923, Hin(22) = 16,0967.
- Diagram: tv = T + Hin(r) - r; sinar keluar tv = r + 2 ln|r-1| + C. Zoom = jepit(1,6 r + 1,5; 3; 24,5), dikejar laju 2/s.
- Setelah misi waktu relai maju 3 rs/c per detik nyata. Log baru ditambah bila Δτ ≥ 0,05, atau r berubah 2%, atau ln|r-1| berubah 0,02, atau arah berubah 0,5°.
- Warna faktor frekuensi f: 0 (50 0 0), 0,1 (150 22 12), 0,3 (255 80 50), 0,6 (255 170 90), 1 (255 246 232), 1,6 (185 210 255); terang min(1; f²).

Sinyal (G:2119-2158):

```js
const Gout = (r) => { const s = Math.sqrt(r); return r + 2 * s + 2 * Math.log(Math.abs(s - 1)); };
const Hin = (r) => { const s = Math.sqrt(r); return r - 2 * s + 2 * Math.log(s + 1); };
const REL = { r: 22, fov: 70, k: Math.sqrt(1 - 1.5 / 22), on: true, ff: 3, log: [], Tx: 0, flares: [], rays: [], rayTv: -1e9, zoom: 24, drawn: 0 };
const relArrive = (T, r) => (r <= 1 ? Infinity : r < REL.r ? T - Gout(r) + Gout(REL.r) : T + Hin(r) - Hin(REL.r));
const relZoom = (r) => Math.max(3, Math.min(REL.r + 2.5, 1.6 * r + 1.5));
function relLog(st) {
  const L = REL.log, r = Math.hypot(...st.x), cur = [st.tau, st.T, r, relArrive(st.T, r), ...st.x], q = L[L.length - 2];
  if (q && st.tau - q[0] < 0.05 && Math.abs(r - q[2]) < 0.02 * Math.max(r, 0.02) && (r > 1) === (q[2] > 1)
      && Math.abs(Math.log(Math.abs(r - 1) / Math.abs(q[2] - 1))) < 0.02
      && v3.dot(st.x, [q[4], q[5], q[6]]) > 0.99996 * r * q[2]) L[L.length - 1] = cur;
  else L.push(cur);
}
function relReset() {
  const r = Math.hypot(...MIS.x);
  Object.assign(REL, { log: [[0, 0, r, relArrive(0, r), ...MIS.x]], Tx: 0, flares: [], rays: [], rayTv: -1e9, zoom: relZoom(r) });
}
function relSeen(TR) {
  const L = REL.log, n = L.length;
  if (!n || !(L[0][3] <= TR)) return null;
  if (L[n - 1][3] <= TR) { const q = L[n - 1]; return { tau: q[0], r: q[2], T: q[1], x: q.slice(4, 7), rate: MIS.end ? 0 : 1, done: !!MIS.end }; }
  let lo = 0, hi = n - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (L[m][3] <= TR) lo = m; else hi = m; }
  const a = L[lo], b = L[hi], at = (s) => relArrive(a[1] + (b[1] - a[1]) * s, a[2] + (b[2] - a[2]) * s);
  let s0 = 0, s1 = 1;
  for (let it = 0; it < 60; it++) { const s = 0.5 * (s0 + s1); if (at(s) <= TR) s0 = s; else s1 = s; }
  const dt = Math.max(b[0] - a[0], 1e-12), r = a[2] + (b[2] - a[2]) * s0, g = (b[1] - a[1]) / dt, rd = (b[2] - a[2]) / dt, sq = Math.sqrt(r);
  const dA = r < REL.r || (r <= REL.r && rd < 0) ? g - rd * sq / (sq - 1) : g + rd * sq / (sq + 1);
  return { tau: a[0] + (b[0] - a[0]) * s0, r, T: a[1] + (b[1] - a[1]) * s0, x: [4, 5, 6].map((j) => a[j] + (b[j] - a[j]) * s0), rate: 1 / (Math.max(dA, 1e-300) * REL.k), done: false };
}
function relMsg() {
  const R = rainOf(MIS.x, MIS.xd), r = R.r, sq = Math.sqrt(r), inner = r <= REL.r;
  const TRe = inner ? MIS.T + Hin(r) - Hin(REL.r) : MIS.T - Gout(r) + Gout(REL.r);
  return { clock: TRe * REL.k, rate: (inner ? R.g + R.ur * sq / (sq + 1) : R.g - R.ur * sq / (sq - 1)) * REL.k };
}
function relView() {
  const TR = MIS.T + REL.Tx, S = relSeen(TR), sent = Math.floor(MIS.tau * MIS_T);
  const never = MIS.tauH !== null ? sent - Math.floor(MIS.tauH * MIS_T) : 0, recv = S ? Math.min(sent - never, Math.floor(S.tau * MIS_T)) : 0;
  return { TR, S, sent, never, recv, way: Math.max(0, sent - never - recv) };
}
```
Suar (G:2169-2179):

```js
function flareAt(f, T) {
  const y = T - f.C;
  if (f.r <= 1) {
    if (y >= 0) return { r: 0, hit: true };
    let a = 0, b = 1; for (let i = 0; i < 60; i++) { const m = 0.5 * (a + b); if (Gout(m) > y) a = m; else b = m; }
    return { r: 0.5 * (a + b), hit: false };
  }
  let a = 1, b = Math.max(2, f.r); while (Gout(b) < y) b *= 2;
  for (let i = 0; i < 60; i++) { const m = 0.5 * (a + b); if (Gout(m) < y) a = m; else b = m; }
  return { r: 0.5 * (a + b), hit: false };
}
```

Pandangan relai: kamera di 22 rs, arah (cos el cos az; sin el; cos el sin az), kecepatan orbit melingkar searah piringan L = √(0,5 r²/(r-1,5)); kamera membidik garis bagi pusat dan citra wahana, dikejar 1,5/s, FOV 70.

Citra lensa wahana (G:2203-2264):

```js
function relPlace(rebuild = true) {
  const V = REL.view, ce = Math.cos(V.el), dir = [ce * Math.cos(V.az), Math.sin(V.el), ce * Math.sin(V.az)], pos = v3.mul(dir, REL.r);
  let t = v3.cross([0, -1, 0], dir); if (Math.hypot(...t) < 1e-6) t = [0, 0, 1];
  const L = Math.sqrt(MM * REL.r * REL.r / (REL.r - 3 * MM)), R = rainOf(pos, v3.mul(v3.norm(t), L / REL.r));
  Object.assign(V, { pos, obs: { v: R.v, g: R.g, beta: R.beta }, cur: null, curT: 0, nowT: 0 });
  if (rebuild) Object.assign(V, { imgs: [], li: 0, stack: [], lastIdx: -1 });
}
function rayPhi(r0, psi, re, mode, onStep) {
  const h = r0 * Math.sin(psi), u0 = 1 / r0, ue = 1 / re, uStop = 1 / (1.5 * Math.max(r0, re) + 5), dp = 0.003;
  if (h < 1e-12) return mode === 'in' ? 0 : null;
  let u = u0, w = Math.cos(psi) / h, ph = 0, passed = w < 0;
  const f = (u) => -u + 1.5 * u * u;
  for (let i = 0; i < 40000; i++) {
    const k1w = f(u), k2u = w + k1w * dp / 2, k2w = f(u + w * dp / 2), k3u = w + k2w * dp / 2, k3w = f(u + k2u * dp / 2), k4u = w + k3w * dp, k4w = f(u + k3u * dp);
    const un = u + dp / 6 * (w + 2 * k2u + 2 * k3u + k4u), wn = w + dp / 6 * (k1w + 2 * k2w + 2 * k3w + k4w);
    if (onStep) onStep(u, ph, un, ph + dp);
    if (mode === 'in' && !passed && un >= ue) return ph + dp * (ue - u) / Math.max(un - u, 1e-15);
    if (mode === 'out' && passed && un <= ue) return ph + dp * (u - ue) / Math.max(u - un, 1e-15);
    if (wn < 0 && !passed) {
      passed = true;
      if (mode === 'in') return Math.max(u, un) >= ue * (1 - 1e-6) ? ph + dp * w / Math.max(w - wn, 1e-30) : null;
    }
    u = un; w = wn; ph += dp;
    if (u > 1.0005) return null;
    if (u < uStop && w < 0) return null;
  }
  return null;
}
function imageDir(pR, xe) {
  const r0 = Math.hypot(...pR), re = Math.hypot(...xe); if (re <= 1.0005) return null;
  const er = v3.mul(pR, 1 / r0); let et = v3.sub(xe, v3.mul(er, v3.dot(xe, er)));
  et = Math.hypot(...et) < 1e-9 * re ? v3.norm(v3.cross(er, Math.abs(er[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0])) : v3.norm(et);
  const dphi = Math.acos(Math.max(-1, Math.min(1, v3.dot(er, xe) / re)));
  const u0 = 1 / r0, ue = 1 / re, hOf = (q) => 1 / Math.sqrt(Math.max(q, 1e-12)), E = 1e-6;
  const psiC = Math.asin(Math.min(1, hOf(4 / 27 + u0 ** 3) / r0));
  let a, b, mode;
  if (re >= r0) { a = Math.PI - E; b = psiC + E; mode = 'out'; }
  else if (re >= 1.5) {
    const psiP = Math.asin(Math.min(1, hOf(ue * ue - ue ** 3 + u0 ** 3) / r0)), fP = rayPhi(r0, psiP - E, re, 'in');
    if (fP === null || dphi <= fP) { a = 0; b = psiP - E; mode = 'in'; } else { a = psiP - E; b = psiC + E; mode = 'out'; }
  } else { a = 0; b = psiC - E; mode = 'in'; }
  let psi = 0;
  if (dphi > 1e-9) {
    let lo = a, hi = b;
    for (let i = 0; i < 42; i++) { const mid = (lo + hi) / 2, fm = rayPhi(r0, mid, re, mode); if (fm !== null && fm < dphi) lo = mid; else hi = mid; }
    psi = (lo + hi) / 2;
  }
  let occ = false;
  const d = CONFIG.disk, P = (u, ph) => v3.mul(v3.add(v3.mul(er, Math.cos(ph)), v3.mul(et, Math.sin(ph))), 1 / u);
  if (psi > 0) rayPhi(r0, psi, re, mode, (u, ph, un, phn) => {
    const a = P(u, ph), b = P(un, phn); if (a[1] * b[1] >= 0) return;
    const t = a[1] / (a[1] - b[1]), rc = Math.hypot(a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t);
    if (rc > d.rIn && rc < d.rOut) occ = true;
  });
  else if (xe[1] * pR[1] < 0) { const t = pR[1] / (pR[1] - xe[1]), rc = Math.hypot(pR[0] + (xe[0] - pR[0]) * t, pR[2] + (xe[2] - pR[2]) * t); occ = rc > d.rIn && rc < d.rOut; }
  return { vel0: v3.add(v3.mul(er, -Math.cos(psi)), v3.mul(et, Math.sin(psi))), psi, dphi, occ };
}
```
Balikan aberasi (G:2290-2296):

```js
function relImage(xe) {
  const V = REL.view, I = V && imageDir(V.pos, xe); if (!I) return null;
  const rh = v3.norm(V.pos), be = V.obs.beta, c = v3.dot(rh, I.vel0), k = be * c + Math.sqrt(Math.max(be * be * c * c - be * be + 1, 0));
  const nr = v3.norm(v3.sub(v3.mul(rh, be), v3.mul(I.vel0, k))), v = V.obs.v, g = V.obs.g;
  const np = v3.norm(v3.add(nr, v3.mul(v, -g + g * g / (g + 1) * v3.dot(v, nr))));
  return { d: v3.mul(np, -1), occ: I.occ, vel0: I.vel0 };
}
```

### 2.6 Peta corong

z(r) = 2√r, jarak wajar ke singularitas l(r) = √(r(r+1)) + asinh √r. Basis bidang: e1 = arah awal, n = L/|L| (jatuh radial: e1 x atas), e2 = n x e1. Azimut pandang = φ wahana - 0,6, dikejar 1,5/s. Kisi 10 cincin rata dalam z (r = (k/10 x zTop/2)²) dan 12 jari-jari. Cincin penting 1, 1,5, 3, 22.

### 2.7 Tesseract

r0 22, lintang 30°: rh0 = (0,8660 0,5 0), e1 = (-0,5 0,8660 0), e2 = (0 0 1). θ̂(ψ) = e1 cos ψ + e2 sin ψ. Arah gerbang (-0,65881; -0,73829; -0,14454), jari-jari 0,6, toleransi 5°. L = 2(1-δ), ur = -√(1 - (1-1/22)(1+L²/484)), x = 22 rh0, xd = ur rh0 + θ̂ L/22. Tiap δ dibagi 10 menambah sekitar 186° sapuan. Rentang δ: -0,5..1, tidak bisa lebih dekat dari 1e-12.

Solusi yang mengenai gerbang (dicari dengan kode sumber, ψ = 25°): δ = 10^-0,54 sampai -0,56 (d sekitar 17,4°), 10^-2,28 sampai -2,32 (δ 5e-3, d 24,489°), 10^-4,20 sampai -4,24, 10^-6,14 sampai -6,18. Bidikan awal δ 0,01, ψ 0.

Lintasan acuan (G:2317-2334):

```js
function tesRef(a) {
  const s = tesInit(a), th = tesTh(a.psi), P = [], st = { x: s.x, xd: s.xd, tau: 0, T: 0 };
  let gate = null, horizon = null, prevR = TES.r0, sweep = 0, prevA = 0;
  const push = (q) => {
    const ang = Math.atan2(v3.dot(q.x, th), v3.dot(q.x, TES.rh0)); let d = ang - prevA;
    if (d > Math.PI) d -= 2 * Math.PI; else if (d < -Math.PI) d += 2 * Math.PI;
    sweep += d; prevA = ang; P.push(q.tau, q.T, q.x[0], q.x[1], q.x[2], q.xd[0], q.xd[1], q.xd[2], sweep);
    const r = Math.hypot(...q.x);
    if (!gate && r <= TES.rg && prevR > TES.rg) gate = { tau: q.tau, i: P.length / TES.stride - 1, dir: v3.norm(q.x), sweep: sweep * 180 / Math.PI };
    prevR = r;
  };
  push(st); st.log = push; st.onHorizon = (t) => { horizon = t; };
  let res = null; for (let k = 0; !res && k < 6000 && st.tau < 1500; k++) res = misAdvance(st, 0.5, 4000);
  const n = P.length / TES.stride, nrm = v3.norm(v3.cross(TES.rh0, th));
  const err = gate ? Math.acos(Math.max(-1, Math.min(1, v3.dot(gate.dir, TES.gate)))) * 180 / Math.PI : null;
  return { a: { ...a }, P: new Float64Array(P), n, end: res ? res.kind : 'escape', rc: res && res.rc, tauEnd: st.tau, horizon, gate, err,
    hit: err !== null && err <= TES.tol, out: Math.asin(Math.min(1, Math.abs(v3.dot(TES.gate, nrm)))) * 180 / Math.PI, th };
}
```
Mengikuti lintasan (G:2363-2382):

```js
function tesFollow(dtau, onHorizon) {
  const T5 = MIS.tes, R = T5.ref, gateHit = R.hit && !T5.gateDone && MIS.tau + dtau >= R.gate.tau;
  const tau = gateHit ? R.gate.tau : MIS.tau + dtau;
  while (T5.i + 1 < R.n && R.P[(T5.i + 1) * TES.stride] <= tau) { T5.i++; relLog(tesState(R, T5.i)); }
  if (R.horizon !== null && MIS.tauH === null && tau >= R.horizon && onHorizon) onHorizon(R.horizon);
  const set = (q) => { MIS.x = q.x; MIS.xd = q.xd; MIS.T = q.T; MIS.tau = q.tau; };
  if (R.gate && !T5.gateDone && tau >= R.gate.tau) {
    T5.gateDone = true;
    if (R.hit) { T5.i = R.gate.i; set(tesState(R, T5.i)); return { kind: 'tesseract' }; }
    T5.miss = R.err; toast(txt('Missed the tesseract gate by {e} degrees. The path continues to the singularity.').replace('{e}', fmtN(R.err, 1)), 5);
  }
  if (T5.i + 1 >= R.n || tau >= R.tauEnd) { set(tesState(R, R.n - 1)); return { kind: R.end === 'singularity' || R.end === 'disk' ? R.end : 'escape', rc: R.rc }; }
  const a = tesState(R, T5.i), b = tesState(R, T5.i + 1), h = b.tau - a.tau, s = Math.max(0, Math.min(1, (tau - a.tau) / h));
  const s2 = s * s, s3 = s2 * s, H = [2 * s3 - 3 * s2 + 1, s3 - 2 * s2 + s, -2 * s3 + 3 * s2, s3 - s2];
  const dH = [(6 * s2 - 6 * s) / h, 3 * s2 - 4 * s + 1, (-6 * s2 + 6 * s) / h, 3 * s2 - 2 * s];
  const x = [0, 1, 2].map((j) => H[0] * a.x[j] + H[1] * h * a.xd[j] + H[2] * b.x[j] + H[3] * h * b.xd[j]);
  const xd = [0, 1, 2].map((j) => dH[0] * a.x[j] + dH[1] * a.xd[j] + dH[2] * b.x[j] + dH[3] * b.xd[j]);
  set({ x, xd, T: a.T + (b.T - a.T) * s, tau });
  return null;
}
```

Hiperkubus: titik (±1)⁴; putar bidang xw 0,31t, yw 0,23t, zw 0,17t; skala k = 1,6/(3 - w); lalu putar xz 0,09t + 0,6 dan yz 0,32; kamera di jarak D = 7 - min(2,2; 0,18t); fokus 0,42 x sisi pendek. Rusuk w < 0 jingga (255 170 80), lainnya biru (185 215 255). Kisi 3x3x3 berjarak 4,2, skala 0,55, alfa 0,16; hiperkubus dalam skala 0,45. Kilat putih 1,2 s, muncul 2,5 s, teks mulai 1,5 s, kartu 10 s.

### 2.8 Kokpit dan layar

- Kepala: x = sudut - sasaran; e = exp(-14 h); w = (v + 14x)h; sudut = sasaran + (x+w)e; v = (v - 14w)e; h maks 0,05. Mata = leher + 0,12 atas + 0,10 depan; leher = mata model + (0; -0,12; +0,10).
- Kamera luar: sudut dasar atan2(0,19 d; d + 6), jarak ke titik bidik tetap. Bidang dekat 0,5 m luar, 0,04 m kokpit, jauh 4.000 m.
- Skema kolom MFD: kanvas 528 x 352 per layar, latar #04101a, judul #7fd4ff, teks #d6eef8, redup #4f7486, peringatan #ff6a50, aksen #f0a45a.
- HUD: warna (110 230 255), tangga pitch panjang setengah 0,06 rad (garis nol 0,132), putus-putus di bawah nol, pita arah ±30° tanda tiap 5° angka tiap 15°, 000 = arah putaran piringan. Pusat lubang hitam = -bhRadiant: p = r̂ + v̂((γ-1)(r̂.v̂) - γ|v|), dinormalkan.
- Kaca: Fresnel 0,04 + 0,96(1-n.v)⁵; kilap 40; dari kokpit kaca tidak digambar. Lambung: difus + 0,12 kilap 24.

Cahaya lewat kanopi GX-01 (G:794-815):

```glsl
float gxCanopy(vec3 p, vec3 L) {
  vec2 q0 = vec2(p.x / 1.45, (p.y - 0.6) / 1.5), d = vec2(L.x / 1.45, L.y / 1.5);
  float a = dot(d, d); if (a < 1e-6) return 0.0;
  float b = dot(q0, d), c = dot(q0, q0) - 1.0, disc = b * b - a * c;
  float t = disc > 0.0 ? max((-b + sqrt(disc)) / a, 0.0) : 0.0;
  vec3 e = p + L * t;
  float k = smoothstep(-0.55, -0.35, e.y) * smoothstep(-15.0, -14.8, e.z) * (1.0 - smoothstep(-11.1, -10.9, e.z));
  k *= smoothstep(0.03, 0.06, abs(e.z + 13.6)) * smoothstep(0.03, 0.06, abs(e.z + 11.0));
  vec2 eq = vec2(e.x / 1.45, (e.y - 0.6) / 1.5); float th = dot(eq, eq) > 1e-8 ? atan(eq.y, eq.x) : 0.0;
  for (int i = 0; i < 6; i++) {
    float cth = i == 0 ? -0.628 : i == 1 ? 0.262 : i == 2 ? 1.335 : i == 3 ? 1.806 : i == 4 ? 2.880 : -2.513;
    float dth = abs(atan(sin(th - cth), cos(th - cth)));
    k *= 0.15 + 0.85 * smoothstep(0.025, 0.05, dth);
  }
  if (p.y < 0.70 && L.y > 1e-3) {
    float tg = (0.71 - p.y) / L.y; vec3 g = p + L * tg;
    if (tg < t && abs(g.x) < 1.0 && g.z > -14.55 && g.z < -14.05) k *= 0.08;
  }
  return k * 0.9;
}
```

### 2.9 Kamera rangefinder

- Aperture 1,4 1,7 2 2,4 2,8 3,4 4 4,8 5,6 6,7 8 9,5 11 13 16. Rana 1/4000 sampai 1/2 lalu 1 2 4 8 B. ISO 100 sampai 12.800 per sepertiga.
- EV100 = log2(N²/t) - log2(ISO/100). Pengali gambar = 2^(EV0 - EV). Meter EV = EV0 + log2(L/key), Gargantua EV0 10 dan key 0,7.
- P: t = 1/maks(60; f); N = √(t 2^sasaran) dibulatkan ke tabel dan dijepit; t dihitung ulang. t dijepit 1/4000..8 s; video t ≤ 1/fps.
- FOV vertikal foto bila layar ≥ 3:2: 2 atan(12/f); selain itu 2 atan(18/f/aspek). Jendela bidik: tan 34° x 0,72/perbesaran, setengah lebar.
- CoC (mm) = f²/(N(s-f)) |d-s|/d x 1000, f dalam m. Hiperfokal f²/(N 0,03 mm) + f. Dekat s(H-f)/(H+s-2f), jauh s(H-f)/(H-s).
- Patch: setengah ukuran 0,035 x 0,026 lebar jendela, gambar kedua 0,58 + 0,58 dikali (1,07 1 0,74), geser 0,05 (1/d - 1/s) rad.
- Bilah: peta konsentris Shirley dari Halton basis 5 dan 7, 9 bilah, bulat = 1 - log2(N/Nmin)/2,5. Sub-piksel Halton 2 dan 3.
- Jumlah subframe = maks(dasar; min(8 dasar; 512; 0,15 D²); min(256; 120 t)).
- Getar: yaw = 0,00055 (sin 53,4τ + 0,6 sin 38,3τ) + 0,0016 min(1; τ/1,5) sin 2,2τ, pitch 47,1 dan 0,7 kali ayunan, fase acak.
- Di Gargantua lensa tipis untuk adegan tak hingga: arah sinar digeser (jx, jy) x 2 tan(fov/2)/tinggi - (ax, ay)/s (G:3827).

### 2.10 Efek akhir dan bentuk wahana

- Urutan: adegan HDR, awan debu, wahana, garis bara, retak; ambang bloom (ambang/eksposur otomatis), empat tingkat perkecil + blur Gauss 9 tap; garis dari tingkat 2; komposit.
- Komposit: c = adegan + 0,9 bloom + 0,25 garis x (0,9 0,95 1); c = ACES(c x eksposur x AE x (1 - 0,06 Kelam) x wb); Kelam: campur 0,92 dengan luminans; vinyet (0,4 + 0,15 Kelam); gamma; butiran.
- Lutut bloom: k = l - ambang; k < 0,5 maka maks(k + 0,5; 0)²/2.
- White balance: Helland (POST:14-22) ke linear 2,2, pengali = 6.500 K / suhu, dinormalkan ke luminans tetap, hijau x (1 - 0,1 tint).
- PR-11: cincin badan [z, lebar, tinggi, pusat y] = -9 0,3 0,3 -0,1; -7,2 1 0,75 -0,02; -5 2,2 1,15 0,1; -1,5 3,4 1,7 0,2; 2 4,4 1,8 0,15; 5,5 4,4 1,8 0,15; 7 3,6 1,5 0,1. Pod di x ±5,5 [z, lebar, tinggi] = -8,4 0,25 0,25; -7 1 0,9; -4,4 1,9 1,7; -1,6 2,6 2,2; 2,4 2,8 2,3; 4,6 2,2 1,9. Nosel (±5,5 -0,1 5,47 r 0,7) dan (±2 0,3 10,05 r 0,5). Kipas (±5,5 -1,3 -1,2) dan (±5,5 -1,3 3,6) r 0,62. Kaki (0 -5,6), (±5,5 1,5), tapak y -3. Pintu kiri (-2,35 -1,3 -4,6). Mata (0 0,68 -2,6). Warna krem (0,62 0,60 0,56), salem (0,66 0,36 0,30), karat (0,55 0,32 0,14).
- GX-01: nosel (±1,1; -0,25 dan 1,05; 12,82) r 0,45; kipas (±3,7 -1,55 -3) dan (±2,3 -1,95 8) r 0,9. Kaki dibangun `KESTREL.buildV3` (di luar cakupan).

## 3. Data

### 3.1 `SCEN` (G:1805-1826), tahap misi

Field: `name` dan `info` teks kunci Inggris; `skim` arah susur (+1 searah gas, -1 melawan); `E` energi per massa di tak hingga (tanpa satuan, 1 = datang dari diam jauh); `L` momentum sudut per massa (rs c, kritis 2); `inc` kemiringan bidang orbit (derajat); `psi0` sudut awal di bidang orbit (derajat); `circ` jari-jari orbit melingkar awal (rs); `aim` benar = tesseract; `dv` anggaran delta-v (c); `lock` sikap awal.

| Kunci | Nama Indonesia | Nama Inggris | E | L | inc | psi0 | dv | lock |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| skim | Susur piringan, melawan arus | Skim the disk, against the flow | orbit | -1 | 0 | 0 | 0,3 | track |
| skimPro | Susur piringan, searah arus | Skim the disk, with the flow | orbit | +1 | 0 | 0 | 0,3 | track |
| polar | Lurus lewat kutub | Straight in over the pole | 1 | 0 | - | - | 0,03 | centre |
| drip | Dilepas diam di 22 rs | Released at rest at 22 rs | √(21/22) | 0 | - | - | 0,03 | centre |
| fast | Datang cepat (E = 1,3) | Fast arrival (E = 1.3) | 1,3 | 0 | - | - | 0,03 | centre |
| slant | Miring, lewat celah dalam | Slanted, through the inner gap | 1 | 1,6 | 35 | 57,5 | 0,03 | centre |
| whirl | Berputar di 2 rs (zoom-whirl) | Whirl at 2 rs (zoom-whirl) | 1 | 2(1-2e-6) | 70 | 30 | 0,02 | level |
| near | Nyaris lolos (lolos kecuali direm) | Near miss (escapes unless you brake) | 1 | 2,05 | 60 | 28 | 0,04 | level |
| unstable | Orbit tak stabil di 2,4 rs | Unstable orbit at 2.4 rs | circ 2,4 | orbit | 90 | 90 | 0,03 | level |
| tesseract | Bidik tesseract (fiksi) | Aim for the tesseract (fiction) | 1 | 2(1-δ) | ψ bidik | - | 0 | level |

Untuk skim kolom L berisi `skim`. Teks `info` Indonesia ada di kamus G:1086-1089, 1129, 1154, 1161, 1197-1198, 1293.

Empat langkah misi di panel kaca (G:2760): Berangkat dari 22 rs (τ > 0), Di bawah ISCO 3 rs (pernah r < 3), Lewat horizon 1 rs (`tauH` terisi), Sampai di singularitas / Lolos / Masuk tesseract.

### 3.2 `MIS` keadaan misi (G:1832-1835)

| Field | Arti | Satuan |
| --- | --- | --- |
| on, sc | misi jalan, kunci skenario | - |
| x, xd | posisi, dx/dτ | rs, c |
| tau, T | waktu wajar, waktu Painlevé-Gullstrand | rs/c |
| tauH | waktu wajar saat lewat horizon atau null | rs/c |
| att {f, r, u}, lock | basis sikap, mode sikap | vektor satuan |
| warp | indeks `WARPS` (1, 4, 16, 0,25) | - |
| chase, orb {yaw, pitch} | jarak dan putaran kamera luar | m, rad |
| dvUsed, dvMax, vMax | delta-v terpakai, anggaran, laju tertinggi | c |
| end {kind, tau, r, rc} | akhir: singularity, disk, escape, glass, tesseract | rs |
| hist | [tau, r, x, y, z], maks 900 lalu dijarangkan separuh | rs/c, rs |
| pred {kind, dTau, horizon, pts} | prakiraan; pts [tau, r, x, y, z] | rs/c, rs |
| thr, keys | dorongan (maju, kanan, atas) -1/0/1, tombol ditahan | - |
| ap {on, dir, h, vin} | autopilot: arah, tinggi, laju turun | -, r, c |
| look {yaw, pitch} | arah pandang relatif lintasan (awal pitch -0,12, yaw ±0,62) | rad |
| gas {v, dir, dens, H, y} | gas relatif wahana | c, vektor, 0..1, rs, rs |
| imps {p, n, t0, seed, size} | retak kaca, maks 96 | m, s |
| hits, glass, shake, clock, hitAcc | jumlah tumbukan, kerusakan, hentakan, jam nyata misi, akumulator | -, %, 0..1, s, - |
| tes {aim {delta, psi}, ref, locked, i, gateDone, miss, cool, dirty} | keadaan bidikan tesseract | -, derajat |

`predT`, `fade` internal; `fade` tidak dipakai.

### 3.3 Struktur lain

- `REL` (G:2121): r 22, fov 70, k, ff 3, log [tau, T, r, waktu tiba, x, y, z], Tx tambahan waktu relai setelah misi, flares {tau, T, r, C, tv, arr, x, seen}, rays {r, tv}, zoom, view {az, el, pos, obs, look, manual, aim, imgs, cur, now, stack}.
- `TES` (G:2304): r0, lat, rg, tol, psiG, phiG, gate, rh0, e1, e2, stride 9; `ref.P` per langkah [tau, T, x3, xd3, sapuan rad]; `ref.gate` {tau, i, dir, sweep derajat}; `ref.err` derajat; `ref.hit`.
- `CONFIG.presets` (G:130): steps, stepK, octaves (3/4/5/5), scale, parts (400/900/1.600/2.500), dust (1/2/2/3), aa (0/2/4/4).
- `CONFIG.post`: exposure 1, bloom 0,9, streak 0,25, grain 0,35, threshold 1, vignette 0,4, wbK 6.500, wbTint 0. `flowPeriod` 30, `timeScale` 3, `maxDPR` 2.
- `MILLAR.ORBITS`: near {r 13, inc 6}, film {r 4, inc 0}; `rad` 0,06; `ph0` 2,25.
- `MFD.PAGES` (G:2543): [TRAJECTORY, GRAVITY WELL], [FLIGHT DATA], [MANEUVER, ENVIRONMENT], [RELAY LINK], [SYSTEMS].
- `FLEET.info` (ARM:11): id, name, short, crew, size {L, W, H} m, thumb, callsign.
- Data model wahana (`window.__GX01` atau `__SHIPDATA`): n verteks, scale 0,001 (posisi int16 mm), pos, nrm int8, col uint8, mat uint8, nStatic, parts {pivot, start, count}, eye, screens {c, w, h, n, up, u0, u1}, hud, panels, labels, ind, decals, chase, aim, bbox. Material: 0 lambung, 1 kaca, 2 panel, 3 lampu, 4 logam, 5 karet, 6 kain, 7 plastik, 10-17 indikator.
- GX-01 kokpit (m): layar depan 0,66 x 0,44 di (-0,73 / 0 / 0,73; 0,3725; -14,111) miring 30°; layar samping 0,33 x 0,22 di (±0,998 0,331 -13,449); HUD 0,68 x 0,34 di (0 0,93 -14,22) miring 15°; panel kaca di (±0,78 0,92 -13,9); tongkat (1 0,12 -12,62), tuas (-1 0,12 -12,62).
- KS-07 kokpit: mata (0 0,68 -1,15), layar 0,30 x 0,24 di (±0,47 0,109 -2,307) dan 0,36 x 0,30 di (0 0,095 -2,337); kamera luar (0 2,95 15,71) bidik (0 0 -2,36). PR-11: mata (0 0,68 -2,6), layar sama digeser z -1,45, kamera luar (0 5,18 27,64) bidik (0 0 -4,15). Saat misi jarak kamera luar tetap 40 m untuk semua wahana.
- Kunci simpanan: `lazarus.lang`, `lazarus.ship`, `lazarus.camera`, dan `gargantua.` + `millar`, `mood2`, `dustK`, `boxes`, `mobView`, `sound`, `music`, `musicVol`, `photoKind`, `panelTab`, `panelOpen`, `helpTab`.
- Warna UI: aksen #e8b765, teks #d9dde3, redup #8b929c, panel rgba(12 14 18 0,72), garis putih 10%, sudut 8 px, huruf mono 12 px.

### 3.4 Tombol

Bebas: 1-4 sudut pandang, Space jeda, R atur ulang, F kamera, V wahana, Q kualitas, N suasana, P efek, U suara, J musik, H sembunyi, ` panel, ? bantuan, Esc keluar wahana. Misi: W S A D R F dorong (autopilot: R/F tinggi, W/S turun), Shift mesin utama, X sikap, O autopilot, E suar, M relai, Z waktu, V luar / kokpit / relai, Enter kunci bidikan atau terbang lagi, Esc akhiri. Kamera: klik kiri / Enter rana, roda fokus, klik tengah AF, Shift + roda atau , . aperture, [ ] rana, - = ISO, Shift - = kompensasi, M mode, 1-6 lensa, Tab video, V tampilan, klik kanan tahan kunci eksposur, H HUD, ` panel.

## 4. Cakupan baca

| Berkas | Baris dibaca penuh | Dibaca cepat |
| --- | --- | --- |
| experiences/gargantua/index.html (4.441) | 1-1054 dan 1355-4441 | 1055-1354 kamus terjemahan (dilihat semua, tidak diperiksa kata per kata) |
| shared/camera.js (741) | 1-741 | CSS panel 453-474 |
| shared/armada.js (110) | 1-110 | tidak ada |
| shared/petrel.js (210) | 1-210 | tidak ada |
| shared/gamepad.js (74) | 1-74 | tidak ada |
| shared/music.js (49) | 1-49 | tidak ada |
| shared/post.js (211) | 1-211 | tidak ada |

Di luar permintaan, dibuka sebagian: kestrel.js 587-686 (detail panel), ui.css baris token warna, ui.js, dan metadata tiga data wahana. Tidak dibaca: kestrel.js sisanya (bentuk `buildV3`, `buildV5`, kokpit v5), vr.js, prof.js, `detail.html`, dan dokumen rencana di `docs/gargantua`. Angka acuan di 2.1, 2.3, 2.4, dan 2.7 berasal dari menjalankan fungsi sumber di Node, bukan dari tampilan di layar.
