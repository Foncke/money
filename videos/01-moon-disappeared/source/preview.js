const {chromium}=require('/opt/node-tools/node_modules/playwright');const fs=require('fs');
(async()=>{const [scale,out,...times]=process.argv.slice(2);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:600,height:900}});p.on('console',m=>console.log('console:',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
let t0=Date.now();await p.goto(`http://localhost:8765/index.html?scale=${scale}`);await p.waitForFunction('window.READY===true',null,{timeout:180000});console.log('load',Date.now()-t0);
for(const t of times){t0=Date.now();const d=await p.evaluate(i=>renderFrame(i,.9),Math.round(+t*60));fs.writeFileSync(`${out}/t${t}.jpg`,Buffer.from(d.split(',')[1],'base64'));console.log(t,Date.now()-t0,'ms')}
await b.close()})();
