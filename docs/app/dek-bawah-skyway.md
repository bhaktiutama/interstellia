# Dek bawah Skyway

Versi web menggambar ruang dek di dinding lubang Skyway tanpa bisa dimasuki. Di versi Godot, 72 m dari dinding itu (za 1.372 sampai 1.444 m) berisi aula sungguhan setinggi 15,7 m. Selebihnya tetap gambar.

| Dek | Dalam | Isi |
| --- | --- | --- |
| 1, Drift Deck | 22,7 m | Dinding panjat 14 m, gim, dua taman dalam, Low Tide Cafe, kolam renang dua ruas (bisa direnangi) |
| 2, Hull Row | 40,3 m | Rumah bertingkat dengan teras dan balkon (ruang duduk, dapur, dan kamarnya bisa dimasuki; studio di galeri juga), dapur bersama, taman |
| 3, Deep Window Labs | 58,0 m | Kebun hidroponik, laboratorium, teropong besar, gudang inti es, ruang peladen |
| 3, Ring Port | 58,0 m, sisi kanan | Lapor, ruang tunggu, dua gerbang dengan kapal bersandar, muatan. Tombol E di gerbang naik feri ke dermaga kapal |

- Masuk: anjungan kaca di tepi Skyway (18,6 m di sisi kiri sumbu, za 1.412,5), tanda S di peta. Tombol E di dalam lift berpindah ke perhentian berikutnya: permukaan, dek 1, 2, 3, lalu kembali. Di dek, E di depan pintu memanggil lift.
- Ring Port dicapai dari Deep Window Labs lewat Star Bridge, 69 m di atas ruang hampa, lantai tengahnya kaca.
- Tiap dek punya galeri setinggi 7,6 m yang dicapai dengan tangga di ruas tengah.
- Orang mengikuti jam: laboratorium ramai di jam kerja, rekreasi dan hunian siang sampai malam, terminal sepanjang hari.

## Cara kerjanya

- Model: `game/blender/scripts/skyway/dek.py` (ruas 9 x 11 m, cahaya dipanggang ke titik jaring) dan `dek_lembar.py` (lembar gambar). Hasilnya `assets/kota/Dek.bin`, `Dek.json`, `T_Dek.webp`.
- `scripts/dek_skyway.gd` menyusun ruas, mengatur lift, langkah pemain, dan orang. `shaders/penampang.gdshader` tidak menggambar dinding di bagian yang berisi aula.
- Aula dimuat di utas lain saat pemain dalam jarak sekitar 450 m, dan hanya digambar bila terlihat: dari bawah, atau dari permukaan dekat kaca Skyway.
- Uji: `tests/uji_dek.tscn`. Foto: `tests/foto_peta.tscn` dengan `--dek`.
