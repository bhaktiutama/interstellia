# Acuan pohon

Catatan untuk `game/blender/scripts/pohon`. Letak, jenis, tinggi, dan lebar tajuk tiap pohon tetap dari peta web; yang dibuat ulang adalah daun, kulit, ranting, dan percabangannya.

Ukuran daun ek putih, susunannya, dan uraian kulitnya dicek di [Missouri Department of Conservation](https://mdc.mo.gov/discover-nature/field-guide/white-oak). Baris lain memakai ukuran umum dari buku dendrologi yang kuketahui, belum dicek satu per satu ke sumbernya.

| Jenis di peta | Pohon acuan | Daun | Letak daun | Kulit |
|---|---|---|---|---|
| oak | ek putih (Quercus alba) | 13 sampai 23 cm, 6 sampai 10 cuping tumpul | selang-seling, mengumpul di ujung | kelabu muda, balok pendek |
| elm | elm amerika (Ulmus americana) | 7 sampai 15 cm, gerigi ganda, pangkal miring | dua baris | alur bersilang |
| poplar | poplar lombardia (Populus nigra 'Italica') | 5 sampai 8 cm, segitiga, tangkai pipih panjang | spiral | alur belah ketupat |
| maple | maple gula (Acer saccharum) | 8 sampai 15 cm, 5 cuping | berhadapan | lempeng panjang |
| birch | birch kertas (Betula papyrifera) | 5 sampai 10 cm, bulat telur bergerigi ganda | selang-seling | putih, lentisel mendatar, terkelupas |
| pine | pinus merah (Pinus resinosa) | jarum 10 sampai 16 cm, dua per berkas | berkas di ujung ranting | keping merah bata |
| willow | willow menangis (Salix babylonica) | 8 sampai 16 cm, sempit | ranting menggantung | alur berkelok |
| bunga | ceri hias berbunga ganda (Prunus serrulata) | bunga 4 sampai 5 cm, daun muda perunggu | payung 3 sampai 5 bunga | licin, lentisel mendatar |
| aspen | aspen gemetar (Populus tremuloides) | 4 sampai 7 cm, hampir bulat | selang-seling, tangkai pipih | hijau pucat bermata gelap |
| beech | beech amerika (Fagus grandifolia) | 6 sampai 12 cm, tulang daun sejajar | dua baris | kelabu halus |
| basswood | basswood amerika (Tilia americana) | 10 sampai 20 cm, jantung miring | dua baris | alur rata |
| chestnut | chestnut amerika (Castanea dentata) | 14 sampai 20 cm, gerigi kasar | selang-seling | alur gelap |
| ash | ash putih (Fraxinus americana) | majemuk 20 sampai 30 cm, 7 anak daun | berhadapan | jala belah ketupat |
| walnut | walnut hitam (Juglans nigra) | majemuk 30 sampai 60 cm, sekitar 18 anak daun | spiral | gelap, alur dalam |
| hickory | hickory shagbark (Carya ovata) | majemuk 20 sampai 35 cm, 5 anak daun | spiral | keping panjang terangkat |
| blacklocust | locust hitam (Robinia pseudoacacia) | majemuk 20 sampai 35 cm, anak daun lonjong | spiral | tali berkelok |
| honeylocust | locust madu (Gleditsia triacanthos) | majemuk 15 sampai 20 cm, anak daun kecil | spiral | lempeng bertepi |
| fir | fir balsam (Abies balsamea) | jarum pipih 1,5 sampai 2,5 cm | dua sisi ranting | halus bergelembung damar |
| hemlock | hemlock timur (Tsuga canadensis) | jarum pipih sekitar 1 cm | dua sisi, ujung merunduk | sisik cokelat |
| arborvitae | arborvitae (Thuja occidentalis) | sisik, kipas pipih | kipas tegak | serat panjang |
| redcedar | redcedar timur (Juniperus virginiana) | sisik kecil | rimbun ke segala arah | serat kemerahan |

## Tingkat rincian

| Jarak kamera | Yang digambar |
|---|---|
| sampai 5 m dari ranting | helai daun satu per satu, jala melengkung, muka atas dan bawah berbeda, tembus cahaya |
| sampai 18 m (27 m untuk pohon hutan) | dua kartu bersilang per ranting, dipanggang dari ranting yang sama |
| sampai 78 m | dua kartu bersilang per dahan |
| lebih jauh | satu petak bergambar 8 x 8 arah pandang |

Pohon besar di hutan (ek, elm, birch, pinus, fir, hemlock) punya model sendiri berakhiran `_b`, supaya daunnya tetap berukuran asli.

## Membuat ulang

```
python -I daun.py <kerja> oak maple ...          # gambar helai
python -I kulit.py <kerja>                       # kulit 16 lapis
python -I bangun.py <kerja> <hasil> oak          # satu model, sekitar 3 menit
python -I pasang.py <kerja> <hasil> game/godot/assets/pohon
```
