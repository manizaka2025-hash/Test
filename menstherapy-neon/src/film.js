// film(t) returns everything on screen at time t. 1 unit = 100 px of card artwork. Dark: neon rims, orbit rings, light beams.
import {Vector3} from 'three'
export const DUR=28
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,p)=>a+(b-a)*p
const E={go:p=>E.io3(p**.6),io:p=>p<.5?16*p**5:1-(-2*p+2)**5/2,io3:p=>p<.5?4*p**3:1-(-2*p+2)**3/2,out:p=>1-(1-p)**4,in:p=>p**3,lin:p=>p,s:p=>p*p*(3-2*p),back:p=>1+2.2*(p-1)**3+1.2*(p-1)**2}
const pr=(t,a,b,e='io')=>E[e](cl((t-a)/(b-a)))
const kf=(t,k)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<k[i][0]){const p=E[k[i][2]||'io']((t-k[i-1][0])/(k[i][0]-k[i-1][0])),a=k[i-1][1],b=k[i][1];return Array.isArray(a)?a.map((x,j)=>mix(x,b[j],p)):mix(a,b,p)}return k.at(-1)[1]}
const v=h=>new Vector3((h>>16&255)/255,(h>>8&255)/255,(h&255)/255)
const wob=(t,s,a)=>[Math.sin(t*.9+s)*a,Math.sin(t*1.1+s*2.1)*a]
const mixc=(a,b,p)=>[16,8,0].reduce((s,k)=>s|Math.round(mix(a>>k&255,b>>k&255,p))<<k,0)
const G=0xf47920,Y=0xffb066,R_=0xe0481c
// times of the calendar cell, the slots round the dial (clockwise) and the coaches
const DAY=[3.5,-.64],SLOT=[[-6.0,-2.35],[-7.0,.5],[-6.0,3.35],[6.0,3.35],[7.0,.5],[6.0,-2.35]],TEAM=['desmond','josh','marc','eugene','tim']
export const TT={ignite:.5,burst:3.0,m1:6.35,tap:9.9,m2:10.85,tap2:14.3,m3:15.35,tap3:19.6,m4:20.2,m5:23.85,press:26.6}
export function film(t){
  const slabs=[],rings=[],leafs=[],texts=[];let dyn=null
  const orb=(p,R,o,c=G,z=0)=>rings.push({p,R,o,c,w:.025,g:.13,k:.8,a0:.6,fa:.95,ft:c==Y?0xffe7cc:c==R_?0xff9a6a:0xffc08a,fb:c==Y?0x6b3a14:c==R_?0x4a1206:0x5a2408,z})
  const orbit=(c,R,o,opt={})=>rings.push({p:c,R,o,w:opt.w??.028,g:opt.g??.2,a0:opt.a0??0,k:opt.k??1.2,arc:opt.arc??1,c:opt.c??G,q:opt.q,z:opt.z??-.5})
  const emblem=(o)=>{leafs.push({...o,leaf:1,top:0xf4efea,bot:0xe6d2c2,rim:0xff9a50});leafs.push({...o,leaf:1,top:0xff8c35,bot:0xe8640f,rim:0xff9a50,z:o.z+.01})}
  const TOP=0x33180a,BOT=0x100704
  // ---- 1. the emblem ignites, a ring draws around it
  if(t<3.3){const a=pr(t,.35,1.5,'out'),out=pr(t,2.75,3.2,'in')
    emblem({p:[0,mix(-.6,0,a),mix(-3,0,a)+out*2],q:[.05,mix(-1.5,0,a)+Math.sin(t*1.2)*.10,mix(1.6,0,a)],s:mix(1.35,1.9,a)*(1-out*.75),hot:(1-pr(t,.3,1.4,'out'))*.8+out,o:pr(t,.3,.7,'s')*(1-pr(t,3.05,3.25,'s')),z:1})
    orbit([0,0,-.4],2.95,1-pr(t,2.95,3.1,'s'),{arc:pr(t,1.1,2.4),a0:t*1.3,k:1.4,w:.03,g:.26})}
  // ---- 2. orbit system around the promise
  const ex=pr(t,3.0,4.2,'out')
  if(t>2.95&&t<7){const o=1-pr(t,6.35,6.8,'s')
    rings.push({p:[0,0,-.5],R:mix(2.95,4.05,ex),o,w:.04,g:.3,a0:t*.9+1,k:.9,fa:.55,ft:0x33180a,fb:0x0b0503,c:G,z:-.6})
    orbit([0,0,-1.2],mix(2.9,6.3,ex),o*ex,{a0:t*.5+2.2,k:1.6});orbit([0,0,-2.4],mix(2.9,10.4,ex),o*ex*.55,{a0:-t*.3,k:2.2,c:R_})
    const A=1.1+(t-3)*.34,B=A+3.4;orb([Math.sin(B)*6.3,Math.cos(B)*6.3,-1.1],.95*ex,o,R_,.2);orb([Math.sin(A+1.9)*10.4,Math.cos(A+1.9)*10.4,-2.3],.7*ex,o*.8,Y,.2)
    texts.push({id:'k1',p:cl((t-3.35)/1.0),o:1-pr(t,5.75,6.15,'s'),at:[0,.0,0],k:.92})}
  // the orb the camera chases becomes the calendar
  const m1=pr(t,6.1,7.15),A0=x=>1.1+(x-3)*.34,OA=A0(Math.min(t,6.1)),op=[Math.sin(OA)*6.3,Math.cos(OA)*6.3,-1.0]
  const m2=pr(t,10.6,11.5),winOut=pr(t,10.75,11.5,'in'),W2=[0,-1.35,0]
  if(t>3&&t<11.6){const w=wob(t,2,.025)
    slabs.push({id:'win',p:[mix(op[0],W2[0],m1),mix(op[1],W2[1],m1),mix(op[2],0,m1)-winOut*7],q:[mix(0,-.10,m1)+w[0]*m1,(mix(0,kf(t,[[7.1,.16],[10.2,-.10,'s']]),m1)+w[1]*m1),0],w:mix(2.1*ex,11.8,m1),h:mix(2.1*ex,7.6,m1),r:mix(1.05*ex,.42,m1),d:mix(.1,.24,m1),bev:mix(.04,.09,m1),
      top:0xffc08a,bot:0x5a2408,mix:[TOP,BOT,m1],tint:[mix(.95,.78,m1),mix(.95,.70,m1)],a:['win',pr(t,6.75,7.35,'s')],edge:mix(.8,1.15,m1),ea:kf(t,[[7,-.6],[10,.7,'s']]),frost:3.6,sh:[kf(t,[[7.2,-1],[8.7,1,'s']]),.26],o:1-pr(t,11.1,11.5,'s'),z:.3})}
  const hz=(a,b,c,y,R,col=G)=>{if(t>a&&t<c+.6){const o=pr(t,a,b,'out')*(1-pr(t,c,c+.5,'s'));rings.push({p:[0,y-(1-pr(t,a,b,'out'))*1.6,-2.2],R,o,w:.055,g:.75,a0:0,k:2.6,c:col,fa:.9,ft:0x170b06,fb:0x080402,z:-3})}}
  hz(6.9,8.0,10.75,-3.2,6.6)
  const head=(id,a,b,y=112,k=.72)=>texts.push({id,p:cl((t-a)/1.0),o:1-pr(t,b,b+.3,'s'),y,k})
  if(t>7.1&&t<10.7)head('h1',7.15,9.75)
  // ---- 3. the 14 lifts off the calendar
  const core=[0,.5,0]
  if(t>7.2&&t<10.6){const a=pr(t,7.7,8.7,'back'),ps=kf(t,[[9.75,0],[9.92,1,'s'],[10.25,0,'out']]),sel=pr(t,9.88,10.1,'s')
    slabs.push({id:'d',in:'win',p:[DAY[0],DAY[1],.35+(1-a)*2.5-ps*.2+sel*(1-ps)*.55],q:[0,(1-a)*-1.6,0],w:.86,h:.86,r:.43,d:.14,bev:.05,top:0x7a3510,bot:0x4a1e08,mix:[0xff8f3a,G,sel],tint:[.94,.92],gc:sel>0?Y:G,edge:.7+sel*.8,glow:sel*.12+.10*(1-sel)*(.5+.5*Math.sin(t*6)),a:['d',1],o:cl(a*2),z:1})}
  // ---- 4. the 14 opens into a dial; free times sit round it like hours
  if(t>=10.6&&t<16){const k=pr(t,11.3,12.4,'back'),o=1-pr(t,15.05,15.5,'s')
    slabs.push({id:'core',p:[mix(DAY[0],core[0],m2),mix(-2.1,core[1],m2),mix(.9,0,m2)],q:[0,mix(-.1,0,m2),0],w:mix(.86,6.3,m2),h:mix(.86,6.3,m2),r:mix(.43,3.15,m2),d:.16,bev:.06,top:0xff8f3a,bot:G,mix:[TOP,BOT,m2],tint:[mix(.94,.74,m2),mix(.92,.62,m2)],gc:Y,glow:.12*(1-m2),edge:mix(1.5,1.1,m2),ea:t*.8,a:['dial',pr(t,11.1,11.6,'s'),1,0,0],b:['d',1-pr(t,10.6,10.95,'s')],o,z:.2})
    orbit([core[0],core[1],-.3],3.6,o*k,{arc:pr(t,11.9,13.9,'s')*.999+.001,k:.01,c:Y,w:.045,g:.24,z:.1})
    ;[[5.0,.5,1.5],[7.4,-.33,1.8],[10.2,.24,2.2]].forEach(([R,s,kk],i)=>orbit([core[0],core[1],-1-i*.5],R*mix(.6,1,k),o*k*[.8,.6,.45][i],{a0:t*s*2+i*2,k:kk,c:[G,R_,G][i]}))
    ;[[5.0,.5,.3,G],[7.4,-.28,2.6,R_],[10.2,.2,4.9,Y],[10.2,.2,1.6,G]].forEach(([R,s,a0,c],i)=>{const an=a0+t*s,ap=pr(t,11.8+i*.12,12.6+i*.12,'back');const y=core[1]+Math.cos(an)*R;orb([Math.sin(an)*R,y,-1.2-i*.3],[.26,.3,.4,.3][i]*ap,o*cl(ap*2)*(1-.88*pr(-y,2.9,4.1,'s')),c,-.4)})
    SLOT.forEach((s,i)=>{const hot=i==2;if(hot&&t>=15.1)return;const a=pr(t,11.75+i*.13,12.75+i*.13,'back'),ps=hot?kf(t,[[14.15,0],[14.32,1,'s'],[14.65,0,'out']]):0,sel=hot?pr(t,14.28,14.5,'s'):0,w=wob(t,i*1.7,.05)
      slabs.push({id:'t'+i,p:[mix(0,s[0],a)+w[0]*(hot?1-sel:1),mix(.5,s[1],a)+w[1]*(hot?1-sel:1),.3+(1-a)*-2-ps*.4+sel*(1-ps)*.4],q:[0,s[0]>0?-.16:.16,0],w:3.2,h:1.0,r:.5,d:.16,bev:.06,top:0x4a210c,bot:0x230f06,mix:[0xff8f3a,G,sel*.55],tint:[.8,.7],gc:sel>0?Y:G,edge:.6+sel*1.0,glow:sel*.08,ea:-.4,a:['t'+i,1],o:cl(a*2)*(hot?1:o),z:.6})})
    if(t>12)texts.push({id:'h2',p:cl((t-12.1)/1.0),o:1-pr(t,14.3,14.65,'s'),y:978,k:.68})}
  // ---- 5. 10:00am becomes the booking form
  const m3=pr(t,15.1,16.1),go5=pr(t,19.95,20.7,'in')
  if(t>=15.1&&t<21){const w=wob(t,5,.022),ty=(s,a,b)=>s.slice(0,Math.round(s.length*cl((t-a)/(b-a))))
    slabs.push({id:'form',p:[mix(SLOT[2][0],0,m3),mix(SLOT[2][1],-1.35,m3),mix(.7,0,m3)-go5*6],q:[w[0]*m3-.05*m3,mix(.16,kf(t,[[16,.14],[19.6,-.12,'s']]),m3)+w[1]*m3,0],w:mix(3.2,8.2,m3),h:mix(1.0,7.2,m3),r:mix(.5,.5,m3),top:0xb35a20,bot:0x8a3c0f,mix:[TOP,BOT,m3],tint:[mix(.85,.78,m3),mix(.8,.7,m3)],gc:Y,edge:mix(1.5,1.1,m3),ea:kf(t,[[16,-.6],[19.6,.7,'s']]),a:[t<15.7?'t2':'form',t<15.7?1-pr(t,15.15,15.6,'s'):pr(t,15.75,16.3,'s')],b:['num',t>16.3?1:0],sh:[kf(t,[[16.3,-1],[17.7,1,'s']]),.26],o:1-pr(t,20.3,20.75,'s'),z:.4})
    dyn=x=>{x.fillStyle='#fff';x.font='300 32px K';x.textBaseline='middle';const L=[[ty('Alex Carter',16.7,17.6),254],[ty('alex@example.com',17.9,18.9),407]],on=t<17.75?0:1;L.forEach(([s,y],i)=>{x.fillText(s,88,y);if(i==on&&t<19.2&&(t%.5<.3||t<18.95&&t>17.9||t<17.6)){x.fillStyle='#f47920';x.fillRect(90+x.measureText(s).width,y-20,3,38);x.fillStyle='#fff'}})}
    if(t>16.2&&t<19.95){const a=pr(t,16.5,17.5,'back'),ps=kf(t,[[19.45,0],[19.62,1,'s'],[19.9,0,'out']]),sel=pr(t,19.58,19.8,'s'),rdy=pr(t,18.9,19.2,'s');slabs.push({id:'btn',in:'form',p:[0,-2.45-(1-a)*1.5,.35+(1-a)*2-ps*.25+sel*.25],q:[(1-a)*1.0,0,0],w:7.0,h:1.04,r:.52,d:.16,bev:.06,top:mixc(0xc8784a,0xff8f3a,rdy),bot:mixc(0x9a4a20,G,rdy),tint:[.95,.93],gc:Y,edge:.35+.5*rdy+sel*.6,glow:sel*.12,a:['btn',1],sh:[kf(t,[[18.9,-1],[19.6,1,'s']]),.4],o:cl(a*2),z:1})}
    if(t>16.2&&t<20.2)head('h3',16.3,19.1)}
  hz(15.9,17,20.0,-3.2,6.6)
  // ---- 6. the button becomes the tick, and the coaches come into orbit
  const m4=pr(t,19.95,20.95,'io'),m5=pr(t,23.6,24.6)
  if(t>=19.95&&t<24.9){const c=[0,mix(-3.8,1.75,m4),mix(.6,0,m4)],o=1-pr(t,24.5,24.8,'s'),pc=mix(1.75,2,m5),R=mix(1.5,1.95,m5)
    slabs.push({id:'ok',p:[0,mix(c[1],2,m5),c[2]],q:[0,0,0],w:mix(7.0,2*R,m4),h:mix(1.04,2*R,m4),r:mix(.52,R,m4),d:.2,bev:.07,top:0xff8f3a,bot:G,mix:[TOP,BOT,m5],tint:[.96,.94],gc:Y,edge:.9,glow:.10*(1-m5),ea:t*.6,a:['btn',1-pr(t,19.95,20.25,'s')],b:['tick',pr(t,20.7,21.1,'s')*(1-pr(t,23.6,23.95,'s')),mix(.5,1.0,pr(t,20.7,21.4,'back'))],o,z:.6})
    const k=pr(t,20.7,21.9,'out'),oo=1-pr(t,23.5,24.1,'s')
    for(let i=0;i<3;i++){const u=pr(t,20.85+i*.22,22.3+i*.22,'out');if(u>0&&u<1)orbit([0,1.75,-.4],1.5+u*(5+i*2),(1-u)*.8,{k:.01,c:Y})}
    orbit([0,1.75,-1],mix(1.5,6.9,k),k*oo*.8,{a0:t*.6,k:1.5});orbit([0,1.75,-1.8],mix(1.5,9.6,k),k*oo*.5,{a0:-t*.4+2,k:2,c:R_})
    texts.push({id:'ok',p:cl((t-20.95)/1.0),o:1-pr(t,23.4,23.75,'s'),y:718,k:.86})
    TEAM.forEach((n,i)=>{const a=pr(t,21.1+i*.12,22.2+i*.12,'back'),sd=[-1,-1,1,1,0][i],an=[-1.27,-1.98,1.27,1.98,0][i]+(t-22)*.05*[1,1,-1,-1,0][i];const P=i==4?null:[Math.sin(an)*[7.1,6.9,7.1,6.9][i],1.2+Math.cos(an)*[6.4,8.2,6.4,8.2][i],0];if(!P)return
      texts.push({id:n,w:0,p:cl((t-21.1-i*.12)/.8),o:oo*cl(a*2),at:[P[0]*mix(.5,1,a),mix(1.75,P[1],a),0],k:.95*a*1.0})})
    if(t>21.5)texts.push({id:'h4',p:cl((t-21.9)/1.0),o:1-pr(t,23.4,23.75,'s'),y:905,k:.60})}
  // ---- 7. back into the ring: emblem, name, button
  if(t>24.0){const a=pr(t,24.05,25.0,'back')
    rings.push({p:[0,2,-.3],R:2.0*mix(1,1.06,a),o:pr(t,24.2,24.6,'s'),w:.036,g:.28,a0:t*1.1,k:.9,fa:.8,ft:0x33180a,fb:0x100704,c:G,z:.3})
    orbit([0,2,-1],3.2*mix(.6,1,pr(t,24.4,25.6,'out')),pr(t,24.4,25.2,'s')*.8,{a0:-t*.7,k:1.7});orbit([0,2,-2],9.2*mix(.6,1,pr(t,24.5,25.9,'out')),pr(t,24.5,25.4,'s')*.5,{a0:t*.4+2,k:2.2,c:R_})
    const an=(t-24)*.35+.9,ob=pr(t,24.9,25.7,'back');orb([Math.sin(an)*3.2,2+Math.cos(an)*3.2,-.95],.3*ob,1,Y,.1);orb([Math.sin(-an*.5+5.4)*9.2,2+Math.cos(-an*.5+5.4)*9.2,-1.95],.5*ob,.9,R_,.1)
    emblem({p:[0,2,.3],q:[0,(1-a)*-2.6+Math.sin(t*1.2)*.12,0],s:1.42*a,hot:(1-pr(t,24.1,25,'s'))*.7,o:pr(t,24.05,24.3,'s'),z:2})
    texts.push({id:'wm',p:cl((t-24.7)/.9),o:1,y:716,k:.72})
    const b=pr(t,25.2,26.1,'back'),ps=kf(t,[[26.45,0],[26.62,1,'s'],[27,0,'out']]);if(b>0)slabs.push({id:'go',p:[0,-3.9-(1-b)*1.6,.4-ps*.3],q:[(1-b)*1.1,0,0],w:7.2,h:1.12,r:.56,d:.16,bev:.06,top:0xff8f3a,bot:G,tint:[.97,.96],gc:Y,edge:.4,glow:ps*.2,ea:0,a:['go',1],sh:[kf(t,[[26.7,-1],[27.5,1,'s']]),.45],o:cl(b*2),z:1})}
  // ---- a spark of light is the pointer
  const sp=(k,on,off)=>{if(t>on&&t<off){const p=kf(t,k),o=pr(t,on,on+.3,'s')*(1-pr(t,off-.35,off,'s'));rings.push({p,R:.16,o,w:.12,g:.34,k:.01,c:Y,fa:1,ft:0xffffff,fb:0xfff3b0,z:4})}}
  sp([[8.6,[9,-6,3]],[9.6,[4.1,-2.2,1.9],'io3'],[9.9,[3.72,-2.2,1.05],'in'],[10.3,[4.2,-1.7,2.2],'out']],8.6,10.6)
  sp([[13.0,[-10,-6,3]],[14.0,[-4.2,2.7,2.2],'io3'],[14.3,[-4.55,3.1,.9],'in'],[14.8,[-4.1,3.5,2],'out']],13.0,15.0)
  sp([[18.5,[8,-7,3]],[19.3,[2.4,-3.6,2.2],'io3'],[19.6,[2.1,-3.8,1],'in'],[20,[2.6,-3.4,2.2],'out']],18.5,20.2)
  // ---- camera
  const c=kf(t,[[0,[0,-.4,25,0,0,0]],[2.3,[0,0,20.5,0,0,0],'go'],[3.05,[0,0,11.5,0,0,0],'io3'],[4.3,[0,0,22,0,0,0],'go'],[5.4,[.5,.2,21,.2,.05,0],'s'],[6.2,[5.4,-1.8,9.5,op[0]*.93,op[1]*.93,-1],'io3'],[7.25,[.5,.2,20.5,0,0,0],'go'],[9.7,[-.5,.1,19.6,.15,0,0],'s'],[10.55,[3.2,-1.8,8.2,3.3,-1.9,0],'io3'],[11.6,[0,.3,22.5,0,0,0],'go'],[14.05,[.4,.1,21.6,0,-.05,0],'s'],[15.1,[-5.4,2.9,8.6,-5.9,3.25,0],'io3'],[16.2,[-.7,.2,20.4,0,0,0],'go'],[19.2,[.7,0,19.2,.1,-.1,0],'s'],[19.95,[.4,-3.2,10.8,.2,-3.6,0],'io3'],[21.1,[-.3,0,22,0,0,0],'go'],[23.3,[.3,.1,20.8,0,0,0],'s'],[23.75,[0,1.6,14.5,0,1.7,0],'io3'],[24.9,[0,0,22,0,0,0],'go'],[28,[0,0,20.4,0,0,0],'s']])
  const flash=Math.max(0,1-Math.abs(t-3.08)/.16)**2*.55+Math.max(0,1-Math.abs(t-24.12)/.18)**2*.22
  const warm=pr(t,15.3,16.3,'s')*(1-pr(t,20,21,'s'))+pr(t,11,12,'s')*(1-pr(t,15,15.6,'s'))*.6
  const beam=kf(t,[[0,0],[1.4,1.1,'s'],[3,1.3],[4.5,.75],[7.5,.65],[11.6,.8],[16,.65],[24,.7],[25.2,1.15,'s']])
  const pool=kf(t,[[0,[0,-.1,1.6,.0]],[1.2,[0,0,1.6,.16],'s'],[3.5,[0,0,.9,.14]],[7.3,[0,.42,1.4,.34]],[10.6,[0,.42,1.4,.34]],[11.8,[0,.1,.8,.16]],[15,[0,.1,.8,.16]],[16.4,[0,.42,1.2,.34]],[23.3,[0,.42,1.2,.34]],[24.8,[0,.28,1.0,.20]]])
  if(slabs.length>14||rings.length>22||texts.length>12)console.error('limit',t,slabs.length,rings.length,texts.length)
  return{slabs,rings,leafs,texts,dyn,bloom:1-.45*pr(t,20.9,21.4,'s')*(1-pr(t,23.5,24.1,'s')),flash,cam:{p:c.slice(0,3),t:c.slice(3,6),ap:.07},bg:{k:v(0xb8501a).lerp(v(0xc23a16),warm*.5),l:v(0xffc089).lerp(v(0xffb27a),warm*.6),beam,grid:kf(t,[[6.9,0],[7.6,1],[10.6,1],[11.2,0],[15.9,0],[16.6,1],[23.5,1],[24.2,0]]),pool,pan:[c[0]*.03,c[1]*.03],dust:kf(t,[[.3,0],[1.8,1]])}}
}
