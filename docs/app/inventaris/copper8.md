# Copper Corn Station, bagian 8: baris 23604 sampai 26659

Sumber: `experiences/cooper-station/index.html`. Isi bagian ini: sisa modul bus 38 (penumpang, peta, cap), rumah pemain 38h sampai 39e, duduk 43b, seleksi bayangan, foto bebas, kamera rangefinder, tur sinematik, gamepad, cek paspor, `worldStep`, probe pantulan, `frameRaw`, peta cahaya, pemilih awal, hook uji, VR.

Tanda (*) = didefinisikan di luar bagianku tetapi dibaca karena dipakai langsung. "Nilai hidup" = dibaca dari halaman web yang sedang berjalan lewat `window.__station`, bukan dihitung sendiri.

Skala keputusan: sekarang = perlu untuk duplikat pertama; nanti = setelah inti jalan; tidak = khusus browser atau sudah digantikan fitur Godot.

## 1. Tabel fitur

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
| --- | --- | --- | --- | --- |
| Penumpang bus naik dan turun di halte | antre `q.t`, jalan ke kursi `seatIn`, turun ke trotoar lalu pergi 24 m; pintu ditahan dwell 2 s, total tahan maks 25 s | `BUS38.step` akhir (23606-23643) | nanti | Butuh bus dan orang lebih dulu |
| Pose penumpang bus | kursi pose 2 (duduk); tempat >= 100 berdiri pose 1, menghadap +-90 derajat | 23633 | nanti | Satu paket dengan bus |
| Bus bergerak di peta | titik radius 3,6 px warna jalur, bus yang dinaiki garis kuning `#ffe36a`; tampil zoom >= 1,3 | `BUS38.map` (23649) | sekarang | Murah, bagian dari peta M |
| Nama halte di peta | tampil zoom >= 3; nama = distrik + nomor ("New York 3") | 23656-23665 | sekarang | Nama harus sama |
| Klik halte = pindah ke halte | radius klik 10 px; tujuan `za + 1,2 x dir`, menghadap jalan | `BUS38.mapClick` (23667) | sekarang | Pintasan yang sudah dipakai pemain |
| Kartu fakta dan 2 cap bus | bus > 7 m/s (25 km/h) selama 4 s, searah / melawan putaran; teks memuat km/h dan berat g | `BUS38.factStep` (23677), cap `busW`, `busA` (23685) | nanti | Ikut bus |
| Gedung apartemen pemain, 8 lantai | s 6077,527, za 534,776; tapak 20 x 13 m, tinggi 26,6 m + rumah mesin 28 m; unit di lantai 7 (y 19,52) | `buildApt` (23811) | sekarang | Markas pemain, dekat titik mulai (sekitar 240 m) |
| Rumah tapak pemain bergarasi | s 2097,571, za 382,590; badan 14 x 11 m, garasi 6 x 6 m, lantai y 0,3 | `buildTapak` (23901) | sekarang | Markas kedua, calon rumah bertani |
| Atap limas genteng rumah tapak | miring 20 derajat, puncak y 6,034, bubungan searah x | 23919-23936 | sekarang | Siluet rumah |
| Jalan garasi, jalan setapak, teras | persegi warna di tanah (lihat Data peta) | (*) 6987 | sekarang | Bagian kavling |
| Lobi apartemen | kaca, lantai teraso, kotak surat 24 pintu, bangku, 3 tanaman, keset | 23833-23865, 24336-24341 | sekarang | Jalan masuk ke unit |
| Pintu geser otomatis (11 daun) | buka dalam 0,7 s, tutup 0,9 s, geser 96% lebar, smoothstep, radius picu 1,4 sampai 2,2 m | `slideDoor` (23804), `home38Frame` (24082) | sekarang | Terasa hidup, mudah |
| Lift apartemen | 8 s antar lantai (smoothstep), pintu 1 s, tahan buka 4 s setelah tiba, daun bergeser 0,53 m | `liftStep` (24106), `homeLiftGo` (24131) | sekarang | Satu-satunya akses unit |
| Panggil lift dan pindah lantai | E di depan pintu / di dalam kabin; label "Lift ke lantai 7 (rumah)", "Lift ke lobi", "Panggil lift", "Lift berjalan..." | `homeAction` (24138), `homeDo` (24149) | sekarang | Interaksi inti |
| Pintu garasi gulung | E, 4 s, skala y 1 sampai 0,08 dari poros atas y 2,5; collider mati saat > 0,9 | 24091, 24143 | sekarang | Interaksi inti |
| Unit apartemen: tata ruang | ruang tamu + dapur + makan, kamar tidur, kamar mandi, lorong, balkon | 23851-23891 | sekarang | Lihat Data peta |
| Rumah tapak: tata ruang | ruang keluarga + dapur, kamar tidur, kamar mandi, garasi, teras belakang | 23902-23966 | sekarang | Lihat Data peta |
| Tabrakan dalam rumah | kotak lokal per lantai, pemain lingkaran 0,3 m, 2 lintasan dorong | `homePush` (23990), `homeStep` (24007) | sekarang | Di Godot: StaticBody3D biasa |
| Lantai rumah rata di dalam silinder | h = y - x^2 / (2 (R - y)) | `homeSet` (23989) | sekarang | Tanpa ini kaki melayang / tenggelam di tepi |
| Perabot: sofa, meja kopi, TV, rak buku, lampu lantai, karpet | ukuran di Data peta | 24193-24281 | sekarang | Target utama peningkatan Blender |
| Dapur, kulkas, pulau, kursi bar, lampu gantung, meja makan | idem | 24227-24248 | sekarang | Idem |
| Kamar: ranjang, nakas, lemari, meja kerja | idem | 24249-24262 | sekarang | Idem |
| Kamar mandi: wastafel, kloset, pancuran | idem | 24263-24278 | sekarang | Idem |
| Garasi: rak kardus; teras dan balkon: meja bundar + 2 kursi | idem | 24274-24280, 24331, 24373-24377 | sekarang | Idem |
| Detail ruangan 39e | 4 lukisan abstrak, plint, AC split, lampu sorot, handuk, keset, tisu, perlengkapan wastafel, ketel, talenan, selimut, remote, vas | 24916-25008 | sekarang | Membuat rumah terasa dihuni |
| Detail luar apartemen | papan nomor "38", 3 lampu kanopi, 6 pot balkon, 3 unit AC atap | 24990-24998 | sekarang | Murah |
| Detail luar rumah tapak | nomor "12", 2 lampu dinding, kotak surat, pot tanaman, talang, 2 lampu taman, 10 panel surya sejajar atap | 25009-25018 | sekarang | Murah |
| Kelompok orang dan merpati plaza dipindah ke depan lobi | geser pusat grup ke pelataran depan | 23973-23984 | nanti | Butuh NPC dan burung |
| Duduk di sofa, kursi, kursi bar | E dalam 0,85 m; mata 1,15 m di atas lantai (kursi bar +0,25), pitch awal -0,08 | `homePose` (24478), tick (24503) | sekarang | Interaksi inti |
| Rebahan di sofa | mata 0,84 m, heading menoleh 35% ke tengah sofa, pitch -0,12 | 24481, 24514 | sekarang | Interaksi inti |
| Berbaring di ranjang | E dalam 1,8 m; mata 0,8 m, mundur 0,62 m ke kepala ranjang, pitch 1,15 | 24513 | sekarang | Langkah menuju tidur |
| Tidur sampai pagi | layar gelap pudar 1 s, jam ke 07.00 pada detik 2,5, terang mulai detik 4, selesai 5,2 s | `homeSleep` (24498), 24519 | sekarang | Penting untuk loop bertani |
| Berdiri dari duduk | input gerak > 0,2; pilih titik berdiri yang bebas | `homeStand` (24487) | sekarang | Interaksi inti |
| Duduk di bangku umum | 5.056 titik duduk (nilai hidup), radius cari 1,2 m, terdekat; berdiri 0,6 m di depan | `sit43*` (24014-24067) | sekarang | Berlaku di seluruh kota |
| Duduk di bibir air mancur | jarak dari pusat antara 3,9 dan 5,8 m, duduk di r 4,5 m di sudut pemain, tinggi +0,08 | 24048 | sekarang | Kasus khusus kecil |
| Lampu rumah dan saklar | target 0,22 siang sampai 0,67 malam, warna (1; 0,86; 0,68), memudar 0,25 s; lobi selalu terang | 24095-24102, `h38lamp` (24595) | sekarang | Suasana malam |
| Pelat saklar di dinding | 8 x 12 cm, tengah 1,11 m; aktif dalam 1,1 m | 24411-24418 | sekarang | Penanda interaksi |
| Tirai buka / tutup | semua tirai rumah sekaligus, 2 s, skala x 0,16 sampai 1; aktif dalam 1 m | `curtain` (24287), 24526, 24578 | sekarang | Murah |
| TV: nyala, 4 saluran, mati | E memutar 0, 1, 2, 3, 4, 0; jangkauan 0,3 sampai 3,5 m di depan layar, atau dari sofa | `tvSet` (24462), 24573 | sekarang | Tiga saluran cukup di game |
| TV 1 "Kabar Stasiun" | kanvas 256 x 144, jam, cuaca, hitung mundur gerhana, 3 berita berjalan 40 px/s, ulang tiap 0,5 s | `tvDraw` (24429) | sekarang | SubViewport kecil, info berguna |
| TV 2 "Kamera luar" | render scene jauh 256 x 144, FOV 32, mengarah ke Saturnus, tiap 4 frame | `tvCamFrame` (24472) | nanti | Satu SubViewport tambahan |
| TV 3 "Radio Copper" | lagu tema + 24 batang spektrum semu, ulang tiap 0,1 s | 24453 | sekarang | Audio sudah ada di shared/musik |
| Suara TV memudar dengan jarak dan dinding | k = clamp(1 - (d - 2,5) / 9; 0,06; 1), terhalang dinding x 0,3 | `YT.gain` (24726) | sekarang | AudioStreamPlayer3D + occlusion |
| TV 4 YouTube | iframe di belakang kanvas + lubang alfa + homografi 4 sudut | 24636-24788 | tidak | Khusus browser, tidak cocok untuk Steam; ganti berkas video lokal |
| Panel link YouTube | tempel link, tersimpan di `cooperStation.yt` | 24659-24682 | tidak | Ikut di atas |
| Masak | 4 resep berputar: nasi goreng 25 s, mi rebus 20, roti panggang 15, teh hangat 10; satu tombol E | 24421, 24591, 24527 | sekarang | Hubungkan ke hasil panen |
| Panci bergetar, piring di meja makan | getar 4 mm; piring muncul setelah matang | 24403-24409, 24528 | sekarang | Umpan balik masak |
| Uap masak | 28 titik, naik 0,55 m dalam 2 s, alfa maks 0,32 | 24880-24887 | sekarang | GPUParticles3D |
| Suara desis masak | derau bandpass 3.200 Hz Q 0,9, gain 0,045 | `cookSfx` (24541) | sekarang | Pakai sampel atau generator |
| Makan | duduk di kursi dalam 1,3 m dari meja makan, "Enak! {f} habis." | 24558, 24592 | sekarang | Bisa mengisi status pemain |
| Kulkas: pintu berengsel, lampu dalam, fakta Coriolis 5 mm | buka 0,6 s, terbuka 4 s, tutup 0,8 s, ayun 1,75 rad | 24819-24829, 24906, 24593 | sekarang | Murah |
| Keran wastafel | 18 tetes, jatuh 0,19 m dalam 0,22 s, mati sendiri 8 s; bandpass 1.700 Hz gain 0,05; fakta 3 mm | 24844, 24888 | sekarang | Murah |
| Pancuran | 90 tetes, 1,86 ke 0,04 m dalam 0,62 s, radius 0,11 m; lowpass 2.600 Hz gain 0,07 | 24849, 24896 | sekarang | Murah |
| Siram toilet | 4 s, lowpass 500, 1900, 700, 350 Hz; fakta pusaran | 24854 | sekarang | Murah |
| Simpan keadaan rumah | lampu, tirai, makanan, posisi lokal di dalam | `HOME38.saveData / loadData` (24602) | sekarang | Bagian dari simpan |
| Penanda peta dan pintasan rumah | `h38apt`, `h38tapak` | 24626-24633 | sekarang | Nilai di Data peta |
| Cap paspor "Pulang ke rumah" | benar bila berada di lantai hunian | 24634 | sekarang | Satu syarat |
| Bayangan hanya untuk instance dalam kotak cahaya | cadangan 16 m, hitung ulang bila geser > 12 m | `SHP` (25040-25137) | tidak | Godot sudah memotong pass bayangan; bagi MultiMesh per petak |
| Penggabungan mesh per bahan dan cull 120 m | `mergeByMaterial`, `enableCull(G, 120)`, `shadowProxy` | 25027-25029, 24387 | sekarang | Prinsip dipakai: satu mesh per bahan, visibility range |
| Cahaya stasiun dipasang ke semua bahan | `patchLit` untuk seluruh scene | 25033 | nanti | Diganti cahaya Godot; lihat bagian lain |
| Mode foto bebas (tombol Foto; F = jenis terakhir, bawaan rangefinder) | jam 0-24, FOV, fokus 0,5 x 4000^u (0,5 sampai 2.000 m), blur, eksposur, hentikan waktu, cuaca | 25179-25269 | nanti | Photo mode bagus untuk Steam |
| Simpan PNG | `cooper-station-YYYYMMDD-HHMMSS.png` | `savePhoto` (25238) | nanti | Ikut photo mode |
| Kamera rangefinder (F) | lensa 21, 28, 35, 50, 75, 90 mm; f/1,4 sampai 16; rana 1/4000 sampai 8 s dan B; ISO 100 sampai 12800; mode A / M / P | 25271-25429, `shared/camera.js` | nanti | Fitur besar, bukan inti |
| Jendela bidik, live view, patch rangefinder, autofocus | offset lensa (0,042; -0,022) m; patch 3,5% tinggi layar; ukur tiap 200 ms | `camFrame` (25340), `camAfProbe` (25326) | nanti | Ikut kamera |
| Foto eksposur panjang subframe | 32 / 24 / 16 / 8 / 8 subframe, tinggi foto 2160 / 1800 / 1440 / 1200 / 1080 | `camCapture` (25359), `camSub`, `camFinish` | nanti | Ikut kamera |
| Rekam video kamera | maks 10 menit | `shared/camera.js` | tidak | Pemain memakai perekam Steam / GPU |
| Tur sinematik (Y), 22 titik | tabel di bagian 2; judul + keterangan fisika + "n / 22" | 25432-26077 | nanti | Dibuat ulang dengan AnimationPlayer setelah dunia lengkap |
| Tur: Spasi lewati, Y / Esc berhenti, posisi dan cuaca dikembalikan | simpan semua keadaan lalu pulihkan | `tourSkip` (26066), `stopTour` (25674) | nanti | Ikut tur |
| Tur: lempar bola 80 m/s dikejar kamera, bunyi pukulan kayu dan kaca pecah | elevasi 10 derajat, melawan putaran | `tourThrow` (25879), `tourChase` (25949), `tourBatSound` (25843), `tourGlassSound` (25892) | nanti | Ikut tur |
| Tur: motor otomatis ke New York lalu mengerem | jarak henti disimulasikan langkah 0,05 s | `tourMotoStart / Brake / Steer` (25803-25878) | nanti | Ikut tur |
| Tur: mengejar kawanan burung | 22 m di belakang, 6 m samping, 3 m atas | `tourVee` (25479) | nanti | Ikut tur |
| Tur: gerhana, pagi berkabut, keluar lewat celah Skyway | orbit dipercepat 10x saat gerhana | 25603-25636, `stepTourExt` (25754) | nanti | Ikut tur |
| Gamepad lengkap | kurva x abs(x), zona mati 0,15; peta tombol di bagian 2 | `padInput` (26090), `shared/gamepad.js` | sekarang | Wajib untuk Steam; pakai InputMap Godot |
| Getar gamepad | mendarat 0,45/0,25 120 ms; motor nyala 0,25/0,6 380 ms; jalan kasar tiap 0,25 s; sandar 0,8/0,4 450 ms; cap 0,2/0,35 140 ms | 26136-26144, 26164 | sekarang | `Input.start_joy_vibration` |
| Paspor: cek cap dan kartu | cek tiap 0,5 s, satu cap per cek, kartu 7 s; 36 cap (nilai hidup) | `pasporStep` (26146) | sekarang | Cocok jadi achievement Steam |
| Urutan simulasi dunia | fisika 120 Hz, maks 12 langkah | `worldStep` (26169) | sekarang | Urutan di bagian 2 |
| Air akuaduk Skyway mengalir | offset tekstur -0,12 per s | 26202 | sekarang | Satu baris shader |
| Pantulan kaca gedung dari probe | kubus 128 px, jauh 140 m, satu muka tiap 3 frame (Ultra) atau 6 frame (Tinggi), diam 12 frame | `ENVP` (26211-26334) | nanti | Ganti ReflectionProbe `UPDATE_ONCE` per blok |
| Urutan gambar frame | bayangan, spion, probe, scene jauh, bersihkan kedalaman, scene utama, efek layar | `frameRaw` (26350) | sekarang | Langit jauh: sky shader atau kamera kedua |
| Impostor pohon, hujan kaca mobil, spion mobil dalam loop | dipanggil tiap frame | 26361, 26366, 26367 | nanti | Dibahas bagian lain |
| Peta cahaya sekitar (bake) | 1024 x 1280 sel, 12 arah x 12 jarak (4 sampai 166 m), pohon tembus 50% | `BAKED` (26428-26481) | nanti | Alternatif murah untuk GI di GTX 1060; bisa dibuat offline |
| Pemanasan shader dan bilah muat | kompilasi semua program sebelum Mulai, teks "bisa 1-2 menit" | 26397-26495 | sekarang | Godot: kumpulkan pipeline di layar muat |
| Pilih kualitas: Ultra, Tinggi, Sedang, Rendah, Hemat + otomatis | skala piksel 2 / 1,5 / 1,25 / 1 / 0,85; bayangan mati di dua terbawah; lalu lintas 1 / 1 / 0,6 / 0,35 / 0,25 | 26497-26504, (*) 16138 | sekarang | Nama preset sama |
| Pilih wahana di layar awal | daftar `FLEET.ids`, nama, awak, ukuran | 26505-26514 | nanti | Ikut hanggar |
| Pilih planet Saturnus / Jupiter, resolusi peta Jupiter | muat ulang saat diganti | 26515-26530 | nanti | Saturnus dulu; Jupiter bisa jadi opsi |
| Bahasa Indonesia / Inggris | semua teks lewat `t()` | 26532-26533 | sekarang | `tr()` dengan CSV |
| Pesan galat, diagnosa `?off=`, pengukur GPU, hook `__station` | - | 25142-25176, 26336-26349, 26540-26544 | tidak | Pakai profiler Godot; tetap buat hook uji otomatis |
| Mode VR | rig dari kamera dengan pitch 0, preset turun ke Sedang, tombol di VR | 26545-26655 | tidak | GTX 1060 dan lingkup versi pertama |
| Menu VR | distrik + jam, preset, cuaca, +1 jam, suara, pindah tempat | 26645-26654 | tidak | Ikut VR |

## 2. Rumus untuk disalin

### 2.1 Kerangka dan pembantu

```
R = 1000, L = 8000, HALF_L = 4000, g = 9.81, CIRC = 2 PI R = 6283.185
OMEGA = sqrt(g / R) = 0.0990454 rad/s (sekali putar 63.44 s), DEG = PI / 180
modS(s) = fposmod(s, CIRC);  wrapS(d) = fposmod(d + CIRC/2, CIRC) - CIRC/2
sstep(a,b,x) = smoothstep(a, b, x)          # t*t*(3-2t), sama dengan Godot
angLerp(a,b,u) = lerp_angle(a, b, u)
titik(theta, za, h) = Vector3((R-h) cos theta, (R-h) sin theta, za - 4000)
atas(theta) = (-cos, -sin, 0);  tangen(theta) = (-sin, cos, 0) = arah +s = searah putaran
surfaceMatrix(theta, za, h): kolom x = tangen, y = atas, z = (0,0,1), asal = titik(theta, za, h)
```
Basis ini tangan kanan (tangen x atas = +z), jadi langsung cocok dengan `Basis(x, y, z)` Godot.

### 2.2 Kamera dan arah (*)

```
flat = Z * cos(heading) + tangen * sin(heading)       # heading 0 = +za, 90 derajat = +s
fwd  = flat * cos(p) + atas * sin(p);  camUp = -flat * sin(p) + atas * cos(p);  right = fwd x camUp
kamera.basis = Basis(right, camUp, -fwd);  mata = titik(theta, za, h + 1.7 + BOB.oy) + right * BOB.ox
mouse: heading -= dx * 0.0022;  pitch -= dy * 0.0022, jepit +-89 derajat (sentuh 0.0045)
```
Menoleh ke kanan = heading berkurang. Di heading 0, tangan kanan pemain menunjuk -s.
Gerak: `vA = (f cos hd + s sin hd) v`, `vT = (f sin hd - s cos hd) v`; `theta += vT dt / (R - y lantai)`, `za += vA dt`. Lari 5,0 m/s adalah bawaan, tahan Shift = jalan 1,4 m/s.
FOV 70 derajat vertikal, +4 saat lari, +9 di motor (skala kuadrat dari 6 ke 28 m/s), kabin mobil 54,6 +4; pendekatan `1 - exp(-dt / 0.35)`. Bidang dekat 0,25 m (0,1 di air), jauh 12.000 m.

Gerak kepala (level L = 0 / 0,5 / 1):
```
phase += jarak / (1.3 bila v > 3 lain 0.72);  langkah kaki tiap phase lewat bilangan bulat
k (lari) menuju 0/1 tau 0.25 s;  amp menuju 0/1 tau 0.15 (jalan) / 0.22 (henti)
a = L amp;  ph = TAU (phase - 0.12 k);  sw = sin(PI phase);  still = L (1 - amp) saat berdiri
oy = -a (0.018 + 0.018k) cos ph + still 0.004 sin(TAU 0.23 t) + y_pegas
ox = a (0.012 + 0.006k) sw;  roll = a (0.35 + 0.4k) derajat sw
pitch = -a (0.12 + 0.28k) derajat cos ph + still 0.12 derajat sin(TAU 0.23 t - 0.8) + 0.25 y_pegas
pegas mendarat: vy += (-140 y - 16.5 vy) h;  saat mendarat vy -= L min(2.2, 0.35 + 1.1 waktuUdara)
```

### 2.3 Rumah pemain: posisi dan tabrakan

```
homeLocal(H, y): x = wrapS(theta R - H.s) (R - y) / R;  z = za - H.za
homeSet(H, y, x, z): theta = modS(H.s + x R / (R - y)) / R;  za = H.za + z;  h = y - x^2 / (2 (R - y))
```
Di Godot lebih sederhana: rumah adalah Node3D dengan `surfaceMatrix(H.s / R, H.za, 0)`; di dalam rumah gerakkan pemain di koordinat lokal dengan gravitasi ke -y lokal.

Masuk: jarak ke pusat rumah < 30 m, state tanah, tidak di motor, `h < y0 + 1,5`, `inside(x, z)` benar, dan di dalam `fp` (x dipersempit 0,1 m, z 0,05 m). Keluar: `inside` salah, tinggi kembali ke tanah. Batal bila naik kendaraan, tur, kamera luar, atau > 30 m.
```
apt lantai 0 inside: -10 < x < 2, -6.75 < z < 6.5;   apt lantai 1: selalu benar
tapak inside: (-7 < x < 7, -5.6 < z < 5.6) atau (7 < x < 13, -5.6 < z < 0.5)
```
Dorong keluar dinding (radius 0,3 m, 2 lintasan): titik terdekat di kotak; bila jarak d < r geser (r - d) searah normal; bila pusat sudah di dalam kotak, keluar lewat sisi terdekat. Kotak tambahan: pintu lift [-7,5; -7,3; 3,35; 4,45] bila kabin tidak di lantai itu, pintu < 0,9, atau lift berjalan; pintu garasi [7,6; 12,4; -5,65; -5,35] bila bukaan < 0,9; semua kotak perabot.

### 2.4 Pintu, lift, garasi, lampu, tirai

```
pintu: want = jarak lokal ke titik < radius;  k naik dt/0.7, turun dt/0.9;  geser = 0.96 lebar * sstep(k) * arah
       (hanya bila rumah < 25 m dan lantai sama, selisih tinggi < 1.5)
lift:  {lantai, y, door, mv, hold};  jalan: tutup pintu dulu (1 s), lalu t += dt/8, y = lerp(y0, y1, sstep(t))
       penumpang ikut y; lantai logis berganti di t > 0.5;  tiba: hold = 4 s
       pintu membuka bila pemain di kabin atau di zona tunggu (-7.4 < x < -5, 2.8 < z < 5.0) lantai yang sama
       zona kabin: -9.7 < x < -7.45, 2.7 < z < 5.1;  zona panggil: -7.4 < x < -5, 2.6 < z < 5.2
       daun bergeser 0.53 sstep(door) (dua daun berlawanan), pintu lantai hanya ikut bila kabin ada di sana
garasi: k += dt/4;  skala y = 1 - 0.92 k dari poros y 2.5;  aksi bila 7.4 < x < 12.6 dan |z + 5.5| < 3
lampu: target = nyala ? 0.22 + 0.45 malam : 0;  K += (target - K) min(1, dt/0.25);  warna (1.0, 0.86, 0.68) K
       panel menyala 0xfff3dc, mati 0x5e5b55;  lampu lobi dan lift tidak ikut saklar
tirai: k += dt/2;  skala x = 0.16 + 0.84 sstep(k)
```

### 2.5 Interaksi rumah (urutan penting, yang pertama cocok menang)

1. Sedang berpose: berbaring = "Tidur sampai pagi"; di sofa = TV; di kursi dengan makanan siap dan < 1,3 m dari meja makan (apt 6,2; 3,0 / tapak -4,4; 2,6) = "Makan {f}"; selain itu "Gerak (W A S D) untuk berdiri".
2. Titik `spots` terdekat di lantai yang sama: ranjang radius 1,8 m, lainnya 0,85 m.
3. Berdiri di depan TV: `|z - zTV| < 1,6`, jarak depan 0,3 sampai 3,5 m (apt TV x 2,28 z -3,5 menghadap +x; tapak x 2,72 z -3,7 menghadap -x).
4. Saklar dalam 1,1 m. 5. Tirai dalam 1,0 m dari ruas tirai. 6. Lift. 7. Pintu garasi.
Di dalam rumah, aksi lain di dunia (bus, trem, bangku) tidak pernah ditawarkan.

```
pose duduk: posisi dikunci di spot tiap frame; mata = 1.15 + (spot.y - y lantai); pitch awal -0.08
berbaring: posisi - (sin hd, cos hd) 0.62;  mata 0.8;  pitch 1.15
rebahan: mata 0.84;  heading = hd + 0.35 * (arah ke tengah sofa - hd);  pitch -0.12
berdiri: ranjang coba [kiri 1.3, kanan 1.3, depan 1.6], sofa [depan 0.8], lainnya di tempat; ambil yang tidak terdorong > 0.05 m
tidur: t > 2.5: dh = fposmod(7 - jam, 24), bila < 0.05 jadi 24; jam += dh; totalH += dh;  t > 4 terang;  t > 5.2 selesai "Selamat pagi! Pukul 07.00."
```
`totalH` juga maju, jadi tanaman ikut tumbuh saat tidur. Orbit TIDAK dimajukan oleh tidur.

### 2.6 Bangku umum

```
bangku kota: 2 tempat, offset +-0.45 m sepanjang bangku, 0.05 m ke depan;  halte bus: 3 tempat (-0.72, 0, 0.72), za - 0.45 dir
halte trem: s = rel + 5.5, za +-0.9, heading -90;  kursi kafe dan terminal dari datanya sendiri (terminal tinggi +0.05)
duduk: mata = lantai + elev + 1.15;  berdiri = 0.6 m ke arah hd;  tempat yang diisi NPC (jarak < 0.4) dilewati
```

### 2.7 Peta M (*)

```
zoom 1..10;  k = min(W / 8000, H / 6283.185) * zoom
px = W/2 + (za - cx) k;   py = H/2 + wrapS(s - cy) k      # za ke kanan, +s ke BAWAH
klik ke dunia: za = cx + (px - W/2)/k;  s = modS(cy + (py - H/2)/k)
roda: faktor exp(-deltaY 0.0015), titik di bawah kursor tetap;  tombol +- faktor 1.6;  "saya" = zoom 4 di pemain
semua yang keliling digambar 3 kali (geser -CIRC, 0, +CIRC);  latar statis 4000 x 3142 px (1 px = 2 m)
penanda: radius 10 px (12 saat disorot), warna #e8b765, fisika #6fe3ff, klik dalam 16 px = pindah
pemain: segitiga #ff5a3c arah (cos hd, sin hd);  skala 1 km kiri bawah
ambang zoom: nama halte trem 1.8, halte bus dan nama penanda 1.3, nama distrik 1.2, ikon fasilitas 1.5, nama halte bus 3
```
Peringatan: dilihat dari atas (dari sumbu), +s seharusnya ke atas bila za ke kanan. Peta web terbalik cermin: pemain belok kanan, panah di peta berputar berlawanan jarum jam. Putuskan: tetap sama seperti web atau dibalik (`py = H/2 - ...`).

Hologram di atas peta (tombol bisa dimatikan): `a = s/R + rot; r = R - h; x = za - 4000 - xc; y = -r cos a; z = r sin a`, lalu yaw 0,22 dan pitch 0,42, perspektif dari 3 x jari-jari bola pembatas, berputar 0,18 rad/s, zoom 0,3 sampai 30. Di Godot: SubViewport dengan silinder garis sungguhan.
Tab samping: Tempat, Fisika, Distrik (klik = pindah ke pusatnya), Legenda (saklar lapisan Distrik dan Fasilitas), Paspor (klik cap yang punya tempat = pindah ke sana).

### 2.8 Paspor

```
tiap 0.5 s (hanya setelah Mulai): cari cap pertama yang belum didapat dan syaratnya benar -> catat waktu, simpan, kartu 7 s, getar, berhenti
kartu: "Cap paspor: {nama}" / fakta / "{n} dari {m} cap (peta M, tab Paspor)"
dekat(spot, r) = hypot(wrapS(s - spot.s), za - spot.za) < r, di tanah, tidak di dek
```
36 cap: dek (di dek pandang), hub (melayang), akuaduk 60 m, pompa 40, danau 80, cincin 60, kapsul (di kapsul), capB (za > 7700), cooper 35, bukit 40, jagung 60, gandum 60, skyway 40, baseball 60, terminal 60, airmancur 25, hutan (di dalam hutan), nyc 50, pasar 40, pasartani 40, menara 70, lift, trem, kokpit, terbang, gerhana (cahaya < 0,5), motor150 (>= 149,5 km/h), renang, luar, tur, skyex, pindah, nolg, busW, busA, rumah.

### 2.9 Simpan dan muat (*)

```
simpan tiap 10 s dan saat keluar, hanya bila: di tanah, bukan dek / motor / tur / kamera luar / tidur / lift rumah berjalan
{ v:1, planet, theta, za, heading, pitch, hour, rate, orbit, wmode, wstate, cover, at,
  home: { st: { apt: {lamp, curt, food}, tapak: {...} }, in: { id, lvi, x, z } } }
muat: bila home.in sah -> taruh di rumah, dorong dari dinding, kabin lift menunggu di lantai pemain
      bila tidak -> dorong dari collider 4 kali (radius 0.35); bila di air -> titik mulai
```
Paspor disimpan terpisah (`{ id: waktu }`). Untuk game: `user://save.json`, tambah data ladang dan bangunan.

### 2.10 Loop utama

`frameRaw`: dt maks 0,1 s, lalu gamepad, `worldStep`, kamera foto, bayangan (dua peta), spion, probe, scene jauh, scene utama, efek layar, suara, lalu lintas (unggah GPU), perabot kota, preset otomatis, statistik, prompt E, peta.

`worldStep(dt)` berurutan:
1. fisika langkah tetap 1/120 s, maks 12 langkah (jam, orbit, pemain, trem, spaceport, kereta, bola)
2. pejalan kaki (dt maks 0,25), dorong pemain, lalu lintas
3. bus aktif, rumah pemain, duduk bangku (kunci posisi setelah fisika)
4. tur, paspor, prediksi lintasan
5. kamera (harus setelah semua pengunci posisi)
6. panel foto, spaceport, detail nyata, baseball
7. gambar pejalan kaki, mobil dekat, burung, suasana kota, hujan, ladang
8. langit jauh, awan (dt penuh), angin, cahaya, hutan

### 2.11 Gamepad

| Tombol | Jalan | Kendaraan / lain |
| --- | --- | --- |
| Stik kiri | jalan; dorong > 0,85 = lari | setir (motor), guling (shuttle) |
| Stik kanan | 600 px/s x kurva x 0,0022 | motor 500, shuttle 700; kamera luar 1,8 rad/s |
| RT / LT | - | gas / rem dan mundur |
| A | lompat | klakson; rana di foto |
| B | aksi E | tutup menu / keluar foto |
| X | lempar bola | rem shuttle |
| Y | peta | peta |
| Start / Back | panel / kamera luar | sama |
| L3 / R3 | lari / naik turun motor | sport |
| D-pad | atas foto, kiri dan kanan jam -1 / +1, bawah sembunyikan UI | sama |
| LB / RB | - | turun / naik shuttle; ganti lensa di foto |

Catatan: `input.run` hanya berlaku bila stik dipakai; di keyboard lari adalah bawaan.

### 2.12 Tur sinematik (untuk nanti)

Durasi terbang antar titik `clamp(2 + d / 400, 3, 6)` s dengan d = hypot(ds, dza, 0,7 dh); lengkung `min(350, 0.15 d) sin(PI u)`, u = smoothstep; tinggi maks 960 m. Saat diam menoleh 5 sampai 9 derajat ke satu arah acak. Jam bergerak linear ke jam titik; awan menuju target 0,1 per s. Layar gelap 0,6 s hanya saat pindah tanpa sambungan.

| No | Judul | s, za, tinggi | Hadap, pitch | Diam s | Jam | Cuaca |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Kulit luar Copper | luar: (-70 ke 0; 1340; -3150) bidik (0; 1080; -2850) | - | 9 | 12 | cerah |
| 2 | Menuju Copper Corn Station | Bezier: y 1340, 1340, -400, -400; z -3150, -5600, -5600, -3980 | - | 16 | 12 | cerah |
| 3 | Ukuran stasiun | posisi inersia (0; -400), za 760, h 230 | 0, -6 | 4 (terbang 7) | 12,3 | cerah |
| 4 | Dekat sumbu: gravitasi mengecil | 14, 700, 900 | 0, 0 | 4 | 12,6 | cerah |
| 5 | Gravitasi dari putaran | 14, 625, 0 | 0, 26 | 5 | 12,9 | cerah |
| 6 | Menara ikon New York | 40,7, 657,4, 24 | 155, 20 | 4 | 13,1 | cerah |
| 7 | Air mancur Coriolis | lari melingkar 12 m, busur 2,2 rad, 5 m/s | ke kolam, 6 | dari jarak | 13,3 | cerah |
| 8 | Lempar bola melawan putaran | 4434,9, 1625, 0 | -90, 4 | sampai jatuh + 3 | 13,7 | cerah |
| 9 | Skyway: jendela ke angkasa | 3143,6, 1425, 0 | 0, -62 | 4 | 14,2 | cerah |
| 10 | Hutan lebat | jalan setapak za 4880 ke 4944 | jalan, 4 | dari jarak | 14,8 | berawan |
| 11 | Angin di bukit | 640, 7560, 0 | -127, 2 | 5 | 15,3 | berawan |
| 12 | Burung di bawah awan | mengikuti kawanan | ke burung | 9 | 15,7 | berawan |
| 13 | Ladang dan siklus tanam | 767,8, 7374,1, 0 | -35, 2 | 4 | 16,2 | mendung |
| 14 | Rumah Cooper | 334, 7254, 6 | -36, -3 | 4 | 16,6 | mendung |
| 15 | Hujan miring | jalan lingkar za 509,5, s 840 sampai 1300 | -90, -8 | 5 | 17,2 | mendung |
| 16 | Naik motor ke New York | dari titik 15 ke s 265,7 | -90 | sampai berhenti | 18,3 | reda |
| 17 | Genangan di jalan kota | trotoar s 256,9, jalan 30 m | -8, -7 | dari jarak | 19 | reda |
| 18 | Lampu kota malam | naik 420 m, ke Cooper za 6650 | putar 180 lalu 0 | 16 | 21 | cerah |
| 19 | Gerhana Saturnus | tepi ladang jagung dekat Cooper, ikuti Matahari | Matahari - 4 | 9 | 23 | cerah |
| 20 | Pagi berkabut | 4100, 5426, 0 | 0, 2 | 10 | 6,6 | cerah |
| 21 | Langit pagi | naik 480 m, ke atas kaca Skyway | menunduk -80 | 14 | 9,6 | cerah |
| 22 | Meninggalkan stasiun | keluar celah Skyway 70 m/s, menjauh ke 22 km | berbalik | 18 | 10 | cerah |

Kejar bola: e1 = 1 - (1 - U)^2 (maju lalu berhenti di tengah busur), e2 = U (1,5 - 0,5 U) (menyamping dan naik), pandangan pindah dari bola ke bingkai akhir pada U 0,3 sampai 0,85.

### 2.13 Kamera rangefinder (untuk nanti)

Bidang tegak live view (layar lebih lebar dari 3:2): `2 atan(12 / f)`; video `2 atan(18 / f / aspek)`. EV100 = log2(N^2 / t) - log2(ISO / 100), EV acuan 13. Mode A: t = N^2 / 2^(EV - kompensasi + log2(ISO / 100)). Diameter kabur = f^2 / (N (s - f)) x |d - s| / d. Bukaan 9 bilah, jari-jari f / (2N). Bawaan: 50 mm, f/2,8, ISO 200, mode A, fokus 3 m. Foto panjang: rata-rata N subframe dengan titik Halton di bukaan, bidang fokus tetap, dunia maju selama rana >= 1/500 s.

## 3. Data peta

### 3.1 Konvensi

- Satuan meter. s = busur keliling 0 sampai 6283,185, bertambah searah putaran. za = jarak dari end cap A, 0 sampai 8000. h = tinggi ke arah sumbu.
- Kerangka lokal rumah: x searah +s, y ke atas, z searah +za. Asal di tanah. Pintu depan di sisi -z (ke jalan).
- Kotak bangunan ditulis x0..x1, y0..y1, z0..z1 (batas, bukan pusat + ukuran). Kotak tabrakan ditulis [x0, x1, z0, z1].
- Rotasi perabot: benda dibuat menghadap +z, `rotateY(rot)`: 0 = +z, 90 = +x, -90 = -x, 180 = -z. Sama dengan `rotation.y` Godot. `hd` di `spots` memakai konvensi heading yang sama (0 = +z, 90 = +x).
- Rumah lokal ini datar: tapak 20 m di radius 1 km hanya melengkung 5 cm di tepi (x^2 / 2R), jadi sembunyikan di pelat lantai.

### 3.2 Kavling (`HOME38.lots`, nilai hidup)

| id | Blok s0, z0, s1, z1 | Pusat rumah s, za | Kotak bebas pohon [s, za, +-s, +-za] | Titik pindah (heading 0) |
| --- | --- | --- | --- | --- |
| apt | 6058,524, 517, 6096,530, 552,552 (plaza) | 6077,527, 534,776 | 6078,527, 534,776, 13,5, 8,5 | 6072,527, 525,276 |
| tapak | 2054,571, 367,590, 2157,949, 483 (taman) | 2097,571, 382,590 | 2100,571, 381,090, 15, 14 | 2095,071, 374,090 |

Cat tanah kavling tapak (lokal, h = pusat): jalan garasi x 8,25..11,75 dari tepi blok (z -15) ke z -5,5 `#a3a096`; jalan setapak x -3,2..-1,8 idem; teras x -7,5..5, z 5,5..9,5 `#b3ab9b`.

### 3.3 Arti field

| Objek | Field |
| --- | --- |
| `HOME38.list[]` (H) | `id`, `s`, `za`, `levels` (tinggi lantai), `lv[] {y, walls, inside}`, `fp` [x0, x1, z0, z1] batas masuk, `spots[]`, `curtains[]`, `switches[]`, `fridgeAt` [x, z, y, rot], `tvCh`, `lamp`, `curtOpen`, `cook`, `foodName`, `gOpen`, `gK`, `lift` |
| `HOME38.doors[]` | rumah, daun, sumbu geser (x / z), arah +-1, jarak geser, lantai, `near` [x, z, radius] |
| `HOME38.furnCol[id + lantai]` | kotak tabrakan perabot |
| `HOME38.cur` | rumah, indeks lantai, y lantai; null = di luar |
| `spots[]` | `kind`, `lvi`, `x`, `z`, `hd` (rad), `y`; tambahan `cx, cz` (sofaLie), `wx, wz, wr` (wastafel), `sx, sz` (pancuran) |
| `SPOTS[key]` (*) | `s`, `za`, `heading` dan `pitch` (derajat), `name` |
| `MAP_MARKS[]` (*) | `key` (huruf), `name`, `at()` posisi, `go()` aksi, `fis` penanda fisika, `note` |
| `PASPOR_LIST[]` (*) | `id`, `name`, `fact`, `ok()`, `spot` |
| `houseList` | [s, za, lebar s, kedalaman za, tinggi, jenis]; rumah pemain: apt 20 x 13 x 26,6; tapak pusat s + 3, 21 x 12 x 3,6 |

### 3.4 Apartemen (id `apt`)

Lantai (muka atas pelat): 0,15 (lobi), 4,0, 7,1, 10,2, 13,3, 16,4, **19,5 (unit, lantai jadi 19,52)**, 22,6, atap 25,7. Tebal pelat 0,3.

| Bagian | Ukuran |
| --- | --- |
| Pelat lantai | x -10,1..10,1, z -6,6..6,6; lubang lift x -9,9..-7,35, z 2,45..5,35 |
| Balkon tiap lantai | x 10,1..12,05, z -6,6..6,6, tebal 0,2; pagar kaca 1,0 m di x 12 dan z +-6,58, rel x 11,95..12,05 sampai +1,05 |
| Parapet atap | y 25,7..26,6, tebal 0,2 |
| Rumah mesin / kotak atap | x -9,6..-4,4, y 25,7..28, z -3,2..3,2 / x 1..6, y 25,7..26,5, z -2,5..2,5 |
| Inti tangga batu | x -10,15..-5,2, y 3,7..25,68, z -6,65..6,65 |
| Dinding lantai lain | x -5,2..10; satu jendela per 3,04 m di sisi z dan per 3,25 m di sisi x 10: lebar 60%, dari 32% sampai 85% tinggi pita 2,8 m, kusen putih, satu mullion tengah |
| Unit lantai 7 | kaca bening y 19,5..22,3 di z -6,5 (x -5,2..10), z 6,5 (x -1..10; x -5,2..-1 kaca buram), x 10 (z -6,5..-1 dan 1..6,5), mullion tiap sekitar 2,6 m, balok pintu balkon y 21,8..21,9 |
| Lobi | kaca z -6,5: x -9,9..-6,1 dan -3,9..1,9, y 0,15..3,7; pintu x -6..-4 tinggi 2,45; blok tertutup x 2..10; plafon 3,68 |
| Kanopi | x -7,5..-2,5, y 3,4..3,7, z -7,6..-6,5; lis tipis x -10,15..2,1 di y 3,7 |
| Ruang luncur lift | x -9,85..-7,4, z 2,6..5,2; pintu di x -7,4, z 3,35..4,45, tinggi 2,15; kusen; lampu penunjuk y +2,35 |
| Kabin lift | dalam x -9,7..-7,5, z 2,7..5,1, tinggi 2,3; pegangan y 0,9..1,0; panel tombol x -7,6..-7,5, y 0,9..1,5, z 4,75..4,95 |

Tata ruang lantai 7 (dinding dalam tebal 0,12; pintu tinggi 2,12 sampai 2,15; plafon y 22,28, tinggi bersih 2,76):

| Ruang | Batas x | Batas z | Pintu |
| --- | --- | --- | --- |
| Lorong lift | -7,4..-5,2 | -1..5,5 | lift x -7,4 z 3,35..4,45; unit x -5,1 z 0..1 |
| Masuk dan koridor unit | -5..-1 | -0,5..1,5 | - |
| Kamar tidur | -5..2 | -6,45..-0,5 | z -0,5, x -2,5..-1,5 |
| Kamar mandi | -5..-1 | 1,5..6,45 | z 1,5, x -3..-2,2 |
| Ruang tamu | 2..10 | -6,45..-0,5 | terbuka ke +z |
| Dapur dan makan | -1..10 | -0,5..6,45 | balkon x 10, z -1..1 |
| Balkon | 10,1..11,95 | -6,55..6,55 | - |

Lampu plafon 1,2 x 1,2 m (x, z): (-1,5; -3,5), (6; -3), (6; 3), (1; 4), (-3; 4), (-6,3; 2). Lampu lobi: x -4,5..-4 z -4..4 dan x -2..1,4 z -0,3..0,3.

Perabot [x, z, rot derajat, ukuran]:

| Ruang | Isi |
| --- | --- |
| Ruang tamu | lemari TV 1,9 m [2,28, -3,5, 90]; karpet 3,2 x 2,4 [4,7, -3,5]; sofa 2,6 x 0,95 [6,42, -3,5, -90]; meja kopi 1,1 x 0,6 [4,6, -3,5, 90]; kursi santai 0,9 x 0,85 kuning tua [4,4, -5,62, 0]; lampu lantai [6,95, -5,45]; rak buku 1,4 x 1,9 x 0,35 [2,25, -1,4, 90] |
| Tanaman (tinggi) | [9,45, -5,95] 1,4; [2,45, -6,0] 0,8; [9,45, 5,95] 1,2; [9,45, 1,55] 0,9; kamar [1,5, -1,0] 0,9 |
| Dapur | deret 3,9 m [-0,63, 3,55, 90], bak cuci lokal +1,15, kompor lokal -1,05; kulkas [-0,6, 5,88, 90]; pulau 2,4 x 0,9 [1,5, 3,9, 90]; 3 kursi bar [2,22, 3,2 / 3,9 / 4,6]; 2 lampu gantung kecil [1,5, 3,3 / 4,5] |
| Makan | meja 1,8 x 0,9 [6,2, 3,0]; 4 kursi x 5,75 dan 6,65, z 2,14 (rot 0) dan 3,86 (rot 180); lampu gantung di atas meja |
| Masuk | lemari sepatu 1,1 m + cermin [-4,15, 1,25, 180] |
| Kamar tidur | karpet 2,0 x 2,6 dan ranjang 1,6 x 2,1 [-2,4 dan -3,89, -3,6, 90]; 2 nakas [-4,72, -4,72 / -2,48, 90]; lemari 2,2 m [-3,75, -0,86, 180]; meja kerja 1,5 m + laptop [0,8, -6,05]; kursi [0,6, -5,45, 180] |
| Kamar mandi | wastafel 1,0 m [-1,33, 2,6, -90]; kloset [-1,36, 4,25, -90]; pancuran 1,4 x 1,34 sudut [-4,94, 6,4, 90] |
| Balkon | meja bundar r 0,3 t 0,55 [11,35, -2,9]; 2 kursi [10,75, -3,6 / -2,2, 90] |
| Lobi (y 0,15) | kotak surat 1,6 m [-4,5, 6,05, 180]; bangku 1,8 m [1,6, -1,5, -90]; tanaman 1,3 di [1,4, -5,9], [-9,3, -5,9], [-9,3, 1,9]; keset 2,0 x 1,1 [-5, -5,6] |
| Detail | lukisan [2,06, -5,35, 90] 0,55 x 0,75 y +1,5; [-5, -3,6, 90] 1,3 x 0,6 y +1,62; [-4,15, 1,44, 180] 0,8 x 0,5 y +1,6; AC y +2,3 di [2,06, -1,4, 90] dan [0,3, -0,56, 180]; vas di meja makan; handuk [-4,3, 1,56]; keset mandi [-3,05, 5,65] |
| Luar | plat "38" [-5, -7,6] y 3,55; pot balkon 3,0 m di x 11,72, z bergantian -4 dan 4 (lantai unit z 4); AC atap x -3, -1,6, -0,2 z 4,2 |

Spot, lantai unit (kind x, z, hd derajat): sofa 6,3 di z -4,25 / -3,5 / -2,75 (-90); sofaLie 6,3, -4,75 (-90); sofa 4,4, -5,5 (0); cook -0,05, 4,6 (-90); fridge -0,05, 5,88 (-90); stool 2,22 di z 3,2 / 3,9 / 4,6 (-90); chair 5,75 dan 6,65 di z 2,14 (0) dan 3,86 (180); bed -3,7, -3,6 (90); chair 0,6, -5,45 (180); sink -1,9, 2,6 (90); toilet -1,95, 4,25 (90); shower -3,95, 5,5 (90); chair 10,75 di z -3,6 / -2,2 (90). Lobi: chair 1,6, -1,5 (-90).

Tirai [x, z, rot, panjang]: [-4,95, -6,33, 0, 3,45], [1,95, -6,33, 180, 3,45], [2,1, -6,33, 0, 3,9], [9,85, -6,33, 180, 3,9]; y 19,57 sampai 22,18. Saklar: dekat (-4,6; 1,15) di dinding x -4,995, dan (-1,35; -0,95) di dinding z -0,56.

Pintu [sumbu, arah, titik picu x, z, radius]: lobi x -1 dan x +1 [-5, -6,5, 2,2]; unit z +1 [-5,1, 0,5, 1,6]; kamar x -1 [-2, -0,5, 1,5]; mandi x +1 [-2,6, 1,5, 1,4]; balkon kaca z +1 [10, 0, 1,8].

Kotak tabrakan dinding:
```
lift (kedua lantai): [-10.2,-9.7,2.5,5.3] [-9.9,-7.3,2.45,2.7] [-9.9,-7.3,5.1,5.35] [-7.5,-7.3,2.5,3.35] [-7.5,-7.3,4.45,5.3]
lobi: [-10.3,-6,-6.75,-6.35] [-4,2.2,-6.75,-6.35] [-10.3,2.2,6.35,6.75] [-10.3,-9.85,-6.75,6.75] [1.85,2.3,-6.75,6.75]
unit: [-10.3,12.2,-6.75,-6.4] [-10.3,12.2,6.4,6.75] [-10.3,-7.4,-6.75,2.6] [-10.3,-7.4,5.2,6.75] [-7.4,-5.2,-6.75,-1] [-7.4,-5.2,5.5,6.75]
      [-5.25,-4.95,-6.75,0] [-5.25,-4.95,1,6.75] [-5,-2.5,-0.58,-0.42] [-1.5,2.06,-0.58,-0.42] [1.94,2.06,-6.5,-0.42] [-5,-3,1.44,1.56]
      [-2.2,-0.94,1.44,1.56] [-1.06,-0.94,1.44,6.5] [9.9,10.1,-6.5,-1] [9.9,10.1,1,6.5] [11.9,12.3,-6.75,6.75] [11.5,11.95,2.5,5.5]
luar: [-10,-6,-6.65,-6.35] [-4,10,-6.65,-6.35] [-10,10,6.35,6.65] [-10.15,-9.85,-6.5,6.5] [9.85,10.15,-6.5,6.5]
```

### 3.5 Rumah tapak (id `tapak`)

| Bagian | Ukuran |
| --- | --- |
| Pelat | x -7,3..7,3, y 0..0,3, z -5,8..5,8; anak tangga x -3,3..-1,7, y 0..0,15, z -6,6..-5,8; teras x -7,5..5, y 0..0,12, z 5,8..9,5; pelat garasi x 7..13, y 0..0,3, z -5,5..0,5 |
| Dinding luar | tebal 0,25, y 0,3..3,2, di z +-5,5 dan x +-7; krem `#ece2cd`; papan cedar x -7,2..-4,4 di z -5,7 |
| Lubang depan (z -5,5) | jendela x -6,4..-4,2 y 1..2,7; pintu x -3..-2 y 0,3..2,4; jendela x -1,4..2,6 y 0,7..2,7; buram x 4,6..6 y 1,7..2,5 |
| Lubang belakang (z 5,5) | kaca geser x -6,4..1,6 y 0,3..2,75 (pintu x -2,5..-0,5); jendela x 3,6..6,4 y 0,9..2,7 |
| Lubang samping | x -7: z -3,5..3,5 y 0,9..2,7; x 7: z 1,8..4,6 y 0,9..2,7 |
| Garasi | dinding z -5,5 dan 0,5, x 13, y 0,3..2,9; pintu x 7,6..12,4 sampai y 2,5 (4,8 x 2,2 m, 6 panel); atap datar x 7..13,6, y 2,9..3,2, z -6,4..1 |
| Atap | pelat y 3,2..3,55, x -7,8..7,5, z -6,4..6,4; limas dari y 3,65: x -7,95..7,65, z -6,55..6,55, miring 20 derajat, bubungan x -1,4..1,1 di y 6,034 |
| Tiang teras | x -7,6..-7,45 dan 7,15..7,3, z 6,05..6,2 |
| Tekstur genteng | baris 0,2 m, sambungan 0,3 m, `#a5614a` |

| Ruang | Batas x | Batas z | Pintu |
| --- | --- | --- | --- |
| Ruang keluarga, dapur, makan | -7..3 | -5,5..5,5 | depan x -3..-2; belakang x -2,5..-0,5 |
| Lorong | 3..7 | -2..0,8 | ke garasi x 7, z -1,4..-0,4 |
| Kamar mandi | 3..7 | -5,5..-2 | z -2, x 4,2..5 |
| Kamar tidur | 3..7 | 0,8..5,5 | z 0,8, x 4,2..5,2 |
| Garasi | 7..13 | -5,5..0,5 | gulung di z -5,5 |

Lampu plafon 1 x 1 m: (-4,5; -2,5), (-1; -2,5), (-3,5; 3), (0,5; 3), (5; 3), (5; -3,6), (5; -0,6), garasi (10; -2,5). Plafon 3,2, garasi 2,9.

| Ruang | Perabot [x, z, rot] |
| --- | --- |
| Keluarga | lemari TV [2,72, -3,7, -90]; karpet 3,0 x 2,4 [0,5, -3,7]; sofa 2,6 [-1,3, -3,7, 90]; meja kopi [0,45, -3,7, 90]; lampu lantai [-1,3, -5,18]; rak buku 1,2 m [-6,7, -4,6, 90]; lemari sepatu 0,8 tanpa cermin [-3,5, -5,18] |
| Tanaman | [-6,4, 5,0] 1,3; [-6,4, -3,7] 0,8; [2,4, -5,0] 1,0 |
| Dapur | deret 3,7 m [2,63, 2,75, -90], bak cuci -0,95, kompor 0,95; kulkas [2,6, 4,98, -90]; pulau 2,4 x 0,9 [1,2, 2,75, -90]; 3 kursi bar [0,48, 2,05 / 2,75 / 3,45]; lampu gantung [1,2, 2,15 / 3,35] |
| Makan | meja [-4,4, 2,6]; kursi x -4,85 dan -3,95, z 1,74 (0) dan 3,46 (180) |
| Kamar tidur | ranjang [4,12, 3,3, 90]; nakas [3,3, 2,05 / 4,55, 90]; lemari 1,5 m [6,1, 1,18, 0] |
| Kamar mandi | wastafel [3,33, -3,6, 90]; kloset [6,55, -2,9, -90]; pancuran 1,3 x 1,46 [6,86, -5,36, -90] |
| Garasi, teras | rak 2,4 m [12,6, -2,0, -90]; meja bundar r 0,4 [-3,6, 7,6] + kursi [-4,35, 90] dan [-2,85, -90] |
| Detail | lukisan [-6,875, 4,4, 90], [3,06, 3,3, 90], [2,94, -4,95, -90]; AC [2,94, -2,55, -90], [6,1, 0,86, 0]; vas di meja |
| Luar | plat "12" [-4,85, -5,7] y 1,65; lampu dinding [-3,55, -5,625] y 2,05 dan [10, -5,625] y 2,68; kotak surat [-0,9, -6,35]; pot 2,5 m [-5,85, -6,1]; lampu taman [-7,2, 9,2] dan [4,6, 9,2]; panel surya 1,0 x 1,64 m, x = -1,6 + 1,08 i (i 0..4), z 2,95 dan 4,75, 12 cm di atas genteng |

Spot (y 0,32): sofa -1,18 di z -2,95 / -3,7 / -4,45 (90); sofaLie -1,18, -4,95 (90); cook 2,05, 3,7 (90); fridge 2,05, 4,98 (90); stool 0,48 di z 2,05 / 2,75 / 3,45 (90); chair -4,85 dan -3,95 di z 1,74 (0) dan 3,46 (180); bed 4,3, 3,3 (90); sink 3,9, -3,6 (-90); toilet 5,95, -2,9 (-90); shower 5,85, -4,5 (-90).
Tirai: [6,8, 1,85, -90, 1,4], [6,8, 4,55, 90, 1,4], [-1,35, -5,3, 0, 2,0], [2,55, -5,3, 180, 2,0], [-6,35, -5,3, 0, 2,1]; y 0,37 sampai 3,02. Saklar: (-1,8; -4,85) dinding z -5,38; (3,95; 1,25) dinding z 0,86; (5,3; -2,45) dinding z -2,06.
Pintu: depan x -1 [-2,5, -5,5, 1,8]; belakang kaca x +1 [-1,5, 5,5, 1,8]; mandi x -1 [4,6, -2, 1,4]; kamar x +1 [4,7, 0,8, 1,4]; garasi z +1 [7, -0,9, 1,4].

```
dinding dalam: [-7.2,-3,-5.65,-5.35] [-2,7.2,-5.65,-5.35] [-7.2,-2.5,5.35,5.65] [-0.5,7.2,5.35,5.65] [-7.2,-6.85,-5.6,5.6] [6.85,7.15,0.5,5.6]
 [6.85,7.15,-5.6,-1.4] [6.85,7.15,-0.4,0.6] [7,12.9,0.35,0.65] [12.85,13.2,-5.6,0.6] [7,7.6,-5.65,-5.35] [12.4,13.2,-5.65,-5.35]
 [2.94,3.06,-5.4,-2] [2.94,3.06,0.8,5.4] [3,4.2,-2.06,-1.94] [5,6.9,-2.06,-1.94] [3,4.2,0.74,0.86] [5.2,6.9,0.74,0.86]
```

### 3.6 Ukuran perabot (untuk Blender; lebar x tinggi x dalam)

| Benda | Ukuran dan bagian penting |
| --- | --- |
| Sofa | w x 0,9 x 0,95; dudukan 0,55, lengan 0,62 tebal 0,16, 3 bantal duduk bila w > 1,8, 2 bantal hias kuning |
| Meja kopi | 1,1 x 0,40 x 0,6, rak bawah y 0,1, 2 buku, vas |
| Lemari TV | 1,9 x 0,5 x 0,42; TV 65 inci 1,48 x 0,84 di y 0,92..1,76 (layar 1,44 x 0,80); soundbar 0,9 m |
| Dapur | meja batu y 0,86..0,90 dalam 0,63; pintu tiap 0,6; lemari atas y 1,45..2,15 dalam 0,35; tudung di atas kompor; kompor tanam 0,6 x 0,42 |
| Kulkas | 0,70 x 1,98 x 0,66; pintu bawah y 0,02..1,2 berengsel kiri, freezer atas tetap, 2 rak kaca |
| Pulau | 2,4 x 0,94 x 0,9, badan kayu walnut |
| Meja makan / kursi | 1,8 x 0,76 x 0,9 / dudukan 0,48, sandaran 0,86 |
| Kursi bar | dudukan bundar r 0,18 di 0,72 |
| Ranjang | 1,6 x 2,1, kasur atas 0,55, selimut 0,6, kepala 1,05 |
| Nakas / lemari / meja kerja | 0,44 x 0,55 x 0,4 / w x 2,2 x 0,6 pintu tiap 0,55 / 1,5 x 0,75 x 0,6 |
| Wastafel / kloset | 1,0 x 0,85 x 0,5 cermin y 1,15..1,95 / dudukan 0,44, tangki dinding 0,95 |
| Rak buku / rak garasi / kotak surat | 5 rak / 4 rak 2,0 m / 6 x 4 pintu, y 0,9..1,8 |
| Lampu lantai / gantung | 1,62 m, kap r 0,17..0,22 / tudung r 0,22 (kecil 0,14), 0,95 m di bawah plafon |
| Tanaman | pot 0,4 m r 0,2, daun 6 gumpal |

Warna (sRGB): kain `6d7884`, kain hias `b48a50`, linen `ece8df`, selimut `56697b`, ek `c49a6c`, walnut `6a4630`, hitam `232427`, putih `f0efeb`, batu `dcd8d0`, keramik `fafaf8`, karpet `9b8f7e`, daun `4b7240`, pot `cbc2b4`, baja `a9afb6`, pintu `8a6446`, panel gedung `e8e5de`, kusen luar `9a9da1`, lis atap `d6d1c6`, paving `a9a49a`. Tekstur lantai kayu 1,6 m per petak (8 papan), keramik 30 x 60 cm, teraso 60 cm, batu fasad 1,2 x 0,6 m.

### 3.7 Penanda peta (nilai hidup)

| Huruf | Nama | s | za | h |
| --- | --- | --- | --- | --- |
| 1 | Rumah Cooper | 300 | 7281 | 0 |
| 2 | Puncak bukit | 640 | 7560 | 0 |
| 3 | Ladang jagung | 238,64 | 7374,11 | 0 |
| 4 | Ladang gandum | 5872,78 | 4949,04 | 0 |
| 5 | Skyway | 3143,59 | 1400 | 0 |
| 6 | Lapangan baseball | 4382,90 | 1625 | 0 |
| 7 | Terminal spaceport | 110 | 218 | 0 |
| 8 | Kokpit shuttle | 110 | 152 | 0 |
| 9 | Air mancur Coriolis | 40,70 | 669,39 | 0 |
| 0 | Hutan lebat | 2634,50 | 4600 | 0 |
| L | Lift ke sumbu | 60 | 18 | 0 |
| N | Pusat New York | 40,70 | 657,39 | 0 |
| P | Pasar New York | 64,17 | 1053,5 | 0 |
| T | Pasar tani Taman Nil | 50 | 2931,5 | 0 |
| X | Stasiun Skyway A | 3163,19 | 405 | 0 |
| Y | Stasiun Skyway Tengah | 3163,19 | 3905 | 0 |
| Z | Stasiun Skyway B | 3163,19 | 7655 | 0 |
| O | Stasiun Cap B Barat | 25 | 7981,2 | 0 |
| Q | Stasiun Cap B Skyway | 3171,59 | 7981,2 | 0 |
| A | Apartemen (rumahmu) | 6072,53 | 525,28 | 0 |
| T | Rumah tapak (rumahmu) | 2095,07 | 374,09 | 0 |
| D | Dek pandang menara 175 m | 95,61 | 539,26 | 175 |
| H | Hub nol-g di sumbu | 60 | 44 | 1000 |
| A | Akuaduk Skyway dan pipa pompa | 3141,59 | 2381,66 | 0 |
| U | Rumah pompa utilitas | 2979,35 | 6481,89 | 0 |
| W | Danau terbesar | 4100 | 5426 | 0 |
| J | Jalan cincin struktur | 600 | 5000 | 0 |
| K | Kapsul ke dermaga despun | 60 | 0 | 1000 |
| B | Tepi end cap B (sinar Matahari) | 300 | 7800 | 0 |

Titik mulai: s 14, za 625, heading 0, pitch 4 derajat. Menara ikon s 95,61, za 539,26, tinggi 221 m. Air mancur pusat s 40,70, za 657,39.

### 3.8 Hal yang perlu diputuskan atau diperbaiki di Godot

- Huruf A dan T dipakai dua penanda. Beri huruf unik untuk rumah.
- Konstanta awal `FIELD = {520, 2990}` diganti saat muat; lapangan sebenarnya di s 4389,9, za 1625. Jangan salin konstantanya. Hal yang sama untuk ladang gandum (4949, bukan dekat bukit).
- Lantai garasi 0,3 m di atas jalan tanpa ramp, dan motor / mobil memakai tinggi tanah biasa, jadi kendaraan di garasi kemungkinan tenggelam 0,3 m. Buat ramp.
- Unit hanya bisa dimasuki lewat lift; tidak ada tangga yang bisa dipakai.
- Rumah tidak punya kamera atau pose tubuh pemain: duduk dan tidur hanya memindahkan mata.
- Komentar source kadang tertinggal dari kode (interval probe pantulan, "TV 3 saluran"). Di dokumen ini yang dipakai adalah kode.

## 4. Cakupan baca

| Rentang | Cara baca |
| --- | --- |
| 23604-26659 | Dibaca penuh dan berurutan, tanpa melompati baris |
| 1300-1366, 4183-4200, 4843-4871, 6925-6955, 6985-6990, 7876-7897, 7917-8030 | Dibaca karena dipakai langsung oleh bagianku |
| 8581-9268 | Dibaca untuk peta, hologram, paspor, kamera, simpan. Baris yang lebih panjang dari 900 sampai 1.200 karakter terpotong di tampilan |
| 2489-2622, 9627-9660, 13237-13270, 16138-16144, 23025-23065 | Dibaca cepat, hanya untuk konstanta |
| `shared/camera.js` 1-215, 485-512, 660-715 dari 741 baris | Dibaca cepat; sisa (overlay LED, simpan, perekam) tidak dibaca |
| `shared/gamepad.js` 1-30, `shared/vr.js`, `shared/prof.js` | Hanya kepala gamepad; dua lainnya tidak dibaca |

Nilai hidup (posisi rumah, spot, penanda, jumlah bangku) diambil lewat pembacaan saja dari halaman web yang sudah berjalan di port 8801. Repo tidak diubah.
