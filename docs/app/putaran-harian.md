# Putaran harian (G1)

Permintaan 31 Desember 2026: "mulai bangun gameplay-nya". Ini langkah G1 dari `gameplay-v2.md` bagian 7: satu hari penuh yang bisa dijalani dari awal sampai akhir. Cerita belum ada.

## Satu putaran

| Langkah | Di mana | Yang terjadi |
| --- | --- | --- |
| Tanam | tiga petak di samping halaman Rumah Cooper | E, satu paket benih per petak |
| Siram | petak yang sama | E, tanah perlu basah sampai pukul 07.00 berikutnya; hujan juga menyiram |
| Tidur | ranjang di dalam Rumah Cooper, atau ranjang di apartemen dan rumah tapak | bangun pukul 07.00, kartu ringkas keadaan ladang, permainan tersimpan |
| Panen | setelah tiga pagi | 12 tongkol per petak, masuk peti di samping ladang |
| Angkat | peti panen | E, sekali jalan paling banyak 48 tongkol; petinya terlihat di tangan, di belakang jok motor, dan di kursi samping mobil |
| Antar | toko GROCER di pojok jalan trem, tepi New York (s 34, za 855), 6,4 km | motor sekitar 4 menit, trem dari halte Museum Cooper, atau pindah lewat peta |
| Jual dan beli benih | meja kasir | 3 kredit per tongkol, benih 10 kredit per paket |

## Angka

Semuanya di `scripts/game_state.gd`: `HARGA_JUAL` 3, `HARGA_BENIH` 10, `MUAT_PETI` 48, `ISI_PAGI` 16 (air dari pipa tiap pagi per petak), mulai dengan 3 paket benih dan 0 kredit. Satu putaran penuh: 36 tongkol = 108 kredit, benih berikutnya 30 kredit, sisa 78 kredit. Belum ada yang bisa dibeli dengan sisanya selain benih; barang toko lain tetap gratis.

- **Jam:** `DAY_REAL_S` 1.440 detik, sama dengan versi web (1 menit = 1 jam stasiun).
- **Pagi:** `PAGI` pukul 07.00. Tanaman naik satu tahap di tiap pagi kalau tanahnya masih basah, jadi tidur jam berapa pun dan terjaga semalaman hasilnya sama.
- **Kalender:** `KALENDER` 1. Diganti 9, satu hari main mewakili 9 hari kalender: tanggal dan hitungan ekspedisi ikut, tempo bertani tidak berubah.
- **Tidak ada jalan buntu:** kalau benih, uang, panen, dan tanaman habis, toko memberi satu paket benih.
- **Ditinggal:** tanaman kering tidak tumbuh, dan baru mati setelah 72 jam kering. Jagung matang busuk setelah 96 jam.

## Penunjuk langkah

`HariTani.langkah()` menghitung langkah berikutnya dari keadaan ladang, benih, peti, dan uang, bukan dari urutan tutorial, jadi tidak pernah salah walau pemain melompat-lompat. Tampil sebagai panel kiri atas (judul, cara, arah, jarak, uang, benih, bawaan), penanda kuning di dunia, dan lingkaran di peta M. Dimatikan di Setelan, "Penunjuk langkah berikutnya".

## Kode dan aset

- `scripts/hari_tani.gd` (ranjang, peti, toko, penunjuk), `scripts/plot.gd` (tumbuh per pagi), `scripts/game_state.gd` (jam, uang, simpanan).
- Toko tujuan dicari dari data kota: toko pojok bernama GROCER yang ruangannya memang bahan pangan. Papan nama dan isinya tidak diubah.
- Blender: `game/blender/scripts/ladang/ranjang.py`, `rak_benih.py`, `papan_beli.py`, `tulisan_tani.py`. Bunyi: `game/blender/scripts/suara/tani.py`.
- Uji: `tests/uji_tani.tscn` memainkan satu putaran penuh dengan pemain yang berjalan, menekan E, naik motor 6 km, dan masuk lewat pintu toko. Foto: `tests/foto_tani.tscn`.

## Yang belum

- Uang belum punya kegunaan selain benih (G2).
- Posisi pemain di motor dan mobil ikut tersimpan; kendaraannya sendiri kembali ke tempat parkir.
- Trem dan bus: peti ikut, tetapi tidak digambar selama di dalam kendaraan itu.
- Penjaga toko belum bicara.
