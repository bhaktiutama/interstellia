# Inventaris Copper Corn Station, bagian 6 (index.html baris 16965 sampai 20263)

Isi bagian ini: ornamen rumah, mobil parkir, halte bus, atap gedung, perlintasan trem, LOD perabot, spaceport (dermaga, terminal, tiga wahana, penerbangan, sandar), kafe dan suasana, bendera, layang-layang, pejalan kaki, payung, baseball, burung, hujan, air mancur (tetes).

Singkatan: `sm(a,b,x)` = smoothstep (jepit x ke 0..1 lalu t*t*(3-2t)); `wrapS(d)` = selisih busur terpendek; `modS(s)` = s modulo keliling; T = `clock.sim` (detik fisika). Preset grafik urut [Ultra, Tinggi, Sedang, Rendah, Hemat]. "(luar)" = konstanta atau fungsi yang didefinisikan di luar bagian ini, nilainya sudah dicek di source.
Kolom "Untuk game": sekarang = perlu di versi duplikat pertama; nanti = setelah inti jalan; tidak = khusus web.

## 1. Tabel fitur

| Fitur | Rumus dan konstanta penting | Fungsi / objek asal (baris) | Untuk game | Alasan singkat |
|---|---|---|---|---|
| Daun jendela rumah | Panel 0,6 x 1,5 m di x = +-1,0, 10 bilah; peluang 0,25 (rumah deret) / 0,45; 8 warna; radius 130 m | blok ORN36, `shutter` 16952-17010 | nanti | Detail dekat, bagus dipindah ke mesh rumah Blender |
| Kotak bunga jendela | 1,44 x 0,2 x 0,22 m, 2 palet bunga; peluang 0,3 / 0,4; lantai atas 50%; radius 110 m | `fbox` 16969-17010 | nanti | Sama |
| Talang dan pipa turun | Talang di 90% rumah, tinggi h x 0,985 / 0,97 / 0,9592 - 0,01 (perisai / pelana-z / pelana); radius 160 / 120 / 100 m | `gutter`, `pipe`, `elbow` 16974-17025 | nanti | Sama |
| Pintu garasi berpanel | lebar min(W-1, 3) + 0,06, tinggi 2,32 m; syarat lebar >= 5 dan tinggi >= 2,8; radius 150 m | `garage` 16977, 17034-17040 | nanti | Sama |
| Kotak surat | peluang 0,6, v = 0,55 m dari tepi jalan, +-1,1 m dari pintu; radius 90 m | `mailbox` 16979, 17026-17032 | nanti | Sama |
| Mobil parkir tepi jalan | sel pusat dan menengah, 80% petak terisi, jarak antarmobil 5,4-7,0 m, 3,9 m dari as jalan lokal, 10 warna, 6 jenis; kolider | PARKED 17061-17162 | sekarang | Mengisi kota, ada tabrakan, sebagian bisa dikemudikan |
| Mobil di lahan parkir | 35-75% petak, mobil diambil dari tepi jalan radius 150 m, 25% masuk mundur | 17106-17125 | sekarang | Tata letak ikut source |
| Mobil parkir detail dekat | radius per preset [150, 120, 80, 40, 0] m; dekat memakai bentuk detail, jauh kotak | CAR_NEAR 17167-17209 | sekarang | Di Godot cukup LOD mesh, pertahankan radiusnya |
| Halte bus | atap 5,4 x 1,8 m di 2,55 m, kaca belakang 4,9 m, bangku 3,0 m, tiang tanda x 3,2 z 0,65 dengan papan warna jalur; kolider 4 buah; radius 300 m | 17213-17258 | sekarang | Titik naik bus |
| Layar kedatangan halte | kanvas 256 x 96, dua sisi, 0,9 x 0,32 m, tinggi 2,18 m; radius 160 m | 17259-17271 | nanti | Hiasan menyala (isi diganti sistem bus di bagian lain) |
| Dinding pembatas atap gedung | tinggi 0,9-1,2 m (gedung kaca 1,15), tebal 0,25; radius 400 m | GEDUNG `g34para` 17278-17306 | sekarang | Siluet kota, satukan ke mesh gedung |
| Penangkal petir sudut atap | gedung dengan puncak > 28 m, 4 sudut, 3,5 cm x 1,6 m; radius 90 m | 17307 | nanti | Sangat kecil |
| Tiang antena atap | puncak > 55 m, peluang 0,7, 1-2 buah, tinggi 4-14 m, diameter 0,3-0,54 m, terlihat dari jauh | 17308-17309, 17363 | sekarang | Siluet jauh |
| Atap hijau | puncak < 22 m, luas > 150 m2, peluang 0,14, tebal 0,28 m | 17310-17311, 17365 | nanti | Variasi atap |
| Tangki air kayu | diameter 2,6 m, tinggi 1,15 x 3,2 = 3,7 m, 4 kaki, 3 sabuk, kerucut | `tankGeo` 17348-17362 | sekarang | Ikon atap kota, murah |
| Ruang mesin lift, kipas dan kisi AC | slab atap menjorok 0,2 m tiap sisi, pintu 0,9 x 2,05, kisi 1,3 x 0,9, kipas 0,62 x sisi pendek; radius 200-260 m | 17314-17329 | nanti | Dilihat hanya dari dek atau udara |
| Perlintasan trem | 8 lokasi, 4 tiang silang, 2 palang 12 m, garis henti; palang 5 s; lampu bergantian 1 Hz | XVIS 17373-17433 | sekarang | Trem dan lalu lintas jalan bersama |
| Lampu lalu lintas menyala sesuai fase | warna dari `sigState`, terang 1,8 + 2,6 x malam | `updateFurniture` 17489-17496 | sekarang | Pejalan dan mobil memakai fase ini |
| LOD perabot dalam radius | kirim ulang tiap pemain pindah 20 m; grid 98 x 129 sel (64 m); geser LOD menurut zoom lensa | `furnGrid`, `furnCand`, `updateFurniture` 17434-17498 | sekarang | Di Godot: MultiMesh per sel 64 m + visibility range |
| Dermaga despun (tidak berputar) | modul pusat r 14 m, 62 m; cincin sandar R 70 m, tabung r 4,5 m di z = -4780; rotasi lokal -omega T | DOCK, PORT 17511-17758, 18266 | sekarang | Objek utama spaceport |
| Radiator, panel surya, tangki, antena dermaga | 4 sayap radiator 30 x 24 m, 8 panel surya 34 x 14 m, 4 tangki r 2,5 x 13 m, piringan r 3,4 m | 17694-17722 | sekarang | Bagian siluet dermaga, dibuat ulang di Blender |
| 4 berth lengkap | sudut 45, 135, 225, 315 derajat; tabung r 1,4 dari 74,5 ke 82,5 m; kerah jingga, penjepit, selang, gantri | 17738-17752 | sekarang | Tempat sandar |
| Suar cincin dermaga | 12 lampu jingga di R 74,8 m, nyala 1 s mati 1 s | 17755-17757, 18272 | sekarang | Penanda gelap |
| Terowongan batang dermaga | 30 cincin lampu biru r 3,2 m tiap 25 m dari z -4010 | 17759-17764 | sekarang | Jalur kapsul |
| Kapsul penumpang | rangka r 1,7 m panjang 2,8 m; 766 m; maks 70 m/s, a 4 m/s2; 27,3 s, Shift atau perjalanan gerbang 5x = 5,5 s | PODG, `portEnterPod`, `stepPod` 17760-17770, 18058-18074 | sekarang | Jalan masuk ke wahana |
| Tiga wahana pilihan | KS-07 10,8 x 10,1 x 4,0; PR-11 19 x 13,8 x 9,3; GX-01 27,5 x 9,9 x 7,5 m; pilihan disimpan | `fleetDesc`, `assignPortShips`, `portSelectShip` 17564-17571, 17854-17883 | sekarang | Pemilik menyebut pesawat harus yang sudah disetujui (v2 AAA) |
| Lambung PBR dengan panel prosedural | roughness 0,72, metal 0,15; alur menggelapkan 55%, kasar +0,2; kaca opacity 0,55 | `ksPanelMat`, `shipHullMat` 17573-17604 | tidak | Digantikan tekstur PBR dari Blender |
| Lampu navigasi wahana | merah kiri, hijau kanan, strobo putih 0,08 s tiap 1,3 s | `makeShip` 17605-17615, NAV 17556, 18271 | sekarang | Murah |
| Semburan mesin | cakram nozel warna (1,5, 1,1, 2,4) x gas | 17608-17611, 18185, 18237 | sekarang | Ganti dengan partikel atau mesh plume |
| Kabin terlihat dari luar | wahana lain memakai kabin diam dengan layar siaga | `staticCabin` 17619-17641 | nanti | Cukup kabin LOD di GLB |
| Kokpit hidup | tongkat, tuas gas, 3 layar MFD 10 Hz | COCKPIT, `fillCockpit`, `drawCockpitScreen` 17775-17796, 18279-18330 | sekarang | Inti pengalaman terbang |
| Layar kiri: data sandar | JARAK, V, DEKAT, GESER, batang V 0-300 m/s dengan garis 30 | 18288-18297 | sekarang | SubViewport 256 px |
| Layar tengah: arah berth dan arah gerak | titik berth skala 90 derajat, penanda prograde / retrograde | 18298-18318 | sekarang | Panduan sandar utama |
| Layar kanan: mode | REM / E SANDAR / KURANGI V / mode, jarak stasiun, MESIN dan RCS % | 18319-18329 | sekarang | Sama |
| Kapal kargo CG-3 di berth 3 | 72 m: modul awak r 4,2 m, 24 kontainer 2,5 x 2,5 x 6,1, radiator 14 x 9, 2 mesin | `makeCargo` 17642-17657, 17853 | sekarang | Pengisi dermaga |
| Kapal tunda TG-1 | 12 m; orbit r 900 m sekitar z -4450 +- 180, periode 420 s | `makeTug` 17658-17666, 18179-18182 | sekarang | Gerak latar murah |
| Shuttle terjadwal berth 2 | siklus 330 s: sandar 120, berangkat 90, hilang 30, tiba 90; percepatan 2 m/s2 | `aiShuttleState` 17841-17852, 18183-18185 | sekarang | Kehidupan dermaga |
| Wahana cadangan parkir berth 4 | wahana ketiga dari urutan armada | 17855-17862 | sekarang | Pilihan pemain |
| Terminal spaceport kaca | s 110, za 196, 120 x 64 x 11 m, dinding kaca + mullion tiap 5 m, tiang tiap 20 / 16 m, 180 kursi, 4 konter | TERM, 17885-18024 | sekarang | Bangunan utama plaza |
| Lantai terminal ditekuk silinder | x' = (R-y) sin(x/R), y' = R - (R-y) cos(x/R), segitiga dibelah sampai 4 m; sagitta 1,8 m | `bendSub`, `bendCyl` 17885-17919 | sekarang | Wajib untuk semua mesh lebar > sekitar 20 m |
| Pintu terminal | selatan lebar 12 m, barat lebar 10 m, bingkai hijau 3,6 m; celah kolisi sama persis | 17933-17953, 18014-18023 | sekarang | Navigasi |
| Papan arah terminal | 8 papan: KELUAR KOTA, MASUK TERMINAL, KELUAR HALTE TREM, GERBANG B1 dst.; hijau #1f7a47, jingga #c4600f | `plate` 17977-18002 | sekarang | Nama dan teks harus sama |
| Papan nama gedung | "SPACEPORT  ·  DERMAGA SUMBU", 26 x 3,2 m | 17971-17975 | sekarang | Sama |
| Papan keberangkatan hidup | 5 baris B1, B2, B3, -, B4; diperbarui tiap 1 s | `drawDepartureBoard` 18025-18048, 18274 | sekarang | Hidup dan informatif |
| Gerbang B1 (perjalanan otomatis) | s 110, za 166,5, radius 4 m; E: lift 994 m 5x, lalu kapsul 5x, lalu pilih wahana; E lagi = lewati | TERM.gate, `portStartTrip` 18050-18057 | sekarang | Jalur utama ke angkasa |
| Layar pilih wahana di berth | kamera mengitari, fase 0,5 + 0,55 sin(0,32 t); panah / A D / 1-3 pilih, E naik, L kembali | `boardGeom`, `boardCamera`, `boardKey` 18075-18146 | sekarang | Pengganti menu |
| Animasi naik lewat palka | 3,2 s ke palka (6 m di atas badan) + 2,4 s turun ke kursi, layar gelap di 45% | 18100-18124 | sekarang | Transisi penting |
| Lepas sandar | 15 m dalam 5 s smoothstep, lalu kendali manual | `portAction`, `stepPort` 18153-18194 | sekarang | Inti |
| Terbang bebas 6 derajat | gas bertahan 0,5/s, mesin 25 m/s2, boost 10x, RCS 3 m/s2, laju putar 0,8 / 1,0 rad/s; tanpa gravitasi dan tanpa hambatan | 18202-18228 | sekarang | Inti |
| Rem otomatis (X) | sampai 75 m/s2, lepas saat < 0,05 m/s, gas jadi nol | 18218, 18224 | sekarang | Memudahkan |
| Batas tabrak stasiun | silinder r 1110, setengah panjang 4034; batang dermaga r 26 | 18229-18235 | sekarang | Pengganti fisika; dermaga cincin sendiri tidak bertabrakan |
| Sandar otomatis (E) | syarat jarak < 400 m dan V < 30 m/s; Hermite, T = jepit(jarak/6, 8, 40) s | `portCanDock`, 18155-18161, 18195-18201 | sekarang | Inti |
| Panduan berth | kotak garis ukuran wahana + silang; hijau berdenyut = bisa sandar, jingga = belum; garis ke berth sudah dimatikan | DGUIDE, `updateDockGuide` 17812-17832 | sekarang | Bantu pemain |
| Kamera kokpit | melihat mouse yaw +-2,4, pitch -1,2..1,3 (0,003 rad/piksel); kepala terdorong 6 mm per m/s2 maks 9 cm; getar | `portMouse`, `updateFlightCamera` 18171-18177, 18241-18255 | sekarang | Rasa terbang |
| Kamera belakang (V) | jarak 34 m (roda 12-90), tinggi 7/34 x jarak, pegas 0,25 s | 18256-18263, (luar) 9334 | sekarang | Sama |
| Prompt terbang dan sandar | teks status lengkap per mode | `portPrompt` 18331-18341 | sekarang | HUD |
| Bunyi penjepit dermaga dan mesin wahana | dipanggil di sini (`portClank`, PORT.thr, PORT.rcs), sintesis di (luar) 15809-15823, 15987-16005, 16111-16119 | 18154, 18201, 18238 | sekarang | Suara utama terbang |
| Kafe trotoar | baris 3-5 meja jarak 3,2 m, 18,6 m dari as arteri, tiap 55 m peluang 0,4, kepadatan >= 0,72; 4 warna payung per baris | VIBE 18355-18413 | sekarang | Kehidupan pusat kota; kursi bisa diduduki |
| Lampu kafe malam | bola r 0,08 m di 2,05 m, warna (0,12+2,6n, 0,1+1,8n, 0,06+0,8n) | 18377, 18533 | sekarang | Emisif + bloom, tanpa Light3D |
| Lampu untaian plaza | tiang tiap 10 m tinggi 3,3 m, bohlam tiap 1,25 m, h = 3,15 - 1,8 u(1-u) | 18414-18427, 18532 | sekarang | Sama |
| Rak sepeda di halte trem | s 5,4 m dari rel, za halte + 15,5; 0-3 sepeda (peluang 0,8) | 18428-18433 | nanti | Hiasan |
| Bendera depan terminal | 6 tiang 9,2 m di za + 37, x +-14, +-20, +-26; kain 2,4 x 1,5 m ikut angin | 18453-18517 | sekarang | Penanda angin |
| Umbul-umbul di tiang lampu | 0,7 x 1,9 m di 6,6 m, selang satu lampu, kepadatan >= 0,65; tampil < 420 m | 18465-18469 | sekarang | Satu MultiMesh |
| 4 desain bendera distrik | lambang cincin, palet di Data peta | 18455-18462 | sekarang | Desain orisinal |
| Layang-layang di taman | 2 buah, jam 7,5-18, 22 m searah angin, tinggi 26 + 3 x hembusan | 18518-18545 | nanti | Murah, manis |
| Jalan setapak taman melengkung | kurva dari ruas bersih >= 30 m, lebar 1,9-3,0 m, cabang, jalur sempit; keliling taman distrik bergelombang | PARK_PATHS 18559-18719 | sekarang | Rute pejalan dan bentuk tanah; hasilnya sebaiknya diekspor sekali |
| Jalan setapak lurus lama | pita 2,6 m | 18589-18609 | tidak | Hanya opsi ?jalur=lama |
| Pejalan trotoar arteri | n = bulat(kepadatan x 40 atau 32 x (0,6..1,4)) per blok; 1,1-1,6 m/s; bolak-balik 1-3 blok | 18837-18864, `stepPeds` 19364-19399 | sekarang | Kehidupan kota |
| Pejalan trotoar jalan lokal | kepadatan x 12, potongan 30-150 m | 18932-18949 | sekarang | Sama |
| Menyeberang ikut lampu | tunggu 13,1 m dari pusat simpang; jalan bila sigQ < 12 s; menyeberang minimal 1,5 m/s | 19371-19381 | sekarang | Perilaku khas |
| Lajur, goyang, berhenti, menoleh etalase | lajur 15,2 / 13,8 m menurut arah, goyang 0,12-0,32 m, berhenti 3-12 s rata-rata tiap 40 s | 18950-18968, 19372-19395 | sekarang | Agar tidak seperti barisan |
| Berpasangan | 10% pejalan, pasangan 0,7-0,9 m di samping | 18962-18965, 19396-19399 | sekarang | Murah |
| Pejalan taman | sampai 1.000 di taman besar menyusuri kurva + keliling taman distrik; anak 12-20% | 18865-18903, 19400-19411 | sekarang | Mengisi taman |
| Pengunjung air mancur | 8 orang, berdiri atau duduk (1/3) 20-90 s di bibir kolam | VIS, `stepVisit` 18722-18824, 18925-18931 | sekarang | Pusat kota hidup |
| Kelompok mengobrol di plaza | 2 kelompok per plaza, 2-3 orang, bubar tiap 3-8 menit, kumpul lagi | 18879-18888, 18763-18824 | sekarang | Sama |
| Orang duduk | bangku 22-30% terisi (8% berdua), kursi kafe 45%, kursi terminal 25% | 18904-18914 | sekarang | Statis, murah |
| Orang di terminal, pasar, halte trem | 30 pejalan aula; penjaga lapak 70%, pembeli panjang lorong/6; 1-4 penunggu halte | 18915-18924 | sekarang | Sama |
| Kepadatan orang menurut jam | `pedAct` tiga zona (kota, taman, terminal) | 19262-19267 | sekarang | Siklus hari |
| 13 karakter orang | Quaternius GLB, 3 tingkat (3000 / 700 / 160 segitiga), bobot karakter per distrik, palet baju kota | 18979-18986, 19073-19181 | sekarang | Boleh dipakai ulang sebagai cadangan; tingkatkan di Blender |
| 8 klip animasi | Jalan, Diam, Lambai, Interaksi, Duduk, 3 varian payung; dipanggang ke tekstur | 19082-19088, 19109-19123 | sekarang | Di Godot: VAT shader pada MultiMesh, bukan ratusan Skeleton3D |
| Model orang kotak lama | 17 kotak | 18990-19072 | tidak | Cadangan ?orang=lama |
| Pejalan menyingkir dan mendorong pemain | geser maks 0,8 m dalam 4 m, berhenti 1,2 s bila < 1,3 m di depan; pemain tertahan 0,62 m | MINGGIR 19428-19460 | sekarang | Tidak menembus orang |
| Payung saat hujan | 75% dewasa, 55% anak; kubah 8 segi r 0,52 m; buka bergiliran; 8 warna (2 bergaris) | 19182-19261, `pedUmbK` 19275-19278 | sekarang | Reaksi cuaca yang terlihat |
| Berteduh saat hujan deras | dari bangku ke payung kafe atau atap halte < 70 m, kembali setelah reda 150 s | `shelterGrid`, `shelterFind`, `rainBench` 19279-19340 | nanti | Bagus, tidak wajib |
| Pilihan pejalan nyala / sedikit / mati | pengali 1 / 0,4 / 0 | `cyclePeds` 19594-19597 | sekarang | Opsi grafik |
| Pertandingan baseball | jam 9-17,5, tidak hujan, pemain < 450 m; lempar 0,55 s, 30% dipukul, lari base 7 m/s, luar 6,5 m/s; 26 penonton dan cadangan | BASEBALL 19600-19689 | nanti | Tempat bersejarah Interstellar, tetapi bukan inti |
| Kawanan burung terbang | [5,4,3,2,1] kawanan 15-40 ekor, boids, taman 18-45 m, kota 70-100 m; pulang ke pohon 17.48-18.30 | `spawnFlock`, `stepBirds` 19850-19898 | sekarang | Langit hidup |
| Formasi V | [2,2,1,1,1], 7-15 ekor, 13 m/s, 150-250 m, sudut 35 derajat, jarak 4,5 m | 19899-19913, 20049-20057 | sekarang | Sangat murah |
| Merpati plaza | kawanan 8-20, jalan 0,32 m/s mengangguk, mematuk 0,42 s, terbang bila pemain < 6 m (motor 12, klakson 30) | `stepPigeons`, `pigeonWalk`, `pigeonFly` 19921-20038 | sekarang | Interaksi alami |
| Pilihan burung nyala / mati | tersimpan | `toggleBirds` 20069-20072 | nanti | Opsi |
| Hujan Coriolis | 7 m/s, hanyut 0,989 m/s melawan putaran, miring 8 derajat; [12000, 9000, 6000, 3000, 1500] garis di kotak 70 x 70 x 45 m, hanya di bawah awan | RAIN 20076-20139 | sekarang | Ciri fisika stasiun |
| Tanah basah dan genangan | naik ke RAIN.k, kering sekitar 0,7 jam stasiun siang hari | `updateRain` 20149-20154 | sekarang | Uniform global shader tanah |
| Tempat terlindung hujan | trem, kereta, bus, lift, hub, kapsul, wahana, rumah pemain, terminal | `rainSheltered` 20140-20145 | sekarang | Partikel dan suara |
| Suara hujan mengikuti awan di atas | RAIN.local pegas 3 s; gain di (luar) 16058-16063 | 20159-20164 | sekarang | Sama |
| Angin menguat saat mendung | base = 1,4 + 2,1 x mendung | 20165 | sekarang | Rumput, bendera, hujan |
| Air mancur Coriolis | kolam r 4,6 m; 1 semburan 10 m/s + 8 semburan 6 m/s di r 2,6; geser 1,37 dan 0,30 m; 3.600 tetes | 20176-20265 (lanjutan kolom, percik, riak 20266 dst.) | sekarang | Ikon plaza pusat |
| Plakat air mancur | di s pusat, za + 6,4; E dalam 3,5 m | 20186, 20192 | sekarang | Edukasi fisika |
| Label bantuan (`setLabText`) dan papan kolom | teks Indonesia per tahap terbang | 18056, 18062, 18123, 18134, 18154, 18194, 18201 | sekarang | Salin teksnya |

## 2. Rumus untuk disalin

### 2.1 Kerangka dan konstanta dasar (luar, dicek)
```
R=1000; L=8000; HALF_L=4000; g=9.81; OMEGA=sqrt(g/R)=0.0990454 rad/s (63.437 s per putaran)
CIRC=6283.1853; ART=CIRC/26=241.66097; ART_Z=250; lebar jalan: arteri 24, boulevard 40, lokal 10, cincin 16
SKY_S=pi*R=3141.59 (jendela Skyway); TRAM.s=0; RINGS_Z=[1000..7000 tiap 1000]
CITY za 250..2500; PARKZ za 2600..3200
titik(s,za,h): th=s/R; r=R-h; pos=(r cos th, r sin th, za-4000)
atas=(-cos th,-sin th,0)  tangen(+s)=(-sin th,cos th,0)  sumbu=(0,0,1)
basis lokal: x=tangen(+s), y=atas, z=+za   (tangan kanan, sama dengan Godot)
arah hadap hd: maju F=tangen*sin(hd)+z*cos(hd); kanan-model Rt=cross(atas,F); rotasi Y lokal = hd
  hd=0 menghadap +za, hd=pi/2 menghadap +s. hd=atan2(ds,dza)
acak LCG: sd=(sd*16807)%2147483647; r=sd/2147483647   (pakai benih yang sama agar tata letak sama)
```

### 2.2 Perabot, atap, perlintasan
```
hash rumah hh(a,b,c): x=imul(a,0x27d4eb2d)^imul(b,0x165667b1)^imul(c,0x9e3779b1);
  x=imul(x^(x>>>15),0x85ebca6b); x^=x>>>13; x=imul(x,0xc2b2ae35); x^=x>>>16; (x>>>0)/2^32
  a=round(u*8), b=round(e*8)*3+dir, c = nomor pilihan (1 daun jendela, 2 warnanya, 3-5 bunga, 6-8 talang, 9-12 kotak surat, 21 garasi)
jendela rumah: nB=max(1,floor(w/3.4+0.5)); bay=w/nB; lebar kaca=0.4*bay; pintu di bay floor(nB/2) lantai dasar;
  jumlah lantai = floor((h-2.82)/2.9)+1; pusat daun jendela y=lantai*2.9+1.624; kotak bunga y=lantai*2.9+0.62; skala x=lebar/1.36

mobil parkir (benih posisi 22040, jenis 22404, lahan 32555): tiap ruas jalan lokal, mulai dan akhir 12 m dari tepi arteri;
  p=a+4r; ulang {L=5.4+1.6r; isi=r<0.8; lat=3.9+(r-0.5)*0.3; yaw=(r-0.5)*0.06; warna=floor(r*10)}; p+=L
  buang bila < 9 m dari as jalan silang, di air (3 m), pita cincin (14 m), lapangan baseball (4 m), Skyway (55 m), boulevard (24 m)
  hadap: jalan sejajar za: 0 (sisi +) atau pi; sejajar s: +pi/2 (sisi +) atau -pi/2
  jenis: sedan .34 hatchback .22 suv .18 van .08 pickup .08 taksi .10; kolider setengah = (0.95*wx, h+0.05)
  cat: e8e8e6 1d1f22 8c9196 9a1c1c 1f3a66 c9c3b5 2f5a3a d8a23a 5a6470 f2f2f0; taksi e9b10e
  bodi sedan 1.78 x 4.4 m, atap 1.45 m, roda poros +-1.35 m, diameter 0.6

perlintasan trem: za = m*250, m = 1,2,3,5,6,7,9,10; P=21.5; E=13.5
  tiang (s,za): (P,zc+E) (-P,zc-E) (P,zc-E) (-P,zc+E); palang: (P+.3,zc+E,yaw pi) (-P-.3,zc-E,yaw 0), engsel 1.05 m, panjang 12 m belang 1 m
  tertutup bila d<30 m atau (trem mendekat dan (d-30)/max(v,2)<10 s), d=max(0,|za_trem-zc|-9)
  arm: naik/turun dt/5 menuju 1 (tertutup) / 0; k=arm*arm*(3-2arm); sudut X = -1.45*(1-k)
  lampu kiri nyala bila T mod 1 < 0.5, kanan sebaliknya; terang 2.6+3*malam; garis henti s=+-23.8, batang 0.5 x 1.02 m tiap 1 m
  bel: tiap 0.55 s, 1850 Hz, volume 0.05*(1-d/150)

lampu lalu lintas (luar): p=(T - m*18.5 - k*17.9) mod 60; q=(sumbu melingkar)?(p+30) mod 60:p; q<26 hijau, <29 kuning, selain itu merah
```

### 2.3 Spaceport: posisi
```
zArm=-4740 (ujung batang, r 16, panjang 700 dari hub 40 m); ringZ=-4780; ringR=70; berthR=84.2
berth i sudut a=45,135,225,315 derajat: pusat = (84.2 cos a, 84.2 sin a, ringZ + zOff)
  B1 pemain (59.54, 59.54,-4781) B2 terjadwal (-59.54, 59.54,-4781) B3 kargo (-59.54,-59.54,-4750.5) B4 parkir (59.54,-59.54,-4781)
  basis wahana: y=(-cos a,-sin a,0) (palka ke sumbu), z=(0,0,1), x=cross(y,z); hidung = -z (menjauhi stasiun)
geser badan up = 2.67 - bb.max.y (KS-07: 0.62), jadi puncak badan 2.67 m di atas titik berth
Kerangka: dalam stasiun DOCK.rotation.z=-OMEGA*T. Saat kamera luar atau terbang: scene.rotation.z=+OMEGA*T, jadi DOCK diam di dunia.
  Posisi dan kecepatan wahana selalu di kerangka DOCK (inersia).
Lampu dermaga: Directional #fff4e6 energi 2.2 arah dari (0.75,0.45,0.35); ambient #8090a8 0.35
strobo: (T mod 1.3)<0.08 ? 6 : 0.05; suar: (T mod 2)<1 ? (3,1.6,0.2) : (0.3,0.15,0.02)
```
Ukuran dermaga (z0 = -4740, semua sepanjang -z): bantalan torus R 18 r 2,5 + 24 baut kubus 1,2 di R 20,6; modul 8 segmen r 14 x 7,5 m jarak 7,75 mulai z0-4,9 (putih [.84 .86 .88] dan [.74 .76 .79] bergantian), 12 jendela per segmen; port depan r 5 x 8 di z0-67, kerah jingga di z0-71, 8 kelopak; radiator pusat r 32, z0-22, ukuran 30 radial x 24; panel surya pusat r 37, z0-10 +-8,2, ukuran 34 x 14; tangki r 18,4, z0-56; piringan r 3,4 di tiang 14-22 m z0-30; 3 cambuk; cincin R 70 r 4,5 dengan 48 pita dan 96 jendela; 8 lengan r 1,7 (sudut 22,5 + 45k) dengan 6 rusuk; berth: kerah torus 2,1 di r 82,4, 8 kelopak r 82,7, penjepit 9 m di z +-9, selang z +-2,2, gantri 7 m di z +-11 dan tangen +-3,4.

### 2.4 Kapsul, naik wahana
```
zHub=-3999; zDock=-4765; total=766
fast = Shift atau perjalanan gerbang ? 5 : 1
v=min(70, sqrt(8*(tempuh+0.5)), sqrt(8*sisa))*fast; z+=arah*min(v*dt,sisa); selesai bila sisa<=1e-3
tiba dermaga: mode "board"; tiba hub: melayang di z zHub+2
kamera pilih: C = pusat berth + u*(h/2-2.7), C.z += (bbz_max+bbz_min)/2;  u=(cos a,sin a,0) t=(-sin a,cos a,0)
  Rk=max(panjang,lebar)*1.4+16; ph=0.5+0.55*sin(0.32*t)
  pos = C + t*Rk*0.85*cos ph - z*Rk*0.85*sin ph - u*(h/2+0.34*Rk); atas kamera = -u; lihat C; buka dari gelap 0.8 s
naik (E): 0..3.2 s dari kamera ke palka (mata.x, puncak+6, mata.z) smoothstep; 3.2..5.6 s palka ke mata pilot;
  gelap = max(0,1-|u-0.45|/0.2); interior tampil bila u>0.45; selesai pitch pandangan -0.05. E lagi setelah 0.4 s = langsung duduk
mata pilot KS-07 = (0, 0.68+0.62, -1.15) di ruang wahana; near kamera 0.3 (kokpit) / 1.5 (belakang); far 120000
```

### 2.5 Penerbangan (mode fly), per langkah dt
```
masukan: f=W-S; sx=C-Z; sy=(R|Spasi)-F; roll=D-A; kx=kanan-kiri; ky=atas-bawah; boost=Shift; X = rem toggle
k8=1-exp(-8dt); stk+=(k-stk)*k8
target w: wx=-0.8*stk.y  wy=-0.8*stk.x  wz=-1.0*roll   (rad/s, ruang wahana)
e=target-w; w+=jepit(e,-1.6dt,1.6dt) tiap sumbu; q=q*rot(w/|w|,|w|dt)
turn=min(1,(|ex|+|ey|+|ez|)/0.4)          (di luar mode: turn*=exp(-8dt) tiap langkah)
thrSet=jepit(thrSet+f*0.5*dt,0,1); rem -> 0
eng+=(thrSet-eng)*(1-exp(-dt/(naik?0.35:0.2)))
boostK+=((boost&&f>0?10:1)-boostK)*(1-exp(-dt/(boost?1.2:0.3)))
lat.x+=(sx-lat.x)*(1-exp(-dt/0.08)); lat.y sama dengan sy; lat.z menuju (f<0&&thrSet<0.01 ? 1:0)
a_lokal=(3*lat.x, 3*lat.y, -25*eng*boostK + 4.5*lat.z); a=q*a_lokal
rem: a -= v/|v| * min(|v|/dt, 75); bila |v|<0.05 rem lepas
v+=a dt; p+=v dt
thr=eng*(boostK>1.5 ? 0.55+0.45*(boostK-1)/9 : 0.55)+(rem?0.4:0)
rcs=min(1,|lat.x|+|lat.y|+0.8 lat.z+turn+(rem?0.3:0))
batas: r=hypot(p.x,p.y); bila |p.z|<4034 dan r<1110: dorong ke permukaan terdekat dan buang komponen kecepatan ke dalam
       bila -4810<p.z<-4000 dan r<26: r=26
warna nozel=(1.5,1.1,2.4)*thr
```
Lepas sandar: k = sm(0..1 dari t/5); p = berth1 + u*15k; rcs 0,6 sampai t 4,5 s; akhir semua laju nol.
Sandar otomatis: boleh bila jarak < 400 dan |v| < 30. T = jepit(jarak/6, 8, 40); u = t/T;
`p = p0*(2u^3-3u^2+1) + v0*T*(u^3-2u^2+u) + berth1*(3u^2-2u^3)`; `q = slerp(q0, qBerth, u*u*(3-2u))`; thr = 0,3(1-u); rcs 0,4 bila frac(3t) < 0,35.
Data sandar: d = berth1 - p; mendekat = v.d/|d|; geser = sqrt(v^2 - mendekat^2); arah lokal = inv(q)*d.
Penunjuk tengah: ang = atan2(hypot(lx,ly), -lz); jarak titik = min(1, ang/(pi/2)) x jari-jari; lz > 0 berarti di belakang: merah di tepi.
Tongkat: rot = (0,3 stk.y, -0,35 stk.x, -0,25 roll); tuas gas: 0,35 - 0,8 x eng x (0,6 + 0,4 (boostK-1)/9).

Kamera kokpit: kepala H += (jepit_panjang(-0,006*a_lokal, 0,09) - H)*(1-exp(-dt/0,15)); getar vib = 0,0012 eng sqrt(boostK) + 0,0006 turn; tt = 61*detik; posisi = p + q*(mata + H + (vib sin tt, vib sin(1,37tt+2), 0)); rotasi = q * euler YXZ(pitch + 0,6 vib sin 1,7tt, yaw + 0,6 vib sin(1,3tt+1), 0).
Kamera belakang: qc = slerp(qc, q, 1-exp(-dt/0,25)); E = euler YXZ(-0,7 pitch, yaw, 0); posisi = p + qc*(E*(0, 7d/34, d) + 12H), d = 34; rotasi = qc*E*rotX(-0,12). Klik ganda mengembalikan pandangan (luar).

### 2.6 Kapal lain
```
terjadwal: TT=T mod 330. <120 sandar; 120-210 berangkat tau=TT-120; 210-240 tidak terlihat; >=240 tiba tau=330-TT
  p=B2 + u*14*sm(min(1,tau/8)) + (0,0,-max(0,tau-8)^2); semburan tau>8 (berangkat 1, tiba 0.8)
tunda: a=TAU*T/420; p=(900cos a, 900 sin a, -4450+180 sin(a/2)); hidung (-z) searah gerak (-sin a,cos a,0); atas basis = (0,0,1)
papan: [B1 pemain "Orbit {planet} (bebas)"] [B2 "Terjadwal · {bulan 1}"] [CG-3 "Kargo · Enceladus" B3 "BONGKAR MUAT"]
       [TG-1 "Kapal tunda · patroli" "BERTUGAS"] [B4 "Wahana cadangan · parkir" "SIAGA"]
```
Suara (luar 15809-15823, 16111-16119): derau cokelat lowpass 120 + 160 thr Hz gain 0,5 thr; osilator 38 Hz gergaji + 57,3 Hz segitiga (0,6), gain 0,09 thr, detune +600 sen x thr; RCS derau putih highpass 2600 Hz gain 0,045 rcs; kabin 0,012. Penjepit: nada 90 ke 38 Hz 0,25 s, dering 430 / 1127 / 2310 Hz, derau 1400 Hz; lepas = + desis highpass 1800 Hz 1,3 s; sandar = dua hentakan jarak 0,22 s.

### 2.7 Terminal
```
lokal x = s-110, z = za-196; w=120 d=64 h=11
tekuk: a=x/1000; x'=(1000-y) sin a; y'=1000-(1000-y) cos a; normal diputar a di sumbu z. Belah segitiga sampai lebar x <= 4 m
tiang 0.7: x=-60..60 tiap 20 di z=+-32 (kecuali x=0); z=-16,0,16 di x=+-60 (kecuali x=-60,z=0); (-30,0) (0,0) (30,0)
atap 128 x 72 x 0.9 di y 11.45; pintu selatan z=+32 x -6..6; pintu barat x=-60 z -5..5; gerbang B1 (0,-31.7) lebar 4.4 tertutup
konter 6 x 1.1 x 1.2 di x=+-18,+-36 z=14, dinding 2.8 m di z 16.2; papan keberangkatan 10.4 x 3.5 pusat (0,6.6,4.19) menghadap +z
kursi: z=-24,-21,-18,-15,-12; x=-40..40 tiap 2.1, |x|>4 (36 per baris, 180), menghadap -z
papan nama 26 x 3.2 di (0,9.1,32.3); titik teleport s 110, za 218, hadap 180 derajat, pitch 4
```

### 2.8 Kafe, lampu untaian, bendera, layang-layang
```
kafe (benih 5151): OFF=18.6; arteri keliling k=1..25 tanpa 13, za 290..2460 tiap 55, sisi +-1; arteri melingkar m=1..10 bukan cincin, s 40.. tiap 55
  syarat: >=40 m dari simpang, cityDensity>=0.72, r<=0.4, semua n=3+floor(3r) meja bebas (1.5 m); jarak meja 3.2 m; kursi +-0.72 m dari meja
  payung kerucut r 1.15 t 0.45 di 2.35 m; warna baris [.72 .16 .14] [.13 .36 .55] [.86 .62 .16] [.2 .45 .28]; kolider 0.45
untaian: persegi plaza diciutkan 1.5 m; bentang ~10 m; tinggi bohlam 3.15-1.8*u*(1-u); warna (0.12+4.5n, 0.1+3.2n, 0.06+1.5n), n=malam
bendera (x,y 0..1; W,H ukuran; gu=hembusan 0..1; ph=0.37 s+0.11 za):
  arah = atan2(angin_s, angin_za) bila -99
  w=sin(9x - t(4+6gu)+ph)*(0.06+0.22gu)*x*W;  p=puncak + F*(xW) + atas*((y-1)H-0.12(1-gu)x) + Rt*w
umbul: w=sin(3y - t(2.5+3gu)+ph)*(0.04+0.12gu)*(1-y);  p=puncak + Rt*((x-.5)W) + atas*((y-1)H) + F*w
angin (luar): WIND.ang += acak +-0.5*0.03dt; gust jalan acak 0..1 (0.4/s); laju=base*(0.5+gust); base=1.4+2.1*mendung
layang: titik ikat (FIELD.s+140, za-40) merah, (FIELD.s-220, za+90) biru; +22 m searah angin + goyang 2.5 sin(.4T+ph), 2.5 cos(.33T+ph); h=26+3gu+1.5 sin(.7T+ph); skala 1.6; tali dari 1.3 m
```

### 2.9 Pejalan kaki
```
kecepatan v0=1.1+0.5r (pengunjung 1.0+0.4r; pasar 0.6+0.4r); skala dewasa 0.9-1.07, anak 0.55-0.65; fase langkah ph += v/1.45*TAU*dt
putaran klip = frac(ph/TAU*(1.45/langkah)); langkah: pria 1.235 m, wanita 1.443 m
pedAct(h,zona): hari=sm(5.5,8,h)*(1-sm(19,22.5,h)); puncak=exp(-((h-8)/1.2)^2)+exp(-((h-17.5)/1.5)^2)
  kota 0.08+0.62hari+0.3min(1,puncak); taman 0.03+0.97 sm(7,9,h)(1-sm(18,20.5,h)); terminal 0.3+0.7hari
  orang tampil bila thr < pedAct*kepadatanPreset*pilihan*(pejalan luar: 1-0.4*hk)
preset: radius [300,250,180,120,80]; kepadatan [1,1,.85,.6,.3]; batas LOD [30/90, 25/80, 18/60, 12/45, 0/35] m, histeresis 4 m; maks 4000
trotoar (kind z / s), u = posisi sepanjang jalan, c.c = pusat simpang:
  diJalan=|u-c|<12.6; dekat=|u-c|<18
  bukan diJalan: v*=0.88+0.24 sin(0.13T+vm); berhenti acak peluang dt/40 -> 3+9r s (tidak dekat simpang)
  diJalan: v=max(v0,1.5)
  tunggu: d=(c-u)*dir; bila 12.6<d<13.2+v dt dan sigQ>=12 -> u=c-dir*13.1, v=0
  ujung a/b: balik arah, berhenti 2+4r s
  lajur=ax+sg*((dir>0?15.2:13.8)+(lp-.5)*1.4); goyang=(sin(u/lk*TAU+ph)+.5 sin(u/(.41lk)*TAU+2.3ph))*la, lk 7-21 m, la .12-.32
  target=(dekat atau terhalang)?fix:lajur+sg*goyang; lat += jepit(min(1,1.5dt)*(target-lat), +-0.8dt); kena kolider 0.35 -> kembali, tahan 1.5 s
  menoleh saat berhenti: ho menuju +-(0.9..1.4) rad, maks 3 rad/s
  pasangan: s=p.s - sin*mb + cos*ms; za=p.za - cos*mb - sin*ms; mb .2-.6, ms +-(.7-.9)
kurva taman: v sama, berhenti dt/50; lim=max(0,hw-.45); target=jepit(dir*.4+.35 sin(u/lk*TAU+ph2), +-lim); maks 0.6 m/s
  posisi=(ax+dx t + tz*lat, az+dz t - tx*lat)
keliling persegi: u += dir v dt modulo 2(w+d)
memberi jalan: jarak pemain d<4: geser=sisi*min(.8,(4-d)*.45)*(pemain di depan >-1 m?1:.4); laju geser 1.2 m/s; berhenti 1.2 s bila 0<depan<1.3 dan samping<.7
pemain didorong keluar bila jarak < 0.62 m
langkah jauh: orang di luar radius+60 m dilangkahkan 1 dari 10 frame, dt terkumpul maks 3 s; daftar dekat tiap 0.5 s atau pindah 30 m
```
Pengunjung plaza (`stepVisit`): keadaan loop, in, stay, out. Kolam: berdiri r 5,05 m menghadap air, duduk r 4,5 m menghadap luar (peluang 1/3), diam 20 + 70r s, keliling lagi 30 + 90r s, jarak antarorang > 0,9 m busur, jalur lurus tidak boleh < 5,0 m dari pusat. Kelompok: slot r 0,75 m, bicara 180 + 300r s, kumpul maks 240 s, tempat baru >= 8,5 m dari kolam dan >= 3,5 m dari kelompok lain.
Hujan pada orang: payung global uk naik/turun dt/6 (mulai RAIN.k > 0,15, berhenti < 0,1); bukaan orang = jepit((uk - 0,5ud)*4, 0, 1); tanpa payung laju x (1 + 0,3 min(1,(rk-0,15)/0,3)); berteduh bila RAIN.k > 0,45 sampai 150 s setelah < 0,35; hk menuju sm(0,35, 0,6, k) dengan konstanta 20 s.
Payung: tangan H = (0,215, 1,14, 0,35) berdiri, (0,22, 0,68, 0,30) duduk; puncak = H + (-0,13, 0,95, -0,22); kanopi r 0,52, y = -0,24 r^2; tertutup r 0,045, y = -0,6r.

### 2.10 Baseball (lokal u = +s dari home, v = +za)
```
base 27.43 m (home (0,0), 1 (19.4,19.4), 2 (38.8,0), 3 (19.4,-19.4)); gundukan u 18.44
lapangan luar: (22,17) (32,9) (32,-9) (22,-17) (68,-38) (82,0) (68,38)
siap 3 s -> lempar 0.55 s dari (17.94,.3,1.9) ke (-.6,0,.8) busur .3 -> 30% pukul, 70% balik 1.1 s busur 1.5
pukul: sudut +-0.7 rad, jarak dd 40-85 m, lama 2.4+dd/60 s, puncak 10-26 m; penangkap terdekat 6.5 m/s; lempar balik .6+jarak/30 s, busur .08 jarak
posisi bola = lerp + puncak*4k(1-k); pelari 7 m/s; fase langkah 2.6 x jarak
```

### 2.11 Burung
```
siang 6-18.5 dan RAIN.k<0.3; senja 17.8-18.5
kawanan: muncul 150-300 m dari pemain, za 200..7800; n=15..40; laju awal 9; pindah bila >480 m
  tinggi: kota (za 250-2550) 70-100, lain 18-45; tujuan baru 60-250 m dari pemain bila <25 m
  a = 0.08*(pusat-p) + 0.4*(vRata-v) + separasi 6*d/|d|^2 (|d|<2 m) + 3*arahTujuan; a_h = .08*(ch-p_h)+.15*(alt-p_h)
  laju datar 6..12 (hinggap 5), v_h +-3, tinggi min 3; luncur peluang .15/s 1-2.5 s; kepak ph+=15dt, sudut .75 sin ph (luncur .12), pitch -.7 atan2(vh,v), skala 1.8
  hinggap: pohon terdekat (sel 64 m, +-3), tinggi 0.7 x pohon, ambil 0.4*(h), hilang bila <4 m
formasi V: mulai 700-1000 m, 13 m/s, h 150-250, n 7-15; hd+=sin(.07t)*.004dt; ulang bila >1300 m
  anggota k: rank=ceil(k/2), sisi=ganjil?1:-1; belakang=rank*4.5*cos .61, samping=sisi*rank*4.5*sin .61; goyang .6 sin(.5T+k), naik .8 sin(.3T+k)
  kepak .55 sin(5.5T-.5rank+ph); luncur bila sin(.21T)>.6; skala 3.0
merpati (benih 230707): n=8+floor(13r); rad=.3 sqrt n; pola bunga matahari sudut 2.39996
  pemicu 6 m (motor 12, klakson 30); hanya disimulasi <160 m; preset Hemat mati
  jalan .32 m/s, langkah 3.5/s; kepala f=frac: f<.3 ? -.025+.055*sm : .03-.055(f-.3)/.7; matuk sin^2 periode .42 s; pitch -.05-.4 matuk
  pilihan: matuk .42, jalan .28, balik .14, diam .16; terlalu dekat <.32 m menjauh; pemisahan paksa .28 m; pusat bergeser .05 m/s dalam 3 m
  terbang: tunggu 0-.3 s; naik vh 3.2->2.2, dorong 6 m/s2 sampai 7 m/s, .9 s, kepak 8.5 Hz amp 1.05
    lingkar r 10-14, h 5-8, laju sudut 8.5/r; kecepatan target = singgung + 1.2*selisih, maks 11; pegas 2.5/s; kepak 6 Hz amp .85
    mendarat bila >5 s dan pemain > pemicu+8 m: laju min(8,1.1d+.4), tinggi .45d-.05; selesai d<.25 dan h<.1; paksa setelah 5 s
```

### 2.12 Hujan
```
k=sm(0.6,0.85,mendung); RAIN.k+=(k-RAIN.k)*min(1,dt/8)
vlat=2*OMEGA*vt0^2/g=0.98944 m/s ke arah -s (vt0=7)
partikel i, benih a (4 acak): vt=7*(0.85+0.3*a.w); v2=(-vlat,0)+angin(s,za)
  P0=a.xy*70+v2*t;  P=mata+mod(P0-mata+35,70)-35;  h=mod(a.z*45 - vt*t,45)+0.05
  arah=tangen*v2.x + z*v2.y - atas*vt; panjang=0.035*vt; lebar 0.01 m, menghadap kamera
  awan=sm(0.02,0.12,petaAwan(P)); buang bila awan<.01 atau jarak<1.2
  alfa=.3*RAIN.k*awan*sm(1.2,5,jarak)*(1-sm(20,34,jarak datar)); warna=kabut*1.35+(.02,.02,.03)
  jumlah=preset*min(1,1.2*RAIN.k); mati bila terlindung atau kamera luar
basah: bila k>.05: (k-basah)*(1/60+hr/.3) ; lain: -basah*(1/300+hr/.7)*sunK ; sunK=.6+.8 sm(6,9,jam)(1-sm(16,19,jam)); hr=jam stasiun per detik
suara: lokal pegas 3 s ke sm(.02,.12,awan di pemain); gain .05*k*lokal*(terlindung?.25:1) bandpass 2600 (900) Hz + gemuruh .03
```

### 2.13 Air mancur
```
pusat = plaza (parkBlocks[4]=true) terdekat ke (s 14, za 625); jets [dx,dz,v0,nosel]: (0,0,10,.9); 8 x (2.6 sin a, 2.6 cos a, 6, .45), a=k*45 derajat
air di .42 m; Tj=(v0+sqrt(v0^2+2g*(nosel-.42)))/g; t=frac(fase+waktu/Tj)*Tj
tinggi=v0 t-.5 g t^2; geser +s = OMEGA*(v0 t^2 - g t^3/3); vx=OMEGA*(2 v0 t - g t^2); vz=v0-g t
sebar=.012+(v0>8?.25:.14)*u*(.4+.6u), u=t/Tj; ukuran .03-.09 m, memanjang .012*laju; alfa .62; tampil <250 m; 400 tetes per semburan
kembali ke tinggi nosel: geser 4/3*OMEGA*v0^3/g^2 = 1.372 dan 0.296 m
```

## 3. Data peta

Satuan meter dan radian kecuali disebut. Posisi selalu (s, za): s = busur keliling 0..6283,19 searah putaran, za = 0..8000 dari end cap A. Lebar atau setengah lebar "h" kolider ditulis (arah s, arah za). Benda diletakkan dengan `surfaceMatrix(s/R, za, tinggi)` lalu rotasi Y.

| Data | Isi dan arti field |
|---|---|
| `FURN.kinds[nama]` | `mats` Float32 16/instance (matriks dunia kolom-utama), `ps` s, `pz` za, `n`, `range` m, `cols` rgb linear opsional. Nama dari bagian ini: o36shutter, o36fboxA/B, o36gutter, o36pipe, o36elbow, o36garage, o36mailbox, r22carP dan r24carP1..4 (cat), r22carT/W/L dan varian 1..5 (kaca, roda, lampu), busStop, busStopC, busStopG, busStopS, g34para, g34fan, g34slat, g34door, g34slab, g34rod, cafeTable, cafeChair, cafePole, umb0..3, cafeBulb, bulbPole, bulb, bike, bikeRack |
| `TERAS_H` (luar 5260, 5283) | rumah {axis 'z' (muka sejajar s) atau 's', e = koordinat tepi jalan, dir +-1 arah masuk kavling, u pusat sepanjang tepi, set jarak muka dari tepi, w lebar, dd kedalaman, D, kind 'row' / 'house' / 'big', h, tp 'hip' dll.}; `TERAS_G` garasi sama; `TERAS_T` pohon {axis,e,dir,u,v}; konversi (u,v) ke (s,za): axis z = (u, e+dir v), axis s = (e+dir v, u); sudut hadap jalan = atan2(axis s ? -dir : 0, axis z ? -dir : 0) |
| `items` mobil parkir | [s, za, yaw, warna 0..9, sejajarZa bool, jenis 0..5]; hanya ada di dalam blok, hasil akhirnya di FURN.kinds; `TERAS.lots` {s0,s1,z0,z1,slots:[[s,za,yaw,sejajarZa]]}; `STA40.slots` [s,za,yaw,warna,sejajarZa,acak jenis] |
| `BUS.stops` (luar 14469, disaring 17230) | {line 0..2, dir, s, za, u, ln}; jalur za 500 merah #c8312a, 1250 biru #2a5fc4, 1750 hijau #2f9a4a; za halte = jalur - 13,8 x dir; model +z menghadap jalan: rotasi atan2(0, za halte > za jalur ? -1 : 1). Halte yang tertutup kolider dibuang |
| `BUILD.flat` (luar) | [s, za, w, d, h, elev, warna, gaya, ..., kaca]; atap tidak dipakai untuk gaya 6, 9, 11, 14, luas < 60, h < 4 |
| `XING` / `XVIS` | `ms` = [1,2,3,5,6,7,9,10], `closed`, `arm` 0..1 |
| `PORT` | konstanta dermaga dan keadaan terbang: mode idle, board, docked, undock, fly, autodock; `BERTH_P[i]` {p, q} di kerangka DOCK |
| `SHIPS` | cargo, tug, player, ai, park; pemain B1, dua lainnya menurut urutan [ks07, pr11, gx01] tanpa yang dipilih; simpan pilihan kunci `lazarus.ship` (dibagi dengan dua pengalaman lain) |
| Deskriptor wahana (shared/armada.js) | geo, glass, nav {red, green, strobe}, nozzles [x,y,z,r], eye, cockpit {geo, stick, stickAt, throttle, throttleAt, screens [{name kiri/tengah/kanan, c, w, h, rx, ry atau q}], offset, canopy}. KS-07: mata (0, .68, -1.15), nozel (+-1.75, .45, 4.62) r .42, nav merah (-5, .52, 1.3) hijau (5, .52, 1.3) strobo (0, 2.1, 3.9), tongkat (.8, .04, -1.5), gas (-.8, .04, -1.45) |
| `TERM` | {s 110, za 196, w 120, d 64, h 11}, `seats` [x,z] lokal, `gate` {s 110, za 166,5}, `board` |
| `VIBE.cafeSeats` | [s, za, hd]; berpasangan per meja (indeks genap dan ganjil) |
| `F` bendera, atribut `aF` = (s, za, tinggi tepi atas, arah atau -99 ikut angin), `aG` = (lebar, tinggi, desain 0..3, jenis 0 bendera / 1 umbul) | 6 pertama bendera terminal (desain 2,0,2,2,0,2). Umbul: s = k x ART + sisi x 13,5 - sisi x 0,12, tinggi 6,6, desain (k+q) mod 4 |
| Desain bendera (tiap 256 x 128 px) | 0: #1b2f4a, cincin dan palang #e08a2c; 1: #1f6b6b dengan pita diagonal #e3d3a8; 2: #e9e2cf bingkai #7a2a34 cincin #23406b; 3: #d8a93a segitiga #26305c. Di shader sumbu v membuat gambar terbalik atas-bawah, hanya tampak di desain 1 |
| `parkBlocks` (luar) | [s0, za0, s1, za1, plaza bool, jalur silang bool] |
| `PARK_PATHS` | `runs` ruas lurus [s0,s1,za0,za1]; `curves` {pts [s,za,...], hw setengah lebar per titik, cum panjang busur, n, L, closed}; `loops` Map blok ke kurva. Grid ruas: za 2700, 2880, 3060 dan s = (k/2 + 1/4) ART, k 0..51; titik tiap 3 m; benih kurva 60613 |
| `PEDS.list` | {kind z, s, seg, path, visit, mate atau diam; fix, a, b, u, dir, cross [{c,k,m,axis}], v0, ph, pose 0 jalan 1 berdiri 2 duduk, zone 0 kota 1 taman 2 terminal, elev, thr ambang kepadatan 0..1, shirt 0..13, pants 0..7, skin 0..5, scale, model 0..12, vr 2 interaksi / 3 mengobrol, roof, umb, uc, ud, bench} |
| Atribut orang | `aP` = (s, za, arah, fase), `aI` = (baju, celana, kulit dan rambut, pose), `aJ` = (skala, tinggi lantai, karakter x 4 + variasi, bukaan payung) |
| Atribut payung | `bP` = (s, za, arah, bukaan), `bJ` = (skala, tinggi lantai, warna 0..7, turun badan -0,38 bila duduk) |
| Urutan karakter | m_business, m_casual, m_hoodie, m_farmer, m_worker, m_beach, m_astro, w_suit, w_woman_a, w_woman_b, w_worker, w_adventurer, w_punk; bobot `MW` baris 18982 per jenis distrik mega, astro, taman, tani, term, lain |
| Palet | baju c8413b 2f5f9e e8e4d8 3d7a4a d9a43a 6b4a8a 1f2328 e07a4f 4a90a8 b8b2a6 8a2d4a f2f0ea 556b2f d86f9b; celana 1f2a44 2b2b2e 5a4a3a 6d737a 2e4a6b 8c7a5c 3a3f2e 15171a; kulit f1c9a5 e0ac85 c68863 9c6644 6e452c f6d8bd; rambut 2a1d15 4a3020 1a1a1a 8a6a3a c9a15a 6a6a6a; payung 1c1c1f 1e2c4f b0262a e3b52b d6dfe4 2c4a34 dan 6, 7 bergaris putih |
| `BIRDS.groups` | plaza kota (pusat; plaza air mancur za - 10), (s 124, za 229), (s 84, za 229), dekat lapangan (FIELD.s - 60, FIELD.za - 70); atribut `aB` = (s, za, h, arah), `aC` = (kepak rad, pitch, skala atau ayun kaki, 0 gelap / 1 merpati), `aD` = (sayap terbuka, kepala maju, matuk, warna 0 abu / 1 putih / 2 cokelat + rona) |
| Model merpati | panjang 0,37 m, bentang 0,66 m, titik asal di tanah antara kaki, maju +z |
| `FOUNT` | s, za, block, plaque {s, za + 6,4}; titik teleport za + 12; kolider kotak 4,6 m |
| `FIELD` | awal {520, 2990} lalu DITIMPA di baris 4596: s = BALLPARK.s0 + 40, za = BALLPARK.z0 + 125 (sel permukiman za 1500 atau 1750). Jangan memakai angka awal |

Hal yang perlu diputuskan saat port (temuan dari kode):
- Tabung sandar kapal kargo salah tempat di source: `cylZ(...,-32).rotateX(90).translate(0,4.2,-30.5)` menaruhnya di y sekitar 36, melayang sekitar 30 m di atas badan. Taruh di y 4,2. Modul awak r 4,2 m juga menembus tabung berth (ujung 82,5 m, poros kapal 84,2 m) sekitar 2,5 m.
- Komentar 17505-17507 (shuttle 24 m "Kestrel") sudah usang; yang berlaku tiga wahana armada. Garis pemandu ke berth dan NAV.guide tidak lagi terlihat. Komentar 17519 (tongkat dari mouse) juga usang: hidung digerakkan panah, mouse hanya melihat.
- Tidak ada tabrakan dengan cincin dermaga, kapal lain, atau tunda; tidak ada gravitasi planet saat terbang.
- Selisih kecepatan stasiun dan dermaga: dermaga diam, jadi perpindahan hub ke kapsul di source tidak menyamakan putaran (kapsul berada di kerangka stasiun, tiba di dermaga diam lewat potongan kamera).
- Saran GTX 1060: orang LOD0 3.000 segitiga dan radius 30 m cukup; animasi lewat tekstur (VAT) di MultiMesh; bayangan hanya LOD0 dan LOD1 seperti source; semua lampu kafe, untaian, layar, suar cukup emisif.

## 4. Cakupan baca

- Dibaca penuh, baris demi baris, dengan Read berurutan: 16965 sampai 20266 (12 potongan 262-280 baris, tanpa celah).
- Dibaca sebagai konteks, sebagian kolom terpotong di 420 karakter: 16935-16966 (awal blok ornamen rumah) dan 20266-20420 (kolom air, percik, awal riak air mancur). Lanjutan riak dan bunyi air mancur bukan bagian saya dan tidak saya rinci.
- Dibaca cepat, hanya potongan untuk mengambil angka: CONFIG 1331-1368, kamera luar 2660-2690, trotoar 2749-2756, helper 4183-4198, kota dan distrik 4339-4500, BALLPARK 4590-4597, pasar 5430-5470, FOUNT 6921-6940, interaksi 8575-8604, lift 8270-8310, awan 9864-9968, VEG_COMMON 10935-11016, angin 13009-13030, lampu dan mobil 13237-13345, halte 14436-14475, suara 15809-16135, urutan frame 26165-26202, shared/armada.js, metadata orang.data.js, palet orang_data.js.
- Tidak dijalankan di peramban: jumlah instance akhir (mobil parkir, kafe, orang, bendera) belum diukur karena bergantung pada kolider dan kepadatan saat muat. Angka itu bisa diambil dari `window.__station` atau dari generator ulang dengan benih yang sama.
- Dihitung ulang dengan skrip: posisi berth, 766 m dan lama kapsul (27,3 s dan 5,5 s), geser Coriolis, kemiringan hujan, 180 kursi, sagitta 1,8 m.
