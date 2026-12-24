# Mode headset (VR di PC)

Headset PC lewat OpenXR bawaan Godot 4.8: Quest 2, 3, dan 3S dengan kabel Link atau Air Link, Rift S, Rift CV1 (perlu SteamVR bila aplikasi Meta
tidak lagi menyediakan OpenXR untuknya), Index, Vive, dan headset Windows lain yang punya OpenXR. Bukan versi yang dipasang di dalam Quest.

## Cara main

1. Hubungkan headset ke PC sampai muncul di Quest Link atau SteamVR.
2. Di game pilih **Main dengan headset VR** (layar mulai atau Setelan). Game mulai ulang untuk headset.
3. Untuk kembali: menu VR (tombol X), lalu **Keluar dari VR, main di layar**.

Main di layar biasa tidak berubah: tanpa pilihan itu tidak ada bagian OpenXR yang dimuat. Dari Steam nanti ini menjadi dua pilihan peluncuran
(`--xr-mode on` dan tanpa argumen).

## Tombol (nama pengontrol Touch)

| Tombol | Jalan kaki | Mobil dan motor | Pesawat |
| --- | --- | --- | --- |
| Stik kiri | jalan, analog | setir | maju, mundur, belok |
| Stik kanan | belok 30 atau 45 derajat, atau halus | tengok | naik dan turun |
| Picu kanan | aksi (E), arahnya dari tangan kanan | gas | aksi |
| Picu kiri | naik motor (C) | rem dan mundur | |
| Genggam kanan | lari | turun | dorongan penuh |
| Genggam kiri | bola (B) | | |
| A | lompat | klakson | |
| B | kamera luar stasiun (V) | kamera belakang mobil | |
| X | menu VR | menu VR | menu VR |
| Y | pusatkan ulang | pusatkan ulang | pusatkan ulang |
| Klik stik kiri, kanan | saluran air petak (G), peta (M) | peta | peta |

Di menu, sinar tangan kanan menunjuk dan picu kanan menekan. Stik kanan menggulir.

## Kenyamanan

Belok patah, tepi pandangan menggelap saat bergerak (mati, tipis, kuat), gelap sekejap saat pindah tempat dan belok patah, tinggi mata otomatis
dengan koreksi, arah jalan badan atau kepala, tanpa ayunan kepala, dan tanpa kemiringan motor. Semuanya di menu VR, sama dengan versi web.

## Gambar

Mutu headset disimpan terpisah dari mutu layar, bawaannya Rendah, karena dua mata digambar tiap kali. Pantulan layar, kaca cermin, TAA, dan
bayangan sudut mati di headset. Ketajaman turun sendiri bila di bawah 40 gambar per detik. Kamera foto dan tur sinematik tidak dipakai di headset,
seperti versi web.

## Cara kerjanya

`scripts/mode_vr.gd`: kamera game tetap berjalan di viewport utama tanpa menggambar 3D, dan dua mata digambar di viewport sendiri dari rig yang
mengikuti kamera itu (di dalam stasiun, atas = ke sumbu silinder). HUD dan semua halaman menu digambar ke satu panel melayang. Sarung tangan dari
`game/blender/scripts/orang/sarung.py`.

## Uji tanpa alat

`tests/uji_vr.tscn` dijalankan di Monado, runtime OpenXR sumber terbuka dengan headset tiruan (paket Ubuntu `monado-service`,
`libopenxr1-monado`, `libopenxr-loader1`, `SIMULATED_ENABLE=1`, `XRT_COMPOSITOR_NULL=1`). Yang terbukti di sana: kedua mata tergambar, rig, tinggi mata, jalan,
belok, vinyet, menu dengan sinar, mobil. Yang belum bisa terbukti tanpa alat: kelancaran, getaran pengontrol, letak sarung tangan di tangan asli,
ketajaman lewat lensa, dan rasa mual. New York di headset juga belum pernah terpotret: mesin uji kehabisan memori (dua mata memuat dua set
gambar di perangkat gambar tiruan), jadi periksa pemakaian memori kartu grafis di sana.

## Yang perlu dicoba dengan headset asli

1. Game terbuka di headset, dan lantai serta tinggi mata terasa benar (Y untuk memusatkan ulang).
2. Sarung tangan menempel pas di tangan, sinar menu keluar dari pengontrol kanan.
3. Berjalan satu menit di ladang: gambar mulus, tidak bergetar. Bila berat, turunkan Kualitas gambar atau Resolusi headset di menu VR.
4. Masuk mobil, jalan memutari satu blok, lalu turun.
5. Lihat sekeliling New York malam hari: apakah ada benda yang hanya muncul di satu mata.
