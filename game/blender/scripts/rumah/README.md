# Rumah, garasi, dan halaman

| Berkas | Hasil |
| --- | --- |
| `tekstur_rumah.py` | `T_Rumah_Dasar.webp`, `T_Rumah_Rinci.webp`: papan, sirap, papan tegak, aspal, sabak, seng, genteng, pelat gudang |
| `modul_rumah.py` | `Rumah.glb`: petak dinding berjendela, pintu, garasi, papan sudut, fondasi, lisplang, bubungan, cerobong; `--lembar` memotret muka modul untuk rumah jauh (`T_Rumah_Modul_*.webp`, sekitar 20 menit) |
| `halaman.py` | `Halaman.glb`: beranda, kanopi, pergola, dek, perabot halaman, talang, kotak surat |

```
python -I tekstur_rumah.py <folder>
python -I modul_rumah.py <folder> --lembar
python -I halaman.py <folder>
```

Salin hasilnya ke `game/godot/assets/rumah/`. Rumah dekat (62 m) disusun `scripts/rumah_dekat.gd` dari modul itu di atas kotak rumah versi web; yang jauh digambar `shaders/gedung.gdshader` dari lembar foto modul yang sama, jadi jendela dan pintunya tidak berpindah saat didekati.
