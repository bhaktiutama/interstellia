// Peta jarak ke jalur kerikil taman (PATHSDF web, 3.142 x 1.650 R8, 2 m per piksel, < 128 = di dalam jalur), dari halaman web yang berjalan ke out/pathsdf.bin.
// Disimpan ke game sebagai game/godot/data/jalur.bin (gzip).
const Y = __ev('PATHSDF'); await fetch('/save?name=pathsdf.bin', { method: 'POST', body: Y.data });
return { w: Y.W, h: Y.H };
