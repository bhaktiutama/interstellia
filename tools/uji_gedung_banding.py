#!/usr/bin/env python3
"""Uji banding tahap 34 (realisme gedung Copper Corn Station): 6 titik foto tetap, gedung baru dan gedung lama (?gedung=0).

Tiap titik diukur dua kali di halaman terpisah: gedung tahap 34 (bawaan) dan `?gedung=0` (persis sebelum tahap 34). Hasilnya
foto berpasangan untuk dinilai mata, FPS, dan waktu GPU per pass (pass scene = tempat biaya gedung muncul), plus tabel selisih.

Titik (jam dibekukan, cuaca cerah):
  G1 jalan pusat siang         alun-alun New York, 13:00
  G2 jalan pusat malam         alun-alun New York, 21:00
  G3 deret bata dekat          gedung bata klasik (gaya 12) terdekat ke alun-alun, 14 m di depan muka depannya, 09:30 (matahari rendah)
  G4 menara dari bawah         menara kaca > 90 m terdekat, 30 m di depan muka -za, menengadah 50 derajat, 13:00
  G5 atap dari dek menara      dek pandang 175 m, menunduk 32 derajat, 13:00
  G6 seberang silinder         alun-alun New York, menengadah 72 derajat ke kota di sisi seberang (1-2 km), 13:00

Pakai di komputer sendiri (GPU asli, jendela Chrome terbuka, jangan dipakai selama uji):
    pip install playwright pillow
    python -m playwright install chromium        (atau pakai Chrome terpasang: --chrome)
    python tools/uji_gedung_banding.py                     (preset Tinggi)
    python tools/uji_gedung_banding.py --preset ultra,tinggi
    python tools/uji_gedung_banding.py --hanya baru        (lewati ?gedung=0)
Sandbox tanpa GPU (hanya cek alur dan foto, angka FPS tidak bermakna):
    THREE_LOCAL=<folder three.module.js + three.core.js> CHROMIUM=<chrome> python tools/uji_gedung_banding.py --sandbox
Hasil: folder `hasil-uji-gpu/<tanggal>-<komputer>-gedung/` berisi `banding.md` (tabel selisih), `laporan.md`, foto `*.jpg`.
"""
import argparse, asyncio, datetime, json, os, platform, socket, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uji_gpu_lokal as U                                           # server lokal, ukur FPS / GPU, foto, laporan (dipakai ulang)

FREEZE = """S.WEATHER.mode = 'cerah'; S.WEATHER.state = 'cerah'; S.WEATHER.cover = 0; S.WEATHER.ov = 0;
  for (const g of S.CLOUD.groups) g.w = 0; S.CLOUD.drawShadow(); S.clock.hourRate = 0;"""

def setup(js):
    return lambda pg: pg.evaluate(f"(() => {{ const S = window.__station; if (S.ext.active) S.toggleExterior(); {js} {FREEZE} S.updateLighting(); }})()")

# G3 / G4: titik dihitung di halaman dari daftar gedung (sama di kedua halaman: ?gedung=0 tidak mengubah urutan atau letak gedung)
PICK = """
  const DEG = Math.PI / 180, C = 2 * Math.PI * S.CONFIG.R, wrap = (x) => x - C * Math.round(x / C), N = S.SPOTS.nyc;
  let best = null, bd = 1e9;
  for (const type of Object.keys(S.BUILD)) for (const b of S.BUILD[type]) {
    const [s, za, w, d, h, el, , st, fr] = b;
    if (!(%s) || el > 0.5) continue;
    const dd = Math.hypot(wrap(s - N.s), za - N.za); if (dd < bd) { bd = dd; best = b; }
  }
  if (!best) { S.teleport('nyc'); } else {
    const [s, za, w, d, h, , , , fr] = best, k = %s;
    const f = %s;
    const P = f === 1 ? [s, za - d / 2 - k, 0] : f === 2 ? [s, za + d / 2 + k, 180] : f === 3 ? [s - w / 2 - k, za, 90] : [s + w / 2 + k, za, -90];
    S.SPOTS._g34 = { s: P[0], za: P[1], heading: P[2], pitch: %s, name: 'Uji gedung' }; S.teleport('_g34');
  }
"""
G3 = PICK % ('st === 12 && h > 9', '14', 'fr >= 1 && fr <= 4 ? fr : 1', '14')
G4 = PICK % ('st === 1 && el + h > 90', '30', '1', '50')

GEDUNG = [
    ('G1', 1, 'Jalan pusat siang', setup("S.teleport('nyc'); S.player.pitch = 10 * Math.PI / 180; S.clock.hour = 13;"), None),
    ('G2', 1, 'Jalan pusat malam', setup("S.teleport('nyc'); S.player.pitch = 10 * Math.PI / 180; S.clock.hour = 21;"), None),
    ('G3', 1, 'Deret bata dekat (09:30)', setup(G3 + " S.clock.hour = 9.5;"), None),
    ('G4', 1, 'Menara kaca dari bawah', setup(G4 + " S.clock.hour = 13;"), None),
    ('G5', 1, 'Atap dari dek menara 175 m', setup("S.goDeck(); S.player.pitch = -32 * Math.PI / 180; S.clock.hour = 13;"), None),
    ('G6', 1, 'Seberang silinder (1-2 km)', setup("S.teleport('nyc'); S.player.pitch = 72 * Math.PI / 180; S.clock.hour = 13;"), None),
]

def banding(out, meta, runs):
    """Tabel selisih per titik: baru (tahap 34) dikurangi lama (?gedung=0), per preset."""
    by = {(r['exp'], r['preset']): r for r in runs}
    L = ['# Banding gedung tahap 34', '', f"Tanggal: {meta['tanggal']} · Komputer: {meta['komputer']} · GPU (WebGL): {meta['renderer']}", '']
    if any(k in meta['renderer'].lower() for k in ('swiftshader', 'llvmpipe')):
        L += ['**Render perangkat lunak: angka FPS dan ms tidak bermakna, hanya foto dan alur.**', '']
    L += ['Selisih = baru dikurangi lama. FPS turun dan ms scene naik berarti biaya tahap 34. Anggaran: scene naik paling banyak sekitar 1,5 ms (Tinggi).', '']
    for preset in sorted({r['preset'] for r in runs}):
        a, b = by.get(('copper-gedung', preset)), by.get(('copper-gedung0', preset))
        L += [f"## Preset {preset}", '', '| Titik | Nama | FPS baru | FPS lama | Selisih FPS | Scene ms baru | Scene ms lama | Selisih ms | Foto baru | Foto lama |',
              '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
        ta = {t['id']: t for t in (a or {}).get('titik', [])}; tb = {t['id']: t for t in (b or {}).get('titik', [])}
        for pid, _, name, _, _ in GEDUNG:
            x, y = ta.get(pid, {}), tb.get(pid, {})
            fx, fy = x.get('fps'), y.get('fps')
            sx = (x.get('gpu_ms') or {}).get('scene'); sy = (y.get('gpu_ms') or {}).get('scene')
            f = lambda v, d=1: '-' if v is None else f"{v:.{d}f}"
            df = '-' if fx is None or fy is None else f"{fx - fy:+.1f}"
            ds = '-' if sx is None or sy is None else f"{sx - sy:+.2f}"
            L.append(f"| {pid} | {name} | {f(fx)} | {f(fy)} | {df} | {f(sx, 2)} | {f(sy, 2)} | {ds} | {x.get('foto', '-')} | {y.get('foto', '-')} |")
        L.append('')
    (out / 'banding.md').write_text('\n'.join(L), encoding='utf-8')

async def main():
    ap = argparse.ArgumentParser(description='Banding gedung tahap 34 dan ?gedung=0 di 6 titik tetap')
    ap.add_argument('--preset', default='tinggi', help='mis. ultra,tinggi (bawaan tinggi)')
    ap.add_argument('--hanya', default='', choices=['', 'baru', 'lama'], help='jalankan satu versi saja')
    ap.add_argument('--detik', type=float, default=8, help='lama ukur per titik (s)')
    ap.add_argument('--settle', type=float, default=5, help='jeda sebelum ukur (s)')
    ap.add_argument('--chrome', action='store_true', help='pakai Google Chrome terpasang')
    ap.add_argument('--sandbox', action='store_true', help='tanpa GPU: headless + SwiftShader (hanya alur dan foto)')
    args = ap.parse_args()
    args.prioritas, args.cine, args.adaptif, args.tombol = 1, False, False, False
    presets = [p.strip().lower() for p in args.preset.split(',') if p.strip() in U.PRESET_IDX['copper']]
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M')
    out = U.ROOT / 'hasil-uji-gpu' / f"{stamp}-{socket.gethostname().split('.')[0]}-gedung"
    out.mkdir(parents=True, exist_ok=True)
    srv, port = U.serve(); base = f"http://127.0.0.1:{port}"
    flags = ['--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--disable-backgrounding-occluded-windows',
             '--disable-renderer-backgrounding', '--disable-background-timer-throttling']
    if args.sandbox: flags += ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']
    versi = [('', '-gedung'), ('&gedung=0', '-gedung0')]
    if args.hanya == 'baru': versi = versi[:1]
    if args.hanya == 'lama': versi = versi[1:]
    runs, renderer = [], '?'
    async with U.async_playwright() as p:
        kw = {'channel': 'chrome'} if args.chrome else {'executable_path': os.environ['CHROMIUM']} if os.environ.get('CHROMIUM') else {}
        b = await p.chromium.launch(headless=args.sandbox, args=flags, **kw)
        for preset in presets:
            for extra, tag in versi:
                ctx = await b.new_context(viewport={'width': 1280 if args.sandbox else 1920, 'height': 720 if args.sandbox else 1080}, device_scale_factor=1)
                await ctx.add_init_script("try { localStorage.setItem('cooperStation.tourSeen', '1'); } catch (e) {}")
                print(f"\n== copper{tag} · {preset}")
                try:
                    r = await U.run_exp(ctx, base, 'copper', preset, args, out, extra, GEDUNG, tag)
                    runs.append(r); renderer = r.get('renderer', renderer)
                    if r['galat']: print('  galat:', r['galat'][:3])
                except Exception as e:
                    print('  GAGAL MUAT:', e); runs.append({'exp': 'copper' + tag, 'preset': preset, 'titik': [], 'galat': ['gagal muat: ' + str(e)[:300]]})
                await ctx.close()
                meta = {'tanggal': stamp, 'komputer': socket.gethostname(), 'os': f"{platform.system()} {platform.release()} {platform.machine()}",
                        'renderer': renderer, 'viewport': '1920 x 1080 DPR 1', 'vsync': 'ya', 'adaptif Gargantua': '-'}
                (out / 'hasil.json').write_text(json.dumps({'meta': meta, 'runs': runs}, indent=1), encoding='utf-8')
                U.report(out, meta, runs); banding(out, meta, runs)
        await b.close()
    srv.shutdown()
    print(f"\nSelesai. Banding: {out / 'banding.md'}")

if __name__ == '__main__':
    asyncio.run(main())
