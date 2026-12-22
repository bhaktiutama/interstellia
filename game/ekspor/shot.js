// SPOT, NAME, HOUR diisi dari luar
const ev=window.__ev; window.requestAnimationFrame=()=>0;
document.querySelectorAll('body > *').forEach(e=>{ if(e.id!=='view'&&e.tagName!=='SCRIPT') e.style.visibility='hidden'; });
ev('startEl').hidden=true; ev('PRESET').auto=false; ev('applyPreset')(PRE);
const clock=ev('clock'); clock.hour=HOUR; ev('teleport')(SPOT);
let t=performance.now(); ev('last='+t); const f=ev('frame');
for(let i=0;i<N-1;i++){ t+=50; f(t); }
const png=await new Promise(r=>{ window.__captureCb=r; f(t+50); });
const b=await (await fetch(png)).arrayBuffer(); await fetch('/save?name='+NAME,{method:'POST',body:b});
const p=ev('player'); return {ms:performance.now()-t, theta:p.theta, za:p.za, h:p.h, hd:p.heading, pt:p.pitch, hour:clock.hour, err:document.getElementById('err').innerText.slice(0,300)};
