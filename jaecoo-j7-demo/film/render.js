// node film/render.js <outDir> <fps> <worker> <workers> [from] [to]  -> numbered JPEG frames, resumable
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const [out,fps,i,n,a=0,z=1e9]=process.argv.slice(2).map((v,k)=>k?+v:v);fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>{console.error(e.stack);process.exit(1)});await p.route('**/fonts.googleapis.com/**',r=>r.abort());
await p.goto('file://'+path.join(__dirname,'film.html')+(process.env.V?'?v='+process.env.V:''));await p.waitForFunction('window.ready');const N=Math.min(z,Math.round(await p.evaluate('DUR')*fps));
for(let f=a+i;f<N;f+=n){const o=path.join(out,String(f).padStart(5,'0')+'.jpg');if(fs.existsSync(o))continue;const u=await p.evaluate(([t,q])=>grab(t,q),[f/fps,.95]);fs.writeFileSync(o+'.tmp',Buffer.from(u.split(',')[1],'base64'));fs.renameSync(o+'.tmp',o)}
await b.close()})()
