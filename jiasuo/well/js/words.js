'use strict';
// 唱出口的字漆在经过的井壁上：右壁竖着站，下壁躺着。贴图是一条 48 米长、首尾相接的带子：左半 = 下壁，右半 = 右壁
const LEN = 48, DEC = document.createElement('canvas'); DEC.width = 2048; DEC.height = 8192; const dg = DEC.getContext('2d'), PPM = DEC.height / LEN, CX = 1024 / (2 * GEO.X), CY = 1024 / (2 * GEO.Y);
const FLOOR = ['没办法', '全部都', '即使我', '你终于']; const Z0 = { wall: 3.7, floor: 4.3 };
const WORDS = []; D.lyrics.forEach((l, li) => { const st = FLOOR.some(s => l.text.startsWith(s)) ? 'floor' : 'wall'; l.words.forEach((o, i) => { const nx = l.words[i + 1]?.t ?? o.t + .30; WORDS.push({ c: o.c, t: o.t, li, st, s: sink(o.t), sp: Math.abs(sink(nx) - sink(o.t)) }); }); });
// 每个字至少留 1.25 米，挤的地方往后让
for (let i = 0; i < WORDS.length; i++) { const o = WORDS[i], p = WORDS[i - 1]; o.h = Z0[o.st] - o.s; o.len = clamp(o.sp, 1.15, 2.3); if (p && p.li === o.li) { const need = p.h - (p.len + o.len) / 2 * .98; if (o.h > need) o.h = need; } }
function decals(t) {
  const S = sink(t), list = []; for (const o of WORDS) { if (o.t > t + .06) break; if (o.t < 24) continue; const z = o.h + S; if (z < LEN - 3) list.push(o); }
  const key = list.map(o => o.li + o.c + o.h.toFixed(2)).join(); if (key !== decals.key) {
    decals.key = key; dg.setTransform(1, 0, 0, 1, 0, 0); dg.clearRect(0, 0, 2048, 8192); dg.textAlign = 'center'; dg.textBaseline = 'middle'; dg.fillStyle = '#fbf7ec'; dg.font = '900 400px "Noto Serif SC"';
    for (const o of list) for (const wrap of [-1, 0, 1]) { const y = ((-o.h % LEN + LEN) % LEN + wrap * LEN) * PPM; if (y < -600 || y > 8192 + 600) continue; const L = o.len * .94 * PPM / 385;
      if (o.st === 'wall') dg.setTransform(0, L, -(2.75 * CY / 385), 0, 1024 + (GEO.Y - .35) * CY, y); else dg.setTransform(2.6 * CX / 385, 0, 0, L * 1.0, (GEO.X + .75) * CX, y);
      dg.fillText(o.c, 0, 14); } dg.setTransform(1, 0, 0, 1, 0, 0);
  }
  const n = list.at(-1); decals.now = n ? [n.h, n.len, clamp((t + .06 - n.t) / .11), n.st === 'wall' ? 1 : 0] : [0, 1, 1, 1];      // 正在唱的这个字：扫出来，不是一下冒出来
  GLX.decal(DEC, key + '|');
}
// 气泡和水里的细屑：都比我们沉得慢，往光那边去
function bits(g, t, e) {
  const S = e.S; for (let i = 0; i < 170; i++) { const big = i < 46, r = big ? .012 + .035 * hash(i + 900) ** 2 : .0045, z = ((hash(i) * 34 + S * (big ? 1 : .96) + t * (big ? 1.5 : .1)) % 34 + 34) % 34 + .5, x = (hash(i + 300) * 2 - 1) * 2.9 + (big ? .10 * Math.sin(t * 3 + i) : 0), y = (hash(i + 600) * 2 - 1) * 2.5, p = proj(x, y, z, e); if (!p) continue; const a = clamp(z / 1.2) * Math.exp(-z * .07) * (big ? .75 : .5), q = Math.max(.8, r * p[2]); bubble(g, p[0], p[1], q, a, big); }
  // 每个底鼓从链子那头冒出一串
  for (let j = lastAt(D.kicks, t), n = 0; j >= 0 && n < 4; j--, n++) { const u = t - D.kicks[j]; if (u > 1.7 || D.kicks[j] < 24) break; for (let i = 0; i < 16; i++) { const s = j * 31 + i, z = .75 + u * (2.4 + 3.5 * hash(s)) + 1.2 * hash(s + 5), sp = .12 + u * .55 * hash(s + 9), an = hash(s + 3) * 6.28; const p = proj(GEO.cx + Math.cos(an) * sp + .05 * Math.sin(u * 14 + i), GEO.cy + Math.sin(an) * sp + u * .25, z, e); if (!p) continue; bubble(g, p[0], p[1], Math.max(1, (.010 + .034 * hash(s + 7) ** 2) * p[2]), clamp(u * 9) * clamp((1.7 - u) / .6) * .8, true); } }
}
function bubble(g, x, y, r, a, ring) { if (x < -80 || x > W + 80 || y < -80 || y > H + 80) return; if (!ring || r < 2.2) { g.fillStyle = `rgba(215,250,248,${a * .55})`; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); return; } const gr = g.createRadialGradient(x, y, r * .45, x, y, r); gr.addColorStop(0, 'rgba(200,250,250,0)'); gr.addColorStop(.72, `rgba(200,250,250,${a * .10})`); gr.addColorStop(.93, `rgba(225,255,255,${a * .55})`); gr.addColorStop(1, 'rgba(225,255,255,0)'); g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = `rgba(255,255,255,${a * .8})`; g.beginPath(); g.ellipse(x - r * .32, y - r * .38, r * .20, r * .12, -.7, 0, 7); g.fill(); }
const lineEnd = l => { const i = D.lyrics.indexOf(l), nx = D.lyrics[i + 1]; return Math.min(l.words.at(-1).e + .9, nx ? nx.words[0].t - .10 : 1e9); };
// 字幕：和《退路》一样，一行很轻的细宋体，唱到哪个字哪个字亮
function subtitle(g, t) {
  let m = 0; for (const l of D.lyrics) m = Math.max(m, clamp((t - l.words[0].t + .8) / .6) * clamp((lineEnd(l) + .6 - t) / .6)); if (m > 0) { m = m * m * (3 - 2 * m); const gr = g.createLinearGradient(0, H - 260, 0, H); for (const [o, a] of [[0, 0], [.35, .16], [.62, .48], [1, .66]]) gr.addColorStop(o, `rgba(0,10,16,${a * m})`); g.fillStyle = gr; g.fillRect(0, H - 260, W, 260); }
  const i = D.lyrics.findLastIndex(l => t >= l.words[0].t - .10); if (i < 0) return; const l = D.lyrics[i], w = l.words, end = lineEnd(l); if (t > end) return; const s = 40, gap = 10, a = clamp((t - w[0].t + .10) / .10) * clamp((end - t) / .12), y = H - 78;
  g.font = `400 ${s}px "Noto Serif SC"`; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; const n = l.text.length; let x = W / 2 - (n * (s + gap) - gap - (l.text.split(' ').length - 1) * s * .5) / 2, k = 0; g.shadowColor = 'rgba(0,14,22,.8)'; g.shadowBlur = 8;
  for (const c of l.text) { if (c === ' ') { x += s * .5 + gap; continue; } g.fillStyle = `rgba(246,250,246,${a * lerp(.46, .98, clamp((t - w[k].t + .02) / .08))})`; g.fillText(c, x, y); x += s + gap; k++; } g.shadowBlur = 0;
}
