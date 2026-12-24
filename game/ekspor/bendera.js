// Bendera terminal dan umbul-umbul tiang lampu: s, za, tinggi, arah, lebar, tinggi kain, desain, jenis. Hasil: ../godot/data/bendera.bin (float32)
const ev=window.__ev, g=ev('VIBE').flags.geometry, a=g.attributes.aF.array, b=g.attributes.aG.array, n=g.instanceCount, o=new Float32Array(n*8);
for(let i=0;i<n;i++){ for(let j=0;j<4;j++){ o[i*8+j]=a[i*4+j]; o[i*8+4+j]=b[i*4+j]; } }
await fetch('/save?name=bendera.bin',{method:'POST',body:o.buffer}); return {n};
