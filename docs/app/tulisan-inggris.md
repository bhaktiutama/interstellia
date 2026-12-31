# Tulisan di dunia game: bahasa Inggris

Permintaan 31 Desember 2026: "nama label toko, stasiun dll yg indonesia di game juga ubah jadi english, kecuali instruksi/menu bisa multi lang".

Aturannya: apa pun yang tertulis di dunia game, dan semua nama tempat, selalu Inggris. Menu, setelan, petunjuk langkah, ajakan tombol, dan pesan tetap mengikuti bahasa yang dipilih; nama tempat di dalam kalimatnya memakai nama Inggris. Versi web tidak disentuh.

## Tempat mengubahnya

- **Nama tempat:** `game/godot/scripts/nama.gd`, kolom kanan.
- **Papan dan layar di dunia:** ditulis Inggris langsung di skripnya. `Bahasa.dunia(teks)` dipakai kalau sumbernya masih Indonesia.
- **Gambar:** `tulisan_kota.py` (papan toko), `toko_lembar.py` (kemasan, buku, menu, poster) lalu `toko_nyata.py ruang` (toko jauh), `tulisan_tani.py` (benih dan papan kapur), `ks07s_v2/gambar.py` lalu `pasang_gambar.py` (stiker dan layar pesawat), `kota/papan_peta.py` (papan arah terminal, lift, dan stasiun rel yang gambarnya berasal dari versi web; `peta.gd` memakainya sebagai pengganti).
- **Huruf berbentuk benda:** `monumen/monumen.py` (tulisan logam di gedung pasar).
- **Uji:** `tests/uji_tulisan.tscn` mengumpulkan tulisan di 13 tempat, 12 sekolah dan rumah sakit, semua halte, peta, dan papan keberangkatan saat menu berbahasa Indonesia, lalu mencari kata Indonesia.

## Sebelum dan sesudah

| Sebelum | Sesudah |
| --- | --- |
| Papan toko: TOKO, ROTI, KOPI, APOTEK, 24 JAM, WARUNG, OPTIK, MIE, BENGKEL, POS, BAKSO, SEPATU, MUSIK | STORE, BREAD, COFFEE, PHARMACY, OPEN 24H, BISTRO, OPTICIAN, RAMEN, GARAGE, POST, GRILL, SHOES, MUSIC (19 papan lain memang sudah Inggris) |
| Distrik dan halte: Kairo, Taman Nil, Taman Mekong, Ukraina, Utilitas, Pasar New York | Cairo, Nile Park, Mekong Park, Ukraine, Utilities, New York Market |
| Rumah Cooper, Museum Cooper, Museum Cooper Farm | Cooper House, Cooper Museum, Cooper Farm Museum |
| Puncak bukit, Ladang jagung, Ladang gandum, Lapangan baseball, Hutan lebat, Danau terbesar | Hilltop, Corn Field, Wheat Field, Baseball Field, Dense Forest, Largest Lake |
| Pusat New York, Pasar tani Taman Nil, Air mancur Coriolis, Terminal spaceport | Downtown New York, Nile Park Farmers Market, Coriolis Fountain, Spaceport Terminal |
| Stasiun Skyway A / Tengah / B, Cap B Barat, Ekspres Skyway, Lingkar Nol-G | Skyway A / Central / B Station, Cap B West, Skyway Express, Zero-G Ring |
| Dek pandang menara, Hub nol-g, Lift ke sumbu, Akuaduk, Rumah pompa, Jalan cincin struktur, Tepi end cap B, Menara ikon | Tower Observation Deck, Zero-G Hub, Axis Lift, Skyway Aqueduct, Utility Pump House, Structural Ring Road, End Cap B Edge, Landmark Tower |
| Bus: Lingkar Merah, Biru, Hijau; "segera", "2 menit" | Red Line, Blue Line, Green Line; "due", "2 min" |
| SEKOLAH KEPLER, RUMAH SAKIT DELHI, GAWAT DARURAT | KEPLER SCHOOL, DELHI HOSPITAL, EMERGENCY |
| Peron: PILIH TUJUAN, Pintu terbuka, Berangkat, Tiba, Dalam perjalanan | SELECT DESTINATION, Doors open, Departing, Arrives in, En route |
| Terminal: LAPOR, KEBERANGKATAN, SIAP, NAIK, BERANGKAT, TIBA, BONGKAR MUAT, SIAGA | CHECK-IN, DEPARTURES, READY, BOARDING, DEPARTING, ARRIVES, LOADING, STANDBY |
| Papan arah terminal: KELUAR · KOTA, KELUAR · HALTE TREM, MASUK · TERMINAL, GERBANG B1 · KE LIFT DERMAGA, DERMAGA SUMBU | EXIT · CITY, EXIT · TRAM STOP, ENTRANCE · TERMINAL, GATE B1 · TO DOCK LIFT, AXIS DOCK |
| Lift: LIFT KE SUMBU; huruf logam di gedung pasar: PASAR | AXIS LIFT; MARKET |
| Papan skor: TAMU, RUMAH, BABAK | GUEST, HOME, INNING |
| TV: Kabar Stasiun, Kamera luar, berita berjalan | Station News, Outside Camera, berita berjalan dalam bahasa Inggris |
| Layar kokpit: JARAK, LAJU, DEKAT, GESER, SANDARAN, REM, MESIN, KAKI NAIK | RANGE, SPEED, CLOSING, DRIFT, BERTH, BRAKE, MAIN, GEAR UP |
| Stiker pesawat: PENYELAMATAN, JANGAN INJAK, DAYA LUAR, MASSA KOSONG | CUT HERE, KEEP OFF, EXT POWER, EMPTY MASS |
| 32 kata kemasan (BERAS, GULA, KECAP, MINYAK), 8 judul sampul buku, 10 kata punggung buku, 4 poster, papan menu | RICE, SUGAR, SOY, OIL, dan seterusnya |
| Bungkus benih, rak, papan kapur: BENIH JAGUNG, KAMI BELI JAGUNG | CORN SEEDS, WE BUY CORN |

## Belum diubah

Menunggu nama pengganti dari film, supaya gambarnya tidak dibuat dua kali: plakat perunggu "MUSEUM COOPER FARM", layar dasbor mobil ("Copper Corn", "Peta", "Suhu", "Mobil"), dan nama Copper Corn Station, Radio Copper, Cooper, Millar, serta "COPPER YARD 3" di stiker pesawat.
