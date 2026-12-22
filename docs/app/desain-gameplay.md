# Desain Gameplay Interstellia (game Godot)

Status: arah disetujui pemilik proyek (22 Des 2026): bertani dan membangun di stasiun, ekspedisi, dilatasi waktu sebagai taruhan. Angka keseimbangan di bawah adalah usulan awal untuk diuji.

## Ringkasan

- Stasiun Copper Corn adalah rumah: menanam, membangun, dan bebas berjalan atau berkendara di dalam silinder.
- Ekspedisi ke Millar's World dan sekitar Gargantua membawa bahan dan teknologi untuk mengembangkan stasiun.
- Pembeda utama: waktu di ekspedisi berjalan lambat dibanding stasiun. Satu menit di Millar = 42,6 hari di stasiun, jadi tiap keberangkatan adalah taruhan atas panen dan stasiun yang ditinggal.

## 1. Dasar dari versi web (sudah ada, dipakai sebagai bahan)

| Fitur web | Peran di game |
| --- | --- |
| Ladang gandum dan jagung, tahap tumbuh (`wheatStage`, `farmStage`), traktor dan mesin panen (`FARM`) | Sistem bertani, mesin otomatis sebagai upgrade |
| 14 distrik (mega, astro, taman, tani), rumah pemain (tahap 38) | Peta stasiun, rumah sebagai markas |
| Motor 150 km/h, trem, Skytrain, bus, lift ke poros nol-g | Kendaraan dan jalan pintas di dunia bebas |
| Shuttle KS-07 dan dermaga, terbang keluar stasiun | Gerbang ekspedisi |
| Misi radar Millar (3 pecahan, ombak 1,2 km) | Ekspedisi pertama |
| Misi Gargantua (jatuh, menyusur piringan, relay sinyal, gerbang fiksi) | Ekspedisi akhir |
| Paspor (catatan tempat fisika dan pencapaian) | Jurnal penemuan dan achievement Steam |
| Cuaca, hujan, Coriolis, gerhana Saturnus 2,78 jam | Peristiwa yang memengaruhi tanaman dan kerja |

## 2. Loop inti

1. Di stasiun: tanam, rawat, panen, olah hasil, bangun dan perbaiki.
2. Siapkan stasiun sebelum pergi: isi tangki air, pasang irigasi otomatis, simpan hasil di gudang beku.
3. Ekspedisi: terbang dengan KS-07S, ambil bahan langka, kembali secepat mungkin.
4. Pulang: waktu stasiun sudah melompat. Lihat apa yang matang, rusak, atau berubah. Pakai bahan untuk membuka teknologi baru.

## 3. Dilatasi waktu sebagai taruhan

| Tempat | Faktor (dari versi web) | 1 menit di sana = di stasiun |
| --- | --- | --- |
| Stasiun | 1x | 1 menit |
| Millar's World | 61.362x (1 jam = 7 tahun) | 42,6 hari |
| Ekspedisi Millar 5 menit | 61.362x | 213 hari |

Perhitungan: 61.362 menit dibagi 1.440 menit per hari = 42,6 hari.

Masalah keseimbangan yang dicatat: bila jagung siap panen dalam 6 hari dan busuk 4 hari kemudian, setiap ekspedisi Millar (213 hari) pasti menghabiskan panen yang ditinggal. Itu kehilangan pasti, bukan taruhan. Pilihan di VS1:

| Penyeimbang | Cara kerja |
| --- | --- |
| Tiga tujuan ekspedisi | Orbit tinggi (1.000x, 5 menit = 3,5 hari), orbit rendah Millar (10.000x, 5 menit = 34,7 hari), turun ke Millar (61.362x, 5 menit = 213 hari). Makin dalam, makin banyak bahan (1, 3, 8) |
| Robot panen + gudang beku | Memetik yang matang ke gudang (tidak busuk) dan menanam ulang dari stok benih. Kapasitas gudang terbatas (36 tongkol, bisa ditambah) |
| Irigasi otomatis + tangki | Menyiram dari tangki; tangki terbatas (100, bisa ditambah) jadi habis pada ekspedisi panjang |
| Air dari Millar | Tangki terisi penuh tiap pulang ekspedisi (planet air) |

Jadi hasil ekspedisi bergantung pada persiapan: orbit tinggi aman tanpa persiapan; Millar baru menguntungkan setelah robot, gudang, dan tangki cukup besar. Faktor 1.000x dan 10.000x adalah angka permainan, bukan hasil hitung fisika; hanya 61.362x yang dari versi web.

Akibat yang dirancang:
- Tanaman yang tidak diurus kering atau busuk; panen yang matang tanpa dipetik membusuk.
- Irigasi dan robot panen otomatis, gudang beku, dan tangki besar menjadi alasan membangun.
- Penduduk stasiun (NPC) menua dan berganti selama ekspedisi panjang (tahap lanjut).
- Pemain memilih seberapa dalam turun ke sumur gravitasi: makin dalam, bahan makin berharga, waktu stasiun makin cepat lewat.

## 4. Sistem bertani

| Unsur | Usulan awal |
| --- | --- |
| Tanaman pertama | Jagung (identitas Copper Corn Station), 4 tahap: bibit, vegetatif, berbunga, siap panen |
| Waktu tumbuh | 6 hari stasiun dari tanam sampai siap panen |
| Waktu stasiun | 1 hari stasiun = 10 menit nyata saat pemain di stasiun |
| Air | Habis dalam 36 jam stasiun; kering lebih dari 48 jam = mati |
| Busuk | Siap panen dan tidak dipetik lebih dari 4 hari = busuk |
| Upgrade | Irigasi tetes otomatis (pakai air tangki), sensor kelembapan, robot panen, gudang beku |
| Tanaman berikutnya | Gandum, sayur, ganggang dari Millar (bahan bakar dan pakan) |

## 5. Sistem membangun

- Kisi di permukaan dalam silinder (koordinat busur s dan jarak za, sama dengan versi web), jadi bangunan selalu tegak terhadap gravitasi putaran.
- Modul awal: petak tani, pipa dan tangki air, gudang, panel listrik, rumah kaca.
- Modul lanjut: robot panen, pabrik olah (tepung, biofuel), bengkel KS-07S, menara relay.
- Bahan dari panen (biomassa) dan ekspedisi (logam dari pecahan di Millar, data dan bahan eksotis dari Gargantua).

## 6. Kendaraan dan ekspedisi

| Kendaraan / ekspedisi | Isi |
| --- | --- |
| Jalan kaki, motor, trem | Bergerak di stasiun |
| Lift ke poros | Ke dermaga nol-g |
| KS-07S | Terbang keluar stasiun, ke Millar, kembali |
| Ekspedisi Millar | Radar, ambil pecahan, lari dari ombak |
| Ekspedisi Gargantua (akhir) | Menyusur piringan, relay sinyal, keputusan sudut masuk |

## 7. Progres pemain

1. Satu petak dan bibit pertama.
2. Irigasi otomatis, gudang.
3. Shuttle diperbaiki, ekspedisi Millar pertama.
4. Robot panen, rumah kaca, ladang besar.
5. Relay dekat Gargantua, ekspedisi terdalam.

## 8. Dibanding dunia bebas seperti GTA

| Bagian GTA | Masuk versi pertama? | Alasan |
| --- | --- | --- |
| Jelajah bebas, kendaraan | Ya | Sudah ada di versi web, jadi pembeda dan hiburan |
| Kota penuh NPC dengan AI dan misi cerita bersuara | Tidak | Terlalu besar untuk satu orang; NPC cukup pejalan kaki dan lalu lintas sederhana |
| Kejar-kejaran, senjata, polisi | Tidak | Tidak cocok dengan tema dan terlalu besar |
| Misi sampingan | Nanti | Bisa dari distrik (antar panen, perbaikan) setelah loop inti jadi |

## 9. Urutan kerja

| Tahap | Isi | Effort |
| --- | --- | --- |
| VS1 | Tiga petak di tanah datar: tanam, siram, tumbuh, panen; terminal upgrade; ekspedisi dengan 3 tujuan sebagai lompatan waktu; simpan / muat | Medium |
| VS2 | Lantai silinder melengkung, gravitasi putaran dan Coriolis untuk pemain | High |
| VS3 | Mode bangun: petak kedua, irigasi otomatis, gudang | Medium |
| VS4 | KS-07S terbang ke Millar dan kembali; waktu stasiun melompat sesuai lama di sana | High |
| VS5 | Robot panen, rumah kaca, NPC sederhana | Medium |
| VS6 | Gargantua | High |
