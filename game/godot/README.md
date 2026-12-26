# Interstellia, proyek Godot

Copper Corn Station berukuran asli (radius 1.000 m, panjang 8.000 m) dengan seluruh peta dari versi web. Distrik Rumah Cooper, gedung, rumah, gudang, bangunan umum, dan semua pohon memakai aset Blender rinci; stasiun kereta, halte, dan rumah pemain masih model sederhana. Pemain berjalan di lantai melengkung dengan gravitasi putaran. Bertani di tiga petak di tepi ladang jagung asli, sebelah halaman Rumah Cooper; untuk itu jagung di lahan 4,9 x 8,2 m dibuka (di web penuh jagung). KS-07S masih diparkir sementara di halaman itu.

## Membuka

1. Pasang Godot 4 versi stabil terbaru, edisi standar (bukan .NET), dari godotengine.org.
2. Di Project Manager: Import, pilih `game/godot/project.godot`.
3. Godot mengimpor `.glb` di `assets/` otomatis, lalu tekan F5 (Run).

Status (23 Des 2026): dijalankan di Godot 4.8 stable di lingkungan cloud tanpa GPU sungguhan. `uji_alur` (tanam sampai ekspedisi) 20 dari 20 lolos, `uji_jalan` (peta, tinggi tanah, jalan, lompat, tabrakan, masuk rumah, ladang) 20 dari 20 lolos, `uji_kota` (gedung, trotoar, kolam, perabot) 9 dari 9 lolos, `uji_motor` (gerak, rem, tabrakan, air, jembatan, naik dan turun) 18 dari 18 lolos, `uji_mobil` (enam jenis mobil parkir, gerak, tabrakan, ditinggal di tempat baru) 26 dari 26 lolos. Belum diuji: kontrol mouse dan keyboard oleh orang, suara, performa di GTX 1060. Yang sudah dan belum sama dengan web: tabel di akhir `docs/app/inventaris-fitur-web.md`.

Uji ulang:

```
godot --headless --path game/godot res://tests/uji_alur.tscn
godot --headless --path game/godot res://tests/uji_jalan.tscn
godot --headless --path game/godot res://tests/uji_kota.tscn
godot --headless --path game/godot --fixed-fps 60 res://tests/uji_motor.tscn
godot --headless --path game/godot --fixed-fps 60 res://tests/uji_mobil.tscn
```

Screenshot dari titik kamera yang sama dengan web (butuh layar atau Xvfb): `tests/foto_peta.tscn`, argumennya di awal `tests/foto_peta.gd`. Foto pohon satu per satu: `tests/foto_pohon.tscn`. Rincian beban adegan per kelompok: `tests/ukur_beban.tscn`.

## Tombol

| Tombol | Fungsi |
| --- | --- |
| W A S D, Shift, Spasi | Jalan, lari, lompat |
| C | Naik dan turun motor; motor datang ke tempat pemain bila jauh |
| Di atas motor | W gas, S rem lalu mundur pelan, A / D belok, Shift laju tinggi (sampai sekitar 150 km/jam), Spasi klakson, mouse menoleh |
| E di dekat mobil parkir | Kemudikan mobil itu (dalam 2,8 m, menghadapnya) |
| Di dalam mobil | W gas, S rem lalu mundur, A / D setir, Shift sport, Spasi klakson, V kamera belakang, E atau C keluar, mouse menoleh |
| X | Lari cepat 50 m/s, untuk menjelajah |
| 0 sampai 9 | Pindah tempat: 1 Rumah Cooper, 2 puncak bukit, 3 jagung, 4 gandum, 5 Skyway, 6 lapangan bisbol, 7 New York, 8 spaceport, 9 air mancur, 0 hutan |
| Mouse | Melihat (klik untuk menangkap mouse, Esc melepas) |
| E | Aksi pada yang dilihat: tanam, siram, panen, bersihkan, beli upgrade, ganti tujuan ekspedisi |
| G | Irigasi otomatis petak ON / OFF; di dekat KS-07S: berangkat ekspedisi |
| T | Waktu stasiun 1x / 60x |
| F5 / F9 | Simpan / muat |

## Isi

| Berkas | Isi |
| --- | --- |
| `scripts/game_state.gd` | Waktu stasiun (1 hari = 10 menit nyata), inventaris, ekspedisi dan dilatasi waktu, upgrade, simpan / muat |
| `scripts/ladang_tani.gd` | Letak lahan pemain, petak, tangki, kotak kendali, peti panen |
| `scripts/plot.gd` | Petak: tahap tumbuh, air, layu, busuk, irigasi, robot panen |
| `scripts/stasiun.gd` | Ukuran silinder, koordinat, gravitasi putaran |
| `scripts/peta.gd` | Memuat `data/peta.bin`, menyusun peta per sel, tabrakan, tinggi tanah |
| `scripts/distrik_cooper.gd` | Rumah, lumbung, silo, truk, plakat: letak, tingkat detail, lantai, lampu malam |
| `scripts/kota_dekat.gd` | Gedung kota di seluruh stasiun: menyusun muka gedung dari modul di sekitar pemain; trotoar 15 cm dan air mancur di pusat New York |
| `scripts/rumah_dekat.gd` | 11.700 rumah dan garasi: dinding, jendela, pintu, atap, dan cerobong dari modul di sekitar pemain |
| `scripts/gudang_dekat.gd` | Gudang, tangki, dan hanggar kompleks utilitas dan spaceport |
| `scripts/monumen.gd` | Masjid, gereja, balai distrik, atap pasar, lapak, lumbung, dan silo rumah tani |
| `scripts/pohon_nyata.gd` | 21.910 pohon: daun satu per satu di dekat kamera, versi ringan menurut jarak dan kelebatan hutan |
| `scripts/warna_daun.gd` | Warna daun tiap jenis pohon: hijau, musim gugur, muka bawah, tembus cahaya |
| `scripts/perabot_kota.gd` | Perabot jalan dan mobil parkir, tingkat detail menurut jarak |
| `shaders/fasad.gdshaderinc` | Tata letak jendela, bahan, kaca, isi ruangan, papan nama; dipakai gedung dekat dan jauh |
| `scripts/motor.gd` | Motor pribadi: gerak, gigi, miring, suspensi, kamera pengendara, lengan, lampu, suara |
| `scripts/mobil.gd`, `scripts/mobil_aset.gd` | Mobil parkir yang dikemudikan: gerak, kabin, spion hidup, kamera belakang, lampu, suara; pembaca model mobil |
| `scripts/tumbuhan.gd` | Rumput dan jagung di sekitar pemain; helai ditempatkan di shader dari peta lahan dan ladang |
| `shaders/tanah.gdshader` | Tanah, ladang, jalan tanah, aspal, beton, air |
| `scripts/waktu_cahaya.gd` | Siang, malam, dan cahaya garis matahari |
| `scripts/player.gd` | Pemain orang pertama di lantai melengkung |
| `scripts/terminal.gd` | Kotak kendali: upgrade, layar yang menampilkan air, bahan, dan benih |
| `scripts/shuttle.gd` | KS-07S sebagai titik berangkat ekspedisi |
| `scripts/main.gd` | Menyusun adegan, cahaya, HUD |
| `data/peta.bin` | Peta hasil ekspor dari web, dibuat oleh `game/ekspor/` |
| `assets/kota/` | Modul gedung, isi ruangan, perabot, mobil, trotoar, kolam; cara membuat ulang di `game/blender/scripts/kota/README.md` |
| `assets/motor/` | Motor, muka jam, dan suara mesin; cara membuat ulang di `game/blender/scripts/motor/README.md` |
| `assets/mobil/` | Lima mobil beserta kabin, panel instrumen, dan suaranya; cara membuat ulang di `game/blender/scripts/mobil/README.md` |
| `assets/pohon/`, `assets/rumah/`, `assets/industri/`, `assets/monumen/` | Pohon, modul rumah, modul gudang, bangunan umum; cara membuat ulang di `game/blender/scripts/<nama>/README.md` |
| `data/hijau.bin` | Petak 16 m yang berisi rumput |
| `assets/ladang/` | Jagung, tanah olahan, dan alat tani; cara membuat ulang di `game/blender/scripts/ladang/README.md` |
| `assets/distrik_cooper/` | Aset dan tekstur distrik; cara membuat ulang di `game/blender/scripts/distrik_cooper/README.md` |
| `assets/` lainnya | Salinan `.glb` dari `game/blender/` (petak, jagung 4 tahap, KS-07S v2 dengan LOD) |

Gaya aset mengikuti `docs/app/panduan-visual-aset.md`.
