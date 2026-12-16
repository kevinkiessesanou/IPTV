const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+process.argv[2]+'/index.html');await p.evaluate(()=>window.READY);
fs.writeFileSync(process.argv[3],JSON.stringify(await p.evaluate(()=>window.CUES)));await b.close();})();
