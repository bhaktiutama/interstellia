# Aset distrik Rumah Cooper

Semua bentuk dibuat dengan Blender (modul `bpy` 5.3.1) lewat skrip di sini, tanpa foto dan tanpa aset pihak lain. Tekstur dihitung dari nol dengan numpy. Berkas `.blend` hasilnya ada di `game/blender/distrik_cooper/`.

| Skrip | Isi |
| --- | --- |
| `tekstur.py` | 16 bahan PBR bangunan: kayu cat, kayu tua, seng, bata, batu, plester, dan lainnya |
| `tekstur_jalan.py` | Kerikil, tanah padat, aspal, beton |
| `rangka.py` | Alat susun: bidang dengan UV meter, UV kedua, bevel, tiga tingkat detail |
| `rumah_cooper.py`, `lumbung.py`, `silo.py`, `truk.py`, `plakat.py` | Bentuk tiap aset |
| `jadi.py` | Memanggang cahaya dan kotoran, lalu mengekspor glb dan blend |
| `ranting.py`, `pohon.py`, `tanaman.py` | Lembar daun, sembilan bentuk pohon, rumput, jagung |
| `tulisan_plakat.py` | Huruf timbul plakat |

Contoh (Python 3.11 ke atas dengan bpy, numpy, scipy, Pillow):

```
python -I tekstur.py <folder>
python -I tekstur_jalan.py <folder>
python -I jadi.py rumah_cooper <folder> --topeng 4096 --cahaya 2048 --sampel 64
```

Segitiga per tingkat detail (dekat / sedang / jauh): rumah 101 ribu / 37 ribu / 4,4 ribu; lumbung 16 ribu / 4,8 ribu / 2,3 ribu; silo 27 ribu / 3,4 ribu / 0,5 ribu; truk 28 ribu / 7,9 ribu / 0,5 ribu; pohon 7 sampai 11 ribu / 0,6 sampai 1,4 ribu / kartu bergambar.
