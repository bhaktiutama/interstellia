# Yang ditambahkan di luar versi web

Peta, tata letak, nama, dan fitur silinder Cooper mengikuti versi web. Daftar ini memuat semua yang tidak ada di sana. Tidak ada benda versi web
yang dipindah atau dibuang karenanya.

| Tambahan | Tempat | Cara mematikan |
| --- | --- | --- |
| Isi halaman, taman, lapangan, parkir, kios, pohon | 2.896 rumah dan petak kosong, daftarnya di `isian-kota.md` | hapus `game/godot/data/isian.bin` |
| Pengunjung duduk, mengobrol, dan berjalan | Alun-alun New York | hapus baris `alun_orang` di `main.gd` |
| Lampu taman dan lampu lapak | Alun-alun New York dan Pasar New York | hapus baris `lampu_lapak` di `main.gd` |
| Lampu merah di puncak menara | gedung di atas 90 m | `mahkota.gd` |
| Robot panen berwujud | petak tani, setelah dibeli di kotak kendali | `robot_panen.gd` |
| Lampu kerja bertiang tiga | petak tani, menyala malam | `ladang_tani.gd` |
| Palawija ikut menyingkir dari mobil | ladang di luar jagung | `tanaman.gdshaderinc` |
| Kunang-kunang malam hari, kupu-kupu dan serbuk siang hari | padang, taman, dan ladang | `serangga.gd` |
| Alat ukur kelancaran (F3, F4) | di mana saja | tidak berjalan sebelum ditekan |
| Pilihan TAA dan mutu Ultra | Setelan | Setelan |
| Setelan kenyamanan headset | menu VR | menu VR |
| Nama jalan di papan tiang lampu lalu lintas (AVE 1 sampai 26, ST 1 sampai 10) | arteri kota | `papan_jalan` di `perabot_kota.gd` |
| Cahaya etalase toko di trotoar malam hari | kota | baris `tumpah_toko` di `tanah.gdshader` |
| Kendali pesawat gaya gim pesawat: W S A D Q E menerbangkan, gas bertahan, mouse hanya melihat, sandar otomatis (G) dari 2 km, penunjuk di layar | sekitar dermaga | `kendali-pesawat.md`; versi web memakai gerak Newton murni |
| Laju dipangkas dan merapat sendiri dekat sandaran | dermaga | `_terbang` di `pelabuhan.gd` |
| Suara langkah buatan sendiri, 10 ragam jalan dan 10 ragam lari untuk enam permukaan | di mana saja | Setelan "Langkah kaki" |
| Panjang langkah tumbuh bersama laju (lari 3,0 langkah per detik, dulu 3,8) | jalan kaki | `_kepala` di `player.gd` |
| Mutu awal dipilih menurut kartu grafis, naik sendiri bila longgar | Setelan | "Turun otomatis bila berat" |
| Semua toko bisa dimasuki dan barangnya bisa diambil (gratis) | kota | `toko-bisa-dimasuki.md` |
| Sudut pandang bisa dipilih, 55 sampai 90 derajat tegak (bawaan 70) | Setelan | "Sudut pandang" |
| Lampu di bibir kolam air mancur dan di bawah atap halte trem menerangi lantainya | New York, 8 halte trem | `lampu_lapak.gd` |
| Pengunjung alun-alun ditambah sampai 56 orang (dulu 34) | alun-alun kota | `n` di `alun_orang.gd` |
| Putaran bertani: tidur, uang, antar panen, beli benih, penunjuk langkah | Rumah Cooper, ladang, toko GROCER tepi New York | `putaran-harian.md`; penunjuk di Setelan |
| Usaha antar panen: lahan sewa, kotak, pikap, buku usaha, empat tanaman | tepi ladang jagung sebelah halaman | `putaran-harian.md`; papan LOT 1 sampai 4 |
| Dua pikap bersopir milik pemain di antara lalu lintas | halaman Rumah Cooper, jalan trem | `armada.gd` |
| Papan beli, penerima, dan tumpukan kotak di dua pasar; papan nama Harvest Mill di satu gudang | New York Market, Nile Park Farmers Market, gudang utilitas di s 42,6 za 6.673 | `titik_jual.gd`, `putaran-harian.md` |
| Ranjang, nakas, dan karpet di dalam Rumah Cooper | Rumah Cooper | `_pasang_ranjang` di `hari_tani.gd` |
| Penjaga, rak benih, serta peti jagung dan papan tulis di trotoar | satu toko GROCER | `_isi_toko` di `hari_tani.gd` |
| Lapak di etalase toko sudut dan toko pendek punya punggung bila dilihat dari dalam, buahnya lebih bulat | semua toko sudut | `belakang_e` di `toko_isi.gd` |
| Semua papan nama, label, dan nama tempat berbahasa Inggris | di mana saja | `tulisan-inggris.md` |
| Badan dan helm pengendara motor, terlihat dari kamera luar | motor | `LAPIS_BADAN` di `motor.gd` |
| Satu kawasan New York bergaya cyberpunk (sekitar s -121, za 375): dinding, papan neon, layar iklan, perabot jalan, uap, drone, hologram | dua blok di barat jalan trem | `kawasan-new-york.md`; letak jalan, bangunan, toko, dan halte sama |
| Benda baru di kawasan itu yang bisa ditabrak: mesin jual, trafo, sampah, tiang informasi | trotoar kawasan cyberpunk | `_susun_cyber` di `kawasan.gd` |
| Pantulan jalan basah pecah halus menurut butir aspal, dulu berpita lurus | semua jalan saat basah | `pantulan_lunak` di `basah.gdshaderinc` |
| Satu kawasan New York bergaya modern future (sekitar s 362, za 375): dinding, atap hijau, tanaman, pohon surya, bangku, jembatan taman, wahana pengantar, kawanan cahaya | blok timur | `kawasan-new-york.md`; letak jalan, bangunan, toko, dan halte sama |
| Orang di jalan kecil kedua kawasan, sampai 110 di sekitar pemain | dua kawasan New York | `kawasan_orang.gd` |
| Butir hujan diterangi papan neon | kawasan cyberpunk | `hujan.gdshader` |
| Hujan, suaranya, percik, payung, dan jalan basah hanya di bawah awan yang lebat, tepinya landai; di versi web suara dan basahnya merata di seluruh stasiun | semua tempat | `hujan.gd`, `awan_basah.gdshader` |
| Satu gugus awan hujan tumbuh di atas pemain saat cuaca Mendung dipilih, lalu hanyut seperti awan lain | tempat pemain saat memilih | `awan_hujan` di `awan.gd` |
| Percik di tanah dan tirai hujan di kejauhan | daerah yang sedang hujan | `percik.gdshader`, `udara.gdshader` |
| Bintang terang memanjang searah gerak pandangan, bintang redup lebih terang | semua jendela | `langit.gdshader`, `st_gerak` |
| Tinggi 684 bangunan dan warna 1.069 bangunan di batas rumah, toko, gedung, dan menara digeser supaya kotanya berubah berangsur | pinggiran New York | `peralihan.gd`, `peralihan-kota.md`; letak, lebar, jenis, dan toko tidak berubah |
| 2.843 mobil parkir di tepi jalan depan rumah, bisa dikemudikan; di versi web mobil parkir hanya ada di New York | semua distrik di luar inti kota | `mobil_rumah.gd`, letaknya dipanggang oleh `tests/mobil_rumah_panggang.tscn` |
| Lobi dan kantor 3D di 287 dari 308 gedung berlobi, dengan pintu otomatis, lift, dan orang; 48 menara kaca mendapat lobi setinggi 4,6 m di kakinya (dulu dindingnya langsung ke trotoar) | New York, kawasan cyberpunk, kawasan modern future | `gedung-bisa-dimasuki.md`, `gedung_dalam.gd` |
| Kegiatan di delapan alun-alun: truk makanan, konser kecil, catur, tai chi, lantai tari, pelukis, lapak buku, gerobak bunga dan es, pasar malam | alun-alun New York | `gedung-bisa-dimasuki.md`; hapus baris `Plaza.susun` di `kawasan.gd` |
| Ruang di bawah Skyway: lift kaca di tepi Skyway ke empat dek (rekreasi, hunian, penelitian, terminal kapal), jembatan menyeberangi lubang, dua kapal bersandar | dinding lubang Skyway, za 1.372 sampai 1.444 m; tanda S di peta | `dek-bawah-skyway.md`, `dek_skyway.gd`; hapus `dek.pasang` di `main.gd` supaya kembali menjadi gambar |
| Beberapa hal kecil yang tidak ditulis di sini | di mana saja | berkas berawalan SPOILER |
