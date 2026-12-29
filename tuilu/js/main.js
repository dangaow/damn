'use strict';
const OUT = document.getElementById('cv'), ox = OUT.getContext('2d'), LAY = document.createElement('canvas'); LAY.width = PW; LAY.height = PH; OUT.width = PW; OUT.height = PH; const lx = LAY.getContext('2d');
const EXPORT = new URLSearchParams(location.search).has('export');
function layer(t, e) { lx.setTransform(RS, 0, 0, RS, 0, 0); lx.globalAlpha = 1; lx.clearRect(0, 0, W, H); yard(lx, t, e); row(lx, t, e); signs(lx, t, e); thread(lx, t, e); overWater(lx, t, e); bits(lx, t, e); title(lx, t); }
// 后窗：圆角黑框。冲出隧道、升到半空的时候，框退到画面外（k = 1）
function windowFrame(g, t, k) {
  if (k > .98) return; const m = 1 + k * .14; g.save(); g.translate(W / 2, H / 2 + Math.sin(t * 7.8) * 1.2); g.scale(m, m); g.translate(-W / 2, -H / 2); g.fillStyle = '#020303'; g.beginPath(); g.rect(-400, -400, W + 800, H + 800); g.roundRect(58, 46, W - 116, H - 92, 74); g.fill('evenodd');
  g.strokeStyle = 'rgba(150,170,160,.13)'; g.lineWidth = 3; g.beginPath(); g.roundRect(58, 46, W - 116, H - 92, 74); g.stroke(); g.restore();
}
const FLASH = [[T.cho1, .55, '255,244,225'], [T.v2, .5, '170,200,255'], [LT(LI('唯一出口')), .35, '120,255,180'], [LT(LI('走过了多少')), .3, '255,220,235'], [LT(LI('梦里回到')), .55, '255,215,150'], [T.cho2, .3, '255,210,150']];
function render(t, n = 1) {
  let e; decals(t);
  for (let k = 0; k < n; k++) { const ts = n > 1 ? t + ((k + .5) / n - .5) * .5 / 30 : t; e = env(ts); e.M = camMat(e); layer(e.t, e); GLX.scene(LAY, e.t, e, 1 / n, k === 0); }
  const kick = e.hit || 0, up = seg(t, 70.4, 76) * (t < T.cho1 ? 1 : 0), view = GLX.post(t, seg(t, 0, 3) * (1 - seg(t, 194, 197)), Math.max(.30 * kick, up * .9, .8 * win(t, T.cho1, T.cho1 + .9, .02, .8)));
  ox.setTransform(RS, 0, 0, RS, 0, 0); ox.globalAlpha = 1;
  if (e.photo > .01) {                                                                 // 锁在心里面：眼前的一切缩成一张照片
    const k = e.photo, sc = lerp(1, .50, k), r = -.07 * k, m = 34 * k; ox.fillStyle = '#03061a'; ox.fillRect(0, 0, W, H); ox.save(); ox.translate(W / 2, H * lerp(.5, .46, k)); ox.rotate(r); ox.fillStyle = `rgba(236,234,226,${k})`; ox.shadowColor = 'rgba(0,0,0,.6)'; ox.shadowBlur = 50 * RS; ox.fillRect(-W / 2 * sc - m, -H / 2 * sc - m, W * sc + 2 * m, H * sc + m * 5); ox.shadowBlur = 0; ox.drawImage(view, -W / 2 * sc, -H / 2 * sc, W * sc, H * sc); ox.restore();
  } else { ox.drawImage(view, 0, 0, W, H); windowFrame(ox, t, Math.max(e.frame, kick * .10)); }
  for (const [ft, a, c] of FLASH) if (t >= ft && t < ft + .5) { ox.fillStyle = `rgba(${c},${a * Math.pow(1 - (t - ft) / .5, 2)})`; ox.fillRect(0, 0, W, H); }
  subtitle(ox, t);
}
const ready = Promise.all(['900 20px "Noto Serif SC"', '400 20px "Noto Serif SC"', '900 20px "Noto Sans SC"', '20px "Space Mono"'].map(f => document.fonts.load(f, '退A')));
let ok = false; ready.then(() => ok = true);
window.__ready = () => ok; window.__info = () => ({ duration: D.duration, title: D.title });
window.__frame = (t, n = 3, png = false) => { render(t, n); return OUT.toDataURL(png ? 'image/png' : 'image/jpeg', .93); };
if (!EXPORT) { const au = document.getElementById('au'), loop = () => { render(au.currentTime); if (!au.paused) requestAnimationFrame(loop); };
  au.onplay = loop; au.onseeked = loop; OUT.onclick = () => au.paused ? au.play() : au.pause();
  addEventListener('keydown', e => { if (e.code === 'Space') { e.preventDefault(); OUT.onclick(); } if (e.key === 'ArrowLeft') au.currentTime -= 5; if (e.key === 'ArrowRight') au.currentTime += 5; }); ready.then(loop); }
