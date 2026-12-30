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
