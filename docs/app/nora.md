# Nora Vale (R1)

**Belum selesai.** Aset jadinya (`game/godot/assets/nora`) belum ada di repo; bangun ulang dengan `game/blender/scripts/nora/bangun.sh`.

Tokoh dekat pertama di game: wajahnya harus tahan dilihat dari jarak bicara. Rencana ceritanya di `rencana-romance.md`. Tahap ini hanya tokohnya; ia belum dipasang
di dunia, belum punya jadwal, rumah, atau percakapan.

Rancangan sendiri: 28 tahun, wajah oval dengan rahang tegas, mata hazel, bintik matahari di hidung, bekas luka kecil di alis kiri. Tidak meniru orang sungguhan,
aktris, atau tokoh lain. Jaring dasarnya sama dengan warga kota (data CC0 MakeHuman), selebihnya milik sendiri.

## Isi

| Bagian | Cara |
| --- | --- |
| Wajah | 27.700 segitiga, 15 bentuk ekspresi, tekstur 2048: warna, tembus cahaya, pori, kasar, dan kerut yang muncul bersama ekspresinya |
| Mata | iris di belakang kornea dengan pembiasan, serat iris, pembuluh halus, selaput air, bayangan kelopak |
| Bulu mata, gigi, gusi, lidah | geometri sungguhan, ikut berkedip dan ikut rahang |
| Rambut | sekitar 1.500 kartu helai yang ditumbuhkan dari kulit kepala; terurai (harian, kencan) dan cepol rendah (kerja); kilap dua lapis |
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
