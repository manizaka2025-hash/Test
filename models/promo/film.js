// Films the Earth model as a touch-driven screen recording, one exact frame at a time.
// node film.js <outDir> [firstFrame] [lastFrame] [every]   Output 1080x1920, all content inside the central 1080x1350.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');
const [,,out,A='0',Z='99999',EVERY='1']=process.argv,FPS=30,W=540,H=960,SAFE=(H-W*5/4)/2; // SAFE = 142.5 css px above and below
const root=path.join(__dirname,'../dist/earth'),font=fs.readFileSync(path.join(__dirname,'../html/Inside the Earth.html'),'utf8').match(/<style>(@font-face[\s\S]*?)<\/style>/)[1];
const patch=(f,t)=>{const r=(a,b)=>{if(!t.includes(a))throw Error('patch: '+a);t=t.replace(a,b)};
  if(f==='shell.js'){r('const top=$(\'col\').offsetHeight-10',`const top=${SAFE}+$('col').offsetHeight+6`);r("Math.max($('plot').hidden?0:100","Math.max(getComputedStyle($('plot')).display==='none'?0:100");r('bot=foot-20+Math.max(',`bot=${SAFE}+foot-14+Math.max(`);r("base-10+'px'",`base-6+${SAFE}+'px'`);
    r("fh=clean?0:",`fh=clean?${SAFE}:${SAFE}+`);r('camera.setViewOffset(W,H,-(free.x+free.w/2-W/2),-(free.y+free.h/2-H/2),W,H);','window.__off=[-(free.x+free.w/2-W/2),-(free.y+free.h/2-H/2)];');r('y>2&&',`y>${SAFE}&&`);r('    composer.render();','    if(!window.__skip)composer.render();');r('<h2 id="head">','<div id="cap"></div><h2 id="head">')}
  if(f==='app.js'){r('rx:3.3,ry:1.75','rx:4.4,ry:2.1');r("name:'Dig down',set:{cut:120,depth:2891}","name:'Dig down',set:{cut:120,depth:0}");r("field.visible=id==='field';","field.visible=id==='field'&&window.__grow>0;field.scale.setScalar(.3+.7*(window.__grow||0));")} // lines grow out of the core once the camera has pulled back
  if(f==='shell.css')t=t.replaceAll(':hover',':not(*)'); // phones have no hover
  if(f==='index.html'){r(/<link rel="stylesheet" href="https:[^>]*>/.exec(t)[0],'');r('</head>',`<style>${font}
  *{transition:none!important}#frame::after{display:none}
  #col{top:${SAFE}px!important;background:none!important;padding:16px 20px 0!important;max-height:none!important}#level,#head,#text,#eq,#simp{display:none!important}
  h1{margin:0 270px 6px 0!important;font-size:25px!important;white-space:nowrap}
  #tools{top:${SAFE+16}px!important;right:20px!important;width:auto!important;flex-wrap:nowrap!important}#move,#centre{order:0!important}
  #cap{font-weight:500;font-size:35px;line-height:1.08;height:80px;letter-spacing:-.01em;text-wrap:balance;display:flex;align-items:center}
  #read{margin-top:4px!important}#read b{font-size:21px!important}#read div{font-size:15px!important}
  footer{bottom:${SAFE}px!important;background:none!important;padding:8px 14px 24px!important}#chaps button{font-size:17px}#live{font-size:17px}#live .ctl{font-size:17px}
  .pane{left:20px!important;right:20px!important;max-height:none!important;background:#0b0a0ef7!important}#quiz p{font-size:19px!important}#quiz button{font-size:18px}
  #labels span{font-size:16px!important}#plot{left:20px!important;right:20px!important;width:calc(100% - 40px)!important}
  body.probe #plot,body.shadow #plot,body.waves #read,body.waves #live label:nth-child(2),body.shadow #live label:nth-child(1){display:none!important}
  body.end :is(#col,#tools,footer,.pane){visibility:hidden}body.end #labels{display:none}
  .dot{position:fixed;z-index:99;left:-32px;top:-32px;width:64px;height:64px;border-radius:50%;pointer-events:none;background:radial-gradient(#ffffffb8 0 52%,#ffffff60 56% 100%);box-shadow:0 0 0 2px #fff,0 0 0 4px #0007,0 4px 18px #000a;opacity:0}
  .ring{position:fixed;z-index:98;left:-32px;top:-32px;width:64px;height:64px;border-radius:50%;pointer-events:none;border:3px solid #ffb45e;opacity:0}
  #end{position:fixed;z-index:50;left:0;right:0;top:${SAFE+28}px;text-align:center;opacity:0;text-shadow:0 0 14px #000,0 0 4px #000}#end b{display:block;font-weight:500;font-size:56px;line-height:1.05}#end span{display:block;font-size:25px;color:#e9dfd4;margin-top:8px}
  #end2{position:fixed;z-index:50;left:0;right:0;bottom:${SAFE+34}px;text-align:center;font-size:23px;line-height:1.35;opacity:0;color:#ffb45e;text-shadow:0 0 14px #000,0 0 4px #000}
  #end,#end2{pointer-events:none}
  </style></head>`);r('<body>','<body><div class="ring"></div><div class="dot"></div><div class="dot"></div><div id="end"><b>Inside the Earth</b><span>Interactive 3D for school and college</span></div><div id="end2">7 chapters, 2 reading levels<br>Real earthquake physics</div>')}
  return t};
const types={'.js':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json','.jpg':'image/jpeg'};
const srv=http.createServer((q,s)=>{const f=decodeURIComponent(q.url.split(/[?#]/)[0]).slice(1)||'index.html',p=path.join(root,f);if(!p.startsWith(root)||!fs.existsSync(p)){s.writeHead(404);return s.end()}
  s.writeHead(200,{'content-type':types[path.extname(p)]||'application/octet-stream'});s.end(['shell.js','app.js','index.html','shell.css'].includes(f)?patch(f,fs.readFileSync(p,'utf8')):fs.readFileSync(p))});
(async()=>{
  fs.mkdirSync(out,{recursive:true});await new Promise(r=>srv.listen(0,r));
  const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:2});
  p.on('pageerror',e=>{console.log('PAGE',e.message);process.exit(1)});
  await p.addInitScript(()=>{let t=0,q=[],sd=7;Math.random=()=>{sd=(sd*1103515245+12345)%2147483648;return sd/2147483648};window.__dim=1;window.fs0=null;window.__n=0;window.__cur=null;window.__grow=0;performance.now=()=>t;Date.now=()=>1.79e12+t;window.requestAnimationFrame=f=>(q.push(f),q.length);window.__scrolls=[];
    Element.prototype.scrollTo=function(o){if(o.behavior==='smooth')__scrolls.push({e:this,a:this.scrollLeft,b:Math.max(0,Math.min(o.left,this.scrollWidth-this.clientWidth)),t0:t});else this.scrollLeft=o.left};
    window.__step=ms=>{t+=ms;__scrolls=__scrolls.filter(s=>{const u=Math.min(1,(t-s.t0)/450),k=1-(1-u)**3;s.e.style.scrollSnapType='none';s.e.scrollLeft=s.a+(s.b-s.a)*k;return u<1});const r=q;q=[];r.forEach(f=>f(t))}});
  await p.goto(`http://localhost:${srv.address().port}/`);await p.waitForFunction(()=>window.__S?.ch);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
  let n=0,shots=0,mx=W/2,my=H/2;const taps=[],T=Date.now(),ease=u=>u*u*(3-2*u),lerp=(a,b,u)=>a+(b-a)*u;
  let dots=[{x:0,y:0,o:0,s:1},{x:0,y:0,o:0,s:1}],ring=null;
  async function tick(){
    const on=n>=+A&&n<=+Z&&n%+EVERY===0;if(ring&&(ring.t+=1/FPS)>.5)ring=null;
    await p.evaluate(([on,d,r,ms])=>{window.__skip=!on;const D=document.querySelectorAll('.dot');d.forEach((q,i)=>{D[i].style.transform=`translate(${q.x}px,${q.y}px) scale(${q.s})`;D[i].style.opacity=q.o});
      const R=document.querySelector('.ring');R.style.opacity=r?1-r.t/.5:0;if(r)R.style.transform=`translate(${r.x}px,${r.y}px) scale(${1+r.t*r.k})`;const id=__S.ch.id;if(!document.body.classList.contains(id)){document.body.classList.remove('layers','field','probe','waves','shadow');document.body.classList.add(id);__S.refit()}if(__S.ch.id==='field'){fs0??=__n;const u=Math.max(0,Math.min(1,(__n-fs0-14)/34));__grow=u*u*(3-2*u)}else{fs0=null;__grow=0}__n++;
      // glide the model to its new centre instead of jumping
      __cur=__cur&&__n>3?__cur.map((v,i)=>v+(__off[i]-v)*.15):[...__off];__S.camera.setViewOffset(__S.W,__S.H,...__cur,__S.W,__S.H);
      // fade the model back while a full panel is open
      const q=document.getElementById('quiz'),want=!q.hidden&&!q.classList.contains('testing')?0:1;__dim+=(want-__dim)*.25;document.querySelector('canvas:not(#plot)').style.opacity=.12+.88*__dim;document.getElementById('labels').style.opacity=__dim;__step(ms)},[on,dots,ring,1000/FPS]);
    if(on){await p.screenshot({path:`${out}/${String(n).padStart(5,'0')}.png`});shots++}
    n++;if(n>+Z){console.log('shots',shots,'sec each',((Date.now()-T)/1000/shots).toFixed(2));await b.close();srv.close();process.exit(0)}
  }
  const during=async(s,f)=>{const N=Math.round(s*FPS);for(let i=1;i<=N;i++){if(f)await f(i/N);await tick()}},wait=s=>during(s);
  const cap=t=>p.evaluate(t=>{document.getElementById('cap').textContent=t},t);
  const show=async(x,y)=>{const from=dots[0].o>.1?[dots[0].x,dots[0].y]:[x+(x>420?-50:50),y>H-SAFE-130?y-70:y+60];await during(.3,async u=>{const k=ease(u);dots[0]={x:lerp(from[0],x,k),y:lerp(from[1],y,k),o:Math.max(dots[0].o,k*.75),s:1.15};await p.mouse.move(dots[0].x,dots[0].y)})};
  const press=async()=>{dots[0].s=.82;dots[0].o=1;ring={x:dots[0].x,y:dots[0].y,t:0,k:dots[0].y>H-SAFE-90||dots[0].y<SAFE+90?.5:1.6};taps.push(n/FPS);await p.mouse.down()};
  const lift=async()=>{await p.mouse.up();dots[0].s=1.15;await during(.2,u=>{dots[0].o=.75*(1-u)});dots[0].o=0;await p.mouse.move(W/2,4)};
  const box=async s=>{const r=await p.locator(s).boundingBox({timeout:3000});return[r.x+r.width/2,r.y+r.height/2]};
  const tap=async s=>{const[x,y]=typeof s==='string'?await box(s):s;await show(x,y);await press();await wait(.13);await lift()};
  const drag=async(a,b,s)=>{await show(...a);await press();await wait(.08);await during(s,async u=>{const k=ease(u);dots[0].x=lerp(a[0],b[0],k);dots[0].y=lerp(a[1],b[1],k);await p.mouse.move(dots[0].x,dots[0].y)});await wait(.08);await lift()};
  const thumb=async(id,v)=>p.evaluate(([id,v])=>{const e=document.getElementById(id),r=e.getBoundingClientRect(),q=8;return[r.left+q+(r.width-2*q)*(v-e.min)/(e.max-e.min),r.top+r.height/2]},[id,v]);
  const slide=async(id,a,b,s)=>drag(await thumb(id,a),await thumb(id,b),s);
  const chapter=i=>`#chaps button:nth-child(${i})`;
  const pinch=async(cx,cy,g0,g1,s,total)=>{await during(.25,u=>{dots=[-1,1].map(q=>({x:cx+q*g0*.7,y:cy-q*g0*.7,o:u*.95,s:.95}))});ring={x:cx,y:cy,t:0};taps.push(n/FPS);await p.mouse.move(cx,cy);await during(s,async u=>{const g=lerp(g0,g1,ease(u));dots=[-1,1].map(q=>({x:cx+q*g*.7,y:cy-q*g*.7,o:.95,s:.9}));await p.mouse.wheel(0,total/(s*FPS))});await during(.2,u=>dots.forEach(d=>d.o=.95*(1-u)));dots.forEach(d=>d.o=0);await p.mouse.move(W/2,4)};
  // ---- the script
  const marks=[],mark=k=>marks.push([k,+(n/FPS).toFixed(2)]);
  await p.evaluate(()=>{__S.set('cut',0);__S.first=true;__S.turnTo=1.1;document.querySelector('#load')?.remove();document.activeElement.blur()});
  mark('open');await cap('What is really under your feet?');await wait(.7);
  await slide('cut',0,112,1.5);await wait(.3);
  mark('turn');await cap('Open the Earth. Turn it with a finger.');await drag([360,500],[265,470],.9);await wait(.1);await drag([240,470],[400,540],1.1);await wait(.3);
  mark('field');await cap('See the magnetic field its core makes');{const y=(await box(chapter(1)))[1];await show(420,y);await press();const s0=await p.evaluate(()=>document.getElementById('chaps').scrollLeft);await during(.6,async u=>{const k=ease(u);dots[0].x=420-230*k;await p.evaluate(x=>{const e=document.getElementById('chaps');e.style.scrollSnapType='none';e.scrollLeft=x},s0+230*k)});await p.mouse.move(W/2,4);await p.mouse.up();await during(.2,u=>{dots[0].o=.75*(1-u)});dots[0].o=0}
  await tap(chapter(4));await wait(1.5);await drag([220,500],[350,475],1.2);await wait(.3);
  mark('probe');await cap('Dig 6,371 km down to the centre');await tap(chapter(5));await wait(1.1);await slide('depth',0,6371,3);await wait(.6);
  mark('waves');await cap('Set off an earthquake');await tap(chapter(6));await p.evaluate(()=>{__S.set('station',60);__S.set('rate',210)});await wait(4.6);
  mark('shadow');await cap('Find the shadow that shows the core is liquid');await tap(chapter(7));await wait(2.7);
  mark('task');await cap('Predict it. Test it. Understand it.');await tap('#ask');await wait(1);await tap('#quiz > button:nth-of-type(1)');await wait(.6);await tap('#quiz > button:nth-of-type(1)');await wait(1);await tap('#quiz .go');await wait(2.4);
  mark('end');await p.evaluate(()=>{document.getElementById('ask').click();document.body.classList.add('end');__S.go('layers');__S.set('cut',100)});
  await during(1.2,u=>p.evaluate(o=>{end.style.opacity=o;end2.style.opacity=o},Math.max(0,u*1.6-.6)));await drag([200,565],[290,545],1);await wait(1.4);
  fs.writeFileSync(`${out}/timing.json`,JSON.stringify({frames:n,fps:FPS,marks,taps}));console.log('frames',n,'secs',n/FPS,JSON.stringify(marks),'shots',shots);await b.close();srv.close();
})().catch(async e=>{console.log('ERR',e.message.slice(0,600));process.exit(1)});
