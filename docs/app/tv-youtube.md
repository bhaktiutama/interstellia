# YouTube di TV rumah dan apartemen

Saluran 4 TV memutar video dari link yang ditempel pemain, sama dengan versi web (tahap 39d, 40a, 42d): link tersimpan, suara memudar dengan jarak dan turun bila terhalang dinding, video berhenti saat rumah ditinggal, dan orang atau perabot di depan TV menutupinya.

## Cara kerja

| Bagian | Isi |
| --- | --- |
| Panel link | `scripts/antarmuka.gd` `_buat_youtube()`; terbuka saat saluran 4 dipilih |
| Pemutar | `scripts/tv_youtube.gd`; simpul `CefTexture` dari pengaya Godot CEF di dalam `SubViewport` layar TV |
| Halaman | `shared/yt.html` di situs Interstellia, sama dengan versi web. YouTube menolak pemutar tanpa alamat asal |
| Tanpa pengaya | Link dibuka di peramban PC |

## Pengaya: Godot CEF 2.2.1

| Hal | Keterangan |
| --- | --- |
| Sumber | github.com/dsh0416/godot-cef, juga di Godot Asset Library nomor 4694 dan Asset Store |
| Godot | 4.6 ke atas; dicoba di Godot 4.8 stable untuk Linux |
| Lisensi | Pengaya MIT; Chromium Embedded Framework BSD. Boleh dijual di Steam asal kedua teks lisensi ikut disertakan (`LICENSE` dan `cef-licenses/`) |
| Ukuran | Zip 52 MB, lalu mesin Chromium beberapa ratus MB. Karena itu tidak masuk git |
| Video | VP9 dan AV1 dengan suara Opus, yang disediakan YouTube untuk hampir semua video. H.264 tidak ada |

Pasang sekali di PC: tutup Godot, jalankan `game/pasang_tv.bat`, seret berkas Godot .exe ke jendelanya. Skrip memeriksa sidik berkas unduhan sebelum memasang.

## Yang sudah dan belum dicoba

- Sudah: halaman bergerak tampil di `SubViewport` lewat pengaya di Godot 4.8, dan perintah volume sampai ke halaman.
- Belum: video YouTube sungguhan dan Windows. Komputer kerja tidak punya akses ke YouTube.

## Sebelum rilis di Steam

- Aturan pemutar YouTube melarang apa pun menutupi pemutar dan mewajibkan identitas aplikasi lewat alamat asal. TV di dunia 3D bisa tertutup orang atau perabot, jadi ini perlu dinilai lagi sebelum rilis. Versi web memakai cara yang sama.
- Isi video tidak bisa disaring, jadi berpengaruh ke jawaban survei konten dan rating usia di Steam.
- Ukuran unduhan game bertambah beberapa ratus MB.
- Bila salah satunya menghalangi, saluran 4 bisa dirilis dalam bentuk "buka di peramban" tanpa mengubah kode lain.
