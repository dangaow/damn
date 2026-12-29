'use strict';
// 插进来的场景：全部是有纵深的立体空间，机位固定。[开始, 结束, 画法, 参数]
const cutAt = s => LT(LI(s)) - .05;
const SHOTS = [
  [cutAt('我想着过去'), cutAt('我想看着你'), 'car', { mode: 0 }],            // 夜里没人的车厢，窗外的灯一道道扫进来
  [cutAt('悔不当初'), cutAt('回头带走'), 'corr', {}],                         // 走不出去的地下通道，最后亮起出口牌
  [cutAt('回头带走'), cutAt('心跳的'), 'car', { mode: 1 }],                   // 回头：车厢里面；窗上下起雨
  [cutAt('心跳的'), cutAt('走过了多少'), 'eq', {}],                           // 声音顺着隧道往深处传
  [cutAt('想要把未来'), cutAt('把爱和照片'), 'stair', {}],                    // 看不到底的旋转楼梯
  [cutAt('把爱和照片'), cutAt('悲伤一年'), 'room', {}],                       // 门关上
  [cutAt('确认退出'), cutAt('挣脱'), 'corr', { exit: 1 }],
  [cutAt('挣脱'), cutAt('梦里回到'), 'bridge', {}],                           // 冲过钢架桥
];
const shotAt = t => SHOTS.find(s => t >= s[0] && t < s[1]) || null;
const EXIT = LT(LI('唯一出口'));
const px = (x, y, z, f) => [W / 2 + x / z * f * H, H * .47 - y / z * f * H, f * H / z];
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };

const SHOT = {
  corr(g, t, s) {
    const ex = s[3].exit, on = ex ? 1 : seg(t, EXIT - .03, EXIT + .05), walk = ex ? 0 : Math.min(t, EXIT + .1) - s[0], z = ex ? 3.4 : 5.2 - (EXIT + .1 - Math.min(t, EXIT + .1)) * 1.5;
    if (z > .9) { const [x, y, k] = px(0, .80, z, .9), w = 2.1 * k, h = .56 * k; g.fillStyle = '#0a0f0d'; for (const sx of [-.75, .75]) g.fillRect(x + sx * k - .012 * k, y - 1.2 * k, .024 * k, 1.2 * k); rr(g, x - w / 2, y - h / 2, w, h, .04 * k); g.fill();
      const c = [24, 196, 112].map(v => v * lerp(.10, 1, on)); g.fillStyle = `rgb(${c})`; rr(g, x - w / 2 + .03 * k, y - h / 2 + .03 * k, w - .06 * k, h - .06 * k, .02 * k); g.fill();
      g.fillStyle = `rgba(240,255,246,${lerp(.16, 1, on)})`; g.font = `900 ${.36 * k}px "Noto Sans SC"`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('← 退路', x, y + .02 * k); }
    return { P: walk * 1.5, grn: on, zs: Math.max(z, .5) };
  },
  car(g, t, s) { const u = t - s[0], b = s[3].mode === 1, r = LT(LI('雨再大')); return { mode: s[3].mode, k1: b ? .55 - .30 * seg(t, r - .1, r + .4) : .10, k2: b ? seg(t, r - .1, r + .3) : 0, k3: 3 + u * (b ? 8.75 : 7) }; },
  eq(g, t) { const h = []; for (let r = 0; r < 24; r++) for (let b = 0; b < 20; b++) h.push(specAt(t - r * .035, b)); return { hist: h }; },
  stair(g, t, s) { const c = LT(LI('逃不出')), v = Math.max(0, t - c + .1); return { k1: (t - s[0]) * 3.4 + .6, k2: seg(t, c - .1, c + .15), k3: v * 1.25 + v * v * .8 }; },
  room(g, t) { const u = t - WT(LI('把爱和照片'), 5); return { k1: 1 - ease((u + .95) / .95), k2: u < 0 ? 0 : .35 + .65 * Math.pow(Math.max(0, Math.cos(u * Math.PI / .8)), 4) }; },
  bridge(g, t, s) { return { P: 600 - (t - s[0]) * 19 }; },
};
