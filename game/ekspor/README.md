# Ekspor peta dari versi web

Peta game diambil dari versi three.js yang dijalankan, bukan ditulis ulang, supaya semua hasil acaknya sama.

| Berkas | Isi |
| --- | --- |
| `peramban.py` | Menjalankan halaman web di WebKitGTK tanpa layar dan membuka `window.__ev` (akses ke isi modul) |
| `ev.sh` | Mengirim JS ke halaman itu dan mencetak hasilnya |
| `bendera.js` | Letak bendera terminal dan umbul-umbul tiang lampu |
| `shot.js` | Foto dari titik SPOTS, untuk pembanding dengan Godot |
| `ekstrak.mjs` | Menjalankan generator tata kota di Node (BUILD, ladang, jalan, kolisi) |
| `ekspor_peta.js` | Mengambil tanah, bangunan, pohon, perabot, dan kolisi dari halaman web yang berjalan |
| `olah_peta.py` | Mengubah hasil ekspor menjadi `game/godot/data/peta.bin` |
