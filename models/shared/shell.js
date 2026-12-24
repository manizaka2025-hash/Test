// Shared stage for the study models: renderer, camera moves, chapters, levels, quiz, controls.
import * as THREE from 'three';
import {OrbitControls} from './lib/OrbitControls.js';
import {RoomEnvironment} from './lib/RoomEnvironment.js';
import {EffectComposer} from './lib/postprocessing/EffectComposer.js';
import {RenderPass} from './lib/postprocessing/RenderPass.js';
import {UnrealBloomPass} from './lib/postprocessing/UnrealBloomPass.js';
import {OutputPass} from './lib/postprocessing/OutputPass.js';

const $=i=>document.getElementById(i);
const el=(tag,props={},...kids)=>{const e=Object.assign(document.createElement(tag),props);e.append(...kids);return e};
export const lerp=(a,b,t)=>a+(b-a)*t;
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const smooth=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
export const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;

export function createShell(o){
  document.body.insertAdjacentHTML('afterbegin',`
<div id="stage"><div id="frame"><canvas id="view" tabindex="-1" aria-label="${o.aria}"></canvas><div id="labels" aria-hidden="true"></div></div></div>
<section id="col"><h1>${o.title}</h1><div id="level" role="group" aria-label="Reading level"><button data-l="school">School</button><button data-l="college">College</button></div>
<h2 id="head"></h2><p id="text" aria-live="polite"></p><p id="eq"></p><div id="read"></div><canvas id="plot" hidden></canvas><p id="simp"></p></section>
<div id="tools"><button id="move" aria-pressed="false" title="Drag to move the model instead of turning it">Move</button><button id="centre" hidden>Centre</button><button id="ask" aria-expanded="false" aria-controls="quiz">Tasks</button><button id="play">Pause</button><button id="adjust" aria-expanded="false" aria-controls="panel">Adjust</button></div>
<section id="quiz" class="pane" aria-label="Tasks" hidden></section>
<section id="panel" class="pane" aria-label="Adjust the scene" hidden><div id="ctls"></div>
<label class="tick"><input type="checkbox" id="spin"><span>Slow camera drift</span></label>
<label class="tick"><input type="checkbox" id="names" checked><span>Labels</span></label>
<div class="row"><select id="aspect" aria-label="Frame shape"><option value="0">Fill window</option><option value="1.777778">16:9</option><option value="1">1:1</option><option value=".5625">9:16</option></select><button id="hide">Clean view</button></div>
<button id="reset" style="width:100%">Reset</button>
<small style="margin-top:12px">Drag turns the model. Press Move to drag it left, right, up or down, or use right-drag, Shift-drag or two fingers at any time. Centre puts it back.</small>
<small style="margin-top:8px">Keys: M switches Move, Shift with the arrow keys nudges the model, space pauses, H hides the controls, left and right arrows change chapter, Q opens the tasks.</small>
<details><summary>Sources and simplifications</summary><small>${o.sources}</small></details></section>
<footer><div id="live"></div><div id="pick"><button id="prev" aria-label="Previous chapter"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><nav id="chaps" aria-label="Chapters"></nav><button id="next" aria-label="Next chapter"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button></div></footer>
<div id="hint">Tap or press H to bring the controls back</div>`);

  const canvas=$('view'),frame=$('frame');
  const renderer=new THREE.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance'});
  renderer.toneMapping=THREE.ACESFilmicToneMapping;
  const scene=new THREE.Scene();scene.background=new THREE.Color(o.bg||0);
  const camera=new THREE.PerspectiveCamera(32,1,o.near||.05,o.far||400);
  const pm=new THREE.PMREMGenerator(renderer);scene.environment=pm.fromScene(new RoomEnvironment(),.04).texture;scene.environmentIntensity=o.env??.5;
  const orbit=new OrbitControls(camera,canvas);
  Object.assign(orbit,{enableDamping:true,dampingFactor:.07,minDistance:o.min||1,maxDistance:o.max||60,enablePan:true,autoRotateSpeed:.5});
  const composer=new EffectComposer(renderer,new THREE.WebGLRenderTarget(4,4,{type:THREE.HalfFloatType,samples:4}));
  const bloom=new UnrealBloomPass(new THREE.Vector2(4,4),o.bloom??.5,.6,o.threshold??.85);
  composer.addPass(new RenderPass(scene,camera));composer.addPass(bloom);composer.addPass(new OutputPass());

  const S={refit:()=>refit(),save:()=>save(),scene,camera,renderer,orbit,bloom,V:{},ch:null,level:'school',playing:!calm,time:0,W:1,H:1,portrait:false};
  // ---- layout: the free rectangle is whatever the text and controls leave open
  let free={x:0,y:0,w:1,h:1},fit=1;
  const testing=()=>!$('quiz').hidden&&$('quiz').classList.contains('testing');
  function layout(){
    const asp=+$('aspect').value,vw=innerWidth,vh=innerHeight;let W=vw,H=vh;
    if(asp){W=Math.min(vw,vh*asp);H=W/asp}
    W=Math.round(W);H=Math.round(H);
    const narrow=vw<=860,clean=document.body.classList.contains('clean'),base=document.querySelector('footer').offsetHeight,foot=base+(o.extra?.()||0);
    if(base)document.documentElement.style.setProperty('--foot',base-10+'px');
    if(clean||asp)free={x:0,y:0,w:W,h:H};
    else if(narrow){const top=$('col').offsetHeight-10,pane=testing()?$('quiz').offsetHeight+16:0,bot=foot-20+Math.max($('plot').hidden?0:100,pane);free={x:0,y:top,w:W,h:Math.max(120,H-top-bot)}}
    else free={x:400,y:70,w:W-420-(testing()&&vw>1000?320:0),h:H-70-foot+10};
    if(W!==S.W||H!==S.H){S.W=W;S.H=H;frame.style.width=W+'px';frame.style.height=H+'px';
      const pr=Math.min(devicePixelRatio||1,2);renderer.setPixelRatio(pr);composer.setPixelRatio(pr);renderer.setSize(W,H);composer.setSize(W,H);camera.aspect=W/H}
    camera.setViewOffset(W,H,-(free.x+free.w/2-W/2),-(free.y+free.h/2-H/2),W,H);
    const p=testing()&&!clean&&!asp; // the task panel must not flip the model between upright and level
    S.portrait=free.w+(p&&!narrow&&vw>1000?320:0)<(p&&narrow?H-$('col').offsetHeight-foot:free.h)*1.15;
  }
  const distFor=s=>Math.max((s.ry||s.r)*S.H/free.h,(s.rx||s.r)*S.H/free.w)/Math.tan(camera.fov*Math.PI/360);
  // ---- camera moves
  let fly=null;
  function goTo(s,now){
    const shot=typeof s==='function'?s(S.portrait):s;
    const t=new THREE.Vector3(...shot.t),p=new THREE.Vector3(...shot.d).normalize().multiplyScalar(distFor(shot)).add(t);
    fit=distFor(shot);
    if(now||calm){camera.position.copy(p);orbit.target.copy(t);fly=null;orbit.update();return}
    const a=new THREE.Spherical().setFromVector3(camera.position.clone().sub(orbit.target)),b=new THREE.Spherical().setFromVector3(p.clone().sub(t));
    let d=b.theta-a.theta;d-=Math.round(d/(2*Math.PI))*2*Math.PI;
    fly={u:0,a,b,d,t0:orbit.target.clone(),t1:t};
  }
  canvas.addEventListener('pointerdown',()=>{fly=null;if(document.body.classList.contains('clean'))tap={x:0,m:0}});
  canvas.addEventListener('wheel',()=>{fly=null},{passive:true});
  let tap=null;canvas.addEventListener('pointermove',e=>{if(tap)tap.m+=Math.abs(e.movementX)+Math.abs(e.movementY)});
  canvas.addEventListener('pointerup',()=>{if(tap&&tap.m<6)clean(false);tap=null});
  // ---- moving the model: the camera and its target slide together across the screen
  function moving(on){
    orbit.mouseButtons.LEFT=on?THREE.MOUSE.PAN:THREE.MOUSE.ROTATE;orbit.mouseButtons.RIGHT=on?THREE.MOUSE.ROTATE:THREE.MOUSE.PAN;
    orbit.touches.ONE=on?THREE.TOUCH.PAN:THREE.TOUCH.ROTATE;orbit.touches.TWO=on?THREE.TOUCH.DOLLY_ROTATE:THREE.TOUCH.DOLLY_PAN;
    orbit.dampingFactor=on?.3:.07;    $('move').setAttribute('aria-pressed',on);$('centre').hidden=!on;document.body.classList.toggle('moving',on)}
  const isMoving=()=>document.body.classList.contains('moving');
  function nudge(x,y){fly=null;const k=2*camera.position.distanceTo(orbit.target)*Math.tan(camera.fov*Math.PI/360)*.05,d=new THREE.Vector3(-x*k,-y*k,0).applyQuaternion(camera.quaternion);camera.position.add(d);orbit.target.add(d)}
  $('move').onclick=()=>moving(!isMoving());$('centre').onclick=()=>goTo(S.ch.shot);
  function refit(){const k0=fit;layout();if(S.ch){const s=S.ch.shot,shot=typeof s==='function'?s(S.portrait):s;fit=distFor(shot);if(fly)goTo(shot);else camera.position.sub(orbit.target).multiplyScalar(clamp(fit/k0,.2,5)).add(orbit.target)}}
  // ---- controls
  const defs={};
  for(const c of o.controls){
    let node,input;
    if(c.type==='button'){node=el('button',{id:c.id,textContent:c.label,onclick:c.on})}
    else if(c.type==='tick'){input=el('input',{type:'checkbox',id:c.id,checked:c.value});node=el('label',{className:'tick'},input,el('span',{textContent:c.label}))}
    else{const out=el('output');input=el('input',{type:'range',id:c.id,min:c.min,max:c.max,step:c.step});input.value=c.value;
      node=el('label',{className:'ctl'},el('span',{textContent:c.label}),out,input);
      c.show=()=>{out.textContent=c.fmt?c.fmt(S.V[c.id]):S.V[c.id];input.setAttribute('aria-valuetext',out.textContent)}}
    if(input){S.V[c.id]=c.value;const read=()=>{S.V[c.id]=c.type==='tick'?input.checked:+input.value;c.show?.();c.on?.(S.V[c.id],true)};input.addEventListener('input',read);
      c.set=(v,quiet)=>{S.V[c.id]=v;if(c.type==='tick')input.checked=v;else input.value=v;c.show?.();if(!quiet)c.on?.(v,false)}}
    c.node=node;defs[c.id]=c;
  }
  S.set=(id,v,quiet)=>defs[id].set(v,quiet);
  S.label=(id,t)=>{defs[id].node.textContent=t};
  function placeControls(){const live=S.ch.live||[];for(const c of o.controls){(live.includes(c.id)?$('live'):$('ctls')).append(c.node);c.node.hidden=c.only&&!c.only.includes(S.ch.id);c.node.style.display=c.node.hidden?'none':''}for(const id of live)$('live').append(defs[id].node)}
  // ---- labels
  const labels=[],v=new THREE.Vector3();
  S.addLabel=(text,pos,show,color)=>{const e=el('span',{textContent:text});if(color)e.style.setProperty('--c',color);$('labels').append(e);const l={e,pos,show,w:0};labels.push(l);l.text=t=>{if(e.textContent!==t){e.textContent=t;l.w=0}};return l};
  function drawLabels(){
    const on=$('names').checked,used=[],clean=document.body.classList.contains('clean'),wide=innerWidth>860;
    const ox=(innerWidth-S.W)/2,oy=(innerHeight-S.H)/2,cr=clean?null:$('col').getBoundingClientRect(),fh=clean?0:document.querySelector('footer').offsetHeight-20+(o.extra?.()||0);
    for(const l of labels){
      let ok=on&&l.show();
      if(ok){const p=l.pos(v);ok=!!p;if(ok){if(!l.w){l.w=l.e.offsetWidth;l.h=l.e.offsetHeight}
        v.project(camera);let x=(v.x+1)/2*S.W+8,y=(1-v.y)/2*S.H-l.h/2;
        const flip=x+l.w>S.W-4&&x-l.w-16>0;if(flip)x-=l.w+16;l.e.classList.toggle('flip',flip);
        ok=v.z<1&&x>2&&y>2&&x+l.w<S.W&&y+l.h<S.H-fh;
        if(ok&&cr&&x+ox<cr.right+4&&y+oy<cr.bottom)ok=false;
        if(ok&&!clean&&y+oy<70&&x+ox+l.w>innerWidth-$('tools').offsetWidth-30)ok=false;
        if(ok)for(const u of used)if(x<u.x+u.w+6&&x+l.w+6>u.x&&y<u.y+u.h&&y+l.h>u.y){ok=false;break}
        if(ok){used.push({x,y,w:l.w,h:l.h});l.e.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`}}}
      l.e.style.visibility=ok?'visible':'hidden';
    }
  }
  // ---- chapters
  const chaps=o.chapters;
  chaps.forEach(c=>$('chaps').append(c.btn=el('button',{textContent:c.name,onclick:()=>S.go(c.id)})));
  function words(){
    const c=S.ch;$('head').textContent=c.head||c.name;$('text').textContent=c[S.level];$('simp').textContent='Simplified: '+c.simp;$('eq').innerHTML=S.level==='college'?(c.eq||''):'';
    for(const b of $('level').children)b.setAttribute('aria-pressed',b.dataset.l===S.level);
  }
  S.go=(id,now)=>{
    const c=chaps.find(c=>c.id===id)||chaps[0],i=chaps.indexOf(c);if(S.ch)undo();S.ch=c;
    for(const k of chaps)k===c?k.btn.setAttribute('aria-current','true'):k.btn.removeAttribute('aria-current');
    const nav=$('chaps');nav.scrollTo({left:c.btn.offsetLeft-nav.offsetLeft-nav.clientWidth/2+c.btn.offsetWidth/2,behavior:calm||now?'auto':'smooth'});
    $('prev').disabled=!i;$('next').disabled=i===chaps.length-1;
    $('plot').hidden=!c.plot;$('read').innerHTML='';
    for(const [k,val] of Object.entries(c.set||{}))S.set(k,val);
    words();placeControls();c.enter?.();o.onChapter?.(c);o.frame(0,S);readouts();$('col').scrollTop=0;layout();goTo(c.shot,now);if(!$('quiz').hidden)quiz();
    try{history.replaceState(null,'','#'+c.id)}catch{}
    save();
  };
  const step=d=>{const c=chaps[chaps.indexOf(S.ch)+d];if(c)S.go(c.id)};
  $('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
  addEventListener('hashchange',()=>{const id=location.hash.slice(1);if(id!==S.ch.id&&chaps.some(c=>c.id===id))S.go(id)});
  $('level').onclick=e=>{const l=e.target.dataset.l;if(l){S.level=l;words();refit();save();try{localStorage.setItem('level',l)}catch{}}};
  // ---- quiz
  const score={},tried={};let tab='task';
  const btn=(textContent,onclick,className='')=>el('button',{textContent,onclick,className});
  const left=c=>el('small',{textContent:c,style:'margin:0 0 10px'});
  function quiz(){
    const box=$('quiz'),seg=el('div',{className:'seg'});
    for(const [k,t] of [['task','Predict and test'],['quiz','Quiz']]){const b=btn(t,()=>{tab=k;quiz()});b.setAttribute('aria-pressed',k===tab);seg.append(b)}
    box.replaceChildren(seg);box.classList.remove('testing');tab==='task'?task(box):question(box);box.scrollTop=0;refit();
  }
  // set a control as if the person had moved it
  const put=(id,v)=>{defs[id].set(v,true);defs[id].on?.(v,true)};
  let before=null,held=false;
  function undo(){if(before){for(const k in before)put(k,before[k]);before=null}if(held){held=false;play(true)}}
  function run(t){if(typeof t.run==='function')t.run();else{before??=Object.fromEntries(Object.keys(t.run).map(k=>[k,S.V[k]]));for(const k in t.run)put(k,t.run[k])}if(t.hold&&S.playing){held=true;play(false)}}
  function task(box){
    const t=S.ch.task,s=tried[S.ch.id],i=chaps.indexOf(S.ch);box.classList.toggle('testing',!!s&&!s.done);
    if(!s){box.append(el('p',{textContent:t.ask}),left('Choose your prediction, then test it.'),...t.opts.map((o,j)=>btn(o,()=>{tried[S.ch.id]={p:j};quiz();save()})));return}
    if(!s.done){box.append(el('p',{textContent:t.test}),left('You predicted: '+t.opts[s.p]));if(t.run)box.append(btn('Do it for me',()=>run(t)));box.append(btn('See the answer',()=>{s.done=true;quiz();save()},'go'));return}
    const ok=s.p===t.ans;box.append(el('p',{textContent:ok?'Your prediction was right':'Not what you predicted'}));
    if(!ok)box.append(left('You predicted: '+t.opts[s.p]));box.append(left('Answer: '+t.opts[t.ans]),el('p',{textContent:t.why,style:'font-size:16px'}),btn('Try again',()=>{undo();delete tried[S.ch.id];quiz();save()}));
    if(i<chaps.length-1)box.append(btn('Next chapter',()=>step(1),'go'));
  }
  function question(box){
    const q=S.ch.q,done=score[S.ch.id];box.append(el('p',{textContent:q.ask}));
    q.opts.forEach((t,i)=>{const b=el('button',{textContent:t,disabled:done!=null});if(done!=null)b.className=i===q.ans?'yes':i===done?'no':'';b.onclick=()=>{score[S.ch.id]=i;quiz();save()};box.append(b)});
    if(done!=null){const n=Object.keys(score).length,r=chaps.filter(c=>score[c.id]===c.q.ans).length;
      box.append(el('small',{textContent:(done===q.ans?'Correct. ':'Not quite. ')+q.why}),el('small',{textContent:`Score ${r} of ${n} answered, ${chaps.length} questions in all.`,style:'margin:8px 0'}));
      if(n===chaps.length)box.append(el('button',{textContent:'Start the quiz again',onclick(){for(const k in score)delete score[k];quiz();save()}}));
      else box.append(el('button',{textContent:'Next question',onclick(){let i=chaps.indexOf(S.ch);do i=(i+1)%chaps.length;while(score[chaps[i].id]!=null);S.go(chaps[i].id)}}))}
  }
  const panes={ask:'quiz',adjust:'panel'};
  const toggle=(b,on)=>{for(const k in panes){const want=k===b&&(on??$(panes[k]).hidden);$(panes[k]).hidden=!want;$(k).setAttribute('aria-expanded',want)}if(b==='ask')quiz();refit()};
  $('ask').onclick=()=>toggle('ask');$('adjust').onclick=()=>toggle('adjust');
  const play=on=>{S.playing=on;$('play').textContent=on?'Pause':'Play'};S.play=play;play(S.playing);
  $('play').onclick=()=>play(!S.playing);
  function clean(on){document.body.classList.toggle('clean',on);refit();if(on){$('hint').classList.add('on');setTimeout(()=>$('hint').classList.remove('on'),2200)}}
  $('hide').onclick=()=>clean(true);$('aspect').onchange=refit;$('spin').onchange=e=>orbit.autoRotate=e.target.checked;
  $('reset').onclick=()=>{for(const c of o.controls)c.set?.(c.value);$('aspect').value=0;moving(false);o.onReset?.();S.go(S.ch.id)};
  addEventListener('keydown',e=>{if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)&&e.target.type!=='checkbox'||e.metaKey||e.ctrlKey||e.altKey)return;
    if(e.shiftKey&&e.key.startsWith('Arrow')){e.preventDefault();nudge(e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0,e.key==='ArrowUp'?1:e.key==='ArrowDown'?-1:0);return}
    if(e.key==='m'||e.key==='M')moving(!isMoving());
    else if(e.key===' '){if(e.target.tagName==='BUTTON'||e.target.tagName==='INPUT')return;e.preventDefault();play(!S.playing)}
    else if(e.key==='h'||e.key==='H')clean(!document.body.classList.contains('clean'));
    else if(e.key==='q'||e.key==='Q')toggle('ask');else if(e.key==='Escape')toggle('');
    else if(e.key==='ArrowRight')step(1);else if(e.key==='ArrowLeft')step(-1)});
  // ---- readouts and plot
  let lastRead=0;
  function readouts(){const r=S.ch.read?.(S);if(!r)return;const box=$('read');
    while(box.children.length<r.length){const d=el('div');d.append(el('b'),el('span'));box.append(d)}
    r.forEach(([k,val],i)=>{const d=box.children[i];if(d.firstChild.textContent!==val)d.firstChild.textContent=val;if(d.lastChild.textContent!==k)d.lastChild.textContent=k})}
  function plot(){const c=$('plot');if(c.hidden||document.body.classList.contains('clean'))return;const pr=Math.min(devicePixelRatio||1,2),w=c.clientWidth,h=c.clientHeight;if(c.width!==w*pr||c.height!==h*pr){c.width=w*pr;c.height=h*pr}
    const g=c.getContext('2d');g.setTransform(pr,0,0,pr,0,0);g.clearRect(0,0,w,h);g.font='13px Jost,Futura,sans-serif';S.ch.plot(g,w,h,S)}
  // ---- keep the place when a new version loads
  const state=()=>({ch:S.ch?.id,level:S.level,score,tried,v:{...S.V},x:o.save?.()});
  const save=()=>window.claude?.hot?.snapshot?.(state);
  let last=0;
  function tick(now){
    requestAnimationFrame(tick);const dt=Math.min(.05,(now-last)/1000||0);last=now;
    if(S.playing)S.time+=dt;
    o.frame(S.playing?dt:0,S);
    if(fly){fly.u=Math.min(1,fly.u+dt/1.6);const u=fly.u,k=u*u*u*(u*(6*u-15)+10),{a,b,d}=fly;
      orbit.target.lerpVectors(fly.t0,fly.t1,k);camera.position.setFromSpherical(new THREE.Spherical(a.radius*Math.pow(b.radius/a.radius,k),lerp(a.phi,b.phi,k),a.theta+d*k)).add(orbit.target);if(u===1)fly=null}
    orbit.update(dt);drawLabels();if(now-lastRead>90){lastRead=now;readouts();plot()}
    composer.render();
  }
  S.start=()=>{
    const begin=d=>{d=d||{};
      try{S.level=d.level||localStorage.getItem('level')||'school'}catch{}
      Object.assign(score,d.score);Object.assign(tried,d.tried);for(const c of o.controls)c.show?.();
      layout();const id=chaps.some(c=>c.id===location.hash.slice(1))?location.hash.slice(1):d.ch;
      S.go(id||chaps[0].id,true);
      if(d.v)for(const k in d.v)if(defs[k]?.set)S.set(k,d.v[k]);if(d.x)o.restore?.(d.x);
      new ResizeObserver(refit).observe(document.documentElement);new ResizeObserver(refit).observe($('col'));document.fonts?.ready.then(refit);
      requestAnimationFrame(tick);requestAnimationFrame(()=>document.body.classList.add('ready'));setTimeout(()=>$('load')?.remove(),1600);
    };
    const h=window.claude?.hot;h?.ready?h.ready(begin):begin(h?.data);
  };
  S.bar=f=>{$('bar').style.width=f*100+'%'};
  window.__S=S;
  return S;
}
