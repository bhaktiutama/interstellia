# Copper Corn Station, bagian 5: baris 13721 sampai 16964

Isi bagian: shader mobil dekat, lalu lintas dan bus, lampu jalan, mural dan spanduk, efek layar, audio, preset grafik, perabot kota, detail fasad, teras dan halaman rumah, lahan parkir.
Tanda **[uji]** = angka dibaca dari halaman yang sedang jalan di `127.0.0.1:8801` (preset Tinggi), bukan perkiraan dari kode. Tanda **[luar]** = rumus dari luar bagian ini, dibaca terarah karena dipakai di sini.
"Fungsi / objek (baris)" selalu menunjuk `experiences/cooper-station/index.html` kecuali disebut lain.

## 0. Temuan yang mengubah cara port

1. **Kode efek layar yang mati tanpa disengaja, baris 15694 dan 15717.** Penugasan sesudah tanda `//` di baris yang sama ikut menjadi komentar. Akibatnya `uAO`, `uGrain`, `uVig`, `uTime` komposit tidak pernah diisi. Nilai yang benar-benar terlihat pemain **[uji]**: **uAO 0,5** (bukan `POST.aoG` 0,9), **uGrain 0,01 dan diam** (uTime 0, bukan butiran bergerak 0,012), **uVig 0,2** (kebetulan sama). Di preset Ultra (TAA) butiran = 0, dan setelah TAA pernah aktif `uGrain` komposit tetap 0. Untuk duplikat tampilan pakai nilai efektif ini, bukan konstanta `POST`.
2. **6 dari 728 muka lampu lalu lintas salah tempat [uji].** `list.signalLamp.push(...list.signal.slice(-4))` (16490) mengandaikan 4 tiang selalu berhasil dipasang. Di k = 8, 9, 21, 22 dengan m = 10 sebagian tiang ditolak karena sungai (tiang 722, muka lampu 728), jadi 6 muka lampu menumpuk di simpang sebelumnya dengan fase simpang lain. Di game: pasangkan lampu ke tiang yang benar-benar ada, dan simpan (k, m, sumbu) di tiangnya.
3. **Lalu lintas berjalan di kiri.** Lihat rumus posisi di 2.3; jangan dibalik.
4. **Radius gambar kecil, jumlah besar.** Seluruh `FURN.kinds` berisi **252.915 instance di 97 kind [uji]**, tetapi yang digambar hanya dalam 80 sampai 700 m dari pemain. `FURN.total` (28.454) tidak menghitung teras, fasad, ornamen, mobil, halte, dan atap; jangan dipakai sebagai angka total.
5. **3.479 mobil [uji] disimulasikan semua, terus-menerus, sub-langkah 0,05 s.** Terlalu berat untuk GDScript biasa. Tulis di C# / GDExtension, atau simulasikan penuh hanya lajur dekat dan majukan sisanya dengan kecepatan tetap.
6. Semua penempatan sudah saya ekspor dari halaman yang jalan ke `docs/app/inventaris/copper5_penempatan.json` (12,6 MB, format di 3.6), jadi tidak perlu menulis ulang aturan penempatan dan generator acaknya.

## 1. Tabel fitur

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| 7 jenis kendaraan (sedan, hatchback, SUV, van, pickup, taksi, bus) | peluang 0,34 / 0,22 / 0,18 / 0,08 / 0,08 / 0,10 / 0; ukuran di 3.4 | `CAR_TYPES` (13312 [luar]), dipakai 13758, 14271 | sekarang | model Blender harus memuat dimensi dan proporsi ini |
| Cat mobil per kendaraan | 10 warna `PAINT`, taksi `#e9b10e`, bus = warna jalur | 14221, 14271, 14261 | sekarang | cukup warna per instance |
| Cat solid atau metalik, lapisan bening | metalik bila hash < 0,8 (abu-abu) / 0,2 (putih) / 0,45 (lain); clearcoat F0 0,04, kekasaran 0,04 | `carSurf` m 0 (13972) | sekarang | StandardMaterial3D: metallic 0,55, roughness 0,35, clearcoat 1 |
| Celah panel, kotor bawah bodi, plat 7 ruas, gril, celah lampu | celah 4,4 mm, pudar 20 sampai 30 m; kotor di bawah 0,4 m | `carSeams` (13805), `cnDirt` (13932), `cnSeg` (13913) | nanti | lebih baik jadi geometri dan tekstur di Blender |
| Kaca mobil: tint per mobil, siluet kursi, cermin spion | hijau (0,42 0,55 0,5) atau abu (0,47 0,5 0,52); kaca gelap belakang 60% SUV / van | m 1 (14008), `cnSeat` (13943) | sekarang (kaca), nanti (paralaks) | interior sungguhan menggantikan siluet |
| Atap dua warna, spion hitam, sirip antena, sunroof | 10% atap hitam, 10% kabin hitam, spion 40%, sirip pada 70%, sunroof 15% sedan / SUV | `cnTone` (13930), 13988 sampai 14006, 13859 | nanti | variasi material murah |
| Velg 5 jari, 6 jari, turbin 10 bilah; berputar | 35% / 35% / 30%; 35% hitam; sudut = jarak / (0,3 ws) | m 5 (14054), `c.sp` (14839) | sekarang | 3 mesh velg, node roda diputar |
| Lampu depan DRL siang, malam terang | emisi 4,4 x malam; DRL (0,88 0,94 1) x (1,4 + 2 malam) | 14083 sampai 14090 | sekarang | terbaca jelas malam |
| Lampu belakang dan lampu rem | (0,2 + 2 malam)(0,5 + 2 garis) + 2,5 rem (0,6 + 1,6 garis) | 14095, `c.brake` (14840) | sekarang | umpan balik penting saat mengemudi |
| Lampu atap taksi, papan tujuan bus LED, kabin bus menyala | taksi 0,05 + 1,6 malam; papan (1 0,55 0,08); kabin 0,9 malam | 14111, 14112, 14034 | sekarang | identitas kendaraan |
| Sorot lampu depan di aspal | dua Gauss jarak 1,3 m, 1,6 sampai 19 m, hanya malam dan < 350 m | `BEAM_FS` (14391), `TRAFFIC.beams` | sekarang | decal / quad aditif; SpotLight hanya untuk kendaraan pemain |
| Mobil jauh kotak, dekat detail, peralihan dither | radius detail 150 / 120 / 80 / 40 / 0 m, pita 10 m, kotak sampai 900 m | `updateTrafficNear` (14725), 14334 | sekarang | MultiMesh LOD atau visibility range |
| Lalu lintas arteri memanjang | 24 garis s = k x 241,66 m, 2 lajur per arah (3,2 dan 7,0 m), za 160 sampai 3190 | 14228 | sekarang | jumlah mobil **[uji]** 2.106 |
| Lalu lintas boulevard samping trem | lajur 11,0 dan 14,8 m, za 160 sampai 7850, 12 sampai 17 m/s | 14234 | sekarang | **[uji]** 134 mobil |
| Lalu lintas arteri melingkar | za 250, 500, 750, 1250, 1500, 1750, 2250, 2500, satu keliling penuh lewat Skyway | 14243 | sekarang | **[uji]** 1.215 mobil |
| Perilaku mengemudi (IDM), antre, tidak menyalip | a 1,4 b 2,2 s0 2 T 1,3; rumus 2.4 | `stepTraffic` (14792) | sekarang | inti kota hidup |
| Patuh lampu lalu lintas dan perlintasan trem | henti 18,5 m (simpang) dan 25,5 m (rel) dari pusat | 14808 sampai 14818 | sekarang | tanpa ini mobil menembus simpang |
| Jumlah mobil ikut jam | malam 30%, puncak 100%, siang 75%; berganti hanya > 350 m dari mata | `lalinDens` (14766), `lalinSwitch` | sekarang | sekaligus menghemat CPU |
| Bus kota 3 jalur, 24 bus, 72 halte [uji] | jalur za 500 merah, 1250 biru, 1750 hijau; 4 bus per arah; berhenti 15 sampai 25 s | 14248, 14447, 14819 | sekarang | nama dan warna jalur harus sama |
| Bus menepi ke kerb | lateral 7,0 ke 10,38 m, mulai 30 m sebelum, kembali 25 m sesudah, maks 2 m/s | 14830 | nanti | halus tetapi tidak wajib di slice pertama |
| Lampu jalan (4.228 tiang [uji]) | jarak 45 m, 13,5 m dari as (boulevard 21,5), sisi berseling 22,5 m | 14486 sampai 14505 | sekarang | bentuk utama malam |
| Lampu tiang cincin struktur (1.092 kepala [uji]) | tiap 40 m di za cincin + 9, tinggi 9 m | 14542, `RING_LAMP_S` (7111 [luar]) | sekarang | satu keluarga dengan lampu jalan |
| Kepala lampu menyala, kolam cahaya di tanah | warna (0,35 + 3,2n, 0,33 + 2,5n, 0,3 + 1,6n); kolam exp(-d2 / 81) x 1,5 x (1 0,72 0,42) | `updateTraffic` (14854), `lampPoolL` (1597 [luar]) | sekarang | hitung analitik di shader, jangan 5.320 OmniLight |
| Kerucut dan halo lampu di udara | 16 langkah sampai 160 m; muncul saat hujan, kabut, mendung | `lampFogMat` (15146) | nanti | Volumetric Fog + emisi fog, atau billboard halo |
| Lampu stadion, lampu halte trem, suar menara | stadion 0,4 + 4n; suar nyala 0,25 s tiap 1,5 s, 0,5 + 5n | 14858 sampai 14863 | sekarang (suar, halte), nanti (stadion) | sedikit objek, murah |
| Mural dinding (35 [uji]) | 3 gambar; gedung bata gaya 12, h >= 10, tinggi mulai 5 m, jarak antar mural >= 140 m, dilubangi di jendela | 14549 sampai 14674 | nanti | pakai Decal atau mesh dari data `mural` |
| Spanduk tiang lampu (473 [uji]) | 0,6 x 1,8 m, tinggi 4,3 sampai 6,1 m, 6 desain, teks "COPPER CORN" | 14598, 14675 | sekarang | identitas kota, murah |
| Exposure dan kurva warna ACES / AgX | 1,45; ACES Hill (bawaan) atau AgX | `TONE_GLSL` (15300), `toggleTm` (15288) | sekarang | lihat 2.7 untuk padanan Godot |
| Adaptasi mata | kunci 0,16, pangkat 0,6, batas 0,45 sampai 2,2, terang cepat 1,8/s, gelap lambat 0,4/s | `ADAPT` (15195), `lumMat` | sekarang | keluar terminal terasa silau |
| Grading otomatis menurut jam dan cuaca; mode netral, hangat, film, hitam putih, mati | LUT 32^3, campur 1,2 s; parameter di 2.8 | `GRADE` (15214), `gradeTarget` (15243) | sekarang (otomatis), nanti (pilihan) | suasana pagi, senja, malam |
| Bloom | 6 turun, 5 naik; ambang 1,15 lutut 0,4; bobot akhir 0,0833 | 15047 sampai 15074 | sekarang | Glow bawaan disetel ke angka ini |
| AO layar | GTAO radius 2 m, pudar 80 sampai 200 m, kekuatan efektif 0,5 | 14969 sampai 15046, 15405 | sekarang | SSAO Godot; jaga halus |
| Sunrays dari sunline dan end cap | 16 / 10 langkah, tirai lewat celah awan, garis layar 1,4 | `rayMat` (15080) | nanti | ciri khas, tetapi mahal; mulai dari versi layar saja |
| Kabut pagi menempel tanah | rho 0,0038 / m, tinggi 30 m, jam 4,8 sampai 9,5 | `groundMist` (15318), `ATMO` (10153 [luar]) | sekarang | sangat terasa; bisa masuk shader kabut kustom |
| Pantulan layar (SSR) | salinan frame lalu setengah resolusi | `ssrCopyMat` (15445) | sekarang | SSR bawaan Godot atau ReflectionProbe; batasi di GTX 1060 |
| TAA dan FXAA | TAA hanya Ultra (Tinggi opsional), 8 sampel Halton; lain FXAA | 15474 sampai 15549 | sekarang | pakai TAA / FXAA bawaan Godot |
| Noda lensa | bobot 0,08, hanya Ultra, menyala bila bloom lebar 3 sampai 8x sekitar | 15419, `LENS` (15511) | nanti | hiasan |
| Vignette dan butiran | 1 - 0,2 x dot(q,q) x 2,2; butiran 0,01 | 15428 sampai 15430 | sekarang | satu shader layar |
| Kedalaman bidang, foto, kamera rangefinder | 16 tap sudut emas, radius coc x 14 px di 1080p | `dof` (15351), `CAMX` (14910) | nanti | mode foto terpisah |
| LOD mengikuti lensa kamera | pusat geser r(k-1)/2, radius r(k+1)/2, k maks 3 / 2,5 / 2 / 1,5 / 1,25 | `lodShift` (14894), `lodSet` | nanti | perlu saat ada teropong / zoom |
| Lubang layar TV YouTube | piksel layar TV dibuat bening | `TVP` (15463) | tidak | khusus iframe browser |
| Efek dalam headset VR | satu mata per target, TAA dan SSR mati | cabang `XRC` | tidak | di luar versi pertama |
| Preset Ultra, Tinggi, Sedang, Rendah, Hemat (Q) dan turun otomatis | < 30 FPS selama 4 s: turun satu, jeda 6 s | `PRESETS` (16138), `autoPreset` (16182) | sekarang | tabel penuh di 2.10 |
| Tombol efek layar P, sunrays, SSR, adaptasi, warna, kurva | siklus Tinggi / Sedang / Mati | `cyclePost` (15730) dan tetangganya | sekarang (menu opsi) | jadikan menu setelan |
| Ambience angin, kota, dengung mesin | angin 0,02 x hembusan; kota kota^2 (0,02 + 0,05 siang); 50 / 100 / 150 Hz | `startAudio` (15762), `updateAudio` (16024) | sekarang | rekam ke OGG loop, volume dari rumus |
| Burung siang dan jangkrik malam | selang 1,5 + 5 acak / siang; jangkrik 0,25 + 0,6 acak | `chirp` (15910), `cricket` (15920), 16048 | sekarang | suara 3D acak |
| Langkah kaki 6 permukaan, mendarat | hard, grass, dirt, wood, tile, rubber; langkah 0,72 m jalan, 1,3 m lari | `STEP43` (15848), `playStep` | sekarang | gema sinus sudah pernah ditolak pemilik: jangan berdentum |
| Hujan terdengar, teredam di bawah atap | 0,05 x hujan, teduh 25% dan filter 900 Hz | 16061 | sekarang | |
| Keramaian orang dan mobil lewat dengan Doppler | orang < 25 m, 12 orang = penuh; mobil (1 - d/70)^2 | 16066 sampai 16088 | sekarang | |
| Bunyi penyeberangan, bel perlintasan, bel trem | tik 2900 Hz tiap 0,28 s / 1700 Hz tiap 1,1 s; bel 1850 Hz tiap 0,55 s; trem 1320 Hz dua kali | 16089 sampai 16109 | sekarang | tanda lingkungan yang berguna |
| Gema menurut ruang, pantulan ngarai gedung | ruang tertutup 0,32; kota 0,03 + 0,2 kota; tunda 0,12 - 0,06 kota s | 16040 | nanti | bus Reverb per Area3D |
| Suara pesawat: mesin, RCS, kokpit, penjepit dermaga | mesin 0,5 dorongan, lowpass 120 + 160 dorongan Hz | 15807, `portClank` (15988), 16110 | nanti | menyusul modul pesawat |
| Suara motor / mobil pemain, klakson | sudah di luar bagian (21085) | `motoAudio` (dipanggil 16059) | sekarang | rumus ringkas di 2.9 |
| Musik tema, musik generatif, file sendiri, mati (J) | 2 mp3 milik Bhakti, bus 0,7; generatif 6 akor x 14 s | `songLoad` (15962), `MUSIC` (15928) | sekarang (tema), nanti (generatif), tidak (file sendiri) | lagu ada di `shared/musik/*.data.js` |
| Suara nyala / mati (U) | master 0,9; kompresor -14 dB, rasio 3 | 15766, `toggleSound` (16019) | sekarang | |
| Bangku 2.234, tempat sampah 1.938, hidran 487, pot 48, panel 78, kotak surat 160 [uji] | aturan 3.2 | `FURN` (16196), `furn33` (16301) | sekarang | paling sering dilihat dari dekat |
| Lampu lalu lintas 722 tiang, muka merah kuning hijau | siklus 60 s; terang 1,8 + 2,6 malam, padam 0,06 | 16263, 16395, 16595 | sekarang | terhubung ke simulasi |
| Zebra cross 15.288 garis [uji] | 0,55 x 0,02 x 3,0 m, jarak 1,1 m, 84 per simpang | 16285, 16495 | sekarang | decal / tekstur jalan, bukan 15 ribu mesh |
| Kisi besi pohon 3.925, penyangga kayu 1.059 [uji] | 1,4 m; penyangga bila k < 0,86 dan hash < 0,6 | 16203, 16551 | sekarang | |
| Tonggak beton / besi, papan arah, kios koran, gerobak kopi | 48 / 173 / 17 / 7 / 9 [uji] | 16215 sampai 16237, 16557 | sekarang | ciri pusat kota |
| Bangku tepi sungai, danau, Skyway, taman | tiap 30 m / 28 m / 50 m / 18 sampai 20 m | 16509 sampai 16548 | sekarang | tempat duduk pemain dan warga |
| Kanopi toko, papan nama menonjol | 65% gedung, 85% modul; papan 30%; 8 dan 6 warna | 16669 sampai 16689 | sekarang | jalan toko hidup |
| Tangga darurat besi, tangga gantung, AC jendela | 55% gedung bata; AC 16% jendela | `fire` (16649), 16690 | nanti | detail; jadikan bagian modul gedung |
| Teras rumah: beranda, pergola, kanopi pintu, teras terbuka, batu pijakan | 35 / 25 / 20 / 20% rumah tunggal | `TERAS` (16723), 16799 | sekarang | permukiman tanpa ini kosong |
| Halaman belakang: dek, meja, payung, panggangan, ayunan, trampolin | dek 55% (deret 40%), meja 75%, payung 55%, panggangan 35%, ayunan 18%, trampolin 10% | 16813 sampai 16828 | sekarang | |
| Pelataran toko dan lahan parkir belakang | pelataran 4 m; 168 lahan, 2.326 petak 2,6 m, jalan masuk 6 m maks 60 m [uji] | 16831 sampai 16909 | sekarang | pengaruhi tanah (masker) dan parkir mobil |
| Masker halaman tanpa rumput | 1 m per piksel, R = beton, G = aspal | 16910 sampai 16930, `YARDM` | sekarang | jadi splatmap tanah |
| Ornamen rumah: daun jendela, kotak bunga, talang, pipa, pintu garasi, kotak surat | mulai 16954, selesai di luar bagian | `ORN36` | nanti | 94 ribu instance; lebih baik menyatu di model rumah |
| Kolider perabot | setengah ukuran di `COLL` (16416) | `addCollider` | sekarang | BoxShape3D sederhana |

Jumlah baris fitur: 73.

## 2. Rumus untuk disalin

### 2.1 Dasar

```
R = 1000; L = 8000; HALF_L = 4000; CIRC = 2 PI R = 6283,185307
ART = CIRC / 26 = 241,660973      jarak arteri memanjang (garis s = k ART)
ART_Z = 250                       jarak arteri melingkar (garis za = m 250)
ROAD: art 24, boulevard 40, local 10, ring 16, farm 6 (lebar m)
TRAM.s = 0; SKY_S = PI R = 3141,593 (k = 13, tidak ada jalan); RINGS_Z = 1000, 2000, ..., 7000
nearRing(za, m = 14) = ada z cincin dengan |za - z| < m     -> m = 4 dan 8 (za 1000, 2000) tidak punya arteri
modS(s) = posmod(s, CIRC);  wrapS(d) = posmod(d + CIRC/2, CIRC) - CIRC/2
sstep(a,b,x) = t t (3 - 2t), t = clamp((x-a)/(b-a), 0, 1)
n (malam) = 1 - sstep(5.8,7.2,h) * (1 - sstep(17.8,19.4,h))
day       = sstep(5.5,7.5,h) * (1 - sstep(17.5,19.5,h))
golden    = min(1, exp(-((h-18.2)/1.1)^2) + 0.6 exp(-((h-6.6)/0.9)^2))
generator acak: sd = (sd * 16807) % 2147483647; r = sd / 2147483647     (Lehmer; bilangan 64 bit GDScript aman)
hash posisi: fract(sin(a*12.9898 + b*78.233 [+ k*37.719]) * 43758.5453)
```

### 2.2 Kerangka di permukaan silinder [luar, 4192]

```gdscript
# X = tangen (+s), Y = atas (ke sumbu), Z = +za. Tangan kanan seperti Godot, jadi disalin langsung.
func surface(s: float, za: float, h := 0.0) -> Transform3D:
    var t := s / 1000.0
    var c := cos(t); var q := sin(t)
    return Transform3D(Basis(Vector3(-q, c, 0), Vector3(-c, -q, 0), Vector3(0, 0, 1)),
        Vector3((1000.0 - h) * c, (1000.0 - h) * q, za - 4000.0))
# instance = surface(s, za, groundH(s, za)) * rotasi Y sebesar a * skala;  a = atan2(fs, fz), depan model = +Z lokal
```
Model Godot lazim menghadap -Z. Pilih satu: ekspor Blender dengan depan +Z, atau tambah PI pada a.

### 2.3 Lajur mobil

```
satu lajur = (tipe, garis, lat, dir, seg0, L)
tipe 0 (searah za): s = garis + lat*dir ; za = seg0 + (dir>0 ? u : L-u) ; hadap (0, dir)
tipe 1 (keliling) : za = garis - lat*dir ; s = modS(seg0 + (dir>0 ? u : L-u)) ; hadap (dir, 0)
arteri memanjang  k 1..25 kecuali 13, lat 3,2 dan 7,0, seg0 160, L 3030, jarak awal 110 / 190 m
arteri melingkar  za = m 250 (m 1,2,3,5,6,7,9,10), lat 3,2 dan 7,0, seg0 SKY_S + 30, L CIRC, jarak 130 / 230 m
boulevard         garis 0, lat 11,0 dan 14,8, seg0 160, L 7690; jarak 110 / 170 m bila za < 3200, selain itu 420 m
jarak antar mobil awal = gap * (0,6 + 0,8 r)
v0 = 11 + 5r m/s (boulevard 12 + 5r, bus 10 + 1,2r); generator lajur sd 24680, jenis bodi 24404, bus 24420
panjang untuk antre: len = 2 h + 0,6 (sedan 5,0; bus 12,6)
seed mobil = fract(sin(i*12.9898 + 78.233)*43758.5453)
PAINT = #e8e8e6 #1d1f22 #8c9196 #9a1c1c #1f3a66 #c9c3b5 #2f5a3a #d8a23a #5a6470 #f2f2f0 ; taksi #e9b10e
```

### 2.4 Simulasi (IDM), per lajur, mobil terurut u, tidak menyalip

```
A = 1.4  B = 2.2  s0 = 2.0  T = 1.3  look = 160 ; sub-langkah h = dt / ceil(dt / 0.05)
ob(gap, vl, s) = -A * ((s + max(0, v*T + v*(v - vl) / (2*sqrt(A*B)))) / max(gap, 0.05))^2
acc = A * (1 - (v/v0)^4)
tambah = min dari (bukan jumlah):
  mobil depan menyala: gap = posmod(uDepan - u, L) - (lenDepan + len)/2 ; bila < 160: ob(gap, vDepan, 2.0)
  garis henti: ds = posmod(uHenti - u, L)  (ds > L - 40 = baru lewat, pindah ke garis berikutnya)
     merah atau palang tertutup: blok bila ds > v^2/14 ; kuning: blok bila ds > v^2/7 + 1 ; blok -> ob(ds, 0, 0.8)
  halte bus: ob(ds, 0, 0.4)
acc += tambah ; v = max(0, v + max(-9, acc)*h) ; u = (u + v*h) % L
rem = (acc < -0.6 atau v < 0.3) ; putar roda += v*h / (0.3*ws)
garis henti di u = uSimpang - 18.5 (lampu) atau - 25.5 (rel trem, k = 0)
saat muat: 300 langkah 0,1 s dulu agar antrean sudah wajar
```
Lampu [luar, 13284]: `p = posmod(t - m*18.5 - k*17.9, 60)`; sumbu 1 (melingkar) `p = (p + 30) % 60`; hijau p < 26, kuning < 29, selain itu merah. `t` = waktu simulasi detik.
Perlintasan trem [luar, 13295]: tertutup bila ujung trem (panjang 18 m) < 30 m dari jalan, atau mendekat dan tiba dalam 10 s. m = 1, 2, 3, 5, 6, 7, 9, 10.
Kepadatan: `dens = 0.3 + 0.7*S(5,7,h)*(1-S(21,23.5,h)) - 0.25*S(9,10,h)*(1-S(15,16,h))`. Mobil i menyala bila `(i*0.6180339) % 1 <= traffic_preset * dens`; bus selalu. Berganti hanya bila > 350 m dari mata dan celah depan belakang >= 1,5 m; semua sekaligus bila jam melompat > 0,5.
Uji otomatis yang bisa ditiru: `tools/uji_lalu_lintas.py` (30 menit, nol tabrakan trem, nol tumpang tindih, nol konflik simpang).

### 2.5 Bus

```
jalur: 1 za 500 #c8312a | 2 za 1250 #2a5fc4 | 3 za 1750 #2f9a4a ; lat 7,0 ; 4 bus per arah, sebar rata
u awal = ((b + 0.37*jalur + (dir>0 ? 0 : 0.5)) / 4 * CIRC) % CIRC ; < 16 m dari mobil -> pindah ke tengah celah
halte: 12 per arah per jalur (72 total [uji], tidak ada yang dibuang), za = jalur - 13,8*dir, jarak target CIRC/12 = 523,6 m
  u berhenti = pusat bus, 5 m di belakang tiang halte (pintu depan sejajar halte)
berhenti bila ds < 2.5 dan v < 0.6 ; tunggu 15 + 10r s ; dwell -> percepatan -9
menepi: k = max(ds < L-40 ? S(30, 6, ds) : 0, 1 - S(0, 25, jarak sejak berangkat)) ; k = 1 saat dwell
  (S(30,6,x) = sstep dengan a > b, menurun: 1 di 6 m, 0 di 30 m)
  lateral sasaran = 7 + 3,38 k ; berubah maks 2 m/s. Mobil di belakang tetap menunggu
```

### 2.6 Lampu jalan

```
tiang arteri memanjang: k 1..25 kecuali 13, sisi -1/+1, s = k ART + sisi*13,5, za = 150 (+22,5 bila sisi -1) langkah 45 sampai < 2600
  lewati bila |za - simpang 250| < 16, di air (margin 2), sungai (margin 6)
boulevard: s = sisi*21,5, aturan sama, juga lewati nearRing(za, 14)
arteri melingkar: za = m 250 + sisi*13,5, s = 0 (+22,5 bila sisi -1) langkah 45; lewati bila |s - k ART| < 16 atau |s - SKY_S| < 40
rotasi Y = atan2(fs, fz), lengan ke jalan; fs = -sisi (memanjang) atau fz = -sisi (melingkar)
tiang: 8 m segi delapan meruncing jari 0,118 ke 0,075; alas 0,44 m; lengan lengkung sampai z 1,36; rumah lampu 0,36 x 0,62 di (0; 7,79; 1,5); kepala bercahaya 0,28 x 0,04 x 0,5 di (0; 7,77; 1,5)
warna kepala (HDR) = (0.35 + 3.2 n, 0.33 + 2.5 n, 0.3 + 1.6 n)
tiang cincin: za = z cincin + 9, tiap 40 m keliling, kepala di tinggi 9,08
kolam cahaya di tanah: pool = jumlah exp(-(d^2 + dz^2) / 81) atas lampu terdekat kedua sisi, batas 30 m; cincin 0,8x
cahaya = (1, 0.72, 0.42) * 1.5 * n * pool * (0.45 + 0.55*max(dot(N,up),0)) * (1 - smoothstep(6, 18, tinggi))
```
Shader Godot: hitung lampu terdekat dari (s, za) dengan rumus `lampPoolL` (1597), tidak perlu tekstur atau lampu sungguhan. Garis memutar cocok dengan tiang karena aturannya sama.
Sorot mobil di aspal (aditif, warna (1; 0,86; 0,64) x n x 0,16): `w = 0.35 + 0.07 z; lat = exp(-(x-0.65)^2/w^2) + exp(-(x+0.65)^2/w^2); al = S(1.6,4.5,z)*(1-S(6,15,z))*3/(2+0.25z); tepi = 1 - S(0.5,1,|x|/(1.6+0.2414(z-1.6))); hasil = min(lat,1)*al*tepi`. Quad 3 x 5 titik z 1,6 sampai 19, diangkat `x_tangen^2 / (2R)` agar ikut lengkung.

### 2.7 Urutan efek layar, exposure, tonemap

Urutan komposit: HDR, DOF, kamera, AO, kabut tanah, sunrays, cahaya lampu udara, bloom, noda lensa, lalu `c * 1.45 * mAd * WB`, tone, vignette, sRGB, LUT, butiran, lalu TAA atau FXAA. WB 6500 K = (1, 1, 1).

```glsl
// ACES (Stephen Hill), mat3 kolom demi kolom, tanpa bias 1,8 dan tanpa titik putih
const mat3 m1 = mat3(vec3(0.59719,0.07600,0.02840), vec3(0.35458,0.90834,0.13383), vec3(0.04823,0.01566,0.83777));
const mat3 m2 = mat3(vec3(1.60475,-0.10208,-0.00327), vec3(-0.53108,1.10813,-0.07276), vec3(-0.07367,-0.00605,1.07602));
vec3 aces(vec3 x){ vec3 v = m1*x; vec3 a = v*(v+0.0245786)-0.000090537; vec3 b = v*(0.983729*v+0.4329510)+0.238081; return clamp(m2*(a/b),0.0,1.0); }
vec3 srgb(vec3 c){ c=max(c,vec3(0.0)); return mix(c*12.92, 1.055*pow(c,vec3(1.0/2.4))-0.055, step(0.0031308,c)); }
vignette: c *= 1.0 - 0.2*dot(q,q)*2.2;  q = uv - 0.5
butiran : c += (fract(sin(dot(uv*1000.0, vec2(12.9898,78.233)))*43758.5453) - 0.5) * 0.01
```
ACES bawaan Godot memakai kurva yang sama, tetapi seingat saya mengalikan masukan 1,8 dan membagi titik putih. Bila benar, `tonemap_exposure = 1,45 / 1,8 = 0,806` dan `tonemap_white` besar (16) mendekati aslinya. Ini belum diuji; periksa di source Godot 4.8 atau pakai shader sendiri.
AgX (pilihan): matriks dan polinom di `shared/post.js` baris 187 sampai 209; masukan x 1,1, look pangkat 1,35, keluaran pangkat 2,2.

Adaptasi mata:
```
Lrata = exp( sum(w log max(lum,1e-4)) / sum w ), grid 16 x 12, w = exp(-2 dot(d,d)), d = (uv-0.5)*(1.6,1.2), lum = Rec.709
Lada += (Lrata - Lada) * (1 - exp(-dt * (Lrata > Lada ? 1.8 : 0.4)))
mAd = clamp(pow(0.16 / Lada, 0.6), 0.45, 2.2)
```
Auto exposure Godot memakai rata-rata lain; rumus ini aman ditulis di Compositor Effect.

Bloom:
```
turun[0] dari HDR: 4 tap pojok 1 texel, bobot Karis 1/(1+lum), lalu ambang:
  br = max(rgb); rq = clamp(br - 1.15 + 0.4, 0, 0.8)^2 / (1.6001); c *= max(rq, br - 1.15)/max(br,1e-4); c = min(c, 30)
turun[1..5]: rata-rata 4 tap. naik[4..0] = turun[i] + tenda 3x3 (4,2,1)/16 dari tingkat bawah
c += naik[0] * 0.5/6        (kamera luar tanpa TAA x 0,6)
Glow Godot: hdr_threshold 1,15, mode Additive, 6 tingkat dengan bobot sama, intensitas disetel sampai cocok
noda lensa (Ultra): c += naik[2] * noda.r * 0.08 * S(3, 8, lum(naik[2]) / lum(turun[5]))
```
AO: radius 2 m, dibatasi 0,12 tinggi layar; Tinggi 2 arah x 4 langkah, Ultra 3 x 6; pudar 80 sampai 200 m; penghalang di bawah 5 sampai 15 cm diabaikan (agar zebra tidak berpita gelap); blur 4 x 4 sadar kedalaman (toleransi 5%).
Pemakaian: `Lx = lum(c)*1.45; al = clamp(Lx/(Lx+0.6), 0.1, 0.9); v = max(v, ((v*(2.0404al-0.3324) + (-4.7951al+0.6417))*v + (2.7552al+0.6903))*v); c *= mix(1, min(v,1), 0.5*(1 - 0.6*S(0.5,1.6,Lx)))`. Angka 0,5 = nilai efektif, lihat 0.1.
Tanpa AO di kamera luar stasiun; ada di pesawat.

Sunrays: `str = sunline * (0.7 + 0.9 golden) * (1 - 0.6 mendung)`, sunline = (0.04 + 0.9 day)(1 - 0.5 mendung); haze 0,0007, beam 2,5e-6, dark 1,6, streak 1,4. Bagian layar: 12 langkah ke titik sunline terdekat, jangkauan 0,45, peluruhan 0,9 per langkah, sumber = turun[0] dipotong 4. Bagian volume: L = min(jarak, 8500), sampel t = L x^2, awan menutup di r 560 sampai 760 m. Rumus lengkap 15086 sampai 15136.
Kabut pagi: `mist = S(4.8,6,h)*(1-S(7.2,9.5,h))*(1-mendung)`; `tau = integral exp(-(R-r)/30) ds * 0.0038*mist`, 12 sampel rapat di dua ujung; `c = mix(c, warnaKabut, 1-exp(-tau))`. Kabut umum: `1 - exp(-(d*rho)^2)`, rho = 0,00015*(1 + 0,25 tutupan + 0,9 mendung) + 0,00015*mist.
Cahaya lampu di udara: L = min(jarak,160), 16 sampel; `kerucut = pool^3*(1-S(6.5,8.6,tinggi))`; `halo = min(1, haze/0.01)*pool^4*exp(-(tinggi-8)^2/5)*1.6`; haze = 0,026 hujan + 0,012 mist + 0,002 mendung; sigma = 0,0006 + haze; warna (1; 0,72; 0,42)*1,5*n. Hanya Ultra dan Tinggi.

### 2.8 Grading

Urutan per piksel (sRGB 0..1): `v = c*gain + lift*(1-c); v = pow(max(v,0), 1/gamma); l = lum709(v); v = l + (v-l)*sat; v = (v-0.45)*con + 0.45; v += sh*(1-l)^2 + hi*l^2`. Cukup murah untuk dihitung langsung di shader, tidak perlu LUT.

| Nuansa | lift | gain | sat | con | sh | hi |
|---|---|---|---|---|---|---|
| siang | 0 | 1 | 1,04 | 1,03 | 0 | 0 |
| pagi | 0,012 0,009 0,004 | 1,03 1 0,96 | 0,9 | 0,96 | 0 | 0 |
| senja | 0 | 1 | 1,06 | 1,04 | -0,006 0 0,016 | 0,035 0,014 -0,012 |
| malam | 0 | 1 | 0,9 | 1,05 | -0,004 0,005 0,018 | 0,012 0,005 -0,006 |
| hujan | 0 | 0,98 0,99 1,02 | 0,8 | 0,94 | 0 | 0 |
| gerhana | 0 | 1 | 0,86 | 1 | 0 0,004 0,016 | -0,006 0 0,01 |
| hangat | 0,008 0,004 0 | 1,05 1,01 0,93 | 1,02 | 1 | 0 | 0 |
| film | 0,03 0,03 0,035 | 0,98 0,97 0,94 | 0,88 | 1,08 | -0,01 0,006 0,02 | 0,025 0,012 -0,01 |
| bw | 0 | 1 | 0 | 1,1 | 0 | 0 |

Gamma selalu 1. Otomatis: `o = mix(malam, siang, day); mix(o, senja, golden*0.8*(1-ov)); mix(o, pagi, mist*0.8); mix(o, hujan, max(ov,hujan)*0.8); mix(o, gerhana, (1-ecl)*0.5*day)`. Di luar stasiun netral. Haluskan 1,2 s.

### 2.9 Audio

Master 0,9, kompresor -14 dB rasio 3. Gema: impuls 4,5 s, amplop (1 - t)^3,2, balik 0,55. Kecuali disebut, tetapan waktu perubahan 0,8 s.

```
kota  = za 150..2700: min(1, 1.3*cityDensity(s, min(za,2500))) * (1 - S(2400,2650,za))
alam  = za > 2550 dan bukan 6400..6900 ? 1 : 0.25 ; terbuka = za > 2550 ? 1 : 0.15 ; k = 1 di dalam stasiun
angin : derau pink bandpass Q 0,4 f 250 + 350*gust ; volume k*terbuka*0.02*max(0, gust-0.35)/0.65
kota  : derau cokelat lowpass 260 ; k*kota^2*(0.02 + 0.05*day)
dengung: 50 Hz 0,6 + 100 Hz 0,3 + 150 Hz 0,12 ; 0,012 di za < 150, > 7850, atau utilitas
hujan : derau putih bandpass 2600 (teduh 900) 0,05*rk (teduh x 0,25) + pink lowpass 500 0,03*rk
keramaian: pink bandpass 650 ; 0.02*min(1, orang dalam 25 m / 12)
mobil : kc = max(0,1-d/70)^2*min(1,v/12) ; putih bandpass 600+40v 0,05 kc ; cokelat lowpass 140 0,05 kc
Doppler: laju main clamp(343/(343+vr), 0.87, 1.15)
burung : alam > 0,5 dan day > 0,3: 2..5 kicau, dasar 2600..4800 Hz, naik x 1,2..1,6 dalam 60 ms, volume 0,018
         selang (1.5 + 5r/day)/(1 + 1.5*hutan) s ; jarak acak 6..26 m, tinggi 3..11 m
jangkrik: day < 0,4: 4300..4800 Hz, 4 pulsa tiap 45 ms, 0,008*(1-day), selang 0,25 + 0,6r s
penyeberangan (< 26 m dari simpang): boleh jalan 2900 Hz tiap 0,28 s, tunggu 1700 Hz tiap 1,1 s, volume 0,012
bel perlintasan (tertutup, < 150 m): 1850 Hz tiap 0,55 s, 0,05*(1-d/150)
bel trem berangkat (< 250 m): 1320 Hz dua kali selang 0,28 s, 0,08*(1-d/250), meluruh 0,9 s
ding = parsial 1, 2,76, 5,4 dengan bobot 1, 0,45, 0,2
```
Langkah kaki, hanya derau (`STEP43`): [tumit Hz, vol, berat Hz, vol, gulir Hz, vol, lama s, butir Hz, vol, jumlah]
hard [1700 .07 240 .05 1100 .03 .08 0 0 0], grass [0 0 200 .035 700 .03 .16 3200 .012 6], dirt [900 .03 220 .045 900 .035 .12 2200 .016 8], wood [800 .06 320 .07 900 .025 .08 0 0 0], tile [2400 .065 260 .04 1500 .025 .06 0 0 0], rubber [600 .03 220 .05 700 .025 .07 0 0 0].
Tumit bandpass Q 0,7 40 ms, berat lowpass 70 ms, gulir mulai 90 ms (lari 50 ms). Volume jalan 1, lari 1,3, mendarat 2,2. Permukaan dari warna peta tanah: sat < 0,15 hard; r > g dan sat > 0,3 dirt; lain grass.
Mesin kendaraan pemain [luar, 21085]: `cyc = max(3, rpm/(mobil ? 60 : 120))`; gergaji 2 cyc 0,55, kotak cyc 0,3, gergaji 4,02 cyc 0,12; lowpass mobil 120 + 0,05 rpm + 280 gas, motor 170 + 0,085 rpm + 450 gas; volume mobil 0,035 + 0,05 gas, motor 0,05 + 0,075 gas. Klakson 415 + 498 Hz.
Musik generatif (MIDI): [50 57 62 66 69 76] [47 54 59 62 66 73] [43 50 55 59 62 69 73] [45 52 57 62 64 71] [42 49 54 57 61 66] [43 50 55 59 66 71], tiap akor 14 s, harmonik 1 2 3 4 8 = 1 .45 .22 .12 .04; nada piano 70% tiap 2,2 sampai 7,7 s dari [62 64 66 69 71 74 76 78 81].
Musik tema: `shared/musik/tema1.data.js` (9,9 menit) dan `tema2.data.js` (10,7 menit), mp3 64 kbps base64 karya Bhakti. Ambil teks di antara tanda kutip lalu dekode base64 menjadi `.mp3`. Untuk rilis lebih baik minta master asli.

### 2.10 Preset

| | Ultra | Tinggi | Sedang | Rendah | Hemat |
|---|---|---|---|---|---|
| batas DPR | 2,0 | 1,5 | 1,25 | 1,0 | 0,85 |
| vegetasi / efek layar | 0 / Tinggi | 0 / Tinggi | 1 / Sedang (tanpa AO) | 2 / Mati | 2 / Mati |
| bayangan | ya | ya | ya | tidak | tidak |
| lalu lintas | 1 | 1 | 0,6 | 0,35 | 0,25 |
| GTAO / sunrays langkah | 3x6 / 16 | 2x4 / 10 | - / 0 | - / 0 | - / 0 |
| radius mobil detail m | 150 | 120 | 80 | 40 | 0 |
| daun jatuh | 3000 | 2200 | 1500 | 900 | 0 |
| detail material, SSR kaca, kabut tanah, cahaya udara, jendela bergantian | ya | ya | tidak | tidak | tidak |
| TAA / noda lensa | ya / ya | pilihan / tidak | tidak | tidak | tidak |

Mode Mati tetap memakai exposure 1,45, adaptasi, kurva, vignette, grading, butiran 0,012 bergerak. Untuk GTX 1060 6 GB, sasaran awal wajar = Tinggi.

## 3. Data peta

### 3.1 Konvensi

s = busur keliling 0 sampai 6283,185 m (s 0 = rel trem, 3141,59 = tengah jendela Skyway), za = 0 di end cap A sampai 8000, semua meter, sudut radian. Dunia: x = r cos(s/R), y = r sin(s/R), z = za - 4000, r = R - tinggi. Lokal instance: X = +s, Y = ke sumbu, Z = +za, lalu diputar a di Y; a 0 menghadap +za, a PI/2 menghadap +s.

| Larik / objek | Baris | Isi |
|---|---|---|
| `lamps` (lokal blok, tidak bisa dibaca dari luar) | 14487 | [s, za, fs, fz]; ambil dari `TRAFFIC.heads.instanceMatrix`, 4.228 pertama = tiang |
| `TRAFFIC.lanes` | 14443 | {type, line, lat, dir, seg0, L, cars, stops:[{u, kind 'sig' / 'tram', k, m, axis, j}], busStops} ; 132 lajur |
| `TRAFFIC.carList` | 14443 | {i, u, v, v0, brake, on, body, len, sp, sd, bus} |
| atribut `aLane` vec4 | 14273 | (tipe, garis, lat, dir); lat bus berubah saat menepi |
| atribut `aMove` vec4 | 14274 | (p0, v0, seg0, L) |
| atribut `aSim` vec3 | 14410 | (u sekarang, rem 0/1, tampil 0/1) tiap frame |
| `aPaint` vec3, `aBody` float, `aNear` float | 14275, 14276, 14413 | warna linear; jenis 0..6; 1 = digambar bentuk detail |
| `aCnP` vec4, `aCnT` vec3 | 14714 | (s, za, hadap s, hadap za); (putar roda, pudar, rem) |
| `BUS.lines / buses / stops` | 14248, 14469 | stops {line 0..2, dir, s, za, u} |
| `FURN.sigMeta` | 16491 | [k, m, sumbu] per muka lampu, urut sama dengan kind `signalLamp`; 4 per simpang, dua pertama sumbu 0 |
| `XING.ms` | 13295 [luar] | m perlintasan trem |
| `PARKED` | 17061 [luar] | 4.882 mobil [uji], 1.238 di antaranya di lahan parkir; penempatan ada di kind `r22carP` dan `r24carP1..4` |
| `TERAS.lots` | 16900 | {s0, s1, z0, z1, side 0 +za / 1 -za / 2 +s / 3 -s, drive [s0,s1,z0,z1], slots [s, za, a, sejajar za], cars} |
| `KOTA36.muralAt` | 14672 | [s, za, nx, nz, setengah tebal, tinggi tengah], pusat = pusat gedung |
| `COL.items` | 4842 [luar] | [s, za, setengah s, setengah za], kotak sejajar sumbu |

Tiap `FURN.kinds[k]` = {mesh, mats Float32 n x 16 (kolom demi kolom, dunia), ps (s), pz (za), n, range (m), idx, cols (rgb linear n x 3) atau null}. `mesh.instanceMatrix` hanya berisi yang dekat; **selalu ambil `mats`**.

### 3.2 Kind dari bagian ini (n [uji], ukuran m)

Kolider = setengah lebar x setengah tebal. Semua alas di y 0, depan +z.

| Kind | n | Radius | Ukuran (lebar x tinggi x tebal) dan bentuk | Kolider | Aturan tempat |
|---|---|---|---|---|---|
| bench | 2234 | 320 | 1,8 x 0,9 x 0,6; 4 papan duduk y 0,45, 3 papan sandaran miring 11,5 derajat, rangka besi x +-0,8 | 0,9 x 0,3 | trotoar pusat / menengah tiap 90 m di antara lampu, taman, sungai, danau, Skyway |
| bin | 1938 | 280 | silinder jari 0,27 sampai 0,3, tinggi 1,0; lubang di depan | 0,3 | 1,6 m di samping bangku; ujung halte trem |
| hydrant | 487 | 260 | tinggi 0,71, badan jari 0,12, 3 nozzle | 0,2 | sudut simpang arteri dan jalan lokal |
| planter | 48 | 320 | 1,38 x 1,3 x 1,38; pot beton 0,64, 5 semak, bunga | 0,65 | trotoar pusat, bergantian dengan bangku |
| signal | 722 | 700 | tiang 6 m, lengan ke z 4,9 pada y 6,1; kepala 0,36 x 1,0 x 0,3 di (0; 5,2; 4,9); kotak pejalan 0,3 x 0,8 di y 2,6; papan jalan 1,34 x 0,3 di y 3,6 dan 3,95 | 0,14 | 4 sudut simpang, 12,8 m dari as |
| signalLamp | 728 | 700 | muka 0,2 x 0,2, merah y 5,5 kuning 5,2 hijau 4,9, dua sisi z 4,74 dan 5,06 | tidak | lihat 0.2 |
| cabinet | 78 | 260 | 0,96 x 1,34 x 0,5 | 0,45 x 0,25 | trotoar menengah |
| mailbox | 160 | 240 | 0,5 x 1,32 x 0,45, biru | 0,28 x 0,25 | sudut simpang permukiman / tepi |
| zebra | 15288 | 260 | 0,55 x 0,02 x 3,0, #d9d9d4 | tidak | 21 garis x 4 kaki x 182 simpang, 14,2 m dari pusat |
| grate / stake | 3925 / 1059 | 160 / 200 | kisi 1,4 x 1,4; tiang penyangga 2,1 m jarak 1,16 | tidak | `STREET_TREES` |
| bollardA / B | 48 / 173 | 180 | beton jari 0,18 tinggi 0,82 / besi jari 0,085 tinggi 1,06 | 0,18 / 0,1 | ujung zebra, +-1,9 m, pusat / menengah |
| signA / signB | 9 / 8 | 220 | tiang 2,95; 3 / 2 lengan 0,88 x 0,19 pada y 2,05 sampai 2,55, hijau tua | 0,1 | satu sudut simpang |
| kioskA / kioskB | 7 / 9 | 260 / 240 | kios koran 2,6 x 2,3 x 1,9 hijau / gerobak kopi 2,0 x 2,33 x 1,2 atap belang | 1,1 x 0,75 / 1,0 x 0,55 | trotoar pusat tiap 135 m, 40% |
| r22fireA / B / T | 670 / 503 / 294 | 170 | bordes 5 x 1,2, pagar 1,0, tangga naik 3,2 m ke kanan / kiri / tanpa | tidak | 4,2 + 3,2 f dari tanah, skala x = (2 bay - 0,4)/5 |
| r22ladder | 294 | 120 | 0,44 x 2,2 menggantung di z 1,05 | tidak | bawah bordes pertama |
| r22ac | 1603 | 110 | 0,66 x 0,42 x 0,5 | tidak | ambang jendela, 16% |
| r22awning | 1102 | 220 | 1 (skala x) x 0,83 x 1,1, miring, rumbai 0,28 | tidak | y 3,0, warna 8 pilihan |
| r22blade | 165 | 180 | 0,1 x 1,5 x 0,75 | tidak | y 4,45, warna 6 pilihan |
| t32porch | 2014 | 220 | 6 x 3,1 x 2,6 (skala x lebar/6), 4 tiang, pagar | pw/2 x 1,1 | depan pintu |
| t32canopy | 4569 | 150 | lantai 2,4 x 1,4, atap 1,9 x 0,95 di y 2,5 | tidak | depan pintu |
| t32pergola | 1443 | 180 | 4,6 x 2,9 x 2,8 kayu | 2,25 x 1,3 | depan pintu |
| t32terrace | 3429 | 120 | 4 x 0,1 x 2,4 | tidak | depan pintu, deret diskalakan |
| t32stone | 35269 | 90 | 0,65 x 0,08 x 0,45 | tidak | jalur pintu ke jalan tiap 0,62 sampai 0,75 m |
| t32deck | 4652 | 160 | 4 x 0,3 x 3,5 + anak tangga | lebar/2 x 1,75 | dinding belakang |
| t32table / umbrella | 4169 / 1929 | 110 / 150 | meja jari 0,5 tinggi 0,76 + 4 kursi jari 0,85; payung jari 1,35 tinggi 2,5 | tidak | di dek (y 0,3) atau teras (y 0,1) |
| t32grill / swing / tramp | 1644 / 320 / 157 | 80 / 130 / 130 | panggangan 0,6 x 0,88; ayunan 2,7 x 2,25 x 1,5; trampolin jari 1,85 tinggi 0,9 | - / 1,4 x 0,5 / 1,8 | halaman belakang |
| t32stall | 2662 | 120 | garis 0,1 x 4,8 + penahan roda 1,7 x 0,12 di x 1,3 | tidak | lahan parkir tiap 2,6 m |

Warna instance (`cols`) adalah **pengali** untuk bangku, tempat sampah, hidran, pot, panel, kotak surat, tiang lampu lalu lintas, dan **warna penuh** untuk kanopi, papan nama, payung, badan mobil.

### 3.3 Kind yang masuk `FURN.kinds` dari luar bagian ini (jumlah [uji])

Ornamen rumah `o36`: shutter 20162, fboxA 7054, fboxB 7501, gutter 26370, pipe 14667, elbow 14667, garage 160, mailbox 3508. Atap gedung `g34`: para 20300, fan 11195, slat 9835, door 91, slab 91, rod 2156. Mobil parkir: `r22carP` 2141 (sedan + taksi), `r24carP1` 1074 hatchback, `P2` 848 SUV, `P3` 410 van, `P4` 409 pickup; kind `T`, `W`, `L` = kaca, roda, lampu mobil yang sama, jangan dihitung lagi. Halte bus: busStop / C / G / S 72 (5,4 x 2,6 x 1,8). Kafe dan plaza: cafeTable 88, cafeChair 176, cafePole 88, umb0..3 18 / 23 / 20 / 27, cafeBulb 88, bulbPole 120, bulb 860, bike 17, bikeRack 8.

### 3.4 Dimensi kendaraan (m) [luar, 13312]

| Jenis | Panjang | Lebar bodi | Tinggi | Poros depan / belakang | Jari roda |
|---|---|---|---|---|---|
| sedan / taksi | 4,4 | 1,82 | 1,45 (taksi 1,60) | +1,35 / -1,35 | 0,30 |
| hatchback | 4,0 | 1,79 | 1,48 | 1,25 / -1,3 | 0,30 |
| SUV | 4,6 | 1,92 | 1,80 | 1,45 / -1,45 | 0,354 |
| van | 5,0 | 1,97 | 2,08 | 1,6 / -1,7 | 0,315 |
| pickup | 5,3 | 1,93 | 1,78 | 1,75 / -1,8 | 0,345 |
| bus | 12,0 | 2,55 | 3,10 | 3,3 / -2,6 | 0,45 |

Pintu bus di sisi +x (kiri pengemudi, sisi trotoar), z 4,3 sampai 5,4 dan -1,5 sampai -0,4. Penampang penuh di `CAR_SHAPE` (13380).

### 3.5 Mengambil semua penempatan dari halaman yang jalan

`window.__station.FURN` tersedia tanpa mengubah source. Tunggu `window.__stationReady`, lalu di konsol:

```js
const R = 1000, C = 2 * Math.PI * R, out = {};
for (const [k, K] of Object.entries(__station.FURN.kinds)) {
  out[k] = { range: K.range, items: [] };
  for (let i = 0; i < K.n; i++) {
    const m = K.mats.subarray(i * 16, i * 16 + 16), L = (a) => Math.hypot(m[a], m[a + 1], m[a + 2]);
    const sx = L(0), sy = L(4), sz = L(8), co = -m[4] / sy, si = -m[5] / sy;       // sudut kerangka dari kolom Y
    out[k].items.push([((Math.atan2(si, co) * R) % C + C) % C, m[14] + 4000,       // s, za
      R - (m[12] * co + m[13] * si), Math.atan2((-m[8] * si + m[9] * co) / sz, m[10] / sz), sx, sy, sz,   // tinggi, rotasi Y, skala
      -m[12] * si + m[13] * co, ...(K.cols ? K.cols.subarray(i * 3, i * 3 + 3) : [])]);   // geser tangen lx, warna linear
  }
}
copy(JSON.stringify(out));
```
Yang tidak ada di `__station` (lokal modul, misalnya `CAR_TYPES`, `STREET_TREES`) perlu harness `game/ekspor/peramban.py` yang menyisipkan `window.__ev`. `FURN.lastS = 1e9` memaksa daftar LOD dihitung ulang.

### 3.6 Berkas ekspor

`docs/app/inventaris/copper5_penempatan.json`, dibuat dari halaman yang jalan, tanpa mengubah repo:
- `furn[kind]` = daftar [s, za, h, rotY, sx, sy, sz, lx, r, g, b]; rgb hanya untuk kind berwarna, linear. `lx` bukan nol hanya untuk kind yang menempel di gedung (`r22`): Transform = surface(s, za, h), geser lx di X, rotasi rotY, skala.
- `range[kind]`, `sigMeta`, `lampuJalan` [s, za, h, rotY] (4.228 tiang lalu 1.092 kepala tiang cincin), `mobil` (kolom di `mobilKolom`, p0 = posisi awal sebelum simulasi), `halte` [jalur, dir, s, za, u], `bus`, `lahanParkir`, `mural`, `jenisMobil`.
- `h` sudah termasuk tinggi tanah halaman web. Bila medan Godot berbeda, jatuhkan ulang ke tanah.
- Kolom `lat` bus di `mobil` diambil saat sebagian bus mungkin sedang menepi; nilai dasarnya 7,0.
- Kind yang dipisah per bahan (cat, kaca, roda, lampu) menunjuk mobil yang sama; untuk Godot cukup kind cat, dengan taksi dikenali dari warna.

## 4. Cakupan baca

- **Dibaca penuh, berurutan, setiap baris: 13721 sampai 16964 (3.244 baris).** Tidak ada baris di bagian ini yang dilewati atau hanya di-grep.
- Dibaca terarah di luar bagian, hanya untuk angka yang dirujuk (sebagian baris panjang terpotong): 1331-1368, 1408-1475, 1490-1540, 1590-1700, 1820-1860, 1916-1960, 4192-4205, 4335-4500, 4560-4600, 4675-4690, 4842-5010, 5211-5262, 6900-6992, 7019-7040, 7105-7118, 8640-8660, 9864-9885, 10033-10040, 10140-10215, 13275-13460, 16965-17350, 17455-17520, 18360-18450, 21085-21125, 26541-26544, dan `shared/post.js` penuh. Bagian-bagian itu **bukan** laporan lengkap; pegang laporan bagian lain.
- Diuji di halaman yang jalan (WebKitGTK, preset Tinggi, jam 21): semua angka bertanda [uji], nilai uniform komposit, dan 6 muka lampu yang salah tempat.
- Tidak diuji: padanan ACES / Glow / SSAO di Godot, biaya IDM di GDScript, suara (hanya dibaca dari kode), dan FPS di GTX 1060.
