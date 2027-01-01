# Nora Vale (R1)

**Menunggu penilaian Bhakti (versi kedua, 2 Januari 2027).** Aset jadinya (`game/godot/assets/nora`) belum ada di repo; bangun ulang dengan `game/blender/scripts/nora/bangun.sh`.

Tokoh dekat pertama di game: wajahnya harus tahan dilihat dari jarak bicara. Rencana ceritanya di `rencana-romance.md`. Tahap ini hanya tokohnya; ia belum dipasang
di dunia, belum punya jadwal, rumah, atau percakapan.

Rancangan sendiri: 28 tahun, wajah oval dengan rahang halus, mata hazel yang naik sedikit di ujung, hidung kecil, bibir penuh, bintik matahari samar, bekas luka kecil di alis kiri. Tidak meniru orang sungguhan,
aktris, atau tokoh lain. Jaring dasarnya sama dengan warga kota (data CC0 MakeHuman), selebihnya milik sendiri.

## Isi

| Bagian | Cara |
| --- | --- |
| Wajah | 27.700 segitiga, 15 bentuk ekspresi, tekstur 2048: warna, tembus cahaya, pori, kasar, dan kerut yang muncul bersama ekspresinya |
| Mata | iris di belakang kornea dengan pembiasan, serat iris, pembuluh halus, selaput air, bayangan kelopak |
| Bulu mata, gigi, gusi, lidah | geometri sungguhan, ikut berkedip dan ikut rahang |
| Rambut | sekitar 3.000 kartu helai yang ditumbuhkan dari kulit kepala, poni tirai yang membingkai wajah, belahan segaris tipis; terurai (harian, kencan) dan cepol rendah (kerja); kilap dua lapis |
| Baju kerja | jaket teknisi dengan pita pantul, celana kargo, bot, kantong alat, penguji lampu, lencana, senter kepala di leher |
| Baju harian | sweter rajut berkerah tinggi, denim, sepatu kets |
| Baju kencan | gaun midi hijau tua, sepatu datar |
| Kalung | gulungan kawat pijar kecil |

Kain dijatuhkan dengan simulasi kain Blender. Rangkanya 22 tulang dengan gerak diam, jalan, bicara, duduk, dan melambai.

## Hidup dari dekat (`scripts/nora.gd`)

- Berkedip tiap 2 sampai 6 detik, kadang dua kali. Kelopak ikut turun saat ia melihat ke bawah.
- Mata bergerak lebih dulu, kepala menyusul. Mata tidak pernah diam sempurna.
- Tujuh ekspresi: tenang, senyum, tertawa, heran, ragu, sedih, marah. Mulut bergerak saat bicara; suaranya belum ada.

## Membuat ulang

```
P="python -E -s"; cd game/blender/scripts/nora
$P kepala_nora.py KERJA; $P badan_nora.py KERJA; $P rambut_nora.py KERJA
$P busana_nora.py KERJA kerja harian kencan
$P rakit_nora.py KERJA BLENDER ../../../godot/assets/nora
```

Foto: `tests/foto_peta.tscn -- --nora baju,ekspresi,klip,jarak,putar,bidik,fov`. Uji: `tests/uji_nora.tscn`.

## Versi kedua (penilaian versi pertama: "aneh, jelek, kurang cantik")

| Yang salah | Perbaikannya |
| --- | --- |
| Raut keras dan androgini | rahang dan dagu lebih ramping, pipi tinggi, hidung lebih kecil, mata lebih besar dengan garis bulu mata, bibir penuh; bintik dan kemerahan dikurangi |
| Kulit kepala terlihat di belahan dan pelipis | garis rambut dimajukan, `poni()` dan `belah_rapat()` di `rambut_nora.py` |
| Rambut seperti cat cokelat berpetak | arah kilap dari kepala, bukan dari tiap kartu; tepi helai digambar lembut dari dekat; peta bayangan tidak lagi membuat petak |
| Bahu lebar | `TUBUH` di `bentuk_nora.py`; bajunya disimulasikan ulang |
| Mata melirik ekstrem karena klip gerak ikut memutar kepala | `_klip` di `nora.gd` |
| Mulut terasa janggal, tanpa bibir atas | letak bibir atas di tekstur tadinya jatuh di balik lipatan bibir; digeser ke permukaan yang terlihat (`kulit_nora.py`), dan gigi digelapkan saat mulut terkatup |
| Poni tampak terpotong rata di atas alis | helainya menembus tulang pelipis; lintasannya kini dikendurkan di permukaan kepala (`poni()`) |
