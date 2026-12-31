# Putaran harian (G1)

Permintaan 31 Desember 2026: "mulai bangun gameplay-nya". Ini langkah G1 dari `gameplay-v2.md` bagian 7: satu hari penuh yang bisa dijalani dari awal sampai akhir. Cerita belum ada.

## Satu putaran

| Langkah | Di mana | Yang terjadi |
| --- | --- | --- |
| Tanam | tiga petak di samping halaman Rumah Cooper | E, satu paket benih per petak |
| Siram | petak yang sama | E, tanah perlu basah sampai pukul 07.00 berikutnya; hujan juga menyiram |
| Tidur | ranjang di dalam Rumah Cooper, atau ranjang di apartemen dan rumah tapak | bangun pukul 07.00, kartu ringkas keadaan ladang, permainan tersimpan |
| Panen | setelah tiga pagi | 12 tongkol per petak, masuk peti di samping ladang |
| Muat | tumpukan kotak di samping ladang | E: angkat satu, atau muat ke kendaraan yang parkir dalam 14 m; di jok motor atau di mobil tidak perlu turun |
| Antar | toko GROCER di pojok jalan trem, tepi New York (s 34, za 855), 6,4 km | motor sekitar 4 menit, mobil, pikap, trem dari halte Museum Cooper, atau pindah lewat peta |
| Jual dan beli benih | meja kasir | isi tangan dan kendaraan dalam 60 m terjual sekali tekan; benih untuk semua petak kosong juga sekali tekan |
| Tumbuh | buku usaha (P) | sewa lahan, beli kotak, rak motor, dan pikap; riwayat uang |

## Usaha yang tumbuh

Permintaan 31 Desember 2026: "mengirim jagungnya terlalu sedikit keranjang, harusnya nanti bisa bertahap". Semua angkanya di `game/godot/scripts/usaha.gd`.

| Tahap | Muat sekali jalan | Yang membukanya | Hasil ladang per panen |
| --- | --- | --- | --- |
| Satu kotak | tangan atau motor, 1 kotak | dari awal | 36 tongkol dari tiga petak halaman |
| Beberapa kotak | motor dengan rak 3 kotak (60 kredit), mobil pinjaman 4 kotak | lahan 1 dan 2 | 3 dan 6 kotak |
| Satu pikap penuh | pikap sendiri, 16 kotak (900 kredit) | lahan 3 dan 4 | 12 dan 24 kotak |

- **Kotak:** 48 tongkol. Kotak kosong pulang sendiri begitu isinya terjual. 8 kredit satu, 42 kredit enam. Panen berhenti kalau semua kotak penuh; sisanya tetap di ladang.
- **Lahan sewa:** empat persegi di ladang jagung yang sudah ada di peta, sepanjang tepi halaman (60, 240, 600, 1.200 kredit). Satu tanaman = satu tongkol, jarak tanam 0,76 x 0,25 m seperti ladangnya. Irigasi termasuk sewa. Panen setelah tiga pagi, busuk setelah 12 pagi.
- **Pembeli:** tiap tempat punya alasannya sendiri. Batasnya per tanaman per hari, dan buka lagi pukul 07.00.

| Pembeli | Letak, jarak dari ladang | Jagung per tongkol | Menerima per hari |
| --- | --- | --- | --- |
| toko GROCER | tepi New York, 6,4 km | 4 kredit | 2 kotak |
| New York Market | alun-alun pasar di belakang jalan trem, 6,2 km | 3 kredit | 8 kotak |
| Nile Park Farmers Market | Nile Park, 4,4 km | 3 kredit | 8 kotak |
| Harvest Mill | gudang utilitas di jalan trem, 0,6 km | 2 kredit | berapa pun |

- **Penunjuk memilih pembeli:** hasil penjualan dikurangi 22 kredit per km. Sebelum lahan pertama disewa, penunjuk selalu ke toko supaya jalannya satu.
- **Harga:** benih 10 kredit per 12 tanaman, jadi modal benih sekitar seperlima harga jual.
- **Dasar harga lahan dan pikap:** masing-masing kira-kira hasil satu sampai dua putaran sebelumnya, supaya tahap baru terbuka tiap satu sampai dua panen.

## Angka lain

`game/godot/scripts/game_state.gd`: `ISI_PAGI` 16 (air dari pipa tiap pagi per petak), mulai dengan 3 paket benih, 1 kotak, dan 0 kredit.

- **Jam:** `DAY_REAL_S` 1.440 detik, sama dengan versi web (1 menit = 1 jam stasiun).
- **Pagi:** `PAGI` pukul 07.00. Tanaman naik satu tahap di tiap pagi kalau tanahnya masih basah, jadi tidur jam berapa pun dan terjaga semalaman hasilnya sama.
- **Kalender:** `KALENDER` 1. Diganti 9, satu hari main mewakili 9 hari kalender: tanggal dan hitungan ekspedisi ikut, tempo bertani tidak berubah.
- **Tidak ada jalan buntu:** kalau benih, uang, panen, dan tanaman habis, toko memberi satu paket benih.
- **Ditinggal:** tanaman kering tidak tumbuh, dan baru mati setelah 72 jam kering. Jagung matang busuk setelah 96 jam.

## Penunjuk langkah

`HariTani.langkah()` menghitung langkah berikutnya dari keadaan ladang, benih, peti, dan uang, bukan dari urutan tutorial, jadi tidak pernah salah walau pemain melompat-lompat. Tampil sebagai panel kiri atas (judul, cara, arah, jarak, uang, benih, bawaan), penanda kuning di dunia, dan lingkaran di peta M. Dimatikan di Setelan, "Penunjuk langkah berikutnya".

## Kode dan aset

- `scripts/usaha.gd` (angka), `scripts/lahan.gd` (lahan sewa), `scripts/muatan.gd` (kotak di kendaraan, pikap milik), `scripts/tumpukan_peti.gd` (gambar tumpukan), `antarmuka.gd` `_buat_usaha()` (buku usaha). Uji: `tests/uji_usaha.tscn`.
- Lahan sewa hanya persegi di shader tanaman dan tanah (`tanaman.gdshaderinc` `lahan_r`, `lahan_d`); jagungnya jagung ladang yang sama, jadi beban gambarnya tidak bertambah.
- `scripts/titik_jual.gd`: papan, tumpukan kotak hari ini, dan penerima di dua pasar dan pabrik. Pabriknya gudang yang sudah ada (s 42,6, za 6.673); yang ditambah hanya papan nama di atas pintu gulungnya.
- `scripts/hari_tani.gd` (ranjang, toko, penunjuk), `scripts/plot.gd` (tumbuh per pagi), `scripts/game_state.gd` (jam, uang, simpanan).
- Toko tujuan dicari dari data kota: toko pojok bernama GROCER yang ruangannya memang bahan pangan. Papan nama dan isinya tidak diubah.
- Blender: `game/blender/scripts/ladang/ranjang.py`, `rak_benih.py`, `papan_beli.py`, `papan_lot.py`, `papan_pabrik.py`, `tulisan_tani.py`, `tulisan_beli.py`. Bunyi: `game/blender/scripts/suara/tani.py`.
- Uji: `tests/uji_tani.tscn` memainkan satu putaran penuh dengan pemain yang berjalan, menekan E, naik motor 6 km, dan masuk lewat pintu toko. Foto: `tests/foto_tani.tscn`.

## Yang belum

- Posisi pemain di motor dan mobil ikut tersimpan; motor dan mobil pinjaman kembali ke tempat parkir; pikap milikmu tetap di tempatnya beserta isinya.
- Trem dan bus: peti ikut, tetapi tidak digambar selama di dalam kendaraan itu.
- Penjaga toko belum bicara.
