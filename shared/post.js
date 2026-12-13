/* shared/post.js: alat post-processing bersama (V0 rencana realisme visual).
   Skrip biasa (bukan modul) agar jalan dari file://, mengisi window.POSTKIT.
   - POSTKIT.wb(kelvin, tint): pengali RGB linear untuk white balance, relatif 6.500 K, luminans tetap.
     6.500 K dan tint 0 = tepat [1, 1, 1] (gambar identik dengan sebelum V0).
   - POSTKIT.dynRes(opt): pengendali resolusi dinamis (skala render naik-turun per langkah mengikuti FPS).
   - 36b / 36c: POSTKIT.gradeLut / gradeMix / gradeDiff / GRADE_NEUTRAL (LUT 3D dari parameter grading), GRADE_GLSL (AgX, lutApply).
   - V5: POSTKIT.halton, POSTKIT.lensDirt(THREE) tekstur noda lensa, POSTKIT.TAA_FS shader resolve TAA (Copper dan Millar).
   Tiap experience tetap memakai kurva ACES dan pipeline post miliknya sendiri (beda kurva = beda tampilan,
   jadi tidak disamakan tanpa diminta). */
(function () {
  'use strict';

  // Suhu warna -> RGB sRGB 0..1 (pendekatan Tanner Helland, 1.000-40.000 K)
  function kelvinRGB(k) {
    const t = Math.min(400, Math.max(10, k / 100));
    let r, g, b;
    if (t <= 66) { r = 255; g = 99.4708025861 * Math.log(t) - 161.1195681661; }
    else { r = 329.698727446 * Math.pow(t - 60, -0.1332047592); g = 288.1221695283 * Math.pow(t - 60, -0.0755148492); }
    if (t >= 66) b = 255; else if (t <= 19) b = 0; else b = 138.5177312231 * Math.log(t - 10) - 305.0447927307;
    const c = (v) => Math.pow(Math.min(255, Math.max(0, v)) / 255, 2.2);   // ke linear
    return [c(r), c(g), c(b)];
  }

  // White balance: kelvin = suhu yang ingin dinetralkan (lebih rendah = gambar lebih dingin), tint + = magenta, - = hijau
  function wb(kelvin, tint) {
    tint = tint || 0;
    if (kelvin === 6500 && tint === 0) return [1, 1, 1];
    const a = kelvinRGB(kelvin), n = kelvinRGB(6500);
    const m = [n[0] / Math.max(a[0], 1e-4), n[1] / Math.max(a[1], 1e-4), n[2] / Math.max(a[2], 1e-4)];
    m[1] *= 1 - tint * 0.1;
    const l = 0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2];         // luminans tetap: hanya warna yang bergeser
    return [m[0] / l, m[1] / l, m[2] / l];
  }

  // Resolusi dinamis: update(dt, fps) dipanggil tiap frame; kembali true bila skala berubah (lalu panggil resize)
  function dynRes(opt) {
    const o = Object.assign({ min: 0.7, max: 1.0, step: 0.1, lowFps: 45, highFps: 57, window: 2.0, on: true }, opt || {});
    const D = { scale: o.max, opt: o, low: 0, high: 0,
      update(dt, fps) {
        if (!o.on) { if (D.scale !== o.max) { D.scale = o.max; return true; } return false; }
        if (fps < o.lowFps) { D.low += dt; D.high = 0; } else if (fps > o.highFps) { D.high += dt; D.low = 0; } else { D.low = D.high = 0; }
        if (D.low >= o.window && D.scale > o.min + 1e-6) { D.scale = Math.max(o.min, +(D.scale - o.step).toFixed(2)); D.low = 0; return true; }
        if (D.high >= o.window && D.scale < o.max - 1e-6) { D.scale = Math.min(o.max, +(D.scale + o.step).toFixed(2)); D.high = 0; return true; }
        return false;
      },
      atMin() { return D.scale <= o.min + 1e-6; },
      reset() { D.scale = o.max; D.low = D.high = 0; } };
    return D;
  }


  // V5: urutan Halton (geser sub-piksel TAA): halton(i, 2) dan halton(i, 3) untuk i = 1..8
  function halton(i, b) { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }

  // V5: noda lensa prosedural (kanal r): gumpalan berminyak, bintik debu, usapan; acak tetap. Dikali bloom lebar di komposit
  function lensDirt(THREE) {
    const S = 512, cv = document.createElement('canvas'); cv.width = cv.height = S;
    const g = cv.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, S, S);
    let sd = 9137; const r = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
    g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 46; i++) {                                      // noda besar
      const x = r() * S, y = r() * S, rad = 18 + r() * 70, a = 0.05 + 0.1 * r();
      const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, `rgba(255,255,255,${a})`); gr.addColorStop(0.6, `rgba(255,255,255,${a * 0.5})`); gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, rad, 0, 6.2832); g.fill();
    }
    for (let i = 0; i < 260; i++) {                                     // debu
      const x = r() * S, y = r() * S, rad = 0.8 + r() * r() * 5, a = 0.12 + 0.45 * r();
      const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, `rgba(255,255,255,${a})`); gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, rad, 0, 6.2832); g.fill();
    }
    g.lineCap = 'round';
    for (let i = 0; i < 7; i++) {                                       // usapan
      const x = r() * S, y = r() * S, a0 = r() * 6.2832, L = 60 + r() * 140;
      g.strokeStyle = `rgba(255,255,255,${0.025 + 0.03 * r()})`; g.lineWidth = 6 + r() * 14;
      g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a0 + 0.6) * L * 0.6, y + Math.sin(a0 + 0.6) * L * 0.6, x + Math.cos(a0) * L, y + Math.sin(a0) * L); g.stroke();
    }
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.NoColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    return tex;
  }

  // V5: shader resolve TAA (fragment, varying vUv). Masukan: tCur (gambar frame ini, sudah tone map, digeser sub-piksel),
  // tHist (riwayat), tDepth (kedalaman frame ini), uProjInv (invers proyeksi bergeser), uCamWorld, uPrevVP (proyeksi x view
  // frame lalu tanpa geser), uTexel, uValid. Proyeksi ulang dari kedalaman terdekat 3x3, riwayat Catmull-Rom, dijepit ke
  // sebaran tetangga di YCoCg, bobot frame baru 0,09-0,3 (naik saat gerak cepat). Keluaran a = luma.
  // 36g (Copper): dengan #define TAA_MASK, tCur.a = 0 untuk objek bergerak (1 diam); topeng dilebarkan 3x3, dibawa di a riwayat,
  // dan membuat jepit lebih ketat (0,75 sigma) serta bobot frame baru 0,5. Tanpa define perilaku sama persis dengan V5.
  const TAA_FS = `
  uniform sampler2D tCur, tHist, tDepth; uniform mat4 uProjInv, uCamWorld, uPrevVP; uniform vec2 uTexel; uniform float uValid;
  varying vec2 vUv;
  vec3 yc(vec3 c) { return vec3(dot(c, vec3(0.25, 0.5, 0.25)), dot(c, vec3(0.5, 0.0, -0.5)), dot(c, vec3(-0.25, 0.5, -0.25))); }
  vec3 rgb(vec3 c) { return vec3(c.x + c.y - c.z, c.x + c.z, c.x - c.y - c.z); }
  #ifdef TAA_UP
  uniform vec2 uTexelH;                                              // 36i (Copper): riwayat seukuran layar, frame kini lebih kecil
  #define HTX uTexelH
  #else
  #define HTX uTexel
  #endif
  vec3 hist(vec2 uv) {                                               // Catmull-Rom 5 sampel bilinear (riwayat tidak kabur)
    vec2 sz = 1.0 / HTX, p = uv * sz, tc = floor(p - 0.5) + 0.5, f = p - tc;
    vec2 w0 = f * (-0.5 + f * (1.0 - 0.5 * f)), w1 = 1.0 + f * f * (-2.5 + 1.5 * f), w2 = f * (0.5 + f * (2.0 - 1.5 * f)), w3 = f * f * (-0.5 + 0.5 * f);
    vec2 w12 = w1 + w2, t0 = (tc - 1.0) * HTX, t3 = (tc + 2.0) * HTX, t12 = (tc + w2 / w12) * HTX;
    vec3 s = textureLod(tHist, vec2(t12.x, t0.y), 0.0).rgb * (w12.x * w0.y) + textureLod(tHist, vec2(t0.x, t12.y), 0.0).rgb * (w0.x * w12.y)
           + textureLod(tHist, t12, 0.0).rgb * (w12.x * w12.y) + textureLod(tHist, vec2(t3.x, t12.y), 0.0).rgb * (w3.x * w12.y)
           + textureLod(tHist, vec2(t12.x, t3.y), 0.0).rgb * (w12.x * w3.y);
    float ws = w12.x * w0.y + w0.x * w12.y + w12.x * w12.y + w3.x * w12.y + w12.x * w3.y;
    return max(s / ws, vec3(0.0));
  }
  void main() {
    vec3 c = textureLod(tCur, vUv, 0.0).rgb, m1 = vec3(0.0), m2 = vec3(0.0);
    float dmin = 2.0, mv = 0.0; vec2 duv = vUv;
    for (int k = 0; k < 9; k++) {
      vec2 o = vec2(float(k - (k / 3) * 3) - 1.0, float(k / 3) - 1.0), uv = vUv + o * uTexel;
      vec4 s4 = textureLod(tCur, uv, 0.0); vec3 s = yc(s4.rgb); m1 += s; m2 += s * s;
      #ifdef TAA_MASK
      mv = max(mv, 1.0 - s4.a);                                      // 36g: a = 0 objek bergerak (mobil, trem), dilebarkan 3x3
      #endif
      float d = textureLod(tDepth, uv, 0.0).r; if (d < dmin) { dmin = d; duv = uv; }   // kedalaman terdekat: tepi objek ikut gerak objek
    }
    vec3 mu = m1 / 9.0, sg = sqrt(max(m2 / 9.0 - mu * mu, vec3(0.0)));
    vec4 v = uProjInv * vec4(duv * 2.0 - 1.0, dmin * 2.0 - 1.0, 1.0); vec3 vp = v.xyz / v.w;
    vec4 wp = dmin >= 0.99999 ? vec4(mat3(uCamWorld) * vp, 0.0) : uCamWorld * vec4(vp, 1.0);   // langit: arah saja
    vec4 pc = uPrevVP * wp;
    vec2 pv = vUv + (pc.xy / max(pc.w, 1e-6) * 0.5 + 0.5 - duv);
    #ifdef TAA_MASK
    float oa = mv;                                                   // keluaran a = topeng gerak (riwayat ikut membawa)
    #else
    float oa = -1.0;
    #endif
    if (uValid < 0.5 || pc.w <= 0.0 || any(lessThan(pv, vec2(0.0))) || any(greaterThan(pv, vec2(1.0)))) { gl_FragColor = vec4(c, oa >= 0.0 ? oa : dot(c, vec3(0.299, 0.587, 0.114))); return; }
    vec3 h = yc(hist(pv)), cy = yc(c);
    #ifdef TAA_MASK
    mv = max(mv, 0.7 * textureLod(tHist, pv, 0.0).a);                // piksel yang baru ditinggal objek bergerak: jejaknya cepat hilang
    #endif
    float kc = mix(1.25, 0.75, mv);
    vec3 lo = mu - kc * sg, hi = mu + kc * sg;                        // jepit riwayat ke kotak sebaran (clip ke arah pusat)
    vec3 e = 0.5 * (hi - lo) + 1e-4, dd = h - 0.5 * (hi + lo), a3 = abs(dd / e);
    float ma = max(a3.x, max(a3.y, a3.z));
    if (ma > 1.0) h = 0.5 * (hi + lo) + dd / ma;
    float sp = length((pv - vUv) / uTexel), al = mix(0.09, 0.3, clamp(sp / 30.0, 0.0, 1.0));   // gerak cepat = riwayat lebih pendek
    al = mix(al, 0.5, mv);                                           // 36g: objek bergerak lebih banyak frame kini
    vec3 o = rgb(mix(h, cy, al));
    gl_FragColor = vec4(o, oa >= 0.0 ? oa : dot(o, vec3(0.299, 0.587, 0.114)));
  }`;


  /* 36b / 36c (Copper tahap 36): grading warna dengan LUT 3D dan kurva AgX.
     gradeLut(P, N, out, z0, z1): isi irisan z0..z1-1 dari LUT RGBA8 N^3 (indeks (z N + y) N + x, masukan sRGB 0..1).
       P = { lift, gamma, gain (rgb), sat, con, sh, hi (rgb, warna bayangan / sorot terang) }; P netral = identitas.
     gradeMix(a, b, k, out): campur dua set parameter. gradeDiff(a, b): selisih terbesar (untuk menunda bangun ulang).
     GRADE_GLSL: uniform tLutA / tLutB (sampler3D), uLutMix, uLutOn, uLutN, uTm (0 ACES, 1 AgX); fungsi agx(), lutApply(). */
  const GRADE_NEUTRAL = { lift: [0, 0, 0], gamma: [1, 1, 1], gain: [1, 1, 1], sat: 1, con: 1, sh: [0, 0, 0], hi: [0, 0, 0] };
  const GKEYS3 = ['lift', 'gamma', 'gain', 'sh', 'hi'], GKEYS1 = ['sat', 'con'];
  function gradeMix(a, b, k, out) {
    out = out || { lift: [0, 0, 0], gamma: [0, 0, 0], gain: [0, 0, 0], sat: 0, con: 0, sh: [0, 0, 0], hi: [0, 0, 0] };
    for (const q of GKEYS3) for (let i = 0; i < 3; i++) out[q][i] = a[q][i] + (b[q][i] - a[q][i]) * k;
    for (const q of GKEYS1) out[q] = a[q] + (b[q] - a[q]) * k;
    return out;
  }
  function gradeDiff(a, b) {
    let d = 0;
    for (const q of GKEYS3) for (let i = 0; i < 3; i++) d = Math.max(d, Math.abs(a[q][i] - b[q][i]));
    for (const q of GKEYS1) d = Math.max(d, Math.abs(a[q] - b[q]));
    return d;
  }
  function gradeLut(P, N, out, z0, z1) {
    const ig = P.gamma.map((g) => 1 / Math.max(g, 0.05)), c = [0, 0, 0];
    for (let z = z0; z < z1; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      c[0] = x / (N - 1); c[1] = y / (N - 1); c[2] = z / (N - 1);
      for (let i = 0; i < 3; i++) {
        const v = c[i] * P.gain[i] + P.lift[i] * (1 - c[i]);
        c[i] = Math.pow(Math.max(v, 0), ig[i]);
      }
      const l = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2], ls = (1 - l) * (1 - l), lh = l * l;
      for (let i = 0; i < 3; i++) {
        let v = l + (c[i] - l) * P.sat;
        v = (v - 0.45) * P.con + 0.45;
        v += P.sh[i] * ls + P.hi[i] * lh;
        c[i] = v;
      }
      const o = ((z * N + y) * N + x) * 4;
      out[o] = Math.round(255 * Math.min(1, Math.max(0, c[0])));
      out[o + 1] = Math.round(255 * Math.min(1, Math.max(0, c[1])));
      out[o + 2] = Math.round(255 * Math.min(1, Math.max(0, c[2])));
      out[o + 3] = 255;
    }
  }
  const GRADE_GLSL = `
  uniform sampler3D tLutA, tLutB; uniform float uLutMix, uLutOn, uLutN, uTm;
  vec3 agxContrast(vec3 x) { vec3 x2 = x * x, x4 = x2 * x2;
    return 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + 0.4298 * x2 + 0.1191 * x - 0.00232; }
  vec3 agx(vec3 v) {                                               // AgX (pendekatan polinom B. Wrensch); keluaran linear 0..1
    const mat3 mi = mat3(0.842479062253094, 0.0423282422610123, 0.0423756549057051, 0.0784335999999992, 0.878468636469772, 0.0784336,
      0.0792237451477643, 0.0791661274605434, 0.879142973793104);
    const mat3 mo = mat3(1.19687900512017, -0.0528968517574562, -0.0529716355144438, -0.0980208811401368, 1.15190312990417, -0.0980434501171241,
      -0.0990297440797205, -0.0989611768448433, 1.15107367264116);
    const float lo = -12.47393, hi = 4.026069;
    v = mi * max(v * 1.1, vec3(0.0));
    v = clamp(log2(max(v, vec3(1e-10))), lo, hi);                    // log2 hanya bilangan positif (aman di M1)
    v = pow(max(agxContrast((v - lo) / (hi - lo)), vec3(0.0)), vec3(1.35));   // look "punchy": abu-abu tengah setara ACES
    v = mo * v;
    return clamp(pow(max(v, vec3(0.0)), vec3(2.2)), 0.0, 1.0);       // pow dari bilangan >= 0
  }
  vec3 lutApply(vec3 c) {                                          // c = sRGB 0..1
    if (uLutOn < 0.5) return c;
    vec3 u = clamp(c, 0.0, 1.0) * ((uLutN - 1.0) / uLutN) + 0.5 / uLutN;
    vec3 a = texture(tLutA, u).rgb;
    return uLutMix > 0.001 ? mix(a, texture(tLutB, u).rgb, uLutMix) : a;
  }`;

  window.POSTKIT = { kelvinRGB, wb, dynRes, halton, lensDirt, TAA_FS, GRADE_NEUTRAL, gradeMix, gradeDiff, gradeLut, GRADE_GLSL };
})();
