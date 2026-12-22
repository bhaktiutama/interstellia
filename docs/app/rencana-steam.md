# Rencana Rilis Interstellia di Steam

Status: usulan, menunggu keputusan pemilik proyek (jalur teknis dan soal nama). Belum ada kode yang diubah. Dokumen ini bukan nasihat hukum.

## Ringkasan

- Rekomendasi: bungkus versi web yang sekarang menjadi aplikasi desktop dengan **Electron** + **steamworks.js**. Semua kode, shader, dan aset tetap dipakai; Unreal atau Godot berarti menulis ulang ketiga experience dari nol.
- Blender bukan mesin game (Blender Game Engine sudah dihapus sejak Blender 2.80). Perannya di sini hanya alat aset: model, tekstur, render gambar toko dan trailer.
- Penghambat terbesar bukan teknis, tetapi hak: konsep, nama, dan nama aplikasi masih jelas merujuk ke film Interstellar. Untuk rilis di Steam (gratis maupun berbayar) perlu keputusan soal rebrand dulu sebelum membayar biaya Steam.

## 1. Kondisi repo sekarang (dibaca 22 Des 2026, commit 6d07fc1)

| Hal | Temuan | Dampak untuk Steam |
| --- | --- | --- |
| Struktur | Menu `index.html` + 3 halaman: `experiences/cooper-station`, `gargantua`, `millar`. Pindah experience = muat halaman baru | Cocok untuk wrapper: tiap halaman tetap terpisah |
| Mesin | three.js 0.186.1 lewat importmap dari `cdn.jsdelivr.net` (Copper, Millar); Gargantua WebGL2 murni. Tidak ada WebGPU | three.js harus disalin ke dalam paket, karena game Steam harus jalan tanpa internet |
| Build | Tidak ada build step, tidak ada npm | Wrapper menambah `package.json` baru di folder terpisah, kode experience tidak disentuh |
| Aset | Base64 dalam `<script>` agar jalan dari `file://`. Ukuran runtime (experiences + shared + menu) sekitar 46 MB; terbesar `jupiter-14k.data.js` 14 MB dan dua lagu tema 6,1 MB + 6,6 MB | Muat langsung dari disk, tidak masalah |
| Input | Keyboard + mouse, gamepad bersama (`shared/gamepad.js`, pemetaan standar Xbox / PlayStation) | Dasar yang baik untuk Steam Input dan Steam Deck |
| Simpanan | `localStorage` (bahasa `lazarus.lang`, preset grafis, link TV) | Tetap jalan di Electron; bisa ikut Steam Cloud |
| VR | `shared/vr.js` (WebXR) | Dukungan WebXR di Electron belum pasti, perlu dicoba; bisa ditunda dari versi Steam pertama |
| TV YouTube di rumah pemain | Dari `file://` memakai pembungkus di `interstellia.netlify.app/shared/yt.html` | Di Electron perlu origin sendiri (protokol `app://`) agar tidak bergantung pada situs Netlify; butuh internet |
| Musik | Dua lagu tema karya Bhakti sendiri (`shared/musik/KREDIT.md`) | Aman |
| Motor | Model "moto guzzi v-twin" CC BY 4.0 | Boleh dijual, wajib atribusi (sudah ada) |
| Pembuatan | README: dibuat bersama Claude Code | Steam meminta pengungkapan konten buatan AI di survei konten |

## 2. Perbandingan jalur

| Jalur | Apa yang dikerjakan | Kode lama dipakai | Effort (label proyek) | Kelebihan | Kekurangan |
| --- | --- | --- | --- | --- | --- |
| **A. Electron + steamworks.js (rekomendasi)** | Bungkus halaman HTML dalam Chromium bawaan, tambah Steam overlay, achievement, cloud | Hampir 100% | Medium per tahap, beberapa tahap | Perilaku WebGL2 sama dengan Chrome yang sudah dipakai uji di GTX 1060 dan M1; build Windows, Linux (Steam Deck), macOS | Ukuran unduhan bertambah karena Chromium ikut; performa sedikit di bawah mesin native |
| B. Tauri | Bungkus dengan webview bawaan OS (WebView2 di Windows, WebKitGTK di Linux, WKWebView di macOS) | Hampir 100% | Medium, tetapi uji ulang lebih banyak | Paket jauh lebih kecil | Tiap OS memakai mesin browser berbeda; shader dan performa yang sudah disetel untuk Chrome bisa berubah, terutama WebKitGTK di Linux / Steam Deck |
| C. NW.js + greenworks | Mirip Electron | Hampir 100% | Medium | Pernah dipakai game HTML lama | Komunitas dan pembaruan lebih sepi dibanding Electron + steamworks.js |
| D. Godot | Tulis ulang 3 experience: GDScript, shader GLSL ke bahasa shader Godot, fisika kerangka berputar, UI, i18n | Hanya rumus fisika dan desain | High, sangat besar | Mesin game native, gratis (MIT), ekspor desktop mudah | Copper saja satu file sekitar 2 MB kode; seluruh 40+ tahap harus dibangun ulang dan diuji ulang |
| E. Unreal Engine | Tulis ulang di C++ / Blueprint, material HLSL | Hanya rumus fisika dan desain | High, paling besar | Grafis paling tinggi | Belajar mesin baru, editor berat untuk GTX 1060, royalti 5% setelah 1 juta USD pendapatan kotor seumur produk |
| Blender | Bukan mesin game | Tidak berlaku | Tidak berlaku | Bagus untuk model (kendaraan, gedung), tekstur, render gambar toko dan trailer | Tidak bisa menjalankan game |

Catatan: label effort mengikuti tabel di `CLAUDE.md` (Low / Medium / High). Tidak ada perkiraan jumlah minggu, karena belum diukur.

Alasan rekomendasi A: game ini sudah selesai dan teruji di Chrome. Electron membawa Chromium sendiri, jadi apa yang terlihat di Chrome hari ini adalah apa yang dilihat pemain Steam. Jalur D dan E membuang pekerjaan yang sudah jadi tanpa menambah fitur yang dibutuhkan Steam.

## 3. Tahapan jalur A (bila dipilih)

| Tahap | Isi | Berkas baru / disentuh | Effort |
| --- | --- | --- | --- |
| S1 | Salin three.js 0.186.1 ke `vendor/`, importmap memilih salinan lokal saat jalan di desktop (situs web tetap memakai CDN) | `vendor/three/`, importmap di 2 halaman | Low |
| S2 | Kerangka Electron di folder `desktop/`: jendela layar penuh, protokol `app://` untuk menyajikan repo, menu keluar dari dalam game (syarat review Valve) | `desktop/package.json`, `desktop/main.js` | Medium |
| S3 | Bukti konsep jalan di PC GTX 1060 dan M1, cek FPS dibanding Chrome (diuji pemilik) | - | Low |
| S4 | steamworks.js: inisialisasi App ID, Steam overlay, achievement (misalnya dari daftar paspor dan misi) | `desktop/main.js`, jembatan kecil ke halaman | Medium |
| S5 | Steam Cloud untuk simpanan `localStorage` (Auto-Cloud pada folder data aplikasi) | konfigurasi Steamworks | Low |
| S6 | Steam Input / Steam Deck: konfigurasi gamepad bawaan, uji build Linux | konfigurasi, mungkin penyesuaian kecil `shared/gamepad.js` | Medium |
| S7 | Paket Windows (dan Linux, macOS bila mau) dengan electron-builder, unggah lewat SteamPipe ke depot | `desktop/` | Medium |
| S8 | VR lewat WebXR di Electron: coba, atau tunda dari versi pertama | `shared/vr.js` bila perlu | High (belum pasti bisa) |
| S9 | Gambar toko (capsule), screenshot dari mode foto, trailer, deskripsi, syarat sistem minimum | aset toko | Medium (sebagian besar pekerjaan pemilik) |

Kode experience yang sudah ada tidak diubah kecuali di S1 (importmap) dan bila S6 / S8 memang perlu; tiap perubahan itu akan disebut dulu.

## 4. Syarat rilis di Steam (dicek di dokumentasi resmi Valve, 22 Des 2026)

| Syarat | Rincian | Sumber |
| --- | --- | --- |
| Akun Steamworks | Tanda tangan NDA dan Steam Distribution Agreement secara digital | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| Identitas | Nama legal (bukan nama panggilan), nama dan bentuk perusahaan, verifikasi identitas | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| Bank | Nomor rekening, kode bank, alamat bank; nama pemilik rekening harus sama dengan nama saat onboarding | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| Pajak | Wawancara pajak (mirip formulir W-8BEN untuk non-AS), diverifikasi pihak ketiga 2 sampai 7 hari kerja | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| Biaya | Steam Direct 100 USD per aplikasi, tidak bisa dikembalikan, dikembalikan lewat pembayaran setelah pendapatan kotor disesuaikan minimal 1.000 USD | [App fee](https://partner.steamgames.com/doc/gettingstarted/appfee) |
| Masa tunggu | 30 hari antara bayar biaya dan rilis | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| Halaman "Coming Soon" | Harus tampil publik minimal 2 minggu sebelum rilis | [Releasing](https://partner.steamgames.com/doc/store/releasing) |
| Review halaman toko | Biasanya 3 sampai 5 hari kerja; kirim minimal 7 hari sebelum ingin tayang | [Releasing](https://partner.steamgames.com/doc/store/releasing) |
| Review build | Diinstal lewat klien Steam di mesin bersih, tidak boleh crash, harus bisa keluar dari menu di dalam game, syarat sistem minimum per platform wajib ada | [Review process](https://partner.steamgames.com/doc/store/review_process) |
| Rilis | Tidak otomatis; tombol Release App ditekan sendiri | [Releasing](https://partner.steamgames.com/doc/store/releasing) |
| Survei konten | Termasuk pengungkapan konten buatan AI selama pengembangan (seni, kode, suara) | [Content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey) |
| Konten | Perjanjian distribusi meminta game tidak berisi konten ilegal atau melanggar hak | [Content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey) |

Akun, pembayaran, tanda tangan perjanjian, wawancara pajak, dan pernyataan di survei konten adalah langkah pemilik proyek sendiri.

Rujukan teknis: [steamworks.js](https://www.npmjs.com/package/steamworks.js) (Electron: `electronEnableSteamOverlay()` untuk overlay). [Lisensi Unreal](https://www.unrealengine.com/license) (royalti 5% setelah 1 juta USD).

## 5. Soal hak (Interstellar, Warner Bros. / Paramount)

Yang sudah aman menurut `docs/app/penamaan.md`: tanpa logo, huruf judul, musik, cuplikan, dan desain kendaraan film; shuttle Kestrel KS-07 dan GX-01 orisinal; ada penafian "proyek penggemar".

Yang masih merujuk ke film:

| Hal | Status sekarang | Risiko di toko komersial |
| --- | --- | --- |
| Nama aplikasi "Interstellia" | Beda beberapa huruf dari judul film (dicatat sendiri di `penamaan.md`) | Paling tinggi: nama ada di judul toko, URL, dan pencarian |
| Copper Corn Station, Millar's World, Rumah Cooper | Plesetan dari Cooper Station, Miller's Planet, Cooper | Tinggi |
| Gargantua | Nama dari Rabelais (domain publik), tetapi bersama yang lain jelas merujuk ke film | Sedang |
| Gerbang tesseract, "1 jam = 7 tahun", ombak raksasa | Gabungan adegan khas film | Sedang |
| Fisika (silinder O'Neill, lubang hitam Kerr, planet air pasang surut) | Sains umum | Rendah |

Gratis tidak menghapus risiko: merek dagang dan hak cipta berlaku juga untuk rilis gratis. Bila pemegang hak mengajukan keberatan, Valve bisa menurunkan game, dan biaya 100 USD tidak kembali.

Pilihan (keputusan pemilik):

1. **Rebrand penuh untuk versi Steam**: nama aplikasi baru, nama experience baru (contoh arah: "Stasiun Silinder Saturnus", lubang hitam dengan nama sendiri, planet air dengan nama sendiri), hapus Rumah Cooper, ubah gerbang tesseract menjadi fiksi orisinal. Situs web penggemar bisa tetap seperti sekarang. Fisika dan semua fitur tetap.
2. **Tetap nama penggemar, rilis gratis di Steam**: paling sedikit kerja, risiko diturunkan tetap ada.
3. **Minta lisensi resmi** ke pemegang hak: tidak realistis untuk proyek perorangan, tapi satu-satunya cara memakai nama film.
4. **Tidak ke Steam**: tetap web, atau itch.io sebagai versi desktop gratis.

Saran sebelum membayar biaya Steam: tanya konsultan HKI bila memilih pilihan 2.

## 6. Keputusan yang dibutuhkan

| Keputusan | Pilihan |
| --- | --- |
| Jalur teknis | A Electron (rekomendasi), B Tauri, D Godot, E Unreal |
| Nama dan desain | 1 rebrand penuh, 2 tetap nama penggemar, 3 lisensi, 4 tidak ke Steam |
| Platform | Windows saja, atau Windows + Linux (Steam Deck), + macOS |
| Harga | Gratis atau berbayar |
| VR | Ikut versi pertama, atau ditunda |
