# Gedung yang bisa dimasuki

Lobi dan kantor New York dulu lukisan di balik kaca. Sekarang ruang sungguhan: lantai, dinding, perabot, lampu, dan orang, terlihat dari trotoar dan bisa dimasuki.

## Yang bisa dilakukan

- Berjalan ke pintu kaca; daunnya bergeser sendiri.
- Berdiri di depan lift lalu tekan E. Lift berhenti di lobi dan sampai tiga lantai kantor; gedung tinggi punya lantai puncak.
- Dari kantor, kota terlihat lewat jendela sungguhan.

## Angka

| Hal | Jumlah |
|---|---|
| Gedung berlobi | 308 |
| Bisa dimasuki | 287 (189 kota lama, 62 cyberpunk, 36 modern future) |
| Bisa dimasuki tetapi tanpa lift, karena terlalu sempit | 51 |
| Tidak bisa dimasuki, karena pintunya tidak punya tempat | 21 |

## Cara kerjanya

- `game/blender/scripts/kota/gedung_lembar.py` melukis bahan, layar, dan papan nama ke satu lembar `T_Gedung.webp`. Nama perusahaan dan lambangnya karangan sendiri.
- `game/blender/scripts/kota/gedung_dalam.py` membuat 3 gaya x 16 petak ruang di Blender dan memanggang cahayanya ke titik jaring.
- `game/godot/scripts/gedung_dalam.gd` menyusun petak itu menurut ukuran tiap gedung. Lantai dan dinding melar, perabot tidak.
- Hanya gedung di sekitar pemain yang dimuat (jaraknya ikut mutu). Lantai atas dimuat ketika lift berjalan.
- Uji: `tests/uji_gedung.tscn`. Foto: `tests/foto_peta.tscn` dengan `--lobi`.

## Yang berubah dari luar

48 menara kaca yang berdiri langsung di trotoar mendapat lobi setinggi 4,6 m di kakinya. Letak, lebar, dan tinggi gedung tidak berubah. Untuk mengembalikannya, hapus `ds = 4.6` di `tata()` pada `kota_dekat.gd` dan di `fasad.gdshaderinc`.
