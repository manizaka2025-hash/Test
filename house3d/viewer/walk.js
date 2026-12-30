// Walk logic shared by the page and the route planner. Units are plan feet: x along the front, y front to back, z up.
export const RAD=.5, STEP=1.15, HEAD=5.9, EYE=5.35;
export const ROOMS=[ // name, floor, x, y, look-at x, look-at y, pitch  (in tour order)
 ['Street',0,26,-27,17,4,.13],['Car porch',0,9.6,1.8,5.6,12],['T.V lounge',0,18.6,12,18.7,1],['Drawing room',0,10.3,14.6,3,22],['Bath, drawing side',0,2.3,25.6,4.6,28.8,-.3],
 ['Bed room 1',0,20,19.6,17,28],['Dress',0,26.3,27.4,28.4,25.4],['Bath, bed room 1',0,30.6,27.8,34.8,25.6,-.3],['Bed room 2',0,28.4,13.4,32.5,23],['Bath, bed room 2',0,34.4,9.4,34.9,4,-.3],['Kitchen',0,26.4,8.8,30,2.6,-.2],
 ['Terrace',1,9.6,8.6,6,1],['Front balcony',1,8.4,-.9,30,-1.2],['T.V lounge, first floor',1,21,11.6,15,8],['Prayer room',1,25.6,8.6,31.8,8.6,-.4],['Kitchen 1',1,19.6,5.2,14.6,1.6,-.25],['Kitchen 2',1,22.6,5.2,29,1.6,-.25],
 ['Drawing room, first floor',1,10.3,14.6,3,22],['Bath, first floor drawing side',1,2.3,25.6,4.6,28.8,-.3],['Bed room 3',1,20,19.6,17,28],['Dress, first floor',1,26.3,27.4,28.4,25.4],['Bath, bed room 3',1,30.6,27.8,34.8,25.6,-.3],['Bed room 4',1,28.4,13.4,32.5,23],['Bath, bed room 4',1,34.4,9.4,34.9,4,-.3],
 ['Mumty',2,9.4,7.6,6,1],['Roof',2,24,16,8,8]];
export const FLOORZ=[0,11.5,23];
export function world(C){
  const solid=(x,y,z)=>C.shells.some(ops=>{let s=0;for(const o of ops)if(x>=o[1]&&x<o[2]&&y>=o[3]&&y<o[4]&&z>=o[5]&&z<o[6])s=o[0];return s});
  const inside=(P,x,y)=>{for(let i=0;i<P.length;i++){const a=P[i],b=P[(i+1)%P.length];if((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])<-1e-6)return false}return true};
  for(const t of C.treads){let s=0;const P=t[0];P.forEach((a,i)=>{const b=P[(i+1)%P.length];s+=a[0]*b[1]-b[0]*a[1]});if(s<0)P.reverse()}
  const levels=[-1.5,-1,-.5,0,11.5,23];
  /** highest surface under the feet that is no more than one step up */
  function ground(x,y,z){let g=-1.5;const top=z+STEP;
    for(const l of levels)if(l<=top&&l>g&&solid(x,y,l-.05)&&!solid(x,y,l+.05))g=l;
    for(const b of C.boxes)if(b[5]<=top&&b[5]>g&&x>=b[0]&&x<=b[1]&&y>=b[2]&&y<=b[3])g=b[5];
    for(const t of C.treads)if(t[2]<=top&&t[2]>g&&inside(t[0],x,y))g=t[2];
    if(y<0&&y>-4.2&&x>.2&&x<12.6){const r=-1.5+(y+4.2)/4.2;if(r<=top&&r>g)g=r}
    return g}
  const ring=[[0,0]];for(let i=0;i<12;i++)ring.push([Math.cos(i*Math.PI/6)*RAD,Math.sin(i*Math.PI/6)*RAD]);
  /** can a person stand here with feet at z? */
  function free(x,y,z){const lo=z+STEP,hi=z+HEAD;
    for(const b of C.boxes)if(b[5]>lo&&b[4]<hi){const dx=Math.max(b[0]-x,0,x-b[1]),dy=Math.max(b[2]-y,0,y-b[3]);if(dx*dx+dy*dy<RAD*RAD)return false}
    for(const t of C.treads)if(t[2]>lo&&t[1]<hi&&inside(t[0],x,y))return false;
    for(const [a,b] of ring)for(const h of [lo+.02,z+2.2,z+3.7,hi])if(solid(x+a,y+b,h))return false;
    return true}
  /** try to move; returns the new feet height, or null if blocked by a wall, furniture or a drop */
  function step(x,y,z){const g=ground(x,y,z);if(z-g>1.6||x<-45||x>75||y<-40||y>60||!free(x,y,g))return null;return g}
  return {solid,ground,free,step}}
