// usage: node render.js views.json outprefix   (run from the folder holding canyon-3d.html; needs playwright)
const {chromium}=require('playwright');const fs=require('fs');
const views=JSON.parse(fs.readFileSync(process.argv[2]));const pre=process.argv[3];
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:556,height:960},deviceScaleFactor:1});
await p.goto('file://'+process.cwd()+'/canyon-3d.html');
await p.addStyleTag({content:'#panel,#hint,#labels,#frame{display:none!important}#app{grid-template-columns:1fr!important;grid-template-rows:1fr!important}'});
await p.waitForTimeout(800);await p.evaluate(()=>window.dispatchEvent(new Event('resize')));
for(const v of views){await p.evaluate(v=>window.previs.view(v.cam,v.look,v.lens,v.shot,v.t),v);await p.waitForTimeout(2500);
 await p.locator('#view canvas').screenshot({path:`${pre}_${v.id}.png`});}
await b.close();})();
