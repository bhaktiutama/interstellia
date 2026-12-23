# Aset mobil

| Skrip | Isi |
| --- | --- |
| `bentuk.py` | Alat permukaan: badan implisit, pola panel di bidang datar, celah 3,6 mm, benda dari fungsi jarak |
| `badan.py` | Badan luar lima jenis: panel, lampu, kaca, kisi, spion, roda, bak pikap |
| `kabin.py` | Kabin: dasbor, instrumen, layar, konsol, setir, pedal, jok, panel pintu, plafon |
| `ekspor.py` | Menyusun tingkat detail, memanggang AO, menulis `<jenis>.bin` |
| `jam_mobil.py` | Gambar panel instrumen, layar tengah, dan huruf gigi |
| `suara_mobil.py` | Suara mesin empat silinder pada lima putaran, angin, starter, klakson, pintu, benturan |

```
python -I ekspor.py <hasil> sedan        # juga hatch, suv, van, pikap; sekitar 3 menit tiap jenis
python jam_mobil.py <hasil>
python suara_mobil.py <hasil>/suara
```

`<hasil>` = `game/godot/assets/mobil`. Dibaca `game/godot/scripts/mobil_aset.gd`; gerak dan kamera di `mobil.gd`; mobil parkir di `perabot_kota.gd`. Acuan ukuran: `docs/app/acuan-mobil.md`. Taksi memakai badan sedan dengan lampu atap dari `scripts/kota/mobil.py`, yang juga masih membuat siluet mobil di atas 85 m.
