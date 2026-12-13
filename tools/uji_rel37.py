"""Uji tahap 37 (Copper Corn Station): Ekspres Skyway dan Lingkar Nol-G.
Memanggil dan menaiki kedua jalur lewat layar stasiun (simulasi dipercepat dengan stepRail37), memeriksa:
Ekspres A -> B tiba, puncak 360 km/h, berat tetap sekitar 0,99 g; Lingkar 1 putaran tiba kembali, g' di bawah 0,02 g, lepas sabuk
dan kembali ke kursi; Lingkar pindah sisi tiba di sisi lain; tombol V saat naik tanpa program shader baru; tanpa error.
Pakai: python tools/uji_rel37.py   (butuh: pip install playwright && playwright install chromium; CHROMIUM / THREE_LOCAL opsional)"""
import asyncio, os, pathlib, json
from playwright.async_api import async_playwright

NAIK = r"""
((id, i, pick) => { const S = __station, R = S.R37, L = R.lines[id];
  const f = L.foot(i); Object.assign(S.player, { state: 'ground', theta: f.s / 1000, za: f.za, vA: 0, vT: 0 });
  const a = S.railNear(); if (!a) return { ok: false, why: 'layar tidak terjangkau' };
  S.railDo(a.key); S.r37Choose(pick);
  let n = 0; for (; n < 60 * 400 && R.ride && R.ride.ph !== 'ride'; n++) { S.stepRail37(1 / 60); if (R.ride.ph === 'board') S.railDo('r37board'); }
  S.updateCamera(1 / 60);
  return { ok: !!R.ride && R.ride.ph === 'ride', tunggu: Math.round(n / 60) }; })
"""
JALAN = r"""
((id, lepas) => { const S = __station, R = S.R37, L = R.lines[id]; let n = 0, vmax = 0, gmin = 9, gmax = 0, fl = false, flBack = false;
  for (; n < 60 * 900 && R.ride && R.ride.ph === 'ride'; n++) {
    S.stepRail37(1 / 60); vmax = Math.max(vmax, L.speed()); gmin = Math.min(gmin, R.gf); gmax = Math.max(gmax, R.gf);
    const a = S.railAction(); if (lepas && !fl && a && a.key === 'r37free') { S.railDo('r37free'); fl = true; }
    if (fl && !R.fl) flBack = true;
    if (n % 300 === 0) S.updateCamera(1 / 60);
  }
  const tiba = !!R.ride && R.ride.ph === 'arrive', to = R.ride && R.ride.to;
  S.railDo('r37off'); for (let k = 0; k < 60 * 30 && R.ride; k++) S.stepRail37(1 / 60);
  return { tiba, to, detik: Math.round(n / 60), kmh: Math.round(vmax * 3.6), gmin: +gmin.toFixed(3), gmax: +gmax.toFixed(3), fl, flBack, darat: S.player.state === 'ground' }; })
"""

async def main():
    page_url = pathlib.Path(__file__).resolve().parent.parent.joinpath('experiences/cooper-station/index.html').as_uri() + '?lang=id'
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'], **({'executable_path': os.environ['CHROMIUM']} if os.environ.get('CHROMIUM') else {}))
        pg = await b.new_page(viewport={'width': 640, 'height': 360})
        errs = []
        pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)[:300]))
        pg.on('console', lambda m: errs.append(f'{m.type}: {m.text[:300]}') if m.type == 'error' else None)
        if os.environ.get('THREE_LOCAL'):                              # sandbox tanpa CDN: three.js dari berkas lokal
            local = pathlib.Path(os.environ['THREE_LOCAL'])
            async def serve(route):
                await route.fulfill(path=str(local / route.request.url.rsplit('/', 1)[-1]), content_type='text/javascript', headers={'Access-Control-Allow-Origin': '*'})
            await pg.route('https://cdn.jsdelivr.net/**', serve)
        await pg.goto(page_url, wait_until='domcontentloaded', timeout=180000)
        await pg.wait_for_function('window.__stationReady === true', timeout=900000)
        await pg.click('#go', timeout=300000)
        await pg.wait_for_timeout(3000)
        hasil = {}
        n0 = await pg.evaluate('__station.renderer.info.programs.length')
        # Ekspres Skyway A -> B (pilihan 1 = ekspres ke stasiun terjauh), tombol V tiga kali saat naik
        r = await pg.evaluate(NAIK + "('sx', 0, 0)")
        hasil[f"Ekspres: naik di Skyway A ({r})"] = r['ok']
        for k in ['KeyV', 'KeyV', 'KeyV']:
            await pg.keyboard.press(k); await pg.wait_for_timeout(2000)
        r = await pg.evaluate(JALAN + "('sx', false)")
        hasil[f"Ekspres: tiba di Skyway B, 360 km/h, g tetap ({r})"] = r['tiba'] and r['to'] == 2 and 355 <= r['kmh'] <= 362 and r['gmax'] - r['gmin'] < 0.01 and r['darat']
        # Lingkar 1 putaran dari Cap B Barat, lepas sabuk saat nol-g
        r = await pg.evaluate(NAIK + "('lk', 0, 0)")
        hasil[f"Lingkar: naik di Cap B Barat ({r})"] = r['ok']
        for k in ['KeyV', 'KeyV']:
            await pg.keyboard.press(k); await pg.wait_for_timeout(2000)
        r = await pg.evaluate(JALAN + "('lk', true)")
        hasil[f"Lingkar 1 putaran: kembali, g' < 0,02, melayang lalu kembali ke kursi ({r})"] = r['tiba'] and r['to'] == 0 and r['gmin'] < 0.02 and r['fl'] and r['flBack'] and r['darat']
        # Lingkar pindah sisi dari Cap B Skyway
        r = await pg.evaluate(NAIK + "('lk', 1, 1)")
        r2 = await pg.evaluate(JALAN + "('lk', false)") if r['ok'] else {}
        hasil[f"Lingkar pindah sisi: tiba di Cap B Barat ({r2})"] = r['ok'] and r2.get('tiba') and r2.get('to') == 0 and 0.02 < r2.get('gmin', 0) < 0.06
        st = await pg.evaluate('__station.R37.stamp')
        hasil[f"cap paspor ({st})"] = st['sx'] and st['zero'] and st['half']
        n1 = await pg.evaluate('__station.renderer.info.programs.length')
        hasil[f"program shader {n0} -> {n1} (tanpa program baru saat naik dan tombol V)"] = n1 == n0
        for k, v in hasil.items(): print(('OK   ' if v else 'GAGAL'), k)
        print('error:', errs[:10] or 'tidak ada')
        await b.close()

asyncio.run(main())
