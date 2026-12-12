# Rencana tahap 34: realisme gedung Copper Corn Station

Per 11 Desember 2026 · Status: 34a-34d, 34f-34j selesai di sandbox (menunggu uji FPS dan visual di GTX 1060 dan M1), 34e dilewati sampai FPS terukur · Cabang: `claude/realisme-gedung` (dari `main` setelah PR #1), dilanjutkan di `claude/project-thread-0i6c84`

## Ringkasan

- Gedung sekarang berupa kotak (sekitar 20.995 gedung di seluruh stasiun) dengan fasad yang digambar shader `BUILD_FS` (15 gaya, ruangan maya di balik jendela, nyala malam bertingkat, pantulan ngarai kota). Kekurangan terbesar bukan di warna, tetapi di **kedalaman**: jendela, rangka, lis, dan dinding pembatas atap semuanya rata, sehingga dari dekat dan dari sudut miring gedung terbaca sebagai kotak bergambar.
- Target "realisme naik 100%" tidak bisa diukur langsung. Rencana ini memakai ukuran yang bisa dicek: foto banding sebelum dan sesudah di 6 titik tetap (siang, senja, malam), dinilai Bhakti. Urutan langkah disusun dari dampak terbesar per milidetik GPU.
- Anggaran FPS sempit. GTX 1060 di kota (preset Tinggi) sudah 50,1-57,3 FPS dengan pass scene 14-16 ms (`docs/app/hasil-uji-gtx1060.md`). Data M1 belum ada. Karena itu semua fitur baru hanya aktif di Ultra dan Tinggi, punya saklar `?gedung=0`, dan langkah pertama adalah mengukur dulu (34a).

## Kondisi sekarang (audit dari kode)

| Aspek | Yang sudah ada | Kekurangan yang terlihat |
| --- | --- | --- |
| Bentuk dan massa | Kotak `flat`, atap pelana / perisai / gambrel untuk rumah, silo; menara batu bertingkat mundur (22b), menara kaca di atas atap rendah (22f), lis atap gaya 14 | Hampir semua siluet kotak lurus; puncak menara datar; tidak ada sudut terpancung, bentuk L, atau mahkota |
| Fasad | 15 gaya di `BUILD_FS`; bata per buah, batu potong, plester, seng, papan; pelapukan 32f, plint 32h, ambang jendela 32g (digambar) | Semua relief hanya digambar: tidak ada paralaks saat kamera bergerak, tidak ada bayangan rangka di kaca |
| Jendela | Jarak mullion, tinggi lantai, pola kaca, tint, dan rangka per gedung (21d, 21e) | Kaca sebidang dengan dinding (tanpa ceruk); semua kaca satu bidang datar sempurna |
| Interior dan pantulan | Ruangan maya 14c (meja, kisi lampu, kerai), hilang di 35-100 m; pantulan model ngarai kota 21e; isi toko per papan nama 32j | Pantulan tidak terdistorsi (kaca nyata sedikit bergelombang); ruangan tanpa variasi kedalaman lantai / lobi tinggi ganda |
| Material | Warna dan pola per bahan; kilau kaca lewat Fresnel | Dinding tidak punya kekasaran / kilau per bahan (panel logam, terakota, beton ekspos sama-sama matte) |
| Cahaya siang | `stationLight` + GTAO (V3, Ultra dan Tinggi) | Tidak ada AO yang dibakar per fasad (kaki gedung, sudut dalam, bawah lis) di preset tanpa GTAO; kaca tidak memantulkan kilau sunline |
| Cahaya malam | Nyala per lantai / blok / jendela, warna kantor / hunian, lobi terang, lampu mahkota, lampu merah atap, neon toko 22a | Fasad tidak disorot lampu (uplight / wall washer); cahaya lobi dan toko tidak tumpah ke trotoar |
| Atap | Kerikil + dinding pembatas **digambar**; peralatan atap = kotak polos (AC, ruang mesin lift, tangki air) dalam 1 InstancedMesh | Dinding pembatas rata; peralatan atap tanpa bentuk (tanpa kipas, kaki tangki, pintu ruang mesin) |
| Variasi | Warna per gedung, `vSeed`, kerai per ruangan, AC jendela, tangga darurat, kanopi (22c) | Keadaan jendela (terbuka, kerai setengah, tirai) dan pelapukan masih mirip antar gedung di blok yang sama |
| Jauh (seberang silinder, 1-2 km) | LOD per sumbu jendela jadi pita lantai | Belum dicek ulang setelah semua tambahan; risiko kedip / moire |

## Apa yang realistis di browser (WebGL2, three.js 0.186.1, tanpa addon)

| Bisa dicapai | Tidak bisa atau terlalu mahal |
| --- | --- |
| Kedalaman jendela lewat paralaks di shader (ceruk 10-30 cm, rangka, ambang, bayangan matahari di ceruk) tanpa menambah geometri | Ray tracing / path tracing untuk pantulan dan cahaya tidak langsung yang akurat |
| Geometri relief nyata (sirip, lis, dinding pembatas) hanya untuk gedung dekat, lewat "himpunan dekat" yang diperbarui per sel kamera (pola seperti `MOBIL.near`) | Geometri relief untuk 21.000 gedung sekaligus (jutaan segitiga, juga di pass bayangan) |
| Mahkota menara, sudut terpancung, podium + menara sebagai instance tambahan (tanpa mengubah collider tanah) | Pantulan cermin sungguhan antar gedung (cubemap per gedung) |
| Material per bahan (kekasaran, kilau, Fresnel) di `BUILD_FS` | Tekstur foto beresolusi tinggi per gedung (memori GPU dan waktu muat; juga melanggar aturan aset satu file bila banyak) |
| AO dibakar per fasad (rumus, bukan tekstur), uplight malam, tumpahan cahaya lobi ke trotoar lewat `nightLight` | Bayangan lembut dari setiap lampu malam |
| Distorsi kecil pantulan kaca (gelombang kaca float) dan kilau sunline | Interior 3D sungguhan yang bisa dimasuki di semua gedung |

## Anggaran FPS

| Item | GTX 1060 (data) | M1 (data) |
| --- | --- | --- |
| Kota, Tinggi, sebelum tahap 33 | 50,1-57,3 FPS, pass scene 14-16 ms (C4, C7, C8) | Belum ada |
| Kota, Ultra | 46,5-49,1 FPS (uji 15 Nov sebelum A3; uji Ultra setelah A3 tidak sah karena jendela tidak aktif) | Belum ada |
| Dampak tahap 33 | Belum diukur | Belum diukur |

Aturan anggaran untuk tahap 34 (usulan, perlu disetujui):

- Total tambahan di pass scene kota: paling banyak sekitar 1,5 ms di GTX 1060 Tinggi (sekitar 10% dari 14-16 ms). Angka per langkah di tabel bawah adalah **perkiraan** dari jenis kerja (operasi shader per piksel atau segitiga tambahan), bukan ukuran. Angka sebenarnya diambil di 34a dan setelah tiap langkah.
- M1 menggambar di DPR 2 (sekitar 4x piksel layar 1080p), jadi kerja per piksel di `BUILD_FS` lebih berat di M1 daripada geometri tambahan. Langkah yang menambah operasi per piksel (34b, 34f, 34g) diberi batas jarak dan pudar.
- Sedang, Rendah, dan Hemat tidak berubah sama sekali (sama dengan tahap 33).

## Langkah

| Langkah | Fokus | Perubahan | Preset | Perkiraan biaya GTX 1060 Tinggi | Effort | Model | Thinking | File / fungsi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 34a | Ukur dulu | Titik foto banding tetap (6 titik: jalan pusat siang, jalan pusat malam, deret bata dekat, menara dari bawah, atap dari dek menara, seberang silinder) di skrip uji; saklar `?gedung=0` disiapkan; minta Bhakti mengukur C4 / C8 di GTX 1060 dan M1 dengan `?prof=1` sebelum langkah berikutnya | Semua | 0 | Medium | Sonnet 5.5 | medium | `tools/uji_gedung_banding.py` (baru), `REALISME` / `GEDUNG` di `index.html` |
| 34b | Kedalaman jendela | Paralaks ceruk di `BUILD_FS`: kaca mundur 12-30 cm per gaya, rangka dan ambang punya tebal, bayangan matahari dan AO di ceruk (arah matahari dari `stationLight`); interior 14c ikut digeser ke bidang kaca yang mundur; pudar ke versi rata di 60-120 m | Ultra, Tinggi | 0,3-0,8 ms (operasi per piksel) | High | Opus 5.5 | xhigh | `BUILD_FS` blok grid jendela dan 14c, `BUILD_VS` (`vDirO` sudah ada) |
| 34c | Atap | Dinding pembatas geometris (tinggi tetap dalam meter, bukan ikut skala tinggi gedung, lewat `aPart` di `BUILD_VS`); peralatan atap berbentuk: unit AC berkipas dan kisi, tangki air berkaki dan bersabuk, ruang mesin lift berpintu dan berventilasi, antena dan tiang penangkal petir; atap hijau di sebagian gedung rendah | Ultra, Tinggi (dinding pembatas semua preset bila murah) | 0,2-0,5 ms (segitiga, juga di pass bayangan) | Medium | Sonnet 5.5 | medium | `partsGeo` `flat`, `BUILD_VS`, blok peralatan atap (sekitar baris 6122), `SHP.stat` |
| 34d | Bentuk dan massa | Mahkota menara > 90 m (tingkat mundur, sirip, puncak bermahkota), sudut terpancung, podium + menara, bentuk L pada sebagian blok; hanya bagian atas tanpa collider baru; masuk `BUILD_LATE` agar urutan acak kota lama tetap | Semua (geometri murah, sedikit gedung) | 0,1-0,3 ms | High | Opus 5.5 | high | `ragamTower()`, `BUILD_LATE`, `building()`, `SHP.stat` |
| 34e | Relief dekat | Himpunan dekat (gedung dalam sekitar 120 m, diperbarui per sel 40 m): sirip mullion, lis lantai, pita batu, balkon sebagai geometri nyata di atas fasad shader; tidak ikut pass bayangan jauh | Ultra | 0,5-1,2 ms | High | Opus 5.5 | high | modul baru setelah `BUILD`, pola `MOBIL.near`, `warmFrame()` |
| 34f | Material dan kaca | Kekasaran dan kilau per bahan dinding (panel logam, terakota, beton ekspos, plester, bata), panel spandrel; kaca float dengan distorsi pantulan kecil per panel dan kilau sunline; tint kaca bervariasi per lantai sangat halus | Ultra, Tinggi | 0,2-0,5 ms | High | Opus 5.5 | xhigh | `BUILD_FS` blok bahan dinding dan kaca (21e), `farEnv()` hanya dibaca |
| 34g | Interior lanjutan | Ruangan 14c: lobi tinggi ganda di lantai dasar menara, kedalaman ruangan bervariasi, tirai / kerai setengah / terbuka, siluet tanaman dan rak; ruangan menyala malam punya warna lampu bervariasi (hangat, netral, layar biru) | Ultra, Tinggi | 0,2-0,4 ms | High | Opus 5.5 | high | `BUILD_FS` blok 14c |
| 34h | Cahaya siang dan malam | Siang: AO fasad dibakar per rumus (kaki gedung 0-3 m, sudut dalam, bawah lis dan kanopi) untuk preset tanpa GTAO dan sebagai pelengkap; malam: uplight fasad pada gedung batu dan menara terpilih, tumpahan cahaya lobi dan etalase ke trotoar | Ultra, Tinggi (AO fasad juga Sedang bila murah) | 0,2-0,6 ms | High | Opus 5.5 | xhigh | `BUILD_FS`; tumpahan cahaya lewat `nightLight` di `LIGHT_GLSL` (otomatis High) |
| 34i | Variasi antar gedung | Pelapukan per gedung dan per lantai (noda AC, bekas air hujan dari ambang), keadaan jendela per ruangan, warna rangka dan kaca berbeda di blok yang sama, papan nama dan reklame dinding | Semua yang sudah memakai 32f | 0-0,1 ms | Medium | Sonnet 5.5 | medium | `BUILD_FS` blok 32f dan 21d, `RAGAM_DET` |
| 34j | Jauh dan seberang silinder | Cek dan perbaiki kedip / moire semua tambahan di 300 m - 2 km dan dari dek menara; LOD paralaks, relief, dan material pudar dengan jejak piksel | Semua | 0 sampai negatif | Medium | Sonnet 5.5 | medium | `BUILD_FS`, pudar per `fwidth` |

Urutan kerja yang disarankan: 34a, lalu 34b dan 34c (dampak terbesar per milidetik), lalu ukur di GTX 1060 dan M1. Bila anggaran masih ada: 34d, 34f, 34h, 34i, 34g, 34j. 34e paling mahal dan dikerjakan terakhir, hanya bila hasil ukur memungkinkan.

## Catatan keamanan

- `BUILD_FS` sudah sekitar 670 baris dan termasuk shader terbesar di Copper. Tiap langkah shader menambah waktu kompilasi muat pertama (GTX 1060 sekarang 86-91 s dengan cache kosong, `hasil-uji-gtx1060.md` P1 / T2). Langkah yang menambah varian program harus dicek dengan `tools/ukur_muat.py cooper-station --cek` (0 program baru di frame pertama dan saat tombol).
- NaN di M1: paralaks (34b) membagi dengan komponen arah pandang yang bisa nol pada sudut menyinggung; pembagi wajib dijaga (`max(abs(x), 1e-4)` dengan tanda), tanpa `normalize()` vektor yang bisa nol, tanpa `pow()` basis negatif. SwiftShader tidak menampakkan NaN.
- 34h menyentuh `nightLight` di `LIGHT_GLSL`, jadi otomatis High menurut `CLAUDE.md` dan hanya dicek pemilik di GPU asli.
- 34c, 34d, 34e menambah instance yang membuat bayangan: daftarkan ke `SHP.stat` (bola batas per instance) agar pass bayangan tidak menggambar semuanya.
- "Pertahankan yang ada": `?gedung=0` mengembalikan tampilan sebelum tahap 34; urutan instance, angka acak kota, collider, dan `houseList` tidak berubah.

## Uji per langkah

| Uji | Kapan |
| --- | --- |
| `tools/ukur_muat.py cooper-station --cek` | Setelah tiap langkah |
| `tools/uji_jendela_gedung.py`, `tools/uji_gedung_malam.py`, `tools/uji_interior.py` | 34b, 34f, 34g, 34h, 34i |
| `tools/uji_cahaya_lanjut.py` | 34c, 34d, 34e, 34h (bayangan dan lampu malam) |
| `tools/uji_gedung_banding.py` (baru, 34a) | Foto banding 6 titik sebelum dan sesudah tiap langkah, untuk Bhakti |
| `?prof=1` di GTX 1060 dan M1 (Bhakti) | Setelah 34a (dasar), setelah 34b + 34c, lalu tiap langkah High berikutnya |

## Risiko visual yang perlu dicek pemilik

| Risiko | Langkah | GPU |
| --- | --- | --- |
| Ceruk jendela "berenang" (paralaks bergeser aneh) pada sudut sangat miring | 34b | Keduanya |
| Titik putih berkedip di tepi ceruk atau kaca | 34b, 34f | M1 |
| FPS kota turun di bawah 50 di Tinggi | Semua | GTX 1060 |
| Kedip / moire gedung seberang silinder | 34b, 34e, 34f | Keduanya, terutama M1 di DPR 2 |
| Muat pertama makin lama (kompilasi `BUILD_FS`) | 34b, 34f, 34g, 34h | GTX 1060 (Direct3D11) |

## Batasan rencana ini

- Biaya per langkah adalah perkiraan, bukan hasil ukur; sandbox SwiftShader tidak bisa mengukur waktu GPU asli.
- Dampak tahap 33 terhadap FPS belum diukur, jadi anggaran 1,5 ms mungkin sudah terpakai sebagian.
- Data M1 untuk kota Copper belum pernah diambil.

## Catatan pengerjaan

| Langkah | Hasil | Uji |
| --- | --- | --- |
| 34a | `GEDUNG` / `GEDUNG_DEF` (`#define GEDUNG34` di `BUILD_VS` dan `BUILD_FS`, belum dipakai: tampilan identik), `window.__station.GEDUNG`, skrip `tools/uji_gedung_banding.py` (G1-G6, baru dan `?gedung=0`, memakai ulang `uji_gpu_lokal.py`) | Sintaks JS lulus (`node --check` pada skrip modul). Sandbox sesi Claude Duet tidak punya Chromium dan tidak bisa mengambil three.js dari CDN, jadi uji muat `--cek` dan skrip banding belum dijalankan di sini |
| 34b | Ceruk jendela paralaks di `BUILD_FS` (blok `GEDUNG34` sebelum bagian kaca): kedalaman per gaya (kaca tirai 5 cm, bata 24 cm, batu 28 cm, beton 30 cm, rumah 10 cm, lainnya 12-15 cm, acak per gedung), kaca digeser `fxP / fyP` sesuai arah pandang, sisi ceruk (kusen dalam) dengan sisi atas gelap / bawah terang, AO di sudut kaca, interior 14c ikut tergeser. Pudar 60-120 m, hanya `uL_Detail` (Ultra, Tinggi). Bagian 32g dilewati saat paralaks aktif | Uji muat (Hemat, SwiftShader): 155 program saat muat, 0 di frame pertama dan saat P, P, Q, tanpa error shader. Foto satu gedung (bata, batu, kantor, apartemen, menara, rumah) baru vs `?gedung=0`: sisi ceruk tampak, 0 piksel NaN/Inf |
| 34c | Blok `if (GEDUNG.on)` sebelum perlintasan trem 12b-1. Bagian dekat lewat `FURN.kinds` (diperbarui tiap 20 m, radius LOD): dinding pembatas sungguhan 0,9-1,2 m x 0,25 m (`g34para`, 20.264 instance, menara ikon dikecualikan karena terasnya berpagar), kipas dan kisi unit AC (`g34fan`, `g34slat`), pintu, kisi ventilasi, dan atap kecil ruang mesin lift (`g34door`, `g34slab`), tiang penangkal petir di sudut gedung di atas 28 m (`g34rod`). Bagian global: 231 tangki air kayu berkaki dan bersabuk (kotak tangki lama disembunyikan), 123 tiang antena di gedung di atas 55 m, 338 atap hijau. Angka acak sendiri (34034); urutan acak kota dan `eq` tidak berubah. Tidak ikut pass bayangan. Semua preset (geometri murah); `GEDUNG.roof.n` berisi jumlahnya | Uji muat: 155 program, 0 di frame pertama dan saat tombol. Foto satu gedung dari atas (bata, apartemen, menara, tangki): bentuk benar, 0 NaN. Catatan: foto kota penuh dari atas atap di SwiftShader kehabisan memori, juga di `?gedung=0`, jadi uji memakai adegan kecil |
| 34d | `MAHKOTA` (sebelum `buildMat`): menara kaca / kantor berpuncak > 90 m (termasuk menara 22f) mendapat satu dari tiga mahkota: tingkat mundur berjendela (45%), dinding penyekat mesin gaya 14 setinggi 5-7 m (30%), atau rangka mahkota terbuka 8-14 m (25%). Masuk akhir `BUILD.flat` dengan penanda `e[11] = 2`: tanpa collider, tidak di peta, tanpa peralatan atap (loop peralatan 22f kini hanya penanda 1), angka acak sendiri (34044). Podium, bentuk L, dan sudut terpancung tidak dikerjakan: semuanya mengubah tapak gedung, collider, trotoar, dan jalur pejalan kaki (melanggar 'pertahankan yang ada') | Uji muat: 155 program, 0 di frame pertama dan saat tombol. Foto ketiga jenis mahkota bersama gedung sekitarnya: bentuk dan jendela benar, 0 NaN |
| 34f | `BUILD_FS` (blok `GEDUNG34`, Ultra dan Tinggi): kilap per bahan lewat `farEnv` (daratan seberang, end cap, sunline) dengan kekasaran sendiri: panel dan rangka aluminium menara kaca (kuat, halus), seng gudang / hanggar (lemah, kasar), batu poles lantai dasar gaya 13 dan cat apartemen (Fresnel lemah); bata, plester, kayu tetap matte; pudar 200-400 m. Kaca: gelombang rol kaca float (pantulan bergelombang per tinggi, amplitudo 0,006 rad) dan tint per lantai +-3%. Kilau sunline di kaca sudah ada sejak 20b (lewat `farEnv`), tidak ditambah lagi | Uji muat: 155 program, 0 di frame pertama dan saat tombol. Foto satu gedung (9 gedung, termasuk gudang dan menara) baru vs `?gedung=0`: 0 NaN; batas pantulan di seng gudang terlalu tajam pada kilap 0,3, diturunkan ke 0,15 |
| 34h | `BUILD_FS` (blok `GEDUNG34`, Ultra dan Tinggi): AO kaki dinding sampai 3 m (pelengkap AO 1,2 m lama, juga di pertemuan tingkat atas dengan atap di bawahnya), bayangan lis 0,8 m di bawah puncak gedung bata dan batu; malam: lampu sorot dari tanah di 45% gedung batu, 20% bata, 70% gereja, 12% kantor (kolam cahaya tiap 5-7 m, melebar dan pudar ke atas, 3 dari 4 hangat). Tumpahan cahaya lobi dan etalase ke trotoar tidak dikerjakan: perlu mengubah `nightLight` di `LIGHT_GLSL` yang dipakai semua permukaan (otomatis High, hanya bisa dicek di GPU asli) | Uji muat: 155 program, 0 di frame pertama dan saat tombol. Foto malam 21:30 (9 gedung): lampu sorot tampak di gedung batu, 0 NaN |
| 34i | `BUILD_FS` (blok `GEDUNG34` di dalam pelapukan 32f dan di rangka, Ultra dan Tinggi): noda karat / air 3-6 m di bawah 8% jendela (bekas unit AC, talang bocor), lantai dicat ulang berbeda (plester, apartemen, sekolah; +-2,5%), 19% jendela sudah diganti (rangka PVC putih atau kayu tua) di kantor, apartemen, bata, batu, 15% kaca pengganti sedikit kehijauan. Papan reklame dinding tidak ditambah (papan toko 32j sudah ada; dinding samping tanpa jendela tidak dikenali shader) | Uji muat: 155 program, 0 di frame pertama dan saat tombol. Foto satu gedung baru vs `?gedung=0`: rangka pengganti tampak, 0 NaN |
| 34g | `BUILD_FS` blok 14c (`GEDUNG34`, Ultra dan Tinggi): kedalaman ruangan bervariasi per ruangan (hunian 75-125%, kantor 85-115%), lobi tinggi ganda di dua lantai dasar menara kaca > 40 m, tanaman pot di sudut 25-30% ruangan, rak buku / lemari di dinding samping 30% ruangan, lampu hunian bervariasi (20% LED putih, 7% cahaya TV biru berkedip dengan lampu plafon mati) | Uji muat: 155 program, 0 di frame pertama dan saat tombol. Foto malam dekat (apartemen, menara, bata): 0 NaN |
| 34j | Pemeriksaan jarak jauh semua tambahan 34b-34i: lampu sorot 34h dirata-ratakan saat jarak antar-lampu di bawah sekitar 8 piksel (tanpa moire), tint kaca per lantai dan kaca pengganti pudar saat lantai / jendela lebih kecil dari 1 piksel, tiang penangkal petir 3,5 cm hanya sampai 90 m (dulu 220 m, berkedip), tiang antena diperbesar ke diameter 0,3-0,54 m. Yang lain sudah pudar sejak awal (34b 60-120 m, 34f 200-400 m dan `detail`, 34i lewat `fwU` / `fwx`, 34g lewat `kI`) | Uji muat: 155 program, 0 di frame pertama dan saat tombol. Foto seberang silinder (G6, detail dipaksa nyala): tidak tampak moire pada 640 piksel; kedip hanya bisa dinilai bergerak di GPU asli |
| 34e | Tidak dikerjakan. Langkah termahal (perkiraan 0,5-1,2 ms) dan rencana mensyaratkan hasil ukur dulu; perkiraan 34b-34j sendiri sudah 1-2,5 ms, sedangkan anggaran 1,5 ms. Sandbox SwiftShader tidak bisa mengukur waktu GPU | - |

Uji yang diminta dari Bhakti setelah 34j (baru vs lama dalam satu jalan): `python tools/uji_gedung_banding.py --preset ultra,tinggi` di GTX 1060 dan M1 (di M1 juga `--preset tinggi,sedang` bila Tinggi terlalu berat). Selisih FPS dan ms scene kolom baru vs `?gedung=0` = biaya tahap 34; bila Tinggi di GTX 1060 turun lebih dari sekitar 1,5 ms, langkah shader bisa dimatikan satu per satu untuk mencari yang paling mahal.
