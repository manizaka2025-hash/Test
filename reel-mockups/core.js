const W=1080,H=1920,B=60/112.5,cv=document.getElementById('c');let g=cv.getContext('2d');
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,p)=>a+(b-a)*p;
const P=(b,s,d)=>clamp((b-s)/d);                       // progress in beats
const out=p=>1-Math.pow(1-p,4),inn=p=>p*p*p*p,io=p=>p<.5?8*p**4:1-Math.pow(-2*p+2,4)/2;
const spring=p=>p<=0?0:p>=1?1:1-Math.exp(-6.5*p)*Math.cos(13*p);
const rnd=s=>{const x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x)};
let ENV=[];const lvl=t=>ENV[clamp(Math.floor(t*120),0,ENV.length-1)]||0;
const rect=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};
const rr=(x,y,w,h,r,c)=>{g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()};
const circ=(x,y,r,c,lw)=>{g.beginPath();g.arc(x,y,Math.max(0,r),0,7);if(lw){g.lineWidth=lw;g.strokeStyle=c;g.stroke()}else{g.fillStyle=c;g.fill()}};
const line=(x,y,X,Y,c,w=2)=>{g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke()};
function setF(size,fam,wt=400,ls=0,st='normal'){g.font=`${wt} ${size}px ${fam}`;g.letterSpacing=ls*size+'px';g.fontStretch=st}
function fit(s,maxW,fam,wt=400,ls=0,st='normal',max=900){setF(100,fam,wt,ls,st);const z=Math.min(max,maxW/g.measureText(s).width*100);setF(z,fam,wt,ls,st);return z}
const T=(s,x,y,c,al='center',bl='alphabetic')=>{g.fillStyle=c;g.textAlign=al;g.textBaseline=bl;g.fillText(s,x,y)};
const at=(x,y,r,sx,sy,f)=>{g.save();g.translate(x,y);g.rotate(r);g.scale(sx,sy??sx);f();g.restore()};
const clip=(x,y,w,h,f)=>{g.save();g.beginPath();g.rect(x,y,w,h);g.clip();f();g.restore()};
const buf=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return c};
const into=(c,f)=>{const o=g;g=c.getContext('2d');g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);f();g=o};
const SC={};window.PRE=[];
window.init=async(k,env)=>{ENV=env;window.K=k;await Promise.all(['800 20px Archivo','20px Anton','800 20px Bric','400 20px Bric','20px InstSerif','20px Mono','20px VT','20px Marker','20px Elite','20px Capra','20px Hand'].map(f=>document.fonts.load(f)));for(const f of PRE)await f();window.K=k};
window.frame=(i,fps)=>{const t=(i+.001)/fps;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';SC[K](t/B,t);return cv.toDataURL('image/jpeg',.94)};
