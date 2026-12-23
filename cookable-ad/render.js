// node render.js [workers]  -> out/cookable_ad_9x16.mp4  (1080x1920, 60 fps, 4-sample 180-degree motion blur)
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs');
const FPS=60,N=24*FPS,SUB=4,W=+process.argv[2]||4,D=__dirname,O=D+'/out';
const run=async w=>{const a=Math.floor(N*w/W),z=Math.floor(N*(w+1)/W),b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>{console.error(e.message);process.exit(1)});await p.goto(`file://${D}/ad.html#render`);await p.waitForFunction('window.ready');
 const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',''+FPS*SUB,'-i','-','-vf',`tmix=frames=${SUB},select='eq(mod(n,${SUB}),${SUB-1})',setpts=N/${FPS}/TB,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p`,'-r',''+FPS,'-c:v','libx264','-crf','6','-preset','veryfast',`${O}/part${w}.mkv`],{stdio:['pipe','inherit','inherit']});
 const c=await p.context().newCDPSession(p);
 for(let i=a;i<z;i++){for(let s=0;s<SUB;s++){await p.evaluate(t=>seek(t),(i+s/SUB*.5)/FPS);const {data}=await c.send('Page.captureScreenshot',{format:'jpeg',quality:98});if(!f.stdin.write(Buffer.from(data,'base64')))await new Promise(r=>f.stdin.once('drain',r))}if((i-a)%90==0)console.log(w,i-a,'/',z-a)}
 f.stdin.end();await new Promise((r,j)=>f.on('close',c=>c?j(c):r()));await b.close()};
(async()=>{fs.mkdirSync(O,{recursive:true});await Promise.all([...Array(W).keys()].map(run));
 fs.writeFileSync(O+'/parts.txt',[...Array(W).keys()].map(w=>`file part${w}.mkv`).join('\n'));
 execFileSync('ffmpeg',['-v','error','-y','-f','concat','-i',O+'/parts.txt','-i',O+'/mix.wav','-vf','lutyuv=y=min(val+2\,235)','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-af','alimiter=limit=0.66:level=0:attack=2:release=60,aresample=48000','-c:a','aac','-b:a','320k','-t','24','-movflags','+faststart',O+'/cookable_ad_9x16.mp4'],{stdio:'inherit'});console.log('done')})();
