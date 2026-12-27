// node render.js [--html index.html] [--fps 60] [--stills 1,2.5] [--out out.mp4] [--workers 4] [--scale 1]
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),path=require('path');
const a=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1]};
const fps=+a('fps',60),N=+a('workers',4),out=a('out','out.mp4'),scale=+a('scale',1),html='file://'+path.resolve(a('html','index.html'));
(async()=>{const b=await chromium.launch();
const open=async()=>{const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:scale});p.on('pageerror',e=>{console.error('PAGE',e.message);process.exit(1)});await p.goto(html);await p.evaluate(async()=>{await document.fonts.ready;initFilm();seek(0)});return p};
if(a('stills')){const p=await open(),d=a('dir','stills');fs.mkdirSync(d,{recursive:true});for(const t of a('stills').split(',')){await p.evaluate(t=>seek(t),+t);await p.screenshot({path:`${d}/${(+t).toFixed(2).padStart(5,'0')}.png`})}return b.close()}
const p0=await open(),dur=await p0.evaluate(()=>F.dur);await p0.close();const n=Math.round(dur*fps),parts=[];
await Promise.all([...Array(N)].map(async(_,w)=>{const p=await open(),f0=Math.floor(n*w/N),f1=Math.floor(n*(w+1)/N),f=`${out}.${w}.mkv`;parts[w]=f;
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',fps,'-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','-vf','scale=in_color_matrix=bt601:in_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=gbrp,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f],{stdio:['pipe','inherit','inherit']});
 for(let i=f0;i<f1;i++){await p.evaluate(t=>seek(t),i/fps);const s=await p.screenshot({type:'jpeg',quality:97});if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();await new Promise(r=>ff.on('close',r))}));
fs.writeFileSync(out+'.txt',parts.map(f=>`file '${path.resolve(f)}'`).join('\n'));
execFileSync('ffmpeg',['-y','-loglevel','error','-f','concat','-safe','0','-i',out+'.txt','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',out]);
[...parts,out+'.txt'].forEach(f=>fs.unlinkSync(f));await b.close();console.log('done',out,n,'frames')})();
