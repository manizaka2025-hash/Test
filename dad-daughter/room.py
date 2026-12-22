"""The living room, toys and lights."""
import numpy as np
from math import radians as R
def build(g):
    bpy,mat,me,link,curves,hairm,nz,bump,math,mesh,Vector,Q=[g[k] for k in('bpy','mat','me','link','curves','hairm','nz','bump','math','mesh','Vector','Q')]
    import sdf as S;sc=bpy.context.scene;rng=np.random.default_rng(11)
    def ob(m,loc=(0,0,0),rot=(0,0,0),bev=0,sm=False,name=None,scale=None):
        o=bpy.context.object;o.location=loc;o.rotation_euler=rot;o.data.materials.append(m)
        if scale: o.scale=scale
        if bev: b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;sm=True
        if sm: bpy.ops.object.shade_smooth() if not bev else bpy.ops.object.shade_smooth_by_angle(angle=.7)
        if name:o.name=name
        return o
    def bx(m,loc,size,rot=(0,0,0),bev=.006): 
        bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return ob(m,loc,rot,bev)
    def cyl(m,loc,r,h,rot=(0,0,0),bev=.004,r2=None,n=48):
        bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=h);return ob(m,loc,rot,bev)
    def sph(m,loc,r,sc_=None): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=48,ring_count=24);return ob(m,loc,sm=True,scale=sc_)
    def tor(m,loc,a,b,rot=(0,0,0)): bpy.ops.mesh.primitive_torus_add(major_radius=a,minor_radius=b,major_segments=64,minor_segments=20);return ob(m,loc,rot,sm=True)
    def pl(n,c,r=.55,**k): return mat(n,c,r,**k)[0]
    # floor planks
    m,nt,b=mat('floor',(.45,.24,.11),.38);tc=nt.nodes.new('ShaderNodeTexCoord');bk=nt.nodes.new('ShaderNodeTexBrick');nt.links.new(tc.outputs['Object'],bk.inputs['Vector'])
    for k,v in(('Color1',(.42,.215,.095,1)),('Color2',(.30,.145,.06,1)),('Mortar',(.09,.04,.02,1))):bk.inputs[k].default_value=v
    bk.inputs['Scale'].default_value=1;bk.inputs['Brick Width'].default_value=1.3;bk.inputs['Row Height'].default_value=.13;bk.inputs['Mortar Size'].default_value=.0025
    mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(3,42,3);nt.links.new(tc.outputs['Object'],mp.inputs[0]);gr=nz(nt,2.2,mp.outputs[0],5)
    mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;nt.links.new(bk.outputs[0],mx.inputs[6]);nt.links.new(math(nt,'ADD',math(nt,'MULTIPLY',gr,.9),.55),mx.inputs[7]);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    bpy.ops.mesh.primitive_plane_add(size=9);ob(m,(0,0,-.012))
    # walls
    m,nt,b=mat('wall',(.50,.62,.57),.9);tc=nt.nodes.new('ShaderNodeTexCoord');w=nt.nodes.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=1.6;w.wave_profile='SIN';nt.links.new(tc.outputs['Object'],w.inputs[0])
    rp=nt.nodes.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].position=.48;rp.color_ramp.elements[1].position=.52;rp.color_ramp.elements[0].color=(.20,.37,.35,1);rp.color_ramp.elements[1].color=(.25,.425,.40,1);nt.links.new(w.outputs['Fac'],rp.inputs[0]);nt.links.new(rp.outputs[0],b.inputs['Base Color'])
    wy=2.15; trim=pl('trim',(.78,.72,.62),.45)
    X0,X1,Z0,Z1=.55,1.95,.95,2.35    # window opening
    for loc,s in(((-2.0,wy+.05,1.6),(5.1,.1,3.2)),((3.2,wy+.05,1.6),(2.5,.1,3.2)),((1.25,wy+.05,.475),(1.4,.1,.95)),((1.25,wy+.05,2.8),(1.4,.1,.9))): bx(m,loc,s,bev=0)
    bx(m,(-3.2,0,1.6),(.1,5,3.2),bev=0)
    for x in np.arange(-3.0,3.6,.30): bx(trim,(x,wy-.012,.42),(.045,.02,.70),bev=.004)
    bx(trim,(0,wy-.02,.80),(8,.05,.06));bx(trim,(0,wy-.02,.07),(8,.05,.16));bx(trim,(0,wy-.004,.42),(8,.004,.76),bev=0)
    # window
    for x in(X0,X1,(X0+X1)/2): bx(trim,(x,wy-.01,(Z0+Z1)/2),(.07 if x!=1.25 else .035,.078 if x!=1.25 else .066,Z1-Z0+.05))
    for z in(Z0,Z1,(Z0+Z1)/2+.1): bx(trim,((X0+X1)/2,wy-.01,z),(X1-X0+.14,.18 if z==Z0 else .084 if z==Z1 else .058,.07 if z in(Z0,Z1) else .035))
    sky=bpy.data.materials.new('sky');sky.use_nodes=True;nt=sky.node_tree;nt.nodes.remove(nt.nodes['Principled BSDF']);em=nt.nodes.new('ShaderNodeEmission');em.inputs[1].default_value=1.7
    tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sp.inputs[0]);rp=nt.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].position=.2;e[0].color=(1,.62,.30,1);e[1].position=.85;e[1].color=(.22,.50,.92,1);x=e.new(.48);x.color=(.80,.86,.86,1);nt.links.new(sp.outputs[1],rp.inputs[0]);nt.links.new(rp.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=5);ob(sky,(1.3,4.2,1.8),(R(90),0,0))
    gl=pl('leafout',(.16,.34,.07),.9,Emission_Color=(.20,.40,.08,1),Emission_Strength=.5)
    for i in range(7): sph(gl,(.1+i*.42,3.3+rng.uniform(-.2,.2),.75+rng.uniform(-.1,.35)),rng.uniform(.3,.45))
    # curtains
    cm=pl('curtain',(.86,.60,.36),.9,Sheen_Weight=.3)
    for x0,x1 in((.22,.60),(1.90,2.30)):
        u=np.linspace(0,1,140);z=np.linspace(.55,2.62,24);v=[[x0+(x1-x0)*a,wy-.13+.035*np.sin(a*36)*(1-.15*k/24),zz] for k,zz in enumerate(z) for a in u];f=[[k*140+i,k*140+i+1,(k+1)*140+i+1,(k+1)*140+i] for k in range(23) for i in range(139)];me('curtain',v,f,cm)
    cyl(pl('brass',(.65,.40,.14),.28,Metallic=1.),(1.26,wy-.13,2.64),.014,2.4,(0,R(90),0))
    # sofa
    so=mat('sofa',(.62,.20,.10),.92,Sheen_Weight=.5)[0]
    bx(so,(-1.35,1.55,.30),(1.75,.80,.24),bev=.06);bx(so,(-1.35,1.90,.62),(1.75,.24,.62),bev=.09)
    for x in(-2.28,-.42):bx(so,(x,1.55,.42),(.22,.82,.46),bev=.09)
    for x in(-1.74,-.96):bx(so,(x,1.48,.46),(.76,.70,.17),bev=.065)
    for x in(-2.2,-.5):cyl(pl('leg',(.20,.09,.04),.4),(x,1.25,.09),.028,.18,r2=.036)
    for (x,c,a) in((-1.95,(.90,.62,.16),14),(-1.62,(.08,.30,.34),-10),(-.74,(.84,.76,.62),-13)):bx(pl('cush%f'%x,c,.9,Sheen_Weight=.4),(x,1.60,.72),(.40,.14,.38),(R(-16),R(a),0),bev=.065)
    # picture frames
    fr=pl('frame',(.24,.11,.05),.4)
    for x,z,w_,h_,c in((-2.0,1.75,.42,.54,(.86,.50,.22)),(-1.42,1.86,.36,.36,(.20,.44,.48)),(-1.44,1.46,.32,.26,(.80,.28,.20)),(-.86,1.72,.44,.56,(.90,.74,.42))):
        bx(fr,(x,wy-.02,z),(w_,.04,h_));bx(trim,(x,wy-.038,z),(w_-.05,.012,h_-.05),bev=.001);bx(pl('art%f'%x,c,.8),(x,wy-.046,z),(w_-.14,.01,h_-.14),bev=.001);sph(trim,(x+.02,wy-.052,z+.03),min(w_,h_)*.16,(1,.05,1))
    # bunting
    cs=[(.85,.22,.16),(.95,.66,.14),(.10,.42,.46),(.90,.80,.62)];xs=np.linspace(-2.7,.35,13)
    for i,(a,b_) in enumerate(zip(xs[:-1],xs[1:])):
        zf=lambda x:2.42-.20*np.sin(np.pi*((x+2.7)/3.05*2%1));y=wy-.04;me('flag',[[a+.015,y,zf(a)],[b_-.015,y,zf(b_)],[(a+b_)/2,y-.02,(zf(a)+zf(b_))/2-.21]],[[0,2,1]],pl('bunt%d'%i,cs[i%4],.9))
    # shelf with books
    wd=pl('wood',(.46,.24,.10),.45)
    for x in(2.42,3.22):bx(wd,(x,1.92,.75),(.04,.34,1.5))
    for z in(.06,.52,.98,1.48):
        bx(wd,(2.82,1.92,z),(.84,.34,.035));x=2.47
        while z<1.4 and x<3.05:
            w_=rng.uniform(.025,.055);h_=rng.uniform(.20,.33);bx(pl('bk%f%f'%(x,z),cs[rng.integers(4)] if rng.random()<.7 else tuple(rng.uniform(.08,.6,3)),.6),(x+w_/2,1.86,z+.02+h_/2),(w_,.20,h_),(0,R(rng.uniform(-2,2)),0),bev=.004);x+=w_+.004
    # floor lamp
    br=pl('brass2',(.70,.44,.16),.3,Metallic=1.);cyl(br,(-2.62,1.75,.02),.15,.03);cyl(br,(-2.62,1.75,.80),.012,1.6);cyl(pl('shade',(.95,.80,.55),.8,Emission_Color=(1,.62,.28,1),Emission_Strength=2.2),(-2.62,1.75,1.66),.20,.27,r2=.13,bev=.002)
    # plant
    cyl(pl('pot',(.80,.36,.20),.6),(.20,1.78,.15),.11,.28,r2=.15);lf=pl('leaf',(.07,.26,.08),.42)
    for i in range(26):
        a=i*2.4;ln=rng.uniform(.35,.62);el=R(rng.uniform(38,82));u=np.linspace(0,1,12);v=[];d=np.array([np.cos(a),np.sin(a)*.6])
        for q in u:
            rr=ln*q*np.cos(el)+.10*q*q;z=.28+ln*q*np.sin(el)-.22*q**3;wd_=.055*np.sin(np.pi*min(1,.08+q*.93))**.8;n=np.array([-d[1],d[0]])
            for k in(-1,0,1):v.append([.20+d[0]*rr+n[0]*k*wd_,1.78+d[1]*rr+n[1]*k*wd_,z+(.012 if k else 0)])
        me('leaf',v,[[i_*3+j,i_*3+j+1,i_*3+j+4,i_*3+j+3] for i_ in range(11) for j in(0,1)],lf)
    # fluffy rug
    n=int(110000*Q);r_=1.32*np.sqrt(rng.uniform(0,1,n));a=rng.uniform(0,2*np.pi,n);c0=np.array([.02,.02]);base=np.stack([c0[0]+r_*np.cos(a)*1.25,c0[1]+r_*np.sin(a)*.92,np.full(n,-.008)],-1)
    d=rng.normal(0,.010,(n,3));d[:,2]=rng.uniform(.018,.030,n);P=np.stack([base,base+d*[.35,.35,.6],base+d],1)
    ring=(np.abs(r_-1.12)<.045)|(np.abs(r_-.98)<.018)
    curves('rug',P[~ring],.0019/Q**.5,pl('rugm',(.80,.70,.55),.95),tip=.5);curves('rug2',P[ring],.0019/Q**.5,pl('rugm2',(.10,.36,.40),.95),tip=.5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=1.33,depth=.012);ob(pl('rugb',(.55,.46,.34),1.),(c0[0],c0[1],-.008),scale=(1.25,.92,1))
    # toys
    tc_=[(.80,.10,.08),(.95,.58,.05),(.06,.34,.55),(.14,.48,.20),(.55,.18,.50)]
    def block(loc,rz,i,ch,s=.095):
        o=bx(pl('blk%d'%i,(.80,.56,.30),.5),loc,(s,)*3,(0,0,R(rz)),bev=.007);m=pl('ink%d'%i,tc_[i%5],.45)
        for a in(0,90):
            c=bpy.data.curves.new('t','FONT');c.body=ch;c.size=.085;c.extrude=.0015;c.align_x='CENTER';c.align_y='CENTER';c.materials.append(m);t=link('letter',c,o);t.rotation_euler=(R(90),0,R(a));t.location=(0,-s/2,0) if a==0 else (s/2,0,0)
    for i,(l,rz,ch) in enumerate([((-.98,-.30,.06),18,'A'),((-.86,-.33,.06),-14,'B'),((-.92,-.31,.156),32,'C'),((.86,-.52,.06),24,'D')]):block(l,rz,i,ch)
    st=(.98,.22);cyl(pl('stk',(.85,.70,.45),.5),(*st,.02),.085,.03);cyl(pl('stk2',(.85,.70,.45),.5),(*st,.12),.012,.22)
    for i in range(5):tor(pl('ring%d'%i,tc_[[2,3,1,0,4][i]],.28,Coat_Weight=.6),(*st,.058+i*.038),.062-.008*i,.021)
    sph(pl('stkt',tc_[0],.28,Coat_Weight=.6),(*st,.255),.026)
    # striped ball
    m,nt,b=mat('ball',(1,1,1),.3,Coat_Weight=.5);tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Object'],sp.inputs[0]);an=math(nt,'ARCTAN2',sp.outputs[1],sp.outputs[0]);rp=nt.nodes.new('ShaderNodeValToRGB');rp.color_ramp.interpolation='CONSTANT';e=rp.color_ramp.elements;cl=[(.85,.12,.08),(.9,.84,.72),(.95,.60,.05),(.9,.84,.72),(.05,.36,.55),(.9,.84,.72)];e[0].color=(*cl[0],1);e[1].position=1/6;e[1].color=(*cl[1],1)
    for i in range(2,6): q=e.new(i/6);q.color=(*cl[i],1)
    nt.links.new(math(nt,'ADD',math(nt,'DIVIDE',an,2*np.pi),.5),rp.inputs[0]);nt.links.new(rp.outputs[0],b.inputs['Base Color']);o=sph(m,(-.72,.62,.145),.15);o.rotation_euler=(.6,.4,.3)
    # teddy bear with real fur
    def ted(p):
        a=p.copy();a[...,0]=np.abs(a[...,0]);e,c,s=S.ell,S.cap,S.su
        d=e(p,(0,0,.105),(.085,.075,.10));d=s(d,e(p,(0,-.012,.245),(.083,.075,.074)),.02);d=s(d,e(p,(0,-.075,.228),(.036,.032,.028)),.012);d=s(d,e(a,(.066,.0,.312),(.030,.017,.030)),.008)
        d=s(d,c(a,(.075,-.005,.165),(.125,-.055,.095),.030,.028),.015);return s(d,c(a,(.055,-.04,.045),(.085,-.135,.040),.040,.036),.015)
    v,f,sa,gr=mesh(ted,(-.2,-.2,-.02),(.2,.12,.37),.005);tb=link('teddy',None);tb.location=(.78,.50,.0);tb.rotation_euler=(0,0,R(-22));tb.scale=(1.25,)*3
    me('teddy_body',v,f,pl('tbody',(.42,.21,.085),.95),par=tb);n=int(26000*Q);i=rng.integers(0,len(v),n);p=v[i]+rng.normal(0,.002,(n,3));gg=gr(p);dd=gg*.75+np.array([0,-.1,-.55])+rng.normal(0,.22,(n,3));l=.013
    curves('teddy_fur',np.stack([p-gg*.002,p+gg*l*.45+dd*l*.2,p+dd*l],1),.00065/Q**.5,pl('tfur',(.52,.27,.115),.8),tb);k=pl('tnose',(.015,.01,.01),.15)
    for s_ in(1,-1):sph(k,(0,0,0),.0095).parent=tb;bpy.context.object.location=(.031*s_,-.081,.262)
    sph(k,(0,0,0),.012,(1.3,.8,.9)).parent=tb;bpy.context.object.location=(0,-.108,.238)
    rb=pl('ribbon',(.75,.08,.10),.5,Sheen_Weight=.4);tor(rb,(0,0,0),.060,.011).parent=tb;bpy.context.object.location=(0,-.005,.182)
    for s_ in(1,-1):sph(rb,(0,0,0),.024,(1.25,.5,.85)).parent=tb;bpy.context.object.location=(.026*s_,-.073,.178)
    # lights
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.62,.74,1,1);b.inputs[1].default_value=.33
    def area(n,loc,tgt,e,s,c,sy=None):
        l=bpy.data.lights.new(n,'AREA');l.energy=e;l.color=c;l.size=s
        if sy:l.shape='RECTANGLE';l.size_y=sy
        o=link(n,l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
    area('key',(-1.7,-2.9,3.0),(0,0,1.1),108,1.2,(1,.86,.70));area('fill',(2.8,-2.6,1.6),(0,0,1.),26,2.4,(.70,.83,1))
    area('sunrim',(1.9,1.55,2.55),(-.1,0,1.1),95,.55,(1,.66,.34));area('rim2',(-2.3,1.2,2.5),(0,0,1.1),34,.7,(1,.78,.55));area('room',(-.6,1.0,3.3),(-.8,1.9,.8),34,1.8,(1,.80,.58))
