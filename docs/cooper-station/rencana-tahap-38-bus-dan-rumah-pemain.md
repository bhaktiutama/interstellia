# Rencana tahap 38: naik bus di semua halte dan rumah pemain

Disusun 13 Desember 2026 atas permintaan Bhakti. Belum ada perubahan kode. Syarat yang berlaku: meningkatkan yang sudah ada tanpa menurunkan performa secara drastis, bentuk modern yang jelas (bukan kotak polos atau lonjong yang aneh), dan tidak mengubah hal di luar permintaan.

## Ringkasan

- **Bus**: 24 bus di 3 jalur lingkar (merah za 500, biru za 1.250, hijau za 1.750) dan 72 halte sudah berjalan, tetapi bus hanya bodi luar tanpa kabin. Tahap 38 menambah bus detail dengan kabin (hanya untuk bus yang ditunggu atau dinaiki), layar kedatangan di halte, naik dan turun di semua 72 halte, berjalan, duduk dan berdiri bebas di dalam, penumpang lain, kamera dan tombol yang sama dengan trem, Skyway dan Lingkar.
- **Rumah pemain**: usulan satu unit khusus yang dibangun sungguhan (luar dan dalam), seperti rumah Cooper yang sudah bisa dimasuki, bukan membuka gedung kota acak. Interior hanya digambar saat pemain dekat atau di dalam. Isi: ruang tamu, dapur, kamar tidur, kamar mandi, balkon. Interaksi: duduk, tiduran dan tidur, nonton TV, masak, kulkas, lampu, tirai, semuanya disimpan di simpanan yang sudah ada.
- **Biaya**: saat tidak naik bus dan jauh dari rumah, tambahan hampir 0. Saat naik bus sekitar 0,1-0,2 ms GPU. Di dalam rumah sekitar 0,2-0,4 ms GPU (perkiraan, belum diukur). Tidak ada program shader baru saat tombol atau saat masuk.

## Keputusan Bhakti (13 Desember 2026)

| No | Pilihan | Keputusan |
| --- | --- | --- |
| 1 | Jenis rumah | Keduanya: apartemen (unit lantai atas) dan rumah tapak modern dengan garasi. Dari dalam ruangan kota asli tetap terlihat lewat jendela |
| 2 | Lokasi | Keduanya: apartemen di New York dekat halte bus merah dan trem, rumah tapak di distrik yang lebih tenang |
| 3 | Bus | Pakai sopir. Jalur, bus, dan jadwal yang sudah ada dipakai apa adanya, hanya dibuat bisa dinaiki (kabin dan sopir) |
| 4 | Halte | Bentuk lama, ditambah layar saja |
| 5 | Shift di bus | Tanpa percepatan, kecepatan normal |
| 6 | Tidur | Layar gelap 5 detik, lalu jam stasiun lompat ke pagi |
| 7 | TV kamera luar | Dibuat |

Akibat ke rencana: 38b membuat bus detail berbentuk sama dengan bus lama (12 m, cat jalur di bawah, atas putih, papan tujuan) dengan kabin dan sopir di kursi kanan depan (lalu lintas di lajur kiri, pintu di sisi kiri). Kursi panorama depan tidak dibuat. 38h-38m membuat dua rumah: apartemen dan rumah tapak bergarasi, memakai modul perabot yang sama.

## Kondisi sekarang (audit dari kode, 13 Desember 2026)

| Aspek | Yang sudah ada | Catatan |
| --- | --- | --- |
| Bus | `BUS` (3 jalur, `perDir` 4, lajur 7 m), 24 bus di simulasi lalu lintas `TRAFFIC` (bodi jenis 6 di `CAR_TYPES`, 12 m), berhenti 15-25 s di tiap halte (`stepTraffic`, `B.dwell`) | Komentar kode: "tidak bisa dinaiki". Bodi hanya shader luar, tanpa kursi atau lantai dalam |
| Halte bus | 72 halte (24 per jalur, 12 per arah), tidak ada yang dibuang (`BUS.dropped` 0). Kerangka atap, bangku, kaca, tiang tanda (`busStop`, `busStopC`, `busStopG`), tampil di peta M | Belum punya nama sendiri dan belum ada info kedatangan |
| Kecepatan bus | 10-11,2 m/s (36-40 km/h), satu putaran jalur sekitar 14 menit termasuk berhenti, jarak antar bus searah sekitar 3,5 menit | Hitungan dari `moves` dan `NPD` di kode |
| Berat terasa | `MOTO.gFelt = (OMEGA r + v sin a)^2 / r / g` | Bus searah putaran 11 m/s: sekitar 1,23 g. Berlawanan: sekitar 0,79 g. Ini fisika asli stasiun dan menarik ditampilkan |
| Naik kendaraan | Trem (`state` 'tram'), Skyway dan Lingkar (`state` 'rail', `R37`, `walkOk`, kursi `r37SeatMeshes`, kamera V, penumpang 37j) | Pola naik, jalan di kabin, kursi dan penumpang dipakai ulang |
| Gedung kota | 541 gedung apartemen (gaya 2) dan 11.700 rumah (gaya 3), digambar satu shader instanced; jendela memakai ruangan maya (interior mapping) | Tidak ada ruang dalam sungguhan, jadi tidak bisa dimasuki langsung |
| Interior sungguhan | Rumah Cooper (tahap 8): lantai bawah bisa dimasuki, dinding plester, lantai papan, jendela kaca, rak buku | Bukti bahwa interior asli dengan cahaya stasiun sudah jalan |
| Simpanan | `SAVE` (`cooperStation.save`, tahap 35 "lanjut") | Dipakai untuk status rumah |
| Lampu kabin | `CABIN_LIGHT.uCabin` (lampu kabin malam trem) | Pola untuk lampu rumah |

## Bagian A: bus bisa dinaiki di semua halte

### Pengalaman pemain

1. Pemain berjalan ke halte mana saja (72 halte). Di tiang halte ada layar kedatangan (lapisan HTML, seperti layar sentuh stasiun 37): jalur, arah, nama halte berikutnya, dan perkiraan bus datang ("Bus merah ke New York, 2 menit").
2. Bus datang dan berhenti. Pintu depan dan tengah terbuka dengan suara desis. Tekan **E** di dekat pintu untuk naik. Selama pemain sedang berjalan ke pintu, bus menahan pintu paling lama 20 s tambahan, jadi tidak ditinggal.
3. Di dalam bus pemain bebas berjalan di lorong, berdiri memegang tiang, atau duduk dengan **E** di kursi kosong. Saat duduk mouse tetap bisa menoleh ke mana saja dan kamera tidak menembus sandaran (pelajaran dari perbaikan kursi tahap 37).
4. HUD: jalur, halte berikutnya, waktu tiba, kecepatan, dan berat terasa ("1,23 g, searah putaran stasiun"). Kartu fakta menjelaskan kenapa bus searah putaran terasa lebih berat.
5. Turun: tekan **E** di dekat pintu saat bus berhenti di halte. Pemain berdiri di trotoar halte itu.
6. **V** berganti pandangan: mata pemain, kamera luar di belakang bus, dan kursi depan panorama.

### Bentuk bus (modern, jelas, tidak lonjong)

| Bagian | Desain |
| --- | --- |
| Badan | Bus listrik otomatis 12 m, kotak dengan sudut membulat kecil (jari-jari 0,25 m) seperti kapsul Lingkar yang sudah disetujui, bukan elips |
| Depan | Kaca depan besar setinggi kabin, kursi panorama di depan (tanpa ruang sopir, bila pilihan 3 = otomatis) |
| Jendela | Pita kaca lebar di kedua sisi, pilar tipis, kaca bening dari dalam (pola kaca 3 trem) |
| Pintu | Dua pintu ganda geser di sisi trotoar (depan dan tengah), lampu hijau di bingkai saat terbuka |
| Lantai | Lantai rendah 0,35 m, lantai karet abu dengan garis kuning di pintu |
| Kursi | Kursi menghadap depan berpasangan, kursi menghadap samping dekat pintu tengah, area kursi roda, sekitar 26 kursi |
| Pegangan | Tiang vertikal kuning, pegangan atap, tombol berhenti di tiang |
| Atap dalam | Panel lampu LED memanjang (menyala malam lewat pola `CABIN_LIGHT`), layar rute di atas lorong |
| Luar | Warna jalur (merah, biru, hijau) di pita bawah dan papan tujuan menyala di depan |

Bus detail hanya dibuat untuk satu bus: bus yang sedang ditunggu pemain (begitu jaraknya di bawah 150 m) atau yang sedang dinaiki. Bus lain tetap bodi lama. Bus instanced untuk mobil itu disembunyikan selama bus detail tampil, jadi tidak ada dobel.

### Langkah bus

| Langkah | Topik | Perubahan | Saklar | Perkiraan biaya GPU | Risiko | Effort | Model | Thinking | File / fungsi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 38a | Fondasi | Saklar `T38`, state baru `bus` (semua tempat yang memeriksa 'tram' dan 'rail' ditelusuri: `camAllowed()`, HUD, `availableAction()`, paspor, foto, peta, suara, gamepad, simpanan). Nama halte: distrik + nomor ("Halte Kairo 3") dari `districtAt` | `?t38=0`, `?bus=0` | 0 | Tidak ada | Medium | Sonnet 5.5 | medium | `BUS`, `availableAction()`, `doAction()`, pola state 'rail' |
| 38b | Bus detail | Model bus modern di atas (badan loft bersudut bulat, kaca, pintu bergerak, kabin lengkap). Digabung per bahan, dipasang di pose bus aktif tiap frame; mobil instanced itu disembunyikan lewat penanda per instance | `?bus=0` | 2-3 draw call, 15-25 ribu segitiga, hanya untuk 1 bus dekat | Rendah | Medium | Sonnet 5.5 | medium | helper `r37Loft`, `r37SeatMeshes`, `mergeByMaterial()`, `TRAFFIC`, `CAR_NEAR` sebagai pola sembunyi |
| 38c | Halte | Layar kedatangan HTML di 72 halte (muncul saat pemain dalam 8 m): perkiraan waktu dari posisi dan kecepatan bus berikutnya di lajur itu plus waktu berhenti; E = tunggu bus jalur ini (bus itu jadi bus aktif) | `?bus=0` | 0 (HTML) | Tidak ada | Low | Sonnet 5.5 | low | `BUS.stops`, `ln.busStops`, lapisan HTML layar 37 |
| 38d | Naik, jalan, duduk, turun | Tahan pintu paling lama 20 s tambahan saat pemain menuju pintu. Pose pemain = pose bus (lajur keliling, `groundH`, jembatan) + posisi lokal di kabin. `walkOk` lorong, pintu dan area berdiri; kursi E; turun E di pintu saat berhenti. Kamera V (mata, luar, panorama), bidang dekat kamera seperti kabin mobil 36m. HUD dan berat terasa dari rumus `gFelt` | `?bus=0` | 0 tambahan | **Sedang**: kerangka berputar, kamera menembus dinding, pemain jatuh keluar bus. Dijaga batas kabin dan uji | High | Opus 5.5 | high | `stepTraffic` (dwell), pola `stepRail37`, `walkOk`, `carCamera`, `MOTO.gFelt` |
| 38e | Penumpang lain | Pakai ulang sistem penumpang 37j dengan adapter bus: 0-4 orang menunggu di halte dekat pemain, 6-14 orang di bus aktif, naik dan turun bergiliran saat berhenti, kursi pemain dibebaskan. Tidak ada penumpang di bus lain (tak terlihat dari luar, jadi tidak perlu) | `?penumpang=0` (sudah ada) | 0 draw call baru (pejalan kaki instanced) | Rendah | Medium | Sonnet 5.5 | medium | `R37.people`, `R37.crowdStep`, adapter 37j |
| 38f | Integrasi | Peta M: halte bisa diklik (pindah ke halte), garis rute dan bus bergerak. Cap paspor "Naik bus searah putaran" dan "berlawanan putaran", kartu fakta berat terasa, baris bantuan, `docs/app/tombol.md` (tidak ada tombol baru), entri `I18N.en`, tombol gamepad A = E | - | 0 | Tidak ada | Low | Sonnet 5.5 | low | `MAP_MARKS`, `PASPOR_LIST`, `I18N`, `PADKIT` |
| 38g | Uji bus | `tools/uji_bus38.py`: naik di halte tiap jalur dan arah, sampai halte berikutnya, turun, berat terasa searah sekitar 1,23 g dan berlawanan sekitar 0,79 g, tidak keluar kabin, 0 program baru saat naik dan tombol V, tanpa error | - | - | - | Medium | Sonnet 5.5 | medium | pola `tools/uji_rel37.py`, `ukur_muat.py` |

Yang **tidak** diubah: jumlah bus, kecepatan, posisi 72 halte, jadwal berhenti (kecuali tahan pintu saat pemain naik), lalu lintas lain, bentuk halte (kecuali pilihan 4).

## Bagian B: rumah pemain

### Tiga strategi yang mungkin

| Strategi | Cara kerja | Kelebihan | Kekurangan | Risiko |
| --- | --- | --- | --- | --- |
| 1. Buka gedung kota mana saja | Gedung instanced yang dipilih disembunyikan saat pemain masuk, interior templat dipasang di dalam kotaknya | Bisa pilih dari ribuan rumah | Ukuran, pintu, dan jendela tiap gedung beda; dari luar jendela tetap ruangan maya; peta bayangan gedung asli menutup interior. Banyak kasus khusus | **Tinggi**, menyentuh `LIGHT_GLSL` dan `shUnroll`, mudah muncul bug gelap seperti kaca lift dulu |
| 2. Satu rumah khusus dibangun sungguhan (usulan) | Satu kavling dipesan dengan `reserveSite` (pola menara ikon), gedung dimodel lengkap luar dan dalam seperti rumah Cooper. Interior hanya digambar saat dekat | Bentuk dan perabot bisa detail dan rapi, cahaya jendela dan bayangan alami, paling aman | Hanya satu lokasi (bisa ditambah kavling lain nanti) | Rendah-sedang |
| 3. Interior terpisah (pintu = pindah ruang) | Masuk pintu = pindah ke ruang dalam yang terpisah dari kota | Paling ringan | Jendela tidak memperlihatkan kota asli, terasa seperti game lama, tidak believable | Rendah, tetapi bertentangan dengan permintaan realisme |

**Usulan: strategi 2**, dibuat modular (modul ruang tamu, dapur, kamar, kamar mandi, balkon) supaya nanti bisa dipakai di 1-2 kavling lain sebagai pilihan "pindah rumah" tanpa menulis ulang.

### Usulan rumah (menunggu pilihan 1 dan 2)

| Item | Usulan |
| --- | --- |
| Jenis | Apartemen modern 8 lantai, unit pemain di lantai 7 (sekitar 18 m di atas tanah), satu unit per lantai di sisi depan |
| Lokasi | Distrik New York, dekat halte bus jalur merah (za 500) dan halte trem New York (za 625), dekat titik mulai pemain |
| Pemandangan | Balkon menghadap kota: dinding silinder naik melengkung ke atas, Skyway terlihat di langit, matahari garis |
| Akses | Pintu lobi kaca (E), lobi kecil dengan kotak surat dan tanaman, lift kaca 10 s ke lantai 7 (pola lift kaca 37), lorong pendek ke pintu unit (E) |
| Luas unit | Sekitar 14 x 9 m (126 m2): ruang tamu dan makan terbuka, dapur dengan pulau, 1 kamar tidur, 1 kamar mandi, balkon 14 x 2 m |
| Gaya | Modern hangat: lantai kayu, dinding putih, aksen kayu dan batu, jendela lantai ke langit-langit, lampu tersembunyi di plafon |

Lengkung lantai di unit 14 m hanya sekitar 2,5 cm (14^2 / (8 x 1.000)), jadi ruangan dibuat datar tanpa terlihat aneh.

### Perabot dan interaksi

| Ruang | Perabot | Interaksi (E di dekatnya) |
| --- | --- | --- |
| Ruang tamu | Sofa L, kursi santai, meja kopi, karpet, TV 65 inci di dinding, rak buku, tanaman, lampu lantai | Duduk (mouse bebas menoleh), tiduran di sofa, TV nyala dan ganti saluran (1-3 atau E lagi), lampu |
| TV | Saluran 1 "Kabar Stasiun": jam, cuaca dari `WEATHER`, hitung mundur gerhana, jadwal trem dan bus. Saluran 2 "Kamera luar": Saturnus dan bintang dari `farScene`, layar kecil 256 x 144 tiap 4 frame, hanya saat TV menyala dan terlihat. Saluran 3: musik dari `shared/music.js` dengan visual | Suara TV mengecil saat menjauh |
| Dapur | Pulau dapur dengan kursi bar, kompor induksi, oven, kulkas dua pintu, wastafel, rak gantung, ketel | Masak: pilih resep (nasi goreng, mi rebus, roti panggang, teh), panci di kompor, uap partikel, suara desis dari synth, sekitar 20-40 s, hasil piring di meja. Buka kulkas (pintu bergerak, lampu dalam). Tuang air: kartu fakta "air yang jatuh 30 cm bergeser sekitar 5 mm karena Coriolis" |
| Ruang makan | Meja makan 4 kursi, lampu gantung | Duduk, makan hasil masakan |
| Kamar tidur | Ranjang queen, nakas, lampu baca, lemari, meja kerja kecil, cermin | Tiduran (kamera menatap plafon, bisa menoleh), tidur: layar meredup lalu waktu lompat ke pagi (pilihan 6) |
| Kamar mandi | Wastafel, cermin, toilet, shower kaca | Lampu, air wastafel (suara) |
| Balkon | Pagar kaca, dua kursi, meja kecil, tanaman | Duduk sambil melihat kota melengkung, bola B bisa dilempar dari balkon (fisika lama) |
| Umum | Tirai otomatis, lampu tiap ruang, pintu geser | Buka atau tutup tirai, nyala atau mati lampu |

Status lampu, tirai, saluran TV, dan makanan di meja disimpan di `SAVE` yang sudah ada. Peta M mendapat penanda "Rumah" yang bisa diklik untuk pindah ke pintu lobi.

### Cara kerja teknis rumah

| Hal | Cara |
| --- | --- |
| Kavling | `reserveSite('rumah', ...)` seperti menara ikon New York: generator kota tidak menaruh gedung di kavling itu. Hanya kavling ini yang berubah |
| Luar gedung | Mesh sungguhan (kaca, panel, balkon), selalu tampil seperti rumah Cooper, 2-3 draw call. Jendela unit lain memakai tekstur ruangan maya sederhana |
| Dalam | Dibuat sekali saat muat (geometri ringan) tetapi hanya digambar bila pemain dalam 40 m dan di sisi gedung yang benar; lobi, lorong, dan unit dipisah supaya hanya bagian yang dekat yang tampil |
| Bahan | Bahan baru dikompilasi saat muat (aturan P1, `warmShaders`), bayangan halus perabot dibakar sekali (`aoColor`, pola 36f), jadi tidak ada program baru saat masuk |
| Cahaya | Matahari garis masuk lewat jendela memakai model cahaya yang ada, bayangan dari gedung itu sendiri, lampu rumah lewat uniform baru seperti `CABIN_LIGHT`. Kaca memakai pola kaca 3 (tembus pandang dari dalam) |
| Gerak | Pemain tetap state 'ground' di lantai unit (ketinggian lantai seperti dek pandang menara `player.deck`), tabrakan dengan dinding dan perabot lewat kotak tabrakan yang ada |
| Lift | Pola lift kaca 37 (10 s, lantai lobi ke lantai 7) |

### Langkah rumah

| Langkah | Topik | Perubahan | Saklar | Perkiraan biaya GPU | Risiko | Effort | Model | Thinking | File / fungsi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 38h | Kavling dan gedung | Pesan kavling, gedung apartemen 8 lantai modern (luar), pintu lobi, lobi, lift, lorong. Tabrakan dan pintu | `?rumah=0` | 2-3 draw call selalu, sekitar 0,05 ms | Rendah | Medium | Sonnet 5.5 | medium | `reserveSite()`, `building()`, pola `COOPER_HOUSE`, lift 37 |
| 38i | Isi unit | Lima modul ruang, perabot di tabel di atas, bahan kayu, kain, keramik, batu; digabung per bahan; tampil hanya dekat | `?rumah=0` | 6-10 draw call, 40-80 ribu segitiga, hanya saat di dalam atau dalam 40 m | Rendah | Medium | Sonnet 5.5 | medium | `mergeByMaterial()`, `aoColor`, `warmShaders` |
| 38j | Cahaya dalam | Sinar matahari lewat jendela, bayangan gedung sendiri, lampu rumah malam, kaca tembus, tanpa NaN M1 | `?rumah=0` | Termasuk di 38i | **Sedang**: ruangan bisa terlalu gelap atau bocor cahaya karena resolusi peta bayangan, seperti masalah kaca lift dulu | High | Opus 5.5 | high | `LIGHT_GLSL`, `patchLit`, `CABIN_LIGHT`, `shUnroll` |
| 38k | Interaksi | Duduk, tiduran, tidur, TV 3 saluran, masak, kulkas, lampu, tirai, pintu | `?rumah=0` | TV kamera luar sekitar 0,05 ms saat menyala | Rendah | Medium | Sonnet 5.5 | medium | `availableAction()`, `doAction()`, `shiftHour()`, `farScene`, synth suara |
| 38l | Simpan dan peta | Status rumah di `SAVE`, penanda Rumah di peta M, cap paspor "Pulang ke rumah", bantuan, `I18N.en` | - | 0 | Tidak ada | Low | Sonnet 5.5 | low | `SAVE`, `MAP_MARKS`, `PASPOR_LIST` |
| 38m | Uji rumah | `tools/uji_rumah38.py`: masuk lobi, lift, unit, semua interaksi, tidur, simpan dan muat, 0 program baru saat masuk dan saat tombol, tanpa error. `ukur_muat.py --cek` | - | - | - | Medium | Sonnet 5.5 | medium | pola `uji_rel37.py` |

Urutan: 38a sampai 38g (bus bisa dipakai penuh), lalu 38h sampai 38m. Satu commit per langkah, uji sandbox sesudah tiap langkah, laporan singkat tiap langkah selesai. Rencana disusun Opus 5.5 karena 38d dan 38j berlabel High.

## Aturan biaya

- Angka biaya GPU adalah **perkiraan** dari jenis kerja, belum diukur. Sandbox SwiftShader tidak bisa mengukur waktu GPU; uji FPS tetap di GTX 1060 dan M1 oleh Bhakti.
- Patokan GTX 1060 (`docs/app/hasil-uji-gtx1060.md`): kota Ultra 46-49 FPS. Batas tambahan tahap 38 saat tidak naik bus dan jauh dari rumah: sekitar 0,1 ms. Saat naik bus: 0,3 ms. Di dalam rumah: 0,5 ms, karena perabot jalan dan pejalan kaki di luar bisa dikurangi selama itu.
- Tidak boleh ada program shader baru saat tombol, naik bus, atau masuk rumah (P1).
- Aturan NaN M1 berlaku untuk kaca bus, kaca rumah, dan lampu rumah.
- Teks UI baru lewat `t('...')` dengan entri `I18N.en`.

## Pilihan untuk Bhakti (dengan usulan)

1. **Jenis rumah**: apartemen lantai atas, rumah tapak modern 2 lantai dengan halaman dan garasi (mobil 36m bisa diparkir di garasi), atau keduanya bertahap. Usulan: **apartemen lantai 7**, karena pemandangan kota melengkung dari balkon adalah hal yang hanya ada di silinder O'Neill.
2. **Lokasi**: New York dekat halte bus merah dan trem (usulan), atau distrik perumahan yang lebih tenang.
3. **Bus**: otomatis tanpa sopir dengan kursi panorama depan (usulan, cocok dengan masa depan dan bisa melihat ke depan seperti kereta 37), atau dengan sopir.
4. **Halte**: bentuk lama ditambah layar kedatangan (usulan, karena tidak diminta diubah), atau diperbarui modern seperti stasiun 37 (+1 draw call, sekitar 0,02 ms).
5. **Shift saat naik bus**: mempercepat seluruh lalu lintas 3x supaya cepat sampai (usulan), atau tidak ada percepatan.
6. **Tidur**: waktu stasiun lompat ke pagi berikutnya (usulan), atau hanya layar gelap 10 detik tanpa mengubah jam.
7. **TV saluran kamera luar**: dikerjakan (usulan, sekitar 0,05 ms hanya saat menyala) atau hanya saluran Kabar Stasiun dan musik.

## Ide yang ditunda

| Ide | Alasan ditunda |
| --- | --- |
| Membuka gedung kota mana saja | Risiko tinggi pada cahaya dan bayangan (strategi 1). Lebih aman setelah modul rumah 38 terbukti |
| Pindah rumah ke kavling lain | Bisa memakai modul yang sama sesudah 38m, cukup tambah 1-2 kavling |
| Memajang foto F di bingkai dinding | Butuh penyimpanan gambar (IndexedDB). Kecil, bisa menyusul |
| Penumpang di semua bus | Tidak terlihat dari luar karena kaca bus jauh tidak digambar detail, jadi hanya menambah beban |

## Hasil pelaksanaan (13 Desember 2026)

Semua langkah 38a sampai 38m dikerjakan di cabang `claude/project-thread-0i6c84`, satu commit per langkah. Uji: `tools/uji_bus38.py` dan `tools/uji_rumah38.py` (sandbox SwiftShader, simulasi dilangkahkan manual), `tools/uji_bahasa.py`, `tools/ukur_muat.py cooper-station --cek`. FPS di GTX 1060 dan M1 belum diukur.

### Yang berbeda dari rencana

| Rencana | Yang dikerjakan | Alasan |
| --- | --- | --- |
| Kavling lewat `reserveSite` | Dua kavling di taman / plaza kota yang sudah ada (`HOME38.lots`), dipilih tanpa angka acak; pohon taman di dalam kavling tidak ditanam, urutan angka acak kota tetap | Gedung kota lain tidak bergeser sama sekali |
| Lift kaca 10 s | Lift di ruang luncur tertutup, 8 s antara lobi dan lantai 7 | Tanpa kaca lift, tidak ada lagi pemandangan yang tertutup bayangan silinder seperti di lift kaca dulu |
| TV ganti saluran dengan 1-3 atau E | Hanya E (E lagi = saluran berikutnya, lalu mati) | Tombol 1-3 sudah dipakai untuk pindah lokasi |
| Suara TV mengecil saat menjauh | Saluran radio mati sendiri saat pemain keluar dari rumah; saluran lain tanpa suara | Belum dikerjakan |
| Tiduran di sofa | Berbaring hanya di ranjang; sofa untuk duduk dan menonton TV | Belum dikerjakan |
| Uap partikel saat masak, pintu kulkas bergerak dan lampu dalamnya | Panci bergoyang dan suara desis; kulkas memberi kartu fakta Coriolis tanpa animasi pintu | Belum dikerjakan |
| Tuang air dan suara wastafel di kamar mandi, bola B dari balkon dengan aturan khusus | Tidak ada aksi khusus di kamar mandi; bola B tetap memakai fisika lama | Belum dikerjakan |
| Simpan saluran TV | Yang disimpan: posisi di dalam rumah, lampu, tirai, makanan di meja. TV selalu mati saat dilanjutkan | Saluran radio mengganti musik global, jadi lebih aman mulai dalam keadaan mati |

### Perubahan di luar permintaan (dicatat jujur)

| Perubahan | Alasan |
| --- | --- |
| Titik naik dan turun bus di trotoar depan halte, baris bantuan bus, 2 cap paspor bus | Bagian dari rencana 38f yang disetujui, dicatat agar jelas |
| Kelompok orang mengobrol dan merpati di plaza apartemen dipindah ke pelataran depan | Sebelumnya berdiri di dalam gedung baru |
| Pohon taman di dalam dua kavling tidak ditanam | Kavling dipakai rumah |
| Kavling rumah tapak diberi cat jalan masuk, jalan setapak, dan teras; 2 bangku taman dan 1 tempat sampah tetap di halaman depan | Bangku dan tempat sampah milik taman lama, dibiarkan |
| Collider dunia baru (dinding rumah, meja teras) dan 2 entri `houseList` (peta, cahaya ambient dibakar) | Rumah perlu tabrakan dan tampil di peta |
| Di dalam rumah: dorongan pejalan kaki dan minggir dimatikan, hujan tidak membasahi, simpan otomatis lama dilewati sampai 38l | Pemain di dalam gedung |
| Lampu lobi dan lift apartemen selalu menyala, tidak ikut saklar unit | Ruang umum gedung |
| Tidur juga menambah jam pertumbuhan tanaman (`clock.totalH`) | Jam stasiun lompat, jadi ladang ikut tumbuh |
| Saluran radio TV mengganti musik global ke lagu tema, lalu dikembalikan saat TV pindah saluran atau pemain pergi | Radio memakai pemutar musik yang ada |
| Penjaga ketinggian saat masuk lewat pintu lobi | Mencegah masuk lobi dari lantai atas |
| Info tombol Lanjutkan menulis "Di rumah" bila tersimpan di dalam rumah | Bagian dari 38l |
| Perbaikan skrip perakit blok (ekspor ganda) | Alat kerja, bukan fitur |

## Tahap 39: masukan 14 Desember 2026

Masukan pemilik: lantai apartemen hitam berkedip, bayangan silinder masih terlihat di dalam lift, tambah detail dan realisme dalam dan luar, YouTube di TV, kerjakan yang belum dilakukan.

| Langkah | Isi | Hasil |
| --- | --- | --- |
| 39a lantai dan lift | Lantai teraso lobi sejajar alas batu (y 0,15, 153 m2) dan puncak inti lift sejajar pelat atap (z-fighting) dipisah. Bahan dalam rumah diberi `userData.room`: pantulan memakai cahaya ruangan (bukan langit / daratan silinder `farEnv`), hanya peta bayangan matahari jauh (tanpa peta dekat yang berbintik), normal cahaya tanpa tonjolan `matDetail` (dinding baja yang hampir sejajar sinar tidak lagi berganti terang gelap per piksel) | Dinding baja lift dan lantai kayu tidak lagi memantulkan daratan silinder |
| 39b kulkas dan masak | Kulkas berongga dengan rak, isi, lampu dalam, pintu berengsel yang terbuka 4 s saat E; uap partikel di atas panci saat masak | Selesai |
| 39c kamar mandi | Keran (8 s, suara, partikel air, fakta Coriolis 3 mm), siram toilet (4 s, pusaran oleh bentuk kloset, bukan Coriolis), pancuran nyala / mati | Selesai di kedua rumah |
| 39d TV | Saluran 4 YouTube: iframe youtube-nocookie di atas kanvas, dipetakan ke 4 sudut layar TV; panel tempel link (disimpan); disembunyikan saat di belakang layar, terhalang dinding, atau beda lantai; volume memudar dengan jarak (0,06 di 11,5 m) dan turun 70 % di balik dinding; radio ikut memudar. Rebahan di sofa | Selesai; dari file:// YouTube bisa menolak memutar, lewat server lokal berjalan |
| 39e detail | Dalam: lukisan abstrak, AC split, plint, lampu sorot plafon, handuk, keset, tisu toilet, perlengkapan wastafel, ketel / talenan / wadah sendok, selimut di sofa, remote, vas bunga. Luar apartemen: nomor gedung dan lampu kanopi, pot tanaman di pintu lobi dan di 6 balkon, 3 unit AC luar di atap. Luar rumah tapak: nomor rumah, lampu dinding pintu dan garasi, kotak surat, pagar tanaman depan, talang air, 10 panel surya di atap, 2 lampu taman | Satu subgrup per rumah (`H.det`), digabung per bahan (23 dan 24 mesh), satu proksi bayangan |

### Perubahan di luar permintaan (tahap 39, dicatat jujur)

| Perubahan | Alasan |
| --- | --- |
| Baris cahaya di `patchLit` disusun ulang (`litL`) untuk semua bahan berlampu | Dibutuhkan pantulan ruangan; hasil bahan selain ruangan sama |
| Lantai lobi naik 5 mm, puncak inti lift turun 2 cm, wastafel dapur naik 4 mm | Menghilangkan z-fighting |
| Kulkas dibangun ulang (dulu kotak tertutup) | Pintu bergerak butuh badan berongga |
| Suara radio TV memudar dengan jarak | Bagian dari permintaan suara TV, berlaku juga untuk radio |
| Kolider baru: pot lobi, pot balkon lantai 7, kotak surat dan pagar tanaman rumah tapak | Benda baru tidak boleh ditembus |
| Lampu kanopi, lampu dinding dan lampu taman memakai bahan lampu lift (selalu menyala, juga siang) | Tidak ikut saklar lampu dalam rumah |

## Tahap 40: masukan 14 Desember 2026 (kedua)

Masukan pemilik: YouTube error tidak bisa diputar, lift menembus lantai tiap naik, Skytrain berhenti terlalu lama di stasiun tengah, antargerbong Skytrain tidak ada pintu (berjalan menembus dinding), jalan ke stasiun Skytrain hanya setapak berumput, dan pertanyaan apakah rumah dan apartemen bisa menyatu dengan gedung kota.

| Langkah | Isi | Hasil |
| --- | --- | --- |
| 40a YouTube | Error 153 = embed tanpa Referer (halaman dibuka dari file://). TV kini memutar lewat halaman pembungkus `shared/yt.html` (embed youtube-nocookie dengan origin sah, meneruskan perintah volume / putar dari halaman induk, hanya id 11 karakter dan perintah tertentu). Dari http / https memakai salinan di repo; dari file:// memakai salinan di `https://interstellia.netlify.app/shared/yt.html` (berlaku setelah cabang ini masuk main dan situs diperbarui). Panel link menulis catatannya saat dibuka dari berkas lokal | Selesai |
| 40b lift | Pelat lantai 1-6 dan plafon lobi diberi lubang di ruang luncur lift (x -9,9..-7,35, z 2,45..5,35); dulu kabin menembus pelat tiap lantai | Selesai |
| 40c Skytrain | Berhenti di stasiun tengah 8 detik (`dwellMid`, dulu 30); dinding ujung dalam gerbong berbukaan 1,0 x 2,0 m di lorong dengan kusen, lorong sambung berlantai dan berdinding karet di dalam bellow, dan pintu kaca geser (`L.gwDoor`, satu per sambungan) yang terbuka sendiri saat pemain berdiri dalam 2,3 m | Selesai |
| 40d stasiun Skytrain | Pelataran beton di kaki lift dan sepanjang aula (menelan jalan setapak), lahan parkir aspal 2 x 19 petak dengan garis, penahan roda, kerb, tonggak, lampu jalan, rambu P, rak sepeda, sekitar 60% petak terisi mobil (`PARKED`), jalan masuk aspal 6 m ke jalan silang terdekat (jembatan Skyway / jalan cincin) dengan lampu dan garis tengah. `STA40`, saklar `?parkir=0` | Selesai |
| 40e rumah menyatu | Pemilik memilih A (kulit luar disamakan dengan gedung sekitar, isi dalam dan posisi tetap). Apartemen: dinding lantai lain jadi plester terang `#d1cabc` dengan jendela berlubang per 3 m (tekstur `T.win`, dulu kaca gelap menerus), inti tangga dan lift beton pracetak terang (`T.stone`, dulu batu abu-abu gelap), kusen dan pagar luar abu-abu muda (`HM.frameO`), dua pot tanaman di pintu lobi dihapus. Rumah tapak: dinding krem `#ece2cd`, atap limas genteng 20 derajat di atas pelat atap (`HM.roof`, tekstur `T.roofT`, `H.roofY`), lis atap terang, panel surya pindah menempel di sisi belakang atap | Selesai |

### Perubahan di luar permintaan (tahap 40, dicatat jujur)

| Perubahan | Alasan |
| --- | --- |
| Pohon promenade di pelataran, lahan parkir, dan jalan masuk stasiun Ekspres tidak ditanam (sekitar 2-3 pohon per stasiun plus sepanjang jalan masuk) | Tempatnya dipakai jalan keras dan parkir |
| Mobil parkir bertambah sekitar 70 (di lahan parkir stasiun) | Bagian dari "ada parkiran" |
| Kolider baru: tiang lampu, rambu P, rak sepeda di stasiun | Benda baru tidak boleh ditembus |
| Kusen jendela lantai 7 apartemen, lobi, dan jendela rumah tapak jadi abu-abu muda (juga terlihat dari dalam) | Kusen termasuk kulit luar; satu bahan untuk luar dan dalam |
| Talang dan atap kotak surat rumah tapak ikut terang | Memakai bahan lis atap yang sama |
| Panel surya rumah tapak menempel di atap (dulu miring di rangka atap datar) | Atap datar kini tertutup atap limas |
| Bangku, tempat sampah, dan lampu plaza di depan apartemen tetap | Itu perabot plaza kota, bukan milik apartemen |
| Lantai lain apartemen tidak punya lampu jendela malam seperti gedung kota (sama seperti sebelumnya) | Jendela digambar di tekstur biasa, tanpa program shader baru |

## Tahap 41: masukan Skytrain 14 Desember 2026

Masukan pemilik (3 tangkapan layar): pintu antargerbong membuka tetapi tetap ada tembok hitam; bentuk gerbong tipis, kurang riil, bayangan berkedip (mantul-mantul); dinding gerbong tipis dan tidak menyambung rangka; suara kereta mendengung jelek, tidak seperti kereta masa depan; minta luar dan dalam kereta dibuat seperti kereta sungguhan.

| Langkah | Penyebab | Perbaikan | Hasil |
| --- | --- | --- | --- |
| 41a tembok hitam | Lipatan bellow antargerbong berupa kotak padat selebar 1,5 m yang menutup lorong; muka ujungnya terlihat sebagai tembok hitam di balik pintu yang terbuka | Lipatan kini cincin berongga (dua sisi dan atas), lorong sambung berdinding dan berplafon abu-abu (`TM.gwIn`, dulu karet hitam) dengan lampu garis di plafon | Selesai |
| 41b dinding tipis | Kaca jendela hampir bening (opacity 0,16), sehingga dari luar badan hanya terlihat pelat bawah dan tiang tipis 3,5 cm; celah terbuka 7 cm di ambang jendela (pelapis dalam ke kulit luar) dan di kepala jendela (kaca ke plafon) | Kaca samping dan kaca panorama ujung sedikit gelap (`TM.glz`, kini `viewGlass` opacity 0,2, lihat 41d); ambang jendela dan kepala jendela menutup celah; tiang jendela jadi pilar dinding (lebar 26 cm, warna pelapis dalam) dengan bingkai gelap di balik kaca | Selesai |
| 41b bayangan | Bahan kereta memakai peta bayangan dekat yang ber-noise per piksel; kereta bergerak tidak mendapat penghalusan TAA sehingga noise terlihat berkedip | Bahan dalam kereta memakai cahaya kabin malam dan bayangan peta jauh saja (`userData.room`), bahan luar memakai bayangan peta jauh saja (penanda baru `userData.farSh` di `patchLit`) | Selesai |
| 41c suara | `r37Sound` memakai osilator gigi gergaji 48-240 Hz (dengung) | Tiga lapis tanpa gigi gergaji: desis angin dari derau putih lewat saring lolos rendah yang terbuka dengan kecepatan (bunyi utama), dengung listrik inverter lembut (dua sinus berjarak kwint, naik dengan kecepatan, lebih terdengar saat percepatan), gemuruh rendah 38-58 Hz. Berlaku juga untuk kapsul Lingkar Nol-G | Selesai |

### Perubahan di luar permintaan (tahap 41, dicatat jujur)

| Perubahan | Alasan |
| --- | --- |
| Penanda baru `userData.farSh` di `patchLit` (bayangan peta jauh saja untuk bahan non-ruangan), menambah 3 program shader saat muat (179 ke 182 di uji rumah) | Dibutuhkan untuk bayangan luar kereta yang tidak berkedip; tidak ada program baru saat tombol |
| Kaca samping dan kaca panorama ujung Skytrain sedikit lebih gelap (opacity 0,2, dulu 0,16); kaca atap (skylight) dan pintu kaca antargerbong tetap bening | Bagian dari "seperti kereta sungguhan" dan "tidak tipis" |
| Lampu garis di plafon lorong sambung antargerbong | Lorong sambung kini terbuka dan terang seperti di kereta sungguhan |
| Dalam gerbong Skytrain kini memakai cahaya kabin malam (lampu kabin menyala di malam hari) | Ikut perubahan bahan dalam ke mode ruangan untuk bayangan yang tenang |
| Suara kapsul Lingkar Nol-G ikut berubah | Satu fungsi suara dipakai bersama Skytrain dan kapsul |

### 41d: kaca Skytrain kembali tertutup bayangan silinder (masukan pemilik, 14 Desember 2026)

Masukan: kaca balik lagi tidak bisa melihat keluar karena bayangan silinder; masalah kaca berulang walau sudah pernah dibetulkan. Pemilik: jangan ubah kaca gedung yang sudah benar, ubah hanya kaca kereta.

| Hal | Isi |
| --- | --- |
| Penyebab | Kaca jendela baru tahap 41b (`TM.glz`) dibuat dengan `specMat(..., true)` (glass = 1). Jalur ini memantulkan `farEnv` (daratan seberang silinder) dari dalam dan menaikkan alfa oleh Fresnel. Terukur dari dalam gerbong: alfa 0,983 (98% pekat) dan cahaya pantulan 0,29 siang. Penyebab yang sama pernah terjadi di kaca rumah Cooper (21b) dan kaca trem (29e); tahap 37 sudah memakai kaca dasar tanpa pantulan (`R37M.vglass`), dan 41b keliru kembali ke specMat |
| Perbaikan | `TM.glz = viewGlass(0x2c3a44, 0.2)`: bahan dasar transparan tanpa pantulan. Terukur: alfa 0,20 (luar 80% terlihat), pantulan 0,005 siang dan 0 malam |
| Pencegah | Fungsi `viewGlass()` (penanda `userData.viewGlass`) dan penjaga di `specMat`: bahan viewGlass yang diberi glass bukan 2 ditolak dengan error konsol. Uji baru `tools/uji_kaca_dalam.py`: kaca Skytrain wajib viewGlass, tidak ada mesh transparan glass = 1 di kelompok yang bisa dimasuki pemain (jalur RAIL37, bus 38, rumah 38), dan render kaca dari dalam gerbong (tegak lurus dan miring 80 derajat, siang dan malam) alfa <= 0,4 serta pantulan <= 0,08. Uji ini sudah dicoba dengan kaca lama: gagal (alfa 0,983) |
| Yang tidak diubah | Kaca gedung, stasiun, lift, bus, rumah pemain, trem, mobil: bahan dan nilainya sama persis seperti sebelum tahap 41 (`R37M.vglass` tetap). Uji hanya membaca, tidak mengubah kaca lain |
