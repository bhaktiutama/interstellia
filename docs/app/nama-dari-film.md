# Nama dan benda dari film yang masih ada di game

Disusun 31 Desember 2026 untuk usulan ganti nama. Ini daftar periksa, bukan nasihat hukum. Nama aplikasi Interstellia tetap (keputusan pemilik). Versi web tidak disentuh.

Nama yang tampil diganti di satu tempat: `game/godot/scripts/nama.gd`, kolom kanan. `tests/uji_tani.tscn` mengganti semuanya dengan nama acak lalu mencari yang tertinggal di seluruh menu, papan, dan pesan, dalam dua bahasa.

## Nama

| Nama di game | Asal | Tempat muncul |
| --- | --- | --- |
| Copper Corn Station | plesetan Cooper Station | layar muat, menu, judul peta, sambutan, tur, papan skor baseball |
| Radio Copper, Copper's outer hull | plesetan Cooper Station | saluran TV 3, tur |
| Cooper House (kode: Rumah Cooper) | keluarga Cooper | tombol 1 dan R, peta, daftar tempat, tur, paspor, label kaca kereta, penunjuk tidur |
| Cooper Museum, Cooper Farm Museum | keluarga Cooper | halte trem, nama distrik, plakat (teks E dan tulisan perunggu) |
| Millar | plesetan Miller | pilihan ekspedisi di pesawat dan pesannya |
| Gargantua | nama lubang hitam di film; tokoh novel Rabelais (1534) | belum tampil di game Godot, hanya di dokumen dan versi web |

Tidak ada di game Godot: Murph, Endurance, Ranger, TARS, CASE, Lazarus, Mann, Edmunds.

## Benda dan gagasan

| Yang ada | Kemiripan dengan film | Catatan |
| --- | --- | --- |
| Rumah pertanian yang dipindahkan ke stasiun sebagai museum | adegan akhir film | rumahnya rancangan sendiri, tetapi gagasan dan plakatnya sama |
| Rak buku besar di dinding belakang Rumah Cooper | rak kamar Murph | versi web menulis "rak kamar Murph" di plakatnya; di Godot kalimat itu tidak dipakai, raknya masih ada |
| Truk pikap tua di halaman, ladang jagung mengelilingi rumah | halaman rumah di film | truk rancangan sendiri |
| Stasiun silinder yang mengorbit Saturnus | Cooper Station | silinder berputar adalah konsep O'Neill (1970-an), bukan milik film |
| Lapangan baseball yang bolanya membelok | adegan baseball di stasiun | gerak bolanya fisika Coriolis |
| Planet air, gelombang raksasa, 1 jam = 7 tahun (61.362 kali) | planet Miller | di Godot baru berupa pilihan ekspedisi dan angka |

## Tidak ikut `nama.gd`

Digambar sebagai tekstur, jadi perlu dibangun ulang dari skripnya setelah nama dipilih:

- plakat perunggu "MUSEUM COOPER FARM": `game/blender/scripts/distrik_cooper/tulisan_plakat.py`
- tulisan kecil "Copper Corn" di layar dasbor mobil: `game/blender/scripts/mobil/jam_mobil.py`

Nama di kode, berkas aset, dan dokumen (misalnya `RumahCooper.glb`) tidak tampil ke pemain dan dibiarkan.
