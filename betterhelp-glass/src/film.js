// The film: film(t) returns everything on screen at time t. Units: 1 = 100 px of card artwork.
import {Vector3} from 'three'
export const DUR=20
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,p)=>a+(b-a)*p
const E={go:p=>E.io3(p**.6),io:p=>p<.5?16*p**5:1-(-2*p+2)**5/2,io3:p=>p<.5?4*p**3:1-(-2*p+2)**3/2,out:p=>1-(1-p)**4,in:p=>p**3,lin:p=>p,s:p=>p*p*(3-2*p),
 back:p=>1+2.2*(p-1)**3+1.2*(p-1)**2}
const pr=(t,a,b,e='io')=>E[e](cl((t-a)/(b-a)))
// keyframes: [time,value,ease into it]; value may be a number or an array
const kf=(t,k)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<k[i][0]){const p=E[k[i][2]||'io']((t-k[i-1][0])/(k[i][0]-k[i-1][0])),a=k[i-1][1],b=k[i][1];return Array.isArray(a)?a.map((x,j)=>mix(x,b[j],p)):mix(a,b,p)}return k.at(-1)[1]}
const v=h=>new Vector3((h>>16&255)/255,(h>>8&255)/255,(h&255)/255),pal=a=>a.map(v)
const P={light:pal([0xf1f6ea,0xa6de9b,0xffffff,0xd3ecc8]),green:pal([0x4f9d78,0x2f7350,0xa6de9b,0x1f5241]),teal:pal([0x5fa3a0,0x3a7a6b,0xbfe6cf,0x265a58]),gold:pal([0x3f8a58,0xe8d873,0xb9d880,0x2f7350])}
const mixP=(a,b,p)=>a.map((c,i)=>c.clone().lerp(b[i],p))
const wob=(t,s,a)=>[Math.sin(t*.9+s)*a,Math.sin(t*1.1+s*2.1)*a,Math.sin(t*.7+s*1.3)*a*.6]
export const T={icon:.5,m1:3,tap:5.75,m2:6.5,stack:9.5,m3:13,m4:16}   // the moments sound.py cues from
export function film(t){
  const slabs=[],leafs=[],texts=[]
  // ---------- backdrop
  let c=mixP(P.light,P.green,pr(t,2.9,3.9,'s'));c=mixP(c,P.gold,pr(t,6.4,7.4,'s'));c=mixP(c,P.teal,pr(t,9.4,10.5,'s'));c=mixP(c,P.green,pr(t,12.9,13.9,'s'));c=mixP(c,P.light,pr(t,15.9,17,'s'))
  const bg={c,fold:kf(t,[[0,.55],[3,.55],[4,.9],[16,.9],[17,.55]]),pan:[t*.04+pr(t,2.8,4)*.6+pr(t,6.4,7.5)*.5+pr(t,12.8,14)*.4,-pr(t,2.8,4)*.8-pr(t,9.4,10.6)*.9-pr(t,15.8,17)*.7]}
  // ---------- hero slab: icon tile > question card > (parked) ... and the same slab closes the film as the icon again
  const m1=pr(t,2.85,3.75),m2=pr(t,6.45,7.35),m3=pr(t,12.7,13.7),m4=pr(t,15.85,16.85)
  // A. nested plates behind the icon
  const inA=pr(t,.1,1.3,'out');const w0=wob(t,0,.05)
  const heroR=kf(t,[[0,[.5,-1.25,.32]],[1.5,[-.10,.34,-.05],'out'],[2.8,[0,-.12,.0],'s'],[3.75,[-.10,.34,-.05]],[5.6,[.0,-.14,.02],'s'],[6.4,[0,-.05,0],'s']])
  if(t<8){
    const go=pr(t,6.35,7.2,'in')
    slabs.push({id:'q',p:[mix(0,-2,go),mix(0,-1.5,go)+(1-inA)*-7,-go*9],q:[heroR[0]+w0[0]*.6,heroR[1]+w0[1]*.6-go*.5,heroR[2]],w:mix(3.7,7.8,m1),h:mix(3.7,9.6,m1),r:mix(1.0,.75,m1),d:mix(.75,.42,m1),bev:mix(.24,.14,m1),top:0xffffff,bot:0xe9f3e4,tint:[.95,mix(.86,.66,m1)],a:['q',pr(t,3.15,3.7,'s')],sh:[kf(t,[[1.3,-1],[2.4,1,'s'],[3.7,-1,'lin'],[3.71,-1],[5,1,'s']]),.35],o:1-pr(t,6.9,7.3,'s'),frost:4.6})
    const gA=1-pr(t,2.75,3.3,'in')
    ;[[5.7,1.5,-1.3,0xa6de9b,0x397a4a,.55],[8.6,2.2,-2.8,0xffffff,0xfbe572,.22]].forEach(([s,r,z,a,b,ti],i)=>{const g=pr(t,.55+i*.16,1.7+i*.16,'back'),out=1-gA
      slabs.push({id:'n'+i,p:[0,0,z-out*3],q:[heroR[0]*.7,heroR[1]*.72,heroR[2]*.6],w:s*mix(.55,1,g)*(1+out*.9),h:s*mix(.55,1,g)*(1+out*.9),r:r*(1+out*.5),d:.4,top:a,bot:b,tint:[ti,ti*.8],frost:3.6,o:cl(g*1.6)*gA,cast:.6})})
    leafs.push({in:'q',leaf:1,p:[mix(0,-2.52,m1),mix(0,3.72,m1),mix(.5,.36,m1)],s:mix(1.32,.62,m1),top:0x4fa05f,bot:0x2c6a45,o:1-pr(t,6.8,7.1,'s'),z:.6})
  }
  // B. answer pills
  if(t>3.3&&t<8.2)[0,1,2,3].forEach(i=>{const a=pr(t,3.65+i*.11,4.6+i*.11,'back'),y=.55-i*1.36,hot=i==1,go=hot?0:pr(t,6.2+i*.05,7.0+i*.05,'in'),press=hot?kf(t,[[5.6,0],[5.76,1,'s'],[6.1,0,'out']]):0,sel=hot?pr(t,5.74,5.95,'s'):0
    const base={p:[wob(t,i,.04)[0]+go*(i%2?7:-7),y+(1-a)*-3-go*2,.75+(1-a)*3.4-press*.42+sel*.75*(1-press)+go*5],q:[(1-a)*.9+wob(t,i,.03)[1],go*(i%2?-.9:.9),0]}
    if(!hot)slabs.push({id:'p'+i,in:'q',z:.9,...base,w:6.6,h:1.12,r:.56,d:.3,bev:.12,top:0xc3ebb8,bot:0x9ad68e,tint:[.86,.74],a:['p'+i,1],o:cl(a*2)*(1-go)})
    else if(t<6.45)slabs.push({id:'p1',in:'q',z:.9,...base,w:6.6,h:1.12,r:.56,d:.3,bev:.12,top:0xc3ebb8,bot:0x9ad68e,mix:[0xfff0a0,0xfbe572,sel],tint:[.88,.78],glow:sel*.35,a:['p1',1],o:cl(a*2)})
  })
  // the chosen pill leaves the card and grows into the match card
  if(t>=6.45&&t<11){const go=pr(t,9.35,10.3,'in'),w=wob(t,3,.05),k=pr(t,6.45,6.75,'out')
    slabs.push({id:'m',p:[mix(0,-.0,m2)-go*8,mix(-.81,-.5,m2)+go*3,mix(1.5,1.9,m2)-go*4],q:[mix(0,.06,m2)+w[0],mix(-.08,.22,m2)-kf(t,[[7.4,0],[9.4,.42,'s']])+w[1]-go*.8,0],w:mix(6.6,7.6,m2),h:mix(1.12,7.5,m2),r:mix(.56,.8,m2),d:mix(.3,.45,m2),bev:.14,top:0xffffff,bot:0xffffff,mix:[0xfff0a0,0xfbe572,1-m2],tint:[mix(.88,.93,m2),mix(.78,.6,m2)],glow:.35*(1-m2),a:['m',pr(t,6.85,7.4,'s'),1,0,-1.4],b:['p1',1-pr(t,6.45,6.8,'s')],sh:[kf(t,[[7.6,-1],[8.9,1,'s']]),.4],o:1-pr(t,9.95,10.3,'s'),gc:0xfbe572})
    const bi=pr(t,7.0,8.0,'back')
    slabs.push({id:'bd',in:'m',z:2,p:[-2.0,2.1,.35+(1-bi)*2.5],q:[(1-bi)*1.5,(1-bi)*-2.6,0],w:2.4*mix(.3,1,bi),h:2.4*mix(.3,1,bi),r:1.2,d:.5,bev:.2,top:0x4c9a62,bot:0x2c6a45,tint:[.94,.88],o:cl(bi*2)*(1-pr(t,9.95,10.3,'s')),gc:0xa6de9b})
    leafs.push({in:'bd',leaf:1,p:[0,0,.42],s:.86*mix(.3,1,bi),top:0xffffff,bot:0xeaf5e4,o:cl(bi*2)*(1-pr(t,9.95,10.3,'s')),z:3})
  }
  // C. the cascade: four ways to talk, each on a coloured plate
  if(t>9.3&&t<14.2){const cards=[['msg',0xfbe572,0xa6de9b],['tel',0x6fb5b0,0x457777],['chat',0xa6de9b,0x397a4a]]
    cards.forEach(([id,a,b],i)=>{const n=pr(t,9.55+i*.16,10.9+i*.16,'out'),go=pr(t,12.6+(2-i)*.05,13.5+(2-i)*.05,'in'),w=wob(t,i+4,.05)
      const x=[1.7,.55,-.7][i],y=[5.0,1.9,-1.4][i],z=[-3.2,-1.5,.2][i]
      const p=[x+(1-n)*9-go*(9+i),y+(1-n)*-9+go*5,z+(1-n)*4-go*5],q=[-.22+w[0]+(1-n)*1.1,-.34+w[1]-(1-n)*1.2+go*.8,-.10+(1-n)*.6]
      slabs.push({id:'x'+i,p:[p[0]+.42,p[1]-.45,p[2]-.75],q,w:6.4,h:4.4,r:.7,d:.3,top:a,bot:b,tint:[.9,.72],o:cl(n*2)*(1-go*go)})
      slabs.push({id,p,q,w:6.4,h:4.4,r:.7,d:.36,top:0xffffff,bot:0xf4faf0,tint:[.94,.66],a:[id,1],sh:[kf(t,[[10.7+i*.12,-1],[12.3+i*.12,1,'s']]),.45],o:cl(n*2)*(1-go*go)})})}
  // D. fourth card is Video: it takes over the frame, then folds back into the icon
  if(t>9.6){const n=pr(t,10.05,11.4,'out'),w=wob(t,8,.045),q0=1-m3
    const wv=kf(t,[[14.35,0],[14.5,1,'s'],[15.75,1],[15.85,0,'s']])
    const fin=pr(t,15.95,16.6,'s'),turn=m4*Math.PI*2
    slabs.push({id:'v',p:[mix(-1.9,0,m3)+(1-n)*9,mix(mix(-4.7,-1.0,m3),2.1,m4)+(1-n)*-8,mix(1.9,1.5,m3)+(1-n)*4],q:[mix(-.22,.0,m3)+w[0]+(1-n)*1.1,mix(-.34,.10,m3)-kf(t,[[13.7,0],[15.8,.26,'s'],[16.8,.1,'s']])+w[1]-(1-n)*1.2+turn,-.10*q0+(1-n)*.6],
      w:mix(mix(6.4,7.8,m3),3.7,m4),h:mix(mix(4.4,10.8,m3),3.7,m4),r:mix(mix(.7,.8,m3),1.0,m4),d:mix(.36,.75,m4),bev:mix(.13,.24,m4),top:0x4c9a62,bot:0x2f7146,mix:[0xffffff,0xe9f3e4,fin],tint:[.95,mix(.9,.86,m4)],
      a:[wv>.5?'v1':'v0',(1-pr(t,15.85,16.25,'s'))*pr(t,10.05,10.1,'s'),1,mix(.35,0,m3),mix(-.95,0,m3)],b:['vid',1-pr(t,12.75,13.1,'s')],sh:[kf(t,[[13.6,-1],[14.9,1,'s'],[16.8,-1,'lin'],[16.81,-1],[18.4,1,'s']]),.35],o:cl(n*2),gc:0xa6de9b})
    if(m4>.35)leafs.push({in:'v',leaf:1,p:[0,0,.5],s:1.32*pr(t,16.3,17.0,'back'),top:0x4fa05f,bot:0x2c6a45,o:pr(t,16.3,16.45,'s'),z:.6})
    if(t>16.6){const g=pr(t,17.0,18.0,'back'),b=pr(t,17.5,18.4,'back')
      slabs.push({id:'n0',p:[0,2.1,-1.3],q:[w[0]*.8,w[1]*.8-.05,0],w:5.4*mix(.6,1,g),h:5.4*mix(.6,1,g),r:1.45,d:.4,top:0xa6de9b,bot:0x397a4a,tint:[.5,.4],frost:3.6,o:cl(g*1.6),cast:.6})
      const pressed=kf(t,[[18.75,0],[18.9,1,'s'],[19.25,0,'out']])
      slabs.push({id:'go',p:[0,-6.7+(1-b)*-2.4,1.0-pressed*.3],q:[(1-b)*1.2,w[1]*.4,0],w:4.8,h:1.36,r:.68,d:.36,top:0xb7e8ac,bot:0x8fd183,tint:[.92,.86],a:['go',1],o:cl(b*2),glow:pressed*.4,sh:[kf(t,[[18.9,-1],[19.7,1,'s']]),.6]})}
  }
  // ---------- glass bead: leads the eye, presses the answer, rolls down the cascade
  const bp=kf(t,[[4.4,[7,6,6]],[5.35,[1.6,-.1,3.4],'io3'],[5.76,[1.75,-.72,2.05],'in'],[6.15,[2.3,.6,3.6],'out'],[7.2,[3.0,3.5,3.6],'io3'],[8.6,[2.55,3.05,3.2],'s'],[9.6,[4.2,6.4,1.6],'io3'],[10.7,[3.2,7.3,-1.9],'io3'],[11.35,[2.4,4.4,.1],'io3'],[11.95,[1.4,1.2,1.8],'io3'],[12.55,[.3,-2.6,3.6],'io3'],[13.6,[3.6,3.7,3.6],'io3'],[15.6,[3.5,3.4,3.5],'s'],[16.8,[7.5,8,5],'in']])
  const bead={p:[bp[0],bp[1]+Math.sin(t*2)*.05,bp[2]],q:[0,0,0],s:kf(t,[[4.4,.75],[7.2,1.0],[9.6,.95],[12.5,.85],[13.6,1.0]]),z:3,o:t>4.4&&t<16.8?1:0,tint:0xfff0a8}
  // ---------- camera: pushes into the object that is about to change
  const cam=kf(t,[[0,[0,0,34,0,0,0,.10]],[2.1,[0,0,29,0,0,0,0],'out'],[2.95,[0,0,16.5,0,0,0,.05],'io3'],[3.85,[0,.9,35,0,1.0,0,0],'go'],[5.4,[.6,.7,33.5,0,.9,0,0],'s'],[6.45,[.2,-.55,24.5,0,-.6,0,.02],'io3'],[7.4,[-.8,.6,35.5,0,.9,0,0],'go'],[8.9,[.8,.7,34,0,.9,0,0],'s'],[9.6,[.6,1.2,27,-.4,1.3,0,.04],'io3'],[10.8,[2.4,2.8,38.5,.2,1.9,0,-.03],'go'],[12.1,[1.2,1.8,37.5,.1,1.8,0,0],'s'],[12.85,[-1.0,-4.2,21,-1.7,-4.4,1,.03],'io3'],[13.8,[-.6,.9,36,0,.7,0,0],'go'],[15.3,[.5,.9,34.5,0,.8,0,0],'s'],[16.0,[.2,-.2,25,0,-.2,0,-.03],'io3'],[17.1,[0,-.9,35,0,-1.0,0,0],'go'],[20,[0,-1.0,32.5,0,-1.0,0,0],'s']])
  const cm={p:cam.slice(0,3),t:cam.slice(3,6),roll:cam[6],ap:.13}
  // ---------- headlines
  const hd=(id,a,b,y,k)=>texts.push({id,p:cl((t-a)/.9),o:1-pr(t,b,b+.35,'s'),y:y-pr(t,b,b+.35,'in')*60,k})
  hd('h1',3.55,6.05,250,.96);if(t>7)texts.length=0,hd('h2',7.15,9.2,250,.96);if(t>10)texts.length=0,hd('h3',10.2,12.4,235,.96);if(t>13)texts.length=0,hd('h4',13.45,15.65,250,.96)
  if(t>16.5){texts.length=0;hd('h5',17.15,30,1265,1.12);texts.push({id:'wm',p:cl((t-16.95)/.8),o:1,y:1035,k:.66})}
  if(slabs.length>9)console.error('too many slabs at',t,slabs.length)
  return{slabs,leafs,bead,cam:cm,bg,texts}
}
