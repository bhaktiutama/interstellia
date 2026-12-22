# Panduan Visual Aset Interstellia (patokan: KS-07S v2)

Per 22 Desember 2026. Berlaku untuk semua aset Blender yang masuk ke Godot. Contoh jadi: `game/blender/ks07s_v2/KS07S_v2.glb`.

## Ringkasan

- Bentuk dulu, detail belakangan: aset harus sudah terbaca dari siluet polos sebelum diberi panel.
- Tiap detail punya fungsi. Bila tidak bisa dijawab "ini untuk apa", detail itu dibuang.
- Warna sedikit, bahan banyak: tiga warna cat, lalu biarkan logam, karet, kain, dan debu yang membedakan.

## 1. Bentuk

| Aturan | Di KS-07S |
| --- | --- |
| Satu permukaan yang mengalir | Badan, pangkal sayap, dan rumah mesin adalah satu loft (12 garis longeron per sisi), bukan balok yang ditempel |
| Bidang tegang, sudut kecil | Bidang hampir datar dengan kembung 0,4 sampai 1,6 persen, sudut dibulatkan 5 sampai 12 cm |
| Satu ciri siluet yang mudah diingat | Sayap terbelah di batang lipat: sirip naik, ujung sayap turun |
| Sambungan antar bagian disengaja | Pertemuan sayap dan badan ditutup batang lipat berengsel, bukan tembus begitu saja |
| Orisinal | Tidak meniru desain web, film, atau pesawat nyata |

## 2. Tiga tingkat detail

| Tingkat | Ukuran | Contoh | Cara membuat |
| --- | --- | --- | --- |
| Besar | di atas 1 m | badan, sayap, rumah mesin | geometri |
| Sedang | 5 cm sampai 1 m | kipas, kaki, nosel, kisi radiator, pintu ruang kaki | geometri dengan bevel 3 sampai 14 mm |
| Kecil | di bawah 5 cm | alur panel 8 sampai 10 mm, baut 12 sampai 15 mm, tulisan | normal map dan stiker |

Sisakan area tenang: sekitar dua pertiga permukaan badan hanya cat. Detail dikumpulkan di tempat yang memang dibuka, bergerak, panas, atau dipijak.

## 3. Warna (sRGB 0 sampai 255)

| Nama | Nilai | Kekasaran | Dipakai untuk |
| --- | --- | --- | --- |
| Putih tulang | 187, 185, 176 | 0,42 | kulit atas, bagian utama |
| Abu panel | 144, 145, 144 | 0,42 | panel pengganti, palka tertentu (sekitar 1 dari 8 panel) |
| Arang | 38, 40, 43 | 0,55 sampai 0,60 | tepi depan, perut, rangka kanopi, daerah panas |
| Jingga Interstellia | 204, 85, 18 | 0,42 | aksen, paling banyak 5 persen permukaan: ujung sirip, pita mesin, pegangan |
| Titanium | 168, 167, 163 | 0,36, logam | bagian mekanis |
| Krom hidrolik | 219, 219, 219 | 0,11, logam | hanya batang yang bergeser |

Jingga berarti "pegang, awas, atau tanda pengenal". Jangan dipakai sebagai hiasan.

## 4. Keausan: di mana dan kenapa

| Lapisan | Letak | Alasan |
| --- | --- | --- |
| Cat terkelupas ke primer abu lalu logam | tepi cembung, sisi yang menghadap depan | tergesek dan terkena butiran |
| Komposit gelap | tepinya hanya memudar abu | tidak ada logam di bawahnya |
| Lelehan kotoran | dari alur dan baut ke arah belakang | mengikuti aliran udara |
| Jelaga | belakang mesin, sekitar pendorong RCS, bibir kipas | bekas semburan |
| Warna temper (kuning, ungu, biru) | nosel, dari pangkal ke ujung | logam yang pernah sangat panas |
| Debu | permukaan yang menghadap ke atas, telapak kaki | mengendap atau terciprat |
| Jejak pijakan | daerah naik ke kokpit | dilewati pilot |

Hindari goresan merata di seluruh permukaan: itu tanda tekstur otomatis.

## 5. Tulisan dan tanda

- Huruf: Liberation Sans Bold dan DejaVu Sans Mono Bold (keduanya boleh dipakai untuk game komersial, periksa ulang lisensi sebelum rilis).
- Angka besar memakai celah stensil. Peringatan ditulis dua bahasa: Inggris lebih besar, Indonesia di bawahnya.
- Dibuat sebagai stiker (petak terpisah dengan satu atlas 2048 x 1024) supaya tajam dari dekat dan terbaca benar di kedua sisi.

## 6. Anggaran untuk GTX 1060 6 GB

Jumlah segitiga dibaca dari berkas `.glb` jadi, memori tekstur diukur di Godot 4.8. Jarak LOD adalah usulan. Kecepatan (FPS) belum diukur di GTX 1060.

| Hal | KS-07S v2 | Patokan aset lain |
| --- | --- | --- |
| LOD0 (dekat, sampai sekitar 25 m) | 71.860 segitiga, 18 panggilan gambar | wahana utama 60 sampai 80 ribu; perabot 2 sampai 8 ribu |
| LOD1 (25 sampai 70 m) | 27.519 | sekitar 35 persen LOD0 |
| LOD2 (70 sampai 200 m) | 6.999 | sekitar 10 persen |
| LOD3 (di atas 200 m) | 2.107 | sekitar 3 persen |
| Tekstur | badan 4096, mekanik 4096, kokpit 2048, stiker 2048 x 1024, layar 2048 x 512 | satu set 2048 untuk aset sedang, 1024 untuk perabot |
| Memori tekstur | 103 MB dengan VRAM Compressed, 464 MB bila dibiarkan Lossless | sekitar 11 MB per set 2048 |
| Kepadatan teksel | badan rata-rata 255 px/m, mekanik 488 px/m, kokpit 405 px/m | 250 px/m ke atas untuk yang bisa didekati |

LOD0 lebih besar dari usulan awal di `rencana-steam.md` (40 ribu). Alasannya: hanya ada satu pesawat ini di layar pada jarak dekat, 11 ribu di antaranya kokpit yang dilihat dari dalam, dan 72 ribu itu sekitar 3 persen dari anggaran 2 sampai 3 juta segitiga per frame.

Kepadatan badan masih di bawah standar game AAA saat ini untuk benda yang dilihat dari jarak 1 m. Tulisan ditutup dengan stiker tajam; untuk catnya, langkah berikutnya adalah tekstur detail berulang (serat cat, goresan mikro) di bahan Godot.

## 7. Aturan teknis

| Hal | Aturan |
| --- | --- |
| Satuan dan sumbu | meter, hidung +X, atas +Z di Blender, tanah di Z = 0 |
| Nama | `SM_` mesh, `M_` bahan, `T_` tekstur, akhiran `-convcolonly` untuk tabrakan (dikenali impor Godot) |
| Tekstur | BaseColor (sRGB), Normal (OpenGL, Y+), ORM (R = AO, G = kekasaran, B = logam) |
| Bagian bergerak | objek terpisah dengan titik asal di porosnya: kanopi, dua rotor, tiga kaki, tangga |
| Kiri dan kanan | bagian kembar berbagi UV; badan utama tidak, supaya kotorannya tidak kembar |
| Lampu dan layar | bahan sendiri, supaya bisa dinyalakan atau diganti dari Godot |
| Normal dan tepi | bevel nyata, bayangan halus dengan weighted normal |

### Impor ke Godot

1. Salin `.glb` ke proyek. Godot mengeluarkan teksturnya sebagai berkas terpisah.
2. Pilih semua tekstur itu, tab Import, ubah **Compress Mode** ke **VRAM Compressed**, aktifkan **Mipmaps**, lalu **Reimport**. Tekstur `_Normal` juga: **Normal Map** = **Enable**.
3. Simpul `SM_KS07S_LOD1` sampai `LOD3` terlihat bersamaan dengan LOD0 sejak awal. Atur **Visibility Range** tiap simpul menurut jarak di tabel anggaran, atau sembunyikan.
4. Tabrakan sudah menjadi `StaticBody3D`. Untuk pesawat yang terbang, pindahkan bentuknya ke `RigidBody3D` atau `CharacterBody3D`.

## 8. Daftar periksa sebelum aset dianggap jadi

1. Siluet polos terbaca dari depan, samping, dan atas.
2. Berkas `.glb` diimpor kembali lalu dirender, bukan dirender dari berkas kerja.
3. Ada render jauh, sedang, dan dekat (jarak sekitar 2 m).
4. Tiap LOD diperiksa pada jarak pakainya.
5. Tidak ada tulisan terbalik, celah tembus, atau muka hilang.

## 9. Membuat ulang KS-07S

```
python -m pip install bpy==5.3.1 numpy scipy Pillow
python -I game/blender/scripts/ks07s_v2/buat.py --keluar game/blender/ks07s_v2 --kerja /tmp/ks07s
python -I game/blender/scripts/ks07s_v2/render.py game/blender/ks07s_v2/KS07S_v2.glb /tmp dk,bk,kanopi 1280 32
```

| Skrip | Isi |
| --- | --- |
| `badan.py` | garis longeron: bentuk badan, sayap, sirip |
| `mekanik.py`, `kokpit.py` | kaki, kipas, nosel, saluran masuk, interior |
| `bidang.py` | gambar panel, baut, palka, dan blok warna dalam meter |
| `lukis.py` | cat, keausan, kotoran, panas, normal |
| `gambar.py` | tulisan, lambang, isi layar |
| `akhir.py` | bahan, stiker, LOD, tabrakan, ekspor |
