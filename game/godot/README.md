# Interstellia, proyek Godot (vertical slice 1)

Menanam sampai panen di halaman tani kecil Copper Corn Station. Tanah masih datar; lantai silinder dengan gravitasi putaran masuk di VS2.

## Membuka

1. Pasang Godot 4 versi stabil terbaru, edisi standar (bukan .NET), dari godotengine.org.
2. Di Project Manager: Import, pilih `game/godot/project.godot`.
3. Godot mengimpor `.glb` di `assets/` otomatis, lalu tekan F5 (Run).

Status (22 Des 2026): diimpor dan dijalankan di Godot 4.8 stable di lingkungan cloud (tanpa GPU sungguhan). Uji alur otomatis 21 dari 21 lolos, tanpa error atau peringatan skrip. Belum diuji: kontrol mouse dan keyboard oleh orang, performa di GTX 1060.

Uji ulang:

```
godot --headless --path game/godot res://tests/uji_alur.tscn
```

Screenshot dari dalam game (butuh layar atau Xvfb): `godot --path game/godot res://tests/foto.tscn -- --out <folder>`.

## Tombol

| Tombol | Fungsi |
| --- | --- |
| W A S D, Shift, Spasi | Jalan, lari, lompat |
| Mouse | Melihat (klik untuk menangkap mouse, Esc melepas) |
| E | Aksi pada yang dilihat: tanam, siram, panen, bersihkan, beli upgrade, ganti tujuan ekspedisi |
| G | Irigasi otomatis petak ON / OFF; di dekat KS-07S: berangkat ekspedisi |
| T | Waktu stasiun 1x / 60x |
| F5 / F9 | Simpan / muat |

## Isi

| Berkas | Isi |
| --- | --- |
| `scripts/game_state.gd` | Waktu stasiun (1 hari = 10 menit nyata), inventaris, ekspedisi dan dilatasi waktu, upgrade, simpan / muat |
| `scripts/plot.gd` | Petak: tahap tumbuh, air, layu, busuk, irigasi, robot panen |
| `scripts/player.gd` | Pemain orang pertama |
| `scripts/terminal.gd` | Terminal upgrade |
| `scripts/shuttle.gd` | KS-07S sebagai titik berangkat ekspedisi |
| `scripts/main.gd` | Menyusun adegan, cahaya, HUD |
| `assets/` | Salinan `.glb` dari `game/blender/` (petak, jagung 4 tahap, KS-07S v2 dengan LOD) |

Petak dan jagung masih aset sementara; gaya akhir mengikuti `docs/app/panduan-visual-aset.md`.
