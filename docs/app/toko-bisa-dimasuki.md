# Toko yang bisa dimasuki dan barangnya

Permintaan 30 Desember 2026: semua toko bisa dimasuki, toko yang masih gambar menjadi 3D, dan bisa mengambil barang (gratis dulu).

## Denah
- 13.922 muka toko di seluruh stasiun tidak tertutup gedung sebelah. 13.838 (99,4%) punya ruangan sungguhan; sebelumnya 8.034.
- `TokoIsi.denah()` membagi lantai dasar tiap gedung: dua muka yang bertemu di pojok menjadi satu toko sudut berkaca dua sisi, sisanya sedalam 6 m atau lebih pendek kalau gedungnya sempit. Tidak ada dua ruangan yang bertumpuk.
- 33 ruangan dari Blender: 11 jenis x 3 bentuk (6 m, pendek 3,4 m, sudut 4,2 x 4,2 m). Skrip `game/blender/scripts/kota/toko_nyata.py` dan `toko_ragam.py`. Cahaya dipanggang Cycles.
- 84 yang belum: gedung selebar 4 sampai 5 m yang tokonya di dua sisi sekaligus; ruangannya habis dipakai sisi pertama. Tetap gambar berkedalaman.

## Yang berubah dari peta web
- Letak, jumlah, dan ukuran toko tetap. Muka samping di pojok gedung kini memakai nama, warna, dan bentuk toko di muka depannya, karena keduanya satu toko. Nama yang lama di muka samping itu tidak dipakai lagi.

## Masuk
- `belanja.gd`: pintu terbuka saat didekati, langkah di dalam dihitung di kerangka toko itu sendiri dari petak 10 cm ("halang" di `Toko.json`), jadi kota tidak menanggung tabrakan fisika tambahan. Sama untuk keyboard, gamepad, dan headset.
- Yang hanya terlihat dari dalam (punggung meja, sisi dalam muka toko) dipasang saat pemain masuk, jadi jalan tidak menanggungnya.
- Toko yang tutup di malam hari menyalakan lampunya saat ada yang masuk.

## Barang
- `Belanja.BARANG`: id -> nama, harga (sekarang 0), rupa di tangan. 32 barang, 18 model. Isi rak yang sama berarti barang yang berbeda di tiap jenis toko (`ARTI`).
- E mengambil barang yang sedang dilihat, masuk `GameState.tas` dan ikut tersimpan. Di kasir, E membacakan isi tas.
- Sistem uang nanti: isi kolom harga dan ganti `bisa_bayar()`.

## Uji
`tests/uji_toko.tscn`: denah seluruh kota, masuk dan keluar lewat tiap gabungan bentuk, jenis, dan pintu, 900 langkah acak tanpa menembus dinding, dan mengambil barang.
