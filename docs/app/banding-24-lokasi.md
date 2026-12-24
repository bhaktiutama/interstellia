# Banding 24 lokasi: versi web dan Godot dari kamera yang sama

Dipotret 24 Desember 2026, siang, dari titik `SPOTS` milik versi web (posisi, arah, dan sudut kamera sama). Tata letak (gedung, jalan, pohon, sungai, pipa, dan ladang) sama di ke-24 lokasi. Tabel ini mencatat bedanya saja.

| Lokasi | Sama | Beda yang disengaja (lebih rinci) | Beda yang masih kurang atau baru dibetulkan |
|---|---|---|---|
| cooper | rumah, lumbung, silo, truk, pohon | semua model baru, rumput per helai | tidak ada yang mencolok |
| hill | bentuk bukit dan padang | rumput padang per helai, pohon berdaun satu per satu | tanah di sela helai terlalu gelap, sudah dicerahkan |
| corn | baris jagung, jalan tanah | daun, bunga jantan, dan tongkol tiap batang | sama seperti hill |
| wheat | petak gandum dan pohon tepi | malai per batang | tidak ada yang mencolok |
| skyway | terowongan kaca di atas kota | rangka, sambungan, dan kaca berbayang | dinding dalam lebih gelap dari web |
| baseball | lapangan, pagar, tribun, papan skor | bekas pangkasan rumput, tanah liat bertekstur | rumput sempat rata, sudah diganti |
| nyc | alun-alun dan gedung sekeliling | gedung, toko, trotoar, perabot | kamera web lebih rendah sekitar satu undakan |
| market | pasar dan tenda | barang dagangan satu per satu | tidak ada yang mencolok |
| farmmarket | kios petani | hasil panen satu per satu | tidak ada yang mencolok |
| aqueduct | pipa besar dan penyangga | kelim, baut, karat | rumput gelap, sudah dicerahkan |
| pump | rumah pompa | katup, meteran, pipa | pipa terlalu bersih, noda sudah ditambah |
| lake | danau, tepi, pohon | pantulan, pasir dan kerikil di tepi | riak jauh sempat berpola, sudah dipudarkan |
| ring | jalan cincin beton | sambungan, retak, noda | strip kuning hitam di dek cincin 1 km sempat tidak ada, sudah dipasang |
| capB | dinding ujung stasiun | panel, pipa, tangga | tidak ada yang mencolok |
| spaceport | terminal, papan jadwal, gerbang | plafon kayu, lantai teraso, kursi, tanaman | pola titik halus di plafon jauh |
| fountain | air mancur alun-alun | bibir batu, paving, orang | tidak ada yang mencolok |
| forest | jalan setapak, letak pohon | serasah, pakis, akar, cahaya di sela tajuk | versi web nyaris hitam di titik ini, Godot terbaca jelas |
| r37sx0, r37sx1, r37sx2 | lift kaca kereta dan pemandangannya | rangka baja, pegangan, panel tombol | kaca lift Godot lebih bening dari web, hampir tidak terlihat dari depan |
| r37lk0, r37lk1 | lift jalur Lingkar | sama | sama |
| h38apt | lobi apartemen | lampu hangat, kotak surat, tanaman berdaun | ubin lobi di web bergaris, di Godot batu halus |
| h38tapak | rumah milik pemain | plester bernoda, papan kayu, isi rumah terlihat | tidak ada yang mencolok |

Catatan 24 Desember 2026: semua foto Godot sebelum tanggal ini diambil dengan mutu yang turun sendiri, karena mesin fotonya menggambar sangat lambat. Sejak itu mutunya dikunci di "Tinggi" (tests/foto_peta.gd, `--mutu 1`), jadi pola titik di daun dan rumput pada foto lama bukan hasil game pada mutu itu.
