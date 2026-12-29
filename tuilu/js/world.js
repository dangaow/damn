'use strict';
// 退路：镜头永远是末节车厢的后窗。所有东西都从身边冒出来，再退到远处变小。
// 75 BPM，t = 0 就是第一拍；一拍 0.8 秒正好退过一盏灯。整支只依赖 t。
const D = window.MV_DATA, W = 1920, H = 1080, BEAT = .8, BAR = 3.2, GAP = 7;       // GAP：灯距（米）
const RS = +(new URLSearchParams(location.search).get('s') || 1), PW = Math.round(W * RS), PH = Math.round(H * RS);   // ?s=0.6667：720p 试看
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
const ease = k => { k = clamp(k); return k * k * (3 - 2 * k); };
const seg = (t, a, b) => ease((t - a) / (b - a));
const hash = i => { let a = (i * 9973 + 17) | 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const T = { drop: 25.6, cho1: 76.8, v2: 102.4, exit: 113.162, back: 139.2, cho2: 153.6, outro: 179.2, end: 197.47 };
const V = GAP / BEAT;
// 退了多远（米）。速度分段：起步加速 / 主歌满速 / 副歌滑行 / 满速 / 倒回去 / 停
const KEYS = [[0, 0], [T.drop, V], [T.cho1, V], [T.cho1 + 1.6, V * .34], [T.v2, V * .34], [T.v2 + .01, V], [T.back - .8, V], [T.back, 0], [T.back + .8, -V], [T.cho2 - 1.6, -V], [T.cho2, 0], [T.end, 0]];
function travel(t) {
  let p = 0;
  for (let i = 1; i < KEYS.length; i++) {
    const [a, va] = KEYS[i - 1], [b, vb] = KEYS[i]; if (t <= a) break;
    const e = Math.min(t, b), ve = lerp(va, vb, (e - a) / (b - a)); p += (va + ve) / 2 * (e - a);
  }
  return p;
}
const P_DROP = travel(T.drop), P_CHO = travel(T.cho1);
// 每一段的世界
function env(t) {
  const p = travel(t), beat = (t / BEAT) % 1, hit = Math.exp(-beat * 3.2);
  const e = { p: p - P_DROP, mouth: -1, bend: .0016 * Math.sin(t * .13) + .0011 * Math.sin(t * .31), lamp: 1, dead: 0, ring: 0, ringOn: 0, blue: 0, dawn: 0, night: 0, hit: 0, sway: 1 };
  if (t < T.drop) { e.lamp = .15 + .85 * seg(t, 8, T.drop); e.dead = 1; e.bend *= seg(t, 14, T.drop); }
  if (t >= T.drop && t < T.cho1) e.hit = hit;
  if (t >= T.cho1 && t < T.v2) { e.mouth = p - P_CHO + .6; e.night = 1; e.sway = .3; e.bend *= 1 - seg(t, T.cho1, T.cho1 + 4);
    e.ringOn = t > 90.19 ? 1 : 0; e.ring = seg(t, 90.19, 98.5); }
  if (t >= T.v2 && t < T.cho2) { e.mouth = 0; e.night = 1; e.blue = 1; e.hit = hit; e.bend = .0042 * Math.sin((t - T.v2) * .35); }
  if (t >= T.cho2) { e.row = 11 * seg(t, T.cho2 - .5, T.cho2 + 1.5); e.mouth = 900; e.night = 1; e.sway = .15; e.bend = 0; e.ringOn = t > 166.9 ? 1 : 0; e.ring = seg(t, 166.9, 175.5); e.dawn = seg(t, 158, 179); }
  if (t >= T.outro) { e.dawn = 1 - seg(t, T.outro, 186); e.ringOn = 1 - seg(t, T.outro, 183); const k = (t - T.outro) / BEAT; e.row = clamp(11 - Math.floor(k / 1.5) , 1, 11); if (t > 193.6) e.row = 0; e.out = clamp((t - T.outro) / 13.5) || 1e-4; }
  return e;
}
const CAM = { f: .86, floor: -2.15, R: 3.05, cy: .15 };
// 世界坐标（x, y, 深度 z）→ 画布像素
const bendAt = (z, k) => k * z * z;
const proj = (x, y, z, k) => { const q = CAM.f * H / z; return [W / 2 + (x + bendAt(z, k)) * q, H * .47 - y * q, q]; };
