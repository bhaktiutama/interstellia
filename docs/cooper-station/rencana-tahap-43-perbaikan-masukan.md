# Tahap 43: rencana perbaikan 9 masukan (Copper Corn Station)

Masukan pemilik 16 Desember 2026 (5 foto), setelah merge PR #6 (tahap 42). Dokumen ini hanya analisa dan rencana: belum ada kode yang diubah.
Cabang kerja: `claude/project-thread-0i6c84` (dari `main` 16887a2). FPS diukur oleh pemilik (GTX 1060 dan M1).

Batasan yang tetap berlaku: kaca gedung yang sudah benar tidak diubah; hanya bagian yang diminta yang disentuh; perubahan yang tidak diminta dilaporkan.

## Ringkasan

| No | Masukan | Penyebab singkat | Usulan | Risiko | FPS |
| --- | --- | --- | --- | --- | --- |
| 43a | Tiang stasiun Skyway melayang dilihat dari lantai atas | Tiang bulat aula dan cincin dasarnya di x = 6,9 m, sedangkan pelat peron berhenti di x = 6,5 m. Kaki tiang menggantung 0,4 m di luar pelat, sekitar 12 m di atas tanah | Balok tepi beton x 6,5 sampai 7,15 m sepanjang peron di bawah garis kaca dan tiang | Rendah | Sekitar 0 (beberapa kotak di daftar instans yang sudah ada) |
| 43b | Semua kursi bisa diduduki | Duduk baru ada di rumah pemain, bus, kereta, trem. Bangku kota, kursi kafe, bangku peron, bangku halte, kursi terminal, tepi air mancur belum | Modul duduk umum (`SIT43`): kumpulan titik duduk, prompt E dalam 1,2 m, pose duduk, mouse bebas, W A S D / E berdiri | Sedang | Sekitar 0 (cari terdekat lewat kisi) |
| 43c | Material kusen apartemen kasar | `HM.frameO` = logam mengkilap abu muda (metal 1, rough 0,35) plus tekstur bump detail, jadi memantulkan peta ladang di sisi seberang silinder dan tampak belang | Aluminium powder coat (metal 0, rough sekitar 0,5, tanpa bump) | Rendah | 0 |
| 43d | Pintu garasi di dalam rumah memantulkan bayangan silinder | `HM.garage` bahan luar (metal 1) dengan pantulan farEnv; tidak ada muka dalam | Muka dalam pintu dengan bahan ruang (pantulan ruang, tanpa farEnv) yang ikut bergerak bersama pintu | Rendah | Sekitar 0 |
| 43e | Berkas cahaya di dinding garasi tertutup | Garasi tidak punya dinding dalam. Yang terlihat adalah sisi dalam dinding luar (bahan luar `HM.render`): kena bayangan matahari dekat dengan peta bayangan kasar dan cahaya bocor lewat dinding tipis 0,25 m | Lapisan dinding dalam garasi (bahan ruang, hanya bayangan jauh) dengan lubang pintu | Rendah | Sekitar 0 |
| 43f | Suara langkah seperti besi | `playStep` 'hard' = derau putih lewat bandpass 900 Hz, Q 0,8, 70 ms (bunyi "tik" logam). Jenis permukaan diambil dari peta tanah, jadi di lantai dalam ruang ikut jenis tanah | Langkah sintetis dua ketukan (tumit lalu jari kaki): dentum rendah + gesek derau rendah, per permukaan; permukaan dari konteks (rumah, peron, bus) | Rendah | 0 (audio) |
| 43g | Laju jalan di stasiun dan kereta beda dengan di tanah | Tanah: lari 5 m/s bawaan, Shift = 1,4 m/s. Stasiun / kereta (`r37Walk`): tetap 1,4 m/s. Bus: tetap 1,3 m/s | Aturan sama di semua: bawaan 5 m/s, Shift = 1,4 m/s, dibatasi denah lantai | Rendah sampai sedang (Shift di kereta kini = waktu 5x) | 0 |
| 43h | Kaca rumah belum memantulkan benda nyata | Kaca rumah (gaya 3, BUILD_FS) memantulkan farEnv saja: peta tanah sisi seberang silinder, tanpa benda dekat. Model "ngarai kota" 21e tidak dipakai di gaya 3 | Pilihan A sampai D (tabel di bawah). Saran: B + A | Sedang (menyentuh BUILD_FS, dibatasi gaya 3 saja) | A sekitar 0; B sedang; C tinggi |
| 43i | Bus berhenti di tengah jalan, sering ditembus mobil | Bus selalu di tengah lajur luar (7,0 m dari as), kerb di 12 m, halte di 13,8 m: jarak sisi bus ke kerb 3,7 m. Tumpang tindih: simulasi tidak menunjukkan tumpang tindih di satu lajur (diukur), dugaan dari mobil yang "bangun" di dalam antrean dan dari mobil pemain | Bus menepi ke kerb (lat 7,0 ke sekitar 10,4 m) 30 m sebelum halte, kembali setelah berangkat; mobil di lajur itu menunggu; pengecekan celah saat mobil dinyalakan | Sedang (kode lalu lintas) | Sekitar 0 |

## 43a. Tiang stasiun Skyway melayang

| Hal | Isi |
| --- | --- |
| Lokasi | Stasiun Ekspres Skyway (tahap 37), sekitar baris 21570-21605 `experiences/cooper-station/index.html` |
| Penyebab | Peron `mkBox(list, M.conc, 4.85, 0.5, 86, 4.075, pf - 0.25, z)` melebar x 1,65 sampai 6,5 m. Tiang aula `mkRod(list, M.steel, 0.14, 0.11, [6.9, pf, zz], [6.9, yr + 0.1, zz], 12)` dan cincin dasar gelap `mkRod(... M.dark, 0.2, 0.2, [6.9, pf, zz], ...)` berdiri di x = 6,9 m, sejajar dinding kaca luar. Dari lantai atas tampak kaki tiang di udara |
| Usulan | Balok tepi beton x 6,5 sampai 7,15 m, tebal sama dengan pelat (0,5 m) plus bibir bawah 0,3 m, sepanjang peron (86 m) di kedua sisi. Tiang dan kaca tidak dipindah. Cek juga balok di bawah peron (lebar 4,85) agar ujungnya bertemu balok tepi |
| Yang ikut tersentuh | Hanya geometri statis stasiun Skyway (daftar `list` yang sama, tanpa bahan baru). Kolider peron tidak berubah (pemain tetap di balik kaca) |
| Effort / Model / Thinking | Low / Sonnet 5.5 / low |

## 43b. Semua kursi bisa diduduki

Sudah bisa diduduki: sofa, kursi, bangku, kasur di rumah pemain (`H.spots`, `homePose`), kursi bus (38d), kursi kereta (37), trem.

| Tempat | Data yang sudah ada | Catatan |
| --- | --- | --- |
| Bangku kota dan taman | `FURN.benchList` (sekitar baris 16516) | Posisi dan arah sudah ada |
| Kursi kafe trotoar | `VIBE.cafeSeats` [s, za, arah] (sekitar 18282) | Sebagian diduduki pejalan kaki: kursi yang dipakai orang dilewati |
| Kursi terminal | `TERM.seats` (sekitar 17888) | |
| Bangku peron Skyway | `r37Bench` (dz 12, 24, 36) | Di dalam keadaan stasiun 37 (bukan `ground`) |
| Bangku halte bus | perabot halte (38c) | Saat duduk di halte, bus tetap bisa dinaiki (E) |
| Tepi air mancur | `VIS.sitR` | Duduk di bibir kolam, menghadap keluar |

| Hal | Isi |
| --- | --- |
| Usulan | Modul `SIT43`: kisi 20 m berisi titik duduk {posisi, arah hadap, tinggi dudukan, sumber}. Prompt "E: duduk" bila pemain berdiri dalam 1,2 m dan tidak ada orang di kursi itu. Saat duduk: mata sekitar 1,15 m di atas lantai, badan menghadap arah kursi, kepala bebas (mouse), W A S D atau E berdiri ke depan kursi. Pemain `player.state` tetap `ground` dengan bendera `SIT43.on` agar fisika, simpan permainan, dan tombol lain tidak berubah |
| Pejalan kaki | Kursi yang ditempati pemain ditandai terpakai, jadi pejalan kaki tidak duduk di sana |
| Teks baru | "E: duduk", "E / W A S D: berdiri" lewat `t()` + `I18N.en` |
| Yang ikut tersentuh | Prompt aksi E (`actionAt`), kamera jalan kaki, pejalan kaki kafe. Rumah, bus, kereta tidak diubah |
| Effort / Model / Thinking | Medium / Sonnet 5.5 / medium |

## 43c. Material kusen apartemen

| Hal | Isi |
| --- | --- |
| Jawaban pertanyaan | Saat ini kusen luar `HM.frameO` = "logam abu-abu muda mengkilap": `mat(0x9a9da1, [0.35, 0.3, 1])`, metal 1, kekasaran 0,35, f0 0,3, dengan tekstur bump detail. Karena logam penuh, warnanya seluruhnya dari pantulan; pantulan yang tersedia adalah peta ladang dan jalan di sisi seberang silinder, jadi tampak belang hijau dan kasar |
| Usulan | Aluminium dicat bubuk (powder coat) abu tua hangat: metal 0, kekasaran 0,45-0,5, f0 0,04, tanpa bump (`noDetail`). Pilihan lain: aluminium anodis satin (metal 0,6, kekasaran 0,4, tanpa bump), sedikit kilap tetapi tidak belang |
| Yang ikut tersentuh | `HM.frameO` dipakai `mullX` / `mullZ`, pagar balkon, kanopi lobi (sekitar baris 23557-23600). Kusen dalam `HM.frame` (bahan ruang) tidak diubah |
| Effort / Model / Thinking | Low / Sonnet 5.5 / low |

## 43d dan 43e. Garasi rumah tapak

| Hal | Isi |
| --- | --- |
| Lokasi | `buildTapak` (sekitar baris 23661) |
| Penyebab pintu (43d) | `HM.garage: mat(0xffffff, [0.4, 0.2, 1], { map: T.garage })`, logam, di daftar luar (`H.gdoor`). Bukan bahan ruang, jadi dari dalam memantulkan farEnv: langit dan tanah silinder |
| Penyebab berkas cahaya (43e) | Dinding garasi hanya dinding luar `wallZ` / `wallX(E, HM.render, ...)`, tanpa lapisan dalam. Bahan luar menerima cahaya matahari dengan peta bayangan dekat (resolusinya kasar untuk ruang kecil) dan dinding hanya 0,25 m, jadi ada garis cahaya bocor dan butir bayangan. Lantai garasi (`HM.terr`) dan plafon (`HM.ceil`) sudah bahan dalam |
| Usulan | (1) Lapisan dinding dalam x 7,12 sampai 12,88 m, z -5,38 sampai 0,38 m, tinggi 0,3 sampai 2,88 m dengan bahan cat ruang (`room`, hanya bayangan jauh, tanpa bump), lubang selebar pintu (x 7,6 sampai 12,4 di z -5,38). (2) Muka dalam pintu garasi: bidang tipis bahan ruang (`garageIn`) sebagai anak `H.gdoor`, jadi ikut naik saat pintu dibuka |
| Yang ikut tersentuh | Hanya rumah tapak pemain (`buildTapak`). Tampak luar rumah dan pintu dari luar tidak berubah |
| Effort / Model / Thinking | Low / Sonnet 5.5 / low |

## 43f. Suara langkah kaki

| Hal | Isi |
| --- | --- |
| Lokasi | `playStep(kind, loud)` (sekitar baris 15753), pemicu di langkah jalan kaki (sekitar baris 15932, hanya `player.state === 'ground'`), `surfaceAt(s, za)` |
| Penyebab | Semburan derau putih pendek. Jenis 'hard' memakai bandpass 900 Hz, Q 0,8, 70 ms, terdengar seperti ketukan logam. Lantai dalam (apartemen lantai 7, stasiun, rumah) mengambil jenis dari peta tanah di bawahnya |
| Usulan A (saran) | Sintesis dua ketukan: tumit (dentum sinus 70-110 Hz turun cepat, 60 ms) lalu jari kaki 50-80 ms kemudian (gesek derau lowpass 1-2 kHz, 80-120 ms). Warna per permukaan: rumput (gesek lembut, tanpa dentum), beton (dentum tumpul), tanah (gesek kasar), kayu (dentum sedikit bergema), ubin (ketuk pendek tidak bernada). Variasi acak kecil per langkah. Permukaan dari konteks: rumah (`HOME38.cur`: kayu / ubin / teras), peron dan stasiun (beton), bus (lantai karet) |
| Usulan B | Sampel CC0 (rekaman langkah asli): lebih nyata, tetapi menambah aset sekitar 100-300 KB dan wajib dicatat di `assets/KREDIT.md` dan tab Tentang |
| Tambahan | Langkah juga berbunyi saat berjalan di stasiun / kereta (37) dan di lorong bus (38) |
| Yang ikut tersentuh | Audio langkah saja. Suara lain tidak berubah |
| Effort / Model / Thinking | Low / Sonnet 5.5 / medium |

## 43g. Laju jalan disamakan

| Tempat | Sekarang | Usulan |
| --- | --- | --- |
| Tanah (`stepGround`) | Bawaan lari `CONFIG.run` 5 m/s, Shift = `CONFIG.walk` 1,4 m/s | Tetap |
| Stasiun dan kereta (`r37Walk`, sekitar baris 22019) | Tetap 1,4 m/s; Shift di kereta = waktu 5x | Bawaan 5 m/s, Shift = 1,4 m/s |
| Bus (sekitar baris 23195) | Tetap 1,3 m/s | Bawaan 5 m/s, Shift = 1,4 m/s |

| Hal | Isi |
| --- | --- |
| Bentrok | Di kereta Shift kini dipakai untuk waktu 5x. Usulan: saat W A S D ditekan, Shift = jalan pelan; saat diam, Shift = waktu 5x seperti sekarang |
| Batas | Di lorong sempit (kereta, bus) lari 5 m/s tetap dibatasi denah lantai dan dinding, jadi tidak menembus |
| Effort / Model / Thinking | Low / Sonnet 5.5 / low |

## 43h. Pantulan kaca rumah

| Hal | Isi |
| --- | --- |
| Lokasi | Foto 4 = rumah kota (gaya 3 di `BUILD_FS`): jendela parallax 34b, interior 14c / 34g, tirai 36k |
| Penyebab | Pantulan kaca = farEnv: tampak tanah sisi seberang silinder (petak ladang, jalan, awan). Ini benar untuk arah pandang jauh, tetapi tidak berisi benda dekat (rumah seberang jalan, pohon, mobil). Model ngarai kota 21e (pantulan sintetis gedung seberang) hanya dipakai di gaya 0, 1, 2, 8, 11 |

| Pilihan | Cara | Yang tampak | Biaya FPS | Catatan |
| --- | --- | --- | --- | --- |
| A | Perluas model ngarai 21e ke gaya 3: pita rumah seberang dan pohon sintetis | Bentuk rumah dan pohon umum, bukan benda sebenarnya | Sekitar 0 | Paling murah; ikut semua preset |
| B | SSR (`ssrRefl` yang sudah ada, salinan frame lalu setengah resolusi) untuk kaca gaya 3 dalam 40 m, preset Ultra / Tinggi | Benda nyata yang terlihat di layar (rumah seberang, mobil, orang), terutama saat melihat miring | Sedang: ray march per piksel kaca rumah dekat (diperkirakan 0,3-1 ms di GTX 1060, belum diukur) | Benda di belakang kamera atau di luar layar jatuh ke A / farEnv |
| C | Probe kubus dinamis di kamera: satu muka 128 x 128 per frame, hanya lapis dekat, aktif bila kaca rumah dalam 40-50 m | Benda nyata termasuk di belakang kamera, sedikit terlambat dan paralaks tidak tepat | Tinggi: tambah satu render scene beresolusi rendah per frame (diperkirakan 1-3 ms GTX 1060, M1 bisa lebih) | Sebaiknya hanya Ultra |
| D | Probe statis per kawasan dipanggang saat muat | Rumah dan pohon nyata, tanpa mobil / orang | Memori dan jeda muat | Tidak ikut siang / malam dengan baik |
| (tidak dipilih) | Pantulan bidang (planar) | Tepat | Satu render per bidang kaca | Tidak mungkin untuk ribuan jendela |

| Hal | Isi |
| --- | --- |
| Saran | B + A: A memberi isi di semua preset tanpa biaya, B menambah benda nyata di dekat pemain pada preset atas. C sebagai pilihan Ultra bila B belum cukup |
| Batas | Perubahan hanya di cabang gaya 3 (`vStyle` 3) di BUILD_FS. Kaca gedung lain dan kaca kereta tidak diubah |
| Effort / Model / Thinking | High / Opus 5.5 / high (shader, NaN M1: jaga arah sinar nol dan `sqrt` di luar rentang) |

## 43i. Bus menepi ke halte dan tidak ditembus mobil

| Hal | Isi |
| --- | --- |
| Lokasi | `BUS` (baris 8581, `lat: 7.0`), lajur bus (sekitar 14181-14193), halte (sekitar 14374-14408: `SH = 13.8`), IDM `stepTraffic` (sekitar 14715-14758), pose bus detail `b38Pose` (sekitar 22815) |
| Penyebab berhenti di tengah | Bus berjalan di lajur luar `1/za/7.0/arah` dan `b38Pose` memakai `za = ln.line - ln.lat * ln.dir`, jadi selalu di tengah lajur. Jalan arteri 24 m (kerb 12 m dari as), halte 13,8 m: sisi bus berhenti 3,7 m dari kerb |
| Pengukuran tumpang tindih | Probe di browser uji: semua lajur, pasangan mobil berurutan yang jaraknya kurang dari panjang keduanya. Hasil pukul 15:00 selama 40 detik dengan 5-6 bus sedang berhenti di halte: 0 pasangan tumpang tindih. Jadi antrean di belakang bus sudah benar di simulasi |
| Dugaan penyebab tembus | (1) Mobil yang "dinyalakan" saat jumlah lalu lintas berubah (`lalinSwitch`, pagi dan sore, juga saat setelan lalu lintas diubah) muncul di posisi lamanya dengan v = 0 tanpa cek celah, bisa tepat di dalam bus yang sedang mengantre. (2) Mobil yang dikemudikan pemain (36) tidak dilihat lalu lintas, jadi bisa saling tembus dengan bus. (3) Penahan pintu bus (`B.dwell = 2` saat pemain dekat pintu) membuat bus mengerem -9 m/s2 mendadak |
| Usulan 1: menepi | Saat jarak ke halte kurang dari 30 m, offset lateral bus bergeser halus dari 7,0 ke sekitar 10,4 m (sisi bus 0,35 m dari kerb), kembali ke 7,0 m dalam 25 m setelah berangkat. Offset disimpan per bus (`B.lat`) dan dipakai `b38Pose`, `b38World`, pintu, naik turun penumpang, dan kotak bus di shader lalu lintas (atribut instans kecil) agar semuanya cocok |
| Usulan 2: tidak tembus | Mobil hanya dinyalakan bila celah ke mobil depan dan belakang di lajurnya cukup (kalau tidak, ditunda). Bus yang menepi tetap dihitung sebagai mobil depan sampai benar-benar di luar lajur, jadi mobil di belakangnya menunggu (tidak menyalip karena simulasi tidak punya pindah lajur). Mobil pemain: dicek terpisah (lihat pertanyaan) |
| Uji | Probe tumpang tindih diulang di beberapa jam (06:00, 15:00, 18:00, 22:00) dan saat setelan lalu lintas diubah; harus 0 pasangan |
| Yang ikut tersentuh | Simulasi lalu lintas (urutan mobil tetap), bus 38 (pose, pintu, penumpang), peta halte. Mobil biasa tidak berubah kecuali aturan nyala |
| Effort / Model / Thinking | Medium / Opus 5.5 / high (urutan simulasi dan pose bus harus tetap konsisten) |

## Urutan kerja yang diusulkan

| Urutan | Langkah | Alasan |
| --- | --- | --- |
| 1 | 43a, 43c, 43d, 43e | Kecil, lokal, cepat dicek dengan foto |
| 2 | 43g, 43f | Kontrol dan audio, tanpa shader |
| 3 | 43b | Modul baru, menyentuh prompt E |
| 4 | 43i | Lalu lintas, perlu probe ulang |
| 5 | 43h | Shader BUILD_FS, terakhir dan dibatasi gaya 3, menunggu pilihan pemilik |

Setiap langkah: cek sintaks, `tools/ukur_muat.py cooper-station --cek` (0 program baru di frame pertama dan saat tombol), foto sebelum dan sesudah untuk bagian visual.

## Pertanyaan untuk pemilik

| No | Pertanyaan |
| --- | --- |
| 1 | 43h: pilih A, B, C, D, atau gabungan (saran B + A)? |
| 2 | 43g: di kereta Shift sekarang = waktu 5x. Boleh diubah jadi "Shift saat berjalan = jalan pelan, Shift saat diam = waktu 5x"? Lari 5 m/s di lorong kereta dan bus juga tidak masalah? |
| 3 | 43b: kursi mana saja (bangku kota dan taman, kafe, peron, halte, terminal, tepi air mancur), atau semua? |
| 4 | 43c: kusen powder coat doff (saran) atau anodis satin? Warna abu tua, hitam, atau tetap abu muda? |
| 5 | 43f: langkah sintetis (tanpa aset, saran) atau sampel rekaman CC0? |
| 6 | 43i: saat melihat bus ditembus mobil, Bhakti sedang jalan kaki atau mengemudi mobil? Kira-kira jam berapa di stasiun? |
