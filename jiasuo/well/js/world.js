'use strict';
// 枷锁：手上拴着链子往水里沉，镜头一直仰着头看水面。四周的东西都从身边往上退，只有链子跟着。80 BPM，t = 0 是第一拍。只依赖 t。
const D = window.MV_DATA, W = 1920, H = 1080, BEAT = .75, GAP = 6;                       // GAP：井壁灯距（米），副歌一拍沉过一盏
const QS = new URLSearchParams(location.search), RS = +(QS.get('s') || 1), PW = Math.round(W * RS), PH = Math.round(H * RS);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, ease = k => { k = clamp(k); return k * k * (3 - 2 * k); };
const seg = (t, a, b) => ease((t - a) / (b - a)), win = (t, a, b, i = .15, o = .3) => seg(t, a, a + i) * (1 - seg(t, b - o, b));
const hash = i => { let a = (i * 9973 + 17) | 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const lastAt = (arr, t) => { let lo = 0, hi = arr.length - 1, r = -1; while (lo <= hi) { const m = (lo + hi) >> 1; if (arr[m] <= t) { r = m; lo = m + 1; } else hi = m - 1; } return r; };
const hitOf = (arr, t, k) => { const i = lastAt(arr, t + .045); let v = 0; for (let j = Math.max(0, i - 1); j <= i; j++) { const d = t + .045 - arr[j]; v = Math.max(v, ease(d / .055) * Math.exp(-Math.max(0, d - .055) * k)); } return v; };
const LT = i => D.lyrics[i].words[0].t, WT = (i, k) => D.lyrics[i].words.at(k).t, LI = (s, n = 0) => { let k = -1; for (const [i, l] of D.lyrics.entries()) if (l.text.replace(/ /g, '').startsWith(s) && n-- <= 0) { k = i; break; } if (k < 0) throw new Error('没有这句：' + s); return k; };
const T = { cho1: 24.0 };
const GEO = { X: 3.1, Y: 2.7, cx: -1.02, cy: -1.02 };                                     // 井壁半宽、半高；链子的位置
const mix3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
// 沉了多深：匀速 + 每个底鼓被链子往下拽一下。副歌一拍正好一盏灯
const SPEED = [[0, 1.6], [24, 1.6], [24.4, 8], [48, 8], [49.5, 2.4], [60, 2.4]];
const BASE = (() => { const a = [0], dt = 1 / 240; let s = 0; for (let i = 1; i < 240 * 200; i++) { const t = i * dt; let k = 0; while (k < SPEED.length - 2 && t > SPEED[k + 1][0]) k++; const [t0, v0] = SPEED[k], [t1, v1] = SPEED[k + 1]; s += lerp(v0, v1, clamp((t - t0) / (t1 - t0))) * dt; a.push(s); } return a; })();
const PHASE = (() => { const x = 27 * 240; return 3.0 - BASE[x] % GAP; })();                // 灯在拍子上正好从画面边上过去
function sink(t) { const x = Math.max(0, t) * 240, i = Math.min(BASE.length - 2, Math.floor(x)); let s = PHASE + lerp(BASE[i], BASE[i + 1], x - i); if (t > 24 && t < 49) for (const k of D.kicks) { if (k < 24 || k > 48) continue; const u = t - k; if (u > -.05 && u < .9) s += .62 * (ease((u + .03) / .13) - ease((u - .05) / .7)); } return s; }
// 水色：[深处, 中间, 亮处]
const TEAL = [[.002, .080, .115], [.010, .330, .405], [.46, 1.0, .94]], COB = [[.002, .014, .115], [.010, .092, .62], [.44, .68, 1.0]], VIO = [[.012, .008, .085], [.075, .055, .46], [.72, .62, 1.0]];
const mixC = (a, b, k) => a.map((c, i) => mix3(c, b[i], k));
function env(t) {
  const kick = hitOf(D.kicks, t, 8), snare = hitOf(D.snares, t, 12), e = { t, S: sink(t), top: 0, col: TEAL, lampC: [1, .93, .78], lampK: .55, light: 1, shade: 200, hit: kick, f: .86 - .035 * kick, x: .05 * Math.sin(t * .7), y: .04 * Math.sin(t * .53 + 1), loose: 0, open: 0, cau: 1, shake: 0 };
  e.top = 9 + e.S - sink(24.3); const c1 = LI('枷锁'), a = LT(c1 + 1), b = LT(c1 + 2), c = LT(c1 + 3), d = LT(c1 + 4);
  e.shake = win(t, a, b, .1, .35);                                                        // 没办法去挣脱：链子抖
  if (t >= c - .2) { const k = clamp((t - c + .05) / 1.30); e.shade = lerp(64, -14, Math.pow(k, .7)); const q = seg(t, c + .2, d); e.col = mixC(TEAL, COB, q); e.lampK = lerp(.55, 1.5, q); e.light = 1; e.lampC = mix3([1, .93, .78], [.80, .90, 1], q); }     // 全部都被吞没：头顶的光从远到近被吞掉，只剩灯
  e.lampK *= 1 + .35 * snare; return e;
}
function proj(x, y, z, e) { if (z < .15) return null; const q = e.f * H / z; return [W / 2 + (x - e.x) * q, H * .47 - (y - e.y) * q, q]; }
