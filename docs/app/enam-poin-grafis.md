# Enam poin grafis di versi Godot

Permintaan Bhakti 27 Desember 2026: nilai enam poin, buat yang belum ada, usahakan tanpa menurunkan FPS. Mutu yang dipakai GTX 1060 secara otomatis adalah Sedang.

| Poin | Sebelumnya | Sekarang | Mutu yang memakainya |
|---|---|---|---|
| Geometri detail | Gedung, rumah, mobil, dan pohon rinci; 17 jenis perabot jalan masih balok dari peta web | Semua perabot jalan dari Blender (`game/blender/scripts/kota/perabot_tepi.py`), tingkat rinci hanya dekat pemain | semua |
| Tekstur PBR | Ada di jalan, trotoar, gedung, tanah, pohon; benda polos dari peta web hanya berwarna, trotoar tidak ikut basah | Beton polos memakai warna, kekasaran, dan relief tekstur kota dalam 40 m; trotoar basah dan bergenang saat hujan | semua |
| Pantulan datar | Cermin kaca hanya di Ultra dan Tinggi; di bawahnya pantulan peta tanpa orang dan mobil; jalan basah memantulkan satu warna rata | Sedang memakai cermin ringan; jalan dan trotoar basah memantulkan gedung, pohon, etalase, dan lampu lewat peta yang sama dengan kaca | cermin: Ultra, Tinggi, Sedang; jalan basah: semua |
| Bloom | Menyala, tetapi lampu jalan hanya seterang layar putih, jadi tidak pernah bersinar | Lampu jalan 17 kali lebih terang di malam hari dekat pemain, bloom hanya dari yang lebih terang dari putih, siang lebih tipis | Ultra sampai Rendah |
| Kabut volumetrik | Kabut pagi dan berkas awan ada; pendar lampu hanya Ultra dan Tinggi dan hampir tak terlihat; hutan tanpa berkas cahaya | Pendar 16 lampu terdekat dihitung tepat tanpa langkah; berkas cahaya di sela tajuk hutan; langkah berkas awan di Sedang 24 menjadi 12 | Ultra sampai Rendah |
| Pewarnaan gambar | Ada menurut jam dan cuaca, dengan menyalin seluruh layar; headset hanya mendapat versi sederhana | Tabel warna 33 x 33 x 33 di tahap akhir gambar: hasil sama, tanpa salinan layar, headset mendapat rona penuh | semua; Ultra tetap lewat salinan layar karena noda lensa |

## Cara kerja yang perlu diingat

- Cermin ringan (`scripts/cermin_kaca.gd`): kamera cermin hanya melihat lapisan `LAPIS_RINGAN` (orang, kendaraan, perabot jalan) dalam 34 m dengan latar bening. Gedung dan pohon di belakangnya datang dari `pantulan_jalan()`, yang memakai peta gedung sebenarnya, jadi letaknya cocok dan kota tidak digambar dua kali. Benda baru yang harus terlihat di kaca toko di Sedang perlu ditambah ke lapisan itu.
- Kabut volumetrik bawaan Godot tidak dipakai: bahan di stasiun menulis kabutnya sendiri (kabut mengikuti lengkung silinder), dan Godot melewati kabut volumetriknya untuk bahan seperti itu.
- Tabel warna Godot dibaca tanpa geseran setengah titik, jadi isi tabel dihitung di pusat titik (`(i + 0,5) / 33`), bukan di `i / 32`.
- Jalan basah hanya dihitung selama `st_basah` di atas 0,02; saat kering tidak ada biayanya.
