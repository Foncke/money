const {chromium}=require('/opt/node-tools/node_modules/playwright');const {spawn}=require('child_process');
(async()=>{const [a,b,out]=process.argv.slice(2).map((v,i)=>i<2?+v:v);
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','60','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','10','-pix_fmt','yuv420p','-r','60',out],{stdio:['pipe','inherit','inherit']});
const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await br.newPage({viewport:{width:600,height:900}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8765/index.html?scale=1');await p.waitForFunction('window.READY===true',null,{timeout:300000});
const t0=Date.now();
for(let i=a;i<b;i++){const d=await p.evaluate(i=>renderFrame(i,.96),i);const buf=Buffer.from(d.slice(d.indexOf(',')+1),'base64');
 if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
 if((i-a)%60==0)console.log(out,i,((Date.now()-t0)/(i-a+1)).toFixed(0),'ms/f');}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await br.close();console.log('DONE',out)})();
