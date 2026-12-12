/* =====================================================================
   PADKIT (tahap 35g): gamepad bersama untuk semua experience.
   Skrip biasa (bukan modul) agar jalan dari file://, mengisi window.PADKIT. Tanpa three.js.
   - Membaca navigator.getGamepads() dengan pemetaan standar W3C (Xbox / PlayStation di Chrome dan Edge).
   - Zona mati radial pada kedua stik, nilai stik 0..1 setelah zona mati.
   - Tepi tombol per poll: down (ditahan), pressed (baru ditekan), released (baru dilepas).
   - Getar lewat vibrationActuator (dual-rumble); diam saja bila perangkat / peramban tidak mendukung.
   Experience memanggil PADKIT.poll(now) sekali per frame lalu memetakan sendiri ke input-nya.
   ===================================================================== */
(function () {
  'use strict';
  const B = { A: 0, B: 1, X: 2, Y: 3, LB: 4, RB: 5, LT: 6, RT: 7, BACK: 8, START: 9, LS: 10, RS: 11, UP: 12, DOWN: 13, LEFT: 14, RIGHT: 15, HOME: 16 };
  const N = 17;
  const K = {
    B, on: true, dead: 0.15, connected: false, id: '', pad: null, lastUse: -1e9,
    axes: [0, 0, 0, 0],                       // stik kiri x, y; stik kanan x, y (y positif = ke bawah)
    btn: new Float32Array(N),                 // nilai analog tombol (pemicu LT / RT 0..1)
    down: new Uint8Array(N), pressed: new Uint8Array(N), released: new Uint8Array(N),
  };
  function dz(x, y, d) {                      // zona mati radial: arah tetap, besaran diskalakan ulang 0..1
    const m = Math.hypot(x, y);
    if (!(m > d)) return [0, 0];
    const k = Math.min(1, (m - d) / (1 - d)) / m;
    return [x * k, y * k];
  }
  function pick() {
    const list = navigator.getGamepads ? navigator.getGamepads() : [];
    let p = null;
    for (const g of list || []) {
      if (!g || !g.connected) continue;
      if (g.mapping === 'standard') return g;
      if (!p) p = g;
    }
    return p;
  }
  K.poll = function (now) {
    K.pressed.fill(0); K.released.fill(0);
    const p = K.on ? pick() : null;
    K.pad = p; K.connected = !!p;
    if (!p) {                                 // lepas semua yang masih ditahan
      for (let i = 0; i < N; i++) { if (K.down[i]) K.released[i] = 1; K.down[i] = 0; K.btn[i] = 0; }
      K.axes[0] = K.axes[1] = K.axes[2] = K.axes[3] = 0;
      return false;
    }
    K.id = p.id;
    const a = p.axes || [];
    const [lx, ly] = dz(+a[0] || 0, +a[1] || 0, K.dead), [rx, ry] = dz(+a[2] || 0, +a[3] || 0, K.dead);
    K.axes[0] = lx; K.axes[1] = ly; K.axes[2] = rx; K.axes[3] = ry;
    let used = lx || ly || rx || ry;
    for (let i = 0; i < N; i++) {
      const b = p.buttons && p.buttons[i];
      const v = b ? (typeof b === 'object' ? (b.value || (b.pressed ? 1 : 0)) : +b) : 0;
      K.btn[i] = v;
      const d = v > 0.5 ? 1 : 0;
      if (d && !K.down[i]) K.pressed[i] = 1;
      if (!d && K.down[i]) K.released[i] = 1;
      K.down[i] = d;
      if (v > 0.1) used = true;
    }
    if (used) K.lastUse = now;
    return true;
  };
  K.rumble = function (strong, weak, ms) {   // strong / weak 0..1, ms durasi
    const a = K.pad && K.pad.vibrationActuator;
    if (!a || !K.on) return;
    try {
      if (a.playEffect) { const r = a.playEffect('dual-rumble', { startDelay: 0, duration: ms, strongMagnitude: Math.min(1, strong), weakMagnitude: Math.min(1, weak) }); if (r && r.catch) r.catch(() => {}); }
      else if (a.pulse) a.pulse(Math.max(strong, weak), ms);
    } catch (e) { /* perangkat tanpa getar */ }
  };
  window.addEventListener('gamepadconnected', (e) => { K.connected = true; if (K.onConnect) K.onConnect(e.gamepad); });
  window.addEventListener('gamepaddisconnected', () => { if (!pick()) K.connected = false; });
  window.PADKIT = K;
})();
