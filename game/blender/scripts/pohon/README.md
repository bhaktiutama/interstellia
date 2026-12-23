# Pohon

21 jenis pohon peta web, dibuat ulang dengan daun satu per satu. Acuan ukuran dan bentuk aslinya: `docs/app/acuan-pohon.md`.

| Langkah | Perintah | Hasil |
| --- | --- | --- |
| 1 | `python -I daun.py <kerja> <jenis ...>` | Gambar helai daun, jarum, dan bunga |
| 2 | `python -I kulit.py <kerja>/kl` | 16 lapis kulit batang |
| 3 | `python -I bangun.py <kerja> <kerja>/h <jenis>` | Satu model: 1 sampai 5 menit per jenis; akhiran `_b` = pohon besar |
| 4 | `python -I pasang.py <kerja>/kl <kerja>/h ../../../godot/assets/pohon` | WebP, `.bin`, dan gambar jauh gabungan |

`ranting.py` menyusun daun pada ranting, `tumbuh.py` menumbuhkan batang dan cabang di dalam amplop tajuk versi web.
Tingkat detail di game (`scripts/pohon_nyata.gd`): helai daun sungguhan sampai sekitar 5 m, kartu ranting sampai sekitar 20 m, kartu dahan sampai 78 m, lalu gambar 8 x 8 arah pandang.
