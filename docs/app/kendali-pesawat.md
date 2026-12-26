# Kendali pesawat

Berlaku sejak 26 Desember 2026 untuk KS-07S, PR-11, dan GX-01, di kokpit maupun kamera luar.

Aturan pemilik (26 Des 2026): mouse hanya untuk melihat sekeliling dengan bebas dan tidak pernah membelokkan wahana. Versi yang memakai lingkar bidik mouse ditolak dan sudah dibuang.

## Susunan

| Aksi | Papan ketik dan mouse | Gamepad | VR |
| --- | --- | --- | --- |
| Hidung turun, naik | W, S (atau panah atas, bawah) | stik kiri maju, tarik | stik kanan |
| Guling | A, D | stik kiri ke samping | stik kiri ke samping |
| Belok | Q, E (atau panah kiri, kanan) | LB, RB | stik kanan ke samping |
| Gas | Shift tambah, Ctrl kurang; bertahan sendiri. Ctrl lagi saat berhenti = mundur | RT, LT | stik kiri maju mundur |
| Cepat | tahan Tab | tahan A | genggam kanan |
| Rem | tahan Spasi; X berhenti total | tahan X | tombol A |
| Geser halus | R F Z C | D-pad | genggam kiri + stik kiri |
| Melihat sekeliling | mouse, tanpa menahan tombol; di kamera luar kamera mengitari wahana | stik kanan | kepala |
| Pandangan lurus ke depan | klik kanan atau H | tekan stik kanan | |
| Sandar otomatis | G, dalam 2 km dan di bawah 300 m/s | B | picu |
| Kamera | V, roda mouse jarak | Back | tombol B |

Pandangan yang digeser mouse tetap di tempatnya sampai pemain mengembalikannya. Setelan "Balik naik turun saat terbang" membalik W dan S, panah, dan stik.
Tombol dilepas = putaran berhenti dan arah bertahan. Arah gerak ikut hidung, jadi wahana tidak hanyut.

## Sifat tiap wahana

| | KS-07S | PR-11 | GX-01 |
| --- | --- | --- | --- |
| Laju penuh | 260 m/s | 220 m/s | 240 m/s |
| Laju cepat (Tab) | 1.100 m/s | 900 m/s | 1.000 m/s |
| Putaran angguk | 72 derajat/s | 54 derajat/s | 43 derajat/s |

Dalam 700 m dari sandaran laju dipangkas sesuai jarak, jadi gas penuh pun tidak menabrak. Merapat pelan di bawah 24 m menyambung sendiri.
Sandar otomatis memutari batang dermaga dan tutup stasiun bila keduanya menghalangi.

Uji: `res://tests/uji_terbang.tscn` menerbangkan ketiganya pulang pergi dengan papan ketik sambil kepala terus menoleh, dan memastikan mouse tidak pernah mengubah arah wahana.
