# Rencana tahap 33: realisme objek Copper Corn Station

Permintaan pemilik (Bhakti): "improve visual di interstellia experience copper corn station, terutama membuat realisme semua objek-nya lebih meningkat". Cakupan diperluas: semua langkah, termasuk High, dengan syarat satu commit per langkah High.

## Ringkasan

| Hal | Isi |
| --- | --- |
| Temuan audit | Bangunan, jalan, mobil, orang, pohon, rumput, air, langit, lambung luar, dan shuttle sudah melewati banyak tahap realisme (21-32, V1-V5, X1-X4). Yang masih paling kasar di mata pemain: benda kecil dari kotak berwarna datar (tiang lampu, bangku, tempat sampah, hidran, pot, kotak surat, kotak panel, lampu lalu lintas), halte dan badan trem, serta air yang warnanya sama di seluruh badan air |
| Pendekatan | Geometri lebih benar (penampang bulat / segi delapan, lengkung, bevel, kap), bayangan sentuh dibakar ke warna titik, `specMat` per jenis (kilap cat, kayu, beton), variasi warna per instance, lalu langkah High di shader (klas material, tepi air, makro medan) dan bayangan tiang |
| Tanpa aset baru | Semua prosedural (geometri kode dan GLSL), tidak ada aset pihak ketiga baru, tidak ada teks UI baru (tidak ada entri `I18N.en` baru) |
| Saklar | `?realisme=0` = tampilan sebelum tahap 33 (objek lama, shader lama). Bagian shader ikut `uL_Detail` (hanya Ultra dan Tinggi) |
| Urutan | 1. Low dan Medium (33a-33f) satu komit (`4b4ecd9`); 2. High satu komit per langkah supaya bisa di-`git revert` sendiri: 33h `357b226`, 33i `b0b397d`, 33g `5cd0e3e`; 33j dibatalkan (`98839cd`, hanya dokumen) |
| Uji | `tools/ukur_muat.py cooper-station --cek` (0 program baru di frame pertama dan saat tombol), uji bawaan terkait (`uji_pantulan.py`, `uji_cahaya_lanjut.py`, `uji_suasana.py`), pemeriksaan manual NaN M1 di tiap shader baru. Visual dan FPS dinilai pemilik di GTX 1060 dan M1 |

## Audit realisme saat ini

Nilai 1-5 (5 = sudah meyakinkan dari dekat). Dasar: baca kode tiap area dan tangkapan layar audit di titik bangku, hidran, pusat kota, halte, danau, bukit, rumah Cooper, baseball.

| Kelompok objek | Nilai | Yang sudah ada | Celah yang tersisa | Langkah |
| --- | --- | --- | --- | --- |
| Gedung kota | 4 | `BUILD_FS`: jendela, ruangan, bata, batu, pelapukan, papan nama (21, 22, 32) | Detail kecil di atap; tidak disentuh | - |
| Jalan, trotoar | 4 | Aspal berjalur ban, retak, tambalan, petak beton (32) | Cukup | - |
| Mobil | 4 | Bentuk detail dan cat berlapis (26) | Cukup | - |
| Orang | 3 | Model GLB, animasi, payung (28) | Gaya kartun asetnya; tidak bisa diperbaiki tanpa aset baru | - |
| Pohon, rumput, jagung | 4 | 21 jenis, tajuk padat, rumput FluffyGrass (25, 27, 29) | Cukup | - |
| Air (sungai, danau, kolam) | 3 | Gelombang, Fresnel, pantulan ruang layar (23) | Satu warna dalam untuk semua; tepi tanpa buih; tidak ada gradasi kedalaman | 33h |
| Medan dan ladang jauh | 3 | Peta lahan, baris tanaman dekat, jalan tanah | Petak jauh rata (warna datar), lereng bukit hanya rumput | 33i |
| Langit, Saturnus, bulan | 5 | Cincin, bayangan cincin dan planet, bulan prosedural (7, 30, 31) | Cukup | - |
| Lambung luar | 4 | Blok, jendela, utilitas, cahaya planet (X1, X2) | Cukup | - |
| Shuttle KS-07, motor | 4 | Panel, kotor, kokpit; motor GLB (V2, M3e, 19c) | Shuttle dipakai bersama Millar dan Gargantua; tidak diubah di tahap ini | - |
| Tiang lampu jalan | 2 | `specMat` cat logam | Tiang persegi dari kotak, lengan lurus, kepala berupa pelat; ribuan di setiap jalan | 33a |
| Perabot kota (bangku, tempat sampah, hidran, pot, kotak surat, kotak panel, lampu lalu lintas) | 2 | Instancing, LOD radius, bayangan | `MeshBasicMaterial` warna titik datar, tanpa kilap, kotak polos, warna sama semua instance | 33b |
| Halte trem | 1 | Atap dan peron dari kotak `prop` | Atap pelat, dua tiang, bangku balok; tanpa dinding, tanpa papan jadwal | 33c |
| Badan trem | 3 | Interior, kursi, lampu malam, kaca bening | Ujung kotak datar, tanpa pantograf, tanpa rok, tanpa detail pintu | 33d |
| Lapangan baseball | 3 | Decal bergaris, pagar, tribun | Pola potong terlalu pudar, tanah infield rata | 33e |
| Benda `props` (rel, peron, rak, meja) | 2 | Kotak instans | Tanpa kilap dan detail material | 33f |
| Detail material (kayu, beton, cat) | 3 | `matDetail` satu rumus untuk semua | Tidak membedakan kayu, beton, cat | 33g |
| Bayangan tiang dan perabot | 2 | Perabot bergambar bayangan lewat lapisan 1 | Tiang lampu tidak melempar bayangan | 33j |

## Langkah

Kolom Effort, Model, Thinking mengikuti tabel di `CLAUDE.md`. Semua langkah dikerjakan di sesi ini oleh Sonnet 5.5; langkah High (33g-33j) sebaiknya ditinjau ulang oleh Opus 5.5 sebelum dianggap final.

| Langkah | Objek | Perubahan | Effort | Model | Thinking | File / fungsi yang disentuh |
| --- | --- | --- | --- | --- | --- | --- |
| 33a | Tiang lampu jalan | Tiang segi delapan meruncing, alas bertingkat, kerah, lengan melengkung lima titik, rumah lampu dan kap berbentuk frustum; bayangan sentuh dibakar ke warna titik; kepala bercahaya (`heads`) tidak bergeser (kolam cahaya analitik tetap benar). Tiang cincin 9 m (kotak di `prop`) tidak diubah | Medium | Sonnet 5.5 | medium | `index.html` `G33` (pembantu geometri), `lampPole33()` di blok `poleGeo` TAHAP 10, `REALISME` |
| 33b | Perabot kota | Bangku (4 papan duduk, 3 papan sandaran miring, rangka besi cor dengan sandaran tangan dan palang), tempat sampah (badan bulat, dua sabuk, bibir, kubah tutup, lubang buang), hidran (flens, laras meruncing, kubah bonet, mur lima sisi, dua nozzle samping dan satu nozzle pompa bertutup kuningan), pot (beton bertepi miring, tanah, semak bergumpal, bunga di permukaan semak), kotak surat (badan bertepi miring, kubah, celah, gagang, kaki berpalang), kotak panel (alas, atap menjorok, celah pintu, gagang, kisi), lampu lalu lintas (tiang meruncing berkerah, lengan melengkung, kepala bertepi miring dengan visor, kotak penyeberang, tombol, papan nama berbingkai); `specMat` per jenis (`SPEC33`); warna per instance lewat `instanceColor` (`TINT33`, hash posisi, bukan `rnd()` kota); bayangan sentuh dibakar. Bangku terminal ikut geometri baru | Medium | Sonnet 5.5 | medium | `FURN` blok `GEO`, `furn33()`, `SPEC33`, `TINT33`, pembuatan mesh (`FURN.kinds[kind].cols`), `updateFurniture()` (sudah menyalin `K.cols`) |
| 33c | Halte trem | Atap miring 2,3 derajat berlapis (penutup, lapisan bawah, fasia, talang), kasau dengan celah untuk lampu halte, balok belakang, pelat kaki tiang, bangku 5 papan bersandaran, papan nama berpiktogram trem, decal lantai peron (sambungan pelat beton, jalur pemandu kuning bertitik). Tanpa dinding kaca dan tanpa tiang baru: tiang berkolider tetap dari `prop()` supaya tabrakan tidak berubah | Medium | Sonnet 5.5 | medium | `index.html` loop `TRAM.stops` di blok `prop`, blok `STOPX` (setelah `STOP_LIGHT`), `G33.cat` |
| 33d | Badan trem | Ujung membulat (hidung bawah dan visor atas, bumper gelap, strip emas mengikuti permukaan), kaca depan dipasang (perbaikan: dulu terpotong komentar), bingkai karet dan wiper parkir, lampu depan dan belakang miring mengikuti hidung, papan tujuan melengkung, rok bawah, antena sirip, unit atap kecil. Tanpa pantograf (dunia tidak punya kabel udara) | Medium | Sonnet 5.5 | medium | `index.html` blok `tramMesh` (TAHAP 10), `N33`, `TRAM_PARTS.lights` |
| 33e | Lapangan baseball | Jalur potong 4,6 m sejajar garis tengah di luar lapangan, belah ketupat 3 m di infield, helai rumput, kerikil dan bekas garu di warning track, tanah infield digaru berlapis (lengkung bekas garu, bercak lembap dan kering, tanah terinjak di base, home, gundukan) | Low | Sonnet 5.5 | low | `ballparkModel()` (decal) |
| 33f | Benda `props` | `specMat` kekasaran 0,78 (peron, rel, rak, meja, tiang cincin memperoleh Fresnel dan `matDetail` di Ultra dan Tinggi) | Low | Sonnet 5.5 | low | blok `props` setelah `propList` |
| 33g | Klas material | Selesai (`5cd0e3e`). `matDetailK`: kayu (urat memanjang, simpul), beton (butir, pori, noda air), cat logam (debu di alas, serpihan terkelupas); dipilih lewat parameter ketujuh `specMat(..., klas)`, uniform `uMatK` per material, koordinat lokal lewat varying `vLitLoc` (digeser acak per instance) hanya untuk material berklas. Klas karet tidak dikerjakan (tidak ada benda karet di perabot). Material tanpa klas tidak berubah | High | Opus 5.5 (dikerjakan Sonnet 5.5) | xhigh (NaN M1) | `patchLit()`, `specMat()`, `KLAS_VS`, `MATK_GLSL` (tidak mengubah `LIGHT_GLSL`), `SPEC33` elemen keempat, material `poles` |
| 33h | Air dan tepi danau | Selesai (`357b226`). Gradasi kedalaman (dangkal hijau kebiruan dengan dasar berbintik, dalam gelap), buih tipis di garis tepi (sungai dan danau), endapan di tepi sungai, petak ganggang; tepi danau berpasir dan berkerikil menggantikan satu warna abu-abu; pantulan tidak berubah | High | Opus 5.5 (dikerjakan Sonnet 5.5) | xhigh | blok air `if (waterM > 0.01)` dan blok tepi di shader `groundMat`, `REAL_DEF`, uniform `uLakes`, fungsi `lakeSD()` |
| 33i | Medan dan ladang jauh | Selesai (`b0b397d`). Lajur memanjang dan petak basah / kering di ladang jauh, puncak bukit lebih kering, lajur kontur dan bercak tanah terbuka di lereng curam dari normal mesh tanah `vNrm` (hanya warna, `TER` dan `groundH` tidak disentuh) | High | Opus 5.5 (dikerjakan Sonnet 5.5) | xhigh | shader `groundMat` bagian `big` / `vegM` dan blok ladang `fieldM` |
| 33j | Bayangan tiang lampu dan perabot | DIBATALKAN setelah dicoba: bayangan tiang lewat `SHP.stat` menimbulkan bintik pada batang tiang sendiri dan hampir tidak terlihat di tanah (lihat Catatan keamanan 33j) | High | Opus 5.5 | high | tidak ada perubahan kode di cabang |

## Catatan keamanan langkah High

Ditulis sebelum tiap langkah High dikerjakan (kode terkait dibaca dulu). Diisi bertahap di bawah ini. Larangan umum yang tetap dipegang: tidak mengubah fisika, kecepatan putar, koordinat, tinggi tanah untuk tabrakan / pejalan kaki (`groundH`, `TER`), dan tidak mengubah `LIGHT_GLSL` / `shUnroll`.

### 33j Bayangan tiang lampu (SHP): DIBATALKAN (diuji, dikembalikan)

Dicoba dan dikembalikan sebelum komit (tidak ada komit untuk langkah ini; kode tidak ada di cabang).

| Hal | Isi |
| --- | --- |
| Kode yang dibaca | `SHP` (blok 20d: `shpStatic`, `shpIn`, `shpBox`, `shpBegin`, `shpEnd`), `shadowPass` (pass 0, cincin cap, 640 m, 2048 px), `sunShadowPass` (pass 1, sunline, 300 m, texel 0,15 m, tertambat ke kisi texel), `sunShadowNear` (40 m, 2 cm), `depthMat` + `SH_UNROLL_VS`, penerima `sunShMap` / `sunlineShadow` / `stationShadow` di `LIGHT_GLSL`, traverse akhir yang memberi lapisan 1, blok tiang lampu (`poles` tersembunyi di dalam blok) |
| Yang dicoba | Daftar `SHP_EXTRA` di samping `cityMeshes`, `poles` didaftarkan hanya untuk pass 1 (pass 0 tidak tertambat ke texel, tiang selebar 0,15 m berkedip), `noShadow` dilepas, `shpStatic` melewati pass yang bukan miliknya. `shUnroll`, `depthMat`, shader cahaya tidak disentuh |
| Uji | `ukur_muat.py cooper-station --cek` lulus (153 program saat muat, 0 di frame pertama dan saat tombol); SHP memilih 36 tiang di kotak 300 m (k = [0, 36]), lapisan tiang = 3 |
| Mengapa dibatalkan | (1) Tangkapan layar dekat: deret bintik hitam di sepanjang batang tiang sendiri (peta dekat, penyaring PCF berderau per piksel) dan garis gelap samar di peta jauh (peta dekat dimatikan); dengan pelempar bayangan dimatikan batang bersih. Penyaring `sunShMap` dirancang untuk pelempar lebar (gedung, tajuk), bukan batang 0,15 m. (2) Manfaat hampir nol: sunline selebar 12 m dengan bentang sumbu 0,75 x tinggi, jadi bayangan batang 8 m yang lebar 0,2 m menutup sekitar 2% garis cahaya (hampir tak terlihat), hanya kepala dan kap yang meninggalkan noda kecil. (3) Jarak tiang 45 m sama persis dengan jangkauan cari penghalang peta jauh (1,0 x 45 m), jadi tiang tetangga selalu terdeteksi sebagai penghalang |
| Keputusan | Tiang tetap `noShadow` seperti sebelumnya. Bila kelak diinginkan, jalan yang aman: geometri bayangan pengganti (kepala dan lengan saja, mesh instans terpisah di lapisan 1 saja) dan penerima tiang tanpa peta bayangan sunline, yang menyentuh `patchLit` / `LIGHT_GLSL` untuk manfaat yang sangat kecil |

### 33h Air dan tepi danau (shader tanah)

| Hal | Isi |
| --- | --- |
| Kode yang dibaca | Seluruh fragment shader `groundMat` (klasifikasi `wetM` / `waterM` / `shoreM`, blok tanggul batu, blok `#ifdef TERRAIN` sungai `hgC`, blok air `if (waterM > 0.01)` dengan `rz` / `rdz` / `rivK` / `across`), pembuatan `terrainMat` (define `TERRAIN`) dan `roadMat` (`TERRAIN` + `DECK`, dek jembatan, tidak pernah berair), pengecatan peta lahan (`strokeRiver`, elips danau: air `L.rs x L.rz`, tepi 8 m), `LAKES` / `RIVER` / `inLake` / `inRiver`, `uL_Detail` (preset Ultra dan Tinggi), `PRESET_HOOKS` |
| Yang berubah | `REAL_DEF` (`#define REAL33`, mati dengan `?realisme=0`) dipasang di shader tanah; uniform `uLakes[3]` (s, za, rs, rz dari `LAKES`, diisi tepat sesudah `LAKES`); fungsi `lakeSD(s, za)` (jarak bertanda ke tepi elips terdekat, hampiran orde pertama); tepi danau (pasir basah gelap dekat air, kerikil, pasir kering, tepi luar bergelombang) menggantikan satu warna abu-abu rata; di blok air: warna badan air dari kedalaman perkiraan (dangkal hijau kebiruan dengan dasar berbintik pasir dan ganggang, dalam gelap seperti sebelumnya, endapan di tepi sungai, petak ganggang 30 m) dan buih tipis di garis tepi. Pantulan (`ssrRefl` / `farEnv`), Fresnel, riak, kilau, gerak gelombang, dan `waterM` tidak diubah. Hanya aktif bila `uL_Detail > 0.5` |
| Mengapa aman | (1) Tidak ada program baru: tiga material tanah yang sama, kode baru hanya di balik `#ifdef REAL33` dan cabang `uL_Detail`. (2) Tinggi tanah (`TER`, `groundH`), peta lahan, kolider, kerangka berputar, dan `LIGHT_GLSL` tidak disentuh; yang berubah hanya warna keluaran air dan tepi danau. (3) Dengan `?realisme=0` atau preset di bawah Tinggi hasilnya sama persis dengan sebelumnya (jalur lama tetap ada di cabang `else` / sebelum `#ifdef`). (4) Jarak ke tepi danau dihitung dari data `LAKES` (sama dengan elips yang digambar di peta), bukan dari tekstur, jadi tidak ada sampel tekstur tambahan |
| NaN M1 | Pembagi dijaga: jari-jari danau `max(L.zw, 1)`, `rho` dan `|grad rho|` lewat `max(., 1e-4)` dan `max(., 1e-5)`; tanpa `normalize`, `pow`, `sqrt`, `asin`, `acos`; semua `smoothstep` dengan batas bawah < batas atas; `exp` tidak dipakai; `sin` dengan argumen terbatas. Pemeriksaan manual karena SwiftShader tidak menampakkan NaN |
| Biaya | Hanya piksel air dan tepi danau (`shoreM` atau `waterM` > 0,01): tiga elips (sekitar 60 operasi), empat derau nilai, satu `grainN`. Preset Sedang, Rendah, Hemat tidak membayar (`uL_Detail` = 0) |
| Mundur | `?realisme=0`; `git revert` komit langkah ini |

### 33i Medan bukit dan ladang jauh (shader tanah)

| Hal | Isi |
| --- | --- |
| Kode yang dibaca | Vertex shader tanah (`vNrm = normalize(mat3(modelMatrix) * normal)` hanya di bawah `TERRAIN`), pembuatan `TER` / `groundH` / mesh 8 m (hanya dibaca, tidak diubah), `HILLS`, klasifikasi permukaan (`vegM`, `fieldM`, `dirtM`, `big`), data petak ladang (`fd` dari `uFieldTex`: r = arah baris, g = benih, b = jenis), blok baris tanaman dekat (`detail`, `fp`, `rowAmp`), pemakaian `nrm` / `up` untuk `stationLight`, `eyeDist`, `fp` (jejak piksel) |
| Yang berubah | Dua blok warna di fragment shader `groundMat`, keduanya di balik `#ifdef REAL33` dan `uL_Detail > 0.5`: (1) bukit: sinus kemiringan dari `vNrm` terhadap arah atas lokal (`-vWorld.xy / |vWorld.xy|`), lereng sekitar 7 derajat ke atas berbercak tanah terbuka cokelat (`soilM`), puncak (`hgC` 2 sampai 12 m) lebih kering dan menguning, lajur kontur samar (jejak ternak) di lereng, `vegM` dikurangi di bercak tanah; (2) ladang: lajur memanjang searah baris (3-7 m kali 45-110 m, pertumbuhan tidak merata) dan petak basah / kering 20-60 m per petak (benih `fd.g`), memudar sebelum lebar jejak piksel mendekati lebar lajur |
| Mengapa aman | (1) Hanya warna keluaran. `TER`, `groundH`, mesh, kolider, kerangka putar, dan `LIGHT_GLSL` tidak disentuh; normal yang dipakai untuk pencahayaan (`nrm`) tidak berubah. (2) Tidak ada program baru: material yang sama, kode di balik define yang sudah ada di tiga material tanah. (3) Dengan `?realisme=0` atau preset di bawah Tinggi hasilnya sama persis dengan sebelumnya. (4) `vegM` yang dikurangi hanya menggeser warna bawah rumput dan topeng padang; instans rumput 3D tidak berubah (tidak ada perubahan kerapatan) |
| NaN M1 | Pembagi dijaga: `max(length(vWorld.xy), 1.0)` dan `max(length(vNrm), 1e-4)`; `sqrt(max(1 - cs0 * cs0, 0))`; semua `smoothstep` dengan batas bawah < batas atas; tanpa `normalize`, `pow`, `asin`, `acos`; `fract` dan `vnoise` pada koordinat dunia besar sudah dipakai blok lain (hash bilangan bulat `hash2` stabil) |
| Biaya | Blok bukit: perhitungan kemiringan murah (tanpa derau) untuk semua tanah berwarna rumput, derau (empat nilai dan satu `grainN`) hanya di lereng dengan `sinA` > 0,04 (sekitar 2,3 derajat), jadi tanah datar tidak membayar; hanya di preset Ultra dan Tinggi. Blok ladang: empat derau nilai dan `fbm2`, hanya di petak ladang |
| Mundur | `?realisme=0`; `git revert` komit langkah ini |

### 33g Klas material (patchLit dan GLSL baru)

| Hal | Isi |
| --- | --- |
| Kode yang dibaca | Bagian detail `LIGHT_GLSL` (`mdHash`, `mdNoiseD`, `matDetail`, `uL_Detail`, jarak 60 m), `SPEC_GLSL` (`mdD`, `rS`, Fresnel), `specMat`, seluruh `patchLit` (potongan shader titik dan fragmen, `customProgramCacheKey`, uniform per material `uSpec`), traverse akhir yang memanggil `patchLit` dan memberi lapisan bayangan, pembuatan material FURN (`SPEC33`, `instanceColor`, `mesh.count = 0` sampai `updateFurniture`), material `poles`, `warmFrame` / `warmShaders` (semua program terkompilasi saat muat), `three.js` `WebGLPrograms` (kunci program dibagi antar material, uniform per material) |
| Yang berubah | `specMat()` menerima parameter ketujuh `klas` (0 = tidak ada, 1 = kayu, 2 = beton, 3 = cat logam), disimpan di `userData.spec.klas`. Potongan baru `MATK_GLSL` (varying `vLitLoc` = koordinat lokal geometri, uniform `uMatK`, fungsi `matDetailK`) hanya ditambahkan oleh `patchLit` untuk material berklas (`REALISME.on`, bukan kaca, bukan `noDetail`); satu baris pengali warna dasar sebelum `stationLight`. `SPEC33` mendapat elemen keempat (bangku 1, pot 2, tempat sampah / hidran / kotak panel / kotak surat / lampu lalu lintas 3) dan `poles` klas 3. Kayu: urat memanjang sepanjang papan dan simpul (hanya warna cokelat, rangka besi tidak); beton: butir agregat, pori, noda air mengalir (hanya warna abu-abu); cat: debu dan lumpur di alas serta serpihan cat terkelupas di bagian bawah |
| Mengapa aman | (1) `LIGHT_GLSL`, `matDetail`, `SPEC_GLSL`, `shUnroll`, pass bayangan, dan kolam cahaya tidak diubah. (2) Material tanpa klas menghasilkan teks shader dan kunci program yang sama persis dengan sebelumnya (semua penambahan di balik `klas ? ... : ''`), jadi tidak ada program lama yang berubah. (3) Program baru (kunci `...SpecK`) dipakai bersama semua klas (klas dipilih lewat uniform `uMatK`): dua varian, instans dengan `instanceColor` (perabot) dan tanpa (tiang lampu), jadi program saat muat naik dari 153 ke 155; dikompilasi saat muat karena meshnya sudah ada di scene; `--cek` memeriksa nol program baru di frame pertama dan saat tombol. (4) Pengali hanya menyentuh warna dasar sebelum pencahayaan: tidak ada perubahan normal, kekasaran, bayangan, atau pantulan. (5) Hanya aktif bila `uL_Detail` > 0,5 (Ultra dan Tinggi), dalam 50 m dari kamera, memudar 20-50 m |
| NaN M1 | Tanpa `normalize`, `pow`, `asin`, `acos`; akar kuadrat hanya `sqrt(dot(dv, dv))` (selalu >= 0); pembagi `max(mx, 1e-3)`; semua `smoothstep` dengan batas bawah < batas atas; derau lewat `mdNoiseD` yang sama dengan `matDetail` (hash bilangan bulat dengan masker positif); koordinat lokal kecil (meter, ditambah offset acak per instance 0-37) |
| Biaya | Hanya piksel material berklas dalam 50 m: dua sampai empat sampel derau nilai. Preset di bawah Tinggi tidak membayar (`uL_Detail` = 0 kembali sebelum hitungan) |
| Mundur | `?realisme=0` (klas 0, program lama); `git revert` komit langkah ini |

## Uji per langkah

| Uji | Perintah | Hasil (SwiftShader, sesi ini) |
| --- | --- | --- |
| Muat tanpa program baru di frame pertama dan saat tombol | `THREE_LOCAL=<folder three build> CHROMIUM=<chrome> python tools/ukur_muat.py cooper-station --cek` | Sebelum tahap 33: program saat muat 151. Sesudah Low dan Medium: 153. Sesudah 33h: 153, sesudah 33i: 153, sesudah 33g: 155 (varian instans dengan dan tanpa `instanceColor` untuk klas material). Di semua tahap: frame pertama 0, bermain 0, tombol P / 8 / 1 / C / 7 / N / Q masing-masing 0 program. `CEK: lulus` |
| Pantulan dan kilap (`specMat` terkompilasi, tanpa nilai tidak valid) | `python tools/uji_pantulan.py` | Semua OK (45 material berkilap terkompilasi, trem berkilap, tanpa nilai tidak valid) |
| Cahaya lanjut (bayangan, lampu malam) | `python tools/uji_cahaya_lanjut.py` | 15 OK, 1 INFO, 0 GAGAL; semua evaluasi shader tanpa nilai tidak valid |
| Suasana (kafe, lampu untaian, tanpa normal nol) | `python tools/uji_suasana.py` | 7 OK, titik dengan normal nol 0 |
| Trem malam dan rel | `python tools/uji_trem_malam.py`, `python tools/uji_rel_trem.py` | 6 OK dan 3 OK (benda di koridor rel 0, kolider di atas rel 0) |
| Bahasa | `python tools/uji_bahasa.py` | Tidak dijalankan: tahap ini tidak menambah teks UI |
| Tangkapan layar pembanding | `?realisme=0` (tampilan sebelum tahap 33) dan `?detail=0` (mematikan semua detail shader 33g / 33h / 33i sekaligus, seperti detail material V1) | Dilihat per langkah di titik bangku, hidran, pot, tempat sampah, kotak panel, kotak surat, lampu lalu lintas, tiang, halte, trem, danau, sungai, bukit, ladang; tidak ada galat halaman |

Alat `uji_pantulan.py`, `uji_cahaya_lanjut.py`, `uji_suasana.py`, `uji_trem_malam.py`, dan `uji_rel_trem.py` tidak menyediakan `THREE_LOCAL`; di sandbox dijalankan lewat pembungkus sementara yang mengalihkan permintaan three.js dari CDN ke berkas lokal (di luar repo). SwiftShader tidak menampakkan NaN, jadi keamanan M1 hanya diperiksa lewat pembacaan kode (lihat catatan tiap langkah High).

## Risiko visual yang perlu dicek pemilik

Semua perubahan bisa dibandingkan langsung: `?realisme=0` (tampilan sebelum tahap 33), `?detail=0` (tanpa detail shader dekat: 33g, 33h, 33i), dan preset di bawah Tinggi (tidak membayar detail sama sekali). Visual dan FPS di GTX 1060 dan M1 belum dinilai; yang dicek di sandbox hanya muat tanpa galat, tanpa program baru di frame pertama, dan tangkapan layar SwiftShader.

| Langkah (komit) | Yang perlu dicek di GTX 1060 dan M1 | Risiko khusus |
| --- | --- | --- |
| 33a-33f (`4b4ecd9`) | Tiang lampu, bangku, tempat sampah, hidran, pot, kotak surat, kotak panel, lampu lalu lintas, halte, badan trem, baseball, `props` | Tiang lampu sekitar 132 segitiga per tiang (dulu 72): kira-kira +336 ribu segitiga per pass utama untuk 4.200-5.600 tiang; periksa FPS saat menatap jalan panjang di Ultra. Tambahan dua draw call (mesh halte `STOPX` dan decal). Kaca depan trem kini terpasang (dulu hilang karena baris terkomentar): periksa pandangan dari dalam trem dan cahaya kabin malam. Warna tempat sampah bervariasi (hijau, biru, merah, jingga) dan kayu bangku bervariasi per instance: periksa selera |
| 33h (`357b226`) | Air sungai dan danau (warna dangkal hijau kebiruan, gradasi ke biru tua, buih di tepi), tepi danau berpasir dan berkerikil | Warna air bisa terasa terlalu hijau atau tropis; `lakeSD` hampiran orde pertama, lebar pita pasir bisa sedikit berbeda di ujung elips danau; `uLakes` hanya tiga danau pertama (`LAKES` ke-4 dan seterusnya tidak mendapat tepi baru); di M1 periksa titik putih berkedip di dekat tepi air (pembagi sudah dijaga, tapi SwiftShader tidak membuktikannya) |
| 33i (`b0b397d`) | Ladang dari jauh (lajur memanjang dan petak basah / kering), bukit dari jarak 100-250 m (puncak kekuningan, lajur kontur, bercak tanah) | Variasi ladang sengaja halus (sekitar 10 persen); bila terasa berulang atau seperti ubin dari dekat horizon, periksa tepi petak; bercak tanah hanya muncul di lereng sekitar 7 derajat ke atas (bukit paling curam di dunia ini sekitar 13,5 derajat), jadi sebagian besar bukit tetap rumput; di M1 periksa kedip di ladang jauh dekat end cap (lajur memudar sebelum jejak piksel 4 m) |
| 33g (`5cd0e3e`) | Urat kayu bangku, butir beton pot, debu dan serpihan cat di alas tempat sampah, hidran, kotak panel, kotak surat, lampu lalu lintas, dan tiang lampu, dari jarak 1-20 m | Serpihan cat pada tiang bisa terlihat seperti bintik terang bila terlalu padat; pola memudar di jarak 20-50 m, periksa kedip saat berjalan menjauh; dua program baru (varian instans) menambah waktu kompilasi muat sedikit; di M1 periksa tidak ada noktah putih di perabot dan tiang |
| 33j (dibatalkan, `98839cd`) | - | Tidak ada perubahan kode; bayangan tiang lampu tetap seperti sebelum tahap 33 |
