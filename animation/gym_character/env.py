# ---------------------------------------------------------------- gym
m_rub,_,_=mat('rubber',(.018,.016,.015),.42)
m_steel,t,b=mat('steel',(.62,.52,.42),.24,1.);b.inputs['Anisotropic'].default_value=.7
m_dark,_,_=mat('darkmetal',(.030,.026,.024),.38,.6)
m_wall,t,b=mat('wall',(.085,.062,.050),.9)
m_floor,t,b=mat('floor',(.035,.028,.024),.35)
def lathe(prof,n=72): # prof [(axial,r)]
    a=np.linspace(0,2*np.pi,n,endpoint=False);V=[(x,r*np.cos(q),r*np.sin(q)) for x,r in prof for q in a];m=len(prof)
    return V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]
def add(o,parts):  # join into mesh data once, instance after
    pass
def dbparts():
    out=[]
    for sg in(1,-1):
        x=sg*.62;pr=[]
        for k in range(3):    # three stacked plates per head
            r=[.80,.92,.86][k];w=.26;x0=.0+k*.29
            pr+=[(x0,r-.07),(x0+.03,r),(x0+w-.03,r),(x0+w,r-.07),(x0+w+.015,r-.10)]
        pr=[(0,.18)]+pr+[(.88,.62),(.84,.58),(.84,.0)]
        out.append(([(x+sg*a,r) for a,r in pr],m_rub))
        out.append(([(x+sg*a,r) for a,r in((.86,.0),(.90,.0),(.90,.34),(.87,.36),(.80,.36))],m_steel))
        for x0 in(.13,.42,.71):out.append(([(x+sg*(x0+q),[.805,.925,.865][int(x0//.29)]) for q in(-.075,.075)],m_steel))
    out.append(([(-.64,.17),(-.3,.19),(0,.205),(.3,.19),(.64,.17)],m_steel));return out
DBM=[]
for pr,m in dbparts():
    v,f=lathe(pr);o=newmesh('dbp',v,f,m);DBM.append(o.data);bpy.data.objects.remove(o)
def dumbbell(loc,rz=0,s=1.):
    for d in DBM:
        o=bpy.data.objects.new('db',d);o.location=loc;o.rotation_euler=(0,0,rz);o.scale=(s,)*3;COL.objects.link(o)
def box(loc,dim,m,rot=(0,0,0),bev=.03):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.scale=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
    if bev:md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=2
    return o
RX=-3.9
def rack():
    for i in range(-3,4): dumbbell((RX,i*2.12+RY0,10.02),rz=.10*math.sin(i*3),s=1.03)
    for i in range(-3,4): dumbbell((RX,i*2.12+RY0+.5,4.45),rz=.08*math.sin(i*5),s=1.03)
    for z in(3.42,):
        for dx in(-.55,.55):box((RX+dx,0,z),(.16,17,.14),m_dark)
RY0=-.35
def lamp(loc,r,col,e):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=r,location=loc);o=bpy.context.object;o.data.materials.append(emis('l',col,e));o.visible_diffuse=False;return o
WARM=(1,.56,.24)
def room():
    box((0,0,-9.05),(160,160,.1),m_floor,bev=0)
    box((46,0,10),(.5,160,60),m_wall,bev=0);box((0,46,10),(160,.5,60),m_wall,bev=0)
    r=np.random.default_rng(11)
    for (x,y) in((15,-9),(16,6),(24,-20),(25,-3),(26,14),(-9,17),(3,19),(13,22),(-16,24),(5,33),(-8,34)):
        for dx in(-2.4,2.4):
            for dy in(-2.,2.):box((x+dx,y+dy,3),(.32,.32,24),m_dark)
        for z in(14.6,8.8+r.uniform(-2,2)):
            for dy in(-2.,2.):box((x,y+dy,z),(4.8,.3,.3),m_dark)
        z=7.6+r.uniform(-2.5,2);v,f=lathe([(-6,.12),(6,.12)],16);o=newmesh('bar',v,f,m_steel);o.location=(x,y-2.3,z)
        if abs(y)<abs(x):o.rotation_euler=(0,0,math.pi/2);o.location=(x-2.6,y,z)
        for sg in(-1,1):
            for k in range(2):
                v,f=lathe([(-.18,.2),(-.18,1.9),(-.12,2.05),(.12,2.05),(.18,1.9),(.18,.2)],48);o=newmesh('pl',v,f,m_rub if k else m_steel)
                if abs(y)<abs(x):o.location=(x-2.6,y+sg*(4.4+k*.42),z);o.rotation_euler=(0,0,math.pi/2)
                else:o.location=(x+sg*(4.4+k*.42),y-2.3,z)
    for i in range(90):
        side=i%2;a=r.uniform(-34,30);z=r.choice([12.5,14.5,17,20])+r.uniform(-1.2,1.2) if r.random()<.6 else r.uniform(3,11)
        p=(r.uniform(28,44),a,z) if side else (r.uniform(-30,34),r.uniform(26,44),z)
        lamp(p,r.uniform(.16,.34),(1,.62+.14*r.random(),.36+.16*r.random()),r.uniform(8,26))
rack();room()
def area(loc,tgt_,e,size,col,spread=180,sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;l.color=col;l.spread=math.radians(spread)
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(tgt_)-Vector(loc)).to_track_quat('-Z','Y').to_euler();COL.objects.link(o);o.visible_camera=False;return o
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.18,.12,.09,1);w.node_tree.nodes['Background'].inputs[1].default_value=.16
FT=(0,-1,8)
key=area((-6.5,-11,12),FT,1150,3.5,(1,.80,.62))
rim1=area((7,6,13),FT,2300,2.5,(1,.62,.36))
rim2=area((-6,9,12.5),(0,0,7.5),1300,2.0,(1,.60,.34))
fill=area((-12,-1,7),FT,600,7,(.86,.74,.72))
for y in(-16,0,16):area((38,y,24),(45,y,2),5000,8,(1,.60,.36))
for x in(-16,2,18):area((x,38,24),(x,45,2),5000,8,(1,.60,.36))

hairl=area((-5,3,14.5),(0,-.6,9),420,3,(1,.80,.62))
