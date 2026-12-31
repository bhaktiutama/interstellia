# Peralihan antarjenis bangunan

Permintaan Bhakti 1 Januari 2027: perubahan dari rumah ke toko, gedung, dan gedung tinggi dibuat "blended, natural".

Di versi web tiap blok besar berisi satu jenis bangunan. Akibatnya rumah setinggi 8 m berhadapan dengan toko 16 sampai 25 m, dan menara 100 m berdiri di samping
deretan rendah. `scripts/peralihan.gd` menggeser tinggi dan warna bangunan di sekitar batas itu sebelum peta digambar.

| Bangunan | Yang berubah |
| --- | --- |
| Rumah deret di dekat kota | sebagian bercat bata seperti tokonya; tingginya tetap |
| Toko dan gedung sedang di dekat rumah | lebih rendah, 3 sampai 4 lantai, sebagian bercat krem seperti rumahnya |
| Toko dan gedung sedang di dekat menara | lebih tinggi, 6 sampai 9 lantai |
| Menara yang berdiri di lingkungan rendah | paling banyak 50 persen lebih rendah |

Aturannya:

- Tinggi tujuan dihitung dari rata-rata bangunan dalam 118 m, dengan undian tetap per bangunan supaya tidak seragam.
- Letak, lebar, jenis, dan toko di lantai dasar tidak berubah. Rumah juga tidak berubah tinggi, karena talang dan cerobongnya menempel pada ukuran itu.
- Inti kota yang rapat, kedua kawasan bergaya khusus, dan tempat yang dikenal (menara ikon, apartemen pemain, rumah sakit, toko GROCER, pasar) tidak disentuh.
- Tinggi berubah selantai penuh, jadi barisan jendela tetap utuh sampai atap.
- Benda atap, termasuk atap hijau yang menyatu di geometri peta (`data/peralihan_dasar.bin`), ikut naik atau turun. Benda dinding yang berada di atas atap baru dilepas. Kotak tabrakan disesuaikan.

Ini satu-satunya tempat di peta yang tingginya berbeda dari versi web. Untuk kembali ke versi web, hapus panggilan `Peralihan.terapkan` di `peta.gd`.

Jumlahnya: 639 bangunan sedang dan 46 menara berganti tinggi (434 naik, 251 turun), 1.069 berganti cat, 210 benda dinding dilepas karena berada di atas atap baru.
Pasangan tetangga dengan beda tinggi mencolok turun dari 1.360 menjadi 1.166; sisanya sebagian besar di inti kota yang memang rapat dengan menara.

Hasil hitungannya disimpan di `data/peralihan.bin` supaya memuat peta tidak lebih lama (158 ms, tanpa berkas itu 1,4 detik di mesin uji). Sesudah aturannya berubah:
`godot --headless --path game/godot res://tests/peralihan_panggang.tscn`. Uji: `tests/uji_peralihan.tscn`.
