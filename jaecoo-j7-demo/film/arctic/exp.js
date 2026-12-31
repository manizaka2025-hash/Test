const {chromium}=require('playwright'),fs=require('fs'),D='/tmp/claude-0/s/336577718465/scratchpad/arc/car/';fs.mkdirSync(D,{recursive:true});(async()=>{
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:200,height:300}});await p.route('**/fonts.googleapis.com/**',r=>r.abort());
p.on('pageerror',e=>console.log(e.stack));await p.goto('file:///home/user/Test/jaecoo-j7-demo/film/film.html?v=3');await p.waitForFunction('window.ready');
const n=await p.evaluate(()=>{setAt(0);const A=demo.api,root=A.parts.pano.root.parent;root.position.y=0;A.S.updateMatrixWorld(true);window.out=[];const mats={};
 const b64=f=>{const u=new Uint8Array(f.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};
 root.traverse(o=>{if(!o.isMesh)return;let v=true;for(let q=o;q&&q!==root;q=q.parent)if(!q.visible)v=false;if(!v)return;
  const w=o.position,isW=o.rotation&&Object.keys(A.parts.wheels).length&&o.parent===A.parts.wheels.root&&Math.abs(w.y-window.WHEEL.y)<.01&&Math.abs(w.x)>1;
  let g=o.geometry;if(g.index)g=g.toNonIndexed();const m=o.material,pa=g.attributes.position,na=g.attributes.normal,P=new Float32Array(pa.count*3),N=new Float32Array(pa.count*3),nm=new THREE.Matrix3().getNormalMatrix(o.matrixWorld),q=new THREE.Vector3();
  for(let i=0;i<pa.count;i++){q.fromBufferAttribute(pa,i).applyMatrix4(o.matrixWorld);P.set([q.x,q.y,q.z],i*3);if(na){q.fromBufferAttribute(na,i).applyMatrix3(nm).normalize();N.set([q.x,q.y,q.z],i*3)}}
  const nmE=m.name||('t'+m.id);if(!mats[nmE]){mats[nmE]={color:m.color?m.color.toArray():[1,1,1],rough:m.roughness??.5,metal:m.metalness??0,cc:m.clearcoat||0,op:m.transparent?m.opacity:1,em:m.emissive?m.emissive.toArray():[0,0,0],ei:m.emissiveIntensity||0,flat:!!m.flatShading,type:m.type,basic:!!m.isMeshBasicMaterial};if(m.map&&m.map.image){try{const c=m.map.image;mats[nmE].map=c.toDataURL('image/png')}catch(e){}}}
  let part='';for(const k in A.parts){let q=o;while(q){if(q===A.parts[k].root){part=k;break}q=q.parent}if(part)break}
  out.push({mat:nmE,part,w:isW?(w.x>0?'f':'r'):'',n:pa.count,P:b64(P),N:b64(N),U:m.map&&g.attributes.uv?b64(new Float32Array(g.attributes.uv.array)):null})});
 window.mats=mats;return out.length});console.log(n,'meshes');
fs.writeFileSync(D+'mats.json',JSON.stringify(await p.evaluate(()=>mats)));const all=[];for(let i=0;i<n;i++)all.push(await p.evaluate(i=>out[i],i));fs.writeFileSync(D+'mesh.json',JSON.stringify(all));
let t=0;const c={};for(const a of all){t+=a.n/3;c[a.w]=(c[a.w]||0)+a.n/3}console.log('tris',t,c,[...new Set(all.map(a=>a.part))].join(' '));await b.close()})()
