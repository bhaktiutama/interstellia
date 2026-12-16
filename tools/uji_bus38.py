"""Uji tahap 38 (Copper Corn Station): bus kota bisa dinaiki.
Untuk tiap jalur (3) dan arah (2): tunggu bus berhenti di halte, pemain berdiri di halte, E naik, E duduk, tombol V dua kali,
jalan sampai halte berikutnya, E turun. Diperiksa: naik dan turun berhasil, tiba di halte berikutnya, berat terasa searah putaran
di atas 1,05 g dan melawan putaran di bawah 0,95 g, pemain tidak keluar kabin selama perjalanan, penumpang lain tanpa NaN,
cap paspor searah dan melawan, tanpa program shader baru saat naik dan tombol V, tanpa error.
Simulasi dipercepat: lalu lintas dan bus38Frame dilangkahkan manual (1/30 s), tidak menunggu waktu nyata.
Pakai: python tools/uji_bus38.py   (butuh: pip install playwright && playwright install chromium; CHROMIUM / THREE_LOCAL opsional)"""
import asyncio, os, pathlib
from playwright.async_api import async_playwright

LANGKAH = r"""
window.__b38step = (n) => { const S = __station; for (let k = 0; k < n; k++) { S.clock.sim += 1 / 30; S.stepTraffic(1 / 30); S.TRAFFIC.lastT = S.clock.sim; S.bus38Frame(1 / 30); } };
"""
NAIK = r"""
((li, dir) => { const S = __station, P = S.player, step = window.__b38step;
  const B = S.BUS.buses.find((b) => b.line === li && b.dir === dir); if (!B) return { ok: false, why: 'tidak ada bus' };
  let n = 0; for (; n < 30 * 300 && !(B.dwell > 8); n++) step(1);
  if (!(B.dwell > 8)) return { ok: false, why: 'bus tidak berhenti' };
  const st = S.b38Stop(B); Object.assign(P, { state: 'ground', theta: st.s / 1000, za: st.za + 1.2 * dir, vA: 0, vT: 0 }); P.h = S.groundH(st.s, P.za);
  step(45);
  const a = S.busNear(); if (!a) return { ok: false, why: 'tombol naik tidak muncul', dk: B.dk };
  S.busDo(a.key); step(2);
  const b = S.busAction(); if (b && b.key === 'b38sit') S.busDo('b38sit');
  return { ok: P.state === 'bus' && S.BUS38.ride === B, halte: S.b38Name(st), duduk: S.BUS38.seat >= 0 }; })
"""
JALAN = r"""
((li, dir) => { const S = __station, P = S.player, B38 = S.BUS38, step = window.__b38step, B = B38.ride; if (!B) return { tiba: false };
  const st0 = S.b38Stop(B), W = (x) => ((x % 6283.1853 + 9424.778) % 6283.1853) - 3141.5927;
  let n = 0, gmin = 9, gmax = 0, vmax = 0, keluar = 0, nan = 0;
  for (; n < 30 * 400; n++) { step(1);
    if (S.B38.v > 6) { gmin = Math.min(gmin, B38.gf); gmax = Math.max(gmax, B38.gf); }
    vmax = Math.max(vmax, S.B38.v);
    if (Math.hypot(W(P.theta * 1000 - S.B38.s), P.za - S.B38.za) > 7) keluar++;
    for (const q of B38.people) if (q.m !== 'gone' && !(isFinite(q.s) && isFinite(q.za) && isFinite(q.elev) && isFinite(q.hd))) nan++;
    if (S.b38Stop(B) !== st0 && S.b38Dwelling(B) && (B.dk || 0) > 0.7) break; }
  const tiba = S.b38Stop(B) !== st0 && S.b38Dwelling(B), halte = S.b38Name(S.b38Stop(B));
  const a = S.busAction(); if (a && a.key === 'b38off') S.busDo('b38off'); step(2);
  return { tiba, halte, detik: Math.round(n / 30), kmh: Math.round(vmax * 3.6), gmin: +gmin.toFixed(3), gmax: +gmax.toFixed(3), keluar, nan, penumpang: B.cr.length, darat: P.state === 'ground' }; })
"""

async def main():
    page_url = pathlib.Path(__file__).resolve().parent.parent.joinpath('experiences/cooper-station/index.html').as_uri() + '?lang=id&preset=4'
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
        await pg.evaluate(LANGKAH)
        hasil = {}
        n0 = await pg.evaluate('__station.renderer.info.programs.length')
        hasil['bus siap (BUS38.ready)'] = await pg.evaluate('__station.BUS38.ready')
        for li in range(3):
            for d in (1, -1):
                arah = 'searah' if d > 0 else 'melawan'
                r = await pg.evaluate(NAIK + f"({li}, {d})")
                hasil[f"jalur {li + 1} {arah}: naik ({r})"] = r['ok']
                if not r['ok']: continue
                for k in ['KeyV', 'KeyV']:
                    await pg.keyboard.press(k); await pg.wait_for_timeout(1500)
                r = await pg.evaluate(JALAN + f"({li}, {d})")
                g_ok = r['gmax'] > 1.05 if d > 0 else r['gmin'] < 0.95
                hasil[f"jalur {li + 1} {arah}: tiba, turun, berat terasa ({r})"] = r['tiba'] and r['darat'] and g_ok and r['keluar'] == 0 and r['nan'] == 0
        st = await pg.evaluate('__station.BUS38.stamp')
        hasil[f"cap paspor ({st})"] = st['w'] and st['a']
        n1 = await pg.evaluate('__station.renderer.info.programs.length')
        hasil[f"program shader {n0} -> {n1} (tanpa program baru saat naik dan tombol V)"] = n1 == n0
        for k, v in hasil.items(): print(('OK   ' if v else 'GAGAL'), k)
        print('error:', errs[:10] or 'tidak ada')
        await b.close()

asyncio.run(main())
