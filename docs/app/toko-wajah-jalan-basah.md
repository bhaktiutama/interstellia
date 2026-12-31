# Isi toko, wajah orang, dan jalan basah

Tiga bagian yang di laporan sebelumnya disebut masih lemah. Peta, letak toko, nama toko, dan warga tetap milik versi web; yang berubah hanya mutu gambarnya.

## Isi toko

Dulu isi toko adalah satu gambar berkedalaman di balik kaca. Dari depan cukup, dari samping rak dan meja tertarik memanjang. Sekarang toko yang dekat berisi benda sungguhan.

- 11 jenis (kafe dan rumah makan, roti, bahan pangan, buku, apotek, perkakas, busana, bunga, cukur, cuci, layanan) dibuat di `game/blender/scripts/kota/toko_nyata.py`. Jenis tiap toko tetap mengikuti kata di papan namanya.
- Tiap jenis punya ruangan 4,2 x 6 m, perabot, barang, dan etalase di sisi kaca lebar. Kemasan, sampul buku, poster, dan menu dilukis sendiri di `toko_lembar.py`; tidak ada merek.
- Cahaya lampu toko dan cahaya siang dari kaca dihitung Cycles sekali saja lalu disimpan di tiap titik, jadi game tidak menambah satu lampu pun. Toko yang tutup malam tetap gelap seperti di versi web.
- `scripts/toko_isi.gd` memasang isi toko di sekitar pemain: sampai 44 m di Ultra, 36 m di Tinggi, 26 m di Sedang, 18 m di Rendah, tidak dipakai di Hemat. Di luar jarak itu dipakai gambar berkedalaman yang dirender dari ruangan yang sama, jadi pergantiannya tidak mencolok.
- Kaca tetap memantulkan jalan (`kaca_toko.gdshader`): pantulannya ditambahkan di atas isi toko yang terlihat menembus kaca.
- Toko sudut yang ruangannya akan bertabrakan dengan toko di muka sebelah tetap memakai gambar berkedalaman.

Membuat ulang: `python toko_lembar.py`, `python toko_nyata.py game/godot/assets/kota`, lalu `python toko_nyata.py ruang game/godot/assets/kota/T_Ruang.webp`.

## Wajah orang

- Tiap warga punya lembar kepala sendiri 1024 piksel (`game/blender/scripts/orang/muka.py`): pori, kerut menurut umur, bibir, alis, janggut, dan garis rambut dilukis helai demi helai, bola mata dengan iris, dan bulu mata. Arah iris disetel ke tengah celah kelopak tiap tokoh oleh `arah_mata.py` (dijalankan setelah `kemas.py`).
- Bentuk hidung, mata, mulut, dan rahang berbeda di tiap orang; raut diam dibuat santai.
- Kulit meneruskan cahaya sedikit dan punya dua kilap (`orang.gdshader`); rambut berkilap memanjang mengikuti helainya (`rambut.gdshader`).
- Bahan dasar tubuh dan targetnya CC0.

## Jalan basah

- Bercak hijau dan ungu di aspal berasal dari tajuk pohon dan gedung yang dicampur di satu lembar peta pantul. Sekarang tajuk punya lembar sendiri (`peta_pantul.gd`), dan pantulan di aspal kasar dijumlahkan melebar seperti kerucut, jadi yang tampak adalah semu lembut dan bukan bercak.
- Genangan lebih sedikit, lebih lebar, dan tepinya melandai.

## Pot trotoar

Pot dekat sudah berdaun sejak perabot jalan dibuat ulang, tetapi mulai sekitar 14 m masih kembali jadi bola hijau. Model jauhnya sekarang juga berdaun dan berbunga.

## Beban di mutu Sedang

Waktu gambar total per bingkai di mesin uji (penggambar perangkat lunak, jadi hanya perbandingan antar versi, bukan FPS), rata-rata dua ulangan kecuali yang ditandai *:

| Tempat | Sebelum (ms) | Sesudah (ms) | Selisih |
|---|---|---|---|
| Alun-alun kota * | 2.110 | 2.101 | -0,4% |
| Muka kaca toko, berhadapan | 1.593 | 1.611 | +1,1% |
| Jalan kota | 2.329 | 2.230 | -4,3% |
| Deretan toko, dari depan | 1.525 | 1.580 | +3,6% |
| Deretan toko, dari samping | 1.751 | 1.760 | +0,5% |
| Deretan toko di seberang jalan * | 1.799 | 1.758 | -2,3% |
| Jalan kota, hujan | 2.324 | 2.328 | +0,2% |
| Jalan perumahan, hujan | 1.933 | 1.903 | -1,6% |

Memori gambar naik sekitar 70 MB. FPS sungguhan di GTX 1060 belum pernah diukur; angkanya hanya bisa dibaca dari F4 di PC pemain.

## Yang masih kurang

- Di Sedang bayangan jalan di kaca toko masih siluet, bukan cermin.
- Toko belum bisa dimasuki dan belum ada pelayan atau pembeli di dalamnya.
- Rambut dari dekat masih terlihat sebagai lembaran di ujungnya; pori dan warna kulit dilukis dengan rumus, bukan dari foto kulit sungguhan.
