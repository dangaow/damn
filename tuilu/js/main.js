'use strict';
const OUT = document.getElementById('cv'), ox = OUT.getContext('2d'), LAY = document.createElement('canvas'); LAY.width = PW; LAY.height = PH; OUT.width = PW; OUT.height = PH; const lx = LAY.getContext('2d');
const EXPORT = new URLSearchParams(location.search).has('export');
function layer(t, e) { lx.setTransform(RS, 0, 0, RS, 0, 0); lx.globalAlpha = 1; lx.clearRect(0, 0, W, H); yard(lx, t, e); row(lx, t, e); signs(lx, t, e); thread(lx, t, e); poles(lx, t, e); overWater(lx, t, e); bits(lx, t, e); title(lx, t); }
// 后窗：圆角黑框。冲出隧道、不在车上的场景，框退到画面外（k = 1）
function windowFrame(g, t, k) {
  if (k > .98) return; const m = 1 + k * .14; g.save(); g.translate(W / 2, H / 2); g.scale(m, m); g.translate(-W / 2, -H / 2); g.fillStyle = '#020303'; g.beginPath(); g.rect(-400, -400, W + 800, H + 800); g.roundRect(58, 46, W - 116, H - 92, 74); g.fill('evenodd');
  g.strokeStyle = 'rgba(150,170,160,.13)'; g.lineWidth = 3; g.beginPath(); g.roundRect(58, 46, W - 116, H - 92, 74); g.stroke(); g.restore();
}
const FLASH = [[T.cho1, .55, '255,244,225'], [T.v2, .5, '170,200,255'], [LT(LI('走过了多少')), .3, '255,220,235'], [LT(LI('梦里回到')), .55, '255,215,150'], [T.cho2, .3, '255,210,150']];
function render(t, n = 1) {
  let e, un; const s = shotAt(t); if (!s) decals(t);
  if (s && s[2] === 'bridge') n = Math.max(n, n > 1 ? 6 : 1);                                // 冲得快，多采几次样，不出重影
  for (let k = 0; k < n; k++) {
    let ts = n > 1 ? t + ((k + .5) / n - .5) * .5 / 30 : t;
    if (s) { ts = clamp(ts, s[0], s[1] - 1e-3); lx.setTransform(RS, 0, 0, RS, 0, 0); lx.globalAlpha = 1; lx.clearRect(0, 0, W, H); un = SHOT[s[2]](lx, ts, s); e = { t: ts, frame: 1 }; }
    else { e = env(ts); e.M = camMat(e); layer(e.t, e); }
    GLX.scene(LAY, ts, e, 1 / n, k === 0, s && s[2], un);
  }
  const up = seg(t, 70.4, 76) * (t < T.cho1 ? 1 : 0), view = GLX.post(t, seg(t, 0, 3) * (1 - seg(t, 194, 197)), Math.max(up * .9, .8 * win(t, T.cho1, T.cho1 + .9, .02, .8)));
  ox.setTransform(RS, 0, 0, RS, 0, 0); ox.globalAlpha = 1; ox.drawImage(view, 0, 0, W, H); windowFrame(ox, t, e.frame);
  for (const [ft, a, c] of FLASH) if (t >= ft && t < ft + .5) { ox.fillStyle = `rgba(${c},${a * Math.pow(1 - (t - ft) / .5, 2)})`; ox.fillRect(0, 0, W, H); }
  subtitle(ox, t);
}
const ready = Promise.all(['900 20px "Noto Serif SC"', '400 20px "Noto Serif SC"', '900 20px "Noto Sans SC"', '20px "Space Mono"'].map(f => document.fonts.load(f, '退A')));
let ok = false; ready.then(() => ok = true);
window.__ready = () => ok; window.__info = () => ({ duration: D.duration, title: D.title });
window.__frame = (t, n = 3, png = false) => { render(t, n); return OUT.toDataURL(png ? 'image/png' : 'image/jpeg', .98); };
if (!EXPORT) { const au = document.getElementById('au'), loop = () => { render(au.currentTime); if (!au.paused) requestAnimationFrame(loop); };
  au.onplay = loop; au.onseeked = loop; OUT.onclick = () => au.paused ? au.play() : au.pause();
  addEventListener('keydown', e => { if (e.code === 'Space') { e.preventDefault(); OUT.onclick(); } if (e.key === 'ArrowLeft') au.currentTime -= 5; if (e.key === 'ArrowRight') au.currentTime += 5; }); ready.then(loop); }
