'use strict';
const OUT = document.getElementById('cv'), ox = OUT.getContext('2d'), LAY = document.createElement('canvas'); LAY.width = PW; LAY.height = PH; OUT.width = PW; OUT.height = PH; const lx = LAY.getContext('2d');
const EXPORT = new URLSearchParams(location.search).has('export');
function render(t, n = 1) {
  decals(t); let e; for (let k = 0; k < n; k++) { const ts = n > 1 ? t + ((k + .5) / n - .5) * .5 / 60 : t; e = env(ts); lx.setTransform(RS, 0, 0, RS, 0, 0); lx.clearRect(0, 0, W, H); bits(lx, ts, e); GLX.scene(LAY, ts, e, 1 / n, k === 0); }
  const view = GLX.post(t, 1, .10 * e.hit); ox.setTransform(RS, 0, 0, RS, 0, 0); ox.drawImage(view, 0, 0, W, H); subtitle(ox, t);
}
const ready = Promise.all(['900 20px "Noto Serif SC"', '400 20px "Noto Serif SC"'].map(f => document.fonts.load(f, '枷锁'))); let ok = false; ready.then(() => ok = true);
window.__ready = () => ok; window.__info = () => ({ duration: D.duration, title: D.title });
window.__frame = (t, n = 3, png = false) => { render(t, n); return OUT.toDataURL(png ? 'image/png' : 'image/jpeg', .98); };
if (!EXPORT) { const au = document.getElementById('au'), loop = () => { render(au.currentTime); if (!au.paused) requestAnimationFrame(loop); }; au.onplay = loop; au.onseeked = loop; OUT.onclick = () => au.paused ? au.play() : au.pause(); ready.then(loop); }
