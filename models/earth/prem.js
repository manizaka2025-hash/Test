// Preliminary Reference Earth Model (Dziewonski & Anderson 1981), x = r/6371.
// The ocean layer is replaced by upper crust so waves start in rock. The 80-220 km zone uses the isotropic fit.
export const R=6371;
const L=[ // outer radius, density, P speed, S speed (polynomials in x)
[1221.5,[13.0885,0,-8.8381],[11.2622,0,-6.364],[3.6678,0,-4.4475]],
[3480,[12.5815,-1.2638,-3.6426,-5.5281],[11.0487,-4.0362,4.8023,-13.5732],[0]],
[3630,[7.9565,-6.4761,5.5283,-3.0807],[15.3891,-5.3181,5.5242,-2.5514],[6.9254,1.4672,-2.0834,.9783]],
[5600,[7.9565,-6.4761,5.5283,-3.0807],[24.952,-40.4673,51.4832,-26.6419],[11.1671,-13.7818,17.4575,-9.2777]],
[5701,[7.9565,-6.4761,5.5283,-3.0807],[29.2766,-23.6027,5.5242,-2.5514],[22.3459,-17.2473,-2.0834,.9783]],
[5771,[5.3197,-1.4836],[19.0957,-9.8672],[9.9839,-4.9324]],
[5971,[11.2494,-8.0298],[39.7027,-32.6166],[22.3512,-18.5856]],
[6151,[7.1089,-3.8045],[20.3926,-12.2569],[8.9496,-4.4597]],
[6346.6,[2.691,.6924],[4.1875,3.9382],[2.1519,2.3481]],
[6356,[2.9],[6.8],[3.9]],
[6371,[2.6],[5.8],[3.2]]];
const poly=(c,x)=>c.reduceRight((s,k)=>s*x+k,0);
const at=r=>L.find(l=>r<=l[0])||L[L.length-1];
export const density=r=>poly(at(r)[1],r/R),vp=r=>poly(at(r)[2],r/R),vs=r=>poly(at(r)[3],r/R);
// pressure by integrating the weight of everything above
const G=6.6743e-11,dr=1,mass=new Float64Array(R+1),press=new Float64Array(R+1);
for(let r=1;r<=R;r++)mass[r]=mass[r-1]+4*Math.PI*((r-.5)*1e3)**2*density(r-.5)*1e3*dr*1e3;
for(let r=R-1;r>=0;r--)press[r]=press[r+1]+G*(mass[r]+mass[r+1])/2/((r+.5)*1e3)**2*density(r+.5)*1e3*1e3/1e9;
export const pressure=r=>press[Math.round(Math.min(R,Math.max(0,r)))],totalMass=mass[R],gravity=r=>r<1?0:G*mass[Math.round(r)]/(r*1e3)**2;
// temperature is estimated from mineral physics, not measured: depth km, degrees C
const T=[[0,15],[35,500],[100,1300],[410,1550],[660,1650],[2650,2400],[2891,3700],[5150,5200],[6371,5400]];
export const temperature=d=>{for(let i=1;i<T.length;i++)if(d<=T[i][0]){const[a,b]=T[i-1],[c,e]=T[i];return b+(e-b)*(d-a)/(c-a)}return 5400};
export const layerAt=d=>d<=24.4?'Crust':d<=670?'Upper mantle':d<2891?'Lower mantle':d<=5149.5?'Outer core, liquid':'Inner core, solid';
// ---- ray tracing: thin shells of constant speed, straight path in each, ray parameter p (s/rad) conserved
const edges=[];{let top=R;const stops=L.map(l=>l[0]).slice(0,-1).reverse().concat(0);for(const b of stops){const n=Math.ceil((top-b)/12);for(let i=0;i<n;i++)edges.push(top-(top-b)*i/n);top=b}edges.push(0)}
export function trace(p,wave){
  const f=wave==='S'?vs:vp,ps=[0],rs=[R],ts=[0];let a=0,t=0,cls=wave;
  for(let i=0;i<edges.length-1;i++){
    const r1=edges[i],r2=edges[i+1],v=f((r1+r2)/2);
    if(!v)return {p,cls:'stop',ang:ps,r:rs,t:ts};
    const b=p*v; // closest approach of the straight path in this shell
    if(b>=r1){if(r1<=1221.5)cls='PKIKP';break} // the last case bounces off the inner core
    if(r1<=3480&&wave==='P')cls=r1<=1221.5?'PKIKP':'PKP';
    if(b>=r2){a+=Math.acos(b/r1);t+=Math.sqrt(r1*r1-b*b)/v;ps.push(a);rs.push(b);ts.push(t);break}
    a+=Math.acos(b/r1)-Math.acos(b/r2);t+=(Math.sqrt(r1*r1-b*b)-Math.sqrt(r2*r2-b*b))/v;ps.push(a);rs.push(r2);ts.push(t)
  }
  const n=ps.length;for(let i=n-2;i>=0;i--){ps.push(2*a-ps[i]);rs.push(rs[i]);ts.push(2*t-ts[i])}
  return {p,cls,ang:ps,r:rs,t:ts,dist:2*a*180/Math.PI,time:2*t};
}
// extra rays where the core bends or blocks them, so the shadow edges come out sharp
const fan=(wave,pm,n,extra)=>[...Array.from({length:n},(_,i)=>pm*Math.sin((i+.5)/n*Math.PI/2)),...extra.flatMap(([a,b,m])=>Array.from({length:m},(_,i)=>a+(b-a)*i/(m-1)))].sort((a,b)=>a-b).map(p=>trace(p,wave));
export const fanP=fan('P',786,360,[[253.75,262,40],[225,253.6,30],[108,121,24]]),fanS=fan('S',1416,280,[[479.4,492,30]]);
// first arrival of each wave type at a distance, in seconds
export function arrivals(deg){
  const best={};
  for(const rays of [fanP,fanS])for(let i=1;i<rays.length;i++){const a=rays[i-1],b=rays[i];if(a.cls!==b.cls||a.cls==='stop')continue;
    if((a.dist-deg)*(b.dist-deg)<=0&&Math.abs(a.dist-b.dist)<12&&a.dist!==b.dist){const k=(deg-a.dist)/(b.dist-a.dist),t=a.time+(b.time-a.time)*k;if(!(best[a.cls]<t))best[a.cls]=t}}
  best.Surface=deg*Math.PI/180*R/3.8;
  return best;
}
const max=(rays,c)=>Math.max(...rays.filter(r=>r.cls===c).map(r=>r.dist)),min=(rays,c)=>Math.min(...rays.filter(r=>r.cls===c).map(r=>r.dist));
export const shadow={p0:max(fanP,'P'),p1:min(fanP,'PKP'),s0:max(fanS,'S')};
