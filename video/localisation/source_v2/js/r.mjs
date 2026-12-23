import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';import {spawn} from 'child_process';
const {chromium}=createRequire('/opt/node22/lib/node_modules/')('playwright');
const D=path.dirname(new URL(import.meta.url).pathname),[W,H,mode,a,b,out]=process.argv.slice(2);
const mt={'.js':'text/javascript','.html':'text/html','.json':'application/json','.jpg':'image/jpeg','.otf':'font/otf','.png':'image/png'};
const srv=http.createServer((q,r)=>{const f=path.join(D,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(D)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mt[path.extname(f)]||'text/plain'});fs.createReadStream(f).pipe(r)}).listen(0);
const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await br.newPage({viewport:{width:400,height:400}});p.on('console',m=>/error/i.test(m.type())&&console.error(m.text()));p.on('pageerror',e=>console.error(e.message));
await p.goto(`http://localhost:${srv.address().port}/index.html?w=${W}&h=${H}`);await p.waitForFunction('window.READY',null,{timeout:180000});
const grab=async t=>Buffer.from(await p.evaluate(t=>{frame(t);return document.querySelector('canvas').toDataURL('image/jpeg',.95).split(',')[1]},t),'base64');
if(mode=='p'){console.log(JSON.stringify(await p.evaluate('INFO')));const t0=Date.now();const ts=a.split(',');for(const t of ts)fs.writeFileSync(`${b}_${(+t).toFixed(2).padStart(5,'0')}.jpg`,await grab(+t));console.log((Date.now()-t0)/ts.length,'ms/f')}
else{const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});for(let f=+a;f<+b;f++){const x=await grab(f/30);if(!ff.stdin.write(x))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await br.close();srv.close();
