# Rencana tahap 37: transportasi massal cepat Copper Corn Station

Per 13 Desember 2026 (revisi 2) · Status: **rencana, kode belum diubah** · Cabang: `claude/project-thread-0i6c84` (main sudah berisi tahap 36, PR #3)

## Ringkasan

- Silinder 8 km belum punya angkutan cepat dari ujung ke ujung. Trem jalan (`TRAM`) paling cepat 90 km/h dengan 8 halte, jadi A ke B sekitar 9 menit (hitungan dari `maxV` 25 m/s, `accel` 1 m/s2, `dwell` 12 s, bukan hasil ukur).
- Tahap 37 menambah **jaringan rel masa depan** dengan dua jalur yang fisikanya saling bertolak belakang:
  1. **Ekspres Skyway**: kereta maglev superkonduktor yang melayang tanpa roda di dalam tabung kaca bertekanan rendah, 12 m di atas jendela Skyway, sejajar sumbu putar. Coriolis nol, berat tetap 1 g, ujung ke ujung sekitar 2,3 menit, puncak 360 km/h.
  2. **Lingkar Nol-G**: kapsul maglev yang mengelilingi kaki end cap B melawan arah putaran. Di 351 km/h kapsul diam terhadap bintang: penumpang tanpa bobot, bisa lepas sabuk dan melayang di kabin, dan bintang di balik kaca end cap berhenti berputar.
- Lingkar menyambung sisi trem (s = 0) dengan sisi Skyway (s = 3,14 km), jadi trem, Lingkar, dan Ekspres menjadi satu jaringan.
- Syarat tetap sama: memperbaiki yang sudah ada tanpa menurunkan FPS secara drastis. Bila tidak dinaiki, kedua jalur hanya berupa rel, tiang, dan lampu instanced. Kabin rinci hanya digambar saat pemain di dalam.
- Langkah yang **ditandai berisiko**: 37b (kaca tabung transparan sepanjang 7,4 km, hanya digambar dekat), 37f (rel di depan kaca end cap B tempat Matahari masuk), 37g (kamera miring bisa memusingkan, ada pilihan horizon tetap), 37h (melayang di kabin yang bergerak, perlu dijaga agar pemain tidak keluar kabin).

## Teknologi yang dipakai (fiksi ilmiah yang masuk akal)

| Teknologi | Di mana | Yang dilihat pemain |
| --- | --- | --- |
| Maglev superkonduktor dengan motor linear | Ekspres dan Lingkar | Kereta melayang sekitar 10 cm di atas rel tanpa roda, kilau biru tipis di celah bawah badan, tanpa getaran |
| Tabung kaca bertekanan rendah | Ekspres | Kaca bening dengan rusuk tipis; di stasiun ada gerbang kedap udara dengan lampu tekanan hijau / kuning |
| Lampu pemandu | Ekspres dan Lingkar | Garis cahaya di rel menyala berurutan beberapa ratus meter di depan kereta yang datang, lalu padam di belakangnya |
| Pintu peron kaca | Semua stasiun | Kereta berhenti tepat di depan pintu kaca yang membuka bersamaan dengan pintu kereta |
| Kaca AR | Jendela kabin Ekspres | Label tempat (distrik, danau, gedung tinggi) dan jarak muncul di kaca mengikuti pandangan; layar rute di atas pintu |
| Lantai kaca | Tengah tiap gerbong Ekspres | Saturnus, bintang, dan cincin terlihat di bawah kaki lewat jendela Skyway |
| Kursi putar dan sabuk otomatis | Ekspres dan Lingkar | Kursi berputar menghadap arah gerak; di Lingkar sabuk mengunci sendiri sebelum berangkat |
| Panggil kereta | Peron | Layar sentuh peron: pilih tujuan, kereta tiba dalam 20-40 detik. Saat tidak dipanggil, kereta tetap lewat berkala sebagai latar |

Semua desain orisinal: tidak meniru kendaraan film atau merek kereta cepat tertentu.

## Peta jaringan

| Jalur | Sisi | Stasiun | Arah |
| --- | --- | --- | --- |
| Trem (sudah ada) | s = 0 | Spaceport, New York, Pasar New York, Kairo, Taman Nil, Pampas, Utilitas, Museum Cooper | Dua arah |
| Ekspres Skyway | s = 3,14 km (jendela Skyway) | Skyway A (za sekitar 300), Skyway Tengah (za sekitar 3.900, menghindari pita struktur 4.000), Skyway B (za sekitar 7.700) | Dua arah; Ekspres tanpa henti atau Lambat berhenti di Tengah |
| Lingkar Nol-G | Kaki end cap B, 15 m di atas tanah | Cap B Barat (s = 0, sekitar 700 m dari halte trem Museum Cooper), Cap B Skyway (s = 3,14 km, tangga ke Skyway B) | Satu arah, selalu melawan putaran |

Contoh rute: Spaceport ke Museum Cooper dengan trem sekitar 9 menit. Skyway A ke Skyway B dengan Ekspres sekitar 2,3 menit. Museum Cooper ke Skyway lewat Lingkar setengah putaran sekitar 1,3 menit.

## Angka fisika (dari angka dasar stasiun)

omega = 0,09905 rad/s, R = 1.000 m, g = 9,81 m/s2. Berat terasa di kerangka berputar untuk gerak keliling dengan kecepatan v (positif = searah putaran) pada jari-jari r: g' = (omega r + v)^2 / r. Gerak sejajar sumbu tidak mengubah g' dan tidak menimbulkan Coriolis, karena omega sejajar v.

| Perjalanan | Jari-jari | Profil | Waktu | Puncak | Berat terasa |
| --- | --- | --- | --- | --- | --- |
| Ekspres Skyway A ke B tanpa henti | 988 m | a = 1,5 m/s2 (0,15 g), batas 100 m/s, 7,4 km | sekitar 140 s | 360 km/h | 0,99 g tetap; dorongan 0,15 g ke depan atau belakang saat percepat dan rem |
| Ekspres Lambat (berhenti di Tengah) | 988 m | dua ruas 3,7 km, berhenti 30 s | sekitar 3,8 menit | 268 km/h | sama |
| Lingkar setengah putaran (pindah sisi) | 985 m | a = 2 m/s2 (0,2 g), 3,1 km | sekitar 79 s | 283 km/h | 1 g turun ke 0,04 g |
| Lingkar satu putaran (wisata) | 985 m | a = 0,2 g sampai 97,6 m/s, meluncur, rem, 6,19 km | sekitar 113 s, 15 s nol-g | 351 km/h | 1 g turun ke 0 g |
| Lingkar dua putaran | 985 m | sama, 12,4 km | sekitar 2,9 menit, 78 s nol-g | 351 km/h | 1 g turun ke 0 g |

Arah searah putaran menambah berat dengan cepat (20 m/s sudah 1,43 g, 50 m/s 2,25 g), karena itu Lingkar satu arah, selalu melawan putaran.

## Pengalaman pemain

### Ekspres Skyway

1. **Menuju stasiun**: tombol 5 (Skyway) atau klik stasiun di peta M. Dari promenade, naik tangga atau lift kaca ke peron 12 m.
2. **Di peron**: tekan E di layar sentuh peron, pilih tujuan dan Ekspres atau Lambat. Lampu pemandu menyala di kejauhan, kereta tiba dalam 20-40 detik, melambat tanpa suara rem, pintu peron dan pintu kereta membuka bersama.
3. **Naik**: E di pintu. Pemain duduk otomatis, kursi berputar menghadap arah gerak.
4. **Berangkat**: gerbang kedap menutup, lampu tekanan berubah hijau, dengung motor linear naik nada. Dorongan halus ke sandaran (0,15 g) selama sekitar 67 detik.
5. **Melaju**: 360 km/h, tetapi angka g di HUD tetap 0,99. Kota lewat di kiri-kanan, Saturnus dan bintang berputar di bawah lantai kaca, label AR di jendela menyebut distrik yang dilewati.
6. **Tiba**: tubuh terdorong pelan ke depan saat mengerem, pintu membuka, E untuk turun.

Kontrol di dalam: mouse menoleh, V ganti kamera (kursi, luar kereta, ke bawah lantai kaca), tahan Shift = waktu 5x (seperti kapsul dermaga), F foto, H sembunyikan HUD, E turun di stasiun. HUD: kecepatan, sisa jarak, waktu tiba, g terasa.

Kartu fakta: "Melaju 360 km/h sejajar sumbu putar tidak mengubah berat: gaya Coriolis nol karena arah gerak sejajar sumbu putaran."

### Lingkar Nol-G

1. **Menuju stasiun**: jalan kaki sekitar 700 m dari halte trem Museum Cooper ke Cap B Barat, atau tangga dari Skyway B ke Cap B Skyway, atau klik di peta M.
2. **Di peron**: E di layar sentuh, pilih Pindah sisi (setengah putaran) atau Wisata nol-g (satu putaran bawaan, dua putaran pilihan). Kapsul bulat 2 gerbong tiba.
3. **Naik**: E di pintu. Kursi menghadap kaca end cap (angkasa); sabuk mengunci sendiri.
4. **Berangkat**: dorongan 0,2 g. Arah "bawah" yang terasa pelan-pelan miring ke belakang karena gabungan gravitasi spin yang melemah dan dorongan mesin. Meter g besar di depan kursi turun: 1,0, 0,5, 0,2, 0,05.
5. **Nol-g** (wisata): mesin berhenti, kapsul meluncur 351 km/h, tepat secepat lantai stasiun tetapi berlawanan arah, jadi kapsul diam terhadap bintang. Meter g menunjukkan 0,00. Gantungan di kabin melayang, bola (B) yang dilempar melayang lurus, dan bintang di balik kaca end cap berhenti berputar, sementara daratan stasiun terlihat berputar sekali tiap 63 detik.
6. **Lepas sabuk** (37h): E saat nol-g = lepas sabuk dan melayang di kabin dengan kontrol seperti di hub (WASD, Space, Shift). 5 detik sebelum rem, sabuk menarik pemain kembali ke kursi.
7. **Rem dan tiba**: berat kembali naik ke 1 g, pintu membuka, E untuk turun.

Kontrol di dalam: mouse menoleh, V ganti kamera (kursi, luar kapsul), E lepas sabuk saat nol-g, F foto, H sembunyikan HUD. Pilihan Horizon tetap di panel ` untuk yang mudah pusing.

Kartu fakta: "Di 351 km/h melawan putaran, kapsul diam terhadap bintang. Tidak ada lantai yang mendorong ke atas, jadi berat hilang."

## Kondisi sekarang (audit dari kode, 13 Desember 2026)

| Aspek | Yang sudah ada | Yang dipakai ulang |
| --- | --- | --- |
| Trem | `TRAM` (8 halte, `maxV` 25, `accel` 1, `dwell` 12), `tram`, `TRAM_CAR`, `TRAM_SEATS`, `TRAM_PARTS`, `updateTramVisual()`, `CABIN_LIGHT.uCabin`, `player.state` 'tram' | Pola halte dan jadwal, kabin malam, kursi, papan tujuan |
| Skyway | Jendela strip `WIN` (theta = pi, lebar 30 m), promenade di `SKY_S` = 3.141,6 m, jembatan `SKY_ROADS` tiap 250 m, akuaduk `SKYX`, lantai kaca `glass` / `glassMat`, tombol 5 | Jalur lurus 8 km tanpa gedung di atasnya, sudah ada tombol pindah |
| End cap | `CAP` (12 jari-jari, rim 14 m), kaca cap `capGlassGeo` di kedua ujung, Matahari masuk lewat cap B | Pemandangan angkasa lewat kaca cap |
| Hub nol-g | `player.state` 'float', gerak melayang di hub | Kontrol melayang di kabin Lingkar (37h) |
| Kapsul dermaga | `PORT.pod`, `stepPod()`, Shift 5x | Pola perjalanan otomatis dan waktu 5x |
| Berat terasa | `MOTO.gFelt`, 35c HUD g | Rumus dan tampilan g |
| Peta, paspor, foto | `MAP_MARKS` (peta M, `go`), `PASPOR_LIST` (35h), `camAllowed()` | Penanda stasiun, cap paspor, foto di kabin |
| Muat | P1: `warmShaders`, `WARMKIT`, `patchLit`, `userData.taaMove` (36g) | Material baru ikut aturan ini |

## Aturan biaya

- Biaya GPU di tabel adalah **perkiraan** dari jenis kerja, bukan hasil ukur. Sandbox SwiftShader tidak bisa mengukur waktu GPU.
- Patokan GTX 1060 (`docs/app/hasil-uji-gtx1060.md`): kota Ultra 46-49 FPS. Batas tambahan untuk semua langkah 37 saat **tidak** naik kereta: sekitar 0,3 ms GPU. Saat naik boleh sampai 0,5 ms, karena perabot jalan dan pejalan kaki di sekitar bisa dikurangi selama itu.
- Tidak boleh ada program shader baru saat tombol atau saat naik (P1). Kabin dan tabung dihangatkan di `warmShaders` dengan grup dibuat terlihat sementara, seperti `CAR36`.
- Label AR dan layar sentuh peron memakai lapisan HTML yang sudah ada (bukan teks 3D), jadi tidak menambah draw call.
- Aturan NaN M1 berlaku untuk shader kaca, lampu pemandu, dan kilau maglev.
- Satu saklar `?t37=0` mematikan semua tahap 37. Saklar per langkah di tabel.
- Teks UI baru lewat `t('...')` dengan entri `I18N.en`.

## Langkah

| Langkah | Topik | Perubahan | Saklar | Perkiraan biaya GPU | Risiko FPS | Effort | Model | Thinking | File / fungsi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 37a | Fondasi | Saklar `T37`, data jaringan `RAIL37` (titik rel, stasiun, profil gerak, jadwal latar), state baru `rail` (semua tempat yang memeriksa 'tram' ditelusuri: `camAllowed()`, HUD, `availableAction()`, paspor, foto, gamepad). Audit lintasan: jembatan `SKY_ROADS`, akuaduk `SKYX`, pita `RINGS_Z`, jalur tur Y yang keluar lewat celah Skyway, jari-jari dan rim end cap B | `?t37=0` | 0 | Tidak ada | Medium | Sonnet 5.5 | medium | `T35` sebagai pola, `WIN`, `SKY_S`, `SKY_ROADS`, `SKYX`, `CAP`, data tur |
| 37b | Ekspres: rel | Rel layang 12 m: tiang tiap 50 m di bingkai jendela (s = SKY_S +- 17 m), balok rel, rusuk tabung instanced 7,4 km, garis lampu pemandu (satu InstancedMesh emisif, nyala diatur uniform posisi kereta). Kaca tabung hanya dalam 300 m dari kamera; jauh hanya rusuk | `?skyex=0` | +3-4 draw call instanced, sekitar 0,1-0,2 ms | **Rendah, kaca transparan wajib dibatasi dekat** | Medium | Sonnet 5.5 | medium | grup `SKYEX`, InstancedMesh, `glassMat`, `enableCull()` |
| 37c | Ekspres: stasiun | Tiga stasiun: peron 12 m, tangga dan lift kaca dari promenade, pintu peron kaca, gerbang kedap dengan lampu tekanan, kanopi, layar sentuh tujuan (HTML), lampu malam | `?skyex=0` | +2-3 draw call (digabung `mergeByMaterial`) | Tidak ada | Medium | Sonnet 5.5 | medium | `mergeByMaterial()`, `STOP_LIGHT`, lapisan HTML |
| 37d | Ekspres: kereta | 3 gerbong orisinal (sekitar 25 m): hidung ramping, jendela lebar, celah maglev berkilau, lantai kaca di tengah gerbong. Luar: badan instanced, `taaMove`. Dalam: kursi putar, pegangan, layar rute, lampu kabin malam; label AR di kaca lewat HTML | `?skyex=0`, `?arkaca=0` | Luar 1-2 draw call. Dalam 2-3 draw call, 10-20 ribu segitiga, hanya saat naik | Rendah | Medium | Sonnet 5.5 | medium | pola `TRAM_CAR`, `CABIN_LIGHT`, `patchLit`, `userData.taaMove` |
| 37e | Ekspres: perjalanan | Panggil kereta, naik E, duduk otomatis, profil gerak (Ekspres / Lambat), kamera V (kursi, luar, lantai kaca), Shift 5x, HUD (kecepatan, sisa, waktu tiba, g 0,99), suara motor linear dan desis gerbang dari synth yang ada, turun E | `?skyex=0` | 0 tambahan | Tidak ada | Medium | Sonnet 5.5 | medium | `availableAction()`, `doAction()`, HUD, suara trem, `stepPod()` sebagai pola |
| 37f | Lingkar: rel dan stasiun | Rel keliling 6,19 km di kaki end cap B (jari-jari 985 m, 15 m di atas tanah), menempel di bingkai kaca cap dan melewati 12 jari-jari cap; lampu pemandu; dua stasiun (Cap B Barat, Cap B Skyway) dengan tangga, pintu peron, layar sentuh; kapsul bulat 2 gerbong berkaca menghadap angkasa, roda penjepit atas-bawah | `?lingkar=0` | +2-3 draw call instanced, sekitar 0,05-0,1 ms; rel tidak masuk pass bayangan | **Rendah-sedang: di depan kaca end cap B, tempat Matahari masuk; cek bayangan dan pantulan** | High | Opus 5.5 | high | `CAP`, `capGlassGeo`, sinar Matahari lewat cap di `LIGHT_GLSL`, `COOPER` |
| 37g | Lingkar: fisika | `stepRail()` untuk Lingkar: profil a = 0,2 g, meluncur 97,6 m/s, rem; g' dari rumus kerangka berputar ke meter g besar dan HUD; arah "bawah" yang terasa miring (gabungan g' dan a), kamera ikut miring sedikit; bintang berhenti berputar saat meluncur (kamera dalam kerangka inersia); bola B melayang lurus; pilihan setengah, satu, atau dua putaran | `?lingkar=0`, Horizon tetap: tombol panel atau `?horizon=tetap` | 0 tambahan | Tidak ada, tetapi **risiko pusing** bila kamera miring terlalu banyak | High | Opus 5.5 | xhigh | `stepRail()`, rumus `MOTO.gFelt`, lempar bola B, kamera, `scene.rotation.z` |
| 37h | Lingkar: lepas sabuk | E saat nol-g = lepas sabuk, melayang di kabin dengan kontrol hub (`float`), dibatasi dinding kabin; 5 detik sebelum rem, pemain ditarik halus kembali ke kursi | `?melayang=0` | 0 tambahan | Tidak ada; **risiko keluar kabin**, dijaga batas kotak kabin | High | Opus 5.5 | high | state `float`, gerak hub, batas kabin |
| 37i | Integrasi | Penanda stasiun dan garis jalur di peta M, 3 cap paspor baru (Ekspres Skyway, Pindah sisi, Nol-G), 2 kartu fakta, baris bantuan, catatan di `docs/app/tombol.md` (E sudah dipakai, tidak ada tombol baru), entri `I18N.en`, tombol gamepad A = E | - | 0 | Tidak ada | Low | Sonnet 5.5 | low | `MAP_MARKS`, `PASPOR_LIST`, `I18N`, bantuan, `PADKIT` |
| 37j | Opsional | Trem ekspres: jadwal yang hanya berhenti di Spaceport, Taman Nil, Museum Cooper; A ke B sekitar 6 menit. Batas tetap 90 km/h karena perlintasan jalan | `?tremekspres=0` | 0 | Tidak ada | Low | Sonnet 5.5 | low | `TRAM.stops`, `tram.target`, papan tujuan |
| 37k | Uji | `tools/uji_rel37.py`: panggil dan naik kedua jalur, sampai tujuan, puncak Lingkar g' di bawah 0,02 g, kereta tidak menembus jembatan atau jalur tur, 0 program baru saat naik dan saat tombol V, tanpa error | - | - | - | Medium | Sonnet 5.5 | medium | `tools/`, pola `uji_lalu_lintas.py`, `ukur_muat.py` |

Urutan pengerjaan: 37a, 37b-37e (Ekspres Skyway sudah bisa dipakai penuh), 37f-37h (Lingkar), 37i, 37k, lalu 37j bila dipilih. Satu commit per langkah, uji sandbox sesudah tiap langkah.

## Ide yang ditunda

| Ide | Alasan ditunda |
| --- | --- |
| Kereta vakum bawah tanah | Fisikanya sama dengan Ekspres Skyway tetapi tanpa pemandangan. Bisa jadi pengganti bila 37b ternyata berat di M1 |
| Kapsul pribadi pilih tujuan di peta | Perlu jalur ke banyak tempat; lebih cocok sesudah jaringan 37 dan peta stasiun ada |
| Shuttle poros nol-g lewat sumbu | Untuk A ke B justru lebih lambat (lift 1 km di tiap ujung, end cap B butuh lift baru), dan dari tengah sumbu seluruh kota terlihat ke semua arah sehingga FPS berisiko |

## Pilihan untuk Bhakti (dengan usulan)

1. **Letak Lingkar**: end cap B atau A. Usulan: **B**. End cap A sudah padat (lift, hub, spaceport), dan di B Lingkar sekaligus menyambung sisi trem dengan Skyway.
2. **Wisata nol-g bawaan**: satu putaran (sekitar 113 s, 15 s nol-g) atau dua putaran (sekitar 2,9 menit, 78 s nol-g). Usulan: **satu putaran bawaan**, dua putaran sebagai pilihan di layar peron, karena 15 s sudah cukup untuk melihat bintang berhenti dan lepas sabuk sebentar.
3. **Trem ekspres 37j**: dikerjakan atau tidak. Usulan: **dikerjakan di akhir**, karena biayanya hampir nol dan membantu pemain yang ada di sisi trem.

## Catatan pengerjaan (13 Desember 2026)

Semua langkah 37a sampai 37k selesai di cabang `claude/project-thread-0i6c84`, satu commit per langkah. Pilihan yang dipakai: Lingkar di end cap B, wisata satu putaran sebagai bawaan (dua putaran dan pindah sisi ada di layar peron), trem ekspres 37j dikerjakan.

| Langkah | Hasil uji sandbox (SwiftShader) |
| --- | --- |
| 37a-37d | Muat tanpa error, program shader 158 jadi 163-164 (`?t37=0` tetap 158), 0 program baru di frame pertama dan saat tombol V |
| 37e | Skyway A ke B: tunggu kereta lalu 142 s di kereta, puncak 360 km/h, g tetap 0,986, tiba, turun lift, kembali ke tanah |
| 37f-37h | Lingkar 1 putaran: 116 s, puncak 351 km/h, g' turun ke 0, 28 s di bawah 0,02 g, lepas sabuk lalu kembali ke kursi sebelum rem; pindah sisi: g' terendah 0,037 |
| 37i | `tools/uji_bahasa.py`: 0 `t('...')` tanpa entri English (8 teks statis lama tetap gagal seperti sebelum tahap 37) |
| 37k | `tools/uji_rel37.py`: kedua jalur dinaiki sampai tujuan, cap paspor, tanpa program baru |

Saklar URL: `?t37=0` (semua mati), `?skyex=0`, `?lingkar=0`, `?arkaca=0` (label AR), `?horizon=tetap`, `?melayang=0`, `?tremekspres=0`.

Penyimpangan dari rencana:

| Rencana | Yang dikerjakan | Alasan |
| --- | --- | --- |
| Tangga ke stasiun | Lift kaca saja di tiap stasiun (7 s, tahan Shift = 5x) | Satu jalur masuk lebih mudah dijaga tabrakannya; layar sentuh ada di kaki lift |
| Horizon tetap di panel ` | Pilihan 4 di layar peron Lingkar dan saklar `?horizon=tetap` | Pilihan ada tepat saat dibutuhkan, tanpa menambah tab panel |
| Kamera ikut berat terasa | Ekspres: angguk setengah, batas 6 derajat; Lingkar: guling penuh, batas 20 derajat, dihaluskan | Mengurangi risiko pusing |
| Kapsul menunggu di stasiun | Kapsul dan kereta berjalan terus sebagai latar; dipanggil dari layar | Jaringan terlihat hidup; kapsul Lingkar yang tidak bisa berhenti tepat waktu menambah satu putaran (tunggu terlama sekitar 2 menit, Shift = 5x) |

Beban saat tidak dinaiki: Ekspres 1 balok + tiang (satu mesh per bahan), tabung kaca dan rusuk hanya 350 m di sekitar kamera (InstancedMesh), kereta di-cull; Lingkar balok putar 720 ruas, garis pemandu, penyangga InstancedMesh, kapsul di-cull. Semua bagian rel Lingkar tanpa bayangan. FPS di GTX 1060 dan M1 belum diukur (perlu uji pemilik).

## Perbaikan setelah uji pemilik (13 Desember 2026)

| Keluhan | Penyebab | Perbaikan |
| --- | --- | --- |
| Dari lift, peron, kereta dan kapsul pandangan keluar gelap, datar ("blok bayangan silinder") | Kaca baru memakai `specMat` glass 1. Dilihat dari muka belakang (DoubleSide) Fresnel menjadi 1: kaca berubah jadi cermin buram pantulan `farEnv` dan alfa 1 | `R37M.glass` kini kaca bening tanpa pantulan, alfa 0,07 (kapsul Lingkar memakai bahan yang sama). Trem ekspres memakai kaca trem lama (glass 3), tidak kena |
| Di peron dan di kursi tidak bisa bergerak | Pose dikunci ke satu titik | `R37.wk` + `r37Walk`: W A S D di lift, peron, kabin kereta (lorong dan lounge) dan kapsul (di depan kursi, hanya bila berat > 0,3 g). Dari kursi langsung berdiri, E duduk lagi |
| Menoleh ke belakang menembus kursi | Mata 0,2 m di depan sandaran | `r37Back`: saat menoleh ke belakang mata condong 0,3 m ke depan dan naik 0,1 m |
| Kamera luar (V) tidak bisa diputar mouse | Kamera luar tetap | Kamera luar mengorbit kendaraan mengikuti heading / pitch (pitch dibatasi agar tidak masuk tanah) |
| Mobil (36m): lempengan di depan pengemudi dan pelat di atas atap | Dek atas bodi mobil detail (setinggi pinggang) menutup kabin; plafon kabin memakai `ct`, padahal atap bodi berpasak `ry` lebih rendah | `CN_FS`: dek di dalam kabin tidak digambar bila mata di dalam kabin mobil itu (`cnCab`); plafon, pilar dan mata di bawah atap asli |
| Resolusi tiba-tiba buram walau otomatis dimatikan | Resolusi dinamis (`dynScale`) tetap jalan, terpisah dari pilihan otomatis | Resolusi dinamis hanya jalan bila "Turunkan preset dan resolusi otomatis" dicentang; bila tidak, skala kembali 1 |

Program shader saat muat 166 (sebelumnya 163-164: kaca bening varian baru), 0 program baru di frame pertama dan saat tombol.


## Realisme kendaraan dan stasiun, penumpang lain (13 Desember 2026)

Permintaan pemilik: stasiun dan kereta modern yang realistis, bukan kotak, dan penumpang lain dalam jumlah wajar. Trem lama (tahap 10) tidak diubah.

| Bagian | Sebelumnya | Sekarang |
| --- | --- | --- |
| Badan kereta Skyway | Kotak | Disapu dari profil (`r37Loft`): badan bawah melengkung, sabuk kaca, atap membulat, skylight kaca, garis teal, sambungan bellow, fairing peralatan di atap. Ujung luar (setelah uji pemilik: bukan hidung lonjong): badan lurus 2,2 m, muka depan tegak sampai y 1,2 dengan pita LED, lampu garis dan bumper, kaca panorama miring ke belakang di atasnya; kabin berlanjut sampai kaca (tanpa dinding ujung dalam), pagar pandang, boleh berjalan sampai ujung (`L.walkOk`) |
| Kabin Skyway | Lantai dan kursi kotak, cahaya biru solid di bawah lantai kaca lounge | Lapisan dinding dan plafon, karpet, lampu LED lorong, rak bagasi kaca, lampu plafon, tiang pegangan di pintu, tepi pintu kuning, layar dan LED di atas pintu, lantai kaca lounge kini bening (cahaya hanya bingkai tipis di tepi, terlihat balok dan tanah di bawah), kursi modern (`r37SeatMeshes`: cangkang, bantal, sandaran miring, sandaran kepala bersarung, sandaran tangan) |
| Kapsul Lingkar | Lambung elips, gelembung kaca, puncak lambung setinggi pinggang menutupi kursi | Dibuat ulang (setelah uji pemilik: bukan lonjong): gerbong kotak membulat 8 m, badan bawah bercat sampai y 0,9, pita jendela kaca bening 0,9..2,1 di kedua sisi dengan tiang, atap membulat berlapis, sudut denah dibulatkan; pintu kaca di sisi peron, ujung luar kaca panorama, lorong bellow antargerbong, lantai, karpet, rel pegangan, lampu plafon, layar rute; kursi modern di atas lantai kabin |
| Stasiun Skyway | Atap datar, pilar kotak | Atap kaca melengkung dengan rusuk baja, tiang bulat, pita granit dan LED di tepi peron, 6 bangku kayu, tempat sampah, papan keberangkatan gantung, ujung atap kaca, kabin lift berdinding kaca |
| Stasiun Lingkar | Atap datar | Kanopi kaca melengkung dengan rusuk, tiang bulat, pita granit dan LED, bangku, tempat sampah, kabin lift kaca |
| Penumpang (37j) | Hanya pemain | Orang pejalan kaki menunggu di peron (berdiri menghadap rel, sebagian duduk di bangku), naik saat pintu terbuka (pintu terdekat, lorong, kursi kosong; Skyway juga berdiri di lounge), duduk selama perjalanan, turun di stasiun tujuan lalu ke lift, datang lagi dari lift. Hanya yang sempat yang naik atau turun. Kursi pemain dikosongkan. Jumlah: Skyway 9 per stasiun + 18 di kereta, Lingkar 4 per stasiun + 4 di kapsul; tampil menurut kepadatan jam (zona terminal) dan pilihan pejalan kaki. `?penumpang=0` mematikan |

Biaya: penumpang memakai ember instance pejalan kaki yang sudah ada (tanpa draw call baru); kursi satu InstancedMesh per bahan.
