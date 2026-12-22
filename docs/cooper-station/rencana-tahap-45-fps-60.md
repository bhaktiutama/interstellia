# Rencana tahap 45: menuju 60 FPS di GTX 1060 (20 Desember 2026)

Permintaan: analisa laporan `?ukur=1` dari GTX 1060 dan susun rencana menuju 60 FPS tanpa mengurangi fitur atau kualitas, mulai dari bayangan, lalu orang. Dokumen ini usulan; belum ada yang dieksekusi.

## Ringkasan

- GPU dan CPU sama-sama sekitar 32 ms per frame (target 16,7 ms). Di GPU: bayangan + pantulan 13,1 ms, adegan utama 16,7 ms, efek layar 2,4 ms.
- "Bayangan" di laporan ternyata juga memuat cermin kaca (44g) dan probe kaca (44f). Di sandbox, cermin kaca adalah pass tunggal terberat setelah adegan utama: 220 draw dan 1,3 juta segitiga per frame, padahal yang terlihat di cermin hanya sebagian kecil kota.
- Usulan urutan: (1) ukur terpisah, (2) cermin dan probe hanya menggambar yang masuk pandangan cermin, (3) bayangan statis disimpan (X4), (4) CPU orang, (5) rincian adegan utama. Langkah 2 dan 3 tidak mengubah gambar.

## Data GTX 1060 (laporan F6, Ultra, 1920 x 953, pilah dan kedalaman aktif)

| Ukuran | Nilai |
| --- | --- |
| FPS rata-rata | 22,2 (123 detik, 2.737 frame) |
| Jarak frame p50 / p95 / p99 | 31,3 / 47,4 / 59,3 ms |
| Frame > 50 ms | 91 (78 di antaranya bagian bayangan paling berat) |
| GPU bayangan + pantulan (`sh`) | 13,14 ms (p95 23,06) |
| GPU adegan utama (`sc`) | 16,66 ms (p95 22,58) |
| GPU efek layar (`po`) | 2,41 ms |
| CPU bayangan + pantulan | 15,74 ms (p95 23,8) |
| CPU render adegan utama | 8,39 ms |
| CPU orang | 5,82 ms |
| CPU lain (lalu lintas, fisika, langit, HUD, dll) | sekitar 2 ms |

Catatan baca:

- Waktu CPU di bagian render termasuk waktu menunggu GPU (peramban menahan perintah gambar bila GPU tertinggal). Jadi CPU 15,74 ms di bagian bayangan sebagian adalah antrean GPU, bukan murni kerja JavaScript. Begitu GPU lebih ringan, angka CPU ini ikut turun.
- Satu frame 32,6 detik (t = 116 s) adalah tab ditinggal, diabaikan.

## Isi bagian "bayangan" (`sh`) sekarang

Urutan di frame: peta bayangan cincin lampu (2048), peta sunline jauh (2048) dan dekat (2048, masing-masing + pass daun / jagung beralfa), spion mobil (hanya di mobil), probe kaca (satu muka tiap 3 frame), cermin kaca (tiap frame, 0,75 x layar di Ultra).

Sandbox (Ultra, depan gedung New York, jumlah draw dan segitiga pasti, waktu hanya perbandingan kasar):

| Pass | Draw | Segitiga | Waktu relatif (12 m dari gedung) | Waktu relatif (40 m) |
| --- | --- | --- | --- | --- |
| Adegan utama | 345 | 3,0 juta | 100% | 100% |
| Cermin kaca (44g) | 220-226 | 1,3 juta | 29% | 29% |
| 3 peta bayangan buram | 316-328 | 2,0 juta | 19% | 22% |
| 3 pass bayangan beralfa (daun, jagung) | 86 | 0,2-0,25 juta | 2% | 2% |
| Probe kaca, rata-rata per frame | 48 | 0,14 juta | kurang dari 2% | 2% |

Perkiraan pembagian 13,1 ms GPU `sh` di GTX 1060 bila perbandingan sandbox berlaku (belum pasti, langkah 45a memastikannya): cermin kaca sekitar 7 ms, peta bayangan sekitar 5 ms, probe di bawah 0,5 ms.

## Langkah usulan

| Langkah | Isi | Hemat perkiraan | Mengubah gambar? | Effort | Model | Thinking | File / fungsi |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 45a | Ukur terpisah: bagian CPU dan GPU `sh` dipecah jadi "bayangan" dan "pantulan" (probe + cermin), plus tombol uji kategori di panel `?ukur=1` (beberapa detik per kategori: rumput, gedung, orang, pohon, SSR kaca disembunyikan bergantian, selisih GPU dicatat di laporan) | 0 (alat ukur) | Tidak (hanya saat tombol uji ditekan) | Medium | Sonnet 5.5 | medium | `UKUR`, `gpuBegin` di `frameRaw` |
| 45b | Cermin kaca hanya menggambar yang masuk pandangan cermin: petak 160 m `MCULL` dipakai juga untuk kamera cermin, mobil dipilih dengan kerucut cermin. Sekarang cermin menggambar semua gedung dalam 800 m ke segala arah | Segitiga cermin turun besar (perkiraan 60-80%), draw 220 menjadi sekitar 60-100; GPU dan CPU | Tidak (uji piksel identik seperti F2-F4) | High | Opus 5.5 | high | `ENVP.pl.pass`, `ENVP.lite`, `MCULL` |
| 45c | Cermin kaca hanya mengisi bagian tekstur yang benar-benar dibaca kaca: kotak proyeksi muka gedung terlihat (dalam 60 m) dihitung, sisanya tidak digambar (scissor) | Piksel cermin turun saat muka gedung hanya sebagian layar (melihat sepanjang jalan) | Tidak | High | Opus 5.5 | high | `ENVP.pl.pass` |
| 45d | Probe kaca: tiap muka kubus hanya menggambar petak dalam kerucut 90 derajat muka itu | Kecil di GPU, draw probe turun sekitar 4x | Tidak | Medium | Opus 5.5 | high | `ENVP.pass`, `ENVP.lite` |
| 45e | X4: bayangan statis disimpan. Gedung, tanah, rumah, tiang ke peta simpanan; tiap frame peta disalin lalu hanya yang bergerak (mobil, orang, daun bergoyang) digambar ulang. Peta simpanan dibuat ulang hanya bila kamera bayangan pindah kisi texel atau jam berubah cukup. Kamera bayangan cincin lampu perlu dikunci ke kisi texel seperti sunline | Sebagian besar dari sekitar 5 ms peta bayangan saat jalan biasa; lebih kecil saat berlari | Tidak, bila semua benda bergerak masuk golongan dinamis | High | Opus 5.5 | xhigh | `shadowPass`, `sunShadowPass`, `shpBegin`, `shUnroll` |
| 45f | X5: daun bayangan dekat diurutkan dari atas (hutan) | Belum tahu, hanya hutan | Tidak | Medium | Opus 5.5 | high | pass alfa `ALPHA_CASTERS` |
| 45g | CPU orang (5,8 ms): dipecah dulu jadi `stepPeds`, `updatePeds`, `pedPushPlayer`; lalu yang terberat diringankan (misalnya penulisan atribut instance hanya untuk orang yang berubah, pencarian radius dengan kisi) | Perkiraan 2-4 ms CPU | Tidak | High | Opus 5.5 | high | `stepPeds`, `updatePeds` |
| 45h | Adegan utama (16,7 ms GPU): dikerjakan setelah data 45a menunjukkan kategori terberat. Calon: SSR kaca (22 langkah per piksel kaca), rumput fluffy, gedung | Belum tahu | Tidak | High | Opus 5.5 | high | menyusul |

Rencana ini disusun oleh model satu tingkat di atas effort terberat (High), sesuai aturan proyek.

## Perkiraan hasil (jujur)

| Bagian | Sekarang | Setelah 45b-45e (perkiraan) |
| --- | --- | --- |
| GPU `sh` | 13,1 ms | 5-7 ms |
| GPU `sc` | 16,7 ms | 16,7 ms (45h belum dihitung) |
| GPU `po` | 2,4 ms | 2,4 ms |
| Total GPU | 32,2 ms (sekitar 31 FPS bila GPU saja) | 24-26 ms (sekitar 38-42 FPS) |

- 60 FPS di Ultra 1920 x 953 pada GTX 1060 butuh total GPU di bawah 16,7 ms. Adegan utama sendiri sudah 16,7 ms, jadi 60 FPS penuh hanya mungkin bila 45h juga menghemat banyak. Saya belum bisa menjanjikannya sebelum data 45a.
- Cara lain yang tidak mengubah fitur tetapi menurunkan ketajaman (resolusi dinamis, preset Tinggi) sengaja tidak masuk rencana, karena permintaannya tanpa mengurangi kualitas.

## Yang dibutuhkan dari Bhakti

1. Setelah 45a: satu kali `?ukur=1` lagi di tempat yang sama, lalu tekan tombol uji kategori. Hasilnya menentukan isi 45h.
2. Uji visual setelah 45b-45e di GTX 1060 dan M1 (pantulan kaca dan bayangan harus sama persis seperti sekarang).

## Status pengerjaan (20 Desember 2026 malam)

Semua diuji di sandbox (SwiftShader). Jumlah draw / indeks pasti; waktu hanya perbandingan kasar. Angka FPS GTX 1060 menunggu laporan `?ukur=1` baru.

| Langkah | Status | Hasil sandbox | Saklar |
| --- | --- | --- | --- |
| 45a | Selesai | Panel dan laporan memisahkan bayangan dan pantulan (CPU dan GPU); tombol Uji kategori (9 kategori, sekitar 150 frame per kategori, pemain diam) | `?ukur=1` |
| 45b | Selesai | Gambar utama identik (0 piksel beda, 4 sudut pandang). Indeks cermin hanya turun sekitar 7% (3,98 jadi 3,69 juta): beban cermin tersebar di banyak benda (orang, jembatan, rumah), bukan di gedung kota saja | `?pilahkaca=0` |
| 45c | Selesai | Gunting cermin: 100% / 95% tekstur saat berhadapan, 64% / 56% saat menoleh 60-75 derajat. Cermin juga memakai pass kedalaman gedung (mati otomatis di GPU ubin Apple / PowerVR / Mali seperti X1). Gambar identik | `?guntingcermin=0`, `?kedalaman=0` |
| 45d | Selesai | Probe 6 muka: indeks 16,6 jadi 13,9 juta, nilai piksel identik | `?pilahkaca=0` |
| 45e | Selesai | Gambar identik (0 piksel beda, 2 sudut). Semua pass bayangan 1.357 jadi 361 ms di sandbox (benda diam 408-424, bergerak 17-33). Jalan pelan: peta simpanan digambar ulang 6 dari 40 kali | `?bayangansimpan=0` |
| 45f | Selesai | Urutan segitiga daun diubah sekali saat muat; manfaat hanya bisa diukur di GPU asli | `?daunurut=0` |
| 45g | Selesai | Profil CPU tanpa render: `stepPeds` 4,3 jadi 3,6 ms per frame (`colAt` 1,7 jadi 1,05 ms). Sisa terbesar: perhitungan langkah orang dekat itu sendiri (2,1 ms) | - |
| 45h | Menunggu data | Butuh hasil Uji kategori dari GTX 1060 untuk tahu bagian adegan utama yang terberat | - |

Perubahan di luar permintaan: kamera bayangan cincin lampu kini bergerak per 0,3125 m (satu texel) mengikuti pemain, bukan halus; tanpa ini peta simpanan 45e tidak bisa dipakai saat jalan. `?bayangansimpan=0` mengembalikan cara lama.

## Uji A/B GTX 1060 (21 Desember 2026) dan 45h nomor 1 dan 2 (22 Desember 2026)

| Ukuran (tempat dan arah pandang sama, diam) | 45 aktif | 45 mati |
| --- | --- | --- |
| FPS rata-rata | 40,1 | 35,6 |
| Frame p50 / p95 | 22,3 / 38,6 ms | 27,8 / 35,5 ms |
| Frame > 50 ms | 14 (semua di 12 detik pertama) | 4 |
| GPU pantulan / bayangan / adegan utama | 5,7 / 2,4 / 13,5 ms | 9,2 / 2,8 / 13,3 ms |

Tindak lanjut (diminta Bhakti 22 Desember): 45h-1 persiapan saat muat (salinan dan target cermin / probe, pengganti pilah, bayangan simpanan) dan 45h-2 bayangan simpanan lebih stabil dengan hitungan gambar ulang di laporan. Sandbox: target cermin sudah berukuran benar sebelum Mulai; diam 160 frame setelah pemain dipindah: 4 kali gambar ulang, kamera 0; gambar identik (0 piksel beda, 2 sudut). Adegan utama (13,5 ms) menunggu hasil Uji kategori.
