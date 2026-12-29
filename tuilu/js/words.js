'use strict';
// 唱出口的字留在路上：真的漆在世界里（地面 / 隧道壁），有透视、有弧度，灯扫过才亮。
// 贴图是一条 42 米长、首尾相接的带子，三栏：两根铁轨之间的小字 | 右边墙上的字 | 铺满路基的大字
const DEC = document.createElement('canvas'); DEC.width = 1024; DEC.height = 4096; const dg = DEC.getContext('2d'); const LEN = 42, PPM = DEC.height / LEN;
const STYLE = {};                                                                      // 默认漆在铁轨之间
for (const s of ['没谁会想', '自己再骗', '却与长夜', '直到在清醒', '是你把我燃烧']) STYLE[LI(s)] = 'wall';
for (const s of ['在你视线', '我想着过', '直到我崩', '只能不断认输', '忍住早已', '我没法去', '不断忍住', '指数飙升', '悔不当初', '走不出', '唯一出口', '走过了多少', '逃不出', '怎么找不到', '最后却只剩']) STYLE[LI(s)] = 'big';
const WORDS = [];
D.lyrics.forEach((l, li) => l.words.forEach((o, i) => { const nx = l.words[i + 1]?.t ?? o.t + .32; WORDS.push({ c: o.c, t: o.t, li, i, st: STYLE[li] || 'floor', w: travel(o.t), sp: Math.abs(travel(nx) - travel(o.t)) }); }));
const Z0 = { floor: 4.5, wall: 3.5, big: 6.0 };
const zone = t => t >= T.drop - 1 && t < T.cho1 ? 1 : t >= T.v2 && t < T.back ? 2 : 0;
// 倒回去：dangao_w 开头那几句，从最后一个字开始，一个个从车底下过去，最后一个是「我」
const BACK = WORDS.filter(o => o.li < 5).reverse().map((o, i, a) => ({ c: o.c, st: 'floor', sp: 2.3, w: travel(T.back + 1.9 + i * 11.4 / a.length) - 3.6 }));
function decals(t) {
  const p = travel(t), z1 = zone(t), rev = t >= T.back && t < T.cho2, list = [], sig = t >= LT(LI('唯一出口')) && t < LT(LI('回头带走'));
  if (z1) for (const o of WORDS) { if (o.t > t) break; if (zone(o.t) !== z1) continue; const w = o.w - Z0[o.st], z = p - w; if (z < LEN - 2) list.push([o, w, z1 === 1 ? '#ffc476' : '#e6efff']); }
  if (rev) { for (const o of BACK) { const z = p - o.w; if (z > -3 && z < LEN - 3) list.push([o, o.w, '#ffb257']); } }
  const key = list.map(([o, w]) => o.c + w.toFixed(2)).join(); dg.setTransform(1, 0, 0, 1, 0, 0);
  if (key !== decals.key) {
    decals.key = key; dg.clearRect(0, 0, 1024, 4096); dg.textAlign = 'center'; dg.textBaseline = 'middle';
    for (const [o, w, col] of list) {
      const y = ((w % LEN) + LEN) % LEN * PPM; dg.fillStyle = col;
      for (const yy of [y, y - 4096, y + 4096]) {
        if (yy < -420 || yy > 4516) continue;
        if (o.st === 'floor') { const h = Math.min(2.1, Math.max(.8, o.sp * .92)) * PPM; dg.setTransform(212 / 200, 0, 0, h / 200, 128, yy); }
        else if (o.st === 'wall') { const h = Math.min(1.9, Math.max(.8, o.sp * .98)) * PPM; dg.setTransform(0, h / 200, -262 / 200, 0, 448, yy); }        // 顺着墙横着写：从远到近 = 从左到右
        else { const wd = (zone(t) === 1 ? 3.5 : 4.9) / 5.2 * 384, h = Math.min(4.4, Math.max(1.2, o.sp * .94)) * PPM; dg.setTransform(wd / 200, 0, 0, h / 200, 832, yy); }
        dg.font = '900 200px "Noto Serif SC"'; dg.fillText(o.c, 0, 8);
      }
    }
  }
  GLX.decal(DEC, key);
}
// ---------------------------------------------------------------- 2D 层
function signs(g, t, e) {                                                               // 绿色出口牌：每 8 盏灯一块
  if (e.blue || t >= T.cho2) return; const p = e.p;
  for (let n = Math.floor(p / GAP / 8) * 8; n > p / GAP - 90; n -= 8) {
    const z = p - n * GAP; if (z < .8 || z > 90 || (e.mouth >= 0 && z < e.mouth)) continue;
    const X = -2.62 * e.R / 3.05, q0 = proj(X - .52, .62, z, e), q1 = proj(X + .52, .62, z, e); if (!q0 || !q1) continue; board(g, q0, q1, Math.exp(-z * .012) * Math.min(1, e.dim * 1.6), '← 退路');
  }
}
function board(g, a, b, al, txt) { const w = Math.hypot(b[0] - a[0], b[1] - a[1]), h = w * .4; g.save(); g.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); g.rotate(Math.atan2(b[1] - a[1], b[0] - a[0])); g.globalAlpha = clamp(al); g.fillStyle = 'rgb(30,215,120)'; g.fillRect(-w / 2, -h / 2, w, h); g.fillStyle = 'rgb(235,255,240)'; g.font = `900 ${h * .56}px "Noto Sans SC"`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, 0, h * .03); g.restore(); }
function specAt(t, band) { const i = (t - D.spec0) * 30, k = Math.floor(i); if (k < 0 || k >= D.spec.length - 1) return 0; return lerp(D.spec[k][band], D.spec[k + 1][band], i - k); }
// 铁轨场：不停分出去、并回来；「锁链」时两根主轨变成链条
function yard(g, t, e) {
  if (!e.blue) return; const p = travel(t), rev = t >= T.back, grow = rev ? 1 : clamp((t - T.v2) / 22), N = Math.round(lerp(2, 9, grow)); g.lineCap = 'round';
  const RG = e.sig > .5 ? [60, 255, 150] : e.fire > .05 ? [255, lerp(200, 110, e.fire) | 0, lerp(255, 30, e.fire) | 0] : [225, 235, 255].map((v, i) => Math.min(255, v * lerp(1, e.season[i], .7)) | 0);
  const line = (fx, w0, band) => { let a = null; for (let z = 1.6; z < 120; z *= 1.055) {
    const b = proj(fx(p - z), GEO.floor + .02, z, e);
    if (a && b) { const gl = Math.pow(1 - Math.abs((((p - z) % GAP + GAP) % GAP) / GAP - .5) * 2, 2); g.lineWidth = Math.max(.8, w0 * b[2]); g.strokeStyle = `rgba(${RG.map(v => v * lerp(.55, 1, gl) | 0)},${.8 * Math.exp(-z * .022)})`; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); } a = b; } };
  for (let i = 0; i < N * 2; i++) { const side = i % 2 ? 1 : -1, k = Math.floor(i / 2) + 1, per = 34 + 9 * hash(i), off = hash(i + 40) * per;
    const cx = w => { const u = ((w + off) % per + per) % per / per, s = ease(u * 3) - ease(u * 3 - 2); return side * ((k - 1) * 2.9 + 2.9 * s); };
    line(w => cx(w) - .74, .045, (i * 2) % 20); line(w => cx(w) + .74, .045, (i * 2 + 1) % 20);
  }
  if (e.chain > .02) for (const sx of [-.74, .74]) for (let k = Math.floor(p / .42), i = 0; i < 90; i++, k--) { const z = p - k * .42, a = z > 1.2 && proj(sx, GEO.floor + .14, z, e), b = z > 1.2 && proj(sx, GEO.floor + .14, z + .40, e); if (!a || !b) continue;   // 锁链
      const dx = b[0] - a[0], dy = b[1] - a[1], ln = Math.hypot(dx, dy) * .72, wd = a[2] * (k % 2 ? .13 : .045); g.save(); g.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); g.rotate(Math.atan2(dy, dx)); g.globalAlpha = e.chain * Math.exp(-z * .05); g.strokeStyle = '#eef3ff'; g.lineWidth = Math.max(1, a[2] * .055); g.beginPath(); g.ellipse(0, 0, ln, wd, 0, 0, 7); g.stroke(); g.restore(); }
  for (let n = Math.floor(p / GAP) + 1; n > p / GAP - 14; n--) { const z = p - n * GAP; if (z < .6) continue; post(g, z, e, `rgba(6,10,34,${Math.exp(-z * .012)})`, .11); }
}
function post(g, z, e, col, w) { const a = proj(3.3, GEO.floor, z, e), b = proj(3.3, 1.75, z, e), c = proj(2.35, 1.67, z, e); if (!a || !b || !c) return; g.strokeStyle = col; g.lineWidth = Math.max(1, w * b[2]); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.lineTo(c[0], c[1]); g.stroke(); }
function row(g, t, e) { if (!e.row || t < T.cho2 - 1) return; for (let i = 10; i >= 0; i--) post(g, 4.5 + 7 * i, e, `rgba(4,8,8,${clamp(e.row - i) * .9 + .1})`, .10); }
// 副歌：一根丝线，从车尾连回洞里，「斩」那一下断开
const CUT = WT(LI('只是锁链太吵'), 6);
function thread(g, t, e) {
  if (t < T.cho1 || t >= T.v2) return; const z1 = Math.max(4, e.mouth), k = clamp((t - CUT) / 2.2);
  const draw = (za, drop, al) => { g.beginPath(); let on = 0; for (let i = 0; i <= 60; i++) { const f = i / 60, z = za * Math.pow(z1 / za, f), b = proj(.10 * (1 - f) * Math.sin(f * 5 + t * 1.3) + (t < CUT ? .02 * Math.sin(t * 40 + f * 20) * seg(t, CUT - 1.4, CUT) : drop * .8 * Math.sin(f * 6)), -.75 + e.y * (1 - f) + 1.0 * f + .5 * Math.sin(f * 3.14) - drop * (1 - f) * 2.6, z, e); if (!b) continue; on++ ? g.lineTo(b[0], b[1]) : g.moveTo(b[0], b[1]); } g.strokeStyle = `rgba(235,245,235,${al})`; g.lineWidth = 2.6; g.stroke(); };
  if (t < CUT) draw(1.1, 0, .9); else if (k < 1) draw(1.1 + k * k * z1 * .8, k * k, .9 * (1 - k));
}
// 沿线的电线杆：两边各三根线，唱到「斩」从中间断开，荡下去
const SNAP = WT(D.lyrics.findLastIndex(l => l.text.startsWith('只是锁链')), 6);
function poles(g, t, e) {
  if (!e.wire) return; const DZ = 8, Y = [2.75, 2.75, 2.05], XO = [-.75, .75, .55], u = Math.max(0, t - SNAP); g.lineCap = 'round';
  for (let n = 9; n >= 0; n--) for (const sd of [-1, 1]) { const z = 3.2 + n * DZ, x = sd * 4.1, fog = Math.exp(-z * .012), ln = (a, b, w, col) => { const p = proj(...a, e), q = proj(...b, e); if (!p || !q) return; g.strokeStyle = col; g.lineWidth = Math.max(1, w * p[2]); g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(q[0], q[1]); g.stroke(); }, col = `rgba(3,7,9,${.35 + .65 * fog})`;
    ln([x, GEO.floor, z], [x, 3.15, z], .15, col); ln([x - .95, 2.72, z], [x + .95, 2.72, z], .09, col); ln([x, 2.0, z], [x + .7 * sd, 2.0, z], .07, col); ln([x - .55, 2.72, z], [x, 2.25, z], .04, col); ln([x + .55, 2.72, z], [x, 2.25, z], .04, col);
    for (let j = 0; j < 3; j++) { const wx = x + (j < 2 ? XO[j] : XO[j] * sd); ln([wx, Y[j] - .02, z], [wx, Y[j] + .14, z], .05, col);
      const hang = (z0, dir) => { const dl = u - .03 * n - .05 * j, k = clamp(dl / .75), ph = Math.PI / 2 * k * k + (dl > .75 ? .38 * Math.sin((dl - .75) * 4.6) * Math.exp(-(dl - .75) * 1.1) : 0); g.beginPath(); let on = 0; for (let i = 0; i <= 14; i++) { const s = i / 14 * DZ / 2, cv = s * s * .035 * (1 - k), zz = z0 + dir * s * Math.cos(ph), yy = Math.max(GEO.floor, Y[j] - s * Math.sin(ph) - (dl > 0 ? cv : 0) - (dl <= 0 ? .55 * (1 - Math.pow(1 - s / (DZ / 2), 2)) + .02 * Math.sin(t * 2.2 + n + j) * s : .55 * (1 - k) * (1 - Math.pow(1 - s / (DZ / 2), 2)))), p = zz > .35 && proj(wx, yy, zz, e); if (!p) continue; on++ ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } const p = proj(wx, Y[j], Math.max(z0 + dir * 2, .8), e); g.strokeStyle = `rgba(4,8,10,${.3 + .7 * fog})`; g.lineWidth = clamp(.035 * (p ? p[2] : 100), 1, 5); g.stroke(); };
      hang(z, 1); hang(z, -1); } }
}
// 灰烬 / 土 / 四季
function bits(g, t, e) {
  const each = (n, fn, L = 26) => { for (let i = 0; i < n; i++) { const z = ((e.p + hash(i) * L * 7) % L + L) % L + 2.6; fn(i, z); } };
  if (e.ash > .02) each(900, (i, z) => { const b = proj((hash(i + 900) - .5) * 5 + .3 * Math.sin(t * 2 + i), -2 + ((hash(i + 500) * 4.4 + t * (.5 + hash(i) * .7)) % 4.4), z, e); if (!b) return; const fl = .5 + .5 * Math.sin(t * 9 + i * 7), r = (.005 + .014 * hash(i + 77)) * b[2]; g.fillStyle = e.cold > .1 ? `rgba(205,222,255,${e.ash * (.25 + .5 * fl)})` : i % 3 ? `rgba(255,${120 + 90 * fl | 0},40,${e.ash * (.35 + .65 * fl)})` : `rgba(120,116,110,${e.ash * .8})`; g.save(); g.translate(b[0], b[1]); g.rotate(i + t); g.fillRect(-r, -r * .6, r * 2, r * 1.2); g.restore(); });
  if (e.leak > .02) { g.lineCap = 'round'; const n1 = Math.floor(e.p / 3.5);                  // 漏水：一道道水帘挂在隧道里，车退过去
    for (let c = 11; c >= 0; c--) { const wz = (n1 - c) * 3.5 + 1.2, z = e.p - wz; if (z < 1.1) continue; const cx = (hash(n1 - c + 70) - .5) * 2.6, wd = .35 + .9 * hash(n1 - c + 90), fog = Math.exp(-z * .05), lit = .35 + .65 * Math.pow(Math.abs(((wz / GAP) % 1 + 1) % 1 - .5) * 2, 2);
      for (let i = 0; i < 110; i++) { const x = cx + (hash(i * 7 + (n1 - c) * 13) - .5) * 2 * wd; if (Math.abs(x) > 2.5) continue; const top = .15 + Math.sqrt(Math.max(0, 9.1 - x * x)), v = 1.5 + .7 * hash(i + 3), k = (t * v + hash(i * 3 + c)) % 1, y0 = top - (top - GEO.floor) * k * k, len = .10 + 1.0 * k, a = proj(x, y0, z, e), b = proj(x, Math.min(top, y0 + len), z, e); if (!a || !b) continue;
        g.strokeStyle = `rgba(255,${214 + 20 * hash(i) | 0},${160 + 40 * hash(i) | 0},${e.leak * fog * lit * (.24 + .6 * hash(i + 50))})`; g.lineWidth = Math.max(.7, (.004 + .010 * hash(i + 9)) * a[2]); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke();
        if (i % 3 === 0) { const s = (t * v + hash(i * 3 + c)) % 1, f = proj(x, GEO.floor + .02, z, e); if (f && s < .5) { g.strokeStyle = `rgba(255,224,170,${e.leak * fog * .5 * (1 - s * 2)})`; g.lineWidth = 1.2; g.beginPath(); g.ellipse(f[0], f[1], s * .5 * f[2], s * .13 * f[2], 0, 0, 7); g.stroke(); } } } } }
  if (e.soil > .02) each(1100, (i, z) => { const v = 2.2 + 2.6 * hash(i + 31), b = proj((hash(i + 900) - .5) * 5, 2.4 - ((hash(i + 500) * 4.6 + t * v) % 4.6), z, e); if (!b) return; const r = (.008 + .034 * Math.pow(hash(i + 77), 3)) * b[2]; g.fillStyle = `rgba(${150 - 60 * hash(i) | 0},${104 - 44 * hash(i) | 0},${62 - 30 * hash(i) | 0},${e.soil * .95})`; g.fillRect(b[0] - r, b[1] - r, r * 2, r * 2 + v * .018 * b[2]); });
  if (e.snow) { const C = [['255,190,215', .07, .9], ['150,255,170', .035, .3], ['255,170,60', .10, 1.6], ['255,255,255', .04, .7]][e.sq];                      // 花瓣 / 萤火 / 落叶 / 雪
    each(330, (i, z) => { const b = proj((hash(i + 900) - .5) * 18 + Math.sin(t * 1.5 + i) * .5, 5 - ((hash(i + 500) * 7.5 + t * C[2]) % 7.5), z, e); if (!b) return; const r = C[1] * b[2]; g.fillStyle = `rgba(${C[0]},${.95 * Math.exp(-z * .05)})`; g.save(); g.translate(b[0], b[1]); g.rotate(i + t * 2); g.beginPath(); g.ellipse(0, 0, r, r * (e.sq % 2 ? 1 : .45), 0, 0, 7); g.fill(); g.restore(); }); }
  if (e.ringOn > .02) for (let i = 0; i < 520; i++) {                                   // 引线烧过的地方，火星往上飘
    const a = hash(i + 11) * e.ring, th = a * Math.PI * 2, x = Math.sin(th) * e.ringR, z = 13 - (11.5 - e.ringR) * .85 - Math.cos(th) * e.ringR; if (z < 1.6) continue; const k = (hash(i + 5) + t * (.35 + .4 * hash(i))) % 1, b = proj(x + .5 * Math.sin(t + i) * k, GEO.floor + k * (1 + 2.6 * hash(i + 8)), z, e); if (!b) continue;
    const r = Math.max(1.1, .022 * b[2]) * (1 - k * .5); g.fillStyle = `rgba(255,${190 - 110 * k | 0},${60 - 40 * k | 0},${e.ringOn * (1 - k) * .9})`; g.fillRect(b[0] - r / 2, b[1] - r / 2, r, r * 1.5); }
  if (e.fire > .05) each(260, (i, z) => { const b = proj((hash(i + 900) - .5) * 16, -2 + ((hash(i + 500) * 8 + t * (1.5 + 2 * hash(i))) % 8), z, e); if (!b) return; const r = .03 * b[2]; g.fillStyle = `rgba(255,${130 + 90 * hash(i + 2) | 0},50,${e.fire * Math.exp(-z * .04)})`; g.fillRect(b[0] - r / 2, b[1] - r / 2, r, r); });
}
// 副歌：歌词浮在水面上方，水里有倒影
function overWater(g, t, e) {
  if (!isCho(t)) return; const o = lineNow(t); if (!o) return; const { l, w, end } = o, a = clamp((t - w[0].t + .22) / .2) * clamp((end - t) / .4), hz = proj(0, e.y, 400, e)?.[1] ?? H * .47;
  const parts = l.text.split(' ').length > 2 ? [l.text.split(' ').slice(0, -1).join(' '), l.text.split(' ').at(-1)] : l.text.includes(' ') ? l.text.split(' ') : l.text.length > 10 ? [l.text.slice(0, 6), l.text.slice(6)] : [l.text]; let k = 0; const cx = t >= T.cho2 - .5 ? W * .42 : W / 2;
  parts.forEach((p, r) => { const cs = [...p], s = 96, gp = 22, u = cs.filter(c => c !== ' ').length, x0 = cx - (u * (s + gp) - gp) / 2 + s / 2, y = hz - 330 + r * 128; let q = 0; g.font = `900 ${s}px "Noto Serif SC"`; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const c of cs) { if (c === ' ') continue; const dt = t - w[k].t, on = clamp((dt + .02) / .10), x = x0 + q * (s + gp), hot = Math.exp(-Math.max(dt, 0) * 2.2) * on; k++; q++; if (on <= 0) continue;
      const al = a * on, yy = y - 10 * (1 - on); g.fillStyle = `rgba(${lerp(214, 255, hot) | 0},${lerp(228, 238, hot) | 0},${lerp(218, 205, hot) | 0},${al * lerp(.62, 1, hot)})`; g.fillText(c, x, yy);
      for (let j = 0; j < 12; j++) { const h = s * 1.2 / 12, sy = -s * .6 + j * h, ry = 2 * hz - yy; g.save(); g.beginPath(); g.rect(x - s, ry - sy - h, s * 2, h + .6); g.clip(); g.translate(x + Math.sin(j * 1.9 + t * 2.4 + yy * .05) * (2 + j * .5), ry); g.scale(1, -1); g.globalAlpha = .30; g.fillText(c, 0, 0); g.restore(); } } });
}
const isCho = t => (t >= T.cho1 - .3 && t < T.v2 - .25) || (t >= T.cho2 - .2 && t < T.outro + 1);
function lineNow(t) { const i = D.lyrics.findLastIndex(l => t >= l.words[0].t - .22); if (i < 0) return null; const l = D.lyrics[i], w = l.words, last = w.at(-1), end = Math.max(last.e, last.t + .5) + (isCho(last.t) ? 1.4 : .35); return t > end ? null : { l, w, end }; }
// 字幕：唱到哪个字，哪个字亮
const lineEnd = l => Math.max(l.words.at(-1).e, l.words.at(-1).t + .5) + .35;
function subtitle(g, t) {
  if (isCho(t)) return;
  if (!shotAt(t)) { // 轨道场景：字幕后面垫一层柔和的暗，不被地上的大字压住；跟着整句走，不逐句闪
    let m = 0; for (const l of D.lyrics) if (!isCho(l.words[0].t)) m = Math.max(m, clamp((t - l.words[0].t + .8) / .6) * clamp((lineEnd(l) + .6 - t) / .6));
    if (m > 0) { m = m * m * (3 - 2 * m); const gr = g.createLinearGradient(0, H - 270, 0, H); for (const [o, a] of [[0, 0], [.35, .22], [.62, .66], [1, .80]]) gr.addColorStop(o, `rgba(2,4,10,${a * m})`); g.fillStyle = gr; g.fillRect(0, H - 270, W, 270); }
  }
  const i = D.lyrics.findLastIndex(l => t >= l.words[0].t - .22); if (i < 0) return; const l = D.lyrics[i], w = l.words, end = lineEnd(l); if (t > end) return;
  const sh = !!shotAt(t), s = sh ? 44 : 38, gap = sh ? 12 : 8, a = clamp((t - w[0].t + .22) / .15) * clamp((end - t) / .25), y = H - (sh ? 108 : 74), cx = W / 2;
  g.font = `400 ${s}px "Noto Serif SC"`; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; if (sh) { const gr = g.createLinearGradient(0, H - 300, 0, H); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(.55, `rgba(0,0,0,${.62 * a})`); gr.addColorStop(1, `rgba(0,0,0,${.78 * a})`); g.fillStyle = gr; g.fillRect(0, H - 300, W, 300); } let n = l.text.length, x = cx - (n * (s + gap) - gap - (l.text.split(' ').length - 1) * s * .5) / 2, k = 0; g.shadowColor = 'rgba(0,0,0,.75)'; g.shadowBlur = 8;
  for (const c of l.text) { if (c === ' ') { x += s * .5 + gap; continue; } g.fillStyle = `rgba(244,247,242,${a * lerp(sh ? .42 : .56, .98, clamp((t - w[k].t + .02) / .08))})`; g.fillText(c, x, y); x += s + gap; k++; } g.shadowBlur = 0;
}
function title(g, t) {
  const a = seg(t, 12.6, 13.4) * (1 - seg(t, 18, 19.6)); if (a <= 0) return; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = `rgba(245,248,240,${a})`; g.font = '900 210px "Noto Serif SC"'; g.fillText('退', W / 2 - 330, H * .47); g.fillText('路', W / 2 + 330, H * .47);
  g.font = '400 24px "Space Mono"'; g.letterSpacing = '6px'; g.fillStyle = `rgba(200,220,208,${a * .8})`; g.fillText('dangao_w  feat. 果蓝', W / 2, H * .47 + 210); g.letterSpacing = '0px';
}
