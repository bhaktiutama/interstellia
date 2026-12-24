# Analisa FPS Copper Corn Station (tahap 44, 18 Desember 2026)

Permintaan Bhakti: "cek lagi semua bagaimana untuk meningkatkan fps tanpa mengurangi fitur / kualitas". Dokumen ini usulan; belum ada yang diubah kecuali probe kaca 44f (fitur baru tahap ini) yang dirampingkan sebelum dikirim.

## Ringkasan

- Sepertiga beban verteks pass utama datang dari rumput di sekitar pemain (rumput tuft + rumput fluffy, 4,35 juta indeks per frame), dan semua instance-nya digambar walau separuh lebih ada di belakang kamera.
- Tiang lampu, mobil lalu lintas, dan gedung kota digambar untuk seluruh silinder tiap frame (`frustumCulled = false`): 4,7 juta indeks per frame, padahal sebagian besar di luar pandangan.
- Usulan F1 sampai F5 menghasilkan gambar identik (yang dibuang memang tidak terlihat). Perkiraan: verteks pass utama turun sekitar 40 sampai 50%. Efek ke FPS belum terukur, sebab di GTX 1060 pass scene juga berat di piksel.

## Data (sandbox, Ultra, rumah dekat Pusat New York, siang)

Diukur dengan membungkus `renderBufferDirect` selama satu frame (draw = panggilan gambar, indeks = jumlah indeks x instance). Jumlah ini pasti; waktu (ms) di sandbox SwiftShader tidak mewakili GPU asli.

| Pass | Draw | Indeks (juta) |
| --- | --- | --- |
| Scene utama (target 640 x 360) | 339 | 12,9 |
| Bayangan (peta 2048: matahari dekat, jauh, alfa) | 434 | 6,8 |
| Panggang impostor pohon (sementara, sesaat setelah muat) | 129 | 0,4 |
| farScene (Saturnus, bintang) | 11 | 0,1 |
| Efek layar penuh (bloom, GTAO, dll) | 18 | 0 |
| Probe kaca 44f, satu muka (rata-rata per frame: 1/3 dari ini) | 236 | 3,3 |

Penyumbang terbesar di pass utama (semua `frustumCulled = false`, digambar penuh):

| Objek | Instance | Indeks (juta) | Bagian dari pass utama |
| --- | --- | --- | --- |
| Rumput tuft `GRASS.far` + `GRASS.near` | medan sekitar pemain | 2,14 | 17% |
| Rumput fluffy `FLUFF.lawn[0..2]` | medan sekitar pemain | 2,23 | 17% |
| Tiang lampu jalan (+ kepala lampu) | 4.228 (+ 5.320) | 1,87 | 14% |
| Mobil lalu lintas `TRAFFIC.cars` | seluruh silinder (CAR_VS membuang > 900 m) | 1,50 | 12% |
| Gedung kota (`cityMeshes`, 7 jenis) | sekitar 37.000 | 1,49 | 12% |
| Orang `PEDS.buckets` | seluruh silinder | 0,98 | 8% |
| Lainnya (mobil dekat, masjid, jembatan, rumah, impostor) | | 2,7 | 21% |

## Usulan tanpa mengurangi kualitas (gambar identik)

| # | Isi | Cara | Perkiraan hemat | Effort | Model | Thinking | Risiko |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | Rumput tuft dan fluffy hanya digambar di sektor yang terlihat | Medan rumput dipecah jadi 4 sampai 8 sektor sudut di sekitar pusat medan (`uCenter`), tiap sektor satu mesh dengan bola batas yang ikut pusat medan; three.js membuang sektor di luar kerucut pandang. Shader tetap | 2 sampai 2,8 juta indeks per frame (15 sampai 22% pass utama); draw naik 6 sampai 12 | High | Opus 5.5 | high | sedang: goyang angin dan pudar LOD tidak boleh berubah; pusat medan bergerak tiap frame |
| F2 | Tiang lampu dan kepala lampu hanya yang di dalam kerucut pandang | Pilih instance di CPU dengan uji bola terhadap kerucut pandang yang dilebarkan (cadangan sudut), diulang bila kamera berputar atau bergeser cukup jauh. Pola sama dengan `SHP` (bayangan 20d) dan probe 44f | 1,2 sampai 1,5 juta | Medium | Sonnet 5.5 | medium | rendah |
| F3 | Gedung kota: sama dengan F2 untuk `cityMeshes` di pass utama | Atribut pengganti ketiga (matriks, warna, `aStyle`), dipilih dengan kerucut pandang; pass bayangan tetap memakai `SHP` | 0,7 sampai 1 juta | High | Opus 5.5 | high | sedang: gedung jauh di seberang silinder terlihat saat menengadah, kerucut harus benar di kerangka silinder |
| F4 | Mobil lalu lintas: hanya yang di dalam kerucut pandang dan 900 m | Pilih per frame dari posisi simulasi (rumus `shpCars`), salin atribut instance ke geometri pengganti | 1 sampai 1,2 juta | Medium | Sonnet 5.5 | medium | rendah-sedang: biaya CPU loop mobil tiap frame (perlu diukur, sekitar 0,2 sampai 0,5 ms) |
| F5 | Orang: ember per tingkat detail hanya berisi orang dalam kerucut pandang | Sama dengan F4 di `updatePedsNew()` | 0,5 sampai 0,7 juta | Medium | Sonnet 5.5 | medium | rendah |
| F6 | Ukur sumber frame tersendat (5 sampai 31 frame di atas 50 ms per 10 detik di GTX 1060) | Profil CPU per frame (`performance.mark` di `frameRaw`) di GTX 1060 dan M1, cari kerja berkala (pemilihan bayangan `SHP` tiap 12 m, perabot, lalu lintas, salinan instance) | belum tahu: ini tersendat, bukan FPS rata-rata | Medium | Sonnet 5.5 | medium | tidak ada (hanya ukur) |

Urutan yang disarankan: F2 dan F4 dulu (paling sederhana, pola sudah ada), lalu F1 (hemat terbesar), lalu F3 dan F5. F6 dijalankan Bhakti di GTX 1060 kapan saja.

Perkiraan bila F1 sampai F5 dikerjakan: indeks pass utama dari 12,9 juta menjadi sekitar 6,5 sampai 7,5 juta. Ini hitungan dari angka di atas, bukan hasil implementasi. Seberapa besar FPS naik tergantung apakah GPU tertahan di verteks atau piksel; data 15 November (pass scene 17 sampai 20 ms di kota) belum memisahkan keduanya.

## Probe kaca 44f (fitur baru, sudah dirampingkan)

| Versi | Indeks per muka (juta) | Draw per muka | Muka per frame (Ultra) | Rata-rata tambahan per frame |
| --- | --- | --- | --- | --- |
| Pertama (semua objek) | 14,6 | 255 | 1 | 113% verteks pass utama |
| Sekarang | 3,3 | 236 | 1/3 (Tinggi 1/6, diam 1/12) | sekitar 8,5% verteks pass utama, 8% dari semua draw per frame |

Yang dilakukan: instance statis besar (gedung, tiang, peralatan atap) disalin hanya yang dalam 170 m dari probe; mobil lalu lintas dipilih dengan jarak; rumput, gandum / jagung, daun gugur, burung, orang, dan impostor pohon tidak digambar di probe (tak terbaca di muka 128 px). Bila masih terasa berat di GTX 1060 atau M1, probe bisa dimatikan dengan `?kacaprobe=0` (kaca kembali ke model lama untuk pandangan tegak lurus).

## Yang tidak disarankan (menurunkan kualitas)

| Opsi | Dampak |
| --- | --- |
| DPR Ultra 2,0 ke 1,5 di M1 | Piksel turun 44%, gambar lebih lembut |
| Kepadatan rumput dikurangi | Rumput lebih jarang |
| Bayangan matahari tiap 2 frame | Bayangan mobil, orang, daun tertinggal; matahari bergerak terus di kerangka berputar |
| Probe kaca dimatikan di Ultra | Kaca tegak lurus kembali memantulkan model lama |

## Batas

- Satu lokasi diukur (rumah dekat Pusat New York, siang, Ultra). Bukit, hutan, dan ladang punya campuran berbeda (rumput lebih banyak, gedung lebih sedikit).
- Persentase hemat F1 sampai F5 bergantung arah pandang: menengadah ke seberang silinder melihat lebih banyak instance.
- FPS asli hanya bisa diukur Bhakti di GTX 1060 dan M1.

# Bagian 2: sisi piksel (19 Desember 2026)

Permintaan Bhakti: "Analisa juga sisi piksel". Analisa saja, belum ada kode yang diubah.

## Ringkasan

- Di kota, sebagian besar biaya piksel ada di shader gedung, dan tiap piksel gedung diwarnai 3,2 sampai 3,6 kali. Fasad yang tertutup gedung lain di depannya tetap dihitung penuh, sebab instance gedung digambar tanpa urutan dekat ke jauh.
- Di hutan, biaya terbesar kedua adalah bayangan daun di peta dekat (40 m, texel 2 cm). Pass ini tidak bergantung resolusi layar.
- Efek layar penuh (GTAO, bloom, sinar, TAA, komposit) kecil: sekitar 7 sampai 13% frame. Kaca SSR, probe 44f, dan detail material masing-masing di bawah 3% pass scene.

## Cara ukur

- Sandbox SwiftShader (GPU tiruan di CPU), Ultra, siang, cuaca cerah. Waktu tiap pass diukur dengan sinkronisasi baca piksel sebelum dan sesudah render.
- Tiap lokasi diukur di dua ukuran: 640 x 360 dan 1280 x 720 (4 kali piksel). Selisihnya memisahkan biaya per piksel dari biaya tetap (verteks, draw).
- Biaya per kategori: pass scene diukur ulang dengan satu kelompok disembunyikan.
- Overdraw gedung: semua benda selain gedung disembunyikan, lalu gedung digambar dengan shader pencacah (tiap fragmen menambah 1). Ini menghitung piksel yang tertutup gedung dan fragmen yang benar-benar diwarnai dengan urutan gambar sekarang.
- Angka ms di bawah adalah waktu SwiftShader, bukan GPU asli. Yang bisa dipakai adalah perbandingannya. Perkiraan 1080p adalah hitungan (biaya tetap + 9 x biaya piksel 640 x 360), bukan hasil ukur.

## Data

### Waktu pass (ms SwiftShader per frame)

| Lokasi | Ukuran | Bayangan (6 pass) | Scene | Efek layar penuh | Biaya piksel scene (dari selisih) |
| --- | --- | --- | --- | --- | --- |
| Pusat New York | 640 x 360 | 1.114 | 4.615 | 143 | 1.386 per 640 x 360 |
| Pusat New York | 1280 x 720 | 1.074 | 8.773 | 543 | |
| Puncak bukit | 640 x 360 | 1.484 | 5.391 | 162 | 647 |
| Puncak bukit | 1280 x 720 | 1.292 | 7.331 | 551 | |
| Hutan lebat | 640 x 360 | 3.964 | 4.325 | 151 | 1.022 |
| Hutan lebat | 1280 x 720 | 4.094 | 7.391 | 561 | |
| Rumah Cooper (ladang) | 640 x 360 | 1.131 | 3.210 | 144 | 411 |
| Rumah Cooper (ladang) | 1280 x 720 | 1.257 | 4.442 | 532 | |

Perkiraan pembagian frame di 1080p (hitungan, SwiftShader):

| Lokasi | Scene | Bayangan | Efek layar penuh |
| --- | --- | --- | --- |
| Pusat New York | 87% | 6% | 7% |
| Puncak bukit | 80% | 11% | 9% |
| Hutan lebat | 70% | 23% | 7% |
| Rumah Cooper | 73% | 13% | 13% |

### Siapa yang mahal di pass scene (640 x 360, ms dihemat bila disembunyikan)

| Kelompok | New York | Bukit | Hutan | Ladang |
| --- | --- | --- | --- | --- |
| Gedung kota | 1.956 | 526 | 301 | 633 |
| Tanah | 687 | 1.300 | 322 | 404 |
| Rumput | 112 | 630 | 95 | 182 |
| Pohon | 301 | 410 | 314 | kecil |
| Benda tembus pandang (kaca, dll) | 244 | 638 | kecil | 110 |

Derau antar-run sekitar 150 ms; angka kecil dan negatif tidak berarti. Di New York, biaya piksel gedung saja (dari selisih dua ukuran) = 1.103 dari 1.386 ms biaya piksel scene, atau 80%.

### Fitur di dalam shader (New York 1280 x 720, scene 8.800 ms)

| Dimatikan sementara | Hemat | Arti |
| --- | --- | --- |
| Bayangan matahari (sampel peta) | sekitar 750 ms (8,5%) | sampel bayangan per piksel sudah punya jalan pintas bila tidak ada penghalang |
| Probe kaca 44f | sekitar 200 ms | kecil |
| SSR semua | sekitar 150 ms | kecil |
| Detail material | sekitar 100 ms | kecil |
| Kaca SSR saja, peta dekat, bayangan cap | dalam derau | |

Di hutan semua saklar ini dalam derau. Jadi mahalnya shader gedung adalah pewarnaan fasad itu sendiri (jendela, ruangan, cahaya), bukan satu fitur tertentu.

### Overdraw gedung (New York, 1280 x 720)

| Arah pandang | Piksel tertutup gedung | Fragmen gedung tanpa uji kedalaman | Fragmen diwarnai dengan urutan sekarang | Rata-rata pewarnaan per piksel |
| --- | --- | --- | --- | --- |
| Arah awal | 631.174 (68% layar) | 5.580.943 | 2.251.965 | 3,6 kali |
| Menoleh 70 derajat | 591.714 | 4.642.489 | 1.894.708 | 3,2 kali |
| Menengadah | 679.611 | 5.099.470 | 2.112.188 | 3,1 kali |

Dengan urutan ideal (yang terdekat lebih dulu), tiap piksel gedung cukup diwarnai sekali. Artinya sekitar 70% pewarnaan gedung sekarang terbuang ke fasad yang akhirnya tertutup.

## Usulan sisi piksel (gambar identik)

| # | Isi | Cara | Perkiraan hemat | Effort | Model | Thinking | Risiko |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X1 | Pass kedalaman gedung sebelum pass scene | Mesh pendamping per jenis gedung, berbagi geometri dan atribut instance, bahan klon gedung dengan `colorWrite = false` (program shader sama, jadi tidak ada program baru), digambar paling awal (`renderOrder` rendah). Pass utama lalu hanya mewarnai fasad terdepan (uji kedalaman sama atau lebih dekat) | Sekitar 70% pewarnaan gedung, di kota sekitar 40% pass scene (hitungan SwiftShader); di bukit dan ladang lebih kecil | Medium | Sonnet 5.5 | medium | rendah-sedang: menambah satu kali verteks gedung (1,5 juta indeks, jadi lebih murah bila F3 juga dikerjakan); kaca tembus pandang dan gedung yang ikut ditimpa efek (kabut, TAA) tidak berubah |
| X2 | Hal yang sama untuk tanah dan pohon dekat bila X1 terbukti | Sama dengan X1; tanah digambar sebelum gedung sehingga piksel tanah di bawah gedung ikut diwarnai | Tanah di New York sekitar 4% pass scene (perkiraan 1080p) | Medium | Sonnet 5.5 | medium | rendah |
| X3 | Komposit: jarak pandang per piksel dihitung sekali | `viewDist` (baca kedalaman + matriks) dipanggil ulang di sinar matahari, kabut lampu, GTAO, kabut pagi; hitung sekali dan bagikan | Sebagian pass komposit (komposit sekitar separuh efek layar penuh, 3 sampai 6% frame) | Low | Sonnet 5.5 | low | sangat rendah |
| X4 | Bayangan statis disimpan saat kamera bayangan tidak bergeser | Pass bayangan buram (gedung, tanah, rumah) digambar ke peta simpanan; tiap frame peta disalin lalu hanya benda bergerak (mobil, orang, daun) yang digambar ulang. Kamera bayangan sudah dikunci ke kisi texel, jadi selama pemain diam atau lambat hasilnya identik | Pass bayangan buram = sekitar 85% dari 1.100 ms bayangan di New York; saat diam sebagian besar hemat (mobil dan orang tetap digambar ulang), saat berjalan kecil | High | Opus 5.5 | high | sedang: menyentuh `shUnroll` / pass bayangan (wajib High), uji M1 |
| X5 | Bayangan daun peta dekat (hutan): urutan gambar daun dari atas | Instance daun diurutkan dari yang paling dekat ke cahaya, agar lapisan daun di bawah gagal uji kedalaman lebih awal | Belum tahu: perlu diukur dulu (pass ini 2.186 ms di hutan, sekitar 12% frame perkiraan 1080p) | Medium | Opus 5.5 | high | sedang: manfaatnya tergantung GPU (shader dengan `discard`) |

Urutan yang disarankan: X1 dulu (hemat terbesar di kota, tidak menyentuh bayangan), lalu X3 (kecil tapi mudah), lalu X4 dan X5 setelah ada data GTX 1060 / M1 dari F6.

## Pilihan yang menurunkan kualitas (tidak disarankan, untuk perbandingan)

| Opsi | Dampak piksel | Akibat visual |
| --- | --- | --- |
| Ultra di M1: DPR 2,0 ke 1,5 | Piksel turun 44%; di kota biaya piksel adalah sebagian besar frame | Gambar lebih lembut di layar Retina |
| Upscaling TAA yang sudah ada (`?taau=1`) di skala 0,75 | Piksel scene turun 44% | Detail halus sedikit lebih lembut, terutama saat bergerak |
| Peta bayangan dekat 2048 ke 1024 (texel 4 cm) | Pass daun dekat turun sekitar 4 kali | Celah daun di bayangan dekat lebih kasar |
| Matikan probe kaca 44f (`?kacaprobe=0`) | Sekitar 200 ms dari 8.800 di kota (SwiftShader) | Kaca berhadapan kembali ke model lama |

## Batas bagian 2

- SwiftShader menjalankan shader di CPU. Perbandingan antar pass bisa dipakai, angka mutlaknya tidak. Di GPU asli bagian verteks biasanya lebih murah, jadi bagian piksel kemungkinan lebih besar dari tabel di atas (inferensi).
- Overdraw dihitung untuk gedung saja, dengan benda lain disembunyikan. Pohon dan orang di depan gedung sedikit mengurangi fragmen yang benar-benar diwarnai.
- Satu arah siang per lokasi; malam (kabut lampu) dan hujan tidak diukur.

# Bagian 3: status pengerjaan (19 Desember 2026)

| Usulan | Status | Hasil di sandbox |
| --- | --- | --- |
| F2 tiang lampu, F3 gedung kota, F4 mobil lalu lintas | Dikerjakan (`MCULL`, saklar `?pilah=0`) | 0 piksel beda dibanding tanpa pemilahan (4 arah pandang); indeks pass utama turun 18 sampai 30%; biaya CPU 0,2 sampai 0,4 ms per frame |
| X3 komposit | Dikerjakan | rumus sama, hanya tidak diulang |
| X1 pass kedalaman gedung | Dikerjakan, mati otomatis di GPU ubin (Apple, PowerVR, Mali), saklar `?kedalaman=0|1` | 0 piksel beda. SwiftShader tidak membuang fragmen lebih awal (tanpa early-z), jadi di sandbox pass ini justru lebih lambat (9,1 ke 13,5 s); manfaatnya hanya bisa diukur di GTX 1060 |
| F1 rumput, F5 orang | Dikerjakan di shader verteks (`vegOut`, saklar `?pilah=0`) | 0 piksel beda di kota dan bukit |
| X2 tanah | Tercakup X1: pass kedalaman gedung digambar sebelum tanah, jadi tanah di bawah gedung tidak lagi diwarnai | |
| F6 alat ukur | Dikerjakan: `?ukur=1` | panel kiri bawah dan tombol Unduh laporan (JSON) |
| X4 bayangan statis, X5 urutan daun | Belum, menunggu laporan F6 dari GTX 1060 dan M1 | X4 berisiko bayangan basi bila ada benda bergerak yang salah golong; X5 tidak bisa diukur di sandbox |
