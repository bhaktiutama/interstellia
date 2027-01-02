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

## Benang cerita

Semua benda di atas dibuat satu orang: ibu S, sebelum berangkat ke tempat yang satu jamnya sama dengan tujuh tahun di stasiun, waktu S berumur dua tahun.

- Tiap jenis temuan memberi satu halaman tulisan tangan saat pertama kali ditemukan: telepon, mesin minuman, astronot, robot, pesawat kertas, bebek, balon (didekati), kunang-kunang (ditunggu sampai anak panah), peti, teropong di Deep Window Labs, dan pintu. Sebelas halaman. Semuanya bisa dibaca lagi di menu jeda, "Buku biru", yang baru muncul setelah halaman pertama.
- Setelah lengkap, pintu berdiri sendiri yang berikutnya menuju ruang kerjanya: meja dengan patung setengah jadi, papan 34 sambungan telepon, rancangan semua benda, pesawat kertas menggantung, dan tanda tinggi S umur dua tahun dengan tujuh tebakan di atasnya.
- Perekam pita memutar pesan terakhir. Foto di sampingnya bisa dibalik: petunjuk tempat ia berada. Fotonya masuk tas.

### Sambungannya ke misi utama (menunggu cerita disetujui)

`rahasia.temu` menyimpan `hal <jenis>`, `rekaman`, dan `foto`. Pemakaiannya:

| Keadaan | Yang bisa berubah di misi utama |
| --- | --- |
| Belum menemukan apa-apa | Misi berjalan biasa. Benang ini tidak pernah wajib |
| Ada halaman | S mengenali tulisan tangannya kalau pemain menunjukkan buku biru |
| Foto sudah dibalik | Ekspedisi ketiga bisa diarahkan ke punggung bukit berlampu merah. Cocok dengan usulan "ibu Sari baru satu jam di sana" di halaman rencana game |

Untuk jalur hidup biasa, benang ini selesai sendiri di ruang kerja. Untuk kisah Nora, buku biru bisa menjadi bahan percakapan kencan, sesudah R2.

Kalau cerita utamanya berubah, yang perlu diganti hanya teks `HALAMAN` dan `REKAMAN` di `rahasia.gd` dan terjemahannya.
