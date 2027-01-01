# Dua kawasan bergaya khusus di New York

Permintaan Bhakti 1 Januari 2027: satu kawasan New York bergaya cyberpunk, satu bergaya modern future, dan peralihannya "blended, natural".
Yang berubah hanya gaya. Jalan, letak dan ukuran bangunan, toko yang bisa dimasuki, lajur kendaraan, dan halte sama dengan versi web.

| | Cyberpunk | Modern future |
| --- | --- | --- |
| Pusat | s -121, za 375 | s 362, za 375 |
| Penuh | sekitar 84 m dari pusat | sekitar 78 m |
| Habis | sekitar 161 m, tepinya bergelombang | sekitar 192 m |

Di antara keduanya ada satu blok besar yang tetap New York biasa. Alun-alun, menara ikon, rumah sakit, toko GROCER, pasar, dan apartemen pemain ada di luar keduanya.

## Peralihan tanpa garis batas

`Kawasan.kadar(j, s, za)` di `scripts/kawasan.gd` bernilai 1 di tengah dan turun ke 0; rumus yang sama ada di `shaders/kawasan.gdshaderinc`.

- **Bangunan:** tiap bangunan memilih gayanya sekali menurut kadar di tempatnya, jadi yang lama dan yang baru berselang-seling. Menara ikut gaya podiumnya.
- **Bangunan lama di peralihan:** warnanya makin kusam, lalu ditempeli papan neon, pipa, kabel, dan kanopi menurut kadar.
- **Papan toko:** satu per satu berganti menjadi neon.
- **Jalan dan trotoar:** warna, noda, dan genangannya bergeser halus per titik, bukan per blok.
- **Lampu, kios, kanopi:** berganti satu per satu.

## Cyberpunk

Rancangan sendiri. Semua merek karangan.

| Bagian | Isi | Berkas |
| --- | --- | --- |
| Dinding | panel komposit, kapsul menonjol, lantai mesin berkerai, balkon kurung, beton brutal, tirai kaca gelap, bibir atap bercahaya | `blender/scripts/kota/modul_kawasan.py`, lembar 16 sampai 22 di `Modul.glb` |
| Bahan | beton cor bekas bekisting dan panel berkarat (lapis 8 dan 9) | `tekstur_kota.py` |
| Papan | 8 papan bilah, 8 papan muka, 3 papan atap, 3 layar iklan | `kawasan_cyber.py`, `KawasanCyber.glb` |
| Iklan | 8 gambar dan 2 pita teks | `kawasan_iklan.py`, `T_Iklan.webp` |
| Perabot | tiang lampu, mesin jual, lapak mi, trafo, sampah, kabel, lampion, jembatan layang, pipa, antena, tandon, tiang informasi, drone, kanopi | `kawasan_cyber.py` |
| Cahaya | peta cahaya semua papan di jalan dan kaki gedung | `ekspor/kawasan_neon.py`, `T_Neon.webp` |
| Yang bergerak | uap dari kisi jalan, sembilan drone, ngengat cahaya 19 m di atas persimpangan, di antara gedung, selalu tampak di bawah awan (`Awan.bawah_awan`) | `kawasan.gd` |

Neon tidak memakai lampu sungguhan. Cahayanya dipanggang ke satu gambar 400 x 400 m, lalu dibaca oleh jalan, dinding, perabot, dan pantulan genangan, jadi
biayanya satu kali baca gambar berapa pun banyaknya papan.

## Modern future

Rancangan sendiri: keramik putih bersudut bulat, kayu laminasi, sel surya, tanaman, dan cahaya putih hangat yang tersembunyi. Semua nama karangan.

| Bagian | Isi | Berkas |
| --- | --- | --- |
| Dinding | bingkai bersudut bulat, teras bertanaman, tirai kaca bersirip, sisik sel surya, dinding taman, rangka silang, bibir atap | `modul_kawasan.py`, lembar 23 sampai 29 |
| Papan | 8 nama berhuruf timbul, 4 lambang bulat | `kawasan_modern.py`, `KawasanModern.glb` |
| Perabot | tiang lampu lengkung, bak tanaman berbangku, pohon surya, pengisi daya, penunjuk arah, kios kopi, kanopi kaca, jembatan taman | `kawasan_modern.py` |
| Atap | kebun, rumah kaca, deret panel surya, turbin tegak | `_atap_modern()` di `kawasan.gd` |
| Yang bergerak | tujuh wahana pengantar, kawanan cahaya di atas persimpangan | `_drone()`, `_kawanan()` dan `kawanan.gdshader` |

## Orang

Pejalan versi web hanya melewati jalan trem dan jalan besar. `scripts/kawasan_orang.gd` menambah orang di dalam kedua kawasan, paling banyak 110 di sekitar pemain:

- mengitari blok di trotoar, sebagian berdua
- berdiri di mesin jual, lapak, kios, dan tiang informasi, atau duduk di bangku
- cyberpunk ramai pukul 19 sampai 1, modern future ramai pukul 9 sampai 21
- saat hujan sebagian pulang, sisanya berpayung

## Lantai

Bangunan di kedua kawasan membagi lantainya rata sampai atap (`tata()`), supaya tidak ada pita dinding kosong di puncak. Tinggi bangunannya tetap.

## Mengubah letak papan

Letaknya dihitung dari nomor benih bangunan di `_susun_cyber()`. Sesudah mengubahnya, panggang ulang peta cahaya (uji_kawasan gagal bila lupa):

```
godot --headless --path game/godot res://tests/kawasan_cahaya.tscn -- cahaya.json
python3 -I game/ekspor/kawasan_neon.py cahaya.json game/godot/assets/kota/T_Neon.webp
godot --headless --path game/godot --import
```

## Beban di mutu Sedang

Diukur di mesin uji tanpa kartu grafis, dibandingkan dengan game sebelum kedua kawasan dibuat (06e6233). Angkanya goyang sekitar 10 persen antarputaran.

| Bagian | Perbandingan berpasangan dalam adegan yang sama |
| --- | --- |
| Dinding gedung | 9 sampai 14 persen lebih berat, juga di jalan yang tidak punya bangunan kawasan sama sekali |
| Jalan basah | setara |
| Mobil | setara |

Kelebihan di jalan biasa itu berasal dari cara mesin uji bekerja: ia menghitung semua cabang program bahan, termasuk yang tidak terpakai. Kartu grafis sungguhan
melewati cabang yang sama untuk seluruh bangunan, jadi pengaruhnya di sana seharusnya lebih kecil. Itu dugaan, belum diukur di GTX 1060.
Benda dan orang tambahan di dalam kawasan: sekitar 20 sampai 140 panggilan gambar dan 0,02 sampai 0,25 juta segitiga per gambar.

### Diringankan 1 Januari 2027

- Kota di luar kedua kawasan memakai bahan dinding dan modul sendiri (`gedung_biasa`, `modul_biasa`) tanpa cabang kawasan. Bentuk dan warnanya sama.
- Pantulan jalan basah di mutu Sedang ke bawah memakai langkah lebih panjang untuk permukaan kasar, dan berhenti di 80 sampai 120 m, dulu 160 m. Genangan mulus tetap teliti.

| Titik, hujan, mutu Sedang | Penggambaran benda padat, bahan lama | Bahan baru | Selisih |
| --- | --- | --- | --- |
| Kawasan modern future, siang | 1.903 ms | 1.741 ms | -9 persen |
| Kawasan cyberpunk, malam | 2.529 ms | 2.171 ms | -14 persen |

Diukur bergantian dalam adegan yang sama, 7 putaran. Milidetik di mesin uji tanpa kartu grafis tidak bisa dibaca sebagai FPS di GTX 1060.
