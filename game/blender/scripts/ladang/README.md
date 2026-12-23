# Aset ladang

| Skrip | Isi |
| --- | --- |
| `bentuk.py` | Bentuk helai daun, dipakai bersama oleh tekstur dan model |
| `tekstur_jagung.py` | Daun sehat, menua, kering, sobek; batang, kelobot, rambut, biji |
| `jagung.py` | Lima tahap (bibit, setinggi lutut, berbunga, masak, mati kering), 2 sampai 3 ragam, 3 tingkat detail; tongkol panen |
| `olahan.py` | Tanah olahan satu petak |
| `tangki.py`, `kendali.py`, `peti.py`, `selang.py` | Alat, dirakit `../distrik_cooper/jadi.py` |
| `pasang.sh` | Menyalin hasil ke game |

```
python tekstur_jagung.py <hasil>
python -I jagung.py <hasil>
python -I olahan.py <hasil>
cd ../distrik_cooper && python -I jadi.py ../ladang/tangki <hasil> --topeng 2048 --cahaya 1024 --sampel 48   # begitu juga kendali; peti dan selang 1024 / 512
LADANG_KELUAR=<hasil>   # dibaca selang.py untuk tinggi tanah, bawaan /tmp/ld
../ladang/pasang.sh <hasil>
```

Segitiga (dekat / sedang / jauh): jagung berbunga 4,5 ribu / 0,6 ribu / 0,2 ribu; bibit 0,7 ribu; tanah 22 ribu / 2,5 ribu per petak; tangki 16 ribu / 3,8 ribu / 0,2 ribu; kotak kendali 4,3 ribu / 1,1 ribu. Ukuran acuan: `docs/app/acuan-ladang.md`.
