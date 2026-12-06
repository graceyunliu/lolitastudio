// usage: node clip.js path.json outdir
// Renders a camera move through the previs set as numbered PNG frames.
// path.json: {"shot":0,"t":0,"fps":24,"seconds":5,"lens":[18,18],"cam":[[x,y,z],[x,y,z]],"look":[[x,y,z],[x,y,z]],"ease":"inout"}
const {chromium} = require('playwright');
const fs = require('fs');
const P = JSON.parse(fs.readFileSync(process.argv[2]));
const out = process.argv[3];
const from = +(process.argv[4] || 0);
fs.mkdirSync(out, {recursive: true});
const lerp = (a, b, k) => a + (b - a) * k;
const lerp3 = (a, b, k) => [0, 1, 2].map(i => lerp(a[i], b[i], k));
const ease = k => P.ease === 'linear' ? k : (k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: P.w || 720, height: P.h || 1280}, deviceScaleFactor: 1});
  await p.goto('file://' + process.cwd() + '/canyon-3d.html');
  await p.addStyleTag({content: '#panel,#hint,#labels,#frame{display:none!important}#app{grid-template-columns:1fr!important;grid-template-rows:1fr!important}'});
  await p.waitForTimeout(800);
  await p.evaluate(() => window.dispatchEvent(new Event('resize')));
  const n = Math.round(P.fps * P.seconds);
  const box = await p.locator('#view canvas').boundingBox();
  for (let i = from; i < n; i++) {
    const k = ease(n === 1 ? 0 : i / (n - 1));
    const v = {c: lerp3(P.cam[0], P.cam[1], k), l: lerp3(P.look[0], P.look[1], k), m: lerp(P.lens[0], P.lens[1], k)};
    await p.evaluate(([v, shot, t]) => window.previs.view(v.c, v.l, v.m, shot, t), [v, P.shot, P.t]);
    await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
    if (i === from) await p.waitForTimeout(2500);
    await p.screenshot({path: `${out}/f${String(i).padStart(4, '0')}.png`, clip: box});
  }
  await b.close();
})();
