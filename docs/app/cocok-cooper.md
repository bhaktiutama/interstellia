# Cocok fitur Copper: web dan Godot

Tiap baris di bawah adalah satu baris inventaris (`docs/app/inventaris/copper1.md` sampai `copper8.md`). Isinya diperiksa dari kode Godot dan foto dalam game, bukan dari FPS di PC pemain.

Peringatan: "jadi" berarti kodenya ada, bukan bahwa setiap baris sudah dilihat dalam foto. Pada 25 Desember 2026 ketahuan sembilan baris yang ditandai jadi padahal belum ada (garis cahaya sumbu, trotoar kota, aspal parkir, pelataran toko, jalur taman). Barisnya diberi catatan di bawah. Hasil pemeriksaan lewat foto ada di bagian berikut.

| Tanda | Arti |
|---|---|
| jadi | ada dan mengikuti rumus versi web |
| cara lain | ada, hasilnya sama untuk pemain, caranya berbeda |
| sebagian | ada tetapi kurang dari versi web |
| belum | belum ada |
| khusus web | hanya berlaku di peramban, tidak dipindah |

| Keadaan | Jumlah baris |
|---|---|
| jadi | 687 |
| cara lain | 8 |
| sebagian | 1 |
| belum | 0 |
| khusus web | 37 |

## Pemeriksaan lewat foto, 25 Desember 2026

Semua foto diambil di mutu Sedang (tingkat yang dipilih setelan otomatis untuk GTX 1060) pada jendela 1278 x 794. "Terlihat" berarti ada di foto, bukan berarti sudah setara dunia nyata.

| Tempat atau benda | Hasil | Catatan |
|---|---|---|
| Alun-alun New York, air mancur Coriolis, plakat, orang duduk, trem, mobil parkir | terlihat | |
| Jalan perumahan siang dan malam, lampu jalan, lampu lalu lintas, zebra cross, papan nama jalan | terlihat | jendela di jarak 35 sampai 100 m dulu bergerigi, sudah dibetulkan |
| Pasar New York dan pasar tani | terlihat | |
| Lapangan baseball, papan skor, lampu stadion, pemain | terlihat | |
| Bukit, padang rumput, pohon soliter | terlihat | |
| Ladang gandum, jagung, petak palawija | terlihat | petak di atas 30 m masih berupa kartu datar |
| Hutan lebat, pakis, jalan setapak | terlihat | |
| Danau | terlihat, dibetulkan | pantulan daratan dulu berupa bercak bertepi tajam |
| Sungai, jembatan, akuaduk, pompa | terlihat, dibetulkan | pantulan sama seperti danau; pipa masih terlihat bersegi dari dekat |
| Skyway dari dalam, bintang, Saturnus dan cincinnya | terlihat | |
| Stasiun Ekspres dan lift kaca Skyway A | terlihat, dibetulkan | rumput dulu menembus lantai kabin |
| Stasiun Lingkar Nol-G | terlihat | hanya kaki liftnya, kapsulnya belum difoto |
| Cincin struktur, end cap B, cincin lampu, garis cahaya | terlihat | |
| Terminal spaceport, papan keberangkatan, gerbang B1 | terlihat | |
| Apartemen dan rumah pemain dari luar | terlihat | |
| Landasan helikopter rumah sakit | terlihat | |
| Halte trem dan trem berhenti dengan pintu terbuka | terlihat | |
| Lambung luar, radiator, jendela lambung yang menyala, end cap A dari luar | terlihat | |
| Dek pandang menara 175 m | terlihat | |
| Dermaga dan pilihan wahana | terlihat, dibetulkan | dermaga lama dari peta web ikut tergambar dan berputar menembus dermaga Blender, 57 ribu segitiga dibuang |
| Rumah Cooper, silo, lumbung, plakat, siang dan malam | terlihat | |
| Taman kota dengan jalur kerikil, bangku, pejalan | terlihat | |

Yang belum difoto ulang di mutu Sedang: isi rumah dan apartemen, layar peta dan paspor, kapsul Lingkar Nol-G, kabin Ekspres, isi Rumah Cooper, bus dari dekat. Bagian itu tetap bertanda jadi karena kode dan uji otomatisnya ada.

## Bagian 1

| No | Fitur | Keadaan | Catatan |
|---|---|---|---|
| 1 | Silinder stasiun | jadi |  |
| 2 | Gravitasi dari putaran | jadi |  |
| 3 | Zona sepanjang sumbu | jadi |  |
| 4 | Titik mulai | jadi |  |
| 5 | Cahaya sunline (garis di sumbu) | jadi | dibangun 25 Desember; sebelumnya salah ditandai jadi |
| 6 | Ambient sisi seberang | jadi |  |
| 7 | Rona ambient dari daratan seberang (36e) | jadi |  |
| 8 | Peta cahaya sekitar bakar (36d) | cara lain | keterbukaan langit dari tinggi gedung (T_Teduh) dan keterbukaan per model, bukan peta bakar |
| 9 | Cincin lampu end cap keemasan | jadi |  |
| 10 | Sinar Matahari lewat kaca end cap | jadi |  |
| 11 | Bayangan sunline berpenumbra | jadi |  |
| 12 | Bayangan dibuka ke silinder datar | cara lain | bayangan memakai peta bayangan Godot dua lapis |
| 13 | Lampu jalan malam (kolam cahaya) | jadi |  |
| 14 | Lampu cincin struktur | jadi |  |
| 15 | Cahaya objek malam | jadi |  |
| 16 | Cahaya kabin dan lampu trem | jadi |  |
| 17 | Lampu depan motor / mobil | jadi |  |
| 18 | Kabut | jadi |  |
| 19 | Pantulan "langit" (daratan seberang) | jadi |  |
| 20 | Pantulan ruang layar (SSR) | khusus web |  |
| 21 | Awan (dalam cahaya dan pantulan) | jadi | awan bervolume sejak 25 Desember |
| 22 | Kilap material (Fresnel) | khusus web |  |
| 23 | Kaca jendela dari dalam | jadi |  |
| 24 | Detail material prosedural dekat | khusus web |  |
| 25 | Klas kayu / beton / cat logam | khusus web |  |
| 26 | Pohon ikut lengkung angin | jadi |  |
| 27 | Pilihan planet Saturnus / Jupiter | jadi |  |
| 28 | Scene jauh terpisah | jadi |  |
| 29 | Saturnus prosedural | jadi |  |
| 30 | Cincin Saturnus | jadi |  |
| 31 | Cahaya tepi atmosfer saat gerhana | jadi |  |
| 32 | Jupiter peta NASA / prosedural | cara lain | peta awan buatan sendiri (langit/jupiter.py), tanpa peta foto |
| 33 | Matahari dan silau | jadi |  |
| 34 | Bintang | jadi |  |
| 35 | Bulan (8 Saturnus, 5 Jupiter) | jadi |  |
| 36 | Tombol lompat ke bulan + penanda | jadi |  |
| 37 | Orbit stasiun | jadi |  |
| 38 | Percepat orbit (T) | jadi |  |
| 39 | Gerhana planet | jadi |  |
| 40 | Lompat ke gerhana (I) | jadi |  |
| 41 | Pemberitahuan gerhana | jadi |  |
| 42 | Kamera luar (V) | jadi | diuji dengan tombol sungguhan 25 Desember |
| 43 | Kontrol kamera luar | jadi |  |
| 44 | Peta tata guna lahan | jadi |  |
| 45 | Celah jendela Skyway | jadi |  |
| 46 | Jaringan jalan arteri | jadi |  |
| 47 | Boulevard tengah (s = 0) | jadi |  |
| 48 | Marka jalan | jadi |  |
| 49 | Trotoar kota | jadi | trotoar 5 m dipasang 25 Desember; sebelumnya hanya tepi jalan, salah ditandai jadi |
| 50 | Kerb jalan berbatasan rumput | jadi |  |
| 51 | Aspal dipakai | jadi |  |
| 52 | Beton dan paving | jadi |  |
| 53 | Halaman beton dan parkir | jadi | masker halaman web dipasang 25 Desember; sebelumnya rumput, salah ditandai jadi |
| 54 | Jalur taman | jadi | peta jalur web dipasang 25 Desember; sebelumnya salah ditandai jadi |
| 55 | Tepi sungai (tebing batu) | jadi |  |
| 56 | Tepi danau berpasir | jadi |  |
| 57 | Bukit | jadi |  |
| 58 | Petak ladang | jadi |  |
| 59 | Siklus tanam gandum | jadi |  |
| 60 | Jalan tanah ladang | jadi |  |
| 61 | Dek cincin struktur tiap 1 km | jadi |  |
| 62 | Padang rumput bukit berombak | jadi |  |
| 63 | Tanah basah dan genangan | jadi |  |
| 64 | Jalan kaki | jadi |  |
| 65 | Lompat, jalan otomatis (O), reset (R) | jadi |  |
| 66 | Gerak kepala | jadi |  |
| 67 | Berenang dan mengarung | jadi |  |
| 68 | Berat terasa | jadi |  |
| 69 | Uji bola: lempar (B), jatuh (G) | jadi |  |
| 70 | Motor (C) | jadi |  |
| 71 | Mobil parkir bisa dikemudikan | jadi |  |
| 72 | Trem boulevard | jadi |  |
| 73 | Ekspres Skyway | jadi |  |
| 74 | Lingkar Nol-G | jadi |  |
| 75 | Bus kota | jadi |  |
| 76 | Rumah pemain | jadi |  |
| 77 | TV memutar YouTube | jadi | lewat pengaya peramban Godot CEF (docs/app/tv-youtube.md); tanpa pengaya video dibuka di peramban PC |
| 78 | Lift ke sumbu (L) dan hub nol-g | jadi |  |
| 79 | Terminal, gerbang B1, terowongan, dermaga despun | jadi |  |
| 80 | Terbang shuttle | jadi |  |
| 81 | Dek pandang menara 175 m | jadi |  |
| 82 | Air mancur Coriolis (9) dan plakat | jadi |  |
| 83 | Museum rumah Cooper dan plakat | jadi |  |
| 84 | Pindah lokasi 1-9, 0 | jadi |  |
| 85 | Pohon, daun gugur | jadi |  |
| 86 | Pejalan kaki, burung | jadi |  |
| 87 | Lampu lalu lintas, mobil antre, perlintasan trem | jadi |  |
| 88 | Mesin panen di ladang | jadi |  |
| 89 | Akuaduk dan pompa | jadi |  |
| 90 | Jam stasiun ([ ]) dan kecepatan (Z) | jadi |  |
| 91 | Cuaca (N) | jadi |  |
| 92 | Panel kontrol (`) | jadi |  |
| 93 | Layar mulai dan bilah muat | jadi |  |
| 94 | Bantuan (?) 7 tab | jadi |  |
| 95 | HUD | jadi |  |
| 96 | Bidik tengah, petunjuk aksi (E), toast | jadi |  |
| 97 | Peta silinder dibuka (M) | jadi |  |
| 98 | Hologram 3D stasiun di peta | jadi |  |
| 99 | Paspor cap tempat | jadi |  |
| 100 | Mode foto (F) dan kamera rangefinder | jadi |  |
| 101 | Tur sinematik (Y) | jadi |  |
| 102 | Preset grafik (Q) | jadi |  |
| 103 | Resolusi dinamis | jadi |  |
| 104 | Efek layar | cara lain | SMAA, pendar, rona, vignette, noda lensa, TAA pilihan; pantulan layar hanya di Ultra, mutu lain dihitung per bahan |
| 105 | Suara (U) dan musik (J) | jadi |  |
| 106 | Dwibahasa ID / EN | jadi |  |
| 107 | Gamepad | jadi |  |
| 108 | Layar sentuh dan VR (WebXR) | jadi | VR lewat OpenXR di PC (docs/app/vr.md); layar sentuh tidak dibuat |
| 109 | Penjaga galat WebGL, pencatat patah-patah, parameter URL | khusus web |  |

## Bagian 2

| No | Fitur | Keadaan | Catatan |
|---|---|---|---|
| 1 | Tanah silinder | jadi |  |
| 2 | Tanah basah saat hujan | jadi |  |
| 3 | Genangan | jadi |  |
| 4 | Pantulan genangan, aspal basah | jadi |  |
| 5 | Riak tetes hujan | jadi |  |
| 6 | Kilap kering aspal dan beton | jadi |  |
| 7 | Kolam lampu jalan di tanah | jadi |  |
| 8 | Kolam lampu trem | jadi |  |
| 9 | Sorot lampu motor | jadi |  |
| 10 | Bayangan tajuk pohon jauh | cara lain | bayangan pohon jauh ditiru lewat gelap tanah di bawah tajuk |
| 11 | Bayangan awan | jadi |  |
| 12 | Sungai mengalir | jadi |  |
| 13 | Danau tenang | jadi |  |
| 14 | Kedalaman dan warna air | jadi |  |
| 15 | Buih tepi | jadi |  |
| 16 | Riak perenang | jadi |  |
| 17 | Pantulan daratan seberang dan kilau sunline | jadi |  |
| 18 | Kaca Skyway | jadi |  |
| 19 | Rangka jendela Skyway | jadi |  |
| 20 | End cap kaca | jadi |  |
| 21 | Jari-jari, cincin tepi, hub end cap | jadi |  |
| 22 | Garis tipis dilebarkan dari jauh | khusus web |  |
| 23 | Batang dermaga dan cincin tengah | jadi |  |
| 24 | Penampang lambung berlapis | jadi |  |
| 25 | Dinding lubang Skyway | jadi |  |
| 26 | Kulit lambung berblok | jadi |  |
| 27 | Jendela lambung menyala, ventilasi, palka gambar | jadi |  |
| 28 | Lampu navigasi lambung | jadi |  |
| 29 | Lambung lama | khusus web |  |
| 30 | Kerah end cap | jadi |  |
| 31 | Rel memanjang luar | jadi |  |
| 32 | Kendaraan perawatan (crawler) | jadi |  |
| 33 | Rangka melingkar | jadi |  |
| 34 | Sirip radiator | jadi |  |
| 35 | Zona industri luar | jadi |  |
| 36 | Rak pipa keliling luar | jadi |  |
| 37 | Modul kecil, palka, tangki, tiang, pod RCS | jadi |  |
| 38 | Lampu kedip merah lambung | jadi |  |
| 39 | Cahaya luar | jadi |  |
| 40 | Menara lift 994 m | jadi |  |
| 41 | Lampu penanda menara | jadi |  |
| 42 | Lobi kaca dan papan nama | jadi |  |
| 43 | Kabin kapsul | jadi |  |
| 44 | Gerak lift dan sisa waktu | jadi |  |
| 45 | Hub nol-g | jadi |  |
| 46 | Lompat, lempar bola, terbang di hub | jadi |  |
| 47 | Kisi arteri | jadi |  |
| 48 | Boulevard trem | jadi |  |
| 49 | Halte trem | jadi |  |
| 50 | Jalan lokal dan trotoar cat | jadi |  |
| 51 | Gang permukiman | jadi |  |
| 52 | Jalan tanah ladang | jadi |  |
| 53 | Belokan jalan di danau | jadi |  |
| 54 | Sungai melingkar | jadi |  |
| 55 | 3 danau elips | jadi |  |
| 56 | 31 jembatan | jadi |  |
| 57 | Kepadatan kota | jadi |  |
| 58 | 20 distrik bernama | jadi |  |
| 59 | Peta lahan dan peta jalan | jadi |  |
| 60 | Petak ladang | jadi |  |
| 61 | Data baris tanam | jadi |  |
| 62 | Baris pohon penahan angin | jadi |  |
| 63 | Hutan dan jalan setapak | jadi | jalan setapak ikut peta jalur web sejak 25 Desember |
| 64 | 23 bukit | jadi |  |
| 65 | Rumah Cooper, halaman | jadi |  |
| 66 | Area realisme | jadi |  |
| 67 | Lapangan baseball | jadi |  |
| 68 | Cincin struktur | jadi |  |
| 69 | Promenade Skyway | jadi |  |
| 70 | Jembatan jalan di atas Skyway | jadi |  |
| 71 | Akuaduk kaca | jadi |  |
| 72 | Pelataran dan parkir stasiun Ekspres | jadi |  |
| 73 | Tabrakan | jadi |  |
| 74 | AO titik, gabung mesh, pemusnah, proksi bayangan | khusus web |  |
| 75 | 6 bentuk atap instans | jadi |  |
| 76 | Rumah deret, tunggal, besar | jadi |  |
| 77 | Garasi dan gudang kebun | jadi |  |
| 78 | Pohon halaman | jadi |  |
| 79 | Pusat kota: menara di CBD | jadi |  |
| 80 | Dinding jalan kota | jadi |  |
| 81 | Menara batu bertingkat | jadi |  |
| 82 | Lis atap | jadi |  |
| 83 | Gedung menengah dan bata | jadi |  |
| 84 | 31 menara kaca di atas atap | jadi |  |
| 85 | 11 mahkota menara | jadi |  |
| 86 | Menara ikon, dek pandang, antena | jadi |  |
| 87 | Lampu penanda pesawat | jadi |  |
| 88 | Alun-alun New York | jadi |  |
| 89 | 14 balai distrik | jadi |  |
| 90 | 15 pasar, 592 lapak | jadi |  |
| 91 | 14 taman distrik, 80 taman dan plaza | jadi |  |
| 92 | 9 sekolah berlapangan | jadi |  |
| 93 | 2 rumah sakit | jadi |  |
| 94 | 7 masjid, 3 gaya | jadi |  |
| 95 | 8 gereja | jadi |  |
| 96 | 25 hanggar spaceport | jadi |  |
| 97 | Terminal kaca (hanya tapak di sini) | jadi |  |
| 98 | Kompleks utilitas | jadi |  |
| 99 | Rumah pompa sungai (rute) | jadi |  |
| 100 | 27 rumah pertanian + lumbung + 2 silo | jadi |  |
| 101 | Museum Cooper: 5 silo, lumbung | jadi |  |
| 102 | 15 gaya fasad | jadi |  |
| 103 | LOD fasad di shader | jadi |  |
| 104 | Bahan dinding (bata, papan, seng, batu, lis) | jadi |  |
| 105 | Atap: kerikil, genteng, seng | jadi |  |
| 106 | Pintu, garasi, lumbung X putih | jadi |  |
| 107 | Balkon apartemen | jadi |  |
| 108 | Ceruk jendela paralaks | jadi |  |
| 109 | Pelapukan, plint, ambang, noda, lumut | jadi |  |
| 110 | Ruangan di balik jendela | jadi |  |
| 111 | Papan nama toko 32 kata | jadi |  |
| 112 | Isi toko 7 kelas dan toko tutup malam | jadi |  |
| 113 | Jendela menyala bertingkat | jadi |  |
| 114 | Jendela bergantian menyala | jadi |  |
| 115 | Neon toko | jadi |  |
| 116 | Lampu merah atap > 90 m | jadi |  |
| 117 | Lampu mahkota menara > 120 m | jadi |  |
| 118 | Lampu sorot dinding (uplight) | jadi |  |
| 119 | Pantulan ngarai kota dan deret rumah | cara lain | kaca gedung terdekat memantulkan jalan dan gedung sungguhan di depannya (mutu Tinggi dan Ultra); kaca lain memantulkan daratan dan langit |
| 120 | SSR kaca dan probe kubus di kamera | khusus web |  |
| 121 | Saklar URL (?ragam ?kaca ?gedung ?tekstur ?realisme ?lambung ?parkir ?jendela ?ao) | khusus web |  |

## Bagian 3

| No | Fitur | Keadaan | Catatan |
|---|---|---|---|
| 1 | Gedung kota per tipe atap | jadi |  |
| 2 | Peralatan atap dan cerobong | jadi |  |
| 3 | Pohon (tata letak) | jadi |  |
| 4 | Aturan larangan pohon | jadi |  |
| 5 | Pohon trotoar arteri | jadi |  |
| 6 | Taman dan plaza kota | jadi |  |
| 7 | Pohon taman sungai, promenade, penahan angin, danau, halaman | jadi |  |
| 8 | Kavling rumah pemain | jadi |  |
| 9 | Lokasi air mancur Coriolis | jadi |  |
| 10 | Rel trem | jadi |  |
| 11 | Peron dan halte | jadi |  |
| 12 | Tiang lampu cincin struktur | jadi |  |
| 13 | Rumah Cooper (museum) | jadi |  |
| 14 | Interior Cooper | jadi |  |
| 15 | Truk pickup Cooper | jadi |  |
| 16 | Plakat museum (baca) | jadi |  |
| 17 | Lapangan baseball | jadi |  |
| 18 | Papan skor | jadi |  |
| 19 | Lampu stadion | jadi |  |
| 20 | Kereta trem | jadi |  |
| 21 | Jadwal dan gerak trem | jadi |  |
| 22 | Trem ekspres | jadi |  |
| 23 | Pintu trem dan papan tujuan | jadi |  |
| 24 | Lampu trem dan kabin malam | jadi |  |
| 25 | Naik, duduk, turun trem | jadi |  |
| 26 | Bola (lempar, jatuh, jejak, penanda) | jadi |  |
| 27 | Fisika benda di udara | jadi |  |
| 28 | Prediksi lemparan (tahan B) | jadi |  |
| 29 | Uji diri fisika | jadi |  |
| 30 | Bola menabrak menara, bukit, kabin | jadi |  |
| 31 | Jalan, lari, turbo | jadi |  |
| 32 | Jalan otomatis | jadi |  |
| 33 | Lompat | jadi |  |
| 34 | Mengarung dan berenang | jadi |  |
| 35 | Kolisi pemain | jadi |  |
| 36 | Motor pribadi | jadi |  |
| 37 | Mobil parkir dikemudikan | jadi |  |
| 38 | Berat terasa (HUD) | jadi |  |
| 39 | Klakson, benturan | jadi |  |
| 40 | Dek pandang menara 175 m | jadi |  |
| 41 | Condong di pagar dek | jadi |  |
| 42 | Lift ke sumbu | jadi |  |
| 43 | Kabin lift padat | jadi |  |
| 44 | Hub nol-g (melayang) | jadi |  |
| 45 | Terowongan ke dermaga, gerbang B1, wahana | jadi |  |
| 46 | Tombol E kontekstual | jadi |  |
| 47 | Duduk di bangku, kafe | jadi |  |
| 48 | Bus kota | jadi |  |
| 49 | Peta besar (M) | jadi |  |
| 50 | Penanda peta dan teleport | jadi |  |
| 51 | Lapisan distrik dan fasilitas | jadi |  |
| 52 | Hologram silinder di peta | jadi |  |
| 53 | Tab peta (Tempat, Fisika, Distrik, Paspor, Legenda) | jadi |  |
| 54 | Paspor stasiun | jadi |  |
| 55 | Kamera orang pertama | jadi |  |
| 56 | Gerak kepala | jadi |  |
| 57 | Kamera motor | jadi |  |
| 58 | FOV dinamis | jadi |  |
| 59 | Kamera luar stasiun (V) | jadi |  |
| 60 | Input papan ketik, tetikus, sentuh | jadi |  |
| 61 | Layar mulai, bantuan, tawaran tur, petunjuk | jadi |  |
| 62 | Simpan dan lanjutkan | jadi |  |
| 63 | Respawn (R) | jadi |  |
| 64 | Panel uji fisika | jadi |  |
| 65 | HUD ringkas dan lengkap | jadi |  |
| 66 | Notifikasi dan baris petunjuk | jadi |  |
| 67 | Resolusi dinamis | jadi |  |
| 68 | Sunline dan pendar | jadi | dibangun 25 Desember; sebelumnya salah ditandai jadi |
| 69 | Tulang sumbu | jadi |  |
| 70 | Cincin lampu end cap, halo, tepi | jadi |  |
| 71 | Awan dinamis | jadi | awan bervolume sejak 25 Desember |
| 72 | Cuaca | jadi |  |
| 73 | Bayangan awan di tanah | jadi |  |
| 74 | Bayangan cincin end cap | jadi |  |
| 75 | Bayangan sunline | jadi | bayangan pohon memanjang dan kabur searah sumbu, tetap tajam di arah melingkar, karena cahayanya garis 8 km; gedung dan orang masih bayangan satu arah dengan tepi lembut |
| 76 | Siklus hari dan laju waktu | jadi |  |
| 77 | Warna cahaya, kabut, lampu jendela | jadi |  |
| 78 | Kabut pagi lapisan tanah | jadi |  |
| 79 | Gerhana, percepatan orbit, lompat bulan | jadi |  |
| 80 | Tur sinematik, mode foto, musik, suara, kualitas | jadi |  |

## Bagian 4

| No | Fitur | Keadaan | Catatan |
|---|---|---|---|
| 1 | Peta tinggi tanah global | jadi |  |
| 2 | 23 bukit | jadi |  |
| 3 | Pijakan rata bangunan luar kota | jadi |  |
| 4 | Zona rata (kota, boulevard, Skyway, cincin, danau, baseball, halaman Cooper) | jadi |  |
| 5 | Alur sungai turun 4 m | jadi |  |
| 6 | Tinggi tanah untuk fisika | jadi |  |
| 7 | Tekstur tinggi GPU | jadi |  |
| 8 | Kelompok mesh tanah | cara lain | tanah satu jala besar dengan tinggi dari shader |
| 9 | Pipa pompa sungai | jadi |  |
| 10 | Kolider pipa | jadi |  |
| 11 | Jembatan sungai (31 dek) | jadi |  |
| 12 | Pagar, tiang, pilar jembatan | jadi |  |
| 13 | Mulut jalan terbuka di dek | jadi |  |
| 14 | Dinding tepi dek sampai air | jadi |  |
| 15 | Atlas daun 1 (4 sel) | jadi |  |
| 16 | Atlas daun 2 (12 sel) | jadi |  |
| 17 | 8 tekstur kulit pohon | jadi |  |
| 18 | Tekstur baris jagung | jadi |  |
| 19 | Rumput pendek (taman, halaman, tepi jalan) | jadi |  |
| 20 | Rumput halaman Cooper dan baseball | jadi |  |
| 21 | Rumput tinggi bukit (meadow) | jadi |  |
| 22 | Rumput merunduk dekat pemain | jadi |  |
| 23 | Gelombang angin di padang | jadi |  |
| 24 | Bercak rumput kering | jadi |  |
| 25 | Rumput lama berupa helai | jadi |  |
| 26 | Kedelai | jadi |  |
| 27 | Sorgum | jadi |  |
| 28 | Gandum dekat (batang 3D) | jadi |  |
| 29 | Gandum menengah (kartu) | jadi |  |
| 30 | Siklus tanam 4 hari | jadi |  |
| 31 | Jagung 3D dekat | jadi |  |
| 32 | Dinding baris jagung | jadi |  |
| 33 | Jagung diperluas saat foto lensa panjang | khusus web |  |
| 34 | 21.910 pohon, 21 jenis x 2 bentuk | jadi |  |
| 35 | Tajuk padat per bentuk | jadi |  |
| 36 | Jenis pohon per zona | jadi |  |
| 37 | Hutan lebat | jadi |  |
| 38 | Halaman Cooper | jadi |  |
| 39 | Pohon di bukit dan pohon soliter | jadi |  |
| 40 | Kolisi batang | jadi |  |
| 41 | Pohon melengkung tertiup angin | jadi |  |
| 42 | Goyang daun dan getar aspen | jadi |  |
| 43 | Cahaya tembus daun | jadi |  |
| 44 | Variasi hijau per pohon dan per gugus | jadi |  |
| 45 | Suasana daun Hijau / Campur / Gugur | jadi |  |
| 46 | Daun jatuh | jadi |  |
| 47 | Angin global | jadi |  |
| 48 | Impostor pohon jauh | jadi |  |
| 49 | Impostor oktahedral | jadi |  |
| 50 | Pangkal batang lebih gelap | jadi |  |
| 51 | Bayangan tajuk dipanggang | jadi |  |
| 52 | Bayangan pohon dekat | jadi |  |
| 53 | Batas tempat tumbuh | jadi |  |
| 54 | Kualitas vegetasi (tombol K) | jadi |  |
| 55 | Gerbang jagung dan gandum | jadi |  |
| 56 | Vegetasi sembunyi dari kamera luar | jadi |  |
| 57 | Zoom lensa menggeser pusat LOD | jadi |  |
| 58 | Teleport cepat | jadi |  |
| 59 | Motor ikut teleport | jadi |  |
| 60 | Lampu lalu lintas | jadi |  |
| 61 | Perlintasan trem boulevard | jadi |  |
| 62 | Palang dan bel perlintasan | jadi |  |
| 63 | Lampu jalan (aturan letak) | jadi |  |
| 64 | Boulevard | jadi |  |
| 65 | 7 jenis kendaraan | jadi |  |
| 66 | Mobil jauh (kotak) | jadi |  |
| 67 | Mobil detail dekat | jadi |  |
| 68 | Radius mobil detail | jadi |  |
| 69 | Bus kota 12 m | jadi |  |
| 70 | Taksi | jadi |  |
| 71 | Pesan layar kemajuan muat | jadi |  |
| 72 | Parameter URL pembanding lama | khusus web |  |

## Bagian 5

| No | Fitur | Keadaan | Catatan |
|---|---|---|---|
| 1 | 7 jenis kendaraan (sedan, hatchback, SUV, van, pickup, taksi, bus) | jadi |  |
| 2 | Cat mobil per kendaraan | jadi |  |
| 3 | Cat solid atau metalik, lapisan bening | jadi |  |
| 4 | Celah panel, kotor bawah bodi, plat 7 ruas, gril, celah lampu | jadi |  |
| 5 | Kaca mobil: tint per mobil, siluet kursi, cermin spion | jadi |  |
| 6 | Atap dua warna, spion hitam, sirip antena, sunroof | jadi |  |
| 7 | Velg 5 jari, 6 jari, turbin 10 bilah; berputar | jadi |  |
| 8 | Lampu depan DRL siang, malam terang | jadi |  |
| 9 | Lampu belakang dan lampu rem | jadi |  |
| 10 | Lampu atap taksi, papan tujuan bus LED, kabin bus menyala | jadi |  |
| 11 | Sorot lampu depan di aspal | jadi |  |
| 12 | Mobil jauh kotak, dekat detail, peralihan dither | jadi |  |
| 13 | Lalu lintas arteri memanjang | jadi |  |
| 14 | Lalu lintas boulevard samping trem | jadi |  |
| 15 | Lalu lintas arteri melingkar | jadi |  |
| 16 | Perilaku mengemudi (IDM), antre, tidak menyalip | jadi |  |
| 17 | Patuh lampu lalu lintas dan perlintasan trem | jadi |  |
| 18 | Jumlah mobil ikut jam | jadi |  |
| 19 | Bus kota 3 jalur, 24 bus, 72 halte [uji] | jadi |  |
| 20 | Bus menepi ke kerb | jadi |  |
| 21 | Lampu jalan (4.228 tiang [uji]) | jadi |  |
| 22 | Lampu tiang cincin struktur (1.092 kepala [uji]) | jadi |  |
| 23 | Kepala lampu menyala, kolam cahaya di tanah | jadi |  |
| 24 | Kerucut dan halo lampu di udara | jadi |  |
| 25 | Lampu stadion, lampu halte trem, suar menara | jadi |  |
| 26 | Mural dinding (35 [uji]) | jadi |  |
| 27 | Spanduk tiang lampu (473 [uji]) | jadi |  |
| 28 | Exposure dan kurva warna ACES / AgX | jadi |  |
| 29 | Adaptasi mata | jadi |  |
| 30 | Grading otomatis menurut jam dan cuaca; mode netral, hangat, film, hitam putih, mati | jadi |  |
| 31 | Bloom | jadi |  |
| 32 | AO layar | jadi |  |
| 33 | Sunrays dari sunline dan end cap | jadi |  |
| 34 | Kabut pagi menempel tanah | jadi |  |
| 35 | Pantulan layar (SSR) | cara lain | pantulan stasiun dihitung per bahan |
| 36 | TAA dan FXAA | jadi |  |
| 37 | Noda lensa | jadi |  |
| 38 | Vignette dan butiran | jadi |  |
| 39 | Kedalaman bidang, foto, kamera rangefinder | jadi |  |
| 40 | LOD mengikuti lensa kamera | jadi |  |
| 41 | Lubang layar TV YouTube | jadi | video digambar langsung di layar TV, tanpa lubang |
| 42 | Efek dalam headset VR | jadi | TAA, SSR, dan kaca cermin mati di headset |
| 43 | Preset Ultra, Tinggi, Sedang, Rendah, Hemat (Q) dan turun otomatis | jadi |  |
| 44 | Tombol efek layar P, sunrays, SSR, adaptasi, warna, kurva | jadi |  |
| 45 | Ambience angin, kota, dengung mesin | jadi |  |
| 46 | Burung siang dan jangkrik malam | jadi |  |
| 47 | Langkah kaki 6 permukaan, mendarat | jadi |  |
| 48 | Hujan terdengar, teredam di bawah atap | jadi | suara hujan dibangun ulang 25 Desember, menunggu telinga pemain |
| 49 | Keramaian orang dan mobil lewat dengan Doppler | jadi |  |
| 50 | Bunyi penyeberangan, bel perlintasan, bel trem | jadi |  |
| 51 | Gema menurut ruang, pantulan ngarai gedung | jadi |  |
| 52 | Suara pesawat: mesin, RCS, kokpit, penjepit dermaga | jadi |  |
| 53 | Suara motor / mobil pemain, klakson | jadi |  |
| 54 | Musik tema, musik generatif, file sendiri, mati (J) | jadi |  |
| 55 | Suara nyala / mati (U) | jadi |  |
| 56 | Bangku 2.234, tempat sampah 1.938, hidran 487, pot 48, panel 78, kotak surat 160 [uji] | jadi |  |
| 57 | Lampu lalu lintas 722 tiang, muka merah kuning hijau | jadi |  |
| 58 | Zebra cross 15.288 garis [uji] | jadi |  |
| 59 | Kisi besi pohon 3.925, penyangga kayu 1.059 [uji] | jadi |  |
| 60 | Tonggak beton / besi, papan arah, kios koran, gerobak kopi | jadi |  |
| 61 | Bangku tepi sungai, danau, Skyway, taman | jadi |  |
| 62 | Kanopi toko, papan nama menonjol | jadi |  |
| 63 | Tangga darurat besi, tangga gantung, AC jendela | jadi |  |
| 64 | Teras rumah: beranda, pergola, kanopi pintu, teras terbuka, batu pijakan | jadi |  |
| 65 | Halaman belakang: dek, meja, payung, panggangan, ayunan, trampolin | jadi |  |
| 66 | Pelataran toko dan lahan parkir belakang | jadi | sama dengan baris 53 bagian 1 |
| 67 | Masker halaman tanpa rumput | jadi | masker halaman web dipasang 25 Desember; sebelumnya salah ditandai jadi |
| 68 | Ornamen rumah: daun jendela, kotak bunga, talang, pipa, pintu garasi, kotak surat | jadi |  |
| 69 | Kolider perabot | jadi |  |
| 70 | bayangan | khusus web |  |
| 71 | detail material, SSR kaca, kabut tanah, cahaya udara, jendela bergantian | khusus web |  |
| 72 | TAA / noda lensa | khusus web |  |
| 73 | signalLamp | khusus web |  |
| 74 | zebra | khusus web |  |
| 75 | grate / stake | khusus web |  |
| 76 | r22fireA / B / T | khusus web |  |
| 77 | r22ladder | khusus web |  |
| 78 | r22ac | khusus web |  |
| 79 | r22awning | khusus web |  |
| 80 | r22blade | khusus web |  |
| 81 | t32canopy | khusus web |  |
| 82 | t32terrace | khusus web |  |
| 83 | t32stone | khusus web |  |
| 84 | t32table / umbrella | khusus web |  |
| 85 | t32stall | khusus web |  |

## Bagian 6

| No | Fitur | Keadaan | Catatan |
|---|---|---|---|
| 1 | Daun jendela rumah | jadi |  |
| 2 | Kotak bunga jendela | jadi |  |
| 3 | Talang dan pipa turun | jadi |  |
| 4 | Pintu garasi berpanel | jadi |  |
| 5 | Kotak surat | jadi |  |
| 6 | Mobil parkir tepi jalan | jadi |  |
| 7 | Mobil di lahan parkir | jadi |  |
| 8 | Mobil parkir detail dekat | jadi |  |
| 9 | Halte bus | jadi |  |
| 10 | Layar kedatangan halte | jadi |  |
| 11 | Dinding pembatas atap gedung | jadi |  |
| 12 | Penangkal petir sudut atap | jadi |  |
| 13 | Tiang antena atap | jadi |  |
| 14 | Atap hijau | jadi |  |
| 15 | Tangki air kayu | jadi |  |
| 16 | Ruang mesin lift, kipas dan kisi AC | jadi |  |
| 17 | Perlintasan trem | jadi |  |
| 18 | Lampu lalu lintas menyala sesuai fase | jadi |  |
| 19 | LOD perabot dalam radius | jadi |  |
| 20 | Dermaga despun (tidak berputar) | jadi |  |
| 21 | Radiator, panel surya, tangki, antena dermaga | jadi |  |
| 22 | 4 berth lengkap | jadi |  |
| 23 | Suar cincin dermaga | jadi |  |
| 24 | Terowongan batang dermaga | jadi |  |
| 25 | Kapsul penumpang | jadi |  |
| 26 | Tiga wahana pilihan | jadi |  |
| 27 | Lambung PBR dengan panel prosedural | khusus web |  |
| 28 | Lampu navigasi wahana | jadi |  |
| 29 | Semburan mesin | jadi |  |
| 30 | Kabin terlihat dari luar | jadi |  |
| 31 | Kokpit hidup | jadi |  |
| 32 | Layar kiri: data sandar | jadi |  |
| 33 | Layar tengah: arah berth dan arah gerak | jadi |  |
| 34 | Layar kanan: mode | jadi |  |
| 35 | Kapal kargo CG-3 di berth 3 | jadi |  |
| 36 | Kapal tunda TG-1 | jadi |  |
| 37 | Shuttle terjadwal berth 2 | jadi |  |
| 38 | Wahana cadangan parkir berth 4 | jadi |  |
| 39 | Terminal spaceport kaca | jadi |  |
| 40 | Lantai terminal ditekuk silinder | jadi |  |
| 41 | Pintu terminal | jadi |  |
| 42 | Papan arah terminal | jadi |  |
| 43 | Papan nama gedung | jadi |  |
| 44 | Papan keberangkatan hidup | jadi |  |
| 45 | Gerbang B1 (perjalanan otomatis) | jadi |  |
| 46 | Layar pilih wahana di berth | jadi |  |
| 47 | Animasi naik lewat palka | jadi |  |
| 48 | Lepas sandar | jadi |  |
| 49 | Terbang bebas 6 derajat | jadi |  |
| 50 | Rem otomatis (X) | jadi |  |
| 51 | Batas tabrak stasiun | jadi |  |
| 52 | Sandar otomatis (E) | jadi |  |
| 53 | Panduan berth | jadi |  |
| 54 | Kamera kokpit | jadi |  |
| 55 | Kamera belakang (V) | jadi | tombol V menyala dua kali sampai 25 Desember, sudah dibetulkan |
| 56 | Prompt terbang dan sandar | jadi |  |
| 57 | Bunyi penjepit dermaga dan mesin wahana | jadi |  |
| 58 | Kafe trotoar | jadi |  |
| 59 | Lampu kafe malam | jadi |  |
| 60 | Lampu untaian plaza | jadi |  |
| 61 | Rak sepeda di halte trem | jadi |  |
| 62 | Bendera depan terminal | jadi |  |
| 63 | Umbul-umbul di tiang lampu | jadi |  |
| 64 | 4 desain bendera distrik | jadi |  |
| 65 | Layang-layang di taman | jadi |  |
| 66 | Jalan setapak taman melengkung | jadi | peta jalur web dipasang 25 Desember; sebelumnya salah ditandai jadi |
| 67 | Jalan setapak lurus lama | khusus web |  |
| 68 | Pejalan trotoar arteri | jadi |  |
| 69 | Pejalan trotoar jalan lokal | jadi |  |
| 70 | Menyeberang ikut lampu | jadi |  |
| 71 | Lajur, goyang, berhenti, menoleh etalase | jadi |  |
| 72 | Berpasangan | jadi |  |
| 73 | Pejalan taman | jadi |  |
| 74 | Pengunjung air mancur | jadi |  |
| 75 | Kelompok mengobrol di plaza | jadi |  |
| 76 | Orang duduk | jadi |  |
| 77 | Orang di terminal, pasar, halte trem | jadi |  |
| 78 | Kepadatan orang menurut jam | jadi |  |
| 79 | 13 karakter orang | jadi |  |
| 80 | 8 klip animasi | jadi |  |
| 81 | Model orang kotak lama | khusus web |  |
| 82 | Pejalan menyingkir dan mendorong pemain | jadi |  |
| 83 | Payung saat hujan | jadi |  |
| 84 | Berteduh saat hujan deras | jadi |  |
| 85 | Pilihan pejalan nyala / sedikit / mati | jadi |  |
| 86 | Pertandingan baseball | jadi |  |
| 87 | Kawanan burung terbang | jadi |  |
| 88 | Formasi V | jadi |  |
| 89 | Merpati plaza | jadi |  |
| 90 | Pilihan burung nyala / mati | jadi |  |
| 91 | Hujan Coriolis | jadi |  |
| 92 | Tanah basah dan genangan | jadi |  |
| 93 | Tempat terlindung hujan | jadi |  |
| 94 | Suara hujan mengikuti awan di atas | jadi | suara hujan dibangun ulang 25 Desember, menunggu telinga pemain |
| 95 | Angin menguat saat mendung | jadi |  |
| 96 | Air mancur Coriolis | jadi |  |
| 97 | Plakat air mancur | jadi |  |
| 98 | Label bantuan (`setLabText`) dan papan kolom | jadi |  |

## Bagian 7

| No | Fitur | Keadaan | Catatan |
|---|---|---|---|
| 1 | Air mancur: kolam batu | jadi |  |
| 2 | Air mancur: 9 semburan tetes | jadi |  |
| 3 | Air mancur: kolom air utuh | jadi |  |
| 4 | Air mancur: titik jatuh dan percik | jadi |  |
| 5 | Air mancur: riak, riak hujan, kaustik, dasar ubin | jadi |  |
| 6 | Air mancur: kabut | jadi |  |
| 7 | Air mancur: batas gambar | jadi |  |
| 8 | Plakat fakta air mancur | jadi |  |
| 9 | Titik pindah: air mancur, hutan | jadi |  |
| 10 | Siklus tanam gandum | jadi |  |
| 11 | Mesin panen | jadi |  |
| 12 | Traktor bajak dan semprot | jadi |  |
| 13 | Jam kerja mesin | jadi |  |
| 14 | Debu mesin | jadi |  |
| 15 | Hutan lebat: pakis dan semak | jadi |  |
| 16 | Hutan: kabut hijau | jadi |  |
| 17 | Preset jarak hutan, rumput, interior maya | jadi |  |
| 18 | Motor: model | jadi |  |
| 19 | Motor: naik, turun, parkir | jadi |  |
| 20 | Motor: gerak | jadi |  |
| 21 | Motor: roda depan, pengendara, standar | jadi |  |
| 22 | Motor: dial speedometer | jadi |  |
| 23 | Dasbor digital cadangan | khusus web |  |
| 24 | Motor dan mobil: lampu | jadi |  |
| 25 | Motor: suara mesin | jadi |  |
| 26 | Suara starter, klakson, benturan | jadi |  |
| 27 | Gerak kepala | jadi |  |
| 28 | Mengemudi mobil parkir | jadi |  |
| 29 | Mobil: fisika | jadi |  |
| 30 | Mobil: keluar dan parkir | jadi |  |
| 31 | Mobil: kabin | jadi |  |
| 32 | Mobil: spion asli | jadi |  |
| 33 | Mobil: hujan di kaca depan | jadi |  |
| 34 | Mobil: kamera belakang | jadi |  |
| 35 | Ekspres Skyway: rel layang | jadi |  |
| 36 | Ekspres: tabung kaca dan rusuk | jadi |  |
| 37 | Ekspres: lampu pemandu | jadi |  |
| 38 | Ekspres: tiga stasiun | jadi |  |
| 39 | Stasiun: pintu peron, lampu tekanan, papan nama | jadi |  |
| 40 | Stasiun: lift kaca | jadi |  |
| 41 | Pelataran dan parkir stasiun | jadi |  |
| 42 | Kereta Ekspres: badan | jadi |  |
| 43 | Kereta: interior | jadi |  |
| 44 | Kereta: pintu antargerbong | jadi |  |
| 45 | Kereta: kursi putar | jadi |  |
| 46 | Kereta: jalan sendiri | jadi |  |
| 47 | Kereta: perjalanan pemain | jadi |  |
| 48 | Layar pilih tujuan stasiun | jadi |  |
| 49 | Berjalan di lift, peron, kabin | jadi |  |
| 50 | Duduk di bangku peron | jadi |  |
| 51 | Kamera rel | jadi |  |
| 52 | Kamera miring mengikuti berat | jadi |  |
| 53 | Tahan Shift = waktu 5x | jadi |  |
| 54 | HUD perjalanan | jadi |  |
| 55 | Label AR di kaca kereta | jadi |  |
| 56 | Suara kereta | jadi |  |
| 57 | Lonceng tiba | jadi |  |
| 58 | Lingkar Nol-G: rel keliling | jadi |  |
| 59 | Lingkar: dua stasiun | jadi |  |
| 60 | Lingkar: kapsul | jadi |  |
| 61 | Lingkar: gerak melawan putaran | jadi |  |
| 62 | Lingkar: tiga pilihan jalan | jadi |  |
| 63 | Lingkar: gantungan mengikuti berat | jadi |  |
| 64 | Lepas sabuk dan melayang | jadi |  |
| 65 | Penumpang rel | jadi |  |
| 66 | Paspor dan fakta rel | jadi |  |
| 67 | Peta M: jalur rel | jadi |  |
| 68 | Bus kota: jalur dan bus | jadi |  |
| 69 | Bus: nama halte | jadi |  |
| 70 | Bus: model detail | jadi |  |
| 71 | Bus: pintu, roda, sopir, layar rute | jadi |  |
| 72 | Bus: naik, duduk, turun | jadi |  |
| 73 | Bus: pintu ditahan | jadi |  |
| 74 | Bus: papan kedatangan | jadi |  |
| 75 | Bus: berat terasa | jadi |  |
| 76 | Bus: kamera luar | jadi |  |
| 77 | Penunggu halte dan penumpang bus | jadi |  |
| 78 | Sakelar alamat URL | khusus web |  |
| 79 | Topeng TAA, mirror clear color, base64 motor | khusus web |  |

## Bagian 8

| No | Fitur | Keadaan | Catatan |
|---|---|---|---|
| 1 | Penumpang bus naik dan turun di halte | jadi |  |
| 2 | Pose penumpang bus | jadi |  |
| 3 | Bus bergerak di peta | jadi |  |
| 4 | Nama halte di peta | jadi |  |
| 5 | Klik halte = pindah ke halte | jadi |  |
| 6 | Kartu fakta dan 2 cap bus | jadi |  |
| 7 | Gedung apartemen pemain, 8 lantai | jadi |  |
| 8 | Rumah tapak pemain bergarasi | jadi |  |
| 9 | Atap limas genteng rumah tapak | jadi |  |
| 10 | Jalan garasi, jalan setapak, teras | jadi |  |
| 11 | Lobi apartemen | jadi |  |
| 12 | Pintu geser otomatis (11 daun) | jadi |  |
| 13 | Lift apartemen | jadi |  |
| 14 | Panggil lift dan pindah lantai | jadi |  |
| 15 | Pintu garasi gulung | jadi |  |
| 16 | Unit apartemen: tata ruang | jadi |  |
| 17 | Rumah tapak: tata ruang | jadi |  |
| 18 | Tabrakan dalam rumah | jadi |  |
| 19 | Lantai rumah rata di dalam silinder | jadi |  |
| 20 | Perabot: sofa, meja kopi, TV, rak buku, lampu lantai, karpet | jadi |  |
| 21 | Dapur, kulkas, pulau, kursi bar, lampu gantung, meja makan | jadi |  |
| 22 | Kamar: ranjang, nakas, lemari, meja kerja | jadi |  |
| 23 | Kamar mandi: wastafel, kloset, pancuran | jadi |  |
| 24 | Garasi: rak kardus; teras dan balkon: meja bundar + 2 kursi | jadi |  |
| 25 | Detail ruangan 39e | jadi |  |
| 26 | Detail luar apartemen | jadi |  |
| 27 | Detail luar rumah tapak | jadi |  |
| 28 | Kelompok orang dan merpati plaza dipindah ke depan lobi | jadi |  |
| 29 | Duduk di sofa, kursi, kursi bar | jadi |  |
| 30 | Rebahan di sofa | jadi |  |
| 31 | Berbaring di ranjang | jadi |  |
| 32 | Tidur sampai pagi | jadi |  |
| 33 | Berdiri dari duduk | jadi |  |
| 34 | Duduk di bangku umum | jadi |  |
| 35 | Duduk di bibir air mancur | jadi |  |
| 36 | Lampu rumah dan saklar | jadi |  |
| 37 | Pelat saklar di dinding | jadi |  |
| 38 | Tirai buka / tutup | jadi |  |
| 39 | TV: nyala, 4 saluran, mati | jadi |  |
| 40 | TV 1 "Kabar Stasiun" | jadi |  |
| 41 | TV 2 "Kamera luar" | jadi |  |
| 42 | TV 3 "Radio Copper" | jadi |  |
| 43 | Suara TV memudar dengan jarak dan dinding | jadi |  |
| 44 | TV 4 YouTube | jadi |  |
| 45 | Panel link YouTube | jadi |  |
| 46 | Masak | jadi |  |
| 47 | Panci bergetar, piring di meja makan | jadi |  |
| 48 | Uap masak | jadi |  |
| 49 | Suara desis masak | jadi |  |
| 50 | Makan | jadi |  |
| 51 | Kulkas: pintu berengsel, lampu dalam, fakta Coriolis 5 mm | jadi |  |
| 52 | Keran wastafel | jadi |  |
| 53 | Pancuran | jadi |  |
| 54 | Siram toilet | jadi |  |
| 55 | Simpan keadaan rumah | jadi |  |
| 56 | Penanda peta dan pintasan rumah | jadi |  |
| 57 | Cap paspor "Pulang ke rumah" | jadi |  |
| 58 | Bayangan hanya untuk instance dalam kotak cahaya | khusus web |  |
| 59 | Penggabungan mesh per bahan dan cull 120 m | jadi |  |
| 60 | Cahaya stasiun dipasang ke semua bahan | jadi |  |
| 61 | Mode foto bebas (tombol Foto; F = jenis terakhir, bawaan rangefinder) | jadi |  |
| 62 | Simpan PNG | jadi |  |
| 63 | Kamera rangefinder (F) | jadi |  |
| 64 | Jendela bidik, live view, patch rangefinder, autofocus | jadi |  |
| 65 | Foto eksposur panjang subframe | jadi |  |
| 66 | Rekam video kamera | khusus web |  |
| 67 | Tur sinematik (Y), 22 titik | jadi |  |
| 68 | Tur: Spasi lewati, Y / Esc berhenti, posisi dan cuaca dikembalikan | jadi |  |
| 69 | Tur: lempar bola 80 m/s dikejar kamera, bunyi pukulan kayu dan kaca pecah | jadi |  |
| 70 | Tur: motor otomatis ke New York lalu mengerem | jadi |  |
| 71 | Tur: mengejar kawanan burung | jadi |  |
| 72 | Tur: gerhana, pagi berkabut, keluar lewat celah Skyway | jadi |  |
| 73 | Gamepad lengkap | jadi |  |
| 74 | Getar gamepad | jadi |  |
| 75 | Paspor: cek cap dan kartu | jadi |  |
| 76 | Urutan simulasi dunia | jadi |  |
| 77 | Air akuaduk Skyway mengalir | jadi |  |
| 78 | Pantulan kaca gedung dari probe | jadi |  |
| 79 | Urutan gambar frame | jadi |  |
| 80 | Impostor pohon, hujan kaca mobil, spion mobil dalam loop | jadi |  |
| 81 | Peta cahaya sekitar (bake) | jadi |  |
| 82 | Pemanasan shader dan bilah muat | jadi |  |
| 83 | Pilih kualitas: Ultra, Tinggi, Sedang, Rendah, Hemat + otomatis | jadi |  |
| 84 | Pilih wahana di layar awal | jadi |  |
| 85 | Pilih planet Saturnus / Jupiter, resolusi peta Jupiter | jadi |  |
| 86 | Bahasa Indonesia / Inggris | jadi |  |
| 87 | Pesan galat, diagnosa `?off=`, pengukur GPU, hook `__station` | khusus web |  |
| 88 | Mode VR | jadi | docs/app/vr.md; mutu bawaan Rendah |
| 89 | Menu VR | jadi | ditambah setelan kenyamanan |
