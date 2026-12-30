# SPOILER: benda dan kejadian yang tidak ada di peta

Berhenti di sini kalau ingin menemukannya sendiri di dalam game.

.

.

.

.

.

.

.

.

Letaknya acak per simpanan (`GameState.benih_rahasia`), jadi dua pemain tidak menemukannya di tempat yang sama. Tidak ada tanda di peta, bantuan, atau paspor. Kode: `game/godot/scripts/rahasia.gd`. Model: `game/blender/scripts/kota/rahasia.py`. Uji: `tests/uji_rahasia.tscn`.

| Apa | Jumlah | Yang terjadi |
| --- | --- | --- |
| Telepon umum | 34, di pojok gedung kota | berdering kalau pemain lewat dalam 28 m; diangkat (E) memberi satu dari 9 pesan, sebagian petunjuk |
| Mesin minuman | 34, di pojok gedung kota | E memberi satu dari 6 kaleng aneh, gratis, masuk tas |
| Pintu berdiri sendiri | 14, di rumput | E membukanya dan memindahkan pemain ke pintu lain yang acak |
| Astronot keramik 22 cm | 7, di rumput dekat tempat terkenal | dikumpulkan; yang ketujuh membuat lompatan 2,6 kali lebih tinggi, tetap berlaku sesudah disimpan |
| Peti | 3 | koin cokelat dan satu apel emas |
| Robot penyapu bertelinga kucing | 6 | dipanggil lalu mengikuti pemain, bisa dielus |
| Bebek karet setinggi 6 m | 2, di air | bisa dipencet |
| Balon udara | 1, tiga dari empat hari, pukul 06.12 sampai 18.30 | melayang di atas kota dan ladang |
| Pesawat kertas | tiap 4 sampai 17 menit | mendarat di depan pemain, berisi catatan |
| Kunang-kunang | malam hari, tiap 4 sampai 11 menit | membentuk hati, bintang, paus, lalu anak panah ke peti terdekat yang belum dibuka |

Beban: benda hanya dipasang di sekitar pemain (45 sampai 220 m, bebek 700 m), selebihnya cuma daftar titik.
