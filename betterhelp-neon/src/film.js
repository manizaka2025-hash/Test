// film(t) returns everything on screen at time t. 1 unit = 100 px of card artwork. Dark: neon rims, orbit rings, light beams.
import {Vector3} from 'three'
export const DUR=28
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,p)=>a+(b-a)*p
const E={go:p=>E.io3(p**.6),io:p=>p<.5?16*p**5:1-(-2*p+2)**5/2,io3:p=>p<.5?4*p**3:1-(-2*p+2)**3/2,out:p=>1-(1-p)**4,in:p=>p**3,lin:p=>p,s:p=>p*p*(3-2*p),back:p=>1+2.2*(p-1)**3+1.2*(p-1)**2}
const pr=(t,a,b,e='io')=>E[e](cl((t-a)/(b-a)))
const kf=(t,k)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<k[i][0]){const p=E[k[i][2]||'io']((t-k[i-1][0])/(k[i][0]-k[i-1][0])),a=k[i-1][1],b=k[i][1];return Array.isArray(a)?a.map((x,j)=>mix(x,b[j],p)):mix(a,b,p)}return k.at(-1)[1]}
const v=h=>new Vector3((h>>16&255)/255,(h>>8&255)/255,(h&255)/255)
const wob=(t,s,a)=>[Math.sin(t*.9+s)*a,Math.sin(t*1.1+s*2.1)*a]
const G=0x86d8a0,M=0xa6de9b,Y=0xfbe572,TL=0x4fb9ae
export const TT={ignite:.5,burst:3.0,m1:6.35,tap:9.9,m2:10.85,m3:15.35,tap2:19.6,m4:20.2,m5:23.85,press:26.6}
export function film(t){
  const slabs=[],rings=[],leafs=[],texts=[];let num=null
  const orb=(p,R,o,c=G,z=0)=>rings.push({p,R,o,c,w:.025,g:.13,k:.8,a0:.6,fa:.95,ft:c==Y?0xfff3b0:0xd3f7c8,fb:c==Y?0x5a4a10:c==TL?0x123f3d:0x174431,z})
  const orbit=(c,R,o,opt={})=>rings.push({p:c,R,o,w:opt.w??.028,g:opt.g??.2,a0:opt.a0??0,k:opt.k??1.2,arc:opt.arc??1,c:opt.c??G,q:opt.q,z:opt.z??-.5})
  // ---- 1. logo ignites, a ring draws around it
  if(t<3.3){const a=pr(t,.35,1.5,'out'),out=pr(t,2.75,3.2,'in')
    leafs.push({leaf:1,p:[0,mix(-.6,0,a),mix(-3,0,a)+out*2],q:[.05,mix(-1.5,0,a)+Math.sin(t*1.2)*.10,0],s:mix(1.5,2.05,a)*(1-out*.75),top:0xf4fff0,bot:0x7fd68c,rim:Y,hot:(1-pr(t,.3,1.4,'out'))*.8+out*1.0,o:pr(t,.3,.7,'s')*(1-pr(t,3.05,3.25,'s')),z:1})
    orbit([0,0,-.4],2.95,1-pr(t,2.95,3.1,'s'),{arc:pr(t,1.1,2.4),a0:t*1.3,k:1.4,w:.03,g:.26})}
  // ---- 2. the ring opens into an orbit system around the promise
  const ex=pr(t,3.0,4.2,'out')
  if(t>2.95&&t<7){const o=1-pr(t,6.35,6.8,'s')
    rings.push({p:[0,0,-.5],R:mix(2.95,3.75,ex),o,w:.04,g:.3,a0:t*.9+1,k:.9,fa:.55,ft:0x16382a,fb:0x06120d,c:G,z:-.6})
    orbit([0,0,-1.2],mix(2.9,6.3,ex),o*ex,{a0:t*.5+2.2,k:1.6});orbit([0,0,-2.4],mix(2.9,10.4,ex),o*ex*.55,{a0:-t*.3,k:2.2})
    const A=1.1+(t-3)*.34,B=A+3.4;orb([Math.sin(B)*6.3,Math.cos(B)*6.3,-1.1],.95*ex,o,TL,.2);orb([Math.sin(A+1.9)*10.4,Math.cos(A+1.9)*10.4,-2.3],.7*ex,o*.8,G,.2)
    texts.push({id:'k1',p:cl((t-3.35)/1.0),o:1-pr(t,5.75,6.15,'s'),at:[0,.0,0],k:.98})}
  // the orb the camera chases becomes the questionnaire window
  const m1=pr(t,6.1,7.15),A0=x=>1.1+(x-3)*.34,OA=A0(Math.min(t,6.1)),op=[Math.sin(OA)*6.3,Math.cos(OA)*6.3,-1.0]
  const m2=pr(t,10.6,11.5),winOut=pr(t,10.75,11.5,'in')
  const W2=[0,-1.55,0]
  if(t>3&&t<11.6){const w=wob(t,2,.025)
    slabs.push({id:'win',p:[mix(op[0],W2[0],m1),mix(op[1],W2[1],m1),mix(op[2],0,m1)-winOut*7],q:[mix(0,-.10,m1)+w[0]*m1,(mix(0,kf(t,[[7.1,.16],[10.2,-.10,'s']]),m1)+w[1]*m1),0],w:mix(2.1*ex,11.8,m1),h:mix(2.1*ex,7.6,m1),r:mix(1.05*ex,.42,m1),d:mix(.1,.24,m1),bev:mix(.04,.09,m1),
      top:0xc9f5bd,bot:0x1d5138,mix:[0x173a2b,0x07150f,m1],tint:[mix(.95,.78,m1),mix(.95,.66,m1)],a:['win',pr(t,6.75,7.35,'s')],edge:mix(.8,1.15,m1),ea:kf(t,[[7,-.6],[10,.7,'s']]),frost:3.6,sh:[kf(t,[[7.2,-1],[8.7,1,'s']]),.30],o:1-pr(t,11.1,11.5,'s'),z:.3})}
  // horizon glow behind the window (scenes 3, 5, 6)
  const hz=(a,b,c,y,R,col=G)=>{if(t>a&&t<c+.6){const o=pr(t,a,b,'out')*(1-pr(t,c,c+.5,'s'));rings.push({p:[0,y-(1-pr(t,a,b,'out'))*1.6,-2.2],R,o,w:.055,g:.75,a0:0,k:2.6,c:col,fa:.9,ft:0x071710,fb:0x030906,z:-3})}}
  hz(6.9,8.0,10.75,-3.3,6.6)
  // header with the small emblem and two light lines
  const head=(id,a,b,y=118,k=.72)=>texts.push({id,p:cl((t-a)/1.0),o:1-pr(t,b,b+.3,'s'),y,k})
  if(t>7.1&&t<10.7)head('h1',7.15,10.2)
  // ---- 3. answers float off the window
  if(t>7.2&&t<11.6)[0,1,2,3].forEach(i=>{const hot=i==1;if(hot&&t>=10.6)return;const a=pr(t,7.4+i*.12,8.5+i*.12,'back'),go=hot?0:pr(t,10.35+i*.05,11.1+i*.05,'in'),pressd=hot?kf(t,[[9.75,0],[9.92,1,'s'],[10.25,0,'out']]):0,sel=hot?pr(t,9.88,10.1,'s'):0,w=wob(t,i,.03)
    slabs.push({id:'p'+i,in:'win',p:[2.75+w[0]+(1-a)*2+go*6,1.85-i*1.27+w[1],.75+(1-a)*2.5-pressd*.4+sel*(1-pressd)*.55],q:[0,(1-a)*-.9,0],w:5.6,h:1.04,r:.3,d:.16,bev:.06,top:0x2b5b43,bot:0x15362a,mix:[0xfff0a0,0xf3d957,sel*.0],tint:[.7,.6],gc:hot&&sel>0?Y:G,edge:.55+sel*1.1,glow:sel*.22,ea:-.5,a:['p'+i,1],o:cl(a*2)*(1-go),z:1})})
  // ---- 4. the chosen answer folds into the matching core
  const core=[0,.45,0],m3=pr(t,15.1,16.1)
  if(t>=10.6&&t<16){const k=pr(t,11.3,12.4,'back'),o=1-pr(t,15.05,15.5,'s')
    slabs.push({id:'core',p:[mix(2.7,core[0],m2),mix(-.95,core[1],m2),mix(1.25,0,m2)],q:[0,mix(-.1,0,m2),0],w:mix(5.6,6.2,m2),h:mix(1.04,6.2,m2),r:mix(.3,3.1,m2),d:.16,bev:.06,top:0x1f4a36,bot:0x081811,tint:[.7,.6],gc:Y,mix:[0x1b4431,0x07150f,m2],glow:.22*(1-m2),edge:mix(1.6,1.1,m2),ea:t*.8,b:['p1',1-pr(t,10.6,10.95,'s')],o,z:.2})
    orbit([core[0],core[1],-.3],3.55,o*k,{arc:pr(t,11.9,14.1,'s')*.999+.001,k:.01,c:Y,w:.045,g:.24,z:.1})
    ;[[5.1,.5,1.5],[7.2,-.33,1.8],[9.8,.24,2.2]].forEach(([R,s,kk],i)=>orbit([core[0],core[1],-1-i*.5],R*mix(.6,1,k),o*k*[.9,.7,.5][i],{a0:t*s*2+i*2,k:kk,c:[G,TL,G][i]}))
    const N=[3,4,5];[5.1,7.2,9.8].forEach((R,j)=>{for(let i=0;i<N[j];i++){if(j==0&&i==0)continue;const an=i/N[j]*6.283+(t-11)*[.26,-.18,.13][j]+j*.7,ap=pr(t,11.7+j*.25+i*.11,12.5+j*.25+i*.11,'back');orb([core[0]+Math.sin(an)*R,core[1]+Math.cos(an)*R,-1-j*.5+.05],[.52,.44,.5][j]*ap,o*cl(ap*2)*(1-.88*pr(t,12,12.8,'s')*pr(-(core[1]+Math.cos(an)*R),2.9,4.1,'s')*(1-pr(Math.abs(Math.sin(an)*R),4.6,5.8,'s'))),[G,TL,Y][(i+j)%3],.1)}})
    if(t>11.2){const c=1-(1-cl((t-11.7)/2.3))**3;num=Math.round(mix(20000,31556,c)).toLocaleString('en-US');texts.push({id:'num',p:cl((t-11.25)/.7),o,at:[core[0],core[1]+.15,0],k:.95});texts.push({id:'lt',p:cl((t-11.6)/.8),o,at:[core[0],core[1]-1.15,0],k:1.0})}
    if(t>12)texts.push({id:'h2',p:cl((t-12.2)/1.0),o:1-pr(t,14.6,14.95,'s'),y:975,k:.66})}
  // one therapist orb leaves the orbit and becomes the match card
  if(t>11.6&&t<21){const an=.7+(Math.min(t,15.1)-11)*.26,ap=pr(t,11.7,12.5,'back'),w=wob(t,5,.03),go=pr(t,19.95,20.8,'in')
    slabs.push({id:'m',p:[mix(core[0]+Math.sin(an)*5.1,-4.55,m3)-go*9,mix(core[1]+Math.cos(an)*5.1,-1.2,m3),mix(-.9,.2,m3)-go*3],q:[w[0]*m3,mix(0,.26,m3)+w[1]*m3+go*.7,0],w:mix(1.1*ap,6.4,m3),h:mix(1.1*ap,6.7,m3),r:mix(.55*ap,.5,m3),d:mix(.1,.24,m3),bev:mix(.04,.09,m3),top:0xfff3b0,bot:0x8a7420,mix:[0x1c4433,0x081811,m3],tint:[mix(.95,.76,m3),mix(.95,.6,m3)],gc:Y,edge:mix(.9,1.05,m3),ea:-.5,a:['m',pr(t,15.75,16.3,'s'),1,0,-1.05],sh:[kf(t,[[16.3,-1],[17.7,1,'s']]),.3],o:cl(ap*2)*(1-go),z:.4})
    if(t>15.9){const b=pr(t,16.0,17.0,'back');rings.push({in:'m',p:[-1.7,1.95,.35],R:.95*b,o:1-go,w:.03,g:.16,a0:t*1.5,k:.9,c:Y,fa:1,ft:0x2f7d4b,fb:0x133a28,z:1.6});leafs.push({in:'m',leaf:1,p:[-1.7,1.95,.62],q:[0,(1-b)*2,0],s:.66*b,top:0xffffff,bot:0xcff5c4,rim:0xffffff,o:1-go,z:2.4})}}
  hz(15.9,17,20.0,-4.5,7.4)
  // ---- 5. four ways to talk
  const m4=pr(t,19.85,20.9)
  if(t>16){[['msg',0,0],['chat',1,0],['tel',0,1],['vid',1,1]].forEach(([id,x,y],i)=>{const hot=i==3,a=pr(t,16.5+i*.14,17.6+i*.14,'back'),w=wob(t,i*2,.04)
    if(!hot){const go=pr(t,19.8+i*.05,20.6+i*.05,'in');if(t<20.8)slabs.push({id,p:[1.75+x*4.75+w[0]+go*7,.5-y*3.35+w[1]+(1-a)*-3,.2+(1-a)*3],q:[(1-a)*.9,-.2+go*-.6,0],w:4.4,h:3.0,r:.42,top:0x1c4433,bot:0x091a13,tint:[.74,.56],gc:[G,Y,TL][i],edge:.85,ea:.4,a:[id,1],sh:[kf(t,[[17.8+i*.15,-1],[19+i*.15,1,'s']]),.32],o:cl(a*2)*(1-go)})}
    else if(t<24.9){const ps=kf(t,[[19.45,0],[19.62,1,'s'],[19.95,0,'out']]),sel=pr(t,19.58,19.8,'s')*(1-m4),m5=pr(t,23.6,24.6),wv=t>22.0&&t<23.45,cz=mix(0,1,m4)
      slabs.push({id:'v',p:[mix(mix(6.5+w[0],0,m4),0,m5),mix(mix(-2.85+w[1]+(1-a)*-3,-1.15,m4),2,m5),.2+(1-a)*3-ps*.4+sel*.5],q:[(1-a)*.9,mix(mix(-.2,.12,m4)-kf(t,[[20.9,0],[23.5,.22,'s']]),0,m5),0],w:mix(mix(4.4,11.8,m4),3.9,m5),h:mix(mix(3.0,6.9,m4),3.9,m5),r:mix(mix(.42,.45,m4),1.95,m5),top:0x1c4433,bot:0x091a13,tint:[.76,.6],gc:G,edge:.85+sel*.9+m4*.25,glow:sel*.18,ea:mix(.4,t*.5,m4),
        a:['vid',1-pr(t,19.9,20.2,'s')],b:[wv?'v1':'v0',pr(t,20.35,20.85,'s')*(1-pr(t,23.7,24.15,'s'))],sh:[kf(t,[[21,-1],[22.3,1,'s']]),.22],o:cl(a*2)*(1-pr(t,24.5,24.8,'s')),z:.5})}})
    if(t>17&&t<20.2)head('h3',17.0,19.55);if(t>20.8&&t<24)head('h4',20.95,23.35)}
  hz(20.5,21.4,23.55,-2.9,6.7)
  // ---- 6. everything folds back into the ring and the logo
  if(t>24.0){const a=pr(t,24.05,25.0,'back'),c=[0,1.35,0]
    rings.push({p:[0,2,-.3],R:1.95*mix(1,1.06,a),o:pr(t,24.2,24.6,'s'),w:.036,g:.28,a0:t*1.1,k:.9,fa:.8,ft:0x1b4a35,fb:0x07150f,c:G,z:.3})
    orbit([0,2,-1],3.2*mix(.6,1,pr(t,24.4,25.6,'out')),pr(t,24.4,25.2,'s')*.8,{a0:-t*.7,k:1.7});orbit([0,2,-2],9.2*mix(.6,1,pr(t,24.5,25.9,'out')),pr(t,24.5,25.4,'s')*.5,{a0:t*.4+2,k:2.2,c:TL})
    const an=(t-24)*.35+.9,ob=pr(t,24.9,25.7,'back');orb([Math.sin(an)*3.2,2+Math.cos(an)*3.2,-.95],.3*ob,1,Y,.1);orb([Math.sin(-an*.5+5.4)*9.2,2+Math.cos(-an*.5+5.4)*9.2,-1.95],.5*ob,.9,TL,.1)
    leafs.push({leaf:1,p:[0,2,.3],q:[0,(1-a)*-2.6+Math.sin(t*1.2)*.12,0],s:1.3*a,top:0xf4fff0,bot:0x86db92,rim:Y,hot:(1-pr(t,24.1,25,'s'))*.7,o:pr(t,24.05,24.3,'s'),z:2})
    texts.push({id:'wm',p:cl((t-24.7)/.9),o:1,y:706,k:.52});texts.push({id:'h5',p:cl((t-25.0)/1.0),o:1,y:806,k:.60})
    const b=pr(t,25.4,26.3,'back'),ps=kf(t,[[26.45,0],[26.62,1,'s'],[27,0,'out']]);if(b>0)slabs.push({id:'go',p:[0,-4.15-(1-b)*1.6,.4-ps*.3],q:[(1-b)*1.1,0,0],w:3.7,h:1.0,r:.5,d:.16,bev:.06,top:0xa6de9b,bot:0x74c081,tint:[.97,.95],gc:M,edge:.38,glow:ps*.35,ea:0,a:['go',1,.92],sh:[kf(t,[[26.7,-1],[27.5,1,'s']]),.5],o:cl(b*2),z:1})}
  // ---- a spark of light is the pointer
  const sp=(k,on,off)=>{if(t>on&&t<off){const p=kf(t,k),o=pr(t,on,on+.3,'s')*(1-pr(t,off-.35,off,'s'));rings.push({p,R:.16,o,w:.12,g:.34,k:.01,c:Y,fa:1,ft:0xffffff,fb:0xfff3b0,z:4})}}
  sp([[8.6,[9,-6,3]],[9.6,[5.0,-1.15,2.2],'io3'],[9.9,[4.6,-1.25,1.55],'in'],[10.3,[4.9,-.9,2.4],'out']],8.6,10.6)
  sp([[18.4,[9.5,-7,3]],[19.3,[7.7,-3.1,2.2],'io3'],[19.6,[7.4,-3.3,1.2],'in'],[20,[7.7,-3,2.2],'out']],18.4,20.3)
  // ---- camera
  const c=kf(t,[[0,[0,-.4,25,0,0,0]],[2.3,[0,0,20.5,0,0,0],'go'],[3.05,[0,0,11.5,0,0,0],'io3'],[4.3,[0,0,22,0,0,0],'go'],[5.4,[.5,.2,21,.2,.05,0],'s'],[6.2,[5.4,-1.8,9.5,op[0]*.93,op[1]*.93,-1],'io3'],[7.25,[.5,.2,20.5,0,0,0],'go'],[9.7,[-.5,.1,19.6,.15,0,0],'s'],[10.55,[2.6,-1.0,12.2,2.5,-1.0,0],'io3'],[11.6,[0,.3,22.5,0,0,0],'go'],[14.3,[.4,.1,21.6,0,-.05,0],'s'],[15.15,[0,0,0,0,0,0],'io3'],[16.3,[-.7,.2,20.6,0,0,0],'go'],[19.2,[.8,.1,19.6,.2,0,0],'s'],[19.95,[5.6,-2.4,11.5,5.9,-2.5,0],'io3'],[21,[-.4,.1,20,0,0,0],'go'],[23.2,[.4,.1,19.2,0,-.05,0],'s'],[23.75,[0,-.6,14.5,0,-.6,0],'io3'],[24.9,[0,0,22,0,0,0],'go'],[28,[0,0,20.4,0,0,0],'s']].map(k=>{if(k[0]==15.15){const an=.7+(15.1-11)*.26,x=core[0]+Math.sin(an)*5.1,y=core[1]+Math.cos(an)*5.1;return[15.15,[x*.96,y*.96,8.2,x,y,-.9],'io3']}return k}))
  const flash=Math.max(0,1-Math.abs(t-3.08)/.16)**2*.55+Math.max(0,1-Math.abs(t-24.12)/.18)**2*.22
  const warm=pr(t,15.3,16.3,'s')*(1-pr(t,20,21,'s'))+pr(t,11,12,'s')*(1-pr(t,15,15.6,'s'))*.6
  const beam=kf(t,[[0,0],[1.4,1.1,'s'],[3,1.3],[4.5,.75],[7.5,.65],[11.6,.8],[16,.65],[24,.7],[25.2,1.15,'s']])
  const pool=kf(t,[[0,[0,-.1,1.6,.0]],[1.2,[0,0,1.6,.16],'s'],[3.5,[0,0,.9,.14]],[7.3,[0,.42,1.4,.34]],[10.6,[0,.42,1.4,.34]],[11.8,[0,.1,.8,.16]],[15,[0,.1,.8,.16]],[16.4,[0,.42,1.2,.34]],[23.3,[0,.42,1.2,.34]],[24.8,[0,.28,1.0,.20]]])
  if(slabs.length>14||rings.length>22||texts.length>5)console.error('limit',t,slabs.length,rings.length,texts.length)
  return{slabs,rings,leafs,texts,num,flash,cam:{p:c.slice(0,3),t:c.slice(3,6),ap:.07},bg:{k:v(0x2f8a72).lerp(v(0x7a9a3a),warm*.5),l:v(0xc4f0c0).lerp(v(0xfbe99a),warm*.6),beam,grid:kf(t,[[6.9,0],[7.6,1],[10.6,1],[11.2,0],[15.9,0],[16.6,1],[23.5,1],[24.2,0]]),pool,pan:[c[0]*.03,c[1]*.03],dust:kf(t,[[.3,0],[1.8,1]])}}
}
