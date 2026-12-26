# Analisa: kenapa pohon belum terlihat riil

Ditulis dari keluhan 25 Desember 2026: pohon bulat di jarak menengah dan jauh, warna dan kepadatan ranting serta daun tidak seperti pohon asli.

## Penyebab yang ditemukan

| Yang terlihat | Penyebab di model lama | Perbaikan |
|---|---|---|
| Daun seperti kipas besar di ujung ranting | Tiap ranting satu batang lurus berisi 7 sampai 24 daun sebidang, tanpa ranting samping | Ranting bertunas samping, daun tersebar di beberapa bidang |
| Ada celah kosong besar di tajuk | Jumlah daun per pohon hanya sepertiga sampai separuh dari yang sekarang | Tajuk disusun dari beberapa gumpalan dahan, daun ditambah |
| Satu warna logam di seluruh pohon | Semua helai memakai warna yang sama, pantulan kaca daun terlalu kuat | Tiap helai punya rona sendiri (muda, tua, kering), pantulan diturunkan, cahaya tembus mengikuti warna musim |
| Bola berlubang di kejauhan | Gambar jauh mencampur beberapa arah pandang sekaligus dan membuang piksel dengan pola tetap | Satu arah pandang dominan, celah acak menurut kerapatan, terang disamakan dengan model dekat |

## Angka tiap jenis

Kepadatan tajuk = bagian garis luar tajuk yang tertutup daun dan ranting, dilihat dari samping di mutu Sedang (yang dipilih otomatis untuk GTX 1060). Diukur dari foto game dengan cara yang sama untuk model lama dan baru.
"Daun per ranting" lama adalah jumlah yang ditulis di skrip lama. Jumlah daun lama dihitung dari jumlah ranting dikali angka itu.

| Jenis | Panjang daun asli | Di game | Daun per ranting, lama | baru | Daun per pohon, lama | baru | Kepadatan, lama | baru | Acuan kepadatan (%) |
|---|---|---|---|---|---|---|---|---|---|
| ek putih | 13 sampai 23 cm | 15,0 cm | 15 | 39 | 20.670 | 42.110 | 84% | 93% | 93 (ek merah, ek pin) |
| elm amerika | 7 sampai 15 cm | 10,5 cm | 17 | 58 | 37.604 | 96.608 | 74% | 86% | 93 |
| poplar lombardia | 5 sampai 8 cm | 6,2 cm | 24 | 40 | 35.184 | 49.723 | 79% | 86% | - |
| maple gula | 8 sampai 15 cm | 10,5 cm | 14 | 41 | 57.736 | 131.402 | 82% | 91% | 90 sampai 94 |
| birch | 2,5 sampai 10 cm | 7,5 cm | 18 | 62 | 36.450 | 92.248 | 72% | 87% | - |
| pinus merah | jarum 10 sampai 16 cm | 15,0 cm | 20 | 14 | 131.340 | 90.624 | 81% | 81% | - |
| willow menangis | 8 sampai 16 cm | 11,5 cm | 44 | 36 | 230.340 | 168.696 | 87% | 84% | - |
| ceri hias | bunga 4 sampai 5 cm | 4,5 cm | 46 | 35 | 55.568 | 62.275 | 57% | 67% | 90 |
| aspen gemetar | 4 sampai 7 cm | 5,2 cm | 16 | 50 | 23.104 | 50.228 | 68% | 82% | - |
| beech amerika | 6 sampai 12 cm | 10,0 cm | 16 | 51 | 45.216 | 109.376 | 68% | 80% | - |
| basswood | 10 sampai 20 cm | 13,5 cm | 11 | 33 | 12.749 | 32.570 | 70% | 84% | 96 (linden) |
| chestnut | 14 sampai 20 cm | 18,5 cm | 13 | 42 | 56.316 | 134.108 | 77% | 85% | - |
| ash putih | majemuk 20 sampai 30 cm | 27,0 cm | 8 | 31 | 11.272 | 22.511 | 76% | 88% | - |
| walnut hitam | majemuk 30 sampai 60 cm | 42,0 cm | 7 | 21 | 16.975 | 32.052 | 81% | 87% | - |
| hickory | majemuk 20 sampai 35 cm | 30,0 cm | 7 | 22 | 16.534 | 32.428 | 78% | 84% | - |
| locust hitam | majemuk 20 sampai 35 cm | 24,0 cm | 9 | 32 | 21.501 | 55.136 | 73% | 85% | - |
| locust madu | majemuk 15 sampai 20 cm | 17,0 cm | 13 | 45 | 23.257 | 52.672 | 81% | 84% | 87 |
| fir balsam | jarum 1,5 sampai 2,5 cm | sama | semprot | 36 | - | 151.416 | 87% | 84% | - |
| hemlock timur | jarum sekitar 1 cm | sama | semprot | 48 | - | 206.601 | 83% | 80% | - |
| arborvitae | sisik | sama | 26 | 16 | 43.602 | 26.161 | 92% | 91% | - |
| redcedar | sisik kecil | sama | 40 | 24 | 71.200 | 42.720 | 87% | 83% | - |

## Warna daun, 26 Desember 2026

Keluhan pemilik: warna pohon seperti imitasi atau plastik. Penyebab dan perbaikannya, mula-mula di birch kuning, lalu di semua jenis setelah birch dinilai cocok:

| Yang membuat tampak plastik | Perbaikan |
|---|---|
| Kuning palet web hampir tanpa biru dan sama di semua helai | Tiap helai punya umur warna sendiri: hijau tua, hijau muda, kuning, emas tua, cokelat. Pucuk dan sisi luar menguning lebih dulu, tulang daun terakhir |
| Muka atas dan bawah helai sama terang | Muka bawah lebih pucat dan buram |
| Helai di sisi teduh hanya gelap | Cahaya menembus helai: hijau meneruskan hijau, kuning meneruskan kuning hangat |
| Kilap rata di seluruh tajuk | Kilap lilin tipis hanya di muka atas, hilang saat daun menua |
| Gumpalan rata di jarak menengah dan jauh | Begitu satu helai lebih kecil dari beberapa titik layar, tiap petak seukuran helai jadi helai sendiri: lubang, terang, dan arahnya acak. Sebelum itu helainya digambar utuh, jadi tidak berbintik |
| Bagian dalam tajuk cokelat gelap bila dilihat dari bawah | Cahaya yang sudah menembus helai di atasnya ikut menerangi helai di dalam |
| Satu pohon satu warna musim | Helai di dalam tajuk punya warna sendiri: maple merah di luar tetap jingga dan kuning di dalam |
| Batang birch abu-abu polos | Kulit putih dengan garis pori mendatar yang tipis |

Sifat umumnya (daun menua kehilangan hijau lebih dulu, muka bawah lebih memantul, daun meneruskan cahaya hijau dan kuning) diambil dari [Silva Fennica 7753](https://www.silvafennica.fi/article/7753) dan [PMC2576631](https://pmc.ncbi.nlm.nih.gov/articles/PMC2576631/). Angka pantulan di `daun.gdshaderinc` dipilih dengan mata, bukan dibaca dari tabel ukur.
### Tiap jenis

Warna tiap jenis ada di `game/godot/scripts/warna_daun.gd`. Letak pohon, jenisnya, dan palet musim mana yang dipakai tetap dari peta web; hanya warna paletnya yang diganti dengan warna daun asli jenis itu.

| Jenis | Hijau | Warna musim | Yang khas |
|---|---|---|---|
| ek putih | hijau tua | cokelat kemerahan, dalam lebih cokelat | muka bawah keputihan |
| elm, poplar, basswood, ash, walnut, locust hitam | sedang; ash dan locust lebih dingin | kuning pucat sampai kusam, dalam masih kehijauan | muka bawah ash paling pucat |
| maple gula | sedang | kuning, jingga, atau merah, dalam lebih kuning | campuran warna paling kuat |
| aspen, locust madu | terang | kuning emas jernih | tajuk paling renggang |
| beech | tua mengilap | perunggu keemasan | helai lama sampai tembaga |
| hickory, chestnut | sedang | kuning tua keemasan | - |
| willow | hijau keabu-abuan | hijau kekuningan | muka bawah keperakan |
| ceri hias | mahkota merah muda | - | cahaya menembus mahkota |
| pinus merah | hijau kekuningan gelap | tetap hijau | muka bawah jarum lebih gelap |
| fir, hemlock | hijau kebiruan | tetap hijau | muka bawah jarum lebih pucat |
| arborvitae, redcedar | kekuningan, keabu-abuan | tetap hijau | - |

Uraian warna musim dicek di [University of Maine Extension 7078e](https://extension.umaine.edu/publications/7078e/) (birch, aspen, hickory kuning; maple gula jingga, merah, atau kuning; beech perunggu keemasan; ek kecokelatan; pohon jarum tetap hijau) dan [Binghamton University](https://www.binghamton.edu/nature-preserve/flora-funa/trees/color-chart.html). Terang muka bawah menurut jenis (daun lebar dan fir lebih terang, pinus lebih gelap) dari Silva Fennica 7753. Warna hijau tiap jenis dan sisa tabel di atas adalah pengetahuan umum yang belum dicek satu per satu.

Beban gambar di mutu Sedang rata-rata sama dengan versi sebelumnya (lima tempat, tiap versi dua kali ukur bergantian, tanpa kartu grafis sungguhan; satu tempat bisa berbeda sampai 9% ke dua arah).

## Sumber dan batasnya

- Acuan kepadatan: rata-rata kepadatan tajuk pohon jalan di [Predicting Tree Shade, Hixon Center, Yale](https://hixon.yale.edu/sites/default/files/2025-05/HIX25_CaseStudy_PredictingTreeShade_0.pdf). Hanya enam jenis yang punya angka atau kerabat dekat di sana, sisanya ditulis "-".
- Panjang daun birch: 1 sampai 3 inci di [UConn Plant Database](https://plantdatabase.uconn.edu/detail.php?pid=67) untuk birch perak, dan 5 sampai 10 cm untuk birch kertas. Ek putih dicek di [Missouri Department of Conservation](https://mdc.mo.gov/discover-nature/field-guide/white-oak). Panjang daun jenis lain adalah ukuran umum yang kuketahui dan belum dicek satu per satu.
- Foto pohon asli tidak bisa diunduh dari mesin kerja ini, jadi belum ada foto berdampingan dengan pohon sungguhan. Yang dibandingkan adalah angka di atas.
- Pohon jalan asli setinggi 15 sampai 20 m bisa punya daun lebih banyak dari ini. Jumlah di game dipilih supaya kepadatannya sama, bukan jumlah helainya.
- Yang masih di bawah acuan: ceri hias (tajuk bunga masih renggang) dan elm.
