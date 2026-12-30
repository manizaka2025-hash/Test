// Procedural car. x forward, y up, z right, metres. One continuous body surface is cut into panels.
const V=(x,y,z)=>new THREE.Vector3(x,y,z), PI=Math.PI;
const lerp=(a,b,t)=>a+(b-a)*t, clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)), smooth=t=>{t=clamp(t);return t*t*(3-2*t)};
const FX=1.33, RX=-1.342, WY=.365;

/* ---------- surface maths ---------- */
function curve(pts){ // monotone-ish cubic through [y,value]
  const n=pts.length, m=pts.map((p,i)=>{const a=pts[Math.max(0,i-1)],b=pts[Math.min(n-1,i+1)];return (b[1]-a[1])/(b[0]-a[0])});
  return y=>{y=clamp(y,pts[0][0],pts[n-1][0]);let i=0;while(i<n-2&&y>pts[i+1][0])i++;
    const [x0,a]=pts[i],[x1,b]=pts[i+1],h=x1-x0,t=(y-x0)/h,t2=t*t,t3=t2*t;
    return (2*t3-3*t2+1)*a+(t3-2*t2+t)*h*m[i]+(-2*t3+3*t2)*b+(t3-t2)*h*m[i+1]};
}
function outline(nf,nr,L,W){ // superellipse plan, walked by arc length from nose (s=0) to tail (s=S)
  const P=[],q=n=>Math.pow(.5,1/n),N=500,o=(v,n)=>Math.pow(Math.max(0,1-Math.pow(v,n)),1/n);
  for(let i=0;i<N;i++){const z=q(nf)*i/N;P.push([o(z,nf),z])}
  for(let i=0;i<=N;i++){const x=q(nf)*(1-i/N);P.push([x,o(x,nf)])}
  for(let i=1;i<=N;i++){const x=q(nr)*i/N;P.push([-x,o(x,nr)])}
  for(let i=1;i<=N;i++){const z=q(nr)*(1-i/N);P.push([-o(z,nr),z])}
  const s=[0];for(let i=1;i<P.length;i++)s[i]=s[i-1]+Math.hypot((P[i][0]-P[i-1][0])*L,(P[i][1]-P[i-1][1])*W);
  const S=s[s.length-1];
  const at=v=>{let g=1;if(v<0){v=-v;g=-1}if(v>S){v=2*S-v;g=-g}
    let a=0,b=s.length-1;while(b-a>1){const m=a+b>>1;s[m]<=v?a=m:b=m}
    const t=clamp((v-s[a])/(s[b]-s[a]));return [lerp(P[a][0],P[b][0],t),g*lerp(P[a][1],P[b][1],t)]};
  const inv=x=>{x=clamp(x,-.9995,.9995);let a=0,b=s.length-1;while(b-a>1){const m=a+b>>1;P[m][0]>=x?a=m:b=m}
    const d=P[a][0]-P[b][0];return lerp(s[a],s[b],d?(P[a][0]-x)/d:0)};
  const norm=(x,z)=>{const n=x>0?nf:nr;return Math.pow(Math.pow(Math.abs(x),n)+Math.pow(Math.abs(z),n),1/n)};
  return {at,inv,S,norm};
}
const BO=outline(4.6,6,2.22,.92), GO=outline(4.6,5.5,1.3,.8);
const bW=curve([[.22,.855],[.34,.895],[.55,.905],[.74,.918],[.9,.928],[.955,.922],[1.0,.905],[1.05,.878]]);
const bF=curve([[.22,2.1],[.36,2.2],[.5,2.235],[.7,2.245],[.9,2.23],[.98,2.2],[1.05,2.12]]);
const bR=curve([[.22,2.1],[.4,2.23],[.58,2.25],[.66,2.215],[.85,2.2],[.96,2.215],[1.05,2.17]]);
function body(s,y){
  const [X,Z]=BO.at(s); let x=X*(X>0?bF(y):bR(y)), z=Z*bW(y);
  if(Math.abs(Z)>.7){ let k=0;
    for(const c of[FX,RX]){const d=Math.hypot(x-c,y-WY);k+=.02*Math.exp(-(((d-.45)/.085)**2))}
    k-=.016*Math.exp(-(((y-.56)/.12)**2))*smooth((1-Math.abs(x-.0)/.95)*3);
    z+=Math.sign(Z)*k*smooth((Math.abs(Z)-.7)/.25)}
  return V(x,y,z);
}
const GC=-.6, gW=curve([[1.03,.872],[1.2,.838],[1.4,.778],[1.54,.722],[1.6,.69]]);
const gF=curve([[1.03,1.66],[1.2,1.47],[1.4,1.2],[1.54,.99],[1.6,.89]]);
const gR=curve([[1.03,1.56],[1.2,1.5],[1.4,1.36],[1.54,1.22],[1.6,1.13]]);
const drop=(x,y)=>y-.055*smooth((-x-.1)/1.7)*(y-1.04)/.56;
function cabin(s,y){const [X,Z]=GO.at(s);const x=GC+X*(X>0?gF(y):gR(y));return V(x,drop(x,y),Z*gW(y))}
function roofMap(x,z){const d=x-GC,r=GO.norm(d/(d>0?gF(1.6):gR(1.6)),z/gW(1.6));return V(x,drop(x,1.6+.055*Math.pow(Math.max(0,1-r**4),.62)),z)}
function hoodMap(x,z){const r=BO.norm(x/bF(1),z/bW(1)),h=lerp(.09,.05,clamp((x-.9)/1.2));
  const rib=.012*Math.exp(-(((Math.abs(z)-lerp(.62,.5,clamp((x-.9)/1.2)))/.05)**2))*smooth((2.05-x)/.3);
  return V(x,1+h*Math.pow(Math.max(0,1-r**6),.5)+rib,z)}
const B=(x,y)=>[BO.inv(x/(x>0?bF(y):bR(y))),y];
const G=(x,y)=>{const d=x-GC;return [GO.inv(d/(d>0?gF(y):gR(y))),y]};
const dens=(p,d=.04)=>{const o=[];p.forEach((a,i)=>{const b=p[(i+1)%p.length],n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/d));
  for(let k=0;k<n;k++)o.push([lerp(a[0],b[0],k/n),lerp(a[1],b[1],k/n)])});return o};
const open=p=>p.slice(1).flatMap((b,i)=>{const a=p[i],n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.04));return Array.from({length:n},(_,k)=>[lerp(a[0],b[0],k/n),lerp(a[1],b[1],k/n)])}).concat([p[p.length-1]]);
const side=p=>dens(p).map(q=>B(...q)), top_=p=>dens(p).map(q=>G(...q));
const arc=(cx,r,a0,a1,n=26)=>Array.from({length:n+1},(_,i)=>{const a=lerp(a0,a1,i/n)*PI/180;return [cx+r*Math.cos(a),WY+r*Math.sin(a)]});
const both=p=>[...p,...p.slice().reverse().filter(q=>q[0]!==0).map(([s,y])=>[-s,y])];
const rear=p=>p.map(([s,y])=>[BO.S+s,y]);

/* ---------- panel mesher: clip polygon to a grid, lift on the surface, bevel, give thickness ---------- */
function clipHalf(p,ax,v,sg){const o=[];for(let i=0;i<p.length;i++){const a=p[i],b=p[(i+1)%p.length],da=sg*(a[ax]-v),db=sg*(b[ax]-v);
  if(da>=0)o.push(a);if((da>0&&db<0)||(da<0&&db>0)){const t=da/(da-db);o.push([lerp(a[0],b[0],t),lerp(a[1],b[1],t)])}}return o}
function geoFrom(pos,nor){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));return g}
function panel(map,poly,{t=.018,lift=0,cell=.05,gap=.003,bev=.004}={}){
  let A=0;poly.forEach((p,i)=>{const q=poly[(i+1)%poly.length];A+=p[0]*q[1]-q[0]*p[1]});if(A<0)poly=poly.slice().reverse();
  poly=dens(poly,cell);const N=poly.length,E=.003;
  const frame=(a,b)=>{const p=map(a,b),da=map(a+E,b).sub(map(a-E,b)),db=map(a,b+E).sub(map(a,b-E));return {p,n:db.cross(da).normalize()}};
  const out2=poly.map((p,i)=>{let a=poly[(i-1+N)%N],b=poly[(i+1)%N],dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;return [dy/l,-dx/l]});
  poly=poly.map((p,i)=>[p[0]-out2[i][0]*gap,p[1]-out2[i][1]*gap]);
  const pos=[],nor=[],ipos=[],inor=[];
  const tri=(P,Nn,a,b,c,na,nb,nc)=>{const f=b.clone().sub(a).cross(c.clone().sub(a));if(f.dot(na.clone().add(nb).add(nc))<0){[b,c]=[c,b];[nb,nc]=[nc,nb]}
    P.push(...a.toArray(),...b.toArray(),...c.toArray());Nn.push(...na.toArray(),...nb.toArray(),...nc.toArray())};
  const xs=poly.map(p=>p[0]),ys=poly.map(p=>p[1]),x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
  const nx=Math.max(1,Math.ceil((x1-x0)/cell)),ny=Math.max(1,Math.ceil((y1-y0)/cell)),memo=new Map();
  const fr=q=>{const k=q[0].toFixed(5)+','+q[1].toFixed(5);let f=memo.get(k);if(!f){f=frame(q[0],q[1]);f.p.addScaledVector(f.n,lift);f.i=f.p.clone().addScaledVector(f.n,-t);f.m=f.n.clone().negate();memo.set(k,f)}return f};
  for(let i=0;i<nx;i++){const u0=lerp(x0,x1,i/nx),u1=lerp(x0,x1,(i+1)/nx),col=clipHalf(clipHalf(poly,0,u0,1),0,u1,-1);if(col.length<3)continue;
    for(let j=0;j<ny;j++){const c=clipHalf(clipHalf(col,1,lerp(y0,y1,j/ny),1),1,lerp(y0,y1,(j+1)/ny),-1);if(c.length<3)continue;
      const v2=c.map(p=>new THREE.Vector2(p[0],p[1]));
      for(const [a,b,d] of THREE.ShapeUtils.triangulateShape(v2,[])){const F=[fr(c[a]),fr(c[b]),fr(c[d])];
        tri(pos,nor,F[0].p,F[1].p,F[2].p,F[0].n,F[1].n,F[2].n);
        if(t>.006)tri(ipos,inor,F[0].i,F[1].i,F[2].i,F[0].m,F[1].m,F[2].m)}}}
  const ring=poly.map((q,i)=>{const f=fr(q),e=map(q[0]+out2[i][0]*E,q[1]+out2[i][1]*E).sub(map(q[0]-out2[i][0]*E,q[1]-out2[i][1]*E)).normalize();
    return {a:f.p,na:f.n,b:f.p.clone().addScaledVector(e,bev*.6).addScaledVector(f.n,-bev),nb:e,c:f.p.clone().addScaledVector(e,bev*.6).addScaledVector(f.n,-t)}});
  for(let i=0;i<N;i++){const p=ring[i],q=ring[(i+1)%N];
    tri(pos,nor,p.a,p.b,q.a,p.na,p.nb,q.na);tri(pos,nor,q.a,p.b,q.b,q.na,p.nb,q.nb);
    tri(pos,nor,p.b,p.c,q.b,p.nb,p.nb,q.nb);tri(pos,nor,q.b,p.c,q.c,q.nb,p.nb,q.nb)}
  return {outer:geoFrom(pos,nor),inner:ipos.length?geoFrom(ipos,inor):null};
}

/* ---------- solid helpers ---------- */
const at=(g,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>g.applyMatrix4(new THREE.Matrix4().compose(V(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz)),V(1,1,1)));
function rbox(w,h,d,r=.012){r=Math.min(r,w/2.01,h/2.01,d/2.01);const s=new THREE.Shape(),a=w/2-r,b=h/2-r;
  s.moveTo(-a,-b);s.lineTo(a,-b);s.lineTo(a,b);s.lineTo(-a,b);s.closePath();
  const k=r;const g=new THREE.ExtrudeGeometry(s,{depth:d-2*k,bevelEnabled:true,bevelThickness:k,bevelSize:k,bevelSegments:3,curveSegments:2});g.translate(0,0,-(d-2*k)/2);return g}
function pebble(w,h,d,e=.5){ // soft block: superellipsoid
  const g=new THREE.SphereGeometry(1,36,24),p=g.attributes.position,f=v=>Math.sign(v)*Math.pow(Math.abs(v),e);
  for(let i=0;i<p.count;i++)p.setXYZ(i,f(p.getX(i))*w/2,f(p.getY(i))*h/2,f(p.getZ(i))*d/2);g.computeVertexNormals();return g}
const cyl=(r,h,ax='y',r2=r,n=32)=>{const g=new THREE.CylinderGeometry(r2,r,h,n);if(ax==='x')g.rotateZ(-PI/2);if(ax==='z')g.rotateX(PI/2);return g};
const crv=p=>new THREE.CatmullRomCurve3(p.map(q=>V(...q)),false,'centripetal');
const tube=(p,r,n=40,k=12)=>new THREE.TubeGeometry(crv(p),n,r,k,false);
const lathe=(p,ax='z',n=64)=>{const g=new THREE.LatheGeometry(p.map(q=>new THREE.Vector2(...q)),n);if(ax==='z')g.rotateX(PI/2);if(ax==='x')g.rotateZ(-PI/2);return g};
function beam(pts,w,h,n=18,up=V(0,1,0)){ // pressed-steel box section along a curve
  const c=pts.length>2?crv(pts):new THREE.LineCurve3(V(...pts[0]),V(...pts[1])),R=[],k=Math.min(w,h)*.22;
  if(pts.length===2)n=1;
  const sec=[[w/2,h/2-k],[w/2-k,h/2],[-w/2+k,h/2],[-w/2,h/2-k],[-w/2,-h/2+k],[-w/2+k,-h/2],[w/2-k,-h/2],[w/2,-h/2+k]];
  for(let i=0;i<=n;i++){const p=c.getPoint(i/n),T=c.getTangent(i/n);let S=T.clone().cross(up);if(S.lengthSq()<.02)S=T.clone().cross(V(1,0,0));S.normalize();const U=S.clone().cross(T);
    R.push(sec.map(([a,b])=>p.clone().addScaledVector(S,a).addScaledVector(U,b)))}
  const o=[],q=(a,b,c,d)=>o.push(...a.toArray(),...b.toArray(),...c.toArray(),...a.toArray(),...c.toArray(),...d.toArray());
  for(let i=0;i<n;i++)for(let j=0;j<8;j++){const e=(j+1)%8;q(R[i][j],R[i+1][j],R[i+1][e],R[i][e])}
  for(let j=1;j<7;j++){o.push(...R[0][0].toArray(),...R[0][j].toArray(),...R[0][j+1].toArray());o.push(...R[n][0].toArray(),...R[n][j+1].toArray(),...R[n][j].toArray())}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(o,3));g.computeVertexNormals();return g}
const coil=(r,h,turns,w)=>{const p=[];for(let i=0;i<=turns*16;i++){const a=i/16*2*PI;p.push(V(r*Math.cos(a),h*i/(turns*16)-h/2,r*Math.sin(a)))}return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p),turns*20,w,8)};
function mirror(g){g=(g.index?g.toNonIndexed():g.clone());const p=g.attributes.position,n=g.attributes.normal;
  for(const a of[p,n]){for(let i=0;i<a.count;i++)a.setZ(i,-a.getZ(i));
    for(let i=0;i<a.count;i+=3){const t=[a.getX(i+1),a.getY(i+1),a.getZ(i+1)];a.setXYZ(i+1,a.getX(i+2),a.getY(i+2),a.getZ(i+2));a.setXYZ(i+2,...t)}}return g}
function merge(list){let n=0;list=list.map(g=>g.index?g.toNonIndexed():g);list.forEach(g=>n+=g.attributes.position.count);
  const p=new Float32Array(n*3),m=new Float32Array(n*3);let o=0;for(const g of list){p.set(g.attributes.position.array,o);m.set(g.attributes.normal.array,o);o+=g.attributes.position.array.length}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('normal',new THREE.BufferAttribute(m,3));return g}

/* ---------- build ---------- */
function buildCar(M,TEX){
  const parts={};
  // A part may have two halves that explode to their own side.
  function part(id){const b={C:{},R:{},L:{},T:{}};let sideKey='C';const extra=[];
    const o={id,
      on(k){sideKey=k;return o},
      add(g,m){(b[sideKey][m]=b[sideKey][m]||[]).push(g);return o},
      pan(map,poly,m,opt={}){const r=panel(map,poly,opt);o.add(r.outer,m);if(r.inner)o.add(r.inner,opt.inner||'under');return o},
      mir(){for(const m in b.R)b.L[m]=[...(b.L[m]||[]),...b.R[m].map(mirror)];return o},
      mesh(mesh){extra.push(mesh);return o},
      done(){const root=new THREE.Group();root.userData.id=id;const halves=[];
        for(const k of['C','R','L','T']){const gr=new THREE.Group();gr.userData.half=k;gr.userData.side={C:0,R:1,L:-1,T:0}[k];let any=0;
          for(const m in b[k]){const me=new THREE.Mesh(merge(b[k][m]),M[m]);me.userData={id,mat:m};me.castShadow=!/glass|lens/.test(m);me.receiveShadow=true;gr.add(me);any=1}
          if(k==='C')extra.forEach(e=>{e.userData={id,mat:null,base:e.material};gr.add(e);any=1});
          if(any){root.add(gr);halves.push(gr)}}
        parts[id]={id,root,halves};return root}};
    return o}

  /* --- body panels --- */
  const sH=B(.93,1)[0], ol=(r,s)=>{const[X,Z]=BO.at(s);return [X*(X>0?bF(1):bR(1))*r,Z*bW(1)*r]};
  const scr=z=>GC+1.66*Math.pow(1-Math.pow(Math.abs(z)/.872,4.6),1/4.6);
  { const p=[];for(let i=0;i<=70;i++)p.push(ol(.988,lerp(-sH,sH,i/70)));
    for(let i=0;i<=30;i++){const z=lerp(.8,-.8,i/30);p.push([scr(z)+.045,z])}
    const h=part('hood').pan(hoodMap,p,'paint',{cell:.045,t:.022});
    for(const z of[-.42,0,.42])h.add(beam([[1.0,1.03,z],[1.5,1.03,z*.9],[2.0,.99,z*.75]],.06,.022),'steelDark');
    h.add(beam([[1.12,1.03,-.62],[1.16,1.035,0],[1.12,1.03,.62]],.06,.022),'steelDark').add(beam([[1.95,.985,-.55],[2.0,.99,0],[1.95,.985,.55]],.06,.022),'steelDark').pan(hoodMap,[[1.12,-.6],[1.12,.6],[1.88,.52],[1.88,-.52]],'felt',{lift:-.05,t:.012,inner:'felt'}).add(at(rbox(.05,.05,.05,.01),2.0,.965,0),'steel').done() }

  const sB=y=>B(1.86,y)[0];
  { const f=part('fbumper'), half=[[0,.235],...dens([[1.62,.25],[1.70,.36],[1.755,.5]]).slice(0,-3).map(q=>B(...q)).filter(q=>q[1]>.24),B(1.775,.56),B(1.81,.68),B(1.86,.745),[sB(.86),.86],[sB(.998),.998],[0,.998]];
    f.pan(body,both(half),'paint',{cell:.05,t:.02});
    f.pan(body,both([[0,.96],[sB(1)-.03,.96],[sB(1)-.03,1.04],[0,1.04]]),'black',{lift:-.022,t:.004});
    f.pan(body,both([[0,.5],[.56,.5],[.655,.60],[.645,.945],[0,.955]]),'black',{lift:.004,t:.006});
    f.pan(body,both([[0,.265],[.66,.265],[.8,.33],[.72,.43],[0,.43]]),'black',{lift:.006,t:.01});
    f.pan(body,both([[0,.225],[.52,.225],[.60,.30],[0,.30]]),'silver',{lift:.014,t:.02});
    for(let i=0;i<4;i++)f.pan(body,both([[0,.335+i*.022],[.66,.335+i*.022],[.66,.343+i*.022],[0,.343+i*.022]]),'satin',{lift:.014,t:.008,gap:0,bev:.001});
    for(const s of[1,-1]){f.pan(body,[[s*.735,.42],[s*.93,.46],[s*.93,.80],[s*.715,.80]],'black',{lift:.004,t:.006});
      f.pan(body,[[s*.61,.85],[s*.96,.86],[s*.955,.965],[s*.61,.955]],'black',{lift:.004,t:.006})}
    f.done() }
  { const g=part('grille');
    for(let i=-9;i<=9;i++){const s=i*.066,h=.03*Math.abs(i)/9;g.pan(body,[[s-.0125,.525+h],[s+.0125,.525+h],[s+.0125,.93],[s-.0125,.93]],'chrome',{lift:.018,t:.018,cell:.03,gap:0,bev:.005})}
    const fr=[[.0,.945],[.65,.935],[.66,.60],[.56,.495],[0,.495]];
    for(const p of[both([[0,.93],[.64,.923],[.655,.945],[0,.955]]),both([[0,.495],[.56,.495],[.578,.515],[0,.515]])])g.pan(body,p,'chrome',{lift:.016,t:.016,gap:0});
    for(const s of[1,-1])g.pan(body,[[s*.56,.495],[s*.665,.595],[s*.66,.945],[s*.64,.935],[s*.643,.605],[s*.55,.512]],'chrome',{lift:.016,t:.016,gap:0});
    g.pan(body,both([[0,.52],[.55,.52],[.635,.61],[.63,.925],[0,.935]]),'mesh',{lift:.008,t:.004});
    const pl=new THREE.Mesh(new THREE.PlaneGeometry(.5,.11),TEX.plate);pl.position.set(2.272,.5,0);pl.rotation.y=PI/2;
    g.mesh(pl).add(at(rbox(.015,.125,.52,.006),2.262,.5,0),'black').done() }
  { const h=part('headlamps').on('C');
    for(const s of[1,-1]){
      h.pan(body,[[s*.64,.905],[s*.99,.915],[s*.985,.95],[s*.64,.943]],'ledW',{lift:.012,t:.012,gap:0});
      h.pan(body,[[s*.64,.872],[s*.93,.876],[s*.935,.892],[s*.64,.892]],'satin',{lift:.012,t:.01,gap:0});
      for(let i=0;i<3;i++){const y=.735-i*.098,p=body(s*.825,y),q=body(s*.835,y),n=V(q.x-p.x,0,q.z-p.z).normalize(),a=Math.atan2(s*n.x,s*n.z)+(s>0?PI/2:PI/2);
        const nx=body(s*.825,y);const nrm=body(s*.825,y+.003).sub(body(s*.825,y-.003)).cross(body(s*.825+.003,y).sub(body(s*.825-.003,y))).normalize();
        const ang=Math.atan2(nrm.x,nrm.z),c=nx.addScaledVector(nrm,.004);
        h.add(at(rbox(.15,.08,.03,.012),c.x,c.y,c.z,0,ang,0),'satin');
        for(const d of[-.036,.036]){const l=c.clone().addScaledVector(nrm,.017).add(V(Math.cos(ang)*d,0,-Math.sin(ang)*d));h.add(at(cyl(.026,.012,'z'),l.x,l.y,l.z,0,ang,0),'chrome').add(at(new THREE.SphereGeometry(.022,20,12),l.x,l.y,l.z,0,ang,0),'ledW')}
        h.add(at(rbox(.12,.07,.12,.01),c.x-nrm.x*.08,c.y,c.z-nrm.z*.08,0,ang,0),'black')}
      h.pan(body,[[s*.735,.45],[s*.92,.48],[s*.92,.80],[s*.715,.80]],'lens',{lift:.034,t:.004})}
    h.done() }

  const fA=arc(FX,.43,172,24).filter(p=>1);
  const fend=[[.872,1.0],[.872,.43],...fA,[1.775,.56],[1.81,.68],[1.86,.745],[1.86,.86],[1.86,.998]];
  for(const [id,m] of[['fendR',0],['fendL',1]]){const p=part(id).on(m?'L':'R'),r=panel(body,side(fend),{cell:.045,t:.02}),v=panel(body,side([[.9,.80],[1.05,.84],[1.06,.865],[.9,.85]]),{lift:.006,t:.01});
    const l=lathe([[.41,-.22],[.425,-.22],[.425,.2],[.41,.2]],'z',48);const liner=new THREE.CylinderGeometry(.425,.425,.42,40,1,true,0,PI);liner.rotateX(PI/2);liner.rotateZ(PI/2);at(liner,FX,WY,.63);
    for(const[g,k] of[[r.outer,'paint'],[r.inner,'under'],[v.outer,'chrome'],[liner,'plastic2']])p.add(m?mirror(g):g,k);p.done()}

  const door=(id,front,left)=>{const p=part(id).on(left?'L':'R'),A=(g,m)=>p.add(left?mirror(g):g,m),Pn=(map,poly,m,o={})=>{const r=panel(map,poly,o);A(r.outer,m);if(r.inner)A(r.inner,o.inner||'under')};
    const rE=arc(RX,.475,68,8,14); // rear door follows the arch
    const lo=front?[[.862,1.035],[.862,.40],[.84,.365],[-.30,.365],[-.30,1.035]]:[[-.31,1.035],[-.31,.365],[-.895,.365],...rE.slice().reverse().filter(q=>q[0]<-.89),[-1.185,1.035]];
    Pn(body,side(lo),'paint',{cell:.045,t:.03});
    const inn=(poly,m,lift=-.088,t=.012)=>Pn(body,side(poly),m,{lift,t,inner:m,cell:.07,gap:0}), f0=front?.80:-.36, f1=front?-.26:-1.10, xm=front?.22:-.66, L=front?.52:.40;
    inn(front?[[.80,1.02],[.80,.42],[-.26,.42],[-.26,1.02]]:[[-.36,1.02],[-.36,.42],[-.84,.42],[-.90,.62],[-1.05,.80],[-1.12,1.02]],'trim',-.06,.03);
    inn([[f0-.02,1.012],[f0-.02,.905],[f1+.03,.905],[f1+.01,1.012]],'soft');
    inn([[f0-.02,.897],[f0-.02,.875],[f1+.05,.875],[f1+.04,.897]],'wood',-.086,.016);
    inn([[f0-.02,.870],[f0-.02,.864],[f1+.06,.864],[f1+.06,.870]],'ambient',-.09,.014);
    inn([[f0-.05,.855],[f0-.12,.70],[f1+(front?.05:.20),.72],[f1+(front?.03:.08),.855]],'leather',-.086,.016);
    for(let i=0;i<14;i++)A(at(rbox(.018,.003,.003,.001),lerp(f0-.08,f1+.1,i/13),.99,.80),'stitch');
    A(beam([[f0,1.03,.835],[(f0+f1)/2,1.036,.838],[f1,1.03,.825]],.065,.03),'soft');
    A(at(pebble(L,.07,.115,.35),xm,.755,.775),'leather');A(at(rbox(L*.55,.012,.07,.005),xm+L*.17,.792,.768),'gloss');
    for(let i=0;i<(front?4:1);i++)A(at(rbox(.032,.012,.022,.004),xm+L*.17+(i>>1)*.05-.02,.80,.755+(i%2)*.028),'satin');
    A(at(pebble(.19,.028,.03,.4),xm-L*.12,.835,.782),'satin');
    A(at(pebble(.13,.032,.024,.4),xm+L*.30,.935,.795),'gloss');A(at(rbox(.10,.018,.014,.006),xm+L*.30,.935,.784),'chrome');
    A(at(rbox(L*1.15,.12,.05,.02),xm-.02,.49,.775),'trim');A(at(rbox(L*1.05,.012,.034,.004),xm-.02,.552,.772),'black');
    const sx=front?.62:-.50;A(at(cyl(.088,.014,'z'),sx,.58,.797),'satin');A(at(cyl(.078,.02,'z'),sx,.58,.794),'mesh');for(let k=1;k<5;k++)A(at(new THREE.TorusGeometry(k*.016,.0016,5,36),sx,.58,.783),'satin');
    A(at(cyl(.02,.012,'z'),front?.70:-.44,.965,.795),'mesh');
    A(beam([[front?.8:-.35,.70,.862],[front?-.26:-.95,.70,.862]],.02,.05),'steel');
    A(at(rbox(.02,.10,.05,.006),front?-.292:-1.06,.80,.845),'steel');
    // belt trim, flush handle
    Pn(body,side(front?[[.86,1.032],[.86,1.048],[-.305,1.048],[-.305,1.032]]:[[-.312,1.032],[-.312,1.048],[-1.19,1.048],[-1.19,1.032]]),'chrome',{lift:.006,t:.012,gap:0});
    const hx=front?-.10:-.93;Pn(body,side([[hx+.1,.925],[hx+.1,.955],[hx-.1,.955],[hx-.1,.925]]),'paint',{lift:.005,t:.008,gap:.001});
    Pn(body,side([[hx+.108,.918],[hx+.108,.962],[hx-.108,.962],[hx-.108,.918]]),'black',{lift:.0015,t:.004,gap:0});
    // glass and frame
    const sA=.885,y0=1.052;
    const win=front?[[sA,y0+.03],...[1.15,1.25,1.35,1.45,1.52].map(y=>[sA,y]),...dens([[.02,1.545],[-.255,1.548]]).slice(0,-3).map(q=>G(...q)),G(-.255,1.548),G(-.255,y0)]
      :top_([[-.355,y0],[-.355,1.548],[-1.0,1.535],[-1.155,y0]]);
    Pn(cabin,win,'glass',{lift:-.008,t:.004,gap:.001});
    if(front){Pn(cabin,top_([[-.25,y0],[-.25,1.565],[-.302,1.565],[-.302,y0]]),'gloss',{t:.03,gap:0});
      Pn(cabin,[...dens([[.10,1.548],[-.30,1.548]]).slice(0,-2).map(q=>G(...q)),G(-.30,1.548),G(-.30,1.572),...dens([[-.30,1.572],[.08,1.572]]).slice(1,-1).slice(0,9).map(q=>G(...q))],'gloss',{t:.02,gap:0});
      A(at(pebble(.15,.145,.235,.4),.665,1.115,1.005),'paint');A(at(rbox(.13,.035,.205,.015),.66,1.055,1.0),'gloss');A(at(rbox(.008,.085,.150,.003),.589,1.115,1.005),'mirror');A(beam([[.68,1.05,.86],[.67,1.06,.94]],.05,.03),'gloss');
      A(at(rbox(.012,.012,.12,.004),.728,1.095,1.01),'amber')}
    else{Pn(cabin,top_([[-.306,y0],[-.306,1.565],[-.36,1.565],[-.36,y0]]),'gloss',{t:.03,gap:0});Pn(cabin,top_([[-.99,1.55],[-1.15,y0],[-1.195,y0],[-1.03,1.55]]),'gloss',{t:.03,gap:0});Pn(cabin,top_([[-.31,1.548],[-.31,1.572],[-1.03,1.56],[-1.02,1.535]]),'gloss',{t:.02,gap:0})}
    p.done()};
  door('doorFR',1,0);door('doorFL',1,1);door('doorRR',0,0);door('doorRL',0,1);

  { const q=part('quarters').on('R'),qa=arc(RX,.43,66,155,22),de=arc(RX,.475,68,8,14);
    q.pan(body,[...open([[-1.19,1.04],[-1.168,.80],...arc(RX,.43,64,156,22),[-1.79,.60],[-1.86,.64],[-2.0,.64]]).map(p=>B(...p)),[BO.S-.755,.64],[BO.S-.755,1.04],...open([[-2.0,1.04],[-1.25,1.04]]).map(p=>B(...p))],'paint',{cell:.045,t:.02});
    q.pan(body,[...open([[-1.19,1.0],[-2.0,1.0]]).map(p=>B(...p)),...open([[-2.0,1.05],[-1.19,1.05]]).map(p=>B(...p))],'black',{lift:-.012,t:.004});
    q.pan(cabin,[...open([[-1.20,1.045],[-1.035,1.565],[-1.55,1.565]]).map(p=>G(...p)),...[1.565,1.5,1.4,1.3,1.2,1.1,1.045].map(y=>[GO.S-.655,y]),...open([[-1.85,1.045],[-1.25,1.045]]).map(p=>G(...p))],'paint',{cell:.045,t:.02});
    const fl=k=>side([[-1.53-k,.80-k],[-1.53-k,.97+k],[-1.71+k,.97+k],[-1.71+k,.80-k]].map(([a,b],i)=>[i<2?-1.53+k:-1.71-k,b]));q.pan(body,fl(.005),'black',{lift:.0012,t:.003,gap:0});q.pan(body,fl(0),'paint',{lift:.003,t:.004,gap:0});
    q.pan(cabin,top_([[-1.235,1.10],[-1.11,1.50],[-1.47,1.475],[-1.70,1.22],[-1.62,1.10]]),'privacy',{lift:.004,t:.006});
    const liner=new THREE.CylinderGeometry(.425,.425,.42,40,1,true,0,PI);liner.rotateX(PI/2);liner.rotateZ(PI/2);at(liner,RX,WY,.63);q.add(liner,'plastic2');q.mir().done() }

  { const t=part('tailgate'), R=p=>p.map(([s,y])=>[GO.S+s,y]);
    t.pan(body,rear([[-.75,.64],[.75,.64],[.75,1.035],[-.75,1.035]]),'paint',{t:.03});
    t.pan(cabin,R([[-.65,1.045],[.65,1.045],[.65,1.10],[-.65,1.10]]),'paint',{t:.03,gap:0});
    for(const s of[-1,1])t.pan(cabin,R([[s*.65,1.10],[s*.65,1.53],[s*.56,1.53],[s*.60,1.10]]),'gloss',{t:.03,gap:0});
    t.pan(cabin,R([[-.61,1.10],[.61,1.10],[.57,1.50],[-.57,1.50]]),'privacy',{t:.006,gap:0});
    t.pan(cabin,R([[-.62,1.49],[.62,1.49],[.62,1.55],[-.62,1.55]]),'paint',{t:.04,gap:0});
    t.add(at(pebble(.26,.045,1.26,.3),-1.85,1.512,0,0,0,.10),'gloss').add(at(rbox(.012,.014,.36,.004),-1.978,1.499,0,0,0,.10),'ledR');
    t.pan(body,rear([[-.74,.98],[.74,.98],[.74,1.05],[-.74,1.05]]),'black',{lift:-.012,t:.004});
    t.pan(body,rear([[-.34,.70],[.34,.70],[.31,.83],[-.31,.83]]),'black',{lift:.004,t:.006});
    t.add(beam([[-2.14,1.14,0],[-2.135,1.17,.15],[-2.12,1.2,.36]],.018,.014),'black').add(at(cyl(.022,.03,'x'),-2.155,1.135,0),'black');
    const pl=new THREE.Mesh(new THREE.PlaneGeometry(.5,.11),TEX.plate);pl.position.set(-2.235,.765,0);pl.rotation.y=-PI/2;t.mesh(pl);
    t.pan(body,rear([[-.66,.70],[.66,.70],[.66,1.0],[-.66,1.0]]),'trim',{lift:-.05,t:.02,inner:'trim'});
    t.pan(body,rear([[-.5,.76],[.5,.76],[.46,.94],[-.46,.94]]),'soft',{lift:-.068,t:.012,inner:'soft'});t.add(at(rbox(.02,.035,.16,.008),-2.07,.72,.3),'black').add(at(rbox(.05,.05,.09,.01),-2.165,.69,0),'steel');for(const k of[-1,1])t.add(at(rbox(.012,.03,.07,.006),-2.075,.80,k*.56),'ambient');
    t.done() }
  { const l=part('taillamps');
    l.pan(body,rear(both([[0,.925],[.6,.925],[.6,.95],[0,.95]])),'ledR',{lift:.016,t:.012,gap:0});
    l.pan(body,rear(both([[0,.905],[.75,.894],[.75,.973],[0,.97]])),'black',{lift:.007,t:.012});
    for(const k of[-1,1]){const seg=(a,b)=>l.pan(body,rear([[k*a,.895],[k*b,.893],[k*b,.966],[k*a,.966]]),'ledR',{lift:.018,t:.012,gap:0});
      l.on('C');seg(.61,.675);seg(.685,.745);l.pan(body,rear([[k*.6,.888],[k*.75,.887],[k*.75,.972],[k*.6,.972]]),'lensR',{lift:.026,t:.004,gap:0});
      l.on(k>0?'L':'R');seg(.766,.85);seg(.862,.948);seg(.96,1.045);l.pan(body,rear([[k*.76,.894],[k*1.06,.885],[k*1.06,.975],[k*.76,.973]]),'black',{lift:.007,t:.012});l.pan(body,rear([[k*.76,.887],[k*1.055,.886],[k*1.055,.972],[k*.76,.972]]),'lensR',{lift:.026,t:.004,gap:0})}
    l.done() }
  { const r=part('rbumper');
    r.pan(body,rear(both([[0,.235],[BO.S-B(-1.66,.25)[0],.25],[BO.S-B(-1.74,.42)[0],.42],[BO.S-B(-1.775,.56)[0],.56],[BO.S-B(-1.81,.605)[0],.605],[BO.S-B(-1.87,.635)[0],.635],[0,.635]])),'paint',{t:.02});
    r.pan(body,rear(both([[0,.59],[.95,.59],[.95,.68],[0,.68]])),'black',{lift:-.024,t:.004});
    r.pan(body,rear(both([[0,.24],[1.0,.255],[1.0,.40],[.7,.44],[0,.44]])),'black',{lift:.007,t:.014});
    r.pan(body,rear(both([[0,.235],[.5,.235],[.6,.33],[0,.33]])),'silver',{lift:.017,t:.02});
    for(const s of[-1,1]){r.pan(body,rear([[s*.66,.355],[s*.94,.355],[s*.94,.38],[s*.66,.38]]),'ledR',{lift:.012,t:.01});}
    r.add(beam([[-2.05,.45,-.6],[-2.12,.45,0],[-2.05,.45,.6]],.05,.1),'steel').done() }
  { const c=part('cladding').on('R');
    for(const[x,a,b] of[[FX,186,8],[RX,172,-4]]){c.pan(body,side([...arc(x,.482,a,b),...arc(x,.418,b,a)]),'plastic',{lift:.012,t:.03,gap:0})}
    c.pan(body,side([[.87,.23],[.90,.36],[-.90,.36],[-.88,.23]]),'plastic',{lift:.01,t:.03,gap:0});
    c.pan(body,side([[.62,.285],[.62,.305],[-.72,.305],[-.72,.285]]),'silver',{lift:.018,t:.01,gap:0});
    c.mir().done() }

  { const r=part('roof'),p=[];for(let i=0;i<90;i++){const[X,Z]=GO.at(2*GO.S*i/90);p.push([GC+X*(X>0?gF(1.6):gR(1.6))*.99,Z*gW(1.6)*.99])}
    const ring=(poly,m,o)=>{const mid=clipHalf(clipHalf(poly,1,-.49,1),1,.49,-1);for(const q of[clipHalf(poly,1,.49,1),clipHalf(poly,1,-.49,-1),clipHalf(mid,0,.18,1),clipHalf(mid,0,-1.29,-1)])if(q.length>2)r.pan(roofMap,q,m,{gap:0,bev:0,...o})};
    ring(p,'gloss',{t:.02});
    for(const s of[1,-1]){const c=[];for(let i=0;i<=24;i++)c.push([s*lerp(.76,GO.S-.66,i/24),1.572]);for(let i=24;i>=0;i--)c.push([s*lerp(.76,GO.S-.66,i/24),1.6]);
      r.pan(cabin,c,'gloss',{t:.02,gap:0});
      r.add(tube([[-.02,1.625,s*.615],[-.12,1.668,s*.612],[-.7,1.672,s*.61],[-1.3,1.632,s*.60],[-1.4,1.585,s*.6]],.013,50),'silver')}
    for(const x of[-.507,-1.33])r.add(beam([[x,x<-1?1.53:1.575,-.55],[x,x<-1?1.60:1.622,0],[x,x<-1?1.53:1.575,.55]],.05,.018),'steelDark');
    r.add(at(rbox(.17,.07,.03,.013),-1.5,1.615,0,0,0,.28),'gloss').add(at(rbox(.14,.02,.05,.008),-1.5,1.602,0,0,0,.06),'gloss').done() }
  part('pano').on('T').pan(roofMap,[[.18,-.49],[.18,.49],[-.5,.49],[-.5,-.49]],'panoglass',{lift:.007,t:.004}).on('C').pan(roofMap,[[-.515,-.49],[-.515,.49],[-1.29,.49],[-1.29,-.49]],'panoglass',{lift:.007,t:.004}).done();
  { const w=part('windscreen'),a=[1.06,1.15,1.25,1.35,1.45,1.55,1.598];
    w.pan(cabin,[...a.map(y=>[-.75,y]),...a.slice().reverse().map(y=>[.75,y])],'glass',{t:.006});
    for(const k of[1,-1])w.pan(cabin,[...a.map(y=>[k*.757,Math.min(y,1.57)]),...a.slice().reverse().map(y=>[k*.878,Math.min(y,1.57)])].filter((q,i,l)=>!i||q[1]!==l[i-1][1]||q[0]!==l[i-1][0]),'gloss',{t:.012,gap:0});
    w.pan(cabin,[[-.75,1.565],[.75,1.565],[.75,1.598],[-.75,1.598]],'black',{lift:-.007,t:.003,gap:0});w.pan(cabin,[[-.11,1.49],[.11,1.49],[.13,1.57],[-.13,1.57]],'black',{lift:-.007,t:.003,gap:0});
    w.pan(cabin,[[-.75,1.055],[.75,1.055],[.75,1.085],[-.75,1.085]],'black',{lift:-.007,t:.003,gap:0});
    for(const z of[-.08,.55])w.add(beam([[1.07-.0*z,1.085,z],[1.02,1.12,z-.3],[.96,1.13,z-.58]],.02,.014),'black').add(at(cyl(.018,.05),1.08,1.075,z),'black');
    w.add(at(pebble(.03,.065,.25,.4),.29,1.435,0,0,.12,.1),'gloss').add(at(rbox(.004,.052,.225,.002),.2735,1.433,0,0,.12,.1),'mirror').add(beam([[.30,1.44,0],[.40,1.525,0]],.02,.02),'black');
    w.done() }

  /* --- body structure --- */
  { const s=part('biw'),b=(p,w,h,m='steel')=>s.add(beam(p,w,h),m);
    s.on('C');
    for(const k of[1,-1]){
      b([[2.02,.56,k*.47],[1.6,.56,k*.47],[1.1,.52,k*.46],[.85,.36,k*.44],[.4,.30,k*.42]],.09,.12);
      b([[.86,.33,k*.79],[-.86,.33,k*.79]],.11,.14,'hss');
      b([[.84,.36,k*.80],[.85,.75,k*.80],[.82,.99,k*.78]],.11,.08,'hss');
      b([[.80,1.0,k*.77],[.48,1.22,k*.70],[.21,1.43,k*.645],[.04,1.53,k*.605],[-.35,1.55,k*.61],[-.9,1.535,k*.60],[-1.4,1.49,k*.58],[-1.7,1.46,k*.58]],.05,.05,'hss');
      b([[-.30,.37,k*.80],[-.31,.8,k*.81],[-.31,1.1,k*.79],[-.32,1.56,k*.645]],.12,.06,'hss');
      b([[-.82,.42,k*.77],[-.94,.80,k*.77],[-1.10,1.05,k*.76],[-1.06,1.51,k*.60]],.10,.06,'hss');
      b([[-1.68,1.46,k*.58],[-1.84,1.15,k*.65],[-1.93,.9,k*.70],[-1.98,.5,k*.64]],.08,.06,'hss');
      b([[-.86,.36,k*.62],[-1.15,.52,k*.50],[-1.6,.54,k*.50],[-2.05,.50,k*.50]],.09,.11);
      b([[.84,.97,k*.77],[1.4,.93,k*.74],[1.95,.84,k*.64]],.06,.08);
      s.add(at(cyl(.105,.26,'y',.085),FX-.02,.80,k*.56),'steelDark').add(at(cyl(.075,.03),FX-.02,.935,k*.56),'steel');
      s.add(at(rbox(.12,.12,.10,.02),2.0,.56,k*.47),'steelDark');
      s.add(at(cyl(.07,.12),RX-.12,.72,k*.60),'steelDark')}
    b([[2.03,.56,-.58],[2.14,.56,0],[2.03,.56,.58]],.06,.12,'hss');b([[1.95,.86,-.66],[2.05,.87,0],[1.95,.86,.66]],.06,.05);b([[-2.12,.52,-.62],[-2.15,.52,0],[-2.12,.52,.62]],.05,.10,'hss');
    b([[.88,.98,-.79],[.92,1.0,0],[.88,.98,.79]],.12,.08);b([[.10,1.55,-.58],[.235,1.605,0],[.10,1.55,.58]],.06,.025,'hss');b([[-1.68,1.47,-.56],[-1.7,1.485,0],[-1.68,1.47,.56]],.08,.03);
    
    s.add(at(rbox(.03,.56,1.46,.01),.86,.70,0),'steelDark');
    s.add(at(rbox(1.80,.022,1.50,.008),-.05,.335,0),'steelDark');for(let i=0;i<9;i++)s.add(at(rbox(.045,.018,1.3,.008),.65-i*.17,.35,0),'steel');
    for(const x of[.35,-.05,-.55])b([[x,.375,-.74],[x,.375,.74]],.10,.07,'hss');
    b([[.82,.36,0],[-.9,.36,0]],.22,.07);
    s.add(at(rbox(.05,.26,1.36,.01),-.95,.46,0),'steelDark').add(at(rbox(1.08,.022,1.06,.008),-1.52,.575,0),'steelDark');for(let i=0;i<6;i++)s.add(at(rbox(.04,.018,.96,.008),-1.12-i*.17,.59,0),'steel');
    // dash cross-car beam
    s.add(tube([[.62,.86,-.76],[.62,.86,.76]],.028,4),'steel').done() }

  /* --- cabin --- */
  { const d=part('dash');
    const prof=(f,m,z0=-.76,z1=.76)=>{const h=new THREE.Shape();f(h);const g=new THREE.ExtrudeGeometry(h,{depth:z1-z0-.04,bevelEnabled:true,bevelThickness:.02,bevelSize:.012,bevelSegments:4,curveSegments:60});g.translate(0,0,z0+.02);d.add(g,m)};
    prof(h=>{h.moveTo(.36,.965);h.bezierCurveTo(.35,1.0,.37,1.032,.44,1.035);h.lineTo(.86,1.022);h.lineTo(.86,.95);h.closePath()},'soft');
    prof(h=>{h.moveTo(.385,.90);h.lineTo(.385,.955);h.lineTo(.8,.955);h.lineTo(.8,.90);h.closePath()},'black');
    prof(h=>{h.moveTo(.35,.862);h.bezierCurveTo(.34,.80,.40,.74,.52,.70);h.lineTo(.84,.70);h.lineTo(.84,.885);h.lineTo(.365,.885);h.closePath()},'leather');
    prof(h=>{h.moveTo(.50,.69);h.lineTo(.62,.60);h.lineTo(.84,.60);h.lineTo(.84,.69);h.closePath()},'trim');
    d.add(at(rbox(.02,.024,1.50,.006),.352,.897,0),'wood').add(at(rbox(.012,.006,1.50,.002),.340,.880,0),'ambient').add(at(rbox(.016,.004,1.50,.001),.349,.911,0),'chrome');
    for(let i=0;i<4;i++)d.add(at(rbox(.012,.0035,1.48,.001),.366,.920+i*.011,0),'satin');
    for(const z of[-.66,-.17,.17,.66]){d.add(at(rbox(.012,.046,.006,.002),.360,.936,z-.085),'chrome').add(at(rbox(.012,.046,.006,.002),.360,.936,z+.085),'chrome').add(at(rbox(.014,.018,.012,.004),.356,.936,z),'chrome');for(let i=-3;i<4;i++)d.add(at(rbox(.02,.04,.0025,.001),.378,.936,z+i*.022,0,.25,0),'black')}
    for(let i=0;i<44;i++)d.add(at(rbox(.003,.003,.016,.001),.362,1.006,-.74+i*.0344),'stitch');for(let i=0;i<17;i++)d.add(at(rbox(.003,.003,.016,.001),.352,.845,-.70+i*.031),'stitch');
    d.add(at(rbox(.05,.004,1.1,.001),.74,1.038,0),'black');for(let i=0;i<40;i++)d.add(at(rbox(.05,.006,.004,.001),.74,1.039,-.54+i*.0277),'satin');
    for(const k of[-1,1])d.add(at(cyl(.045,.006),.62,1.041,k*.62),'mesh').add(at(new THREE.TorusGeometry(.046,.002,6,40),.62,1.043,k*.62,PI/2,0,0),'satin');d.add(at(cyl(.055,.006),.60,1.042,0),'mesh');
    // glovebox seam and latch, knee panel, start button, light switch
    d.add(at(rbox(.004,.004,.44,.001),.366,.795,-.44),'black').add(at(rbox(.014,.018,.09,.005),.385,.765,-.44,0,0,-.5),'chrome').add(at(rbox(.02,.09,.34,.01),.47,.715,.37,0,0,-.9),'soft');
    d.add(at(cyl(.019,.014,'x'),.345,.842,.17),'chrome').add(at(cyl(.015,.018,'x'),.343,.842,.17),'gloss').add(at(cyl(.004,.02,'x'),.342,.842,.17),'ambient').add(at(rbox(.014,.03,.075,.006),.350,.835,.62),'gloss');for(const z of[-.02,0,.02])d.add(at(rbox(.006,.012,.012,.002),.342,.835,.62+z),'satin');
    // display housings
    d.add(at(rbox(.016,.372,.236,.010),.286,.985,0,0,0,-.12),'gloss').add(at(rbox(.010,.378,.242,.010),.292,.985,0,0,0,-.12),'chrome').add(beam([[.30,.90,0],[.40,.93,0]],.12,.05),'black');
    const sc=new THREE.Mesh(new THREE.PlaneGeometry(.215,.35),TEX.screen);sc.rotation.order='YXZ';sc.position.set(.2765,.9862,0);sc.rotation.set(-.12,-PI/2,0);d.mesh(sc);
    d.add(at(rbox(.016,.118,.318,.010),.352,1.095,.37,0,0,-.2),'gloss').add(beam([[.36,1.03,.37],[.42,1.02,.37]],.2,.03),'soft').add(at(pebble(.16,.03,.36,.3),.42,1.164,.37,0,0,-.05),'soft').add(at(pebble(.13,.11,.02,.3),.41,1.105,.20),'soft').add(at(pebble(.13,.11,.02,.3),.41,1.105,.54),'soft');
    const cl=new THREE.Mesh(new THREE.PlaneGeometry(.30,.10),TEX.cluster);cl.rotation.order='YXZ';cl.position.set(.3425,1.097,.37);cl.rotation.set(-.2,-PI/2,0);d.mesh(cl);d.done() }
  { const s=part('steering'),t=(q,m)=>s.add(at(q,.14,.93,.37,0,0,-.42),m);
    const g=new THREE.TorusGeometry(.176,.0165,18,80);g.rotateY(PI/2);t(g,'soft');
    for(const a of[-.45,PI-.55]){const q=new THREE.TorusGeometry(.176,.0174,18,30,1.0);q.rotateZ(a);q.rotateY(PI/2);t(q,'leather')}
    const st=new THREE.TorusGeometry(.1592,.0014,6,80);st.rotateY(PI/2);t(st,'stitch');
    t(pebble(.07,.115,.15,.45),'soft');const rg=new THREE.TorusGeometry(.030,.0025,8,48);rg.rotateY(PI/2);t(at(rg,-.034,0,0),'chrome');t(at(cyl(.028,.004,'x'),-.034,0,0),'satin');
    for(const k of[-1,1]){t(at(pebble(.022,.052,.10,.4),.0,.004,k*.115),'gloss');t(at(rbox(.012,.058,.105,.008),.008,.004,k*.115),'satin');
      for(const y of[-.012,.018])for(const z of[.095,.128])t(at(rbox(.006,.017,.024,.004),-.011,y,k*z),'satin');t(at(cyl(.007,.022,'z'),-.012,.003,k*.111),'chrome');
      t(beam([[.0,-.04,k*.025],[.004,-.10,k*.04],[0,-.165,k*.055]],.016,.026),'satin');t(at(rbox(.006,.075,.026,.006),.030,.03,k*.128),'satin');
      t(beam([[.06,.005,k*.03],[.055,.01,k*.16],[.045,.012,k*.225]],.016,.022),'black');t(at(pebble(.022,.028,.05,.5),.044,.012,k*.235),'gloss')}
    t(at(cyl(.052,.11,'x'),.09,0,0),'black');t(at(cyl(.034,.36,'x'),.2,0,0),'steelDark');s.add(beam([[.42,.80,.37],[.75,.52,.37]],.022,.022),'steel');
    for(const[z,w,h] of[[.27,.05,.15],[.43,.085,.06]]){s.add(at(rbox(.014,h,w,.005),.63,.50,z,0,0,-.4),'satin').add(beam([[.64,.52,z],[.74,.75,z]],.018,.012),'steel');for(let i=0;i<(h>.1?5:3);i++)s.add(at(rbox(.006,.006,w*.8,.002),.622+(i-(h>.1?2:1))*.0085,.50+(i-(h>.1?2:1))*.020,z,0,0,-.4),'rubber')}
    s.add(at(rbox(.014,.17,.07,.005),.70,.50,.62,0,0,-.5),'rubber').done() }
  const seat=(p,x,z,w,front)=>{ // upholstered seat facing forward
    const bk=(g,dx,dy,dz,m)=>p.add(at(at(g,dx,dy,dz),x-.31,.91,z,0,0,.24),m),cu=(g,dx,dy,dz,m)=>p.add(at(at(g,dx,dy,dz),x+.02,.60,z,0,0,.10),m);
    cu(pebble(.52,.15,w*.64,.38),0,0,0,'leather');for(const k of[-1,1])cu(pebble(.52,.19,w*.23,.5),0,.01,k*w*.39,'soft');
    bk(pebble(.14,.64,w*.64,.38),0,0,0,'leather');for(const k of[-1,1])bk(pebble(.22,.60,w*.23,.5),.02,-.01,k*w*.39,'soft');
    for(let i=0;i<7;i++)bk(rbox(.006,.004,w*.5,.001),.0705,-.22+i*.07,0,'perf');for(let i=0;i<5;i++)cu(rbox(.004,.006,w*.5,.001),-.16+i*.08,.0745,0,'perf');
    for(const k of[-1,1]){for(let i=0;i<18;i++)bk(rbox(.004,.018,.003,.001),.066,-.27+i*.031,k*w*.285,'stitch');for(let i=0;i<14;i++)cu(rbox(.018,.004,.003,.001),-.2+i*.031,.071,k*w*.285,'stitch');}
    p.add(at(pebble(.12,.18,w*.54,.5),x-.42,1.32,z,0,0,.16),'leather').add(at(rbox(.012,.10,w*.34,.006),x-.362,1.325,z,0,0,.16),'soft');for(const k of[-.06,.06])p.add(at(cyl(.007,.14),x-.405,1.22,z+k,0,0,.2),'chrome');
    if(front){bk(pebble(.05,.60,w*.82,.3),-.085,-.02,0,'trim');bk(rbox(.012,.22,w*.62,.008),-.116,-.10,0,'soft');bk(rbox(.016,.012,w*.62,.004),-.118,.012,0,'leather');}
    else for(const k of[-.09,.09])bk(rbox(.006,.014,.026,.002),.072,-.27,k,'satin')};
  { const p=part('seatsF');for(const z of[-.38,.38]){seat(p,-.12,z,.52,1);const o=z>0?1:-1;for(const k of[-.19,.19])p.add(at(rbox(.55,.03,.035,.008),-.12,.42,z+k),'steelDark').add(beam([[.06,.43,z+k],[.02,.53,z+k]],.03,.02),'steel').add(beam([[-.28,.43,z+k],[-.3,.52,z+k]],.03,.02),'steel');p.add(at(rbox(.36,.035,.42,.01),-.12,.51,z),'steelDark');
      p.add(at(pebble(.46,.085,.03,.35),-.13,.535,z+o*.262),'trim').add(at(rbox(.10,.014,.012,.004),-.08,.555,z+o*.28),'chrome').add(at(rbox(.018,.055,.012,.004),-.17,.56,z+o*.28),'chrome').add(at(cyl(.016,.012,'z'),-.23,.545,z+o*.28),'satin');
      p.add(at(rbox(.028,.09,.02,.006),-.26,.60,z-o*.245,0,0,.2),'black').add(at(rbox(.022,.016,.022,.003),-.27,.65,z-o*.245,0,0,.2),'red')}p.done() }
  { const p=part('seatsR');for(const z of[-.43,.0,.43])seat(p,-.86,z,z?.46:.40);p.add(at(rbox(.5,.10,1.28,.02),-.86,.49,0),'trim').add(at(rbox(.03,.56,1.22,.01),-1.30,.90,0,0,0,.24),'carpet');for(const z of[-.22,-.18,.2])p.add(at(rbox(.03,.05,.026,.006),-1.0,.69,z),'black').add(at(rbox(.022,.012,.022,.002),-1.0,.718,z),'red');
    p.add(at(rbox(.012,.05,.03,.004),-1.075,1.07,0,0,0,.24),'leather').done() }
  { const c=part('console');c.add(at(rbox(.86,.17,.24,.04),.03,.55,0),'soft').add(at(rbox(.50,.020,.215,.008),.16,.640,0),'gloss');for(const k of[-1,1])c.add(at(rbox(.80,.014,.008,.003),.04,.622,k*.121),'wood').add(at(rbox(.80,.005,.006,.001),.04,.608,k*.121),'ambient');
    for(const k of[-1,1])c.add(at(pebble(.30,.065,.108,.35),-.245,.680,k*.056),'leather');for(let i=0;i<9;i++)c.add(at(rbox(.018,.003,.003,.001),-.35+i*.026,.7125,.012),'stitch').add(at(rbox(.018,.003,.003,.001),-.35+i*.026,.7125,-.012),'stitch');
    for(const x of[-.035,.055]){c.add(at(cyl(.040,.012),x,.648,-.045),'chrome').add(at(cyl(.036,.014),x,.648,-.045),'black');for(let i=0;i<3;i++)c.add(at(rbox(.012,.006,.008,.002),x+.034*Math.cos(i*2.09),.654,-.045+.034*Math.sin(i*2.09)),'rubber')}
    c.add(at(cyl(.030,.022),.01,.655,.055),'chrome').add(at(cyl(.026,.026),.01,.656,.055),'soft').add(at(rbox(.02,.002,.003,.0005),.01,.670,.055),'ambient');for(let i=0;i<4;i++)c.add(at(rbox(.018,.008,.036,.003),.062+i*.024,.652,.055),'satin');
    for(const k of[-1,1])c.add(at(rbox(.17,.006,.092,.004),.29,.651,k*.052),'rubber').add(at(rbox(.05,.002,.004,.0005),.29,.655,k*.052),'satin');
    c.add(at(rbox(.16,.012,.20,.004),.27,.475,0),'rubber').add(beam([[.36,.62,0],[.40,.74,0]],.2,.03),'soft');
    // rear vents and sockets
    c.add(at(rbox(.012,.13,.19,.008),-.405,.575,0),'gloss');for(const k of[-1,1]){for(let i=0;i<4;i++)c.add(at(rbox(.012,.003,.075,.001),-.411,.595+i*.012,k*.045),'satin');c.add(at(rbox(.008,.008,.018,.002),-.411,.545,k*.03),'chrome')}
    c.done() }
  { const h=part('headliner'),r=h;
    const p=[];for(let i=0;i<90;i++){const[X,Z]=GO.at(2*GO.S*i/90);p.push([GC+X*(X>0?gF(1.6):gR(1.6))*.93,Z*gW(1.6)*.93])}
    const mid=clipHalf(clipHalf(p,1,-.47,1),1,.47,-1);for(const q of[clipHalf(p,1,.47,1),clipHalf(p,1,-.47,-1),clipHalf(mid,0,.16,1),clipHalf(mid,0,-1.27,-1)])r.pan(roofMap,q,'headliner',{lift:-.045,t:.012,gap:0,bev:0,inner:'headliner'});
    r.pan(roofMap,[[-.475,-.47],[-.475,.47],[-.54,.47],[-.54,-.47]],'headliner',{lift:-.050,t:.012,gap:0,inner:'headliner'});
    h.add(at(rbox(.13,.03,.20,.012),.20,1.578,0,0,0,-.1),'headliner').add(at(rbox(.05,.012,.12,.004),.18,1.560,0,0,0,-.1),'gloss');for(const k of[-1,1])h.add(at(rbox(.035,.006,.035,.004),.185,1.555,k*.035,0,0,-.1),'ambient');
    h.on('R');
    h.add(beam([[.79,1.0,.72],[.47,1.22,.645],[.20,1.43,.59],[.04,1.515,.555]],.075,.085),'headliner').add(beam([[.06,1.527,.56],[-.35,1.537,.565],[-.9,1.522,.555],[-1.4,1.478,.54],[-1.68,1.44,.54]],.07,.045),'headliner');
    h.add(beam([[-.31,.38,.735],[-.31,.8,.742],[-.31,1.06,.722]],.05,.155),'trim').add(beam([[-.31,1.05,.722],[-.315,1.3,.655],[-.32,1.53,.575]],.045,.125),'headliner').add(beam([[-1.13,1.03,.70],[-1.10,1.25,.635],[-1.07,1.50,.555]],.05,.13),'headliner');
    h.pan(cabin,top_([[-1.12,1.05],[-1.0,1.50],[-1.62,1.48],[-1.95,1.12],[-1.95,1.05]]),'headliner',{lift:-.05,t:.02,inner:'headliner'}).pan(cabin,top_([[-1.24,1.12],[-1.14,1.46],[-1.44,1.44],[-1.66,1.21],[-1.60,1.12]]),'privacy',{lift:-.066,t:.008,inner:'privacy'});
    h.pan(body,side([[-1.06,1.03],[-.98,.80],[-1.25,.80],[-1.98,.80],[-1.98,1.03]]),'trim',{lift:-.09,t:.02,inner:'trim'});
    for(const x of[-.02,-.72])h.add(tube([[x+.10,1.527,.532],[x+.085,1.505,.512],[x,1.498,.505],[x-.085,1.505,.512],[x-.10,1.527,.532]],.0085,24),'headliner');
    h.add(at(rbox(.17,.014,.34,.006),.10,1.545,.34,-.05,0,.14),'soft').add(at(rbox(.09,.004,.13,.002),.10,1.536,.34,-.05,0,.14),'mirror');
    for(const[a,b] of[[.72,-.24],[-.38,-.84]])h.add(at(rbox(a-b,.012,.10,.004),(a+b)/2,.412,.79),'satin').add(at(rbox((a-b)*.5,.004,.012,.001),(a+b)/2,.420,.79),'ambient');
    const sq=(x,y)=>{const q=y<1.03?body(...B(x,y)):cabin(...G(x,y));return [q.x,q.y,q.z-.05]},cp=(y)=>{const q=cabin(.91,y);return [q.x,q.y,q.z-.05]};
    for(const q of[[sq(.80,.44),sq(.80,.7),sq(.79,.99),cp(1.18),cp(1.35),cp(1.5),sq(.0,1.55),sq(-.24,1.55),sq(-.245,1.2),sq(-.245,.9),sq(-.245,.44)],[sq(-.375,.44),sq(-.375,.9),sq(-.375,1.2),sq(-.375,1.55),sq(-.97,1.54),sq(-1.08,1.25),sq(-1.12,1.02),sq(-1.03,.82),sq(-.88,.6),sq(-.83,.44)]])h.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(q.map(v=>V(...v)),true,'centripetal'),120,.011,8,true),'rubber');
    h.mir().done() }
  { const b=part('belts').on('R'),w=(p,n)=>b.add(beam(p,.004,.045,n||16),'webbing');
    w([[-.335,1.27,.628],[-.35,1.05,.655],[-.36,.75,.69],[-.33,.46,.69]]);b.add(at(rbox(.03,.05,.05,.01),-.335,1.29,.625),'trim').add(at(rbox(.05,.03,.012,.004),-.345,1.265,.628),'chrome').add(at(rbox(.045,.055,.012,.005),-.355,.82,.675),'chrome').add(at(cyl(.045,.05,'x'),-.32,.47,.75),'plastic');
    w([[-1.23,1.22,.58],[-1.10,1.14,.585],[-1.02,.90,.63],[-1.0,.60,.66]]);b.add(at(rbox(.05,.03,.05,.01),-1.24,1.23,.58),'trim').add(at(rbox(.012,.055,.045,.005),-1.045,.98,.615),'chrome');
    b.add(tube([[.02,1.565,.605],[-.4,1.578,.605],[-1.0,1.56,.595],[-1.6,1.50,.57]],.013,40),'airbag').add(at(cyl(.02,.12,'x'),-1.45,1.54,.57),'steel');b.mir().done() }
  { const h=part('hvac');h.add(at(rbox(.20,.26,.34,.03),.70,.80,0),'plastic').add(at(cyl(.11,.13,'z'),.70,.78,-.27),'plastic').add(at(cyl(.07,.135,'z'),.70,.78,-.275),'satin').add(at(rbox(.03,.2,.28,.004),.80,.8,0),'alloyFin').add(tube([[.68,.93,-.10],[.62,.97,-.3],[.5,.965,-.58]],.035,30),'plastic').add(tube([[.68,.93,.10],[.62,.97,.3],[.5,.965,.58]],.035,30),'plastic').add(tube([[.65,.68,.1],[.5,.44,.13],[.0,.42,.13]],.025,30),'plastic');
    for(let i=0;i<14;i++)h.add(at(rbox(.034,.004,.27,.001),.80,.71+i*.0135,0),'alloy');h.done() }
  { const c=part('carpet');c.add(at(rbox(1.68,.02,1.36,.008),-.03,.405,0),'carpet').add(at(rbox(.95,.02,1.0,.008),-1.53,.615,0),'carpet');for(const k of[-1,1])c.add(at(rbox(.92,.28,.03,.012),-1.53,.75,k*.51),'trim');c.add(at(rbox(.10,.05,1.24,.015),-2.02,.635,0),'plastic').add(at(rbox(.07,.006,1.0,.002),-2.02,.662,0),'satin').add(at(rbox(.42,.018,1.36,.008),.735,.545,0,0,0,.95),'carpet').add(at(rbox(.62,.010,1.10,.004),-1.66,.995,0),'trim').add(at(cyl(.022,1.14,'z'),-1.36,.99,0),'plastic').add(at(rbox(.03,.024,1.10,.006),-1.965,.997,0),'soft');
    for(const k of[-1,1]){for(const x of[-1.25,-1.9])c.add(at(new THREE.TorusGeometry(.018,.004,8,20),x,.632,k*.44,PI/2.6,0,0),'chrome');c.add(at(rbox(.05,.022,.008,.003),-1.72,.84,k*.49),'ambient').add(at(rbox(.42,.05,.006,.003),-1.5,.72,k*.49),'mesh')}c.add(at(cyl(.014,.01,'z'),-1.88,.80,.492),'chrome').add(at(pebble(.30,.12,.20,.4),-1.28,.69,-.34),'black').add(at(rbox(.12,.012,.02,.004),-1.28,.752,-.34),'orange');
    for(const z of[-.42,.42])c.add(at(rbox(.26,.012,.40,.005),-.52,.423,z),'black');for(const z of[-.38,.38])c.add(at(rbox(.46,.012,.42,.005),.40,.423,z),'black').add(at(rbox(.42,.014,.005,.001),.40,.424,z+.19),'stitch').add(at(rbox(.42,.014,.005,.001),.40,.424,z-.19),'stitch');c.done() }

  /* --- powertrain --- */
  const ex=1.38;
  { const b=part('bay');
    b.add(at(rbox(.18,.012,1.18,.005),1.96,.938,0),'plastic').add(at(rbox(.07,.03,.07,.008),2.0,.948,0),'steel').add(at(rbox(.02,.02,.05,.004),2.03,.965,0),'orange');for(let i=0;i<9;i++)b.add(at(cyl(.009,.008),1.92,.947,-.52+i*.13),'black');
    for(const k of[-1,1])b.add(at(rbox(.78,.012,.13,.005),1.44,.972,k*.725),'plastic');b.add(tube([[.94,1.03,-.70],[1.0,1.045,0],[.94,1.03,.70]],.012,40),'rubber');
    b.add(at(rbox(.17,.18,.24,.012),1.0,.80,-.50),'black').add(at(rbox(.175,.02,.245,.006),1.0,.89,-.50),'plastic').add(at(cyl(.011,.02),.95,.91,-.42),'steel').add(at(cyl(.011,.02),.95,.91,-.58),'steel').add(at(rbox(.045,.028,.045,.008),.95,.918,-.42),'red');
    b.add(at(cyl(.10,.07,'x'),.93,.80,.37),'black').add(at(cyl(.022,.12,'x'),1.02,.80,.37),'alloyL').add(at(pebble(.10,.055,.06,.4),1.03,.85,.37),'tank').add(at(cyl(.022,.02),1.03,.885,.37),'black');
    b.add(at(pebble(.17,.17,.13,.4),1.07,.85,.56),'tank').add(at(cyl(.028,.03),1.07,.945,.56),'black').add(tube([[1.12,.80,.53],[1.25,.80,.44],[1.33,.76,.20]],.012,30),'rubber');
    b.add(at(rbox(.22,.12,.16,.015),1.68,.83,.54),'black').add(at(rbox(.225,.02,.165,.006),1.68,.90,.54),'plastic').add(at(cyl(.026,.03),1.74,.94,-.56),'cool').add(tube([[1.74,.93,-.56],[1.76,.75,-.58],[1.78,.50,-.60]],.014,20),'tank');
    b.add(tube([[1.03,.88,-.42],[1.2,.93,-.36],[1.6,.92,.40],[1.68,.90,.48]],.009,50),'red').done() }
  { const e=part('engine');
    e.add(at(rbox(.30,.30,.46,.02),ex,.55,-.15),'alloy').add(at(rbox(.27,.13,.45,.015),ex,.765,-.15),'alloyL').add(at(rbox(.25,.06,.44,.025),ex,.86,-.15),'black').add(at(rbox(.26,.12,.42,.03),ex,.35,-.15),'steelDark');
    for(let i=0;i<4;i++){const z=-.31+i*.107;e.add(at(cyl(.022,.05),ex,.90,z),'plastic').add(at(rbox(.06,.02,.035,.006),ex+.02,.925,z),'plastic').add(at(cyl(.047,.015,'x'),ex-.152,.60,z),'alloyL');for(const y of[.47,.52,.66])e.add(at(rbox(.012,.016,.08,.004),ex+.155,y,z),'alloyL')}
    for(let i=0;i<5;i++)for(const x of[-.115,.115])e.add(at(cyl(.008,.012,'y',.008,6),ex+x,.835,-.35+i*.1),'steel');
    e.add(at(cyl(.03,.025),ex-.07,.90,.02),'amber').add(at(rbox(.29,.50,.04,.02),ex,.62,-.40),'alloyL');
    for(const[x,y,r] of[[0,.42,.075],[.11,.6,.04],[-.09,.66,.045],[.02,.74,.035]])e.add(at(cyl(r,.035,'z'),ex+x,y,-.44),'steelDark').add(at(cyl(r*.4,.045,'z'),ex+x,y,-.442),'steel');
    const bp=[[0,.345],[.075,.42],[.15,.6],[.11,.64],[.03,.775],[-.02,.76],[-.135,.66],[-.075,.42]];e.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(bp.map(p=>V(ex+p[0],p[1],-.445)),true),80,.008,6,true),'rubber');
    e.add(at(cyl(.036,.09,'x'),ex+.19,.43,-.02),'amber');e.done() }
  { const d=part('dht');
    d.add(at(cyl(.175,.10,'z'),ex,.50,.135),'alloy').add(at(cyl(.165,.20,'z'),ex,.50,.27),'alloyL').add(at(cyl(.12,.17,'z'),ex-.16,.60,.25),'alloy').add(at(rbox(.26,.14,.22,.03),ex-.02,.37,.25),'alloy');
    for(let i=0;i<10;i++){const a=i*PI/5;d.add(at(rbox(.02,.02,.19,.004),ex+.168*Math.cos(a),.50+.168*Math.sin(a),.27),'alloy').add(at(cyl(.009,.02,'z',.009,6),ex+.155*Math.cos(a),.5+.155*Math.sin(a),.19),'steel')}
    // exposed drive motor: stator, copper windings, rotor
    d.add(at(lathe([[.105,-.05],[.155,-.05],[.155,.05],[.105,.05],[.105,-.05]],'z'),ex,.5,.44),'steelDark');
    for(let i=0;i<24;i++){const a=i*PI/12;for(const z of[.383,.497])d.add(at(new THREE.TorusGeometry(.018,.007,6,12),ex+.128*Math.cos(a),.5+.128*Math.sin(a),z,PI/2,0,0),'copper');d.add(at(rbox(.012,.02,.11,.002),ex+.112*Math.cos(a),.5+.112*Math.sin(a),.44,0,0,a),'copper')}
    d.add(at(cyl(.088,.11,'z'),ex,.5,.44),'steel').add(at(cyl(.025,.22,'z'),ex,.5,.46),'steel');for(let i=0;i<8;i++){const a=i*PI/4;d.add(at(rbox(.03,.012,.112,.002),ex+.066*Math.cos(a),.5+.066*Math.sin(a),.441,0,0,a+PI/2),'magnet')}
    d.add(at(lathe([[.05,-.035],[.105,-.035],[.105,.035],[.05,.035],[.05,-.035]],'z',40),ex-.16,.60,.37),'copper').add(at(cyl(.045,.09,'z'),ex-.16,.60,.37),'steel');
    // drive shafts
    for(const k of[1,-1]){const z0=k>0?.5:-.42;d.add(beam([[ex-.05,.37,k*.36],[FX,.365,k*.68]],.026,.026),'steel').add(at(lathe([[.045,0],[.03,.02],[.042,.035],[.026,.055],[.036,.07],[.02,.09]],'z',24),ex-.05,.37,k*.36,k>0?0:PI,0,0),'rubber').add(at(lathe([[.05,0],[.034,.02],[.046,.035],[.028,.055],[.036,.07],[.02,.09]],'z',24),FX,.365,k*.70,k>0?PI:0,0,0),'rubber')}
    d.done() }
  { const t=part('turbo');for(let i=0;i<4;i++){const z=-.31+i*.107;t.add(tube([[ex-.15,.74,z],[ex-.22,.735,z],[ex-.27,.70,lerp(z,-.15,.55)],[ex-.29,.655,-.15]],.02,24),'heat')}
    const vol=(r,x,y,z,m)=>{const p=[];for(let i=0;i<=30;i++){const a=i/30*2*PI;p.push(V(x+(r+.012*i/30)*Math.cos(a),y+(r+.012*i/30)*Math.sin(a),z))}for(let i=0;i<30;i++){const w=.017+.014*i/30;t.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([p[i],p[i+1]]),1,w,12),m)}t.add(at(cyl(r*1.05,.05,'z'),x,y,z),m)};
    vol(.06,ex-.29,.63,-.20,'heat');vol(.06,ex-.29,.63,-.07,'alloyL');t.add(at(cyl(.035,.1,'z'),ex-.29,.63,-.135),'steelDark').add(at(cyl(.036,.05,'z'),ex-.29,.63,-.02),'alloyL').add(at(cyl(.026,.052,'z'),ex-.29,.63,-.018),'black').add(at(cyl(.028,.07,'x'),ex-.30,.73,-.02),'alloyL');
    t.add(tube([[ex-.29,.60,-.26],[ex-.30,.52,-.30],[ex-.31,.42,-.28]],.035,20),'heat').done() }
  { const t=part('intake');for(let i=0;i<4;i++){const z=-.31+i*.107;t.add(tube([[ex+.14,.74,z],[ex+.21,.77,z],[ex+.245,.70,z],[ex+.22,.60,z]],.021,24),'plastic')}
    t.add(at(cyl(.045,.44,'z'),ex+.225,.585,-.15),'plastic').add(at(cyl(.034,.05,'z'),ex+.225,.585,.095),'alloyL').add(at(rbox(.26,.15,.24,.03),ex+.02,.80,-.60+.02),'plastic').add(at(rbox(.27,.02,.25,.008),ex+.02,.825,-.58),'black').add(tube([[ex+.12,.84,-.52],[ex+.26,.87,-.4],[ex+.42,.86,-.25]],.035,26),'plastic').add(tube([[ex-.10,.82,-.55],[ex-.24,.78,-.42],[ex-.30,.70,-.2],[ex-.29,.64,.02]],.028,30),'rubber');
    for(let i=0;i<6;i++)t.add(at(rbox(.2,.012,.006,.002),ex+.02,.882,-.66+i*.03),'plastic');t.done() }
  { const r=part('radiator');for(const[x,w,m] of[[2.03,.028,'alloyFin'],[1.99,.03,'alloyFin']])r.add(at(rbox(w,.44,.78,.004),x,.63,0),m);
    for(let i=0;i<26;i++)r.add(at(rbox(.032,.005,.77,.001),2.032,.425+i*.0165,0),'alloy');for(const k of[-1,1])r.add(at(rbox(.06,.46,.05,.015),2.01,.63,k*.41),'plastic').add(at(cyl(.02,.08,'x'),1.95,.63+k*.16,k*.41),'plastic');
    r.add(at(rbox(.03,.46,.80,.01),1.95,.63,0),'plastic');for(const k of[-1,1]){r.add(at(lathe([[.165,-.02],[.18,-.02],[.18,.02],[.165,.02],[.165,-.02]],'x'),1.925,.63,k*.2),'plastic').add(at(cyl(.155,.006,'x'),1.932,.63,k*.2),'black').add(at(cyl(.045,.04,'x'),1.92,.63,k*.2),'plastic');for(let i=0;i<7;i++){const a=i*2*PI/7;r.add(at(rbox(.008,.115,.045,.003),1.918,.63+.10*Math.cos(a),k*.2+.10*Math.sin(a),a,.5,0),'satin')}}
    r.add(tube([[1.93,.80,.40],[1.75,.82,.36],[ex+.12,.80,.12]],.022,24),'rubber').add(tube([[1.93,.47,-.40],[1.72,.45,-.38],[ex+.12,.50,-.30]],.022,24),'rubber').done() }
  { const b=part('battery');const x0=.02,y=.245;
    b.add(at(rbox(1.36,.035,1.06,.012),x0,y-.045,0),'alloy');for(const k of[-1,1])b.add(at(rbox(1.36,.09,.05,.01),x0,y,k*.53),'alloy');for(const k of[-1,1])b.add(at(rbox(.05,.09,1.06,.01),x0+k*.66,y,0),'alloy');
    b.add(at(rbox(1.24,.01,.96,.003),x0,y-.022,0),'cool');
    for(let i=0;i<6;i++)for(const k of[-1,1]){const x=x0-.515+i*.206;b.add(at(rbox(.19,.068,.44,.008),x,y+.018,k*.235),'cell');for(let c=0;c<9;c++)b.add(at(rbox(.17,.071,.003,.0005),x,y+.018,k*.235-.17+c*.043),'black');for(const q of[-.06,.06])b.add(at(rbox(.018,.006,.40,.001),x+q,y+.056,k*.235),'copper')}
    b.add(at(rbox(.10,.07,.22,.012),x0+.72,y+.01,.1),'black');for(const z of[.05,.15])b.add(at(cyl(.02,.05,'x'),x0+.78,y+.01,z),'orange');
    for(let i=0;i<8;i++)for(const k of[-1,1])b.add(at(cyl(.012,.012,'y',.012,6),x0-.6+i*.171,y+.05,k*.53),'steel');b.done();
  }
  { const p=part('pdu');const c=[ex+.02,.86,.33];p.add(at(rbox(.32,.13,.30,.02),...c),'alloyL').add(at(rbox(.30,.02,.28,.006),c[0],c[1]+.07,c[2]),'alloy');for(let i=0;i<11;i++)p.add(at(rbox(.28,.018,.006,.001),c[0],c[1]+.086,c[2]-.125+i*.025),'alloyL');for(let i=0;i<3;i++)p.add(at(cyl(.016,.05,'x'),c[0]-.18,c[1],c[2]-.07+i*.06),'orange');p.add(at(rbox(.07,.05,.02,.005),c[0]+.05,c[1],c[2]+.155),'black').done() }
  { const p=part('port').on('R');const x=-1.62,y=.885,z=.845;
    p.add(at(rbox(.16,.20,.02,.03),x,y,z+.012),'black').add(at(cyl(.045,.03,'z'),x,y+.035,z+.02),'plastic').add(at(rbox(.085,.045,.03,.02),x,y-.05,z+.02),'plastic');for(let i=0;i<7;i++){const a=i?i*PI/3:0,r=i?.024:0;p.add(at(cyl(.006,.034,'z'),x+r*Math.cos(a),y+.035+r*Math.sin(a),z+.022),'chrome')}for(const k of[-.022,.022])p.add(at(cyl(.011,.034,'z'),x+k,y-.05,z+.022),'chrome');
    p.add(at(rbox(.12,.15,.07,.02),x,y,z-.045),'black').add(tube([[x,y-.05,z-.08],[x+.08,.72,.72],[x+.40,.52,.70],[-.84,.40,.68]],.017,50),'orange').done() }
  { const h=part('hv');for(const z of[.05,.15])h.add(tube([[.80,.255,z],[.95,.27,z],[1.02,.45,z+.05],[1.08,.75,z+.12],[ex-.14,.86,z+.2]],.012,50),'orange');for(let i=0;i<3;i++)h.add(tube([[ex-.16,.86,.26+i*.06],[ex-.24,.80,.30+i*.05],[ex-.22,.68,.38+i*.03],[ex-.06,.64,.44]],.009,30),'orange');for(const x of[.93])h.add(at(rbox(.03,.03,.15,.005),x,.262,.1),'black');h.done() }
  { const t=part('tank');t.add(at(rbox(.34,.20,.98,.06),-.88,.33-.04,0),'plastic').add(at(rbox(.26,.07,.4,.03),-.88,.40,-.26),'plastic').add(at(cyl(.07,.02),-.88,.41,.2),'steel').add(at(cyl(.05,.05),-.88,.425,.2),'plastic2');for(const z of[-.28,.28])t.add(beam([[-1.06,.37,z],[-1.03,.19,z],[-.73,.19,z],[-.70,.37,z]],.03,.006),'steel');t.add(tube([[-.92,.36,-.46],[-1.02,.50,-.66],[-1.5,.76,-.80],[-1.62,.86,-.85]],.02,40),'plastic2').add(at(cyl(.032,.04,'z'),-1.62,.87,-.865),'black').done() }
  { const e=part('exhaust');e.add(tube([[1.07,.42,-.28],[1.0,.30,-.27],[.85,.215,-.2]],.032,20),'heat').add(at(lathe([[.03,-.17],[.065,-.12],[.065,.12],[.03,.17]],'x',32),.72,.195,-.2),'heat').add(tube([[.56,.195,-.2],[.4,.175,-.6],[-.5,.175,-.62],[-.9,.17,-.56],[-1.15,.2,-.36],[-1.6,.25,-.2],[-1.72,.3,-.1]],.027,80),'steel').add(at(lathe([[.02,-.31],[.085,-.27],[.095,0],[.085,.27],[.02,.31]],'z',36),-1.85,.32,.05),'steel').add(tube([[-1.88,.31,.33],[-1.98,.29,.45],[-2.1,.28,.48]],.024,20),'chrome').done() }

  /* --- chassis --- */
  { const f=part('fsub'),b=(p,w,h,m='chassis')=>f.add(beam(p,w,h),m);
    b([[1.52,.26,-.42],[1.54,.26,0],[1.52,.26,.42]],.09,.06);b([[1.08,.25,-.44],[1.06,.25,0],[1.08,.25,.44]],.12,.06);for(const k of[-1,1]){b([[1.52,.26,k*.40],[1.3,.25,k*.37],[1.06,.25,k*.42]],.08,.07);
      b([[1.50,.245,k*.43],[1.40,.225,k*.60],[FX,.22,k*.72]],.055,.04,'alloy');b([[1.10,.24,k*.45],[1.2,.225,k*.60],[FX,.22,k*.72]],.055,.04,'alloy');f.add(at(cyl(.035,.07,'x'),1.50,.245,k*.43),'rubber').add(at(cyl(.035,.07,'x'),1.10,.24,k*.45),'rubber').add(at(new THREE.SphereGeometry(.028,16,12),FX,.235,k*.72),'steel');
      f.add(at(lathe([[.03,0],[.02,.03],[.028,.05],[.018,.08],[.024,.10],[.012,.13]],'z',20),1.12,.34,k*.38,k>0?0:PI,0,0),'rubber').add(beam([[1.12,.34,k*.5],[1.18,.335,k*.72]],.018,.018),'steel')}
    f.add(at(cyl(.028,.78,'z'),1.12,.34,0),'alloyL').add(at(cyl(.05,.14,'z'),1.17,.37,.16),'black');f.add(tube([[FX+.10,.33,-.60],[1.0,.31,-.52],[.97,.32,-.3],[.97,.32,.3],[1.0,.31,.52],[FX+.10,.33,.60]],.012,70),'black').done() }
  const spring=(p,x,y,z,r,h,t)=>p.add(at(coil(r,h,t,.0085),x,y,z),'spring');
  { const s=part('fstrut').on('R'),x=FX-.02,z=.60;s.add(at(cyl(.028,.30),x,.50,z),'black').add(at(cyl(.012,.32),x,.75,z),'chrome');spring(s,x,.71,z,.066,.27,5);s.add(at(cyl(.078,.012),x,.57,z),'steelDark').add(at(cyl(.075,.02),x,.86,z),'steelDark').add(at(cyl(.055,.035),x,.885,z),'rubber').add(at(cyl(.03,.09),x,.80,z),'rubber').add(at(rbox(.05,.14,.10,.01),x,.40,z+.05),'alloy');for(let i=0;i<3;i++){const a=i*2*PI/3;s.add(at(cyl(.006,.035),x+.045*Math.cos(a),.91,z+.045*Math.sin(a)),'steel')}s.mir().done() }
  { const r=part('rsub'),b=(p,w,h,m='chassis')=>r.add(beam(p,w,h),m);b([[-1.18,.33,-.40],[-1.17,.34,0],[-1.18,.33,.40]],.08,.07);b([[-1.55,.33,-.42],[-1.57,.34,0],[-1.55,.33,.42]],.08,.07);
    for(const k of[-1,1]){b([[-1.05,.34,k*.44],[-1.36,.32,k*.36],[-1.68,.36,k*.44]],.07,.07);b([[-1.55,.27,k*.36],[RX-.12,.25,k*.72]],.09,.03,'steelDark');b([[-1.18,.27,k*.36],[RX+.10,.25,k*.72]],.035,.035,'alloy');b([[-1.30,.42,k*.38],[RX+.02,.50,k*.70]],.035,.035,'alloy');b([[-1.0,.33,k*.66],[-1.15,.33,k*.70],[RX,.36,k*.73]],.03,.07,'steelDark');r.add(at(cyl(.04,.07,'z'),-.98,.33,k*.66),'rubber').add(at(rbox(.13,.26,.06,.03),RX,.37,k*.72),'alloy')}
    r.add(tube([[RX-.08,.30,-.62],[-1.66,.29,-.5],[-1.67,.29,.5],[RX-.08,.30,.62]],.01,60),'black').done() }
  { const s=part('rstrut').on('R');spring(s,RX-.10,.415,.52,.058,.25,5);s.add(at(cyl(.06,.02),RX-.10,.285,.52),'steelDark').add(at(cyl(.06,.02),RX-.10,.55,.52),'rubber');s.add(at(cyl(.025,.28),RX-.13,.42,.64,0,0,.1),'black').add(at(cyl(.011,.26),RX-.155,.64,.63,0,0,.1),'chrome').add(at(cyl(.032,.10),RX-.16,.67,.63,0,0,.1),'rubber').mir().done() }
  { const b=part('brakes').on('R');for(const[x,r,f] of[[FX,.160,1],[RX,.150,0]]){const z=.80;
      for(const d of f?[-.011,.011]:[0])b.add(at(lathe([[.085,-.004],[r,-.004],[r,.004],[.085,.004],[.085,-.004]],'z',72),x,WY,z+d),'disc');if(f)for(let i=0;i<36;i++){const a=i*PI/18;b.add(at(rbox(.06,.004,.014,.001),x+.125*Math.cos(a),WY+.125*Math.sin(a),z,0,0,a),'steelDark')}
      b.add(at(cyl(.088,.05,'z'),x,WY,z+.012),'steelDark').add(at(cyl(.035,.09,'z'),x,WY,z+.03),'steel').add(at(cyl(.06,.09,'z'),x,WY,z-.06),'alloy');for(let i=0;i<5;i++){const a=i*2*PI/5+.3;b.add(at(cyl(.007,.05,'z'),x+.055*Math.cos(a),WY+.055*Math.sin(a),z+.05),'steel')}
      const cg=(()=>{const h=new THREE.Shape();h.absarc(0,0,r+.022,-.5,.5,false);h.absarc(0,0,r-.055,.5,-.5,true);const g=new THREE.ExtrudeGeometry(h,{depth:f?.075:.06,bevelEnabled:true,bevelSize:.006,bevelThickness:.006,bevelSegments:2,curveSegments:14});g.translate(0,0,f?-.037:-.03);return g})();b.add(at(cg,x,WY,z,0,0,f?PI:PI),'caliper');for(const y of[-.035,.035])b.add(at(cyl(.02,.02,'z'),x-r+.015,WY+y,z-.05),'steel')}
    b.mir().done() }
  { const w=part('wheels').on('R');for(const x of[FX,RX]){const z=.805,T=(g,m)=>w.add(at(g,x,WY,z),m),hw=.117;
      T(lathe([[.243,-hw+.012],[.262,-hw],[.315,-hw-.004],[.345,-hw+.008],[.359,-hw+.03],[.362,-.04],[.362,.04],[.359,hw-.03],[.345,hw-.008],[.315,hw+.004],[.262,hw],[.243,hw-.012]],'z',96),'rubber');
      for(const r of[.285,.325])T(at(new THREE.TorusGeometry(r,.0022,6,96),0,0,hw+.003),'rubber');
      for(let i=0;i<64;i++){const a=i*2*PI/64;for(const[zz,sk] of[[-.092,.25],[-.03,-.18],[.03,.18],[.092,-.25]])T(at(at(rbox(.012,.023,zz*zz>.004?.036:.044,.002),.3625-(zz*zz>.004?.004:0),0,zz,sk,0,0),0,0,0,0,0,a+(zz>0?.03:0)),'rubber')}
      T(lathe([[.236,-hw+.006],[.247,-hw+.004],[.247,-hw+.016],[.225,-.07],[.205,-.03],[.205,.05],[.232,hw-.018],[.247,hw-.012],[.250,hw-.001],[.240,hw+.001],[.226,hw-.016],[.196,.05],[.196,-.03],[.216,-.07],[.236,-hw+.006]],'z',96),'rimDark');
      T(lathe([[.236,hw-.006],[.250,hw-.001],[.247,hw+.003],[.236,hw+.002]],'z',96),'rim');
      for(let i=0;i<5;i++){const a=i*2*PI/5+PI/2;for(const k of[-1,1]){const h=new THREE.Shape();h.moveTo(.045,k*.004);h.lineTo(.238,k*.026);h.lineTo(.238,k*.062);h.lineTo(.13,k*.040);h.lineTo(.05,k*.030);h.closePath();const g=new THREE.ExtrudeGeometry(h,{depth:.018,bevelEnabled:true,bevelSize:.003,bevelThickness:.004,bevelSegments:2});
          const p=g.attributes.position;for(let q=0;q<p.count;q++){const r=Math.hypot(p.getX(q),p.getY(q));p.setZ(q,p.getZ(q)+hw-.052+.034*smooth(r/.23))}g.computeVertexNormals();const g2=at(g.clone(),0,0,0,0,0,a);T(at(g,0,0,0,0,0,a),'rim');
          const p2=g2.attributes.position;for(let q=0;q<p2.count;q++)p2.setZ(q,p2.getZ(q)-.02);T(g2,'rimDark')}
        T(at(cyl(.009,.02,'z',.009,6),.032*Math.cos(a+.6)*1.55,.032*Math.sin(a+.6)*1.55,hw-.03),'steel')}
      T(at(cyl(.062,.03,'z'),0,0,hw-.045),'rimDark');T(at(cyl(.03,.016,'z',.028),0,0,hw-.022),'satin');T(at(cyl(.005,.03,'z'),.215,.03,hw-.02),'rubber')}
    w.mir().done() }

  /* --- sensors --- */
  { const a=part('adas'),box=(x,y,z,w,h,d,ry=0)=>a.add(at(rbox(w,h,d,.008),x,y,z,0,ry,0),'sensor').add(at(rbox(w*.4,h*1.15,d*.5,.004),x-Math.sign(x||1)*w*.5,y,z,0,ry,0),'steel');
    box(2.12,.44,0,.035,.09,.12);a.add(at(rbox(.09,.045,.16,.012),.35,1.515,0,0,0,.35),'sensor').add(at(cyl(.014,.03,'x'),.405,1.515,.03),'mirror').add(at(cyl(.014,.03,'x'),.405,1.515,-.03),'mirror');
    for(const k of[1,-1]){box(1.84,.50,k*.68,.03,.07,.09,k*-.8);box(-1.94,.53,k*.64,.03,.08,.10,k*.8);a.on(k>0?'R':'L').add(at(cyl(.016,.03),.66,1.04,k*1.03),'sensor').on('C');for(const z of[.2,.5])a.add(at(cyl(.013,.035,'x'),2.18-z*z*.15,.47,k*z),'sensor').add(at(cyl(.013,.035,'x'),-2.2+z*z*.1,.52,k*z),'sensor')}
    a.add(at(cyl(.016,.03,'x'),2.2,.965,0),'sensor').on('T').add(at(cyl(.016,.03,'x'),-2.2,.86,0),'sensor').on('C');
    a.add(at(rbox(.16,.045,.22,.01),.68,.655,-.2),'sensor');for(let i=0;i<8;i++)a.add(at(rbox(.14,.012,.008,.001),.68,.680,-.29+i*.026),'alloyL');
    a.add(tube([[.74,.65,-.2],[.84,.62,-.3],[1.4,.60,-.55],[1.9,.5,-.5],[2.1,.44,0]],.006,60,6),'wire').add(tube([[.74,.64,-.22],[.83,.50,-.45],[.78,.385,-.70],[-.3,.385,-.70],[-1.2,.6,-.6],[-2.0,.56,-.62]],.006,60,6),'wire').add(tube([[.7,.66,-.2],[.85,1.0,-.76],[.28,1.42,-.67],[.33,1.54,0]],.006,60,6),'wire').done() }
  return parts;
}
