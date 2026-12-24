import * as THREE from 'three';
import {createShell,lerp,clamp,smooth} from './shell.js';
// 1 unit = 1 nanometre. B-DNA: 10.5 base pairs a turn, 0.34 nm rise, about 2 nm across.
const PI=Math.PI,TAU=2*PI,TW=TAU/10.5,RISE=.34,V3=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),$=i=>document.getElementById(i);
const HBB='ATGGTGCATCTGACTCCTGAGGAGAAGTCTGCCGTTACTGCCCTGTGGGGCAAGGTGAAC',N=60; // start of the human beta-globin gene
const COL={A:'#4fd08a',T:'#ff6a5c',G:'#ffc642',C:'#46a4ff',U:'#c58bff'},PAIR={A:'T',T:'A',G:'C',C:'G'},NAME={A:'adenine',T:'thymine',G:'guanine',C:'cytosine'};
const CODE='FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG';
const AA={A:'Ala',R:'Arg',N:'Asn',D:'Asp',C:'Cys',Q:'Gln',E:'Glu',G:'Gly',H:'His',I:'Ile',L:'Leu',K:'Lys',M:'Met',F:'Phe',P:'Pro',S:'Ser',T:'Thr',W:'Trp',Y:'Tyr',V:'Val','*':'Stop'};
const KIND=a=>'DE'.includes(a)?'#ff6f61':'KRH'.includes(a)?'#5b9dff':'STNQYC'.includes(a)?'#58d39a':'#f3cf7a';
const translate=c=>{const i=[...c].map(b=>'TCAG'.indexOf(b));return CODE[i[0]*16+i[1]*4+i[2]]};
let seq=HBB,prog={copy:20,rna:26,protein:4.2,mutate:5.2},chain=[];
const codon=(s,i)=>s.slice(i*3,i*3+3);
function readGene(){chain=[];if(codon(seq,0)==='ATG')for(let i=0;i<N/3;i++){const a=translate(codon(seq,i));if(a==='*')break;chain.push(a)}}
readGene();
function change(){ // describe the difference from the normal gene
  const d=[];for(let i=0;i<N/3;i++)if(codon(seq,i)!==codon(HBB,i))d.push([i,translate(codon(HBB,i)),translate(codon(seq,i))]);
  if(!d.length)return['Normal gene','No change'];
  if(codon(seq,0)!=='ATG')return['Start lost','No protein begins'];
  const stop=d.find(x=>x[2]==='*');if(stop)return['Nonsense',`Stops after ${stop[0]}`];
  const mis=d.filter(x=>x[1]!==x[2]);if(!mis.length)return['Silent','Same protein'];
  return['Missense',mis.map(x=>`${AA[x[1]]} to ${AA[x[2]]}`).slice(0,2).join(', ')];
}
const wide=(rx,ry,d=[0,.18,1],t=[0,0,0])=>p=>({t:p?[t[1],-t[0],0]:t,d:p?[d[1]*.6,.1,1]:d,rx:p?ry:rx,ry:p?rx:ry});

const chapters=[
{id:'helix',simp:"Bases are plain ring shapes, not single atoms, and their colours are only a code.",
 task:{ask:"If you untwist the helix completely, what changes?",opts:["The order of the bases", "The pairs come apart", "Only the shape"],ans:2,test:"Slide the twist down to zero.",run:{twist:0},hold:false,why:"The pairs and their order stay the same, so the information does too. Cells have enzymes that manage this twisting."},
 name:'Double helix',set:{twist:1},live:['twist'],shot:wide(5.4,1.7),
 school:'DNA is a twisted ladder. The two rails are made of sugar and phosphate, and the rungs are pairs of bases. Slide to untwist it. The order of the bases stores the instructions for building you.',
 college:'Shown is B-DNA, the usual form in cells: right-handed, antiparallel strands, about 10.5 base pairs and 3.6 nm per turn. Stacking between neighbouring bases contributes more to stability than the hydrogen bonds do.',
 eq:'0.34 nm rise and 34.3° twist per base pair',
 read:()=>[['Base pairs a turn',S.V.twist>.02?(10.5/S.V.twist).toFixed(1):'none'],['Width','2 nm'],['DNA in one cell','about 2 m']],
 q:{ask:'What makes up the rails of the DNA ladder?',opts:['Pairs of bases','Sugar and phosphate','Amino acids'],ans:1,why:'Sugar and phosphate alternate along each strand. The bases point inwards and form the rungs.'}},
{id:'pairs',simp:"Rungs are spread out and nearly untwisted. Real pairs stack tightly, 0.34 nm apart.",
 task:{ask:"Which pair is harder to pull apart?",opts:["A and T", "G and C", "Both the same"],ans:1,test:"Count the white dotted bonds in the two labelled pairs.",run:null,hold:false,why:"G and C have three hydrogen bonds to A and T's two. GC-rich DNA also stacks more strongly."},
 name:'Base pairs',set:{twist:.16},shot:wide(1.9,1.35,[.95,.42,1]),
 school:'Bases always pair the same way: A with T, and G with C. So if you know one strand, you can work out the other. A and T are held by two weak hydrogen bonds, G and C by three. The rungs are spread apart here so you can count them.',
 college:'A purine (A, G) always meets a pyrimidine (T, C), which keeps the width constant. GC pairs melt at higher temperatures than AT pairs. The offset sugars leave a wide major groove, where many proteins read the sequence.',
 eq:'[A] = [T] and [G] = [C], Chargaff\'s rule',
 q:{ask:'One strand reads A G T. What is opposite?',opts:['T C A','A G T','U C A'],ans:0,why:'A pairs with T, G with C, and T with A. U is only found in RNA.'}},
{id:'copy',simp:"Fragments are cut short to 12 bases, and only two kinds of enzyme are shown out of many.",
 task:{ask:"As the fork opens, are both new strands built the same way?",opts:["Yes, both in one go", "No, one is built in pieces", "No, only one is copied"],ans:1,test:"Move the progress slider along and compare the two pink strands.",run:{pos:.75},hold:true,why:"New DNA only grows in one direction, 5′ to 3′. One strand can follow the fork, and the other has to be made backwards in pieces."},
 name:'Copying',live:['pos'],shot:wide(6.2,3.3,[0,.12,1]),
 school:'Before a cell divides it copies its DNA. Helicase unzips the helix, and each old strand is a template for a new one (pink). You end up with two identical helices, each half old and half new.',
 college:'Polymerase only builds 5′ to 3′. The leading strand grows with the fork and is continuous. The lagging strand grows away from it, in Okazaki fragments that ligase joins. Real fragments are 100 to 2,000 bases, shortened here to 12.',
 eq:'Semi-conservative, Meselson and Stahl 1958',
 read:()=>[['Base pairs opened',String(Math.floor(prog.copy))],['Leading strand',Math.max(0,Math.floor(prog.copy-2.5))+' bases'],['Lagging fragments',String(Math.max(0,Math.floor((prog.copy-2.5)/12)))]],
 q:{ask:'After copying, what does each new helix contain?',opts:['Two new strands','Two old strands','One old and one new strand'],ans:2,why:'This is called semi-conservative replication. Each old strand is kept and paired with a new partner.'}},
{id:'transcribe',simp:"Real RNA folds up on itself, and in human cells it is trimmed before use.",
 task:{ask:"The coding strand reads G A G. What will the RNA read?",opts:["C U C", "G A G", "G T G"],ans:1,test:"Move to about 35% and compare the violet strand with the coding strand.",run:{pos:.35},hold:true,why:"RNA is built on the opposite, template strand, which reads C T C. So it copies the coding strand, with U for T."},
 name:'Making RNA',live:['pos'],shot:wide(6.2,3.4,[0,.12,1],[-.6,-.7,0]),
 school:'To use a gene, the cell makes a working copy called messenger RNA. RNA polymerase opens a small bubble and builds the RNA (violet) to match one strand. RNA uses U in place of T.',
 college:'RNA polymerase reads the template strand 3′ to 5′ and builds RNA 5′ to 3′. The result matches the coding strand with U for T. The bubble is around 12 to 14 bases, with a hybrid of about 9 pairs.',
 eq:'Coding strand 5′ ATG 3′ gives mRNA 5′ AUG 3′',
 read:()=>[['RNA made',Math.floor(prog.rna)+' bases'],['Latest base',rna(clamp(Math.floor(prog.rna)-1,0,N-1))],['Pairs with',PAIR[seq[clamp(Math.floor(prog.rna)-1,0,N-1)]]+' in DNA']],
 q:{ask:'The template strand reads T A C. What is the mRNA?',opts:['A T G','A U G','U A C'],ans:1,why:'A pairs with T, U pairs with A, and G pairs with C. A U G is the start codon.'}},
{id:'protein',simp:"The ribosome is drawn as a smooth outline. The real one is an intricate machine of RNA and protein.",
 task:{ask:"This piece of gene has 60 bases. How many amino acids will it make?",opts:["20", "60", "180"],ans:0,test:"Slide to the end and read the chain length.",run:{pos:1},hold:true,why:"Three bases make one codon, and each codon adds one amino acid: 60 ÷ 3 = 20."},
 name:'Making protein',live:['pos'],shot:{t:[-.3,3.1,0],d:[0,.06,1],rx:6.6,ry:6.2},
 school:'A ribosome reads the RNA three letters at a time. Each three-letter codon calls for one amino acid, carried in by a transfer RNA. The amino acids link into a chain that folds up into a protein.',
 college:'Aminoacyl-tRNA enters at the A site, the ribosome\'s RNA catalyses the peptide bond, and the chain moves to the A-site tRNA before everything shifts one codon. The code is degenerate: 61 codons specify 20 amino acids and 3 mean stop.',
 eq:'4<sup>3</sup> = 64 codons',
 read:()=>codonRead(),
 q:{ask:'How many RNA bases code for one amino acid?',opts:['One','Two','Three'],ans:2,why:'Two bases would give only 16 combinations, too few for 20 amino acids. Three give 64.'}},
{id:'mutate',simp:"Only the first 20 of 147 amino acids are shown. Real mutations can also change how much protein is made.",
 task:{ask:"Change the first Glu from G A G to G A A. What happens to the protein?",opts:["One amino acid changes", "Nothing changes", "It stops early"],ans:1,test:"Tap the last letter of the first Glu until it reads A.",run:()=>setGene(HBB.slice(0,20)+'A'+HBB.slice(21)),hold:false,why:"GAG and GAA both mean Glu, so this is a silent mutation. Many third-letter changes are."},
 name:'Mutations',live:['sickle','normal'],shot:{t:[-.3,3.1,0],d:[0,.06,1],rx:6.6,ry:6.2},
 school:'Tap any letter in the gene below to change it, then watch the protein. This is the start of a haemoglobin gene. One swapped letter turns Glu into Val, and two copies of it cause sickle cell disease.',
 college:'Sickle cell is GAG to GTG, written E6V in the mature protein, since the first Met is removed. The new hydrophobic patch makes deoxygenated haemoglobin polymerise. Try a third-position change to see why many mutations are silent.',
 eq:'GAG (Glu) → GTG (Val)',
 read:()=>{const c=change();return[['Type of change',c[0]],['Effect on protein',c[1]],['Amino acids made',chain.length+' of 20']]},
 q:{ask:'A mutation changes a codon but not the amino acid. What is it called?',opts:['Silent','Missense','Nonsense'],ans:0,why:'Several codons can mean the same amino acid, so some changes have no effect on the protein.'}},
{id:'pack',simp:"A neat zigzag. In living cells the packing is irregular, and histones have loose tails not drawn here.",
 task:{ask:"A cell needs to read a gene. How should the DNA there be packed?",opts:["Tighter", "Looser", "It makes no difference"],ans:1,test:"Slide Loosen up and see how much DNA becomes exposed.",run:{loose:1},hold:false,why:"Loosely packed DNA leaves room for RNA polymerase to reach the gene. Tightly packed genes are usually switched off."},
 name:'Packing',live:['loose'],shot:p=>p?{t:[0,0,0],d:[.35,.15,1],rx:2.4,ry:5.4}:{t:[0,0,0],d:[.12,.35,1],rx:4.5,ry:2},
 school:'Each of your cells holds about 2 metres of DNA in a nucleus a hundredth of a millimetre wide. To fit, DNA winds round balls of protein called histones, like thread on spools.',
 college:'A nucleosome is 147 base pairs in about 1.65 left-handed turns round a histone octamer: two each of H2A, H2B, H3 and H4. Acetylating histone tails loosens the packing and lets genes be read.',
 eq:'46 chromosomes, 6.4 × 10<sup>9</sup> base pairs',
 read:()=>[['DNA per spool','147 pairs'],['Spool width','11 nm'],['Shown here',SPOOLS+' spools']],
 q:{ask:'What does DNA wrap around in the nucleus?',opts:['Ribosomes','Histones','Lipids'],ans:1,why:'Histones are positively charged, so they hold on to negatively charged DNA.'}}
];
const SPOOLS=8,LEN={copy:N+14,rna:N,protein:0,mutate:0},key=()=>({copy:'copy',transcribe:'rna',protein:'protein',mutate:'mutate'})[S.ch.id];
const top=k=>k==='protein'||k==='mutate'?Math.max(0,chain.length-1)+.35:LEN[k];
const rna=i=>seq[i]==='T'?'U':seq[i],geneOn=()=>['transcribe','protein','mutate'].includes(S.ch?.id);

const S=createShell({title:'DNA at work',aria:'3D model of DNA. Drag to orbit, scroll or pinch to zoom.',bg:'#0d0614',env:.55,bloom:.22,threshold:.95,min:1.2,max:70,
 extra:()=>geneOn()?$('gene').offsetHeight+4:0,
 sources:'Helix dimensions are those of B-DNA in solution. Bases are drawn as their ring shapes, not atom by atom. The gene is the first 60 coding bases of human beta-globin (HBB). Enzymes, transfer RNA and the ribosome are simplified outlines, not to scale with the bases, and many partner proteins are left out. Copying and reading are slowed down: human polymerase copies roughly 50 bases a second.',
 chapters,
 controls:[
  {id:'twist',label:'Twist',min:0,max:1,step:.01,value:1,fmt:v=>Math.round(v*34.3)+'° a step',only:['helix']},
  {id:'pos',label:'Progress',min:0,max:1,step:.001,value:0,fmt:v=>Math.round(v*100)+'%',on:(v,user)=>{if(user)prog[key()]=v*top(key())},only:['copy','transcribe','protein']},
  {id:'loose',label:'Loosen',min:0,max:1,step:.01,value:.15,fmt:v=>Math.round(v*100)+'%',on:()=>packed=-1,only:['pack']},
  {id:'sickle',label:'Sickle cell mutation',type:'button',on:()=>{setGene(HBB.slice(0,19)+'T'+HBB.slice(20));prog.mutate=4.3},only:['mutate']},
  {id:'normal',label:'Restore normal gene',type:'button',on:()=>setGene(HBB),only:['mutate']},
  {id:'pace',label:'Speed',min:.2,max:3,step:.1,value:1,fmt:v=>v.toFixed(1)+'×'},
  {id:'glass',label:'Enzyme visibility',min:0,max:2,step:.1,value:1,fmt:v=>Math.round(v*100)+'%'},
  {id:'turnx',label:'Helix rotation',min:0,max:3,step:.1,value:1,fmt:v=>v.toFixed(1)+'×',only:['helix']}
 ],
 frame,onChapter:c=>{gene();root.position.set(0,0,0);if(c.id==='pairs')$('gene').hidden=true},onReset:()=>setGene(HBB),
 save:()=>({seq,prog}),restore:x=>{if(/^[ACGT]{60}$/.test(x.seq))setGene(x.seq);Object.assign(prog,x.prog)}});
const {scene}=S;
var packed=-1;
// ---- backdrop and light
scene.add(new THREE.Mesh(new THREE.SphereGeometry(180,32,16),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,vertexShader:'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 p;void main(){float k=smoothstep(-.9,.9,p.y+p.x*.5);vec3 c=mix(vec3(.010,.003,.018),vec3(.060,.012,.055),k);gl_FragColor=vec4(c,1.);}'})));
const soft=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'#ffff');q.addColorStop(.35,'#fff8');q.addColorStop(1,'#fff0');g.fillStyle=q;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
const dust=new THREE.Points(new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute(Array.from({length:420},(_,i)=>{const f=k=>((i*k)%1-.5);return[f(.754877)*60,f(.569840)*40,f(.362437)*50-8]}).flat(),3)),new THREE.PointsMaterial({size:.5,map:soft,transparent:true,opacity:.16,color:'#ff8fb8',depthWrite:false,blending:THREE.AdditiveBlending}));scene.add(dust);
const keyL=new THREE.DirectionalLight('#fff0e4',2.4);keyL.position.set(4,7,8);const rim=new THREE.DirectionalLight('#b06bff',3);rim.position.set(-6,-3,-7);const fill=new THREE.DirectionalLight('#ff8f7a',.7);fill.position.set(-8,2,4);scene.add(keyL,rim,fill);
const root=new THREE.Group();scene.add(root);
const mat=(o={})=>new THREE.MeshPhysicalMaterial({roughness:.38,clearcoat:.5,clearcoatRoughness:.35,...o});
// ---- instanced parts
const CAP=340,D=new THREE.Object3D(),M4=new THREE.Matrix4(),C3=new THREE.Color();
const ringShape=pts=>{const s=new THREE.Shape();pts.forEach((p,i)=>s[i?'lineTo':'moveTo'](p[0],p[1]));s.closePath();return new THREE.ExtrudeGeometry(s,{depth:.1,bevelEnabled:true,bevelThickness:.035,bevelSize:.035,bevelSegments:3,steps:1}).translate(0,0,-.05)};
const poly=(cx,cy,r,n,a)=>Array.from({length:n},(_,i)=>[cx+r*Math.cos(a+i*TAU/n),cy+r*Math.sin(a+i*TAU/n)]);
const purine=ringShape([[.0,-.02],[.05,-.12],[.17,-.10],[.27,-.17],[.39,-.11],[.39,.03],[.28,.10],[.17,.05],[.06,.09]]),pyrim=ringShape(poly(.125,0,.125,6,PI)),sugarG=ringShape(poly(0,0,.12,5,.3));
class Bag{constructor(g,m,cap=CAP){this.m=new THREE.InstancedMesh(g,m,cap);this.m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);this.m.setColorAt(0,C3.set('#fff'));this.m.frustumCulled=false;this.n=0;this.cap=cap;root.add(this.m)}
  add(mx,c){if(this.n>=this.cap)return;this.m.setMatrixAt(this.n,mx);this.m.setColorAt(this.n++,C3.set(c))}
  begin(){this.n=0}end(){this.m.count=this.n;this.m.instanceMatrix.needsUpdate=true;this.m.instanceColor.needsUpdate=true}}
const bags={pur:new Bag(purine,mat()),pyr:new Bag(pyrim,mat()),sug:new Bag(sugarG,mat({roughness:.5})),pho:new Bag(new THREE.SphereGeometry(.135,20,14),mat({roughness:.3})),bond:new Bag(new THREE.CylinderGeometry(.022,.022,1,8),mat()),h:new Bag(new THREE.SphereGeometry(.02,8,6),new THREE.MeshBasicMaterial({color:'#fff'}),900),aa:new Bag(new THREE.SphereGeometry(.42,32,20),mat(),64)};
const ex=V3(),ey=V3(),ez=V3(),UP=V3(0,1,0),t1=V3(),t2=V3();
function stick(a,b,c,w=1){t1.subVectors(b,a);const l=t1.length();D.position.copy(a).add(b).multiplyScalar(.5);D.quaternion.setFromUnitVectors(UP,t1.divideScalar(l||1));D.scale.set(w,l,w);D.updateMatrix();bags.bond.add(D.matrix,c)}
// one nucleotide: c1 = sugar end of the base, dir = towards its partner, nrm = stacking axis, ph = phosphate
function nucleotide(base,c1,dir,nrm,ph,back,k=1){
  if(k<.02)return;ex.copy(dir).normalize();ez.copy(nrm).normalize();ey.crossVectors(ez,ex).normalize();ez.crossVectors(ex,ey);
  const o=t2.copy(c1).addScaledVector(ex,.12);M4.makeBasis(ex,ey,ez).scale(D.scale.set(k,k,k)).setPosition(o);(base==='A'||base==='G'?bags.pur:bags.pyr).add(M4,COL[base]);
  const s=c1.clone().addScaledVector(ex,-.13);M4.makeBasis(ex,ey,ez).scale(D.scale.set(k,k,k)).setPosition(s);bags.sug.add(M4,back);
  stick(s,o.clone().addScaledVector(ex,.03),'#e8dfe6',k);
  D.position.copy(ph);D.quaternion.identity();D.scale.setScalar(k);D.updateMatrix();bags.pho.add(D.matrix,'#ff9a4a');
}
function hbonds(ca,cb,n){const d=t1.subVectors(cb,ca).normalize().clone(),q=ey.clone();for(let j=0;j<n;j++){const off=(j-(n-1)/2)*.105;for(let i=0;i<3;i++){D.position.copy(ca).addScaledVector(d,hb.a+(hb.b-hb.a)*(i+.5)/3).addScaledVector(q,off);D.quaternion.identity();D.scale.setScalar(1);D.updateMatrix();bags.h.add(D.matrix,'#fff')}}}
const hb={a:0,b:0};
// ---- smooth tubes that can be rebuilt every frame
class Tube{
  constructor(color,cap,r=.07,sub=3,sides=8){this.r=r;this.sub=sub;this.sides=sides;const g=this.g=new THREE.BufferGeometry(),n=cap*sub+1;
    g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*sides*3),3));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(n*sides*3),3));
    const ix=[];for(let i=0;i<n-1;i++)for(let j=0;j<sides;j++){const a=i*sides+j,b=i*sides+(j+1)%sides;ix.push(a,b,a+sides,b,b+sides,a+sides)}g.setIndex(ix);
    this.mesh=new THREE.Mesh(g,mat({color}));this.mesh.frustumCulled=false;root.add(this.mesh)}
  set(pts,on){ // on(i) = 0..1 thickness at control point i
    const m=pts.length;if(m<2){this.mesh.visible=false;return}this.mesh.visible=true;
    const P=this.g.attributes.position,Q=this.g.attributes.normal,s=this.sub,k=this.sides;let n=0;const p=V3(),q=V3(),t=V3(),u=V3(0,0,1),v=V3(),nx=V3();
    const cr=(a,b,c,d,x)=>.5*((2*b)+(c-a)*x+(2*a-5*b+4*c-d)*x*x+(3*b-a-3*c+d)*x*x*x);
    const at=(i,x,o)=>{const a=pts[Math.max(0,i-1)],b=pts[i],c=pts[Math.min(m-1,i+1)],d=pts[Math.min(m-1,i+2)];return o.set(cr(a.x,b.x,c.x,d.x,x),cr(a.y,b.y,c.y,d.y,x),cr(a.z,b.z,c.z,d.z,x))};
    const last=(m-1)*s;for(let j=0;j<=last;j++){const i=Math.min(m-2,Math.floor(j/s)),x=j/s-i;at(i,x,p);if(x<.99)at(i,x+.02,q),t.subVectors(q,p);else at(i,x-.02,q),t.subVectors(p,q);t.normalize();
      u.addScaledVector(t,-u.dot(t)).normalize();v.crossVectors(t,u);let w=this.r;if(on){const a=on(i),b=on(i+1);w*=a>.5&&b>.5?1:0}
      for(let h=0;h<k;h++){const c=Math.cos(h/k*TAU),d=Math.sin(h/k*TAU);nx.set(u.x*c+v.x*d,u.y*c+v.y*d,u.z*c+v.z*d);P.setXYZ(n,p.x+nx.x*w,p.y+nx.y*w,p.z+nx.z*w);Q.setXYZ(n++,nx.x,nx.y,nx.z)}}
    this.g.setDrawRange(0,last*k*6);P.needsUpdate=Q.needsUpdate=true}
}
const SA='#f3e3d8',SB='#93b4dc',NEW='#ff7fae',RNA='#b98cff';
const tubes={a:new Tube(SA,N*2+4),b:new Tube(SB,N*2+4),na:new Tube(NEW,N*2+4),nb:new Tube(NEW,N*2+4),r:new Tube(RNA,N*2+4)};
// ---- translucent enzymes
const blobs=[];
function blob(color,sx,sy,sz,seed=1){const g=new THREE.SphereGeometry(1,72,48),p=g.attributes.position,v=V3();
  for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const n=Math.sin(v.x*3.1+seed)*Math.sin(v.y*2.7+seed*2)*Math.sin(v.z*3.3+seed*3)*.16+Math.sin(v.x*7+seed*4)*Math.sin(v.y*6.3)*Math.sin(v.z*7.7+seed)*.06;v.multiplyScalar(1+n);p.setXYZ(i,v.x*sx,v.y*sy,v.z*sz)}g.computeVertexNormals();
  return glass(g,color)}
function glass(g,color){const m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{c:{value:new THREE.Color(color)},o:{value:1}},vertexShader:'varying vec3 n,v;void main(){vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',
  fragmentShader:'uniform vec3 c;uniform float o;varying vec3 n,v;void main(){vec3 q=normalize(n);float f=1.-max(dot(q,normalize(v)),0.);float l=.6+.5*max(dot(q,normalize(vec3(.4,.7,.6))),0.);float s=pow(max(dot(reflect(-normalize(vec3(.4,.7,.6)),q),normalize(v)),0.),30.);gl_FragColor=vec4(c*l+s*.35,(.10+.62*pow(f,1.8)+s*.3)*o);}'}));m.visible=false;m.renderOrder=5;root.add(m);blobs.push(m);return m}
const helicase=glass(new THREE.TorusGeometry(1.35,.62,24,64).rotateY(PI/2),'#6fe0c8'),polA=blob('#8fa8ff',1.75,1.6,1.6,1),polB=blob('#8fa8ff',1.75,1.6,1.6,2.4),rnap=blob('#ff9d6a',3.1,2.7,2.3,4),small=blob('#6fb6e8',5.2,2.0,2.6,2),large=blob('#c79be8',5.4,4.1,3.2,3.3);
// ---- positions
const nX=V3(1,0,0),pool=()=>V3();
// sugar, phosphate and inward direction for base pair angle f, side s, centred on c. g = 1 for helix grooves, 0 for a flat ladder
function site(c,f,s,g){const cu=Math.cos(f),su=Math.sin(f),k=s*.5,w=.26*g;const a=V3(c.x,c.y+cu*k-su*w,c.z+su*k+cu*w);
  const h=PI/2-16*PI/180*g,ph=V3(c.x-s*RISE*.5,0,0);const ang=f+PI/2-s*h,tw=-s*TW*.5*g;ph.y=c.y+Math.cos(ang+tw)*.95;ph.z=c.z+Math.sin(ang+tw)*.95;
  return{c1:a,ph,dir:V3(0,-s*cu,-s*su)}}
const X=i=>(i-(N-1)/2)*RISE,XP=i=>X(i)*(S.ch.id==='pairs'?2.3:1);
const backbone=(list,s)=>{const out=[];for(const q of list){const sg=q.c1.clone().addScaledVector(q.dir,-.2);s>0?out.push(q.ph,sg):out.push(sg,q.ph)}return out};
const bondsFor=b=>b==='A'||b==='T'||b==='U'?2:3;
function pairBonds(qa,qb,base){const len=qa.c1.distanceTo(qb.c1);const pur=base==='A'||base==='G';ey.crossVectors(nX,qa.dir).normalize();hb.a=pur?.58:.42;hb.b=len-(pur?.42:.58);if(hb.b-hb.a<.02){const m=(hb.a+hb.b)/2;hb.a=m-.06;hb.b=m+.06}hbonds(qa.c1,qb.c1,bondsFor(base))}

let spin=0;
function drawDuplex(dt){ // whole helix, twist from the slider
  spin+=dt*.25*S.V.turnx*(S.ch.id==='pairs'?0:1);const tw=S.V.twist,A=[],B=[];
  for(let i=0;i<N;i++){const f=(i-29.5)*TW*tw+(S.ch.id==='pairs'?.1:spin),c=V3(XP(i),0,0),a=site(c,f,1,tw),b=site(c,f,-1,tw);A.push(a);B.push(b);
    nucleotide(seq[i],a.c1,a.dir,nX,a.ph,SA);nucleotide(PAIR[seq[i]],b.c1,b.dir,nX,b.ph,SB);pairBonds(a,b,seq[i])}
  tubes.a.set(backbone(A,1));tubes.b.set(backbone(B,-1));tubes.na.set([]);tubes.nb.set([]);tubes.r.set([]);
}
const FR=12;
function drawCopy(f){
  const A=[],B=[],NA=[],NB=[],ga=[],gb=[];root.shift=X(f)-1.6;
  for(let i=0;i<N;i++){const d=f-i,h=1.85*smooth(-1,6,d),ang=(i-f)*TW,x=X(i)-root.shift;
    const a=site(V3(x,h,0),ang,1,1),b=site(V3(x,-h,0),ang,-1,1);A.push(a);B.push(b);
    nucleotide(seq[i],a.c1,a.dir,nX,a.ph,SA);nucleotide(PAIR[seq[i]],b.c1,b.dir,nX,b.ph,SB);
    if(d<0)pairBonds(a,b,seq[i]);
    // leading strand: follows the fork on the lower arm
    const g=smooth(2.5,4.5,d),n=site(V3(x,-h,0),ang,1,1),off=(1-g)*2.2;n.c1.y-=off;n.ph.y-=off;n.c1.z+=off;n.ph.z+=off;NB.push(n);gb.push(g);nucleotide(seq[i],n.c1,n.dir,nX,n.ph,NEW,g);if(g>.97)pairBonds(n,b,seq[i]);
    // lagging strand: each fragment starts near the fork and grows away from it
    const e=(Math.floor(i/FR)+1)*FR,k=smooth(0,2,f-(e+2.5+(e-1-i))),m=site(V3(x,h,0),ang,-1,1),of=(1-k)*2.2;m.c1.y+=of;m.ph.y+=of;m.c1.z+=of;m.ph.z+=of;NA.push(m);ga.push(k);nucleotide(PAIR[seq[i]],m.c1,m.dir,nX,m.ph,NEW,k);if(k>.97)pairBonds(a,m,seq[i]);
  }
  tubes.a.set(backbone(A,1));tubes.b.set(backbone(B,-1));tubes.nb.set(backbone(NB,1),j=>gb[Math.min(N-1,j>>1)]>.9?1:0);
  tubes.na.set(backbone(NA,-1),j=>{const i=Math.min(N-1,j>>1),e=(Math.floor(i/FR)+1)*FR;if(ga[i]<.9)return 0;return i===e-1&&j%2===1&&f<e+FR+8?0:1});tubes.r.set([]);
  helicase.visible=f<N+1;helicase.position.set(X(f)-root.shift+.1,0,0);helicase.rotation.x=S.time*1.5;
  polB.visible=f>3&&f<N+4;polB.position.set(X(f-3.8)-root.shift,-1.75,0);
  const kf=Math.floor((f-2.5)/FR),e=kf*FR,gp=clamp(f-(e+2.5),0,FR);polA.visible=kf>0&&e<=N;polA.position.set(X(e-1-gp)-root.shift,1.85,0);
  marks.lead=NB[clamp(Math.floor(f-5),0,N-1)].ph;marks.lag=NA[clamp(e-3,0,N-1)].ph;marks.fork=helicase.position;marks.a0=A[N-1].ph;marks.join=V3(X(Math.max(0,e-FR))-root.shift,2.9,0);
}
const marks={};
function drawRNA(c){
  const A=[],B=[],R=[];root.shift=X(c)-1.2;let r0=null;
  for(let i=0;i<N;i++){const d=i-c,o=smooth(-13,-8.5,d)*(1-smooth(0,2.5,d)),ang=d*TW,x=X(i)-root.shift,h=1.05*o;
    const a=site(V3(x,h*1.05,0),ang,1,1),b=site(V3(x,-h*.75,0),ang,-1,1);A.push(a);B.push(b);nucleotide(seq[i],a.c1,a.dir,nX,a.ph,SA);nucleotide(PAIR[seq[i]],b.c1,b.dir,nX,b.ph,SB);if(o<.1)pairBonds(a,b,seq[i])}
  const hyb=d=>site(V3(X(c+d)-root.shift,-1.05*.75*smooth(-13,-8.5,d)*(1-smooth(0,2.5,d)),0),d*TW,1,1);
  const e0=hyb(-8.5);
  for(let i=0;i<N;i++){const d=i-c;if(d>-.0)break;let q,k=smooth(0,-1,d);
    if(d>=-8.5){q=hyb(d);const of=(1-k)*2;q.c1.y-=of;q.ph.y-=of;if(k>.97)pairBonds(q,B[i],seq[i])}
    else{const s=(-8.5-d)*.44,p=V3(e0.c1.x-s*.80,e0.c1.y-1.9*(1-Math.exp(-s*.55))-s*.10+.28*Math.sin(s*1.3)*smooth(0,2,s),e0.c1.z+.9*(1-Math.exp(-s))+.35*Math.sin(s*.9));const m=smooth(0,1.6,s),dir=V3(0,1,0).lerp(e0.dir,1-m).normalize();
      q={c1:p,dir,ph:p.clone().addScaledVector(dir,-.38).add(V3(-.18,0,0)).lerp(e0.ph.clone().add(p).sub(e0.c1),1-m)}}
    R.push(q);nucleotide(rna(i),q.c1,q.dir,nX,q.ph,RNA,k)}
  tubes.a.set(backbone(A,1));tubes.b.set(backbone(B,-1));tubes.na.set([]);tubes.nb.set([]);tubes.r.set(backbone(R,1));
  rnap.visible=true;rnap.position.set(X(c-4)-root.shift,-.1,0);marks.rna=R.length>16?R[R.length-16].ph:null;marks.cod=A[clamp(Math.round(c-5),0,N-1)].ph;marks.tem=B[clamp(Math.round(c+9),0,N-1)].ph;marks.r5=R.length>10?R[0].ph:null;
}
// ---- translation
const CW=1.65,NTW=CW/3,trna=Array.from({length:3},()=>{const t=new Tube('#7fd8c8',24,.25,4,10);return t});
const AB=[V3(0,.95,0),V3(-.55,1.25,.1),V3(-.62,2.0,.25),V3(-.2,2.7,.1),V3(.15,3.4,-.2),V3(.05,4.1,0),V3(.5,4.6,.25),V3(1.05,4.75,0),V3(.95,5.2,-.25),V3(.35,5.15,-.1),V3(-.15,5.0,.1),V3(-.1,5.6,0)],AC=[V3(-.55,.95,0),V3(-.18,1.02,0),V3(.18,1.02,0),V3(.55,.95,0),V3(.62,1.7,.15),V3(.35,2.5,.25),V3(.1,3.2,.25),V3(-.3,3.9,.25),V3(-.45,4.5,.05),V3(.2,4.9,.3),V3(.9,5.0,.2),V3(.55,5.35,-.1),V3(-.05,5.45,0),V3(-.15,5.95,0)];
const curl=n=>{const s=n*.86;return V3(-s*.62-.2*Math.sin(s),Math.min(1.7,s*.8)+.62*Math.sin(s*1.15+.3)-s*.02,.75*Math.sin(s*1.9))};
const aaL=[];
function drawProtein(q){
  const len=chain.length,k=Math.min(Math.floor(q),Math.max(0,len-1)),u=len?q-Math.floor(q):0,more=k+1<len,tr=more?smooth(.42,.58,u):0,sh=more?smooth(.62,.98,u):0,R=[];
  root.shift=0;for(let j=0;j<N;j++){const x=(j-3*k-1)*NTW-sh*CW;if(Math.abs(x)>13)continue;const c=V3(x,.06*Math.sin(j*1.7),0),dir=V3(0,1,0),p=V3(x-.24,-.36,.16*Math.sin(j*2));R.push({c1:c,dir,ph:p});nucleotide(rna(j),c,dir,nX,p,RNA)}
  tubes.r.set(backbone(R,1));for(const n of 'a b na nb'.split(' '))tubes[n].set([]);
  const head=V3(-.15+tr*CW-sh*CW,6.3,0);
  for(let n=0;n<3;n++){const m=k-1+n,t=trna[n],live=len&&m>=0&&m<len&&(n<2||more);if(!live){t.mesh.visible=false;continue}
    let x=(m-k)*CW-sh*CW,y=0,z=0,s=1;if(n===0){const o=smooth(0,.35,u);x-=o*4;y+=o*3.5;s=1-smooth(.2,.36,u);if(s<.05){t.mesh.visible=false;continue}}if(n===2){const o=1-smooth(.02,.38,u);x+=o*5;y+=o*3;z=o*2;s=smooth(0,.12,u);if(s<.05){t.mesh.visible=false;continue}}
    const off=V3(x,y,z);t.r=.25*s;t.set(AC.map(p=>p.clone().add(off)));t.mesh.visible=true;
    for(let j=0;j<3;j++){const b=PAIR[seq[m*3+j]],c=V3(x+(j-1)*NTW,y+1.02,z);nucleotide(b==='T'?'U':b,c,V3(0,-1,0),nX,c.clone().add(V3(0,.3,0)),'#7fd8c8',s);
      if(n===1||n===2&&u>.4){const nb=bondsFor(seq[m*3+j]);ey.set(1,0,0);hb.a=.45;hb.b=.57;const p=seq[m*3+j];if(p==='A'||p==='G'){hb.a=.55;hb.b=.65}else{hb.a=.40;hb.b=.5}hbonds(V3(c.x,.03,0),V3(c.x,1.02,0),nb)}}
    if(n===2&&tr<.01){D.position.set(x-.15,y+6.3,z);D.quaternion.identity();D.scale.setScalar(s);D.updateMatrix();bags.aa.add(D.matrix,KIND(chain[m]))}
  }
  const pts=[];marks.aa=[];for(let m=0;m<=(tr>0&&more?k+1:k)&&m<len;m++){const p=curl(Math.max(0,k+tr-m)).add(head);if(m===k+1)p.copy(V3(CW-sh*CW-.15,6.3,0));pts.push(p);D.position.copy(p);D.quaternion.identity();D.scale.setScalar(1);D.updateMatrix();bags.aa.add(D.matrix,KIND(chain[m]));marks.aa[m]=p}
  chainTube.set(pts);small.visible=large.visible=true;small.position.set(.2,-2.0,-.4);large.position.set(.1,4.3,-1.3);
  marks.k=k+(sh>.5?1:0);marks.trna=len?V3(CW*.9-sh*CW*0+.6,3.2,0):null;
}
const chainTube=new Tube('#fff0dc',64,.1,6);
function codonRead(){const k=Math.min(Math.round(prog.protein),chain.length-1);if(k<0)return[['Codon','none'],['Amino acid','none'],['Chain','0']];const c=codon(seq,k).replace(/T/g,'U');return[['Codon being read',c],['Amino acid',AA[chain[k]]],['Chain length',k+1+' of '+chain.length]]}
// ---- chromatin
const pack=new THREE.Group();pack.scale.setScalar(.1);root.add(pack);
const HC=['#ffc46b','#ff8d6b','#6fc4ff','#77d9a4'],his=new THREE.InstancedMesh(new THREE.SphereGeometry(1.72,24,16),mat({roughness:.55}),SPOOLS*8);pack.add(his);
const pt=[new Tube(SA,3200,.38,1,6),new Tube(SB,3200,.38,1,6)];pt.forEach(t=>pack.add(t.mesh));const rung=new THREE.InstancedMesh(new THREE.CylinderGeometry(.13,.13,1.7,6),mat(),1700);pack.add(rung);his.frustumCulled=rung.frustumCulled=false;
function buildPack(l){
  const sp=lerp(9.2,17,l),ctrl=[],a=1.65*PI;let h=0;
  for(let k=0;k<SPOOLS;k++){const c=V3((SPOOLS/2-.5-k)*sp,(k%2?1:-1)*lerp(6.2,3.5,l),(k%4<2?1:-1)*lerp(1.5,.3,l)),f=k%2?-1:1;
    for(let j=0;j<=44;j++){const t=lerp(-a,a,j/44)+PI/2;ctrl.push(V3(4.2*Math.cos(t),f*4.2*Math.sin(t),f*-2.5*(t-PI/2)/TAU).add(c))}
    for(let j=0;j<8;j++){const t=j/8*TAU*1.0+.4;D.position.set(Math.cos(t)*1.75,Math.sin(t)*1.75,j%2?1.15:-1.15).add(c);D.scale.set(1,1,1.05);D.quaternion.identity();D.updateMatrix();his.setMatrixAt(h,D.matrix);his.setColorAt(h++,C3.set(HC[j%4]))}}
  his.instanceMatrix.needsUpdate=his.instanceColor.needsUpdate=true;
  const curve=new THREE.CatmullRomCurve3(ctrl,false,'centripetal');curve.arcLengthDivisions=3000;const L=curve.getLength(),n=Math.min(3000,Math.floor(L/.36)),pts=curve.getSpacedPoints(n),A=[],B=[],u=V3(0,0,1),t=V3(),v=V3();let r=0;
  for(let i=0;i<=n;i++){t.subVectors(pts[Math.min(n,i+1)],pts[Math.max(0,i-1)]).normalize();u.addScaledVector(t,-u.dot(t)).normalize();v.crossVectors(t,u);const f=i*L/n/RISE*TW,off=x=>V3().addScaledVector(u,Math.cos(x)).addScaledVector(v,Math.sin(x)).add(pts[i]);A.push(off(f));B.push(off(f+2.6));
    if(i%2===0&&r<1700){D.position.copy(A[i]).add(B[i]).multiplyScalar(.5);t1.subVectors(B[i],A[i]).normalize();D.quaternion.setFromUnitVectors(UP,t1);D.scale.set(1,1,1);D.updateMatrix();rung.setMatrixAt(r,D.matrix);rung.setColorAt(r++,C3.set(COL['ATGC'[(i*7+(i>>3))%4]]))}}
  rung.count=r;rung.instanceMatrix.needsUpdate=rung.instanceColor.needsUpdate=true;pt[0].set(A);pt[1].set(B);marks.spool=V3((SPOOLS/2-.5-3)*sp,lerp(6.2,3.5,l),3.5).multiplyScalar(.1);marks.link=V3((SPOOLS/2-4)*sp,0,0).multiplyScalar(.1);
}
// ---- gene strip
function gene(){
  const g=$('gene');g.hidden=!geneOn();if(g.hidden)return;
  $('genenote').textContent=S.ch.id==='mutate'?'Tap a letter to change it':'Coding strand of the gene, tap a letter to change it';
  const box=$('codons');if(!box.children.length)for(let i=0;i<N/3;i++){const s=document.createElement('section');s.append(document.createElement('span'));for(let j=0;j<3;j++){const b=document.createElement('button');b.onclick=()=>{const p=i*3+j,n='ACGT'['ACGT'.indexOf(seq[p])*1+1&3];setGene(seq.slice(0,p)+n+seq.slice(p+1));if(S.ch.id==='mutate')prog.mutate=Math.max(0,Math.min(i,top('mutate'))-.7)};s.append(b)}box.append(s)}
  [...box.children].forEach((s,i)=>{const a=translate(codon(seq,i));s.firstChild.textContent=i>=chain.length&&a!=='*'?'–':AA[a];s.classList.toggle('mut',codon(seq,i)!==codon(HBB,i));for(let j=0;j<3;j++){const b=s.children[j+1],c=seq[i*3+j];b.textContent=c;b.style.setProperty('--c',COL[c]);b.setAttribute('aria-label',`Base ${i*3+j+1}, ${NAME[c]}. Change it`)}});
  now=-1;
}
function setGene(s){seq=s;readGene();for(const k of ['protein','mutate'])prog[k]=Math.min(prog[k],top(k));gene();S.save()}
var now=-1;
// ---- labels
const W=p=>v=>{const q=typeof p==='function'?p():p;return q?root.localToWorld(v.copy(q)):null},is=(...a)=>()=>a.includes(S.ch.id);
const siteAt=(i,s,k)=>{const tw=S.V.twist,f=(i-29.5)*TW*tw+(S.ch.id==='pairs'?.1:spin);return site(V3(XP(i),0,0),f,s,tw)[k]};
S.addLabel('Sugar and phosphate backbone',W(()=>siteAt(33,1,'ph')),is('helix'),SA);S.addLabel('Base pair',W(()=>V3(X(26),0,0)),is('helix'),'#ffc642');
for(const i of [29,30])for(const s of [1,-1]){const l=S.addLabel('',W(()=>{const q=siteAt(i,s,'c1');return q.addScaledVector(siteAt(i,s,'dir'),-.05)}),is('pairs'));l.i=i;l.s=s;(S.pl||(S.pl=[])).push(l)}
for(const[n,o]of[['Minor groove',0],['Major groove',5.25]])S.addLabel(n,W(()=>{const p=((-spin/TW)%10.5+10.5)%10.5+o;return V3(X(29.5+(p>8?p-10.5:p)),0,.95)}),()=>S.ch.id==='helix'&&S.V.twist>.8);
S.addLabel('Helicase',W(()=>V3(marks.fork.x,1.9,0)),()=>S.ch.id==='copy'&&helicase.visible,'#6fe0c8');S.addLabel('Leading strand, continuous',W(()=>V3(marks.fork.x-2.6,-3.3,0)),()=>S.ch.id==='copy'&&prog.copy>10,NEW);S.addLabel('Lagging strand, in fragments',W(()=>V3(marks.fork.x-3.4,3.35,0)),()=>S.ch.id==='copy'&&prog.copy>18,NEW);S.addLabel('Original DNA',W(()=>V3(marks.fork.x+3,1.3,0)),()=>S.ch.id==='copy'&&prog.copy<46);
S.addLabel('RNA polymerase',W(()=>V3(rnap.position.x+.4,2.75,0)),is('transcribe'),'#ff9d6a');S.addLabel('Messenger RNA',W(()=>marks.rna),is('transcribe'),RNA);S.addLabel('Template strand',W(()=>marks.tem),()=>S.ch.id==='transcribe'&&prog.rna<48,SB);S.addLabel('5′ end',W(()=>marks.r5),is('transcribe'),RNA);
S.addLabel('Large subunit',W(V3(3.2,7.5,0)),is('protein','mutate'),'#c79be8');S.addLabel('Small subunit',W(V3(2.4,-2.6,0)),is('protein','mutate'),'#6fb6e8');S.addLabel('Messenger RNA',W(V3(4.2,-.4,0)),is('protein','mutate'),RNA);S.addLabel('Transfer RNA',W(()=>marks.trna),is('protein','mutate'),'#7fd8c8');
for(let n=0;n<6;n++)aaL.push(S.addLabel('',v=>{const p=marks.aa?.[marks.k-n];return p?root.localToWorld(v.copy(p)).add(t2.set(.3,.35,.3)):null},()=>is('protein','mutate')()&&marks.k-n>=0));
S.addLabel('Histone octamer',W(()=>marks.spool),is('pack'),HC[0]);S.addLabel('Linker DNA',W(()=>marks.link),is('pack'),SA);

const RATE={copy:3,rna:3.2,protein:.32,mutate:.32};
function frame(dt){
  if(!boot)return;const id=S.ch.id,k=key();
  root.rotation.z=S.portrait&&!['protein','mutate'].includes(id)?-PI/2:0;
  if(k){const m=top(k);prog[k]+=dt*RATE[k]*S.V.pace;if(prog[k]>m+(k==='protein'||k==='mutate'?.6:0))prog[k]=k==='rna'?0:0;S.set('pos',m?clamp(prog[k]/m):0,true)}
  for(const b of blobs)b.visible=false;for(const n in bags)bags[n].begin();for(const t of trna)t.mesh.visible=false;chainTube.mesh.visible=false;pack.visible=id==='pack';
  if(id==='helix'||id==='pairs')drawDuplex(dt);else if(id==='copy')drawCopy(prog.copy);else if(id==='transcribe')drawRNA(prog.rna);else if(id==='pack'){for(const n in tubes)tubes[n].set([]);if(packed!==S.V.loose){packed=S.V.loose;buildPack(packed)}pack.rotation.x=.25*Math.sin(S.time*.2)}
  else drawProtein(chain.length?Math.min(prog[k],chain.length-.65):0);
  for(const n in bags)bags[n].end();for(const b of blobs)b.material.uniforms.o.value=S.V.glass;
  dust.rotation.y=S.time*.008;dust.position.y=Math.sin(S.time*.1)*.6;
  if(id==='pairs')for(const l of S.pl){const c=l.s>0?seq[l.i]:PAIR[seq[l.i]],n=NAME[c];l.text(`${c}, ${n}`);l.e.style.setProperty('--c',COL[c])}
  if(id==='protein'||id==='mutate')aaL.forEach((l,n)=>{const m=marks.k-n;if(chain[m]){l.text(AA[chain[m]]);l.e.style.setProperty('--c',codon(seq,m)!==codon(HBB,m)?'#fff':KIND(chain[m]))}});
  if(geneOn()){const c=id==='transcribe'?Math.floor((prog.rna-.5)/3):marks.k;if(c!==now){now=c;const box=$('codons');[...box.children].forEach((s,i)=>s.classList.toggle('now',i===c));const s=box.children[c];if(s)box.scrollLeft=s.offsetLeft-box.offsetLeft-box.clientWidth/2+40}}
}
var boot=true;
S.bar(1);S.start();
