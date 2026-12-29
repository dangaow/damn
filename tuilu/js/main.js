'use strict';
const OUT = document.getElementById('cv'), ox = OUT.getContext('2d'), LAY = document.createElement('canvas'); LAY.width = PW; LAY.height = PH; OUT.width = PW; OUT.height = PH; const lx = LAY.getContext('2d');
const EXPORT = new URLSearchParams(location.search).has('export');
function layer(t, e) { lx.setTransform(RS, 0, 0, RS, 0, 0); lx.globalAlpha = 1; lx.clearRect(0, 0, W, H); yard(lx, t, e); row(lx, t, e); signs(lx, t, e); thread(lx, t, e); words(lx, t, e); title(lx, t); }
// 后窗：圆角黑框 + 一点玻璃反光
function windowFrame(g, t) {
  const j = Math.sin(t * 7.8) * 1.2; g.save(); g.translate(0, j); g.fillStyle = '#020303'; g.beginPath(); g.rect(-20, -20, W + 40, H + 40); g.roundRect(58, 46, W - 116, H - 92, 74); g.fill('evenodd');
  g.strokeStyle = 'rgba(150,170,160,.13)'; g.lineWidth = 3; g.beginPath(); g.roundRect(58, 46, W - 116, H - 92, 74); g.stroke(); g.restore();
}
function render(t, n = 1) {
  for (let k = 0; k < n; k++) { const ts = n > 1 ? t + ((k + .5) / n - .5) * .5 / 30 : t, e = env(ts); layer(ts, e); const s = e.sway; GLX.scene(LAY, ts, e, 1 / n, k === 0, [s * (.0025 * Math.sin(ts * 3.9) + .0012 * Math.sin(ts * 7.3)), s * .003 * Math.sin(ts * 7.85)]); }
  ox.setTransform(RS, 0, 0, RS, 0, 0); ox.drawImage(GLX.post(t, seg(t, 0, 3) * (1 - seg(t, 194, 197))), 0, 0, W, H); windowFrame(ox, t); subtitle(ox, t);
}
const ready = Promise.all(['900 20px "Noto Serif SC"', '400 20px "Noto Serif SC"', '900 20px "Noto Sans SC"', '20px "Space Mono"'].map(f => document.fonts.load(f, '退A')));
let ok = false; ready.then(() => ok = true);
window.__ready = () => ok; window.__info = () => ({ duration: D.duration, title: D.title });
window.__frame = (t, n = 3, png = false) => { render(t, n); return OUT.toDataURL(png ? 'image/png' : 'image/jpeg', .93); };
if (!EXPORT) { const au = document.getElementById('au'), loop = () => { render(au.currentTime); if (!au.paused) requestAnimationFrame(loop); };
  au.onplay = loop; au.onseeked = loop; OUT.onclick = () => au.paused ? au.play() : au.pause();
  addEventListener('keydown', e => { if (e.code === 'Space') { e.preventDefault(); OUT.onclick(); } if (e.key === 'ArrowLeft') au.currentTime -= 5; if (e.key === 'ArrowRight') au.currentTime += 5; }); ready.then(loop); }
