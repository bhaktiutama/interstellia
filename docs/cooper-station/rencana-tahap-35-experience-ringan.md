# Rencana tahap 35: realisme dan experience ringan Copper Corn Station

Per 12 Desember 2026 · Status: rencana, belum ada kode · Cabang: `claude/project-thread-0i6c84` (lanjut dari tahap 34)

## Ringkasan

- Tahap 35 berisi 10 perbaikan yang membuat stasiun terasa lebih hidup dan lebih enak dimainkan, dengan syarat tidak menambah beban GPU. Delapan dari sepuluh langkah berjalan di CPU, audio, atau UI (biaya GPU 0), satu malah menurunkan beban GPU di malam hari, dan hanya satu (35j) menyentuh shader gedung.
- Alasannya: di GTX 1060 kota Copper sudah dibatasi GPU (pass scene 17-20 ms, sekitar 46-49 FPS Ultra di New York, hujan, dan malam; `docs/app/hasil-uji-gtx1060.md`), dan tahap 34 baru saja menambah kerja shader yang biayanya belum diukur.
- Aplikasi berjalan di WebGL2 (`THREE.WebGLRenderer`), bukan WebGPU. Analisa performa November memutuskan tetap di WebGL2 karena `WebGPURenderer` three.js tidak menjalankan `ShaderMaterial` GLSL, sedangkan Copper memakai sekitar 260 program GLSL (`docs/app/analisa-performa-threejs-webgpu.md` bagian 5). Rencana ini tidak mengubah keputusan itu.
- Urutan disusun dari dampak terbesar per biaya: mulai dari 35a (kurangi tersendat), 35b (lanjutkan dari tempat terakhir), dan 35c (angka g di HUD).

## Kondisi sekarang (audit dari kode, 12 Desember 2026)

| Aspek | Yang sudah ada | Kekurangan |
| --- | --- | --- |
| Kelancaran | Resolusi dinamis `CONFIG.dynRes` (turun / naik 0,1 per langkah), `GPUT` ms GPU di HUD, perabot dekat lewat `updateFurniture()` tiap 20 m | Kota GTX 1060: 5-31 frame > 50 ms per 10 s, maks 69-147 ms. Penyebab belum diprofil |
| Simpan permainan | localStorage hanya untuk setelan (preset, musik, planet, tab, tur sudah diputar) | Posisi, jam, dan cuaca tidak disimpan; tiap masuk mulai dari titik awal |
| Fisika terlihat | Lempar bola dengan lintasan (`trail`), tanda pendaratan, teks lab `landingOf()`; motor merasakan berat searah / melawan putaran; tur menjelaskan 0,33 g di 150 km/h | Gaya berat yang terasa tidak pernah ditampilkan saat bermain bebas; lintasan bola baru terlihat setelah dilempar |
| Lalu lintas | Mobil 6-7 jenis, antre di lampu (simulasi CPU), detail dekat (26) | Jumlah mobil tetap sepanjang hari (komentar di 24d / `TRAFFIC`) |
| Pejalan kaki | 13 karakter GLB, kepadatan menurut jam `pedAct()`, payung saat hujan, menyeberang di zebra | "Pejalan kaki tidak menghindari pemain" (komentar di blok `PEDS`); pemain menembus orang |
| Suara | Ambience sintesis (udara, mesin stasiun, kota, burung, jangkrik), langkah per permukaan `playStep(surfaceAt())`, bel trem dan perlintasan dalam 150 m, motor, shuttle, hujan, satu gema global (`createConvolver`, 4,5 s) | Hanya geser kiri-kanan (`StereoPanner`, untuk burung dan jangkrik); bel tidak datang dari arahnya; gema sama di gang sempit, ladang, dan terowongan; tidak ada suara air mancur dan sungai |
| Kendali | Keyboard, mouse, sentuh (joystick layar), kontroler VR (`shared/vr.js`) | Gamepad biasa (Xbox / PlayStation) tidak didukung di luar VR |
| Tujuan jelajah | Peta M dengan 8 pintasan fisika (Peta A), plakat air mancur, tur Y 21 titik | Tidak ada daftar tempat yang sudah dikunjungi atau alasan menjelajah sendiri |
| Lampu malam | Nyala per lantai, blok, jendela, faktor per jam `uLitT` (21c) | Di jam stabil (kantor 07.30-21.00, hunian 19.00-23.00) pola lampu diam total selama ditonton |

## Aturan biaya

- Biaya per langkah di tabel adalah **perkiraan** dari jenis kerja, bukan hasil ukur. Sandbox SwiftShader tidak bisa mengukur waktu GPU atau tersendat yang sebenarnya.
- Langkah CPU dibatasi: tiap langkah paling banyak sekitar 0,3 ms CPU per frame di GTX 1060 / M1, dan tidak boleh ada kerja yang menumpuk di satu frame (penyebab tersendat).
- Satu saklar `?t35=0` mematikan semua fitur tahap 35 (sama dengan sebelum 35). Saklar per langkah disebut di tabel.
- Teks UI baru lewat `t('...')` dengan entri `I18N.en` (dicek `tools/uji_bahasa.py`).

## Langkah

Kolom "Ide" = nomor di daftar 10 ide yang dikirim ke Bhakti.

| Langkah | Ide | Fokus | Perubahan | Preset | Perkiraan biaya | Effort | Model | Thinking | File / fungsi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 35a | 2 | Kurangi tersendat | Ukur dulu, lalu perbaiki penyebab terbesar (rincian di bawah) | Semua | GPU 0 atau turun; CPU turun | High | Opus 5.5 | high | `updateFurniture()`, `applyPixelRatio()` / `CONFIG.dynRes`, loop pembaruan per frame, `shared/prof.js` |
| 35b | 6 | Lanjutkan dari tempat terakhir | Simpan posisi, jam, cuaca, kecepatan waktu; tombol Lanjutkan di kartu mulai | Semua | 0 | Low | Sonnet 5.5 | low | kartu `#start`, `player`, `clock`, cuaca; localStorage `cooperStation.save`; `?lanjut=0` |
| 35c | 9 | Angka g di HUD | g terasa saat jalan, lari, motor, lift, hub | Semua | 0 | Low | Sonnet 5.5 | medium | `#hud`, `player.vT`, `stepMoto()`; `?gterasa=0` |
| 35d | 3 | Lalu lintas ikut jam | Sebagian mobil disembunyikan sesuai kurva jam (pola `pedAct()`) | Semua | GPU turun sedikit di malam hari; CPU turun | Medium | Sonnet 5.5 | medium | `TRAFFIC`, `updateTraffic()`, `updateTrafficNear()`, simulasi antre; `?lalin=lama` |
| 35e | 4 | Pejalan kaki memberi jalan | Orang dekat menyingkir, berhenti bila ditabrak, pemain tertahan | Semua | GPU 0; CPU sekitar 0,05 ms | Medium | Sonnet 5.5 | medium | `PEDS`, `updatePedsNew()`, kolisi pemain; `?minggir=0` |
| 35f | 1 | Suara berposisi 3D dan gema per ruang | `PannerNode` HRTF untuk sumber yang sudah ada, Doppler trem, gema ikut ruang | Semua | GPU 0; CPU audio sekitar 0,1-0,3 ms | Medium | Sonnet 5.5 | high | `AUDIO`, `startAudio()`, `updateAudio()`, bel 12b-1; `?suara3d=0` |
| 35g | 5 | Gamepad dengan getar | Modul bersama, dipakai Copper dulu, Millar dan Gargantua menyusul | Semua | 0 | Medium | Sonnet 5.5 | medium | `shared/gamepad.js` (baru, `window.PADKIT`), input Copper, `docs/app/tombol.md` |
| 35h | 7 | Paspor stasiun | Cap sekitar 30 tempat dengan kartu fakta, tab baru di peta M | Semua | 0 | Medium | Sonnet 5.5 | medium | `drawMap()` / tab peta, daftar tempat Peta A dan tur, localStorage `cooperStation.passport` |
| 35i | 8 | Garis prediksi lemparan bola | Lintasan dengan dan tanpa putaran sebelum melempar | Semua | GPU sekitar 0,01 ms (2 garis, 2 draw call) | Medium | Sonnet 5.5 | high | `throwBall()`, `launchBody()`, `landingOf()`, `trail` |
| 35j | 10 | Jendela menyala dan padam saat ditonton | Peristiwa nyala / padam acak per jendela di jam stabil | Ultra, Tinggi | GPU di bawah 0,05 ms | High | Opus 5.5 | high | `BUILD_FS` blok 21c, `uLitT`; `?jendela=lama` |

Urutan kerja yang disarankan: 35a, 35b, 35c, lalu 35d dan 35e (dunia lebih hidup), 35f (suara, perlu dengar Bhakti), 35g, 35h, 35i, dan terakhir 35j (satu-satunya langkah shader).

## Rincian per langkah

### 35a Kurangi tersendat (ide 2)

1. Ukur: catatan frame panjang di `?prof=1`. Tiap frame > 33 ms dicatat dengan waktu tiap blok pembaruan (`updateFurniture`, `updatePeds`, `updateTraffic`, `updateAudio`, burung, daun, perubahan `dynScale`) dan apakah GC terjadi. Hasilnya dicetak di konsol dan bisa disalin Bhakti.
2. Dugaan penyebab (inferensi dari kode, perlu dibuktikan oleh langkah 1):
   - `updateFurniture()` memeriksa semua instance setiap jenis perabot sekaligus dalam satu frame tiap pemain berpindah 20 m. Tahap 34c menambah sekitar 44.000 instance atap (dinding pembatas 20.300, kipas 11.195, kisi 9.835, dan lainnya), jadi beban per kejadian kemungkinan naik. Perbaikan: grid sel per jenis (hanya sel dalam radius yang diperiksa) atau dibagi ke beberapa frame.
   - Resolusi dinamis: tiap kali `dynScale` berubah, `setPixelRatio()` membuat ulang semua target render layar penuh. Perbaikan: jeda lebih lebar antar perubahan, atau ubah ukuran viewport di dalam target yang sudah ada.
   - Alokasi objek di loop per frame (GC). Perbaikan: pakai ulang vektor dan array.
3. Hasil render tidak boleh berubah: himpunan instance perabot yang dikirim ke GPU sama (urutan boleh beda).

Uji: `tools/uji_gpu_lokal.py` di GTX 1060 sebelum dan sesudah (kolom frame > 50 ms per 10 s di C4, C7, C8), `tools/ukur_muat.py cooper-station --cek`, uji sandbox membandingkan himpunan instance di 6 posisi.

### 35b Lanjutkan dari tempat terakhir (ide 6)

- Disimpan tiap 10 s dan saat halaman ditutup (`pagehide`): planet, posisi (`theta`, `za`, `h`, arah hadap), jam simulasi, cuaca, kecepatan waktu.
- Hanya dari keadaan `ground` dan `float`. Di trem, kapsul, lift, shuttle, motor, dan tur, yang disimpan adalah titik tanah terakhir.
- Kartu mulai menampilkan Lanjutkan dan Mulai baru bila ada simpanan. Bila posisi tersimpan kini di dalam gedung atau air (kota berubah setelah pembaruan), pemain dipindah ke titik awal.

Uji: sandbox simpan, muat ulang, cek posisi dan jam sama; `uji_bahasa.py`.

### 35c Angka g di HUD (ide 9)

- Rumus (kerangka berputar, sudah dipakai fisika motor): g terasa = ((omega R + vT) / (omega R))^2 untuk gerak keliling, dengan omega R = 99,05 m/s. Contoh: motor 150 km/h melawan putaran = 0,34 g, searah = 2,02 g (tur v2.1 menyebut 0,33 g untuk arah melawan).
- Ditampilkan satu baris kecil di HUD ("1,00 g"), berwarna saat menyimpang lebih dari 5%. Di hub nol-g menampilkan "0 g", di lift berkurang sesuai ketinggian (g sebanding jarak dari sumbu).
- Bisa dimatikan dari panel (localStorage).

Uji: nilai di sandbox untuk diam, lari searah dan melawan, motor 150 km/h, lift setengah jalan, hub.

### 35d Lalu lintas ikut jam (ide 3)

- Tiap mobil dapat ambang acak tetap. Kurva kepadatan per jam mengikuti pola pejalan kaki: puncak 07-09 dan 16-19 (100%), siang sekitar 70%, malam 23-05 sekitar 25-35%.
- Mobil di atas ambang "pulang": berhenti di tepi lalu hilang saat tidak terlihat (di luar radius dekat atau di belakang kamera), muncul lagi dengan cara yang sama. Simulasi antre melewati mobil yang tersembunyi.
- Biaya GPU turun sedikit (verteks mobil tersembunyi diperkecil ke nol, draw call tetap).

Risiko: antre di lampu bisa terlihat aneh saat mobil hilang di tengah barisan; dicek dengan mata di simpang pusat New York.

### 35e Pejalan kaki memberi jalan (ide 4)

- Hanya orang dalam 8 m dari pemain (biasanya kurang dari 30 orang). Orang di depan jalur pemain bergeser ke samping paling jauh 0,8 m dan sedikit melambat; bila pemain berhenti di depannya, orang itu berhenti lalu memutar.
- Pemain tertahan oleh orang (kapsul 0,3 m), tidak menembus lagi. Saat motor, orang tidak bergeser ke jalan.
- Animasi orang dibakar ke tekstur, jadi kepala tidak bisa menoleh terpisah; badan boleh berbelok sedikit ke arah pemain.

Risiko: orang tergeser ke jalan raya atau air; geseran dijepit ke trotoar dan jalur taman (`PATHSDF`).

### 35f Suara berposisi 3D dan gema per ruang (ide 1)

- Sumber yang sudah ada dipasangi `PannerNode` HRTF dengan posisi dunia: bel perlintasan, bel trem, deru trem lewat, motor pemain dari luar, shuttle terjadwal, burung dan jangkrik (kini acak kiri-kanan). Paling banyak 8 panner aktif, yang terjauh dimatikan.
- Doppler: Web Audio tidak lagi punya Doppler bawaan, jadi nada trem dan motor digeser sesuai kecepatan radial (`detune`).
- Gema per ruang: tingkat kirim ke gema global diatur dari keterbukaan sekitar pemain (tinggi gedung di sekitar dari `BUILD`, di dalam kapsul atau terowongan, hutan, ladang), ditambah gema pendek 60-120 ms di ngarai gedung.
- Pelajaran S2 (`docs/app/rencana-suara.md`): suara sintesis baru dinilai lebih jelek. Karena itu langkah ini tidak mengganti suara, hanya posisi dan gema. Suara air mancur dan sungai belum ada; bila diinginkan, sebaiknya rekaman CC0 (dicatat di `assets/KREDIT.md`), diputuskan setelah Bhakti mendengar.

Uji: Bhakti mendengar dengan headphone di simpang trem, gang sempit, ladang, kapsul terowongan, dengan `?suara3d=0` sebagai banding.

### 35g Gamepad dengan getar (ide 5)

- Modul baru `shared/gamepad.js` (`window.PADKIT`, skrip biasa seperti modul bersama lain) membaca `navigator.getGamepads()` dengan pemetaan standar dan zona mati, lalu mengisi input yang sudah ada (joystick sentuh dan tombol).
- Pemetaan usulan Copper: stik kiri jalan, stik kanan melihat, A lompat, B aksi (E), X lempar, Y peta (M), pemicu kanan / kiri gas dan rem motor, LB / RB lensa atau naik-turun shuttle, Start panel. Ditulis di `docs/app/tombol.md`.
- Getar (`vibrationActuator`) saat mendarat dari lompatan, mesin motor menyala, motor di jalan kasar, sandar shuttle. Chrome dan Edge mendukung; Safari di Mac terbatas.
- Tidak aktif saat sesi VR berjalan (kontroler VR tetap lewat `shared/vr.js`).

### 35h Paspor stasiun (ide 7)

- Sekitar 30 tempat: 8 pintasan fisika Peta A, dek pandang, hub nol-g, air mancur Coriolis, rumah Cooper, menara ikon, danau terbesar, hutan, terminal dermaga, saat gerhana (peristiwa, bukan tempat), naik motor 150 km/h, dan lainnya. Daftar akhir disetujui Bhakti.
- Cap didapat saat masuk radius tempat (cek tiap 0,5 s). Muncul kartu kecil dengan satu fakta fisika (memakai ulang teks tur dan plakat bila ada).
- Tab Paspor di peta M: tempat yang sudah dan belum dikunjungi, jumlah cap. Disimpan di localStorage.

### 35i Garis prediksi lemparan bola (ide 8)

- Saat tombol lempar ditahan, lintasan dihitung dengan fisika yang sama dengan bola sungguhan (`launchBody()` dan integrator yang dipakai `landingOf()`), diperbarui 10 kali per detik.
- Dua garis: lintasan sebenarnya (berwarna) dan lintasan bila stasiun tidak berputar (abu-abu putus-putus), sehingga beda akibat Coriolis terlihat. Titik pendaratan ditandai.
- Lepas tombol = lempar seperti sekarang. Bisa dimatikan di panel Lab.

### 35j Jendela menyala dan padam saat ditonton (ide 10)

- Di `BUILD_FS` blok 21c: ambang nyala per jendela diberi pergeseran pelan yang berganti tiap 3-20 menit simulasi per jendela (dari `uTime` dan hash jendela), sehingga sesekali satu jendela padam atau menyala walau faktor jam tetap.
- Hanya di jarak dekat sampai sekitar 300 m (dari jauh tetap rata-rata) dan hanya Ultra dan Tinggi; jumlah jendela menyala rata-rata tidak berubah.
- Tidak boleh berkedip cepat: perubahan per jendela paling cepat 3 menit simulasi.

## Catatan keamanan

- 35j mengubah `BUILD_FS` (shader terbesar Copper): wajib `tools/ukur_muat.py cooper-station --cek` (0 program baru di frame pertama dan saat tombol); tanpa pembagian dengan nilai yang bisa nol, tanpa `pow()` basis negatif (aturan NaN M1).
- 35a menyentuh LOD perabot dan resolusi dinamis: hasil render harus identik, dicek dengan himpunan instance, bukan screenshot berulang.
- 35d dan 35e mengubah simulasi CPU yang dilihat tur Y (lalu lintas di rute motor, orang di air mancur): cek tur v2.15 masih lancar.
- "Pertahankan yang ada": saklar `?t35=0` dan saklar per langkah mengembalikan perilaku sebelum 35; urutan angka acak kota dan collider gedung tidak berubah.

## Uji per langkah

| Uji | Kapan |
| --- | --- |
| `tools/ukur_muat.py cooper-station --cek` | Setelah tiap langkah |
| `tools/uji_bahasa.py` | 35b, 35c, 35g, 35h, 35i (teks UI baru) |
| `tools/uji_gpu_lokal.py` di GTX 1060 dan M1 (Bhakti) | Sebelum dan sesudah 35a; setelah 35d dan 35j |
| Dengar dengan headphone (Bhakti) | 35f |
| Gamepad Xbox / PlayStation di Chrome (Bhakti) | 35g |
| Tur Y lengkap | 35d, 35e |

## Risiko yang perlu dicek pemilik

| Risiko | Langkah | GPU / perangkat |
| --- | --- | --- |
| Tersendat tidak berkurang karena penyebabnya ternyata lain (misalnya kompilasi shader atau driver) | 35a | GTX 1060 (Direct3D11 lewat ANGLE) |
| Muat pertama makin lama | 35j | GTX 1060 |
| Titik putih berkedip di jendela | 35j | M1 |
| Mobil hilang atau muncul di depan mata | 35d | Keduanya |
| Orang tergeser ke jalan atau tumpang tindih | 35e | Keduanya |
| Suara terasa aneh atau lebih jelek (pengalaman S2) | 35f | Telinga, bukan GPU; Safari di M1 diuji terpisah |
| Getar tidak jalan | 35g | Safari di Mac |

## Batasan rencana ini

- Semua angka biaya adalah perkiraan; hanya 35a yang mulai dengan pengukuran.
- Biaya tahap 34 belum diukur di GTX 1060 dan M1, jadi ruang untuk 35j mungkin lebih sempit dari perkiraan.
- Data tersendat diambil 15 November 2026, sebelum tahap 33 dan 34.
- Daftar tempat paspor (35h) dan pemetaan tombol gamepad (35g) adalah usulan dan perlu disetujui Bhakti.

## Catatan pengerjaan (12 Desember 2026)

Semua langkah dikerjakan di cabang `claude/project-thread-0i6c84`, satu commit per langkah. Tiap langkah diuji muat di sandbox (155 program shader, 0 program baru saat tombol P, P, Q, tanpa error) dan diuji fungsinya lewat `window.__station`. Saklar umum `?t35=0` mematikan semua langkah 35.

| Langkah | Commit | Saklar | Hasil uji sandbox | Beda dari rencana |
| --- | --- | --- | --- | --- |
| 35a | 4f0d094 | `?lancar=0`; log `?tersendat=1` atau `?prof=1` | Himpunan instance perabot sama persis (72 jenis x 7 titik x 4 radius, 0 beda); kandidat 2,68% dari semua; loop pilih 4,2 ms jadi 0,11 ms per kejadian (CPU sandbox) | Resolusi dinamis: naik kembali butuh 8 s FPS tinggi dan minimal 12 s sejak turun terakhir |
| 35b | 64be32d | `?lanjut=0` | Posisi, arah, jam, kecepatan waktu, orbit, cuaca kembali sama | Hanya disimpan dari `ground` (bukan dek, motor, perjalanan B1, kamera luar, tur); `float` tidak disimpan |
| 35c | 587ffbc | `?gterasa=0` | 1,000 / 1,104 / 0,902 g untuk vT 0 / +5 / -5 m/s | HUD sudah punya g lokal dan motor sudah menampilkan g terasa; yang baru: g terasa saat jalan / lari, 0 g saat melayang, warna kuning bila beda > 5%. Tanpa tombol panel |
| 35d | 0aa7709 | `?lalin=lama` | Jam 15: kepadatan 0,75 (2.618 dari 3.479 mobil); jam 02: 0,3 (1.061 mobil) | Mobil hanya berganti di luar 350 m dari mata; bus selalu jalan |
| 35e | e18d5a1 | `?minggir=0` | Pejalan kaki bergeser ke samping dan berhenti 1,2 s bila tepat di depan | Pakai `colAt()` (bukan PATHSDF); coba sisi lain bila satu sisi terhalang |
| 35f | f8d1bd7 | `?suara3d=0` | Panner HRTF dibuat dan dilepas (maks 8); gema 0,23 + pantulan 0,3 di kota rapat, 0,10 / 0,05 di pinggir | Tidak ada suara trem berjalan yang bisa diberi Doppler, jadi Doppler dipasang di desis ban mobil terdekat dan bel trem. Keterbukaan ruang dari kepadatan kota (bukan tinggi gedung satu per satu), hutan, dan ruang tertutup |
| 35g | a04fc2e | `?gamepad=0` | Gamepad tiruan: stik kiri jalan, A lompat, Y buka peta, B tutup peta | LB / RB = lensa hanya di mode kamera; jalan kaki tidak memakai LB / RB |
| 35h | 7f44dfc | `?paspor=0` | Cap Rumah Cooper didapat, kartu tampil, tab Paspor "1 dari 30 cap" | Daftar 30 tempat di `PASPOR_LIST` (usulan, menunggu persetujuan) |
| 35i | a30e860 | `?prediksi=0`; tombol di panel Fisika | Garis 72 titik dari tangan sampai lantai (r 998,5 ke 1.000,0 m); 0 program baru | Garis pembanding bukan "stasiun tidak berputar" (tanpa putaran tidak ada gravitasi, jadi bola lurus) tetapi parabola gravitasi lurus 1 g tanpa Coriolis, seperti di Bumi; berhenti saat menembus lantai lengkung |
| 35j | e27daa7 | `?jendela=lama` | `uWinOn` 1 di Ultra / Tinggi, 0 di Sedang; 155 program | Peluang balik seimbang sehingga rata-rata nyala per jam sama dengan 21c |

Belum diuji: FPS dan tersendat di GTX 1060 dan M1, telinga (35f), gamepad sungguhan (35g), dan tampilan jendela malam di M1 (35j).
