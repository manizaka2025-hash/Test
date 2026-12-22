// node render.cjs <outdir> [fps] [t1,t2,...]  -> art_####.png + cap_####.png
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const out=process.argv[2],fps=+(process.argv[3]||24),only=process.argv[4]&&process.argv[4].split(',').map(Number);fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch({args:['--allow-file-access-from-files']});
 const open=async()=>{const p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.goto('file://'+path.join(__dirname,'scene.html'));await p.evaluate(()=>ready);return p};
 const p0=await open(),M=await p0.evaluate(()=>META);fs.writeFileSync(out+'/meta.json',JSON.stringify({...M,fps}));
 const T=only||Array.from({length:Math.round(M.DUR*fps)},(_,i)=>i/fps);let n=0;
 const work=async p=>{while(n<T.length){const i=n++;for(const[k,f]of[['art','drawArt'],['cap','drawCaps']]){
   const d=await p.evaluate(([f,t])=>{window[f](t);return document.getElementById('c').toDataURL('image/png')},[f,T[i]]);
   fs.writeFileSync(`${out}/${k}_${String(i).padStart(4,'0')}.png`,Buffer.from(d.split(',')[1],'base64'))}}};
 await Promise.all([work(p0),work(await open()),work(await open()),work(await open())]);await b.close()})();
