# Rencana Interstellia untuk Steam: Blender + Godot 4

Status: berjalan (22 Des 2026). Jalur dipilih pemilik proyek: game sungguhan di game engine dengan target kualitas setinggi mungkin, semua aset dibuat di Blender. Mesin: Godot 4 (PC uji memakai GTX 1060). Dokumen ini bukan nasihat hukum.

## Ringkasan

- Interstellia dibangun ulang sebagai game di **Godot 4** (renderer Forward+). Semua model dibuat di **Blender** lewat skrip Python, diekspor sebagai `.glb`.
- Gameplay (disetujui): bertani dan membangun di stasiun, ekspedisi ke planet air dan lubang hitam, dilatasi waktu sebagai taruhan. Rincian di `docs/app/desain-gameplay.md`.
- Tahap pertama: vertical slice "menanam sampai panen" di satu petak stasiun. Versi web tetap seperti sekarang dan tidak diubah.

## Keputusan yang sudah diambil

| Tanggal | Keputusan | Oleh |
| --- | --- | --- |
| 22 Des 2026 | Bukan wrapper desktop: jalur Electron / Tauri ditolak, game dibangun sungguhan di game engine | Bhakti |
| 22 Des 2026 | Semua aset dibuat di Blender, lalu dipakai di game engine | Bhakti |
| 22 Des 2026 | Nama aplikasi tetap **Interstellia** | Bhakti |
| 22 Des 2026 | Godot 4 sebagai mesin, karena PC uji memakai GTX 1060 | Bhakti (setelah membandingkan dengan Unreal) |
| 22 Des 2026 | Arah gameplay: bertani + membangun + ekspedisi + dilatasi waktu | Bhakti |
| 22 Des 2026 | Aset tidak meniru bentuk versi web; versi web hanya acuan identitas dan fungsi | Bhakti |

Aturan proyek yang tetap berlaku (`CLAUDE.md`): tanpa judul film, logo, huruf judul, musik, cuplikan, atau desain kendaraan film.

## 1. Kenapa Godot 4, bukan Unreal Engine 5

| Hal | Godot 4 | Unreal Engine 5 |
| --- | --- | --- |
| Kebutuhan PC | Editor: GPU dengan Vulkan 1.0 minimum, GPU dedicated dengan Vulkan 1.2 disarankan, RAM 4 GB minimum / 8 GB disarankan | Epic menyarankan RAM 32 GB dan VRAM 8 GB; Lumen butuh kelas GTX 1070 ke atas |
| GTX 1060 | Memenuhi rekomendasi Forward+ (GPU dedicated, Vulkan) | Di bawah batas Lumen; editor berat |
| Biaya | Gratis, lisensi MIT, tanpa royalti | Gratis sampai 1 juta USD, lalu royalti 5% |
| Kerja bersama Claude | Adegan dan skrip berupa teks (`.tscn`, `.gd`), mudah dibuat dan diperiksa lewat skrip | File biner `.uasset`, banyak kerja harus lewat editor |
| Kekurangan | Fitur grafis kelas atas (setara Lumen / Nanite) tidak ada; kualitas visual bergantung pada aset dan shader | Visual paling tinggi bila punya GPU baru |

Unreal tetap alternatif bila nanti ada PC dengan GPU RTX. Aset Blender (`.glb` dan `.fbx`) bisa dipakai di keduanya.

Sumber: [Godot: system requirements](https://docs.godotengine.org/en/4.8/about/system_requirements.html), [Godot: overview of renderers](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html), [Unreal: hardware specifications](https://dev.epicgames.com/documentation/unreal-engine/hardware-and-software-specifications-for-unreal-engine), [Unreal: Lumen technical details](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine), [Unreal license](https://www.unrealengine.com/license).

## 2. Alur aset: Blender ke Godot

| Langkah | Isi |
| --- | --- |
| 1. Skrip Blender | Tiap aset dibuat oleh skrip Python di `game/blender/scripts/` (bisa dibuat ulang dan diubah). Jalan tanpa layar: `blender -b -P skrip.py -- --out folder` |
| 2. Bentuk detail tinggi | Bentuk besar menyatu, panel, sambungan, ventilasi untuk di-bake ke normal map |
| 3. Mesh game (LOD0-LOD2) | Mesh rendah poli dengan bevel dan weighted normal, UV rapi |
| 4. Bake tekstur PBR | Base color, roughness, metallic, normal, AO; keausan, debu, bekas panas |
| 5. Ekspor | `.glb` untuk Godot, `.fbx` cadangan untuk mesin lain; satuan meter |
| 6. Impor Godot | `.glb` di `game/godot/assets/`; Godot mengimpor otomatis saat proyek dibuka |
| 7. Cek | Render pratinjau Blender + buka di Godot, cek ukuran, material, jumlah segitiga |

Konvensi: satuan meter, titik asal di tanah, nama `SM_` (mesh) dan `M_` (material), objek bergerak dipisah (kaki pendarat, pintu, kipas).

## 3. Anggaran untuk GTX 1060 (usulan awal, diukur di PC uji)

Target: 1080p 60 fps di preset Sedang. Angka ini titik awal, bukan hasil ukur.

| Hal | Anggaran |
| --- | --- |
| Segitiga terlihat per frame | 2 sampai 3 juta |
| Draw call | di bawah 1.500 (tanaman dan perabot lewat MultiMesh) |
| Wahana utama (KS-07S) | LOD0 sekitar 40 ribu, LOD1 15 ribu, LOD2 5 ribu segitiga |
| Tanaman per batang | 250 sampai 1.000 segitiga, LOD dan MultiMesh |
| Tekstur | 2048 piksel untuk aset utama (4096 hanya untuk wahana yang dilihat dari dekat), 1024 untuk perabot, terkompresi VRAM |
| VRAM | GTX 1060 versi 6 GB (dikonfirmasi pemilik): anggaran tekstur sekitar 3 GB, sisanya untuk buffer layar, bayangan, dan mesh |
| Cahaya | Satu cahaya utama (garis matahari stasiun) dengan 2 cascade bayangan, sedikit lampu titik berbayangan |
| GI | SDFGI mati di preset Sedang (berat); LightmapGI untuk interior statis, ReflectionProbe, SSAO setengah resolusi |

Catatan renderer: Forward+ punya SDFGI, VoxelGI, kabut volumetrik, SSR, SSAO, SSIL; renderer Compatibility tidak punya fitur itu (sumber: overview of renderers).

## 4. Apa yang dibawa dari versi web

| Dari web | Ke Godot |
| --- | --- |
| Rumus fisika (gravitasi putaran 1 g, Coriolis, orbit, gerhana, dilatasi waktu Millar 61.362x) | Ditulis ulang di GDScript, angka sama |
| Shader GLSL (lensa lubang hitam, ombak FFT, cahaya stasiun) | Diterjemahkan ke bahasa shader Godot (mirip GLSL) atau compute shader |
| Tata kota, distrik, ladang (konstanta di kode) | Data awal generator stasiun |
| Kamus `I18N.en` | Terjemahan Godot (CSV), Indonesia dan English |
| Musik tema karya Bhakti, model motor CC BY 4.0 | Tetap dipakai, kredit tetap |
| Bentuk aset (blokout) | Hanya acuan identitas; semua aset didesain ulang |

## 5. Tahapan

| Tahap | Isi | Effort |
| --- | --- | --- |
| VS1 | Vertical slice: berjalan, menanam, menyiram, memanen jagung di 3 petak, terminal upgrade, ekspedisi (lompatan waktu) dengan 3 tujuan, simpan / muat | Medium |
| VS2 | Lantai silinder melengkung dengan gravitasi putaran dan Coriolis untuk pemain | High |
| VS3 | Mode bangun: menaruh petak, pipa irigasi, gudang | Medium |
| VS4 | KS-07S: naik, terbang keluar stasiun, mendarat di Millar (ekspedisi pendek pertama) | High |
| A1 | Aset AAA bertahap: stasiun, rumah, ladang, kendaraan, astronot | Medium sampai High per aset |
| A2 | Gargantua (lensa gravitasi) dan misi lubang hitam | High |
| S1 | GodotSteam: achievement, Steam Cloud, overlay, Steam Input | Medium |
| S2 | Ekspor Windows dan Linux (Steam Deck), unggah lewat SteamPipe | Medium |
| S3 | Halaman toko, trailer, screenshot | Medium (sebagian besar pekerjaan pemilik) |

Kejujuran soal target: game AAA biasanya dikerjakan tim besar selama bertahun-tahun. Satu orang dibantu Claude bisa mencapai kualitas tinggi di area yang dipilih (satu wahana, satu distrik, satu misi), bukan di seluruh dunia sekaligus. Karena itu urutannya: satu loop kecil yang terasa matang dulu, lalu melebar.

Integrasi Steam di Godot: [GodotSteam GDExtension](https://godotengine.org/asset-library/asset/2445).

## 6. Yang perlu ada di komputermu

| Perangkat lunak | Kegunaan |
| --- | --- |
| Godot 4 versi stabil terbaru, edisi standar (bukan .NET), dari godotengine.org | Membuka `game/godot/project.godot` |
| Driver NVIDIA terbaru | Vulkan untuk renderer Forward+ |
| Blender 5.x (opsional) | Membuka atau mengubah `.blend`; skrip bisa dijalankan ulang |
| Git | Ambil branch `claude/rencana-steam` |

## 7. Syarat rilis di Steam (dicek di dokumentasi resmi Valve, 22 Des 2026)

| Syarat | Rincian | Sumber |
| --- | --- | --- |
| Akun Steamworks | Tanda tangan NDA dan Steam Distribution Agreement secara digital | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| Identitas | Nama legal, nama dan bentuk perusahaan, verifikasi identitas | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| Bank | Nama pemilik rekening harus sama dengan nama saat onboarding | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| Pajak | Wawancara pajak (mirip W-8BEN untuk non-AS), verifikasi 2 sampai 7 hari kerja | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| Biaya | Steam Direct 100 USD per aplikasi, tidak bisa dikembalikan, kembali lewat pembayaran setelah pendapatan kotor disesuaikan minimal 1.000 USD | [App fee](https://partner.steamgames.com/doc/gettingstarted/appfee) |
| Masa tunggu | 30 hari antara bayar biaya dan rilis | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| Halaman "Coming Soon" | Tampil publik minimal 2 minggu sebelum rilis | [Releasing](https://partner.steamgames.com/doc/store/releasing) |
| Review halaman toko | Biasanya 3 sampai 5 hari kerja; kirim minimal 7 hari sebelum ingin tayang | [Releasing](https://partner.steamgames.com/doc/store/releasing) |
| Review build | Diinstal di mesin bersih, tidak boleh crash, bisa keluar dari menu di dalam game, syarat sistem minimum wajib ada | [Review process](https://partner.steamgames.com/doc/store/review_process) |
| Survei konten | Termasuk pengungkapan konten yang dibuat dengan bantuan AI selama pengembangan | [Content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey) |

Akun, pembayaran, tanda tangan perjanjian, wawancara pajak, dan isi survei konten adalah langkah pemilik proyek sendiri.

## Riwayat

- 22 Des 2026: versi pertama dokumen ini mengusulkan wrapper Electron; ditolak pemilik proyek, diganti jalur Blender + game engine.
