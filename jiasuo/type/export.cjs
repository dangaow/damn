// node export.cjs 素材目录 输出 起 止 [--shots a,b,c]   页面以 file:// 打开，逐帧取图交给 ffmpeg
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const [dir, out, a, b] = process.argv.slice(2), sh = process.argv.indexOf('--shots'), FPS = 60, T0 = +a, N = Math.round((+b - T0) * FPS), NW = 3;
(async () => {
  const br = await chromium.launch({ args: ['--allow-file-access-from-files', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--use-angle=swiftshader'] }), data = fs.readFileSync(path.join(dir, 't.json'), 'utf8');
  const page = async () => { const p = await br.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => m.type() === 'error' && console.log('CON', m.text())); await p.addInitScript(`window.DATA=${data}`); await p.goto('file://' + path.resolve(__dirname, 'mv.html') + '?a=' + encodeURIComponent('file://' + dir)); await p.evaluate(() => window.ready); return p; };
  const buf = s => Buffer.from(s.split(',')[1], 'base64');
  if (sh > 0) { const p = await page(); for (const t of process.argv[sh + 1].split(',')) fs.writeFileSync(path.join(out, `s${t}.jpg`), buf(await p.evaluate(x => window.frame(x, .92), +t))); await br.close(); return; }
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', FPS, '-i', '-', '-ss', T0, '-t', N / FPS, '-i', process.env.SONG, '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const ps = await Promise.all([...Array(NW)].map(page)), got = {}; let next = 0, w = 0; const t1 = Date.now();
  await Promise.all(ps.map(async p => { while (next < N) { const i = next++; got[i] = buf(await p.evaluate(x => window.frame(x, .97), T0 + i / FPS)); while (got[w]) { if (!ff.stdin.write(got[w])) await new Promise(r => ff.stdin.once('drain', r)); delete got[w++]; } } }));
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await br.close(); console.log('OK', N, ((Date.now() - t1) / 1000).toFixed(0) + 's');
})();
