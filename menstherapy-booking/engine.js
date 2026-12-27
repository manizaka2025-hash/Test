// Deterministic motion engine: everything is a pure function of t (seconds), via window.seek(t).
// Scene = its own 1920x1080 layer with its own camera. Morph = the hero object leaving scene A,
// flying in screen space, and landing exactly on an object in scene B.
const W=1920,H=1080,clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,p)=>a+(b-a)*p;
const bez=(x1,y1,x2,y2)=>x=>{if(x<=0)return 0;if(x>=1)return 1;let a=0,b=1,u=x;for(let i=0;i<26;i++){u=(a+b)/2;const v=3*(1-u)*(1-u)*u*x1+3*(1-u)*u*u*x2+u*u*u;v<x?a=u:b=u}return 3*(1-u)*(1-u)*u*y1+3*(1-u)*u*u*y2+u*u*u};
const E={io:bez(.76,0,.18,1),out:bez(.16,1,.3,1),in:bez(.6,0,.9,.4),soft:bez(.45,0,.15,1),lin:x=>x,
 spring:x=>x<=0?0:x>=1?1:1-Math.exp(-6.5*x)*Math.cos(9*x)*(1-x)};
const seg=(t,a,d,e=E.out)=>e(clamp((t-a)/d));
const F={scenes:[],morphs:[],ticks:[]};
const $=s=>document.querySelector(s);
function localRect(el,root){let x=0,y=0,e=el;const w=el.offsetWidth,h=el.offsetHeight;while(e&&e!==root){x+=e.offsetLeft;y+=e.offsetTop;e=e.offsetParent}return{x,y,w,h}}
// camera key: {t, at:'#sel'|[x,y], fit:fraction of frame | s:scale, e:easing}
function camAt(sc,t){const k=sc.cam;if(t<=k[0].t)return k[0];for(let i=1;i<k.length;i++)if(t<=k[i].t){const a=k[i-1],b=k[i],p=(k[i].e||E.io)(clamp((t-a.t)/(b.t-a.t)));
  const s=Math.exp(lerp(Math.log(a.s),Math.log(b.s),p));
  // move the pan with the scale so the eye tracks a straight line to the target
  const q=Math.abs(b.s-a.s)<1e-4?p:(1/a.s-1/s)/(1/a.s-1/b.s);return{x:lerp(a.x,b.x,q),y:lerp(a.y,b.y,q),s}}return k[k.length-1]}
const toScreen=(r,c)=>({x:(r.x-c.x)*c.s+W/2,y:(r.y-c.y)*c.s+H/2,w:r.w*c.s,h:r.h*c.s,s:c.s});
const rgb=c=>{const m=c.match(/[\d.]+/g).map(Number);return[m[0],m[1],m[2],m[3]??1]};
function scene(id,t0,t1,cam){F.scenes.push({id,el:$('#'+id),t0,t1,cam})}
function morph(t0,t1,from,to,o={}){F.morphs.push({t0,t1,from,to,...o})}
const tick=f=>F.ticks.push(f);
function init(){
 for(const s of F.scenes)for(const k of s.cam){let r;if(typeof k.at==='string'){r=localRect($(k.at),s.el);k.x=r.x+r.w/2;k.y=r.y+r.h/2}else{[k.x,k.y]=k.at||[W/2,H/2]}
  if(k.fit)k.s=Math.min(W*k.fit/r.w,H*k.fit/r.h);k.s=k.s||1}
 for(const m of F.morphs){m.a=$(m.from);m.b=$(m.to);m.sa=F.scenes.find(s=>s.el.contains(m.a));m.sb=F.scenes.find(s=>s.el.contains(m.b));
  m.ra=localRect(m.a,m.sa.el);m.rb=localRect(m.b,m.sb.el);
  const run=t=>F.ticks.forEach(f=>f(t));const st=e=>{const c=getComputedStyle(e);return{bg:rgb(c.backgroundColor),r:c.borderTopLeftRadius.includes('%')?1e4:parseFloat(c.borderTopLeftRadius)||0}};run(m.t0);m.ca=st(m.a);const A0=m.a.cloneNode(true);run(m.t1);m.cb=st(m.b);const B0=m.b.cloneNode(true);
  for(const [st,r] of [[m.ca,m.ra],[m.cb,m.rb]])st.r=Math.min(st.r,r.w/2,r.h/2);
  m.p=document.createElement('div');m.p.className='proxy';$('#stage').append(m.p);
  const cl=(e,r)=>{const w=document.createElement('div');w.className='pc';w.style.cssText=`width:${r.w}px;height:${r.h}px`;const c=e;c.style.cssText+=';position:absolute;left:0;top:0;margin:0;transform:none;width:100%;height:100%;background:none;box-shadow:none;border-color:transparent;opacity:1';w.append(c);m.p.append(w);return w};
  m.ka=cl(A0,m.ra);m.kb=cl(B0,m.rb)}
}
F.off=0;
function seek(T){const t=T-F.off;
 for(const s of F.scenes){const on=t>=s.t0&&t<s.t1;s.el.style.display=on?'block':'none';if(!on)continue;const c=camAt(s,t);s.c=c;
  s.el.style.transform=`translate(${W/2-c.x*c.s}px,${H/2-c.y*c.s}px) scale(${c.s})`;s.el.style.opacity=1}
 for(const f of F.ticks)f(t);
 for(const m of F.morphs)m.a.style.visibility=m.b.style.visibility='';
 for(const m of F.morphs){const on=t>=m.t0&&t<m.t1;m.p.style.display=on?'block':'none';
  if(t<m.t0){m.b.style.visibility='hidden';continue}
  if(on)m.b.style.visibility='hidden';m.a.style.visibility='hidden';if(!on)continue;
  const q=(t-m.t0)/(m.t1-m.t0),p=E.io(q),A=toScreen(m.ra,camAt(m.sa,t)),B=toScreen(m.rb,camAt(m.sb,t));
  const pw=E.io(Math.pow(q,.92)),ph=E.io(Math.pow(q,1.14)),w=lerp(A.w,B.w,pw),h=lerp(A.h,B.h,ph),cx=lerp(A.x+A.w/2,B.x+B.w/2,p),cy=lerp(A.y+A.h/2,B.y+B.h/2,p)+Math.sin(p*Math.PI)*(m.arc||0);
  const col=m.ca.bg.map((v,i)=>lerp(v,m.cb.bg[i],m.col?E.lin(clamp((q-m.col[0])/(m.col[1]-m.col[0]))):p)),r=lerp(m.ca.r*A.s,m.cb.r*B.s,p);
  m.p.style.cssText=`display:block;left:${cx-w/2}px;top:${cy-h/2}px;width:${w}px;height:${h}px;border-radius:${r}px;background:rgba(${col.map((v,i)=>i<3?Math.round(v):v)});box-shadow:0 ${40*Math.sin(q*Math.PI)}px ${110*Math.sin(q*Math.PI)}px rgba(0,0,0,${.45*Math.sin(q*Math.PI)})${m.glow?`,0 0 0 3px rgba(${m.glow},${Math.sin(q*Math.PI)}),0 0 90px rgba(${m.glow},${.55*Math.sin(q*Math.PI)})`:''}`;
  const put=(k,R,o)=>{const s=Math.min(w/R.w,h/R.h);k.style.transform=`translate(${(w-R.w*s)/2}px,${(h-R.h*s)/2}px) scale(${s})`;k.style.opacity=o};
  put(m.ka,m.ra,1-E.soft(clamp((q-.05)/.42)));put(m.kb,m.rb,E.soft(clamp((q-.36)/.42)));
  m.sa.el.style.opacity=1-E.soft(clamp(q/.34));m.sb.el.style.opacity=E.soft(clamp((q-.45)/.5))}
}
// ---------- animation helpers ----------
const rise=(root,t0,st=.09,d=.85)=>{const L=[...document.querySelectorAll(root+' .ln>span')];tick(t=>L.forEach((e,i)=>{const p=seg(t,t0+i*st,d);e.style.transform=`translateY(${(1-p)*(F.riseY||115)}%) rotate(${(1-p)*3}deg)`}))};
const pop=(els,t0,st=.05,d=.6,y=40,s0=.9)=>tick(t=>els.forEach((e,i)=>{const p=seg(t,t0+i*st,d);e.style.opacity=clamp(p*1.6);e.style.transform=`translateY(${(1-p)*y}px) scale(${lerp(s0,1,p)})`}));
const cursor=(sel,keys,click)=>{const c=$(sel),u=c.querySelector('u'),g=c.querySelector('svg');tick(t=>{keys.forEach(k=>{if(typeof k[1]==='string'){const e=$(k[1]),q=localRect(e,e.closest('.scene'));k.splice(1,3,q.x+q.w*k[2],q.y+q.h*k[3])}});let i=0;while(i<keys.length-1&&t>=keys[i+1][0])i++;const a=keys[i],b=keys[i+1]||a,p=b===a?1:E.io(clamp((t-a[0])/(b[0]-a[0])));
  const x=lerp(a[1],b[1],p),y=lerp(a[2],b[2],p)-Math.sin(p*Math.PI)*46;c.style.transform=`translate(${x}px,${y}px)`;c.style.opacity=clamp((t-keys[0][0])/.25)*(1-clamp((t-click-.25)/.3));
  const k=Math.sin(clamp((t-click+.09)/.24)*Math.PI);g.style.transform=`scale(${1-.18*k})`;g.style.transformOrigin='3px 3px';const r=clamp((t-click)/.6);u.style.opacity=r>0&&r<1?1-r:0;u.style.transform=`scale(${E.out(r)*1.2})`})};
const press=(sel,click,extra)=>tick(t=>{const k=Math.sin(clamp((t-click+.08)/.3)*Math.PI);$(sel).style.transform=`scale(${1-.06*k})`;extra&&extra($(sel),t>=click)});

window.F=F;window.seek=seek;window.initFilm=init;
