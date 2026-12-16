# Tahap 42: perbaikan setelah merge 38-41 (Copper Corn Station)

Masukan pemilik 16 Desember 2026 setelah merge tahap 38 sampai 41, ditambah sisa pekerjaan yang belum selesai di tahap sebelumnya.
Cabang kerja: `claude/project-thread-0i6c84`. Tahap 34e (relief fasad gedung) ditahan. FPS diukur oleh pemilik (GTX 1060 dan M1).

## Ringkasan

| Langkah | Isi | Hasil |
| --- | --- | --- |
| 42a | Mobil pendek: kepala pemain menembus atap | Mata paling tinggi `ct - 0,245` (17 cm di bawah muka bawah plafon). Sedan, taksi, hatchback turun sekitar 7 cm; SUV, van, pickup tetap |
| 42b | FOV mobil terlalu lebar, kaca depan tampak sempit | FOV dasar di kabin `max(45, 0,78 x CONFIG.fov)` (70 -> 55 derajat) |
| 42c | Uji bahasa | `tools/uji_bahasa.py` 0 GAGAL: entri English "Gamepad" dan catatan wahana spaceport; penguji melewati `[data-notr]` (kode wahana dan nama planet sengaja tidak diterjemahkan, sama dengan penerjemah halaman) |
| 42d | Video YouTube di TV tertutup orang / benda di depannya | Kanvas `alpha: true`; pass akhir (FXAA, TAA, salin) membuat lubang alfa 0 hanya di piksel yang kedalamannya tepat di bidang layar TV (`TVP`, `tvHole`); iframe di belakang kanvas, ditempatkan setelah kamera (`HOME38.yt.place()`) |
| 42e | Air mancur (rencana 21a-2, 21a-3) | `FOUNT.column`: 9 pita kolom air utuh mengikuti lintasan (geser Coriolis), garis aliran bergerak; riak: dasar kolam 0,4 m tembus (ubin), pembiasan, kaustik, riak angin, cincin hujan, Fresnel |
| 42f | Spion mobil asli | `CAR36.mir`: kamera belakang 0,3 m di belakang mata ke target 640 x 224 HalfFloat tiap 4 frame (sekitar 15 kali per detik), jarak pandang 900 m; muka cermin di spion dalam dan dua spion samping (dari geometri bodi). Hanya Ultra / Tinggi / Sedang dan di kabin (bukan kamera V) |
| 42g | Hujan di kaca depan mobil | `C.rainMat`: bidang di dalam kaca depan (antara pilar A), dua lapis tetes acak (kecil diam, besar merambat naik dan memanjang saat melaju), tepi gelap, kilau; hanya saat hujan lokal dan tidak berteduh |
| 42h | Mural dan spanduk jalan (sisa 36l) | Atlas kanvas 2048 x 1024 (3 mural, 6 spanduk). Mural selebar dinding (di atas lantai dasar, gambar dipotong sesuai rasio) di dinding samping gedung gudang / bata / batu (bukan muka depan berderet toko) yang menghadap jalan; 473 spanduk dua muka di tiang lampu pusat dan menengah, satu desain per ruas. `?mural=0` = mati |
| 42i | Mural tidak menutup jendela (permintaan setelah 42h) | Di kota semua muka gedung berjendela (gudang gaya 4 hanya di zona utilitas), jadi mural kini hanya di gedung bata gaya 12 dan dilukis di sela jendela: lubang jendela dihitung dengan rumus `BUILD_FS` gaya 12 (bay dari p1, lebar jendela dari p2, lantai 3,2 m di atas groundH 4,2, ambang bawah dan lis atas) plus tepi 8 cm. Kaca, ambang, dan lis gedung tidak diubah. 35 mural (dulu 37) |

## Catatan teknis

| Hal | Isi |
| --- | --- |
| Program shader | Semua bahan baru dikompilasi saat muat (bidang hujan ikut `CAR36.group` yang terlihat saat `warmShaders`); spion memakai program layar TV (`motoEmit` + map); mural / spanduk memakai program MeshBasic + map yang sudah ada. Uji: 183 program saat muat, tetap 183 saat naik mobil, hujan, spion |
| Penyebab spion putih (42f) | Kamera spion `matrixAutoUpdate = false` tanpa `matrixWorldNeedsUpdate = true`: `matrixWorld` tetap identitas (kamera di sumbu silinder) |
| Topeng TAA hujan | Dengan `TAAM`, bidang hujan memakai blend khusus: alfa tujuan x (1 - alfa tetes), jadi tetes dianggap bergerak bersama kamera (tidak berbayang) |
| Keamanan M1 | Shader baru tanpa `normalize` vektor nol, tanpa `pow` bilangan negatif, tanpa `sqrt` / `asin` di luar rentang |

## Perubahan yang tidak diminta (dilaporkan)

| Perubahan | Alasan |
| --- | --- |
| Lebar FOV saat ngebut di kabin mobil +4 derajat (dulu +9) | Agar FOV 55 derajat tidak melebar lagi saat cepat |
| Kanvas `alpha: true` (`setClearAlpha(1)`) | Syarat lubang video TV; pass akhir tetap menulis alfa 1. Dampak FPS mohon dicek |
| Video TV tidak lagi disembunyikan seluruhnya saat terhalang dinding | Kini tertutup per piksel; dinding hanya mengecilkan suara |
| Video TV ditempatkan setelah kamera diperbarui | Iframe tidak tertinggal satu frame dari layar TV |
| `uji_bahasa.py` melewati `[data-notr]` | Kode wahana dan nama planet memang tidak diterjemahkan |
| Spion 15 kali per detik, hanya Ultra / Tinggi / Sedang | Batas biaya render tambahan; Rendah / Hemat tetap kotak gelap |
| 42i: mural hanya di gedung bata (gaya 12), 35 mural (dulu 37) | Gaya 13 jendelanya terlalu rapat untuk dilukis di sela; gudang gaya 4 tidak ada di kota |
| 42i: gambar mural di sebagian dinding berganti (planet / ladang / geometris) | Urutan pilihan gambar ikut nomor mural, yang bergeser karena 2 mural hilang |
