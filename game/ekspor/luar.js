// Tata letak utilitas luar lambung, dijalankan langsung dari kode versi web (blok X1c) supaya sama persis.
// node luar.js -> ../godot/data/luar.json : seg (16 tipe segmen), rel, rangka, sirip, crawler, dan daftar benda per kelompok.
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../../experiences/cooper-station/index.html'), 'utf8');
const potong = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); if (i < 0 || j < 0) throw new Error('tak ketemu: ' + a); return src.slice(i, j); };
const segm = potong("  let sd = 70113;", "const HULLX_FS").replace(/}\s*$/, '');
let gen = potong("  let sd = 90421;", "  // --- bangun mesh (satu draw call per bentuk) ---");
gen = gen.replace("const P = (list, th, za, lift, sx, sy, sz, hex) =>", "const P = (list, th, za, lift, sx, sy, sz, hex) => list.push([JENIS, th, za, lift, sx, sy, sz, hex]) ||");
gen = gen.replace("const kind = r();", "const kind = r(); JENIS = kind < 0.3 ? 'tangki' : kind < 0.5 ? 'radiator' : kind < 0.78 ? 'pompa' : kind < 0.88 ? 'palka' : 'tiang'; NO++;");
gen = gen.replace("  // rak pipa keliling", "  JENIS = 'rak';\n  // rak pipa keliling").replace("  const DENS =", "  JENIS = 'modul';\n  const DENS =")
  .replace("for (let i = 0; i < 260; i++) {", "JENIS = 'tutup'; for (let i = 0; i < 260; i++) {").replace("for (let i = 0; i < 90; i++) {", "JENIS = 'tangki2'; for (let i = 0; i < 90; i++) {")
  .replace("for (let i = 0; i < 12; i++) {", "JENIS = 'tiang2'; for (let i = 0; i < 12; i++) {").replace("for (let zh = HULL.hoopEvery;", "JENIS = 'rcs'; for (let zh = HULL.hoopEvery;");
const kode = `
const TAU = Math.PI * 2, CONFIG = { R: 1000, L: 8000 }, HALF_L = 4000, WIN = { theta: Math.PI, width: 30 };
const HULL = { t: 80, slotOuter: 88, collarT: 18, collarOut: 22, rails: 24, hoopEvery: 500 }, R_OUT = 1080;
const UTIL = { za0: 6400, za1: 6900 }, HX = { on: true, seg: [], lists: {} };
let JENIS = '', NO = 0;
{ ${segm} }
const nearSlot = (th) => Math.abs(((th - WIN.theta + Math.PI) % TAU + TAU) % TAU - Math.PI) < (HULL.slotOuter / 2 + 25) / R_OUT;
{ ${gen} }
return { HX };`;
const { HX } = new Function(kode)();
const f = (x) => typeof x === 'number' ? Math.round(x * 1e5) / 1e5 : x;
const L = {}; let n = 0;
for (const k in HX.lists) { L[k] = HX.lists[k].map((q) => { n++; return q.map(f); }); }
const hit = {}; for (const k in L) for (const q of L[k]) { const a = k + ' ' + q[0]; hit[a] = (hit[a] || 0) + 1; }
console.log(HX.seg.join(','), n, hit);
fs.writeFileSync(path.join(__dirname, '../godot/data/luar.json'), JSON.stringify({ seg: HX.seg, benda: L }));
