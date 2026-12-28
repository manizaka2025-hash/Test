// node render.js <concept> [fps]          full render to output/<concept>.mp4
// node render.js <concept> --stills       contact sheet only
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs'),path=require('path');
(async()=>{const k=process.argv[2],st=process.argv[3]=='--stills',fps=st?30:+(process.argv[3]||30),dir=__dirname;
const env=JSON.parse(fs.readFileSync(`${dir}/output/${k}.env.json`));const br=await chromium.launch(),pg=await br.newPage();
pg.on('pageerror',e=>{console.error(k,e.message);process.exitCode=1});
await pg.goto('file://'+path.join(dir,'index.html'));await pg.evaluate(([k,e])=>init(k,e),[k,env]);
const n=Math.round(18*60/112.5*fps),sel=st?[.6,2.4,3.6,4.6,6.7,7.5,8.5,9.5,10.5,11.1,11.35,11.6,11.85,12.1,13.15,16].map(b=>Math.round(b*60/112.5*30)):[...Array(n).keys()];
const args=st?['-vf','scale=270:-1,tile=8x2','-frames:v','1',process.env.SHEET||`${dir}/output/${k}.jpg`]:['-i',`${dir}/output/${k}.wav`,'-c:v','libx264','-preset','medium','-crf','17','-threads','2','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','256k','-t',String(n/fps),'-movflags','+faststart',`${dir}/output/${k}.mp4`];
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',String(fps),'-i','-',...args],{stdio:['pipe','inherit','inherit']});const t0=Date.now();
for(const i of sel){const d=await pg.evaluate(([i,f])=>frame(i,f),[i,fps]);if(!ff.stdin.write(Buffer.from(d.slice(23),'base64')))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await br.close();console.log(k,sel.length,'frames',((Date.now()-t0)/1e3).toFixed(1)+'s')})();
