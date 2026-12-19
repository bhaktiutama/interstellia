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
