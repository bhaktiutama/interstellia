# Copper Corn Station, bagian 7: baris 20264 sampai 23603

Isi: sisa air mancur Coriolis, mesin ladang, hutan, motor, mobil yang dikemudikan, Ekspres Skyway, Lingkar Nol-G, penumpang rel, bus kota.
Tanda (luar) = konstanta atau fungsi di luar bagian ini, dibuka khusus supaya rumus di sini lengkap.
Satuan: meter, detik, radian. R = 1000, L = 8000, HALF_L = 4000, g = 9,81, OMEGA = sqrt(g/R) = 0,0990454 rad/s (63,437 s per putaran), CIRC = 6283,185, SKY_S = 3141,593, ART = 241,661, ART_Z = 250, mata 1,7.
Kolom "untuk game": sekarang = masuk duplikat peta pertama; nanti = setelah peta dan jalan kaki beres; tidak = khusus browser.

## 1. Tabel fitur

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Air mancur: kolam batu | Dinding luar r 4,8 bawah / 4,6 atas, dalam r 4,2, tinggi 0,55; tiang tengah r 0,7 ke 0,5 tinggi 0,9; air r 4,2 di y 0,42; plakat 0,9 x 1,1 x 0,12 di z +5,6 | blok 20177 (luar), G | sekarang | Penanda pusat kota, mudah dibuat di Blender |
| Air mancur: 9 semburan tetes | 1 tengah v0 10, nosel 0,9; 8 tepi di r 2,6, v0 6, nosel 0,45; 3600 tetes (400 per semburan) | FOUNT.mesh 20202-20265 | sekarang | Bukti fisika Coriolis yang terlihat |
| Air mancur: kolom air utuh | Pita 32 ruas, sampai 96% waktu puncak, lebar ~ 1/akar(laju) | FOUNT.column 20270-20324 | sekarang | Membuat semburan padat, satu draw |
| Air mancur: titik jatuh dan percik | 280 percik tengah + 95 x 8 tepi = 1040; naik 0,1-0,4 m; umur 0,29-0,57 s | FOUNT.land 20326, FOUNT.splash 20333-20391 | sekarang | GPUParticles atau shader |
| Air mancur: riak, riak hujan, kaustik, dasar ubin | Cakram r 4,2 di y 0,425; ubin 0,5 m, dalam 0,4 m; 3 cincin per titik | FOUNT.ripple 20393-20485 | sekarang | Satu shader air kolam |
| Air mancur: kabut | 40 sprite, umur 5-9 s, alfa maks 0,045 | FOUNT.mist 20487-20536 | nanti | Pemanis |
| Air mancur: batas gambar | Semua bagian hilang di atas 250 m dari mata | CLIP_AWAY di tiap shader | sekarang | Jadikan visibility range |
| Plakat fakta air mancur | Teks FOUNT_TEXT, {s10} = 1,37 m dan {s6} = 0,30 m, plakat di (S, Z + 6,4) | 20537-20545 | sekarang | Isi edukasi, tinggal salin |
| Titik pindah: air mancur, hutan | SPOTS.fountain (za + 12, heading 180, pitch 8); SPOTS.forest di jalan setapak tengah hutan za 4600 | 20539-20541 | sekarang | Uji dan peta M |
| Siklus tanam gandum | 1 siklus 96 jam stasiun; fase per petak f.per | farmStage 20617, uCropT 20620, wheatStage (luar 2837) | sekarang | Inti gim tanam sampai panen |
| Mesin panen | Petak gandum fase 0,72-0,82; 2,2 m/s; badan 3,0 x 2,4 x 6,5, header 6,4 m | FARM.harvester 20564, updateFarm 20619 | sekarang | Hidupkan ladang; model baru dari Blender |
| Traktor bajak dan semprot | Petak plow, atau soy dengan per < 0,3; 3,0 m/s; satu model yang sama | FARM.tractor 20572 | sekarang | Pisahkan jadi dua alat di Blender |
| Jam kerja mesin | 6,5 < jam < 18,5, hujan < 0,3; maks 10 mesin, radius 900 m, pilih ulang 3 s | updateFarm 20621-20637 | sekarang | Murah |
| Debu mesin | Maks 400; 14/s panen, 8/s traktor; umur 4-7 s; naik 0,45 m/s, angin x 0,8 | 20583-20615, 20654-20664 | sekarang | GPUParticles3D |
| Hutan lebat: pakis dan semak | Kisi 2,6 m, geser +-1,1, simpan 60%; kartu 3 silang 1,3 x 1,0; radius 60 m, maks 3000 | FOREST.list / mesh 20673-20741, updateForest 20748 | sekarang | MultiMesh; model pakis baru |
| Hutan: kabut hijau | k mendekati 1 dengan laju 0,8/s; densitas kabut x (1 + 1,4 k); warna lerp 0,22 k ke (0,30 0,40 0,30) | updateForest 20748-20751 | sekarang | Environment atau FogVolume |
| Preset jarak hutan, rumput, interior maya | fernR [60 50 40 28 0]; MEADOW.nearR [18 15 12 9 7], midR [60 50 38 26 0]; forestLod [70 60 45 35 25] | applyForestPreset 20744, applyInteriorPreset 20742 | sekarang | Dasar menu grafis GTX 1060 |
| Motor: model | Café racer dari data Moto Guzzi V-twin, CC-BY-4.0 (Alexios Apokaukos), sekitar 52.200 segitiga; cadangan dari primitif | motoLoadGLB 20903, motoBuildGLB 20916, cadangan 20805-20898 | sekarang | Model pihak ketiga: buat sendiri di Blender atau cantumkan kredit |
| Motor: naik, turun, parkir | C; bila motor jauh (> 4 m) ia datang ke pemain; turun hanya di bawah 2,8 m/s; miring parkir -0,1 rad | motoMount / motoDismount (luar 8141-8184) | sekarang | Kendaraan pertama |
| Motor: gerak | stepMoto: puncak 16,9 m/s, sport 42,3, mundur 1,6 | (luar 8042-8139) | sekarang | Lihat rumus 2.4 |
| Motor: roda depan, pengendara, standar | Sudut setang dari laju belok; tangan ikut setang; kaki dan sepatu saat dikendarai; badan + helm hanya bayangan | motoVisual 21001 | sekarang | Pisah node: badan, depan, standar, pengendara |
| Motor: dial speedometer | 0-200 km/h dalam 270 derajat, merah mulai 160, gigi, lampu utama, titik sport; gambar ulang 10 kali/s | drawDial 21034 | nanti | SubViewport atau jarum mesh |
| Dasbor digital cadangan | Takometer 24 batang (11.000 rpm), km/h, gigi, jam, berat terasa g | drawDash 21058 | tidak | Hanya bila model motor gagal dimuat |
| Motor dan mobil: lampu | Depan (1,1 + 3,2 malam), belakang, rem menyala bila acc < -1,5; sorot ke tanah malam hari | motoVisual 21017-21030 | sekarang | SpotLight3D |
| Motor: suara mesin | Gergaji + kotak + LFO, dentum V-twin tidak rata; angin | motoAudio 21085 | nanti | Ganti rekaman atau sintesis per gigi |
| Suara starter, klakson, benturan | Starter 160 ke 230 Hz 0,55 s; klakson 415 + 498 Hz 0,42 s; dentum 90 ke 38 Hz | 21106, 21114, 21122 | nanti | Efek pendek |
| Gerak kepala | Tingkat mati / halus / normal (0, 0,5, 1), disimpan | cycleBob 21134 | sekarang | Pengaturan kenyamanan |
| Mengemudi mobil parkir | E dalam 2,8 m dan menghadap mobil (< 60 derajat bila lebih dari 1 m); semua jenis kecuali bus | CAR36.nearest 21341, carBoard 21355 | nanti | Menunggu mobil Blender dengan interior |
| Mobil: fisika | stepMoto dengan parameter mobil: 33,4 m/s (120 km/h), sport 50 (180), mundur 4,2 | carBoard 21372 | nanti | Kode sama dengan motor |
| Mobil: keluar dan parkir | Di bawah 2,8 m/s, lewat kanan, bila terhalang kiri; mobil tetap di tempat berhenti dengan kolider baru | carLeave 21383, carExit 21398 | nanti | Mobil jadi objek tetap |
| Mobil: kabin | Lantai, dasbor, konsol, pilar A/B/C, plafon, jok, setir putar 2,4 x steer, dial | 21233-21256, C.wheel 21328 | nanti | Dimodel ulang di Blender |
| Mobil: spion asli | Kamera belakang 640 x 224, 21 derajat, 900 m, tiap 4 frame, 3 preset atas | CAR36.mir 21300-21326 | nanti | SubViewport 15 Hz, mahal di GTX 1060 |
| Mobil: hujan di kaca depan | Dua lapis tetes, sel 1,1 cm dan 2,6 cm, merambat naik saat melaju | C.rainMat 21166, rainStep 21305 | nanti | Shader siap salin |
| Mobil: kamera belakang | V; tinggi ct + 0,6, jarak 5,2 + T.h | carCamera 21414 | nanti | SpringArm3D |
| Ekspres Skyway: rel layang | Rel lurus za 325-7675 di s 3152,59; atas balok 12 m; balok 1,2 x 1,1; 126 tiang | RAIL37.lines.sx 21622-21682 | sekarang | Bagian siluet peta |
| Ekspres: tabung kaca dan rusuk | r 2,7, pusat y 13,8; ruas <= 100 m (74 ruas), rusuk tiap 25 m; digambar 350 m dari kamera | L.tubeWin 21668 | sekarang | MultiMesh + visibility range |
| Ekspres: lampu pemandu | Garis 5 m, menyala di depan kendaraan | R37_GUIDE 21557 | sekarang | Shader pendek, dampak besar |
| Ekspres: tiga stasiun | Skyway A za 375, Tengah 3875, B 7625; aula 88 m, peron 86 m di y 12,45 | 21687-21768 | sekarang | Bangunan utama Skyway |
| Stasiun: pintu peron, lampu tekanan, papan nama | 6 pintu; hijau = tertutup, jingga = kereta di peron; atlas 5 nama | L.stDoor, lampM, R37M.sign 21602 | sekarang | Hidupkan stasiun |
| Stasiun: lift kaca | 7 detik, smoothstep, naik 12,45 m (Lingkar 15,49) | R37_TLIFT 21469, railRideStep 22276 | sekarang | Akses ke peron |
| Pelataran dan parkir stasiun | Pelataran, 2 baris petak 2,6 x 5, lorong 6 m, zebra, tonggak, lampu, rambu P, rak sepeda | STA40 21772-21830, data (luar 4698) | sekarang | Bagian tata letak peta |
| Kereta Ekspres: badan | 3 gerbong 25 m, sela 1 m, ujung panorama 2,2 m; penampang loft; 48 kursi | 21837-22109 | sekarang | Model Blender dari profil di bagian 3 |
| Kereta: interior | Lantai kaca 6 m di lounge, rak bagasi, meja, layar, gantungan, dasbor ujung, gangway | 21891-22092 | nanti | Berat; buat setelah luar jadi |
| Kereta: pintu antargerbong | Terbuka bila pemain < 2,3 m; geser 0,88 m | L.gwDoor 22141 | nanti | Butuh berjalan di kabin |
| Kereta: kursi putar | Semua kursi berbalik ke arah gerak saat berangkat | L.turnSeats 22103 | nanti | Putar MultiMesh |
| Kereta: jalan sendiri | A, Tengah, B, Tengah, A ...; dwell 22 s; a 1,5; 100 m/s (360 km/h) | L.step 22113 | sekarang | Latar hidup |
| Kereta: perjalanan pemain | Ekspres atau lambat; fase up, wait, board, ride, arrive, down | r37Start 22252, railRideStep 22273 | nanti | Setelah model dan stasiun |
| Layar pilih tujuan stasiun | E di kaki lift (3,2 m), 1-4 atau klik, Esc tutup | r37PanelOpen 22399 | nanti | UI Godot |
| Berjalan di lift, peron, kabin | Kotak batas liftArea, platArea, walkOk; geser sepanjang dinding | r37Walk 22230 | nanti | Pakai kolider kendaraan bila bisa |
| Duduk di bangku peron | 18 titik per stasiun Skyway, prompt dalam 1,2 m | L.benchWk 22184, railDo 22385 | nanti | Modul duduk umum |
| Kamera rel | V: kursi, luar (-40 m kereta, -24 m kapsul), lantai kaca (pitch -80) | railCamera 22320, railView 22345 | nanti | Mengikuti perjalanan |
| Kamera miring mengikuti berat | Batas 20 derajat Lingkar, 12 x 0,5 Ekspres, laju 1,5/s; bisa dimatikan | railCamera 22324-22335 | nanti | Kenyamanan |
| Tahan Shift = waktu 5x | Hanya saat tidak menekan tombol jalan dan tidak melayang | stepRail37 22304 | nanti | Menjaga tempo |
| HUD perjalanan | Laju, sisa jarak, waktu tiba, g; Lingkar: angka g besar + batang | railPrompt 22456, L.hudHtml 22808 | nanti | UI |
| Label AR di kaca kereta | Halte, danau, rumah Cooper, baseball, menara lift, stasiun; 60 m sampai 6,5 km | r37AR 22476 | nanti | Label3D atau unproject |
| Suara kereta | Desis angin + inverter dua sinus kwint + gemuruh 38-58 Hz | r37Sound 22507 | nanti | Rumus ada di 2.7 |
| Lonceng tiba | 1046 dan 784 Hz (Ekspres), 1175 dan 880 Hz (Lingkar) | L.chime 22112, 22747 | nanti | Dua sampel |
| Lingkar Nol-G: rel keliling | r 985, za 7994, balok 1,2 x 0,8, 206 penyangga | 22536-22596 | sekarang | Siluet end cap B |
| Lingkar: dua stasiun | Cap B Barat s 25, Cap B Skyway s 3171,59; peron 24 x 6,25 di y 15,49 | 22599-22653 | sekarang | Bagian peta |
| Lingkar: kapsul | 2 gerbong 8 m, sela 0,8; kaca lebar; 8 kursi merah; gantungan bintang | 22668-22742 | sekarang | Model Blender |
| Lingkar: gerak melawan putaran | a 2, vmax 97,56 m/s (351 km/h), g' = (omega r - v)^2 / r | L.step 22749, gfNow 22746 | sekarang | Fisika unik proyek ini |
| Lingkar: tiga pilihan jalan | 1 putaran (112 s), pindah sisi (79 s), 2 putaran (176 s); + tombol horizon | L.options 22791 | nanti | Setelah kapsul |
| Lingkar: gantungan mengikuti berat | Pegas ke atan2(-acc, G), melayang saat nol-g | L.visual 22820 | nanti | Penanda visual nol-g |
| Lepas sabuk dan melayang | g < 0,02 dan > 6 s sebelum rem; percepatan 2,2; tarik balik 5 s sebelum rem | 22831-22864 | nanti | Momen wahana terbaik |
| Penumpang rel | Skyway 18 penumpang + 9 penunggu per stasiun; Lingkar 4 + 4 | R37.people, crowdStep 22905-23029 | nanti | Butuh karakter beranimasi |
| Paspor dan fakta rel | 3 cap: Ekspres, pindah sisi, nol-g > 3 s | 22872-22874, 22796-22807 | nanti | Sistem pencapaian Steam |
| Peta M: jalur rel | Ekspres biru #3fc6ff, Lingkar jingga #f2994a; penanda X Y Z O Q | R37.map 22876, marks 22868 | sekarang | Peta harus lengkap |
| Bus kota: jalur dan bus | 3 jalur, 2 arah, 4 bus per arah = 24 bus | BUS (luar 8646, 14249), stepTraffic (luar 14792) | sekarang | Lalu lintas kota |
| Bus: nama halte | Nama distrik + nomor urut di distrik itu | 23040-23048 | sekarang | Nama tampil di peta dan layar |
| Bus: model detail | 12 x 2,54 x 3,1; lantai 0,36; dua pintu; 41 kursi; hanya satu bus aktif dalam 70 m | 23129-23306 | sekarang | Model Blender |
| Bus: pintu, roda, sopir, layar rute | Pintu 1,1 s; roda r 0,48; sopir selalu ada; papan jingga "Lingkar Merah" | setDoors 23267, visual 23295, drawScreen 23281 | sekarang | Kecil, memberi nyawa |
| Bus: naik, duduk, turun | E dalam 3,8 m dari pintu; duduk 1,6 m; turun ke trotoar | BUS38.doAct 23380 | nanti | Setelah jalan kaki matang |
| Bus: pintu ditahan | Pemain < 1,5 m di dalam atau < 6 m di luar, paling lama 20 s | rideStep 23437, holdOutside 23447 | nanti | Kenyamanan |
| Bus: papan kedatangan | Dalam 8 m dari halte; dua bus berikutnya | stopHud 23344, b38Eta 23323 | nanti | UI |
| Bus: berat terasa | (omega r + v dir)^2 / r / g | b38RidePose 23416 | nanti | HUD fisika |
| Bus: kamera luar | V, -20 m, naik 2,2 m, pitch maks 0,25 | busCamera 23105 | nanti | |
| Penunggu halte dan penumpang bus | 0-4 orang per halte dalam 80 m; bus sampai 14 orang | 23477-23603 (berlanjut ke 23655) | nanti | Butuh karakter |
| Sakelar alamat URL | ?t37, skyex, lingkar, arkaca, horizon, melayang, penumpang, mobil, bus, parkir | (luar 1285-1313) | tidak | Khusus browser |
| Topeng TAA, mirror clear color, base64 motor | taaMove, CustomBlending, MOT1 | 21160, 21209, 20916 | tidak | Godot punya jalurnya sendiri |

## 2. Rumus untuk disalin

### 2.1 Kerangka permukaan (dipakai semua rumus di bawah)
```
theta = s / R ; r = R - h
posisi = (r cos theta, r sin theta, za - 4000)
X = (-sin theta, cos theta, 0)   # tangen, +s, searah putaran
Y = (-cos theta, -sin theta, 0)  # atas, ke sumbu
Z = (0, 0, 1)                    # +za, dari end cap A ke B
wrapS(d) = fposmod(d + CIRC/2, CIRC) - CIRC/2 ; modS(s) = fposmod(s, CIRC)
sstep(a,b,x) = t*t*(3-2t), t = clamp((x-a)/(b-a), 0, 1)
RNG(seed): seed = seed * 16807 % 2147483647 ; nilai = seed / 2147483647
```
Basis ini tangan kanan, sama dengan Godot. Arah hadap h: maju = (ds, dza) = (sin h, cos h), kanan = (-cos h, sin h). Model web maju = +Z. Godot maju = -Z, jadi putar model 180 derajat saat ekspor atau di node.

### 2.2 Air mancur Coriolis
Pusat (S, Z) = FOUNT.s / FOUNT.za: plaza taman yang pusatnya paling dekat ke (s 14, za 625). Nilai sebenarnya, dibaca dari halaman yang berjalan: S = 40,700, Z = 657,392, tinggi tanah 0.
```
semburan: [0,0,v0 10,nosel 0.9]; k 0..7: [2.6 sin(k/8 TAU), 2.6 cos(k/8 TAU), v0 6, nosel 0.45]
WL = 0.42 (muka air) ; g = 9.81 ; om = OMEGA
T  = (v0 + sqrt(v0*v0 + 2 g max(nosel - WL, 0))) / g      # 2.0857 s ; 1.2282 s
t  = fract(fase + TIME / T) * T                             # fase = i/400 per semburan
hh = v0 t - g t^2 / 2                                       # puncak 5.10 m ; 1.83 m di atas nosel
xs = om (v0 t^2 - g t^3 / 3)                                # geser ke +s ; saat jatuh 1.370 m ; 0.296 m
vz = v0 - g t ; vx = om (2 v0 t - g t^2)
spr = 0.012 + (0.25 bila v0 > 8, lainnya 0.14) * u (0.4 + 0.6 u), u = t/T
titik = (S + dx + xs + cos(a) spr sqrt(r3), Z + dz + sin(a) spr sqrt(r3)), tinggi nosel + hh
ukuran 0.03 + 0.06 r1 ; panjang = ukuran + laju_layar * 0.012 ; warna (0.62 0.70 0.76), alfa 0.62
geser teori = 4/3 om v^3 / g^2 = 1.372 m dan 0.296 m (angka plakat)
```
Kolom: t = u * 0.96 * v0 / g, u 0..1 dalam 32 ruas; lebar setengah w = r0 sqrt(v0 / max(vz, 0.2 v0)) (1 + 0.7 u^3), r0 0.034 (tengah) atau 0.021; alfa 0.6 * smoothstep(0, 0.015, u) * (1 - smoothstep(0.55, 0.97, u)); alur: tau = TIME - t, st = 0.5 + 0.5 sin(41 tau + 2.6 sin(13 tau + 2x)) sin(3.1 x + 19 tau); alfa akhir x (0.5 + 0.5 x^2)(0.7 + 0.3 st)(1 - smoothstep(0.82, 1, |x|)); warna (0.70 0.78 0.84) (0.85 + 0.45 x^2 + 0.25 st).
Percik: vz0 = sqrt(2 g hm), umur 2 vz0 / g; hm 0.15-0.40 (tengah) atau 0.10-0.25; laju datar 0.25-0.90 atau 0.15-0.60; ukuran 0.018-0.048; bila titik jatuh 3.9 < r < 4.8, percik dari bibir y 0.55, r dijepit 4.25-4.55.
Riak: 3 cincin per titik, laju 1.6/s (tengah) atau 1.2/s, r maks 1.1 atau 0.6, tebal 0.03 + 0.05 fase, kuat (1 - fase)^2. Hujan: sel 0.4 m, laju 0.9/s, r 0.09, tebal 0.01, kuat 1.4 x hujan.
Riak angin: amp = 0.006 + 0.02 clamp(angin/5); gelombang [k 9, w 3.7, 1.0], [14, 4.6, 0.7], [21, 5.7, 0.5] arah d, d + 0.7 tegak lurus, d - 0.9 tegak lurus. Fresnel 0.02 + 0.98 (1 - cos)^5, refract 0.75, jalan air 0.4 / max(-Ry, 0.08), warna dalam (0.10 0.27 0.30) x (1 - exp(-1.1 tL)), ubin (0.50 0.56 0.55) nat gelap 32%.
Kaustik: a = 4.3 p + t(0.35, 0.27); b = 5.2 p - t(0.31, -0.22); v = 0.5 (sin(ax + sin(ay + t)) sin(ay + sin(0.8 ax - t)) + sin(bx + sin(1.1 by - 0.8 t)) sin(by + sin(bx + 0.6 t))); hasil smoothstep(0.8, 0.985, 1 - |v|), kali 1.7 x siang.
Kabut: ukuran 0.9-1.8 m, umur 5-9 s, lahir sepanjang 0..1.37 m, y = 0.6 + 3.8 h (1 - 0.4 h), hanyut angin x 0.12, alfa 0.045 sin(pi u) smoothstep(0.6, 2.5, jarak).

### 2.3 Ladang dan siklus tanam
```
uCropT = fposmod((15 + totalJam) / 96, 1)       # totalJam = jam stasiun sejak mulai; bawaan 1 menit nyata = 1 jam, jadi 1 siklus = 96 menit
ph = fract(uCropT + f.per)                       # f.per acak 0..1 dibulatkan ke 1/255
tinggi  = ph < 0.82 ? lerp(0.3, 1.0, clamp(ph / 0.45)) : 0.14
kuning  = smoothstep(0.45, 0.72, ph)
tunggul = ph >= 0.82
```
Artinya: 0-0,45 tumbuh hijau (43,2 jam), 0,45-0,72 menguning (25,9), 0,72-0,82 masak dan dipanen (9,6), 0,82-1 tunggul (17,3). Hanya gandum memakai siklus ini di web; jagung, kedelai, sorgum tetap.
Petak yang boleh dikerjakan: bukan meadow, noFarm, forest, lake; lebar s >= 50; panjang za >= 40; pusat < 900 m dari pemain. Urut jarak, ambil 10.
```
W = s1 - s0 - 12 ; lajur = 8 ; nL = max(1, floor((z1 - z0 - 8) / 8)) ; belok = PI * 8 / 2 = 12.566
v = 2.2 panen, 3.0 traktor ; cyc = W + belok ; total = cyc * nL
dd = fmod(waktu * v + f.per * total * 7.3, 2 total) ; mundur = dd > total ; bila mundur dd = 2 total - dd
L = min(nL-1, floor(dd / cyc)) ; u = dd - L cyc ; dir = L ganjil ? -1 : 1 ; zL = z0 + 4 + 8 L
u < W : s = dir > 0 ? s0 + 6 + u : s1 - 6 - u ; za = zL ; hd = dir * PI/2
lainnya: a = (u - W) / belok * PI ; s = (dir > 0 ? s1 - 6 : s0 + 6) + dir * 4 sin a ; za = zL + 4 - 4 cos a ; hd = dir (PI/2 - a)
mundur: hd += PI
```
Posisi murni fungsi waktu, jadi tidak perlu disimpan. Seluruh lintasan tetap di dalam petak (paling dekat 2 m dari sisi s, 4 m dari sisi za). Dua kejanggalan web yang layak diperbaiki: di ujung lintasan mesin berbalik 180 derajat seketika, dan di luar jam kerja mesin lenyap lalu muncul lagi di tengah petak (ganti dengan parkir di tepi ladang). Panen di web hanya visual: seluruh petak berubah serentak di ph 0,82, tidak mengikuti jejak mesin.
Debu: lahir 3,5 m (panen) atau 3,2 m (traktor) di belakang +-1 m, tinggi 0,6; ukuran 1.2 + 4.5 umur; alfa 0.35 (1 - umur) smoothstep(0, 0.1, umur); warna (0.62 0.55 0.40).
Angin (luar 13009): ang acak +-0.015/s, gust 0..1, base = 1.4 + 2.1 mendung; laju = base (0.5 + gust).

### 2.4 Motor (stepMoto, luar 8042-8139, konstanta visual di bagian ini)
```
r = R - h ; g' = (OMEGA r + v sin hd)^2 / r            # hd = PI/2 searah putaran
mu = (keras/kayu 0.85, tanah 0.55) * (1 - 0.35 basah)
thr ke gas, tau 0.12 ; dorong = min(3.2 (sport 5.0), 190 / max(v,1)) * clamp((vmax - v)/1.5, 0, 1)
a = thr * min(dorong, mu g')
rem: v > 0.3: a -= 0.9 mu g' rem ; lainnya a -= 1.2 rem (mundur) ; tanpa gas v > 1: a -= 0.5
a -= sign(v) ((keras 0.012, tanah 0.05) g' + 0.00095 v^2)
v dijepit -1.6 .. 1.05 * 42.3 ; vmax 16.9, sport 42.3
steer ke input, tau 0.12 ; yawMax = min(|v| / WB tan 0.6, 0.75 mu g' / max(|v|, 0.5), 1.4)
yaw = -steer yawMax sign(v) ; hd += yaw dt
lean ke clamp(atan(-v yaw / g'), +-0.8), tau 0.18
za += v cos(hd) dt ; s += v sin(hd) dt
pitch ke atan2(h_depan - h_belakang, WB) + angguk, tau 0.12 ; angguk rem -0.035 min(1, -acc/8), gas +0.012 min(1, acc/4)
suspensi: vhS = halus(dh/dt, tau 0.08), ag = clamp(dvhS/dt, +-8) ; svy += (-180 sy - 20 svy - ag) dt ; sy dijepit +-0.04
gigi: naik bila v > 0.95 G[g], turun bila v < 0.7 G[g-1] ; G = [11 17 24 31 37 43.5]
rpm ke min(7800, 1800 + 6000 v / G[g] (0.85 + 0.15 thr)), diam 1100 + 3800 thr, tau 0.09
setang = clamp(WB yaw / max(|v|, 1.2) sign(v) - 0.05 steer, +-0.6) ; parkir 0.55
```
WB = 1.4738 dari model (cadangan 1.34). Kolider radius 0.45. Tabrak: into = arah ke dinding; v *= 1 - into bila into > 0.3; into > 0.6 dan v > 3.5 = tabrakan, v = 0, guncang min(1, v/12) turun 1.5/s. Air: berhenti (margin 0.6). Pandangan kembali ke depan 1,2 s setelah mouse diam, tau 0.5.
Titik model: mata (0, 1.381, -0.253), grip (+-0.316, 0.857, 0.287), pijakan (+-0.28, 0.291, 0.082), jok (0, 0.756, -0.453), lampu (0, 0.881, 0.649), arah lampu (0, -0.05, 1), sumbu kemudi titik (0, 0.508, 0.588) arah (0, 0.897, -0.442), roda depan z +0.737, belakang -0.737, jari-jari sekitar 0.31-0.325, dial (0, 0.949, 0.500) r 0.052, lampu belakang (0, 0.786, -0.779).
Kamera: basis memakai 0.65 lean; posisi mata memakai lean penuh; getar aspal 0.5 mm, tanah 2 mm x min(1, v/10). FOV 70 + 9 m^2, m = clamp((|v| - 6)/22).
Dial: sudut = 0.75 PI + 1.5 PI v/200.
Suara: cyc = max(3, rpm/120) Hz; gergaji 2 cyc (0.55), kotak cyc (0.3), gergaji 4.02 cyc (0.12), modulasi amplitudo sinus cyc (0.6 +- 0.4), lolos rendah 170 + 0.085 rpm + 450 thr, Q 1.4; keras (0.05 + 0.075 thr) min(1, rpm/900); angin derau pita 450 + 30 v Hz, keras 0.07 min(1, (v/42)^2).

### 2.5 Mobil yang dikemudikan (beda dari motor saja)
```
WB = af + ar (tabel jenis) ; vmax 33.4 ; sport 50.0 ; mundur 4.2 ; GEARS = [9 15 22 29 36 43]
dorong = min(2.7 (sport 4.0), 75 / max(v,1)) * clamp((vmax - v)/1.5, 0, 1) ; udara 0.0005 v^2
guling = clamp(0.012 v yaw, +-0.045)              # ke luar tikungan
kolider tiga titik radius 0.95 di sumbu: +hl, 0, -hl ; hl = max(0.4, h - 0.95) ; margin air 1.4
rpm = min(6400, 1300 + 4800 v / G[g] (0.85 + 0.15 thr)), diam 800 + 2600 thr ; suara cyc = rpm/60, lolos rendah 120 + 0.05 rpm + 280 thr, keras 0.035 + 0.05 thr
```
Mata: x = -0.37 wx (setir kanan), y = min(ct - 0.25, bt + 0.27 + 0.25 max(0, ct - bt - 0.52), ct' - 0.245), z = c1 - 1.15; ct' = tinggi plafon. Setir (x, bt - 0.14, c1 - 0.72), r 0.18, miring 0.35 rad, putar 2.4 x steer. Lampu (0, 0.75, h). Kamera V: tinggi ct' + 0.6, mundur 5.2 + h, pitch -0.1. FOV kabin 0.78 x 70 = 54.6 (+4 saat kencang), near 0.1.
Keluar: titik x samping = 0.95 wx + 0.55, sisi kanan dulu, z sejajar mata.
Kolider parkir baru: hl = h + 0.05, hw = 0.95 wx; setengah kotak s = |sin| hl + |cos| hw, za = |cos| hl + |sin| hw.
Jenis (h setengah panjang, bt tinggi sabuk, c0..c1 kabin, ct atap, af/ar as depan/belakang, ws skala roda (r 0.3 ws), wx skala lebar, p peluang):
sedan 2.2 0.93 -1.4 0.9 1.45 1.35 1.35 1 1 34%; hatchback 2.0 0.93 -1.78 0.55 1.48 1.25 1.3 1 0.98 22%; suv 2.3 1.08 -2.05 0.8 1.8 1.45 1.45 1.18 1.05 18%; van 2.5 1.0 -2.42 1.35 2.08 1.6 1.7 1.05 1.08 8%; pickup 2.65 1.0 -0.45 0.95 1.78 1.75 1.8 1.15 1.06 8%; taksi = sedan 10%, cat #e9b10e. Setengah lebar bodi 0.912 wx.

### 2.6 Hujan di kaca depan (uv meter)
run = clamp(v/25). Lapis kecil: sel 0.011, r 0.16-0.36 sel, isi 0.55 (1 - 0.6 run), periode 5 s. Lapis besar: sel 0.026, r 0.20-0.42, isi 0.42, periode 3.2 s, memanjang 1 + 2.5 run, uv.y geser -t (0.02 + 0.5 run) saat run > 0.05, lainnya +0.012 t. Umur: muncul 6%, menyusut dari 75%. Badan alfa 0.12, tepi gelap 0.5, kilau 0.7 di (-0.3, 0.35). Film 0.04. Kuat = hujan x hujan lokal, 0 bila berteduh.

### 2.7 Ekspres Skyway
```
s0 = SKY_S + 11 = 3152.593 ; atas balok 12 ; lantai 12.45 ; dasar badan kereta 12.15 ; pusat tabung 13.8, r 2.7
a = 1.5 ; vmax = 100 ; dwell ujung rute 22 ; dwell antara 8 ; pintu 1.4 s
langkah: ad = |tujuan - z| ; u = ad <= u0^2/(2a) + 0.05 ? sqrt(2 a ad) : min(vmax, u0 + a dt) ; z += arah (u0 + u)/2 dt ; tiba bila langkah >= ad atau ad < 0.03
bila tujuan berbalik: rem dulu u = max(0, u0 - a dt)
waktu(D) = D >= v^2/a ? D/v + v/a : 2 sqrt(D/a)
```
A ke Tengah 3500 m 96,6 s; Tengah ke B 3750 m sekitar 100 s; A ke B 7250 m 139,2 s. Penting: 100 m/s butuh jarak 6667 m, jadi 360 km/h hanya tercapai di ekspres A ke B; rute lain memuncak 72,5 m/s (261 km/h) dan 75 m/s (270 km/h), padahal teks tiba selalu menulis 360. Label menambah 6 s (ekspres) atau dwellMid + 9 (lambat). Berat tidak berubah: g' = OMEGA^2 (R - 12.15) = 0.988 g.
Sisa waktu dari laju u, jarak d: d <= u^2/2a: u/a; dA = (v^2 - u^2)/2a; bila dA + v^2/2a <= d: (v-u)/a + (d - dA - v^2/2a)/v + v/a; lainnya vp = sqrt((2ad + u^2)/2), (vp-u)/a + vp/a.
Pintu: buka selama dwell > 1.6 atau ditahan, tutup setelahnya; kereta baru jalan bila pintu 0. Daun disembunyikan bila buka > 0.5 (ganti geser halus di Godot).
Lift: y = smoothstep(t/7) x 12.45. Kursi pemain (-0.82, 1.51, -arah x 4.6). Arah kursi ikut arah gerak.
Lampu pemandu: d = (z - zKereta) arah; garis = step(0.45, fract(z/5)); depan = smoothstep(-25, 0, d)(1 - smoothstep(80 + 5v, 160 + 6v, d)); gel = 0.5 + 0.5 sin(0.3 z arah - 11 t); k = 0.06 garis + depan garis (0.3 + 0.7 gel) clamp(0.2 + v/25); warna (0.3 0.8 1.0) k (0.6 + 1.6 malam) 2.2, aditif.
Suara: f = v/vmax, ac = min(1, |a|/2); desis lolos rendah 300 + 2500 f Hz, keras 0.004 + 0.05 f^1.5; inverter wq = 220 + 900 f + 200 ac dan wq x 1.498 lewat pita 1.2 wq, keras 0.002 + 0.006 ac + 0.003 f; rendah 38 + 20 f Hz, keras 0.006 + 0.01 f.
Kamera miring Ekspres: 0.5 clamp(atan2(acc, G), +-12 derajat), dihaluskan laju 1.5/s.

### 2.8 Lingkar Nol-G
```
r = 985 ; za = 7994 ; keliling C = 6188.94 ; vmax = OMEGA r = 97.560 m/s = 351.2 km/h ; a = 2 ; dwell 20
dasar kapsul h 15.15 ; lantai dan peron 15.49
theta -= langkah / r                              # selalu melawan putaran, profil sama dengan 2.7
busur ke stasiun i = fposmod(theta - theta_i, TAU) r ; bila sedang jalan dan busur < v^2/2a + 1: + C
g' = (OMEGA r - v)^2 / (R - 15.15 - 1.2)          # 0 pada vmax
```
1 putaran 112,2 s; 2 putaran 175,7 s; pindah sisi 3089,5 atau 3099,4 m, 78,6-78,7 s, puncak 78,6 m/s, berat minimum 0,037 g (teks menulis 0,04). Waktu nol-g (g' < 0.02) cap sesudah 3 s.
Berdiri di kabin hanya bila g' > 0.3; di bawah itu kembali ke kursi. Kursi pemain (-5.2, 1.54, -0.2), berdiri z 0.55.
Miring kamera: clamp(atan2(-acc, G), +-20 derajat). (Komentar source menulis setengahnya, kodenya penuh.)
Gantungan (pivot (-5.2, 2.2, 0.9), tali 0.42, bola r 0.07): f = hypot(-acc, G); target atan2(-acc, G) bila f > 0.4; hv += ((target - hx) 4 - 1.5 hv) dt; nol-g: kekakuan 0.2, redam 0.05, melayang sin(0.37 t).
Melayang: boleh bila g' < 0.02 dan (sisa - v^2/2a)/v > 6 s; v0 (0, 0.15, 0.05); percepatan 2.2 arah pandang, Space naik, C turun; redam exp(-0.6 dt); kotak x +-7.8, y 0.7-2.05, z +-1.05, pantul 0.3; kurang dari 5 s sebelum rem: lerp ke kursi 2.5/s, selesai < 0.03 m.

### 2.9 Bus kota
```
pose: s = seg0 + (dir > 0 ? u : L - u) ; za = jalur - lat dir ; maju = +s dir ; h = tanah
lat jalan 7.0 ; lat halte 10.38 ; menepi mulai 30 m sebelum, kembali 25 m sesudah, laju samping maks 2 m/s
v0 10..11.2 m/s ; dwell 15..25 s ; u awal = (b + 0.37 jalur + (dir > 0 ? 0 : 0.5)) / 4 * CIRC (digeser bila < 16 m dari mobil)
IDM: a 1.4 b 2.2 s0 2.0 T 1.3 pandang 160 ; acc = 1.4 (1 - (v/v0)^4)
hambatan(gap, vl, s0) = -a (ss/gap)^2, ss = s0 + max(0, 1.3 v + v (v - vl) / (2 sqrt(a b)))
halte = hambatan(jarak, 0, 0.4) ; berhenti bila jarak < 2.5 dan v < 0.6 ; acc minimum -9
lokal -> dunia: s = sb + z dir R/(R - h - y) ; za = zb - x dir   # x+ = sisi trotoar dan pintu
arah lokal hl -> tanah: atan2(dir cos hl, -dir sin hl)
berat = (OMEGA r + v dir)^2 / r / g
tiba = jarak / 9 + 20 x halte antara
pintu k: keluar min(1, 3k) 0.09 ; geser max(0, (k - 0.2)/0.8) 0.56 ; buka 1.1 s bila dwell > 1.6
```
Turun ke trotoar di x = 12 - 10.38 + 0.6 = 2.22. Penunggu = floor(4.99 x keramaian x acak 0.35-1). Keramaian kota = 0.08 + 0.62 siang + 0.3 puncak; siang = sstep(5.5, 8, h)(1 - sstep(19, 22.5, h)); puncak = exp(-((h-8)/1.2)^2) + exp(-((h-17.5)/1.5)^2), maks 1.
Orang berjalan 1.3 m/s x 0.9-1.25; fase langkah += jarak / 1.45 x TAU. Naik lewat pintu depan (z 4.75), turun lewat belakang (z -0.5), jeda 1.2-1.3 s per orang.

## 3. Data peta

Konvensi: s = meter busur di lantai (0 di trem boulevard, + searah putaran), za = 0 di end cap A dan 8000 di end cap B. dir +1 = ke arah s membesar. Heading SPOTS dalam derajat, 0 = +za, 90 = +s.
InstancedMesh: matriks 4x4 kolom utama (THREE), kerangka seperti 2.1. Ukuran fungsi: mkBox(lebar x, tinggi y, dalam z, pusat x y z, rotasi x); mkRod(r awal, r akhir, titik a, titik b); mkEll(jari-jari x y z, pusat).

- jets: [dx (+s), dz (+za), v0 m/s, tinggi nosel]. Di atribut aJet field ke-4 = fase untuk tetes, tinggi nosel untuk kolom. aRnd = ukuran, sudut, jarak, cadangan. aS = x, z, tinggi dasar, sebaran. aR = tinggi puncak, laju datar, ukuran, fase. aM = ukuran, umur, fase, kosong. uRip[9] = x, z, r maks, sebaran.
- FOUNT.land: { x, z lokal, y dasar percik, spread, big }.
- fieldList (luar 4531): { s0, s1, z0, z1, col, crop (corn / wheat / soy / sorghum / plow), corn, per, meadow, lake, forest, noFarm }. Petak acak di za 3200-6400 dan 6900-7850, lebar 90-280, panjang 90-220, celah 3 m tiap sisi (jalan tanah 6 m antar petak).
  Hasil akhir 886 petak: 287 wheat, 280 corn, 101 sorghum, 94 plow, 80 soy, 44 meadow; 21 di hutan, 17 menyentuh danau, 4 noFarm. Daftar lengkap dengan per di copper7_data.json (per -1 = tidak dipakai).
- FARM.dust aD: s, za, tinggi, umur 0..1. FARM.machines: { f, type }.
- FOREST: s0 = 10 ART + 8 = 2424,6; s1 = 12 ART - 8 = 2891,9; z0 4260; z1 4940; jalan setapak 3,2 m: s = tengah + 55 sin((za - z0)/680 TAU 1.1) + 16 sin((za - z0)/95). FOREST.list / aF: s, za, rotasi, skala + 10 x jenis warna (0-3). Seed 55127. Pakis dijauhkan 0,6 m dari jalan dan 16 m dari cincin struktur.
- MOTOR meta (assets/motor.data.js): axle, axis, wheelFront, wheelRear, gripL, gripDirL, pegL, seat, eye, lamp, lampR, tail, tailR, dial, dialN, dialR; parts.grp = body / front / stand. Lokal +x kiri, +y atas, +z depan, asal di tanah tengah jarak sumbu.
- CAR36.types[t]: body, cabin, eye, wheel, lamp, WB, hl, chaseY, chaseD, dialM. FURN.kinds "r22car.." dan "r24car..": mats (16 per mobil), ps, pz, cols (3), carNear.ty (jenis), carNear.sd (benih). pz = -1e6 berarti disembunyikan.
- RAIL37.SX (luar 1290): ds 11, hb 12 (atas balok), fl 12,45, a, vmax, dwell, dwellMid, z0 325, z1 7675, carL 25, gap 1, cars 3, st [{ za, name }] = Skyway A 375, Skyway Tengah 3875, Skyway B 7625.
  - L.cols: za tiang tiap 50 m mulai 350, di x +7,5 (s = SKY_S + 18,5); dilewati bila < 52 m dari stasiun, < 15 m dari jembatan jalan (250 500 750 1250 1500 1750 2250 2500), < 28 m dari sungai (za 2381,7 di Skyway), < 10 m dari cincin (kelipatan 1000). Hasil 126 tiang.
  - L.segs [pusat za, panjang], L.ribs [za]; bentang tabung 325-331, 419-3831, 3919-7581, 7669-7675.
  - Stasiun lokal (x = +s dari rel, z dari pusat): peron x 1,65-6,5, z +-43; garis kuning 1,82; kaca pintu 1,95; dinding kaca -2,4 dan 6,9; atap lengkung naik 1,8 dari y 17,15; tiang aula tiap 11 m; penopang tiap 13 m di x 5,6; bangku x 5,9 z +-12 24 36; papan gantung z +-15; lift x 8,2 z +30 (2,6 x 2,6); layar x 10,44 z +27,8; pemain berdiri di s0 + 10,6, za + 30. Pintu kereta z: -32 -20 -6 6 20 32, lebar 1,6-1,7.
- STA40.list (luar 4698): { za, dir, lot [z0, z1], drv [z0, z1], plaza [[u0, z0, u1, z1]], stalls [[u, za]] }, u = s - SKY_S. A: lot 335-387, jalan masuk 262-335. Tengah: lot 3923-3975, jalan masuk 3975-3990. B: lot 7585-7637, jalan masuk 7010-7585. Lahan u 28-45, lorong 33-39, petak di u 30,5 dan 41,5, 19 per baris, terisi 60%. Objek 3D diturunkan x^2/2R mengikuti lengkung.
- Kereta lokal (x tangen, y dari dasar badan 12,15, z sumbu), setengah lebar 1,49, tinggi 3,08. Setengah profil [x, y]: bawah 1.28 .02 / 1.39 .09 / 1.46 .3 / 1.49 .7 / 1.49 1.2; jendela 1.49 1.2 / 1.475 1.6 / 1.45 2 / 1.41 2.4; atap 1.41 2.4 / 1.34 2.62 / 1.2 2.8 / .95 2.95 / .6 3.03; kaca atap .6 3.03 / .3 3.07 / 0 3.08. Pusat gerbong z -26, 0, 26. Pintu z +-6 per gerbong di sisi +x saja. Lantai 0,31. Cat #edf0f3, garis #14918f. Muka ujung mundur 0,6 per m di atas y 1,2. L.seatPos [x +-0,82, z pusat +-4,6 7,6 9,6 11,4]. L.gwZ pusat sambungan.
- RAIL37.LK: r, za, a, dwell, carL 8, gap 0,8, st [{ ds, sky, name }] -> q.s = ds, atau SKY_S + ds bila sky; q.th = s/R. Stasiun lokal: x tangen, y tinggi, z = za - 7994 (+z ke kaca cap). Peron x +-12, z -8..-1,75; pintu x +-4,4 z -1,8; tiang x -10 0 10 z -5,5; bangku x +-3 +-9; lift z -10,5; layar (1,6, 1,15, -12,94); pemain berdiri za 7981,2. Balok r 985,2-986, za +-0,6; penyangga 206 buah tiap 30 m.
- Kapsul lokal: maju = -x, +z = kaca cap; pusat gerbong x +-4,4; setengah lebar 1,6; profil bawah 1.42 -.05 / 1.55 .05 / 1.6 .25 / 1.6 .9, jendela sampai 1.57 2.1, atap 1.53 2.3 / 1.4 2.44 / 1.1 2.53 / 0 2.56. Kursi x pusat -2,4 -0,8 0,8 2,4 di z -0,3. Lantai 0,36. Cat #f1f2f0, garis #d97a2b, kursi #6b2f2f.
- L.V kereta: z, u laju, acc, dir, q antrean, at stasiun, dwell, doors, hold, amb (jalan sendiri). L.V kapsul: th, v, acc, rem, goal, at, dwell, doors.
- R37.wk: x, z geser dari titik bawaan (peron, lift) atau lokal kabin; st = berdiri, sit = di bangku. liftArea / platArea = [x min, x max, z min, z max].
- R37.people: A jaringan, m status (gone come wait in ride out), pose 0 jalan 1 berdiri 2 duduk, inn = bingkai kendaraan, seat, dest, bench, elev.
- BUS.lines (luar): jalur 1 Merah za 500 #c8312a, 2 Biru za 1250 #2a5fc4, 3 Hijau za 1750 #2f9a4a; lintasan keliling mulai SKY_S + 30, panjang CIRC. BUS.buses: { line, dir, si halte tujuan, dwell, latC, car { u, v, sp, ln } }.
- BUS.stops: { line, dir, s, za = jalur - 13,8 dir, u (pusat bus, halte 5 m di depan pusat), ln, dn distrik, no nomor }. Sekitar 12 calon per arah tiap jalur (jarak 520 m), disaring simpang, Skyway, air, kolider. Hasil akhir 72 halte, 12 per arah tiap jalur, di za 486,2 / 513,8 (Merah), 1236,2 / 1263,8 (Biru), 1736,2 / 1763,8 (Hijau); posisi dan nama lengkap (misalnya New York 1 di s 50,6) ada di copper7_data.json.
- Bus lokal: pintu z 4,75 dan -0,5; as z 3,3 dan -2,6; roda r 0,48; sabuk 1,02; kaca sampai 2,32; atap 3,11; panggung kursi 0,36 di atas roda. BUS38.seats [x, z, tinggi panggung] 41 kursi. BUS38.walk = 4 persegi [x0, x1, z0, z1].
- Penanda peta M: X Y Z = tiga stasiun Skyway, O Q = dua stasiun Lingkar, 9 = air mancur, 0 = hutan.
- Bahan: motoMat(warna, [kasar, pantul dasar, logam, ...]); motoEmit = menyala. Peta langsung ke StandardMaterial3D roughness / metallic / emission. Beton #c2beb5, baja #8c939c, gelap #2b2f35, kuning #d9b42c, kaca bening #e4f0f4 alfa 0,07, kaca kendaraan #9fb8c6 alfa 0,16, pendar #3fc6ff.

- Segitiga versi web, sebagai batas bawah anggaran model baru: kereta 32.226 (termasuk 48 kursi), rel + 3 stasiun Skyway 37.954, kapsul 2.836, stasiun Lingkar 3.052 per buah, rel Lingkar 20.584, bus 10.242, motor 53.162. Penumpang rel 57 orang, pakis tersimpan 27.634.

## 4. Cakupan baca

- Dibaca penuh, baris demi baris dengan Read: 20264-23603 (3.340 baris, seluruh bagian). Tidak ada yang dilompati.
- Dibaca penuh di luar bagian untuk konteks: 20130-20263 (hujan dan awal air mancur), 23604-23655 (sisa penumpang bus).
- Dibuka per potongan atau dicari dengan grep, tidak dibaca utuh: 1282-1366, 4185-4210, 4338-4348, 4463-4500, 4531-4600, 4676-4726, 7910-8240, 9105-9160, 13009-13020, 13308-13400, 14235-14300, 14440-14480, 14790-14850, 17225-17260, 19262-19272; meta motor dibaca dari assets/motor.data.js.
- Dibaca dari halaman web yang berjalan (peramban port 8801, hanya membaca): posisi air mancur, 886 petak ladang dengan fase per, 72 halte bernama, 24 bus, 126 tiang Skyway, jumlah segitiga. Tersimpan di docs/app/inventaris/copper7_data.json.
- Perilaku (suara, perjalanan, kemudi) hanya dibaca dari kode, tidak dimainkan.
- Angka turunan (waktu tempuh, laju puncak, 206 penyangga) saya hitung dari rumus, bukan diukur. 126 tiang, 74 ruas, dan geser 1,370 m sudah dicocokkan dengan halaman.
