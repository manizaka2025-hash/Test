// node shoot.js <outdir> [frame,frame...]  -> raw scene + caption PNGs
const {chromium}=require('playwright'),fs=require('fs'),[,,out,list]=process.argv;
const fr=list?list.split(',').map(Number):[...Array(90).keys()];fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch();let q=[...fr];
await Promise.all([1,2,3].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});
 await p.goto('file://'+__dirname+'/scene.html#render');await p.evaluate(()=>document.fonts.load('800 100px Pop'));
 while(q.length){const f=q.shift(),n=String(f).padStart(3,'0');
  for(const k of['scene','captions']){await p.evaluate(([k,t])=>{r.innerHTML=window[k](t)},[k,f/30]);await p.screenshot({path:`${out}/${k}_${n}.png`,omitBackground:k=='captions'})}}}));
await b.close()})();
