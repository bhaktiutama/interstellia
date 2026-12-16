"""Uji tahap 38 (Copper Corn Station): rumah pemain (apartemen lantai 7 dan rumah tapak bergarasi).
Diperiksa: dua rumah terbangun, penanda peta M, masuk lobi dari penanda, lift ke lantai 7, semua interaksi di unit (duduk, TV 3
saluran, berdiri dengan bergerak, masak sampai makanan tersaji, makan, kulkas, tirai, saklar lampu, berbaring, tidur 5 s lalu jam
07.00), masuk rumah tapak dan pintu garasi, simpan / lanjutkan di dalam unit (posisi, lampu, tirai, makanan), cap paspor, tanpa
program shader baru, tanpa error.
Simulasi dipercepat: physicsStep dan home38Frame dilangkahkan manual (STEP), tidak menunggu waktu nyata.
Tahap 39: rebahan di sofa, saluran 4 YouTube (panel tautan, overlay), uap masak, pintu kulkas, keran, pancuran, siram toilet,
detail rumah (H.det).
Pakai: python tools/uji_rumah38.py   (butuh: pip install playwright && playwright install chromium; CHROMIUM / THREE_LOCAL opsional)"""
import asyncio, os, pathlib
from playwright.async_api import async_playwright

ALAT = r"""
(() => { const S = __station, P = S.player, R = 1000;
  window.__r38 = {
    st(t, ks = []) { ks.forEach((k) => S.keys.add(k)); for (let i = 0, n = Math.round(t / S.STEP); i < n; i++) { S.clock.sim += S.STEP; S.physicsStep(S.STEP); S.home38Frame(S.STEP); } ks.forEach((k) => S.keys.delete(k)); },
    put(H, lvi, x, z, hd = 0) { const y = H.lv[lvi].y; S.HOME38.cur = { H, lvi, y }; S.HOME38.pose = null; P.state = 'ground'; P.theta = (((H.s + x * R / (R - y)) / R) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI); P.za = H.za + z; P.h = y; P.heading = hd; this.st(0.1); },
    act() { const a = S.availableAction(); return a && a.key ? a.key : null; },
    go() { const k = this.act(); if (k) { S.homeDo(k); this.st(0.2); } return k; },
    cur() { const c = S.HOME38.cur; return c ? c.H.id + ':' + c.lvi : null; },
  }; })()
"""
UNIT = r"""
(() => { const S = __station, H38 = S.HOME38, A = H38.list.find((h) => h.id === 'apt'), U = __r38, o = {};
  U.put(A, 1, 5.7, -3.2); o.duduk = U.go() === 'h38sit' && H38.pose && H38.pose.kind === 'sit';
  const ch = []; for (let i = 0; i < 5; i++) { U.go(); U.st(0.3); ch.push(A.tvCh + (A.tv2.visible ? 'k' : '') + (i === 3 && document.getElementById('yt39p') && !document.getElementById('yt39p').hidden ? 'p' : '')); } o.tv = ch.join(',');
  { const pn = document.getElementById('yt39p'); if (pn) pn.hidden = true; }
  U.st(0.5, ['KeyW']); o.berdiri = !H38.pose;
  U.put(A, 1, -0.1, 4.5); o.masak = U.go() === 'h38cook' && !!A.cook; U.st(26); o.tersaji = !!A.foodName && A.food.visible;
  U.put(A, 1, 5.75, 1.9); U.go(); o.makan = U.go() === 'h38eat' && !A.foodName; U.st(0.5, ['KeyS']);
  U.put(A, 1, -0.1, 5.9); o.kulkas = U.go() === 'h38fridge';
  U.put(A, 1, 6.0, -6.0); U.go(); U.st(2.5); o.tirai = !A.curtOpen && A.curtains.every((c) => c.G.scale.x > 0.99); U.go(); U.st(2.5);
  U.put(A, 1, -4.6, 0.6); U.go(); U.st(0.6); o.lampu = A.lamp === false && H38.lampU.value.x < 0.05; U.go(); U.st(0.6); o.lampuNyala = A.lamp !== false;
  U.put(A, 1, -3.0, -2.2); o.berbaring = U.go() === 'h38lie' && H38.pose && H38.pose.kind === 'lie';
  const h0 = S.clock.hour; U.go(); U.st(5.6); o.tidur = [+h0.toFixed(2), +S.clock.hour.toFixed(2)]; o.pagi = Math.abs(S.clock.hour - 7) < 0.2 && !H38.sleep;
  U.st(0.5, ['KeyD']); o.bangun = !H38.pose;
  return o; })()
"""
JALUR = r"""
(() => { const S = __station, P = S.player, H38 = S.HOME38, A = H38.list.find((h) => h.id === 'apt'), T = H38.list.find((h) => h.id === 'tapak'), U = __r38, o = {};
  o.penanda = S.MAP_MARKS.filter((m) => /rumahmu/.test(m.name)).length;
  H38.cur = null; S.teleport('h38apt'); U.st(0.2); U.st(3, ['KeyW']); o.lobi = U.cur();
  U.put(A, 0, -5, 3.9, -Math.PI / 2); U.st(1.5, ['KeyW']); o.aksiLift = U.act(); if (o.aksiLift === 'h38lift') { S.homeDo('h38lift'); U.st(14); } o.lantai7 = U.cur() + ' y ' + (H38.cur ? +H38.cur.y.toFixed(2) : '-');
  H38.cur = null; S.teleport('h38tapak'); U.st(0.2); U.st(3, ['KeyW']); o.tapak = U.cur();
  const gk0 = T.gK; let k = null; for (const [x, z] of [[8, -2], [7.6, -1.0], [9, -3]]) { U.put(T, 0, x, z); k = U.act(); if (k === 'h38gar') break; }
  if (k === 'h38gar') { S.homeDo('h38gar'); U.st(5); } o.garasi = [k, gk0, +T.gK.toFixed(2)];
  return o; })()
"""
UJI39 = r"""
(() => { const S = __station, H38 = S.HOME38, A = H38.list.find((h) => h.id === 'apt'), T = H38.list.find((h) => h.id === 'tapak'), U = __r38, o = {};
  o.detail = !!(A.det && A.det.length > 5 && T.det && T.det.length > 5);
  U.put(A, 1, 5.6, -4.75); o.rebahan = U.go() === 'h38sofaLie' && H38.pose && H38.pose.kind === 'sofaLie'; U.st(0.5, ['KeyW']); o.bangunSofa = !H38.pose;
  U.put(A, 1, -0.05, 4.6); U.go(); U.st(1); o.uap = !!(A.steam && A.steam.p.visible); U.st(26);
  U.put(A, 1, -0.05, 5.88); U.go(); U.st(1); o.pintuKulkas = !!(A.fridge && A.fridge.k > 0.5); U.st(6); o.kulkasTutup = !!(A.fridge && A.fridge.k < 0.05);
  U.put(A, 1, -1.9, 2.6); o.keran = U.go() === 'h38sink' && A.tap > 0 && !!(A.tapW && A.tapW.p.visible);
  U.put(A, 1, -1.95, 4.25); o.siram = U.go() === 'h38flush' && A.flushT > 0;
  U.put(A, 1, -3.95, 5.5); o.pancuran = U.go() === 'h38shower' && A.showerOn && !!(A.showerW && A.showerW.p.visible); U.go(); o.pancuranMati = !A.showerOn;
  U.put(T, 0, 3.9, -3.6); o.tapakKeran = U.act() === 'h38sink';
  U.put(T, 0, 5.85, -4.5); o.tapakPancuran = U.act() === 'h38shower';
  H38.cur = null; S.teleport('cooper'); U.st(0.3);
  return o; })()
"""
SIMPAN = r"""
(() => { const S = __station, H38 = S.HOME38, A = H38.list.find((h) => h.id === 'apt'), U = __r38, o = {};
  U.put(A, 1, 4, 1); A.lamp = false; A.curtOpen = false; A.foodName = 'mi rebus'; A.food.visible = true;
  const pp = S.PASPOR_LIST.find((x) => x.id === 'rumah'); o.paspor = !!pp && pp.ok();
  const st = document.getElementById('start'), hid = st.hidden; st.hidden = true; S.saveGame(); st.hidden = hid;
  let d = null; try { d = JSON.parse(localStorage.getItem('cooperStation.save')); } catch (e) {}
  o.tersimpan = !!(d && d.home && d.home.in && d.home.in.id === 'apt' && d.home.in.lvi === 1);
  H38.cur = null; S.teleport('cooper'); U.st(0.2); A.lamp = true; A.curtOpen = true; A.foodName = null; A.food.visible = false;
  if (d) { S.loadGame(d); U.st(0.3); }
  o.dimuat = U.cur() === 'apt:1' && Math.abs(S.player.za - A.za - 1) < 0.3 && A.lamp === false && !A.curtOpen && A.foodName === 'mi rebus' && A.food.visible;
  H38.cur = null; S.teleport('cooper'); U.st(0.2);
  return o; })()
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
        await pg.evaluate(ALAT)
        hasil = {}
        n0 = await pg.evaluate('__station.renderer.info.programs.length')
        hasil['dua rumah siap (HOME38.ready)'] = await pg.evaluate('__station.HOME38.ready && __station.HOME38.list.length === 2')
        r = await pg.evaluate(JALUR)
        hasil[f"penanda peta M ({r['penanda']})"] = r['penanda'] == 2
        hasil[f"masuk lobi dari penanda ({r['lobi']})"] = r['lobi'] == 'apt:0'
        hasil[f"lift ke lantai 7 ({r['aksiLift']}, {r['lantai7']})"] = r['lantai7'].startswith('apt:1')
        hasil[f"masuk rumah tapak ({r['tapak']})"] = r['tapak'] == 'tapak:0'
        hasil[f"pintu garasi ({r['garasi']})"] = r['garasi'][0] == 'h38gar' and r['garasi'][2] != r['garasi'][1]
        u = await pg.evaluate(UNIT)
        for k in ['duduk', 'berdiri', 'masak', 'tersaji', 'makan', 'kulkas', 'tirai', 'lampu', 'lampuNyala', 'berbaring', 'pagi', 'bangun']:
            hasil[f"unit: {k}" + (f" (jam {u['tidur']})" if k == 'pagi' else '')] = bool(u.get(k))
        hasil[f"unit: TV 1 -> 2 (kamera luar) -> 3 -> 4 YouTube dengan panel tautan -> mati ({u['tv']})"] = u['tv'] == '1,2k,3,4p,0'
        b39 = await pg.evaluate(UJI39)
        for k, v in b39.items(): hasil[f"tahap 39: {k}"] = bool(v)
        s = await pg.evaluate(SIMPAN)
        for k, v in s.items(): hasil[f"simpan / lanjutkan: {k}"] = bool(v)
        n1 = await pg.evaluate('__station.renderer.info.programs.length')
        hasil[f"program shader {n0} -> {n1} (tanpa program baru)"] = n1 == n0
        for k, v in hasil.items(): print(('OK   ' if v else 'GAGAL'), k)
        print('error:', errs[:10] or 'tidak ada')
        await b.close()

asyncio.run(main())
