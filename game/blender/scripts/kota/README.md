# Aset kota (New York)

| Skrip | Hasil |
| --- | --- |
| `tekstur_kota.py` | `T_Kota_Dasar.webp`, `T_Kota_Rinci.webp`: bata, gamping, plester, logam, atap, trotoar, granit, terakota |
| `modul.py` | `Modul.glb`: 21 bagian muka gedung (jendela, muka toko, lobi, lis, balkon), 2 tingkat detail; dengan `--semua` juga gambar untuk gedung jauh |
| `ruang.py` | `T_Ruang.webp`: 24 isi ruangan di balik kaca |
| `tulisan_kota.py` | `T_Papan.png`: 32 kata papan nama |
| `perabot.py` | `Perabot.glb`: lampu, bangku, hidran, sinyal, tangga darurat, AC, tenda, dan lainnya |
| `mobil.py` | `Mobil.glb`: 5 mobil parkir dan lampu taksi, 4 tingkat detail |
| `alunalun.py` | `Trotoar.glb` (24 blok) dan `AirMancur.glb` |
| `peta_hijau.py` | `data/hijau.bin`: petak yang berisi rumput, supaya rumput tidak diproses di kota |
| `benda.py` | Alat bantu bentuk dan pemanggangan AO |

```
python tekstur_kota.py <hasil>
python -I modul.py <hasil> --semua
python -I ruang.py <hasil>
python tulisan_kota.py <hasil>
python -I perabot.py <hasil>
python -I mobil.py <hasil>
python -I alunalun.py <hasil>
```

Lalu salin `.glb`, `.webp`, dan `.png` ke `game/godot/assets/kota/`, `.blend` ke `game/blender/kota/`.

Gedungnya tidak disimpan sebagai model utuh. `scripts/kota_dekat.gd` menyusunnya dari modul di atas kotak bangunan versi web, dan `shaders/gedung.gdshader` menggambar gedung jauh dari lembar modul yang sama. Aturan tata letaknya ditulis dua kali dan harus sama: `tata()` di `shaders/fasad.gdshaderinc` dan di `kota_dekat.gd`.

Segitiga per tingkat: jendela 342 sampai 558 / 146 sampai 210, muka toko sekitar 950 / 250, mobil 13 ribu / 6,8 ribu / 1,6 ribu / 0,35 ribu. Ukuran acuan: `docs/app/acuan-kota.md`.
