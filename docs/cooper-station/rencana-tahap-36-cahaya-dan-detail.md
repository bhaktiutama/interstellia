# Rencana tahap 36: cahaya, warna, dan detail Copper Corn Station

Per 12 Desember 2026 · Status: **36a-36m dikerjakan**, menunggu uji visual dan FPS Bhakti (GTX 1060, M1) · Cabang: `claude/project-thread-0i6c84` (main sudah berisi tahap 34 dan 35, PR #2)

## Ringkasan

- Tahap 36 memperbaiki sistem yang **sudah ada**, bukan membuat sistem baru: kurva warna ACES dan white balance, adaptasi mata `ADAPT`, GTAO, TAA (V5), pohon 21 jenis (25), perabot kota (33b), rumah (32), mobil detail (26), dan motor yang bisa dinaiki. Syarat dari Bhakti: detail dan pengalaman naik, FPS tidak turun drastis.
- TAA memang sudah ada sejak V5, tetapi **hanya menyala di preset Ultra** dengan efek layar Tinggi, dan mati di pesawat. Di Tinggi, Sedang, Rendah, dan Hemat yang dipakai adalah FXAA atau tanpa penghalus. Tidak pernah dihapus.
- Temuan terpenting: di efek layar Mati (preset **Rendah dan Hemat**, termasuk preset awal MacBook M1 dan ponsel) gambar HDR hanya disalin ke layar oleh `copyOutMat` tanpa eksposur dan tanpa kurva ACES. Langkah 36a menyamakan tampilannya dengan Ultra dengan biaya hampir 0, karena pass salin itu sudah berjalan.
- Urutan dari dampak terbesar per biaya: 36a (warna sama di semua preset), 36b (grading LUT per jam dan cuaca), 36d (peta cahaya sekitar yang dibakar saat muat), lalu TAA, pohon, ornamen, dan terakhir mengemudi mobil dari dalam (paling mahal untuk dikerjakan, biaya GPU hanya saat mengemudi).
- Tiga langkah ditandai **berisiko menurunkan FPS secara terasa**: 36g (TAA di preset Tinggi), spion yang dirender sungguhan di 36k, dan 36d bila resolusi peta terlalu besar (waktu muat dan memori). Semuanya punya saklar dan bawaan yang aman.

## Kondisi sekarang (audit dari kode, 12 Desember 2026)

| Aspek | Yang sudah ada | Kekurangan dibanding game AAA |
| --- | --- | --- |
| Tone mapping | `compMat`: eksposur `POST.exposure` 1,45, `ADAPT` (log luminans 192 titik, naik 0,6 s / turun 2,5 s), ACES fitted (Stephen Hill), white balance `uWhite` dari `CONFIG.wb`, vignette, grain. Kamera rangefinder (K) punya pengali eksposur sendiri | Kurva tetap satu, tidak bisa diatur bahu dan kakinya. ACES fitted menggeser warna lampu jenuh (oranye jadi kuning, merah jadi oranye) dan memudarkan sorot terang. Di efek layar Mati (Rendah, Hemat) tidak ada eksposur maupun kurva sama sekali (`copyOutMat` hanya `colorspace_fragment`) |
| Color grading | Tidak ada LUT. Nuansa per jam berasal dari warna cahaya `uL_SunlineCol`, `uL_AmbCol`, kabut pagi (21e), dan cuaca N | Game AAA memakai LUT 3D per waktu dan cuaca (pagi hangat, siang netral, senja, malam biru kehijauan, hujan pucat) yang dicampur halus. Mode foto tidak punya pilihan "look" |
| Cahaya sekitar | `stationLight()`: sunline + ambient seragam `uL_AmbCol` (17d, warna rata-rata daratan) dikali `0.7 + 0.3 d`, dikurangi `roof` dari peta bayangan sunline (hanya atap dekat di atas kepala), cincin lampu end cap, Matahari lewat kaca cap. `nightLight()` untuk lampu jalan. AO layar GTAO radius 2 m di Ultra dan Tinggi | Tidak ada cahaya yang dibakar (baked). Ambient sama di ladang terbuka dan di gang antara menara 150 m, sama di bawah tajuk pohon dan di lapangan. Di Sedang, Rendah, dan Hemat tidak ada AO apa pun. Pantulan cahaya lampu malam ke dinding sekitar tidak ada |
| AO per objek | Daun: atribut `aAo` (atas terang, bawah gelap, 25k). Gedung: kaki dinding kotor (32), noda bertekstur | Mobil, perabot kota, dan bagian rumah tidak punya AO per verteks; tanpa GTAO mereka tampak "melayang" |
| TAA | V5: `TAA`, `taaBegin()` / `taaEnd()`, jitter Halton 8, riwayat diproyeksikan ulang dari kedalaman, dijepit ke tetangga (`POSTKIT.TAA_FS`), pass akhir mempertajam 0,22 + grain. Syarat aktif: `PRESET.idx === 0`, `POST.mode === 0`, bukan `ext.flight`. `?taa=0` mematikan | Hanya Ultra. Tidak ada vektor gerak per objek: mobil, trem, orang, dan daun yang bergoyang hanya ditahan penjepit tetangga (jejak tipis atau kabur saat bergerak). Penjepit min-max RGB, belum variance clipping di YCoCg. Resolusi dinamis turun ke 0,7 tanpa dibantu TAA (gambar langsung lebih buram) |
| Pohon | 21 jenis `TREE_SPECIES`, 2 template per jenis, atlas daun dua, kulit per jenis (25f), tajuk bergumpal (25l), warna natural (27), getar daun `aFlex` (25g), impostor oktahedral `OCT` di Ultra | Goyang hanya di gugus daun; batang dan cabang kaku, jadi daun bergerak lepas dari cabangnya. Tanah di bawah tajuk sama terangnya dengan lapangan (serakan daun dihapus di 20d karena mozaik). Pohon jalan kota tanpa kisi pohon, penyangga, atau pangkas |
| Rumah | Atap `gable` / `gablez` / `hip` / `gambrel` / `flat` / `silo` (70% pelana), cerobong, beranda, pergola, isi halaman (32), jendela dan pintu bertekstur (32, 34) | Tidak ada jendela atap (dormer), jendela menonjol (bay), daun jendela, kotak bunga, talang dan pipa turun, pintu garasi, pagar beragam; warna rumah dari palet kecil |
| Ornamen kota | Perabot 33b (bangku, tempat sampah, hidran, pot semak, kotak surat, kotak panel, lampu lalu lintas), halte (33c), kanopi, papan toko (32), AC jendela dan tangga darurat (22), kafe trotoar | Tidak ada rak sepeda, tiang pembatas (bollard), papan arah, spanduk di tiang lampu, payung kafe beragam, mural, kios koran; variasi per instance hanya warna (`TINT33`) |
| Kendaraan dari dalam | Motor: naik / turun C, kamera di mata pengendara `MOTO_V.eye`, dasbor kanvas `MOTO_V.dashG`, fisika `stepMoto` dengan berat yang terasa (35c). Mobil: 7 bentuk detail dekat (26), lalu lintas antre di lampu, tidak bisa dinaiki | Tidak ada mobil yang bisa dikemudikan, tidak ada kabin, dasbor, setir, atau spion |

## Aturan biaya

- Biaya GPU di tabel adalah **perkiraan** dari jenis kerja (jumlah ambilan tekstur, segitiga, pass), bukan hasil ukur. Sandbox SwiftShader tidak bisa mengukur waktu GPU.
- Patokan GTX 1060 (`docs/app/hasil-uji-gtx1060.md`): kota Ultra 46-49 FPS, pass scene 17-20 ms. Batas total tambahan untuk semua langkah yang menyala bawaan di kota Ultra: sekitar 0,5 ms GPU (sekitar 1 FPS). Langkah di atas batas itu wajib mati bawaan atau hanya di preset tertentu.
- M1 belum pernah diuji; preset awalnya Hemat. Semua perubahan shader mengikuti aturan NaN M1 (tanpa `normalize()` vektor nol, tanpa `pow()` bilangan negatif, pembagi dijaga).
- Tidak boleh ada program baru saat tombol (P1): LUT dan parameter grading lewat uniform dan tekstur, bukan `#define` baru. Cek `tools/ukur_muat.py cooper-station --cek`.
- Satu saklar `?t36=0` mematikan semua tahap 36. Saklar per langkah di tabel.
- Teks UI baru lewat `t('...')` dengan entri `I18N.en`.

## Langkah

| Langkah | Topik | Perubahan pada sistem yang ada | Preset | Perkiraan biaya GPU | Risiko FPS | Effort | Model | Thinking | File / fungsi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 36a | Tone mapping | Mode efek layar Mati memakai eksposur, `ADAPT` (nilai terakhir), ACES, white balance, dan grading yang sama dengan `compMat`, di pass salin yang sudah ada | Rendah, Hemat | Sekitar 0 (rumus di pass yang sudah ada) | Tidak ada | Medium | Sonnet 5.5 | medium | `copyOutMat`, `postCopy()`, `POST`, `ADAPT` |
| 36b | Color grading | LUT 3D 32x32x32 (tekstur 1024x32) dibuat di JS dari parameter grading (lift / gamma / gain, saturasi, split-tone, kontras), dua LUT dicampur menurut jam, cuaca N, gerhana, dan dalam ruangan. Dipakai sesudah ACES | Semua | 1 ambilan tekstur per piksel, sekitar 0,03-0,05 ms | Tidak ada | Medium | Sonnet 5.5 | medium | `compMat`, `copyOutMat`, `POSTKIT` (pembuat LUT), jam `clock`, cuaca |
| 36c | Kurva filmic | Pilihan kurva: ACES fitted (bawaan sekarang) atau AgX (warna lampu jenuh tidak bergeser, sorot terang memudar ke putih lebih alami); bahu dan kaki bisa diatur di panel ` | Semua | 0 (ganti rumus) | Tidak ada | Low | Sonnet 5.5 | low | `aces()` di `compMat`, panel kontrol, `?tm=agx` |
| 36d | Cahaya baked | Peta cahaya sekitar 2D dalam koordinat silinder terbuka (s, za), dibakar saat muat dari tapak dan tinggi gedung, tajuk pohon, dan lampu jalan. Kanal: keterlihatan langit di tanah, laju terang ke atas, bayangan sekitar tajuk, pantulan lampu malam. `stationLight()` mengali ambient dengan peta ini | Semua (resolusi per preset) | 1-2 ambilan per piksel, sekitar 0,05-0,15 ms; memori 1-4 MB; muat +0,2-0,5 s | Rendah, asal resolusi dijaga | High | Opus 5.5 | high | `LIGHT_GLSL` / `stationLight()`, `nightLight()`, `BUILD`, `TREES`, lampu jalan, `?baked=0` |
| 36e | Cahaya baked | Probe warna sekitar: grid kasar 64x64 warna ambient per wilayah dari peta lahan (17d), ganti satu warna `uL_AmbCol` untuk seluruh silinder | Semua | 1 ambilan, < 0,02 ms | Tidak ada | Medium | Opus 5.5 | high | 17d `FAR.landData`, `uL_AmbCol` |
| 36f | Cahaya baked | AO per verteks dibakar saat muat untuk template mobil, perabot 33b, halte, dan bagian rumah (kolong mobil, bawah bangku, bawah teritis) | Semua | 0 (atribut di template) | Tidak ada | Medium | Sonnet 5.5 | medium | `CAR_SHAPE` / `carShape()`, perabot `FURN`, `partsGeo()` rumah |
| 36g | TAA | Perbaikan TAA yang ada: penjepit variance di YCoCg, masker objek bergerak (mobil, trem, orang, daun dekat menulis tanda ke kanal alfa HDR, riwayat dikurangi di sana), ketajaman menurut gerak kamera | Ultra | Sekitar +0,1-0,3 ms | Rendah | High | Opus 5.5 | high | `POSTKIT.TAA_FS`, `taaMat`, `taaOutMat`, material mobil / orang / trem / daun |
| 36h | TAA | TAA juga di preset Tinggi (pilihan di panel, bawaan mati sampai diukur Bhakti) | Tinggi | Perkiraan 0,4-0,8 ms di DPR 1,5 | **Terasa di GTX 1060** bila bawaan nyala | Medium | Sonnet 5.5 | medium | `taaBegin()` syarat `PRESET.idx`, panel, `?taa=1` |
| 36i | TAA | Opsional, sesudah 36g: TAA sebagai pembesar saat resolusi dinamis turun (render 0,7-0,9, keluaran penuh dari riwayat) | Ultra (lalu Tinggi) | Bisa menaikkan FPS | Risiko kualitas (jejak), bukan FPS | High | Opus 5.5 | xhigh | `CONFIG.dynRes`, `applyPixelRatio()`, `taaMat` |
| 36j | Pohon | Goyang bertingkat: batang, cabang, dan daun bergoyang bersama menurut tinggi dan jarak dari batang (daun tidak lagi lepas dari cabang); tanah di bawah tajuk lebih gelap dari 36d; pohon jalan kota dengan kisi besi, penyangga, dan bentuk pangkas | Semua (goyang cabang Ultra, Tinggi) | Sekitar 0,05-0,1 ms (rumus verteks), kisi dan penyangga +2 draw call instanced | Rendah | High | Opus 5.5 | high | shader kulit dan daun pohon (`LEAF_FLEX`), `makeTree()`, `TREE_SPECIES`, `OCT` |
| 36k | Rumah | Ornamen rumah beragam: dormer, jendela bay, daun jendela, kotak bunga, talang dan pipa turun, pintu garasi, pagar 4 gaya, palet cat lebih luas; dipilih dari seed rumah, hanya dalam radius LOD dekat | Semua (radius per preset) | Perkiraan +4-8 draw call instanced, +30-60 ribu segitiga di dekat pemain; tidak masuk pass bayangan | Rendah | Medium | Sonnet 5.5 | medium | `BUILD`, `partsGeo()` rumah, blok rumah 4850-4880, halaman 32 |
| 36l | Kota | Ornamen kota beragam: rak sepeda, bollard, papan arah, spanduk tiang lampu, payung kafe, kios koran, mural di dinding buta; variasi bentuk per instance (bukan hanya warna) | Semua (radius per preset) | +4-6 draw call instanced dekat, segitiga kecil | Rendah | Medium | Sonnet 5.5 | medium | perabot `FURN` / `FURN_CAND` (35a), `SPEC33`, `TINT33`, dinding gedung |
| 36m | Mobil dari dalam | Naik mobil parkir dengan C (seperti motor), kamera dari kursi pengemudi, kabin (dasbor kanvas, setir berputar, jok, pilar), mouse menoleh, V = kamera belakang mobil, suara mesin dari synth motor, lalu lintas berhenti di belakang pemain | Semua | Saat mengemudi: kabin 1-3 draw call, 5-10 ribu segitiga; spion dirender sungguhan **hanya Ultra, mati bawaan** (perkiraan 1-2 ms) | Spion: **terasa**; tanpa spion: rendah | High | Opus 5.5 | high | `MOTO`, `motoMount()`, `stepMoto`, `MOTO_V`, `CAR_SHAPE`, `LALIN`, suara motor |

## Catatan pengerjaan (12 Desember 2026)

Ringkasan: semua langkah 36a-36m ada di cabang, satu commit per langkah (36a-36c satu commit). Uji sandbox (SwiftShader) sesudah tiap langkah: halaman termuat tanpa error, 0 shader rusak, 0 program baru saat tombol P dan Q (36m juga V dan selama mengemudi). Program saat muat 158 (155 sebelum tahap 36). Waktu GPU tidak bisa diukur di sandbox; FPS menunggu Bhakti.

| Langkah | Hasil | Saklar | Bawaan |
| --- | --- | --- | --- |
| 36a | `SALIN`: pass salin efek layar Mati (Rendah, Hemat) kini memakai eksposur, `ADAPT`, kurva, white balance, dan grading yang sama dengan `compMat` | `?salin=lama` | Nyala |
| 36b | `GRADE`: LUT 3D 32x32x32 (`Data3DTexture`) dari parameter grading, dua LUT dicampur; nuansa otomatis per jam, cuaca, gerhana; pilihan otomatis, netral, hangat, film, hitam putih, mati (tombol Warna di panel, disimpan di localStorage) | `?grade=0` | Otomatis |
| 36c | AgX sebagai pilihan kurva di `GRADE_GLSL` (`shared/post.js`); tombol Kurva warna di panel | `?tm=agx` atau `?tm=aces` | ACES |
| 36d | `BAKED`: peta cahaya sekitar dalam koordinat (s, za), grid 1024 x 1280, dibakar saat muat ke render target (uniform `uL_AmbMap`, `uL_AmbK`) | `?baked=0` | Nyala |
| 36e | `TINT36`: rona warna ambient per wilayah | `?rona=0` | Nyala |
| 36f | `AO36`: AO per verteks (`aoBake`, `aoColor`) untuk template mobil (atribut `aAO`) dan perabot kota | `?ao=0` | Nyala |
| 36g | `TAAM`: topeng objek bergerak (material `userData.taaMove` menulis alfa 0,5; `TAA_MASK` di `shared/post.js`; `compMat` `uMaskOut`) | `?taamask=0` | Nyala (Ultra) |
| 36h | `TAAH`: TAA juga di preset Tinggi, tombol TAA di Tinggi di panel | `?taa=1` atau tombol (localStorage `cooperStation.taaTinggi`) | **Mati** |
| 36i | `TAAU`: TAA sebagai pembesar saat resolusi dinamis turun (`TAA_UP`) | `?taau=1` | **Mati, eksperimen** |
| 36j | `BEND36`: batang dan cabang ikut lengkung angin yang sama dengan daun (`TREE_BEND_GLSL`, juga di pass bayangan); kisi besi pohon jalan (3.925) dan penyangga pohon muda (1.059) | `?lentur=0` | Nyala |
| 36k | `ORN36`: daun jendela (20.162), kotak bunga (7.054 + 7.501), talang (26.370), pipa turun dan siku (14.667 masing-masing), pintu garasi (160), kotak surat (3.508). Instanced, radius dekat 90-160 m, tanpa bayangan, dipilih dari hash posisi rumah (urutan acak dunia tidak bergeser) | `?ornamen=0` | Nyala |
| 36l | `KOTA36`: tonggak beton (48) dan besi (173) di ujung zebra persimpangan arteri, papan arah jari tiga dan dua lengan (17), kios koran (7) dan gerobak kopi (9) di trotoar arteri pusat | `?kota=0` | Nyala |
| 36m | `CAR36`: E di dekat mobil parkir (dalam 2,8 m, menghadap mobil) = kemudikan; C atau E = keluar di bawah 10 km/h; V = kamera belakang. Fisika `stepMoto` dengan `MOTO.car` (percepatan 2,7 / 4,0 m/s2, 60 / 120 km/h, mundur 15 km/h, guling bodi kecil, tabrakan tiga titik). Kabin: dasbor, tudung instrumen, layar tengah, konsol, panel pintu, jok, pilar A / B / C, plafon, pelindung matahari, spion kotak gelap; setir berputar; instrumen memakai kanvas dasbor motor. Pengemudi di kanan. Mobil ditinggal di tempat keluar dan bisa dikemudikan lagi | `?mobil=0` | Nyala |

Koreksi terhadap rencana di atas:

- TAA (V5) ternyata sudah memakai penjepit di ruang YCoCg; 36g hanya menambah topeng objek bergerak.
- Peta cahaya 36d berukuran sekitar 5,2 MB (bukan 1-4 MB).
- Rumah tidak mendapat AO per verteks di 36f (hanya mobil dan perabot).
- 36m memakai E untuk naik mobil, bukan C, karena C tetap memanggil motor seperti sebelumnya.

Yang dilewati dan alasannya:

| Butir | Langkah | Alasan |
| --- | --- | --- |
| Dormer | 36k | Warna genteng dihitung di GPU dari hash posisi instance, jadi atap dormer tidak bisa disamakan warnanya dari JS |
| Jendela bay | 36k | Kotak menonjol tanpa lampu interior tampak mati di malam hari |
| Pagar 4 gaya | 36k | Pagar dihapus atas permintaan Bhakti di revisi foto 32k |
| Palet cat lebih luas | 36k | Akan mengubah warna rumah yang sudah ada |
| Mural di dinding buta | 36l | Mendeteksi dinding buta gedung secara prosedural terlalu rumit untuk tahap ini |
| Spanduk tiang lampu, variasi payung kafe | 36l | Belum dikerjakan; rak sepeda sudah ada sejak 33 |
| Spion dirender sungguhan | 36m | Mahal (satu render scene tambahan); diganti kotak gelap |
| Lalu lintas antre di belakang mobil pemain | 36m | Simulasi mobil AI tidak membaca posisi pemain; mobil AI bisa menembus mobil pemain |
| Hujan di kaca depan | 36m | Belum dikerjakan |

## Rincian per langkah

### 36a: warna sama di semua preset

- Dari kode: `postEnd()` di efek layar Mati menjalankan `postCopy()` = `copyOutMat`, yang hanya mengubah ruang warna. `renderer.toneMapping` tidak diatur, jadi gambar Rendah dan Hemat tidak mendapat eksposur 1,45 maupun kurva ACES. Sorot terang (lampu, langit di kaca, sunline) terpotong rata, dan nuansanya beda dari Ultra. Ini perlu dicek visual oleh Bhakti di M1 sebelum dan sesudah.
- Perbaikan: pindahkan rumus eksposur + ACES + white balance (+ LUT 36b) ke fungsi GLSL bersama dan pakai di `compMat` dan `copyOutMat`. Adaptasi mata: target 1x1 `POST_R.lum` cukup murah (192 ambilan di target 1x1), jadi bisa ikut dijalankan; bila diukur mahal di M1, pakai nilai tetap.
- "Pertahankan yang ada": `?grade=lama` = salinan polos seperti sekarang.

### 36b: grading LUT per jam dan cuaca

- LUT dibuat di JS (tanpa aset dari luar): 32x32x32 disusun sebagai tekstur 1024x32, dihitung ulang hanya saat parameter berubah (sekitar 1-2 ms CPU, tidak tiap frame). Dua LUT aktif (sekarang dan tujuan) dicampur di shader.
- Usulan grading awal (diatur bersama Bhakti dari foto): pagi (05.00-09.30, bersama kabut pagi) hangat dan sedikit pucat; siang netral; senja (gerhana menjelang) oranye di sorot terang, biru di bayangan; malam biru kehijauan di bayangan, lampu tetap hangat; hujan saturasi turun 20%, kontras turun; dalam ruangan (rumah Cooper, terminal) netral hangat; gerhana Saturnus dingin.
- Mode foto (F) dapat pilihan look: Netral, Hangat, Film, Hitam putih. Kamera rangefinder (K) tidak berubah kecuali dipilih.

### 36c: kurva AgX sebagai pilihan

- ACES fitted tetap bawaan agar tampilan sekarang tidak berubah tanpa diminta. AgX ditambahkan sebagai pilihan di panel dan `?tm=agx`; bila Bhakti suka, bisa dijadikan bawaan nanti.
- Risiko M1: AgX memakai `log2` dan `pow`; input dijepit ke positif kecil sebelumnya.

### 36d: peta cahaya sekitar yang dibakar

- Dasar: semua gedung, rumah, dan pohon sudah punya posisi (s, za), tapak, dan tinggi di CPU (`BUILD`, daftar menara, `TREES`). Saat muat, untuk tiap sel peta dihitung seberapa banyak langit (sisi seberang silinder dan sunline) terlihat dari tanah dan dari ketinggian 10 m, dengan memindai penghalang di 8-16 arah (horizon map). Hasil disimpan sebagai tekstur kecil.
- Kanal: R = keterlihatan langit di tanah, G = laju naiknya ke atas (dinding atas menara tetap terang), B = bayangan sekitar tajuk pohon (bawah pohon lebih gelap, tanpa tekstur serakan yang dulu mozaik), A = pantulan lampu jalan malam ke dinding dan tanah sekitar (posisi lampu sudah diketahui).
- Resolusi per preset: kota 2 m per sel, luar kota 8 m (dua tekstur), Hemat setengahnya. Perkiraan memori 1-4 MB, waktu muat +0,2-0,5 s (dikerjakan di sela `bootStep`, bisa dipindah ke worker bila terasa).
- Efek: gang antar menara dan halaman dalam lebih teduh, kaki gedung menyatu dengan tanah walau GTAO mati (Sedang, Rendah, Hemat), pohon tidak melayang di atas rumput. GTAO tetap untuk detail kecil di Ultra dan Tinggi; keduanya dikali dengan batas bawah agar tidak terlalu gelap.
- Effort High karena menyentuh `LIGHT_GLSL` dan `shUnroll` (koordinat silinder terbuka). Jaga: tidak ada pembagian dengan tinggi 0, tekstur NearestFilter atau linear dengan sampel di dalam batas.

### 36e: probe warna sekitar

- Sekarang ambient memakai satu warna rata-rata daratan untuk seluruh silinder. Cahaya dari sisi seberang sebenarnya bergantung pada apa yang ada di atas kepala: di atas hutan lebih hijau, di atas kota lebih abu-abu, di atas danau lebih biru.
- Grid 64x64 warna dihitung dari peta lahan yang sudah dibaca sekali (`FAR.landData`), diperhalus, dan dibaca satu kali per piksel. Biaya sangat kecil; perubahannya halus.

### 36f: AO per verteks untuk template

- Template mobil, perabot, halte, dan bagian rumah dibuat sekali saat muat. AO dihitung per verteks pada template (sampel sinar ke bagian lain template dan ke bidang tanah), disimpan sebagai atribut, dipakai di shader yang sama. Biaya GPU 0; muat bertambah sedikit (perkiraan < 0,1 s karena hanya template).

### 36g: TAA yang lebih bersih

- Penjepit riwayat diubah ke variance clipping di ruang YCoCg (lebih sedikit jejak dan kedipan).
- Masker gerak: material mobil, trem, orang, dan daun dekat menulis tanda ke kanal alfa target HDR (dicek dulu bahwa kanal itu tidak dipakai objek transparan; bila dipakai, tanda ditulis lewat stencil). Di piksel bertanda, bobot riwayat diturunkan (0,9 ke sekitar 0,6), jadi mobil yang lewat tidak meninggalkan jejak. Tanpa render target tambahan.
- Pertajam pass akhir mengikuti kecepatan kamera (diam = lebih tajam, bergerak = sedikit lebih lembut).

### 36h: TAA di Tinggi

- Di kota GTX 1060, Ultra dan Tinggi hampir sama FPS-nya (47,9 / 49,7). Tinggi memakai DPR 1,5, jadi TAA di sana lebih murah daripada di Ultra. Tetap ditandai berisiko: bawaan mati, Bhakti menyalakan dari panel, lalu diukur dengan `tools/uji_gpu_lokal.py` sebelum dijadikan bawaan.

### 36i: TAA sebagai pembesar (opsional)

- Saat resolusi dinamis turun, gambar sekarang langsung lebih buram. Dengan jitter TAA, riwayat beberapa frame bisa merekonstruksi resolusi penuh (seperti TAAU di mesin AAA). Hasil: FPS bisa naik dengan kualitas hampir sama. Dikerjakan hanya bila 36g sudah stabil, karena jejak gerak lebih terlihat saat resolusi rendah.

### 36j: pohon

- Goyang bertingkat: satu fungsi angin yang sama dipakai di shader kulit batang dan di shader daun, dengan bobot menurut tinggi (batang bawah diam, puncak bergoyang) dan jarak dari batang (ujung cabang lebih lentur). `aFlex` per jenis (25g) tetap. Daun tidak lagi bergeser lepas dari cabangnya.
- Tanah di bawah tajuk: lewat kanal B peta 36d.
- Pohon jalan kota (basswood, ash, beech, honey locust): kisi besi di trotoar, dua penyangga kayu pada sebagian pohon muda, bentuk pangkas (tajuk dinaikkan dari trotoar). Instanced, hanya dalam radius perabot dekat.
- Impostor `OCT` dibakar ulang hanya bila warna atau bentuk berubah; goyang tidak memengaruhi impostor.

### 36k: ornamen rumah

- Dipilih dari seed rumah yang sudah ada (urutan acak dunia tidak bergeser: seed turunan, bukan `rnd()` tambahan).
- Dormer pada atap pelana dan gambrel, jendela bay di lantai dasar, daun jendela, kotak bunga, talang dan pipa turun, pintu garasi pada rumah berhalaman lebar, pagar kayu / besi / tanaman pagar / batu, palet cat diperluas dari foto contoh.
- Tidak masuk pass bayangan (sesuai 20d); bayangan kontak dari AO 36f dan peta 36d.

### 36l: ornamen kota

- Jenis baru masuk ke sistem perabot dekat yang sama (`FURN_CAND`, 35a), jadi biaya hanya ada di sekitar pemain. Variasi per instance mencakup bentuk (dua sampai tiga varian per jenis), bukan hanya warna.
- Mural: tekstur prosedural di dinding buta gedung bata (tanpa logo atau judul film).

### 36m: mengemudi mobil dari dalam

- Alur sama dengan motor: C di dekat mobil parkir untuk naik, C atau E untuk turun di bawah 10 km/h. Mobil parkir yang dinaiki dikeluarkan dari daftar instance selama dikemudikan.
- Fisika: varian `stepMoto` tanpa condong, model sepeda (dua sumbu roda), di kerangka berputar seperti motor (berat yang terasa 35c ikut). Effort High karena kerangka berputar.
- Kabin: dasbor dengan instrumen kanvas (pola `MOTO_V.dashG`), setir yang berputar menurut belokan, jok, pilar A, plafon; satu material kabin + satu kaca. Hujan di kaca depan memakai cara yang sudah ada di kokpit bila cocok.
- Spion: bawaan berupa permukaan gelap memantul (murah). Spion dirender sungguhan (target 256x96, tiap dua frame, tanpa efek layar) hanya pilihan di Ultra, ditandai berisiko FPS.
- Lalu lintas: mobil AI di belakang pemain berhenti dan antre (`LALIN`), pejalan kaki menunggu di zebra.
- Suara: synth mesin motor dengan nada lebih rendah, ban di aspal basah dari suara hujan yang ada.

## Uji

| Uji | Cara | Lulus bila |
| --- | --- | --- |
| Muat dan program | `tools/ukur_muat.py cooper-station --cek` sesudah tiap langkah | Tanpa error, 0 program baru saat tombol |
| Bahasa | `tools/uji_bahasa.py` | Tidak ada teks baru tanpa entri `I18N.en` |
| Saklar | `?t36=0` dan saklar per langkah | Hasil sama dengan sebelum 36 (perbandingan nilai uniform dan jumlah draw call) |
| Pohon lama | `?pohon=lama` dan sidik jari `tools/uji_pohon_lama.json` | Tetap identik |
| Visual dan FPS | Bhakti di GTX 1060 dan M1: kota siang, malam, hujan, rumah Cooper, gang menara, Hemat | Kota Ultra turun paling banyak sekitar 1 FPS untuk langkah yang nyala bawaan |

## Risiko

| Risiko | Langkah | GPU / perangkat |
| --- | --- | --- |
| Tampilan Hemat berubah (lebih terang, sorot tidak terpotong); bisa terasa beda bagi yang sudah terbiasa | 36a | M1, ponsel |
| LUT membuat warna terlalu "film" bila parameter berlebihan; diatur dari foto bersama Bhakti | 36b | Semua |
| NaN dari `log2` / `pow` di AgX | 36c | M1 |
| Peta cahaya terlalu besar: memori dan waktu muat naik; garis tangga di tepi sel | 36d | M1 (memori bersama), GTX 1060 waktu muat |
| Kanal alfa HDR sudah dipakai oleh objek transparan tertentu; masker gerak harus dicek tidak merusak campuran | 36g | Semua |
| TAA di Tinggi menambah sekitar 0,5 ms | 36h | GTX 1060 |
| Jejak gerak lebih terlihat saat TAA membesarkan dari resolusi rendah | 36i | GTX 1060, M1 |
| Goyang batang membuat bayangan pohon bergerak beda dengan pohonnya (pass bayangan memakai shader yang sama, jadi harus ikut) | 36j | Semua |
| Ornamen menambah segitiga di blok rumah padat | 36k, 36l | M1 |
| Spion sungguhan menambah satu render scene kecil | 36m | GTX 1060, M1 |
| Fisika mobil di kerangka berputar keliru (mobil melayang atau tergelincir aneh pada kecepatan tinggi) | 36m | Semua |

## Yang tidak masuk tahap ini

- Tekstur foto KTX2: butuh `KTX2Loader` dan transcoder (addon three.js), sedangkan aturan proyek melarang addon. Tekstur foto CC0 sebagai JPEG base64 bisa dipertimbangkan per material nanti, dengan catatan memori.
- Animasi pejalan kaki dari mocap: model dan animasi Quaternius (28) tetap; mengganti klip adalah tahap tersendiri.
- Ray tracing dan GI waktu nyata: tidak realistis di GTX 1060 (kota sudah sekitar 48 FPS).
- WebGPU: keputusan tetap WebGL2 (`docs/app/analisa-performa-threejs-webgpu.md`).

## Urutan saran

1. 36a, 36b, 36c: warna dan grading (paling murah, terlihat di semua preset, terutama M1).
2. 36d, 36e, 36f: cahaya baked (dampak realisme terbesar, biaya GPU kecil).
3. 36g: TAA yang ada dibersihkan. 36h dan 36i menunggu hasil ukur.
4. 36j, 36k, 36l: detail pohon, rumah, dan kota.
5. 36m: mengemudi mobil dari dalam (paling banyak kerja; bisa dikerjakan terpisah kapan saja).
