"""Uji 41d (Copper Corn Station): ATURAN KACA DARI DALAM. Kaca yang dilihat pemain dari dalam kendaraan, lift, kabin, atau rumah
tidak boleh memantulkan silinder (specMat glass = 1 memantulkan farEnv = daratan seberang dan menjadi pekat saat dilihat miring).
Masalah ini sudah berulang (kaca rumah Cooper 21b, trem 29e, kendaraan 37, Skytrain 41), jadi uji ini gagal bila terulang.

Diperiksa:
1. Statis: semua mesh transparan di kelompok yang bisa dimasuki pemain (semua jalur RAIL37: gerbong, stasiun, lift, kapsul; bus 38;
   rumah pemain 38) tidak memakai glass = 1; semua bahan viewGlass tanpa specMat; kaca Skytrain memakai viewGlass.
   Uji ini hanya membaca: kaca gedung, stasiun, lift, bus, dan rumah tidak diubah oleh aturan ini.
2. Render: kaca jendela Skytrain dirender sendirian dari dalam gerbong (tegak lurus dan miring sekitar 80 derajat) di atas latar
   hitam lalu putih. Alfa median <= 0,4 (luar terlihat) dan cahaya tambahan (pantulan) median <= 0,08, siang dan malam.
3. Tidak ada error konsol (termasuk penjaga specMat yang menolak viewGlass + glass bukan 2), tanpa nilai tidak valid.
Pakai: python tools/uji_kaca_dalam.py   (butuh: pip install playwright && playwright install chromium; CHROMIUM / THREE_LOCAL opsional)"""
import asyncio, os, pathlib
from playwright.async_api import async_playwright

UJI = r"""
(async () => {
  const S = window.__station, R = S.R37, out = {}, wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const THREE = await import('https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.module.js');
  // 1. statis
  const roots = [];
  const addO = (v) => { if (v && v.isObject3D) roots.push(v); else if (Array.isArray(v)) v.forEach((x) => { if (x && x.isObject3D) roots.push(x); }); };
  for (const L of Object.values(R.lines || {})) for (const v of Object.values(L)) addO(v);
  if (S.BUS38 && S.BUS38.G) roots.push(S.BUS38.G);
  if (S.HOME38 && S.HOME38.list) for (const H of S.HOME38.list) addO(H.G);
  const bad = new Set(); let nGlass = 0, nView = 0;
  for (const r of roots) r.traverse((o) => { if (!o.isMesh) return; for (const m of [].concat(o.material)) {
    if (!m || !m.transparent) continue; nGlass++; const sp = m.userData.spec;
    if (m.userData.viewGlass) nView++;
    if (sp && sp.glass && sp.glass !== 2 && sp.glass !== 3) bad.add((m.name || m.type) + ' di ' + (o.name || r.name || 'grup'));
  } });
  out[`kelompok dalam: ${roots.length} grup, ${nGlass} mesh transparan, ${nView} viewGlass, tanpa kaca pemantul silinder (${[...bad].slice(0, 4).join('; ') || 'tidak ada'})`] = roots.length > 5 && nView > 0 && bad.size === 0;
  let viewSpec = 0; S.renderer.domElement && roots[0].parent.traverse((o) => { if (o.isMesh) for (const m of [].concat(o.material)) if (m && m.userData.viewGlass && m.userData.spec) viewSpec++; });
  out[`bahan viewGlass tanpa specMat (${viewSpec} melanggar)`] = viewSpec === 0;
  const L = R.lines.sx, GS = []; L.TG.traverse((o) => { if (o.isMesh && o.material.name === 'kacaSkytrain') GS.push(o); }); const G = GS[0];
  out[`kaca Skytrain memakai viewGlass (${GS.length} mesh)`] = GS.length > 0 && GS.every((g) => g.material.userData.viewGlass);
  // 2. render dari dalam gerbong
  if (G) {
    L.TG.updateMatrixWorld(true);
    const M = G.matrixWorld, at = (x, y, z) => new THREE.Vector3(x, y, z).applyMatrix4(M);
    const W = 160, H = 160, rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType });
    const sc = new THREE.Scene(); for (const g of GS) { const one = new THREE.Mesh(g.geometry, g.material); one.matrixAutoUpdate = false; one.matrix.copy(g.matrixWorld); one.frustumCulled = false; sc.add(one); }
    const cam = new THREE.PerspectiveCamera(30, 1, 0.05, 200); cam.up.copy(at(0, 1, 0).sub(at(0, 0, 0)).normalize()); const bb = new THREE.Box3(); for (const g of GS) { g.geometry.computeBoundingBox(); bb.union(g.geometry.boundingBox); }
    const shoot = (bg) => { sc.background = new THREE.Color(bg, bg, bg); S.renderer.setRenderTarget(rt); S.renderer.clear(); S.renderer.render(sc, cam); S.renderer.setRenderTarget(null);
      const px = new Float32Array(W * H * 4); S.renderer.readRenderTargetPixels(rt, 0, 0, W, H, px); return px; };
    const pct = (a, q) => { if (!a.length) return NaN; const b = [...a].sort((x, y) => x - y); return b[Math.floor((b.length - 1) * q)]; };
    const view = (from, to) => { cam.position.copy(from); cam.lookAt(to); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
      const B = shoot(0), Wt = shoot(1), al = [], add = []; let nan = 0;
      for (let i = 0; i < B.length; i += 4) { for (let k = 0; k < 3; k++) if (!Number.isFinite(B[i + k]) || !Number.isFinite(Wt[i + k])) nan++;
        const a = 1 - ((Wt[i] - B[i]) + (Wt[i + 1] - B[i + 1]) + (Wt[i + 2] - B[i + 2])) / 3;
        if (a < 1e-4 && B[i] + B[i + 1] + B[i + 2] < 1e-5) continue; al.push(a); add.push((B[i] + B[i + 1] + B[i + 2]) / 3); }
      return { n: al.length, nan, a: pct(al, 0.5), add: pct(add, 0.5) }; };
    const zc = L.carZ ? L.carZ[1] : 0; out[`kotak kaca x ${bb.min.x.toFixed(2)}..${bb.max.x.toFixed(2)}, y ${bb.min.y.toFixed(2)}..${bb.max.y.toFixed(2)}, z ${bb.min.z.toFixed(1)}..${bb.max.z.toFixed(1)}, zc ${zc}`] = true;
    for (const [nm, hr] of [['siang', 11], ['malam', 22]]) {
      S.clock.hour = hr; await wait(1500);
      const v = { 'tegak lurus': view(at(0.2, 1.75, zc + 2.2), at(1.45, 1.75, zc + 2.2)), 'miring 80 derajat': view(at(-0.6, 1.75, zc - 4), at(1.45, 1.75, zc + 7.5)) };
      for (const [k, r] of Object.entries(v)) out[`${nm}, ${k}: ${r.n} piksel, alfa ${r.a.toFixed(3)} (<= 0,4), pantulan ${r.add.toFixed(3)} (<= 0,08), tidak valid ${r.nan}`] = r.n > 200 && r.a <= 0.4 && r.add <= 0.08 && r.nan === 0;
    }
  }
  return out;
})()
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
        hasil = await pg.evaluate(UJI)
        hasil['tanpa error konsol (termasuk penjaga specMat viewGlass)'] = not errs
        for k, v in hasil.items(): print(('OK   ' if v else 'GAGAL'), k)
        print('error:', errs[:10] or 'tidak ada')
        await b.close()
        if not all(hasil.values()): raise SystemExit(1)

asyncio.run(main())
