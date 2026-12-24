// node render.js [workers] [v2]  -> out/cookable_ad_9x16.mp4 or out/cookable_ad_v2_9x16.mp4  (1080x1920, 60 fps, 4-sample 180-degree motion blur)
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs');
const FPS=60,V2=process.argv[3]==='v2',DUR=V2?38:24,N=DUR*FPS,SUB=4,W=+process.argv[2]||4,D=__dirname,O=D+'/out',TAG=V2?'v2_':'';
// largest change between shutter open and close; under a third of a pixel, one capture stands for all four
const MOVE=([a,b])=>{const g=t=>{seek(t);return[...document.querySelectorAll('#stage [style]')].map(e=>(e.getAttribute('style').match(/-?[\d.]+(?:e-?\d+)?/g)||[]).map(Number))},A=g(a),B=g(b);let m=0;A.forEach((r,i)=>{if(r.length!==B[i].length)m=99;else r.forEach((x,k)=>{const d=Math.abs(x-B[i][k]);m=Math.max(m,Math.abs(x)<8?d*500:d)})});return m};
const run=async w=>{const a=Math.floor(N*w/W),z=Math.floor(N*(w+1)/W),b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>{console.error(e.message);process.exit(1)});await p.goto(`file://${D}/${V2?'ad_v2':'ad'}.html#render`);await p.waitForFunction('window.ready');
 const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',''+FPS*SUB,'-i','-','-vf',`tmix=frames=${SUB},select='eq(mod(n,${SUB}),${SUB-1})',setpts=N/${FPS}/TB,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p`,'-r',''+FPS,'-c:v','libx264','-crf','6','-preset','veryfast',`${O}/${TAG}part${w}.mkv`],{stdio:['pipe','inherit','inherit']});
 const c=await p.context().newCDPSession(p);
 for(let i=a;i<z;i++){const still=await p.evaluate(MOVE,[i/FPS,(i+.375)/FPS])<.33;let data;for(let s=0;s<SUB;s++){if(!still||!s){await p.evaluate(t=>seek(t),(i+(still?.19:s/SUB*.5))/FPS);({data}=await c.send('Page.captureScreenshot',{format:'jpeg',quality:98}))}if(!f.stdin.write(Buffer.from(data,'base64')))await new Promise(r=>f.stdin.once('drain',r))}if((i-a)%90==0)console.log(w,i-a,'/',z-a)}
 f.stdin.end();await new Promise((r,j)=>f.on('close',c=>c?j(c):r()));await b.close()};
(async()=>{fs.mkdirSync(O,{recursive:true});await Promise.all([...Array(W).keys()].map(run));
 fs.writeFileSync(O+`/${TAG}parts.txt`,[...Array(W).keys()].map(w=>`file ${TAG}part${w}.mkv`).join('\n'));
 execFileSync('ffmpeg',['-v','error','-y','-f','concat','-i',O+`/${TAG}parts.txt`,'-i',O+`/${TAG}mix.wav`,'-vf','lutyuv=y=min(val+2\,235)','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-af','alimiter=limit=0.66:level=0:attack=2:release=60,aresample=48000','-c:a','aac','-b:a','320k','-t',''+DUR,'-movflags','+faststart',O+`/cookable_ad_${TAG}9x16.mp4`],{stdio:'inherit'});console.log('done')})();
