# Inventaris fitur versi web untuk game Godot

Per 22 Desember 2026. Daftar ini dibuat dari source ketiga experience, bukan dari peta kode, supaya tidak ada fitur yang hilang saat dipindah ke Godot.

## Ringkasan

- 1.018 baris fitur tercatat: 547 untuk sekarang, 411 untuk nanti, 60 tidak dibawa (alat pengembang web atau diganti fitur bawaan Godot).
- Acuan: tata letak, ukuran, nama, dan fitur sama dengan versi web. Yang ditingkatkan adalah model 3D lewat Blender, bahan, dan cahaya.
- Status "di game" diperbarui tiap tahap di tabel paling bawah.

## Rincian per bagian

| Berkas | Isi | Sekarang | Nanti | Tidak |
| --- | --- | --- | --- | --- |
| `inventaris/copper1.md` | Konfigurasi, cahaya stasiun, planet, awal shader tanah | 66 | 27 | 3 |
| `inventaris/copper2.md` | Air, end cap, lambung, lift, tata kota, ladang, bangunan, fasad | 76 | 40 | 5 |
| `inventaris/copper3.md` | Rumah Cooper, baseball, trem, fisika pemain, motor, awan, siklus hari | 57 | 21 | 0 |
| `inventaris/copper4.md` | Tinggi tanah, rumput, gandum, jagung, pohon, lampu lalu lintas | 64 | 6 | 2 |
| `inventaris/copper5.md` | Lalu lintas, lampu jalan, efek layar, audio, perabot kota | 49 | 13 | 18 |
| `inventaris/copper6.md` | Spaceport, shuttle, terminal, kafe, pejalan kaki, burung, hujan | 80 | 15 | 3 |
| `inventaris/copper7.md` | Air mancur, mesin ladang, mobil, Ekspres Skyway, Lingkar Nol-G, bus | 40 | 36 | 3 |
| `inventaris/copper8.md` | Rumah pemain, interaksi, tur, kamera, peta, simpan | 60 | 22 | 7 |
| `inventaris/gargantua.md` | Lubang hitam, misi GX-01, kokpit, kamera rangefinder | 34 | 143 | 8 |
| `inventaris/millar.md` | Planet air, gelombang, misi radar, orbit, menu utama | 21 | 88 | 11 |

Tiap berkas berisi tabel fitur, rumus yang bisa disalin, data peta, dan cakupan baca.

## Yang hanya dibaca cepat atau tidak dibaca

| Bagian | Cakupan |
| --- | --- |
| `cooper-station/index.html` | Semua baris dibaca berurutan; kamus terjemahan 484-1243 dibaca cepat. Pola isi toko, sebagian interior jendela, dan pola lambung diringkas, tidak disalin penuh |
| `gargantua/index.html` | Semua baris; kamus 1055-1354 dibaca cepat |
| `millar/index.html`, `index.html` | Semua baris; kamus dan teks English dibaca cepat |
| `shared/` | Semua modul .js; `buildV3` di kestrel.js dan jalur WebGL mentah di vr.js dibaca cepat |
| `detail.html` ketiga experience, `prototipe.html`, `ui.css` | Tidak dibaca (halaman penjelasan, bukan dunia 3D) |

Rumus belum diuji di Godot kecuali yang disebut di tabel status.

## Status di game (24 Des 2026, tahap 7)

| Bagian stasiun | Status |
| --- | --- |
| Ukuran silinder, tata letak, tinggi tanah, ladang, jalan | Sama; tinggi tanah di 24 titik uji berselisih paling besar 0,0089 m |
| Bangunan (22.288), pohon (21.910), perabot kota (252.915) | Posisi dan jumlah sama. 21 jenis pohon dibuat ulang dengan daun satu per satu. Gedung, rumah, garasi, gudang, tangki, masjid, gereja, balai, pasar, lapak, dan lumbung memakai bentuk dari Blender di ukuran web. Halte, kafe, taman bermain, dan dua rumah pemain masih sederhana |
| Rumah Cooper (luar dan dalam), lumbung, silo, truk, plakat | Ditingkatkan (aset Blender rinci); bisa masuk rumah |
| Rumput, jalan tanah, aspal, beton | Ditingkatkan |
| Jagung ladang | Ditingkatkan, model rinci dalam jarak 16 m |
| Skyway, tutup ujung, Saturnus | Ada di tempat yang sama; bahan sederhana. Bintang lebih sedikit dan lampu tepi tutup ujung belum ada |
| Gravitasi putaran saat jalan dan lompat | Ada |
| Siang dan malam, jendela menyala | Ada; warna dan terang belum sama persis, lampu sorot dinding belum |
| Pesawat KS-07S | Ditingkatkan (model Blender v2); belum bisa diterbangkan |
| Bertani, terminal, titik berangkat ekspedisi | Baru, tidak ada di web dalam bentuk ini. Petak dan kotak kendali di tepi ladang jagung asli; parkir KS-07S sementara |
| Gandum, kedelai, dan sorgum 3D; awan; burung | Belum |
| Air mancur New York | Sama letak, ukuran, dan rumus semburan; kolam baru dari Blender |
| Motor pribadi (C) | Sama: rumus gerak, gigi, miring, suspensi, kamera pengendara, berat terasa, tabrakan, berhenti di air. Modelnya baru dari Blender, bukan model pihak ketiga versi web; suara disintesis |
| Mobil parkir yang bisa dikemudikan (E) | Sama: enam jenis, rumus gerak, gigi, tabrakan tiga titik, berhenti di air, kamera kabin dan kamera belakang (V), spion hidup, ditinggal di tempat baru. Modelnya baru dari Blender; suara disintesis. Hujan di kaca depan belum, karena hujan belum ada di Godot |
| Pejalan kaki, mobil berjalan, trem, kereta | Belum |
| Isi toko dan interior, lift, hub, interaksi rumah | Belum |
| Lambung luar stasiun | Belum |
| Gargantua dan Millar | Belum |

## Perbandingan dengan cabang main, 25 Desember 2026

Inventaris di atas dibuat dari `6d07fc1`. Cabang main sekarang ada di `7b13806` (tahap 44g sampai 45h). Yang berubah hanya `experiences/cooper-station/index.html` (762 baris) dan dokumennya; `gargantua/`, `millar/`, dan `shared/` tidak berubah. Seluruh selisih kode dibaca, bukan hanya catatan komitnya.

| Tahap web | Perubahan | Terlihat pemain | Di Godot |
| --- | --- | --- | --- |
| 39d, 40a, 42d | Saluran 4 di TV rumah dan apartemen memutar YouTube dari link yang ditempel. Sudah ada di web sebelum `6d07fc1`, tetapi dulu ditandai "khusus web" di inventaris | ya | dibuat, lihat `docs/app/tv-youtube.md` |
| 44g, 44i, 44j | Kaca gedung yang dilihat berhadapan memantulkan keadaan nyata di depannya (cermin datar), sampai 60 m, tanpa kedip, bergantian halus antar muka gedung | ya | dibuat |
| 44h | Jagung di bawah dan di sekitar mobil yang dikemudikan rebah dan condong menjauh (0,6 m dan 1,6 m) | ya | dibuat |
| 44k | Dinding dan rangka gedung mengilap tidak lagi memantulkan pola daratan seberang (kekasaran pantulan paling kecil 0,6); kaca tetap | ya | dibuat |
| 45a, F6 | Alat ukur `?ukur=1`: FPS rata-rata, frame lambat, waktu per bagian, laporan yang bisa diunduh | alat | dibuat sebagai alat ukur di dalam game |
| 45e, 45h | Bayangan benda diam disimpan dan disalin tiap frame | tidak | tidak dipindah, Godot menyimpan bayangan lampu diam sendiri |
| F1 sampai F5, 45b, 45c, 45d | Benda di luar pandangan tidak digambar, cermin digunting ke bagian yang dibaca | tidak | tidak dipindah, Godot sudah memilahnya; cermin di Godot memakai cara gunting yang setara |
| X1, X3, 45f, 45g | Pass kedalaman gedung, komposit, urutan daun, hitungan orang | tidak | tidak dipindah, khusus untuk mesin web |
