# FPS: cara terbaik yang dipakai gim besar, dan mana yang dipakai di sini

Permintaan Bhakti 30 Desember 2026: selalu naikkan FPS, cari cara terbaik di luar sana. Patokan: GTX 1060 6 GB, mutu Sedang.

Sumber utama: [Optimizing 3D performance](https://docs.godotengine.org/en/stable/tutorials/performance/optimizing_3d_performance.html), [Occlusion culling](https://docs.godotengine.org/en/stable/tutorials/3d/occlusion_culling.html), dan [Using MultiMeshInstance](https://docs.godotengine.org/en/stable/tutorials/performance/using_multimesh.html) dari dokumentasi Godot.

## Sudah dipakai sebelum putaran ini

| Cara | Di mana |
|---|---|
| Banyak benda sama digambar sekali jalan (MultiMesh) | gedung, rumah, pohon, lampu, orang, mobil, perabot jalan |
| Tingkat rinci menurut jarak (LOD), jarak dipendekkan menurut mutu | `kota_dekat.gd`, `rumah_dekat.gd`, `perabot_kota.gd`, `pohon_nyata.gd`, `orang.gd` |
| Benda jauh jadi gambar datar atau dilukis di dinding (impostor) | pohon jauh, isi toko jauh, jendela jauh |
| Resolusi yang menyesuaikan diri (dynamic resolution) dengan penajam FSR 1 | `setelan.gd`, `pantau` |
| Mutu yang memilih diri sendiri menurut kartu grafis dan FPS | `setelan.gd` |
| Tekstur dimampatkan di memori kartu grafis (BC7) dengan mipmap | semua `.import` |
| Kerja berat di utas lain | lalu lintas dan orang, tumbuhan, bangunan dekat |
| Shader dipanaskan sebelum main (pipeline precompilation) | layar muat |

## Ditambahkan di putaran ini

| Cara | Di mana | Hasil |
|---|---|---|
| Benda di belakang gedung tidak digambar (occlusion culling) | `penutup.gd`: kotak sederhana tiap gedung, dimuat per 200 m. Mati di headset dan saat kamera di dalam gedung | lihat Beban |
| Benda yang tersebar di seluruh stasiun dipecah per sektor | `sektor.gd`: tiang lampu (15.074), papan, pohon jauh, suar puncak | lihat Beban |
| Bohlam lampu lapak lebih kasar | `lampu_lapak.gd` | tak terlihat bedanya |

## Dicoba atau ditimbang, lalu ditolak

| Cara | Alasan |
|---|---|
| Variable Rate Shading | GTX 1060 tidak punya perangkat kerasnya |
| FSR 2, TAA | lebih mahal dari FSR 1 ditambah SMAA di kartu ini, dan daun yang bergerak jadi kabur |
| SDFGI, SSIL, SSR di Sedang | masing-masing beberapa milidetik di kartu sekelas ini; pantulan dan cahaya pantul sudah dihitung per bahan |
| Memecah tiang lampu jadi 26 x 32 sektor | segitiga turun sedikit lagi, tetapi panggilan gambar naik 15 persen; dipakai 13 x 16 |
| Menurunkan jarak pandang atau jumlah orang | mengurangi yang sudah ada |

## Beban

Diukur dengan penggambar perangkat lunak di mesin tanpa kartu grafis (`foto_peta.tscn --gpu-profile`, 1278 x 794, Sedang, siang), median 8 bingkai terakhir dari 14. Angkanya untuk membandingkan dua versi, bukan FPS. Versi baru sudah termasuk toko 3D yang jauh lebih banyak.

| Tempat | Waktu gambar | Segitiga per bingkai |
|---|---|---|
| New York | -6% | 3,65 juta menjadi 3,05 juta |
| New York melihat ke atas | -2% | 4,30 juta menjadi 3,85 juta |
| Jalan rumah dan toko (32:866) | -2% | 2,09 juta menjadi 1,53 juta |
| Alun-alun (24:900) | -7% | 2,56 juta menjadi 2,17 juta |
| Depan deretan toko (229:600) | -12 sampai -27% (dua kali ukur) | 5,04 juta menjadi 4,02 juta |
| Hutan | -14% | 4,43 juta menjadi 4,06 juta |

Yang terlihat dari ukuran:
- Sekitar 60 persen waktu gambar habis untuk mewarnai piksel, 15 persen untuk kedalaman, 10 sampai 20 persen untuk bayangan. Tidak ada satu kelompok benda yang mendominasi: menyembunyikan orang, perabot, toko, atau mobil masing-masing hanya mengubah beberapa persen.
- Prosesor ringan: semua skrip bersama sekitar 2 ms per bingkai (`tests/ukur_cpu.tscn`), termasuk saat bergerak 90 km/jam.
- Beberapa bingkai pertama sesudah pindah tempat dua kali lebih berat karena Godot masih memakai shader umum sambil menyiapkan yang khusus. Ukur sesudah gambar tenang.

Yang belum diketahui: FPS di GTX 1060 sungguhan. Tombol F4 di dalam gim menampilkannya.

## Putaran 2 Januari 2027

Sumber: [Reducing stutter from shader (pipeline) compilations](https://docs.godotengine.org/en/stable/tutorials/performance/pipeline_compilations.html), [Optimizing 3D performance](https://docs.godotengine.org/en/stable/tutorials/performance/optimizing_3d_performance.html), catatan rilis Godot 4.8 beta 1, "Overdraw in Overdrive" (Self Shadow), dan artikel Cinevva tentang daun dan rumput.

Temuan: Godot memakai shader umum yang 2,7 kali lebih berat untuk setiap bahan yang versi khususnya belum selesai disusun, dan menyusunnya satu per satu di satu utas. Di gim ini itu terjadi sepanjang bermain, di setiap tempat baru, dan terulang sesudah setiap pembaruan gim dan setiap pergantian mutu. Mutu otomatis lalu melihat FPS jatuh, menurunkan mutu, dan dengan begitu memulai penyusunan lagi.

| Cara | Di mana | Sebelum | Sesudah |
|---|---|---|---|
| Semua bahan disiapkan di layar muat, sekali sesudah tiap pembaruan gim atau penggerak kartu grafis | `panas_shader.gd`, `mulai.gd` | 140 lebih bahan disusun sambil bermain | 0, kecuali 1 di Skyway |
| Ganti mutu atau membuka Setelan tidak menyusun ulang bahan | `setelan.gd` `saringan`, `cermin_kaca.gd` | sekitar 177 bahan per pergantian | 0 |
| Mutu otomatis menunggu sampai bahan siap sebelum menilai FPS | `setelan.gd` `pantau` | menilai saat bahan belum siap | menunggu |
| Tiga utas, bukan satu, untuk menyusun bahan | `project.godot` `low_priority_thread_ratio` | 1 | 3 (di 4 inti) |
| Tingkat rinci otomatis untuk jaring yang disusun lewat kode (mobil, perabot jalan, burung, lumbung, monumen, trem) | `jaring_lod.gd`, 2.440 benda | New York 1,96 juta segitiga terlihat dan 1,28 juta di bayangan | 0,80 juta dan 0,36 juta |

Yang berubah di gambar: di Sedang tepi bayangan matahari memakai saringan yang sama dengan Rendah (sedikit lebih sederhana), supaya pergantian mutu tidak menyusun ulang bahan. Tingkat rinci otomatis berganti saat bedanya di bawah satu piksel.
Harga: muat awal sekitar 2 detik lebih lama di mesin uji, ditambah sekali persiapan bahan sesudah tiap pembaruan gim.

Ditimbang dan tidak dipakai: penggambar di utas terpisah (`thread_model`, belum stabil sampai 4.8 dan gim ini tidak tertahan prosesor), shader tanpa cahaya (hanya 15 persen dari bagian pewarnaan, dan merusak gambar), memendekkan jarak pandang (sekitar 5 persen).

Alat ukur: `tests/ukur_pipa.tscn` (bahan yang disusun sambil bermain), `foto_peta.tscn --boros` (segitiga yang lebih rapat dari piksel), `--lod 1,2,4`, `--banding` (bahan tiruan berpasangan). FPS di GTX 1060 sungguhan tetap belum diketahui; F4 di dalam gim menampilkannya.
