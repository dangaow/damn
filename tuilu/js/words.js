'use strict';
// 唱出口的字留在轨道上：每个字从车尾落下，立在两根铁轨之间，跟着灯一起退远。倒回去的时候，它们一个个迎面回来。
// 两种站法：立在右边墙前（越新的字越靠外，正好从左往右读）；或者漆在两根铁轨之间（越新越靠近，正好从上往下读）
const WORDS = [];
D.lyrics.forEach((l, li) => {
  const cs = [...l.text].filter(c => c !== ' '), dt = (l.end - l.t) / cs.length;
  cs.forEach((c, i) => { const t = l.t + i * dt; WORDS.push({ c, t, w: travel(t), li, i, sp: dt * V, floor: li % 3 !== 0, y: [-.35, .35][li % 2] }); });
});
const inTunnel = t => t >= T.drop - 1 && t < T.cho1, inBlue = t => t >= T.v2 && t < T.back;
// 倒回去的 16 秒：dangao_w 开头那几句，从最后一个字开始，一个个迎面回来，最后回到「我」
const BACK = WORDS.filter(o => o.li < 5).reverse().map((o, i, a) => ({ ...o, floor: false, sp: 2.6, at: T.back + 1.6 + i * 11.8 / a.length }));
function words(g, t, e) {
  const p = travel(t), rev = t >= T.back && t < T.cho2, list = [];
  if (!rev) for (const o of WORDS) {
    if (o.t > t) break; if (!(inTunnel(o.t) && inTunnel(t)) && !(inBlue(o.t) && inBlue(t))) continue;
    const z = p - o.w + (o.floor ? 5 : 3.3); if (z < 90) list.push([z, o]);
  } else {
    for (const o of BACK) { const z = 1.3 + (o.at - t) * V; if (z > 1.3 && z < 90) list.push([z, o]); }
    for (const o of WORDS) if (inBlue(o.t)) { const z = travel(T.back) - o.w + 3.3 + (t - T.back) * V * 1.6; if (z < 90) list.push([z, { ...o, gone: 1 - seg(t, T.back, T.back + 1.6) }]); }
  }
  list.sort((a, b) => b[0] - a[0]);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const [z, o] of list) {
    const amber = rev ? !('gone' in o) : !e.blue, x3 = o.floor ? 0 : 2.0, lampZ = ((p - P_DROP - z) % GAP + GAP) % GAP / GAP, lit = Math.pow(1 - Math.abs(lampZ - .5) * 2, 2);
    const a = (rev ? clamp((z - 1.3) / 1.2) * (o.gone ?? 1) : clamp((t - o.t) / .06)) * Math.exp(-z * (e.blue ? .020 : .030));
    const col = amber ? [255, lerp(190, 230, lit), lerp(105, 185, lit)] : [lerp(190, 240, lit), lerp(210, 245, lit), 255];
    g.fillStyle = `rgba(${col.map(v => v * (.60 + .40 * lit) | 0)},${a})`;
    if (o.floor) {
      const [x, y0, q] = proj(0, CAM.floor, z, e.bend), y1 = proj(0, CAM.floor, z - .5 * Math.min(1.9, o.sp * .86), e.bend)[1], y2 = proj(0, CAM.floor, z + .5 * Math.min(1.9, o.sp * .86), e.bend)[1], w = 1.12 * q, h = y1 - y2; if (w < 5) continue;
      g.save(); g.translate(x, (y1 + y2) / 2); g.scale(1, h / w); g.globalAlpha = .92; g.font = `900 ${w}px "Noto Serif SC"`; g.fillText(o.c, 0, 0); g.restore();
    } else {
      const [x, y, q] = proj(x3, o.y, z, e.bend), s = clamp(o.sp * .40, .55, .92) * q; if (s < 5) continue; g.font = `900 ${s}px "Noto Serif SC"`; g.strokeStyle = `rgba(3,5,8,${a * .75})`; g.lineWidth = s * .13; g.lineJoin = 'round'; g.strokeText(o.c, x, y); g.fillText(o.c, x, y);
      const fy = proj(x3, CAM.floor, z, e.bend)[1]; g.save(); g.translate(x, 2 * fy - y); g.scale(1, -1); g.globalAlpha = .13; g.fillText(o.c, 0, 0); g.restore();
    }
  }
}
// 绿色出口牌：每 8 盏灯一块
function signs(g, t, e) {
  if (e.blue || t >= T.cho2) return; const p = e.p;
  for (let n = Math.floor(p / GAP / 8) * 8; n > p / GAP - 90; n -= 8) {
    const z = p - n * GAP; if (z < .8 || z > 90 || (e.mouth >= 0 && z < e.mouth)) continue;
    const [x, y, q] = proj(-2.62, .62, z, e.bend), w = 1.05 * q, h = .42 * q, a = Math.exp(-z * .012);
    g.save(); g.translate(x, y); g.globalAlpha = a; g.fillStyle = 'rgb(30,215,120)'; g.fillRect(-w / 2, -h / 2, w, h);
    g.fillStyle = 'rgb(235,255,240)'; g.font = `900 ${h * .56}px "Noto Sans SC"`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('← 退路', 0, h * .03); g.restore();
  }
}
// 道岔迷宫：铁轨不停分出去、并回来
function yard(g, t, e) {
  if (!e.blue) return; const p = travel(t), grow = clamp((t - T.v2) / 22), N = Math.round(lerp(2, 9, grow));
  g.lineCap = 'round';
  const line = (fx, w0, col) => { let px, py; for (let z = 2.2; z < 120; z *= 1.055) { const [x, y, q] = proj(fx(p - z), CAM.floor + .02, z, e.bend); if (px !== undefined) { g.lineWidth = Math.max(.8, w0 * q); g.strokeStyle = col(z); g.beginPath(); g.moveTo(px, py); g.lineTo(x, y); g.stroke(); } px = x; py = y; } };
  for (let i = 0; i < N * 2; i++) { const side = i % 2 ? 1 : -1, k = Math.floor(i / 2) + 1, per = 34 + 9 * hash(i), off = hash(i + 40) * per;
    const cx = w => { const u = ((w + off) % per + per) % per / per, s = ease(u * 3) - ease(u * 3 - 2); return side * ((k - 1) * 2.9 + 2.9 * s); };
    for (const r of [-.74, .74]) line(w => cx(w) + r, .045, z => { const g2 = Math.pow(1 - Math.abs((((p - P_DROP - z) % GAP + GAP) % GAP) / GAP - .5) * 2, 2); return `rgba(${lerp(90, 225, g2) | 0},${lerp(130, 235, g2) | 0},255,${.75 * Math.exp(-z * .022)})`; }); }
  for (let n = Math.floor((p - P_DROP) / GAP); n > (p - P_DROP) / GAP - 14; n--) { const z = p - P_DROP - n * GAP; if (z < 1.2) continue;       // 灯柱
    const [x0, y0, q] = proj(3.3, CAM.floor, z, e.bend), [x1, y1] = proj(3.3, 1.75, z, e.bend), [x2, y2] = proj(2.35, 1.66, z, e.bend); g.strokeStyle = `rgba(6,10,34,${Math.exp(-z * .012)})`; g.lineWidth = Math.max(1, .11 * q); g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineTo(x2, y2); g.stroke(); }
}
// 第二次副歌：水上一排灯柱
function row(g, t, e) {
  if (!e.row || t < T.cho2 - 1) return; for (let i = 10; i >= 0; i--) { const z = 4.5 + 7 * i, a = clamp(e.row - i) * .9 + .1, [x0, y0, q] = proj(3.3, CAM.floor, z, 0), [x1, y1] = proj(3.3, 1.75, z, 0), [x2, y2] = proj(2.35, 1.68, z, 0);
    g.strokeStyle = `rgba(4,8,8,${a})`; g.lineWidth = Math.max(1, .10 * q); g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineTo(x2, y2); g.stroke(); }
}
// 副歌：一根丝线，从车尾一直连到洞里；「斩断」那一下断开
function thread(g, t, e) {
  if (t < T.cho1 || t >= T.v2) return; const cut = 86.6, z1 = Math.max(4, e.mouth), k = clamp((t - cut) / 2.2);
  const draw = (za, zb, drop, al) => { g.beginPath(); for (let i = 0; i <= 60; i++) { const z = za * Math.pow(zb / za, i / 60), f = i / 60; const [x, y] = proj(.10 * (1 - f) * Math.sin(f * 5 + t * 1.3), -.75 + 1.0 * f + .5 * Math.sin(f * 3.14) - drop * (1 - f) * 2.6, z, e.bend); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.strokeStyle = `rgba(235,245,235,${al})`; g.lineWidth = 2.2; g.stroke(); };
  if (t < cut) draw(1.1, z1, 0, .85); else if (k < 1) draw(1.1 + k * k * z1 * .8, z1, k * k, .85 * (1 - k));
}
function subtitle(g, t) {
  const l = D.lyrics.find(l => t >= l.t && t < Math.max(l.end, l.t + 1.2) + .25); if (!l) return; const cho = (t >= T.cho1 && t < T.v2) || t >= T.cho2;
  g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.font = `400 ${cho ? 46 : 34}px "Noto Serif SC"`; g.letterSpacing = cho ? '14px' : '6px';
  g.fillStyle = `rgba(240,244,238,${.9 * clamp((t - l.t) / .15)})`; g.fillText(l.text, t >= T.cho2 ? W * .40 : W / 2, cho ? H * .22 : H - 74); g.letterSpacing = '0px';
}
function title(g, t) {
  const a = seg(t, 12.6, 13.4) * (1 - seg(t, 18, 19.6)); if (a <= 0) return; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = `rgba(245,248,240,${a})`; g.font = '900 210px "Noto Serif SC"'; g.fillText('退', W / 2 - 330, H * .47); g.fillText('路', W / 2 + 330, H * .47);
  g.font = '400 24px "Space Mono"'; g.letterSpacing = '6px'; g.fillStyle = `rgba(200,220,208,${a * .8})`; g.fillText('dangao_w  feat. 果蓝', W / 2, H * .47 + 210); g.letterSpacing = '0px';
}
