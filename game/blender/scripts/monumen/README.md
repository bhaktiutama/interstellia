# Bangunan umum dan lapak pasar

| Berkas | Hasil |
| --- | --- |
| `monumen.py` | `utsmani`, `maroko`, `saudi` (masjid), `gereja`, `balai`, `balai_kubah`, `pasar` (atap gedung pasar), masing-masing satu `.glb` dengan 2 tingkat detail |
| `lapak.py` | `lapak_sayur`, `lapak_buah`, `lapak_roti`, `lapak_bunga`, `lapak_barang` |

Tapak, tinggi badan, letak menara, dan tinggi puncak kubah mengikuti versi web (index.html bagian 15e, 16c, 16d). Bentuk di dalam ukuran itu dibuat ulang: lengkung, kolom beralur, mukarnas, balkon, kisi, alem, jam menara.

```
python -I monumen.py <folder> [nama ...]     beberapa nama bisa dijalankan berdampingan
python -I lapak.py <folder> [nama ...]
```

Salin `.glb` ke `game/godot/assets/monumen/`. Penempatan ada di `game/godot/scripts/monumen.gd`: letak dibaca dari data gedung gaya 7 dan 8 serta kotak tabrakan lapak di `peta.bin`, lalu bentuk polos dari web disembunyikan saat peta dimuat.
Bahan: `shaders/monumen.gdshader` (batu, plester, timbal, genteng, sabak, keramik berpola) dan `shaders/perabot.gdshader` (lapak).
