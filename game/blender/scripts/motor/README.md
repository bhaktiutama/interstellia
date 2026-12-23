# Aset motor

| Skrip | Isi |
| --- | --- |
| `motor.py` | Motor café racer dua silinder dan pengendaranya (sarung tangan, lengan, kaki), 3 tingkat detail |
| `alat.py` | Alat bentuk: pipa, badan putar, bola lebur, pemanggangan AO |
| `jam.py` | Muka jam laju dan angka gigi |
| `suara.py` | Suara mesin pada lima putaran, angin, starter, klakson, benturan |

```
python -I motor.py <hasil>
python jam.py <hasil>
python suara.py <hasil>/suara
```

Salin `Motor.glb`, `T_Jam.webp`, `T_Gigi.png`, dan `suara/` ke `game/godot/assets/motor/`, `Motor.blend` ke `game/blender/motor/`. Gerak dan kameranya ada di `game/godot/scripts/motor.gd`. Ukuran acuan: `docs/app/acuan-motor.md`.
