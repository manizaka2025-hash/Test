// Renders the client's own head model (GLB, never committed) on a transparent canvas and projects anchor points so face.js can pin cartoon features to it.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const S=900,C=new THREE.Vector3(0,.456,.0),VIEW=.98,D=2.9;let rim=[],R,sc,cam,piv,mesh,ph,cut=new THREE.Plane,cut0;const A={};
const px=(u,v)=>[(u-450)/945,.398-(v-450)/945];                                   // from the front-view measuring render to model space
window.HEAD3D={S,hp:0,
 async init(b64){const bin=Uint8Array.from(atob(b64),c=>c.charCodeAt(0));R=new THREE.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});R.setSize(S,S,false);R.setClearColor(0,0);R.toneMapping=THREE.NoToneMapping;R.localClippingEnabled=true;
  sc=new THREE.Scene;const pm=new THREE.PMREMGenerator(R);sc.environment=pm.fromScene(new RoomEnvironment,.04).texture;sc.environmentIntensity=.5;
  const L=(c,i,x,y,z)=>{const l=new THREE.DirectionalLight(c,i);l.position.set(x,y,z);sc.add(l)};L('#fff1e0',2.2,-1.4,1.2,2.4);L('#ffd9b8',.55,2.4,.4,.2);L('#9fdcff',.5,-2.4,.6,-1.2);
  for(const[x,y]of[[-1.6,.9],[1.6,.9]]){const l=new THREE.DirectionalLight('#FFC46B',0);l.position.set(x,y,-1.5);sc.add(l);rim.push(l)}
  cam=new THREE.PerspectiveCamera(2*Math.atan(VIEW/2/D)*180/Math.PI,1,.1,20);cam.position.set(0,0,D);this.hp=.66*S/VIEW;                    // hp = head height in canvas px
  const gl=await new GLTFLoader().parseAsync(bin.buffer,'');piv=new THREE.Group;const inner=new THREE.Group;inner.position.copy(C).negate();piv.add(inner);sc.add(piv);
  gl.scene.traverse(o=>{if(o.isMesh)mesh=o});const m=mesh.material;m.metalness=0;m.metalnessMap=null;m.roughness=.95;m.clippingPlanes=[cut];m.onBeforeCompile=h=>{h.fragmentShader=h.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\n{float l=dot(diffuseColor.rgb,vec3(.3,.59,.11)),k=1.-smoothstep(.14,.36,l);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(l*.42),k*.88);}')};   // the GLB's hair is browner than in the supplied clip: match the clip
  inner.add(gl.scene);
  const back=new THREE.Mesh(mesh.geometry,new THREE.MeshBasicMaterial({color:'#3a1d12',side:THREE.BackSide,clippingPlanes:[cut]}));inner.add(back);
  cut0=new THREE.Plane().setFromCoplanarPoints(new THREE.Vector3(-.2,.128,.2),new THREE.Vector3(.2,.128,.2),new THREE.Vector3(0,.275,-.15));if(cut0.normal.y<0)cut0.negate();cut0.translate(C.clone().negate());   // shave the bust off along the jaw
  const rc=new THREE.Raycaster;mesh.updateWorldMatrix(true,false);const hit=(u,v)=>{const[x,y]=px(u,v);rc.set(new THREE.Vector3(x,y-C.y,2),new THREE.Vector3(0,0,-1));const h=rc.intersectObject(mesh)[0];return h?h.point:new THREE.Vector3(x,y-C.y,.2)};
  piv.updateMatrixWorld(true);A.l=[hit(384,411),new THREE.Vector3(-.3,0,1).normalize()];A.r=[hit(520,417),new THREE.Vector3(.3,0,1).normalize()];A.m=[hit(446,574),new THREE.Vector3(0,-.1,1).normalize()];
  ph=new THREE.Group;const sm=(c,r=.35)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:.1}),band=new THREE.Mesh(new THREE.TorusGeometry(.205,.017,16,60,Math.PI),sm('#35D6C0'));band.scale.set(1,2.02,1.7);ph.add(band);
  for(const u of[-1,1]){const cup=(r,w,c,x)=>{const k=new THREE.Mesh(new THREE.CylinderGeometry(r,r,w,40),sm(c));k.rotation.z=Math.PI/2;k.position.x=u*x;ph.add(k)};cup(.088,.045,'#1a1216',.182);cup(.078,.04,'#FFB21A',.215);cup(.04,.02,'#1a1216',.238)}
  ph.position.set(.0,.40,-.03);inner.add(ph)},
 render(yaw,pitch,phones){ph.visible=!!phones;piv.rotation.set(pitch,yaw,0,'YXZ');piv.updateMatrixWorld(true);cut.copy(cut0).applyMatrix4(piv.matrixWorld);R.render(sc,cam);return R.domElement},
 rim(v){rim.forEach(l=>l.intensity=v)},
 at(k){const[p,n]=A[k],w=p.clone().applyMatrix4(piv.matrixWorld),q=n.clone().applyQuaternion(piv.quaternion),f=q.dot(cam.position.clone().sub(w).normalize());w.project(cam);return{x:w.x*S/2,y:-w.y*S/2,f}}};
