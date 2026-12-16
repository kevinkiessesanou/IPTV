const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');
(async()=>{
 const dir=process.argv[2], out=process.argv[3], FPS=+process.argv[4]||30;
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
 p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+dir+'/index.html');await p.evaluate(()=>window.READY);
 const dur=await p.evaluate(()=>window.DUR);
 fs.writeFileSync(dir+'/cues.json',JSON.stringify(await p.evaluate(()=>window.CUES)));
 const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate',String(FPS),'-c:v','png','-i','-','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
 const N=Math.round(dur*FPS);
 for(let i=0;i<N;i++){await p.evaluate(t=>window.seek(t),i/FPS);const buf=await p.screenshot({type:'png'});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%300==0)console.log('frame',i,'/',N);}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('done');})();
