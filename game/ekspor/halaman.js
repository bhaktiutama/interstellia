// Masker halaman 1 m per piksel (YARDM: r = beton pelataran dan teras, g = aspal parkir), dari halaman web yang berjalan ke out/yardm.bin (6.284 x 2.224 RG8, za mulai 261).
// Disimpan ke game sebagai game/godot/data/halaman.bin (gzip).
const Y = __ev('YARDM'), t = Y.tex.image; await fetch('/save?name=yardm.bin', { method: 'POST', body: t.data });
return { w: t.width, h: t.height, z: [Y.z.x, Y.z.y] };
