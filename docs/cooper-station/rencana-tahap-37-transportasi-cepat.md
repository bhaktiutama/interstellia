# Rencana tahap 37: transportasi massal cepat Copper Corn Station

Per 13 Desember 2026 · Status: **rencana, kode belum diubah** · Cabang: `claude/project-thread-0i6c84` (main sudah berisi tahap 36, PR #3)

## Ringkasan

- Silinder 8 km belum punya angkutan cepat dari ujung ke ujung. Trem jalan (`TRAM`) paling cepat 25 m/s (90 km/h) dengan 8 halte, jadi A ke B sekitar 9 menit (hitungan dari `maxV`, `accel` 1 m/s2, dan `dwell` 12 s, bukan hasil ukur). Motor, mobil (36m), lift, hub, kapsul dermaga, dan shuttle tidak dibuat untuk jarak itu.
- Tahap 37 menambah dua jalur rel dengan fisika yang saling bertolak belakang, sebagai pelajaran kerangka berputar:
  1. **Ekspres Skyway**: kereta maglev di tabung kaca layang sepanjang jendela Skyway, sejajar sumbu putar. Coriolis nol, berat tetap 1 g, A ke B sekitar 2,3 menit.
  2. **Lingkar Nol-G**: kereta keliling di kaki end cap B yang melaju melawan arah putaran. Pada 96-97 m/s kereta diam terhadap bintang, penumpang tanpa bobot, dan bintang di balik kaca end cap berhenti berputar.
- Syarat tetap sama: memperbaiki yang sudah ada tanpa menurunkan FPS secara drastis. Bila tidak sedang dinaiki, kedua jalur hanya berupa rel dan tiang instanced. Kabin rinci hanya digambar saat pemain di dalam.
- Langkah yang **ditandai berisiko**: 37b (kaca tabung transparan sepanjang 7,4 km, hanya boleh digambar dekat), 37f (rel di depan kaca end cap B, bayangan dan cahaya Matahari masuk lewat cap itu), 37g (kamera miring saat percepatan bisa memusingkan, perlu pilihan horizon tetap).

## Angka fisika (dari angka dasar stasiun)

omega = 0,09905 rad/s, R = 1.000 m, g = 9,81 m/s2. Berat terasa di kerangka berputar untuk gerak keliling dengan kecepatan v (positif = searah putaran) pada jari-jari r: g' = (omega r + v)^2 / r. Gerak sejajar sumbu tidak mengubah g' dan tidak menimbulkan Coriolis, karena omega sejajar v.

| Jalur | Jari-jari | Profil | Waktu | Puncak | Berat terasa |
| --- | --- | --- | --- | --- | --- |
| Ekspres Skyway, tanpa henti | 988 m (rel 12 m di atas kaca) | a = 1,5 m/s2 (0,15 g), batas 100 m/s, 7,4 km | sekitar 140 s | 360 km/h | 0,99 g tetap, dorongan 0,15 g ke depan atau belakang saat percepat dan rem |
| Ekspres Skyway, lambat (berhenti di tengah) | 988 m | dua ruas 3,7 km, berhenti 30 s | sekitar 3,8 menit | 268 km/h | sama |
| Lingkar Nol-G, satu putaran | 985 m (15 m di atas tanah) | a = 2 m/s2 (0,2 g) sampai 97,6 m/s, meluncur, rem, 6,19 km | sekitar 113 s, 15 s di antaranya nol-g | 351 km/h | 1 g turun ke 0 g |
| Lingkar Nol-G, dua putaran | 985 m | sama, 12,4 km | sekitar 2,9 menit, 78 s nol-g | 351 km/h | 1 g turun ke 0 g |
| Lingkar searah putaran (dibatasi) | 985 m | v = 20 m/s | pelan | 72 km/h | 1,43 g |

Catatan: arah searah putaran menambah berat dengan cepat (20 m/s sudah 1,43 g, 50 m/s 2,25 g), jadi Lingkar hanya melaju cepat ke arah melawan putaran. Arah searah dipakai pelan untuk kembali ke depo, bila perlu.

## Kondisi sekarang (audit dari kode, 13 Desember 2026)

| Aspek | Yang sudah ada | Yang bisa dipakai ulang |
| --- | --- | --- |
| Trem | `TRAM` (8 halte, `maxV` 25, `accel` 1, `dwell` 12), `tram`, `TRAM_CAR`, `TRAM_SEATS`, `TRAM_PARTS`, `updateTramVisual()`, lampu kabin malam `CABIN_LIGHT.uCabin`, `player.state` 'tram' | Pola halte dan jadwal, kabin malam, kursi, papan tujuan, suara bel |
| Skyway | Jendela strip `WIN` (theta = pi, lebar 30 m), promenade di `SKY_S` = 3.141,6 m, jembatan jalan arteri `SKY_ROADS` tiap 250 m, akuaduk `SKYX`, lantai kaca `glass` / `glassMat`, tombol 5 | Jalur lurus 8 km tanpa gedung di atasnya, sudah ada tombol pindah ke sana |
| End cap | `CAP` (12 jari-jari, rim 14 m), kaca cap `capGlassGeo` di kedua ujung, Matahari masuk lewat cap B | Pemandangan angkasa lewat kaca cap |
| Berat terasa | `MOTO.gFelt` (rumus kerangka berputar), 35c HUD g saat jalan dan lari | Rumus dan tampilan g untuk HUD kereta |
| Peta dan paspor | `MAP_MARKS` (peta M), `PASPOR_LIST` (35h) | Penanda stasiun dan cap paspor baru |
| Muat | P1: program dikompilasi saat muat, `warmShaders`, `WARMKIT`; `patchLit`, `userData.taaMove` (36g) | Material baru wajib ikut aturan ini |

## Aturan biaya

- Biaya GPU di tabel adalah **perkiraan** dari jenis kerja, bukan hasil ukur. Sandbox SwiftShader tidak bisa mengukur waktu GPU.
- Patokan GTX 1060 (`docs/app/hasil-uji-gtx1060.md`): kota Ultra 46-49 FPS. Batas tambahan untuk semua langkah 37 yang menyala bawaan saat **tidak** naik kereta: sekitar 0,3 ms GPU. Saat naik kereta boleh sampai 0,5 ms, karena trem dan perabot jalan jauh bisa dikurangi selama itu.
- Tidak boleh ada program shader baru saat tombol atau saat naik (P1). Kabin dan tabung dihangatkan di `warmShaders` dengan grup dibuat terlihat sementara, seperti `CAR36`.
- Aturan NaN M1 berlaku untuk shader kaca tabung dan efek bintang.
- Satu saklar `?t37=0` mematikan semua tahap 37. Saklar per langkah di tabel.
- Teks UI baru lewat `t('...')` dengan entri `I18N.en`.
- Desain kereta orisinal. Tidak meniru kendaraan film atau merek kereta cepat tertentu.

## Langkah

| Langkah | Topik | Perubahan | Preset | Perkiraan biaya GPU | Risiko FPS | Effort | Model | Thinking | File / fungsi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 37a | Fondasi | Saklar `T37` (`?t37=0`, per langkah), data jalur `RAIL37` (titik rel, stasiun, profil gerak), audit lintasan: jembatan `SKY_ROADS`, akuaduk `SKYX`, pita `RINGS_Z` (stasiun tengah di sekitar za 3.900, bukan 4.000), jalur tur Y yang keluar lewat celah Skyway, jari-jari dan rim end cap B | Semua | 0 | Tidak ada | Medium | Sonnet 5.5 | medium | `T35` sebagai pola, `WIN`, `SKY_S`, `SKY_ROADS`, `SKYX`, `CAP`, data tur |
| 37b | Ekspres Skyway | Rel layang 12 m di atas jendela: tiang tiap 50 m di bingkai jendela (s = SKY_S +- 17 m), balok rel, rusuk tabung instanced sepanjang 7,4 km. Kaca tabung hanya dalam 300 m dari kamera; jauh hanya rusuk. Kendaraan di jembatan lewat di bawah rel | Semua (radius kaca per preset) | +3-4 draw call instanced, sekitar 0,1-0,2 ms | **Rendah, kaca transparan wajib dibatasi dekat** | Medium | Sonnet 5.5 | medium | grup baru `SKYEX`, `FURN` atau InstancedMesh sendiri, `glassMat`, `enableCull()` |
| 37c | Ekspres Skyway | Tiga stasiun (dekat end cap A, tengah, dekat end cap B): peron di ketinggian rel, tangga dan lift kecil dari promenade, kanopi, papan tujuan dengan waktu kereta berikutnya, lampu malam | Semua | +2-3 draw call (digabung `mergeByMaterial`) | Tidak ada | Medium | Sonnet 5.5 | medium | `mergeByMaterial()`, papan tujuan trem, `STOP_LIGHT` |
| 37d | Ekspres Skyway | Kereta 3 gerbong (sekitar 25 m), bentuk orisinal: hidung ramping, jendela lebar, panel lantai kaca di tengah tiap gerbong. Dari luar: badan instanced dengan `taaMove`. Dari dalam: kursi menghadap jendela, pegangan, layar rute, lampu kabin malam | Semua | Luar: 1-2 draw call. Dalam: 2-3 draw call, 10-20 ribu segitiga, hanya saat naik | Rendah | Medium | Sonnet 5.5 | medium | pola `TRAM_CAR`, `CABIN_LIGHT`, `patchLit`, `userData.taaMove` |
| 37e | Ekspres Skyway | Naik dan perjalanan: E di peron = naik, state baru `rail` (semua tempat yang memeriksa 'tram' ditelusuri: `camAllowed()`, HUD, `availableAction()`, paspor, foto), pilih Ekspres atau Lambat, mouse menoleh, kamera kursi atau berdiri, HUD kecepatan, sisa jarak, g terasa 0,99. Suara dengung maglev dari synth yang ada. Kereta tetap jalan sesuai jadwal saat tidak dinaiki | Semua | 0 tambahan | Tidak ada | Medium | Sonnet 5.5 | medium | `player.state`, `availableAction()`, `doAction()`, HUD, `camAllowed()`, suara trem |
| 37f | Lingkar Nol-G | Rel keliling 6,19 km di kaki end cap B (jari-jari 985 m, 15 m di atas tanah), menempel di bingkai kaca cap dan rim, melewati 12 jari-jari cap. Satu stasiun di dekat Museum Cooper dengan tangga. Kereta 2 gerbong berjendela ke kaca cap, dengan roda penjepit atas-bawah (kereta tetap di rel saat berat nol) | Semua | +2-3 draw call instanced, sekitar 0,05-0,1 ms; rel tidak masuk pass bayangan | **Rendah-sedang: di depan kaca end cap B, tempat Matahari masuk; cek bayangan dan pantulan** | High | Opus 5.5 | high | `CAP`, `capGlassGeo`, sinar Matahari lewat cap di `LIGHT_GLSL`, `COOPER` |
| 37g | Lingkar Nol-G | Fisika dan pengalaman: profil a = 0,2 g, meluncur di 97,6 m/s, rem; g' dari rumus kerangka berputar di HUD (1 g turun ke 0). Arah "bawah" yang terasa miring saat percepat dan rem (gabungan g' dan a), kamera ikut miring sedikit dengan pilihan horizon tetap. Benda lepas di kabin (bola dari tombol B) melayang saat nol-g. Bintang di balik kaca cap berhenti berputar saat meluncur. Pilihan satu atau dua putaran | Semua | 0 tambahan (kabin dari 37f) | Tidak ada, tetapi **risiko pusing** bila kamera miring terlalu banyak | High | Opus 5.5 | xhigh | `stepRail()` baru, rumus `MOTO.gFelt`, lempar bola B, kamera, `scene.rotation.z` |
| 37h | Integrasi | Penanda stasiun di peta M, 2 cap paspor baru (Ekspres Skyway, Nol-G), kartu fakta fisika, baris bantuan, catatan di `docs/app/tombol.md` (E sudah dipakai), entri `I18N.en` | Semua | 0 | Tidak ada | Low | Sonnet 5.5 | low | `MAP_MARKS`, `PASPOR_LIST`, `I18N`, bantuan |
| 37i | Opsional | Trem ekspres: jadwal yang hanya berhenti di 3 halte (Spaceport, Taman Nil, Museum Cooper), A ke B sekitar 6 menit. Batas tetap 90 km/h karena perlintasan jalan | Semua | 0 | Tidak ada | Low | Sonnet 5.5 | low | `TRAM.stops`, `tram.target`, papan tujuan |
| 37j | Uji | `tools/uji_rel37.py`: naik kedua jalur, sampai tujuan, puncak Lingkar g' di bawah 0,02 g, tidak menabrak jembatan atau tur, 0 program baru saat naik, tanpa error | - | - | - | Medium | Sonnet 5.5 | medium | `tools/`, pola `uji_lalu_lintas.py` |

Urutan pengerjaan: 37a, 37b-37e (Ekspres Skyway bisa dipakai penuh), 37f-37g (Lingkar), 37h, 37j, lalu 37i bila Bhakti mau.

## Ide yang ditunda

| Ide | Alasan ditunda |
| --- | --- |
| Kereta vakum bawah tanah | Fisikanya sama dengan Ekspres Skyway tetapi tanpa pemandangan. Bisa jadi pengganti bila 37b ternyata berat di M1 |
| Kapsul pribadi pilih tujuan di peta | Perlu jalur layang atau bawah tanah ke banyak tempat; lebih cocok sesudah 37 jadi dan peta stasiun ada |
| Shuttle poros nol-g lewat sumbu | Untuk A ke B justru lebih lambat (lift 1 km di tiap ujung, end cap B butuh lift baru), dan dari tengah sumbu seluruh kota terlihat ke semua arah sehingga FPS berisiko |

## Pertanyaan untuk Bhakti

1. Lingkar Nol-G di end cap B (dekat Museum Cooper, kaca tempat Matahari masuk) atau di end cap A (dekat spaceport, sudah ada lift dan hub)? Rencana ini memakai B karena end cap A sudah padat.
2. Lingkar bawaan satu putaran (sekitar 2 menit, 15 s nol-g) atau dua putaran (sekitar 2,9 menit, 78 s nol-g)?
3. 37i trem ekspres dikerjakan sekalian atau tidak?
