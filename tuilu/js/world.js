'use strict';
// 退路：镜头是末节车厢的后窗。所有东西从身边冒出来，再退到远处。75 BPM，t = 0 是第一拍。整支只依赖 t。
const D = window.MV_DATA, W = 1920, H = 1080, BEAT = .8, GAP = 7;                     // GAP：灯距（米），主歌一拍退过一盏
const QS = new URLSearchParams(location.search), RS = +(QS.get('s') || 1), PW = Math.round(W * RS), PH = Math.round(H * RS);   // ?s=0.5：小尺寸试看
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
const ease = k => { k = clamp(k); return k * k * (3 - 2 * k); };
const seg = (t, a, b) => ease((t - a) / (b - a));
const win = (t, a, b, i = .15, o = .3) => seg(t, a, a + i) * (1 - seg(t, b - o, b));   // 一段时间内 = 1，两头淡入淡出
const hash = i => { let a = (i * 9973 + 17) | 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const lastAt = (arr, t) => { let lo = 0, hi = arr.length - 1, r = -1; while (lo <= hi) { const m = (lo + hi) >> 1; if (arr[m] <= t) { r = m; lo = m + 1; } else hi = m - 1; } return r; };
// 鼓点冲击：提前 45 毫秒开始推、平滑到顶再回落，不会一帧跳过去
const hitOf = (arr, t, k) => { const i = lastAt(arr, t + .045); let v = 0; for (let j = Math.max(0, i - 1); j <= i; j++) { const d = t + .045 - arr[j]; v = Math.max(v, ease(d / .055) * Math.exp(-Math.max(0, d - .055) * k)); } return v; };
const T = { drop: 25.6, cho1: 76.8, v2: 102.4, back: 139.2, cho2: 153.6, outro: 179.2, end: 197.47 };
// 第 li 句的开始时间 / 其中某个字的时间（来自人声对齐）
const LT = i => D.lyrics[i].words[0].t, WT = (i, k) => D.lyrics[i].words.at(k).t;
const LI = s => { const i = D.lyrics.findIndex(l => l.text.replace(/ /g, '').startsWith(s)); if (i < 0) throw new Error('没有这句：' + s); return i; };

// ---- 退了多远。关键点：[第几拍, 退过几盏灯, 每拍几盏]，中间三次插值，所以灯永远落在拍子上
const KEYS = [[0, 0, 0], [32, 12, 1], [88, 68, 1], [90, 71, 2], [92, 75, 2], [94, 81, 4], [96, 89, 4], [98, 93.5, .3], [128, 102.5, .3], [128, 103, 1], [173, 148, 1], [174, 148.5, 0], [175, 148, -1], [190, 133, -1], [192, 132, 0], [260, 132, 0]];
function travel(t) {
  const b = t / BEAT; let i = 0; while (i < KEYS.length - 2 && b >= KEYS[i + 1][0]) i++;
  const [b0, p0, v0] = KEYS[i], [b1, p1, v1] = KEYS[i + 1], h = b1 - b0; if (!h) return p1 * GAP; const s = clamp((b - b0) / h), s2 = s * s, s3 = s2 * s;
  return GAP * ((2 * s3 - 3 * s2 + 1) * p0 + (s3 - 2 * s2 + s) * h * v0 + (-2 * s3 + 3 * s2) * p1 + (s3 - s2) * h * v1);
}
const speed = t => (travel(t + .02) - travel(t - .02)) / .04;
const P_MOUTH = travel(T.cho1);

// ---- 每一刻的世界：默认值 + 每句歌词发生的事
const SOD = [1, .56, .17], ICE = [.55, .72, 1], RED = [1, .16, .06], GRN = [.10, 1, .52], WHT = [1, .95, .86];
const mix3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
const L0 = {}; const at = s => L0[s] ??= LI(s);
const WIRE = [T.cho2 + 6.4, T.cho2 + 12.8];                                            // 第二段副歌「锁链太吵，斩断了我的丝线」：沿线的电线杆
function env(t) {
  const p = travel(t), kick = hitOf(D.kicks, t, 9), snare = hitOf(D.snares, t, 12), e = {
    t, p, mouth: -1, bend: .0006 * Math.sin(t * .13), lampK: 1, dead: 0, ring: 0, ringOn: 0, ringR: 11.5, blue: 0, dawn: 0, hit: 0, row: 0, out: 0,
    lampC: SOD, R: 3.05, wet: 0, flood: 0, fire: 0, fireZ: -99, sig: 0, dim: 1, ash: 0, snow: 0, chain: 0, cold: 0, soil: 0, leak: 0, lfar: 1e3, wire: 0, season: [1, 1, 1], pierce: 0, frame: 0,
    x: 0, y: 0, pitch: 0, yaw: 0, roll: 0, f: .86 };
  const L = s => LT(at(s)), E = s => { const l = D.lyrics[at(s)].words; return l.at(-1).e; };
  if (t < T.drop) { e.lampK = .15 + .85 * seg(t, 8, T.drop); e.dead = 1 - seg(t, 21, T.drop); e.bend *= seg(t, 14, T.drop); }
  if (t >= T.drop && t < T.cho1) {
    e.hit = kick; e.f = .86 - .03 * kick; e.dim *= 1 + .16 * snare;
    let a = L('在你视线里失踪'), b = L('任凭灰烬'), c = L('我想着过去');
    e.dim *= 1 - .93 * win(t, WT(at('在你视线里失踪'), 5), b, .05, .2);                     // 失踪：灯全灭，只剩字
    e.ash = win(t, b, c + .4, .2, .9); e.lampC = mix3(SOD, RED, .75 * e.ash); { const k = win(t, b, c + .7, 2.5, .7); e.dim *= 1 - .45 * k + .12 * k * Math.sin(t * 11) * Math.sin(t * 4.3); }
    a = L('却喝下所有罪'); b = L('我想拥抱自己'); e.flood = win(t, a - .4, b + 1.2, .8, 1.2);                  // 喝下：隧道灌满水
    a = L('直到我崩溃'); b = L('直到在清醒中'); const br = win(t, a, b, .1, .1); e.dim *= lerp(1, .25 + 1.1 * Math.pow(Math.sin((t - a) * Math.PI * 2.5), 2), br);
    a = b; b = L('也只能一个人'); e.R -= .95 * win(t, a, b + .3, 2.4, .35);                                                                // 扼杀：隧道收紧
    a = L('你会把我的那些'); b = L('是你把我燃烧'); { const k = win(t, a, b + .2, .5, .4); e.lampC = mix3(e.lampC, ICE, .8 * k); e.flood = Math.max(e.flood, k); e.ash = Math.max(e.ash, k); e.cold = k; }   // 毁到梦里：冷光，满地积水，碎屑飘着
    a = b; b = L('是你把我救赎'); const fi = win(t, a, b, .15, .6); e.lampC = mix3(e.lampC, RED, .8 * fi); e.fireZ = t > a && t < b + 1 ? 2 + (t - a) * 13 : -99; e.f -= .10 * fi;    // 燃烧：一圈火往后跑
    a = b; b = L('只能不断认输'); const dn = win(t, a + .5, b, 1.6, .3); e.soil = dn; e.dim *= 1 - .75 * seg(t, WT(at('是你把我救赎'), -2), b) * (1 - seg(t, b, b + .3));   // 推到土里：土往下掉，灯一点点被埋住
    a = L('忍住早已'); b = L('不断忍住'); e.leak = win(t, a, b + .4, .15, .5); e.flood = Math.max(e.flood, win(t, a - .2, b + .6, .5, .6)); e.dim *= 1 - .22 * e.leak;                                   // 流泪的眼：隧道顶上漏水
    a = L('指数飙升'); const up = seg(t, 70.4, 76); e.f -= .34 * up; e.lampC = mix3(e.lampC, mix3(RED, [1, .36, .12], seg(t, 74.4, 76.6)), .9 * seg(t, a, a + 1.5)); e.pierce = seg(t, WT(at('我没法去逃跑'), 8), T.cho1 - .1); e.dim *= 1 + up * .45;
  }
  if (t >= T.cho1 && t < T.v2) {
    e.mouth = p - P_MOUTH + .6; e.bend *= 1 - seg(t, T.cho1, T.cho1 + 2); e.f = lerp(.52, .86, seg(t, T.cho1, T.cho1 + 1.8)); e.dim = lerp(1.5, 1, seg(t, T.cho1, T.cho1 + 1));
    e.y = 1.1; const a = L('你在我的周围点燃了一圈引线'.slice(0, 6)); e.ringOn = t > a + .6 ? 1 : 0; e.ring = lerp(.14, 1, clamp((t - a - .6) / 6.6)); e.frame = win(t, T.cho1, 81, .05, 2.5);
  }
  if (t >= T.v2 && t < T.cho2) {
    e.mouth = 0; e.blue = 1; e.lampC = ICE; const rv = t >= T.back; e.hit = kick; e.f = .84 - .03 * kick; e.bend = 0;
    if (!rv) {
      let a = L('走过了多少'), b = L('想要把未来'); if (t >= a && t < b) { const q = Math.min(3, Math.floor((t - a) / ((b - a) / 4))); e.season = [[1.25, .72, 1.0], [.45, 1.25, .75], [1.75, .70, .22], [1.35, 1.35, 1.25]][q]; e.snow = 1; e.sq = q; }   // 换季：四季各一拍
      a = L('让风和留恋'); b = L('怎么找不到'); e.chain = win(t, a - .8, b + 1, .5, .8);
      a = L('怎么找不到'); b = L('最后却只剩'); if (t >= a - .05 && t < b + .3) e.lfar = lerp(100, 3.5, Math.pow(clamp((t - a) / (b - a - .35)), .55));   // 终点：路灯从最远处一盏盏灭过来
      a = L('最后却只剩火焰'); if (t > a + .3) e.lfar = 1e3; e.fire = seg(t, a + .3, WT(at('最后却只剩火焰'), -2)) * (1 - seg(t, T.back - .3, T.back + .5)); e.f -= .12 * e.fire; e.lampC = mix3(ICE, SOD, e.fire);
    } else {
      e.fire = 1 - seg(t, T.back - .3, T.back + .5); e.f -= .12 * e.fire; e.lampC = mix3(ICE, SOD, e.fire);
      const a = L('梦里回到当初'.slice(0, 4)), b = L('我会忍住开口'); if (t >= a && t < b) { e.mouth = -1; e.blue = 0; e.lampC = SOD; e.flood = .5; }               // 梦里回到当初：隧道回来了
      e.dream = win(t, a, b, .05, .05);
    }
  }
  if (t >= T.cho2) {
    e.mouth = 900; e.bend = 0; e.row = 11 * seg(t, T.cho2 - .5, T.cho2 + 1.5); const a = LT(D.lyrics.length - 2), z = LT(D.lyrics.length - 1);
    e.ringOn = t > a + .5 ? 1 : 0; e.ring = lerp(.14, 1, clamp((t - a - .5) / (z - a + .1))); e.ringR = lerp(11.5, 4.6, seg(t, z, 179)); e.dawn = seg(t, 158, 179); e.y = 1.1; if (t >= WIRE[0] && t < WIRE[1]) { e.wire = 1; e.row = 0; e.dawn = 2.3; }
  }
  if (t >= T.outro) { const k = (t - T.outro) / BEAT; e.dawn = 1 - seg(t, T.outro, 186); e.ringOn = 1 - seg(t, T.outro, 183); e.row = t > 193.6 ? 0 : clamp(11 - Math.floor(k / 1.5), 1, 11); e.out = clamp((t - T.outro) / 13.5) || 1e-4; }
  return e;
}
// ---- 相机：先滚转、再俯仰、再偏航
const GEO = { floor: -2.15, cy: .15 };
function camMat(e) {
  const [cr, sr, cp, sp, cy, sy] = [Math.cos(e.roll), Math.sin(e.roll), Math.cos(e.pitch), Math.sin(e.pitch), Math.cos(e.yaw), Math.sin(e.yaw)];
  const f = v => { let [x, y, z] = v; [x, y] = [x * cr - y * sr, x * sr + y * cr];[y, z] = [y * cp + z * sp, -y * sp + z * cp];[x, z] = [x * cy + z * sy, -x * sy + z * cy]; return [x, y, z]; };
  return [f([1, 0, 0]), f([0, 1, 0]), f([0, 0, 1])];                                       // 三个列向量
}
// 世界坐标（x, y, 深度 z）→ 画布像素 [x, y, 每米像素]；在镜头后面返回 null
function proj(x, y, z, e) {
  const p = [x + e.bend * z * z - e.x, y - e.y, z], [a, b, c] = e.M.map(m => m[0] * p[0] + m[1] * p[1] + m[2] * p[2]); if (c < .12) return null;
  const q = e.f * H / c; return [W / 2 + a * q, H * .47 - b * q, q];
}
