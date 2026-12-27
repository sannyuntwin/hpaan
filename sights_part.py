# ---- sights: name, lat, lon, kind, sign height in the far view (None = close view only)
SIGHTS=[('Shweyinhmyaw Pagoda',16.89394,97.63116,'pin',None),('Hpa-An Clock Tower',16.88901,97.63445,'clock',None),('Myo Ma Market',16.89157,97.63500,'pin',None),
('Morning Market',16.89438,97.63485,'pin',None),('Night Market',16.89110,97.62941,'pin',None),('Kan Thar Yar Lake',16.87998,97.63455,'pin',None),('Kan Thar Yar Bridge',16.87698,97.63891,'pin',None),
('Kayin State Cultural Museum',16.87990,97.63066,'pin',None),('Hpa-An River View Point',16.88479,97.62527,'pin',None),('Hpar Me Taung Pagoda',16.87919,97.62121,'pin',None),
('Hpa-Pu Hill',16.90878,97.62594,'pin',350),('Kyar Inn Pagoda',16.85730,97.65647,'pin',350),('Bat Cave',16.84870,97.61095,'cave',350),
('Mount Zwegabin',16.82413,97.66830,'pin',500),('Kyauk Ka Lat Pagoda',16.81831,97.64069,'pin',350),('Chan Thar Gyi Temple',16.81651,97.64120,'pin',None),('Chit Thu Myaing Resort',16.80861,97.64797,'pin',300),
('Lumbini Garden',16.80808,97.67352,'buddhas',300),('Kawgun Cave',16.82313,97.58568,'cave',350),('Shwe Kyar Pwint Cave',16.81275,97.58615,'cave',300),('Yathaypyan Cave',16.83516,97.57020,'cave',500),
('Kaw Ka Taung Cave',16.82827,97.70594,'cave',300),('Lakkana Village',16.83035,97.71332,'pin',1150),('Yae Ta Khon Pool',16.78984,97.68716,'pin',300),('Buddha Valley',16.77558,97.70089,'pin',300),
('Saddan Cave',16.74006,97.71836,'cave',350),('Hai Sin Cave (Saddan boat side)',16.74341,97.71521,'cave',None),('Mount Taung Wine',16.90529,97.75031,'stupa',500),('Eait Hsar Tha Ya Cave',16.90327,97.75715,'cave',None),('Bayin Nyi Cave',16.97124,97.49397,'cave',400),('Nat Ye Kan Cave',16.97364,97.49381,'cave',None),
('Htaung Wi Cave',16.84200,97.62167,'cave',300),('Padamya Cave',16.82833,97.70839,'cave',None)]
cS,cF,cN=coll('Sight models'),coll('Sight signs - far view'),coll('Sight signs - close view')
def emat(n,c,e): m=mat(n,c); q=m.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(*c,1); q.inputs['Emission Strength'].default_value=e; return m
M_txt=emat('Sign text',(1,1,.95),1.0); M_pan=emat('Sign board',(.015,.035,.08),.2); M_pin=emat('Sign pin',(.75,.04,.03),.5); M_dark=mat('Cave dark',(.004,.004,.005),1)
def face(o):   # signs always turn towards the active camera
    for ax in(0,2):
        d=o.driver_add('rotation_euler',ax).driver; d.type='SCRIPTED'; q=d.variables.new(); q.name='a'; q.type='CONTEXT_PROP'; q.targets[0].context_property='ACTIVE_SCENE'; q.targets[0].data_path=f'camera.rotation_euler[{ax}]'; d.expression='a'
def label(s,x,y,z,size,c,board=True,turn=True):
    cu=bpy.data.curves.new('Sign '+s,'FONT'); cu.body=s; cu.align_x='CENTER'; cu.size=size/U; cu.materials.append(M_txt)
    o=bpy.data.objects.new('Sign '+s,cu); o.location=(x/U,y/U,z/U); o.rotation_euler=(math.radians(90),0,0); o.visible_shadow=False; c.objects.link(o)
    if turn: face(o)
    if board:
        bpy.context.view_layer.update(); w=o.dimensions[0]*U/2+size*.35; me=bpy.data.meshes.new('Board'); q=size/U
        me.from_pydata([(-w/U,-.42*q,-.04*q),(w/U,-.42*q,-.04*q),(w/U,1.0*q,-.04*q),(-w/U,1.0*q,-.04*q)],[],[[0,1,2,3]]); me.materials.append(M_pan)
        b=bpy.data.objects.new('Board '+s,me); b.parent=o; b.visible_shadow=False; c.objects.link(b)
def pin(n,x,y,z,h,c):
    V=[(x,y,z)];K=10; R=h*.035
    V+=[(x+math.cos(2*math.pi*i/K)*R,y+math.sin(2*math.pi*i/K)*R,z+h) for i in range(K)]
    o=obj('Pin '+n,V,[[0,1+(i+1)%K,1+i] for i in range(K)]+[list(range(1,K+1))],[M_pin],c); o.visible_shadow=False
def cave(n,x,y):
    e=60; g=np.array([samp(PRE,x+e,y)-samp(PRE,x-e,y),samp(PRE,x,y+e)-samp(PRE,x,y-e)],float); L=np.hypot(*g); up=g/L if L>.5 else np.array([0,1.]); sd=np.array([up[1],-up[0]])
    f=np.array([x,y])-up*6; zb=float(samp(ROAD,*f))-1.5; V=[];F=[];K=14; rg=random.Random(n)
    for j,(dp,ri,ro) in enumerate(((0,9,14),(20,9,15))):
        for i in range(K+1):
            t=math.pi*i/K
            for R in(ri,ro*rg.uniform(.9,1.25)): p=f+sd*math.cos(t)*R+up*dp; V.append((*p,zb+math.sin(t)*R*1.15))
    m=2*(K+1)
    for i in range(K): a=2*i; F+=[[a,a+2,a+3,a+1],[a+1,a+3,a+3+m,a+1+m],[a+2,a,a+m,a+2+m]]
    o=obj(n+' entrance',V,F,[M_rock],cS)
    V=[(*(f+sd*math.cos(math.pi*i/K)*9.2+up*1.5),zb+math.sin(math.pi*i/K)*10.6) for i in range(K+1)]; obj(n+' opening',V,[list(range(K+1))],[M_dark],cS)
    q=f+sd*24-up*3; stupa(n+' stupa',q[0],q[1],9); return up
def buddhas(x,y):
    V,F,MI=[],[],[]; K=8; prof2=[(2.2,0,0),(2.2,.8,0),(1.7,.8,1),(1.25,2.0,1),(.9,3.1,1),(.35,3.4,2),(.62,3.9,2),(.5,4.5,2),(0.02,5.0,2)]
    for a in range(16):
        for b in range(10):
            cx,cy=x+(a-7.5)*9,y+(b-4.5)*9; z=float(samp(ROAD,cx,cy))-.3; o=len(V)
            for R,h,_ in prof2: V+=[(cx+math.cos(2*math.pi*i/K)*R,cy+math.sin(2*math.pi*i/K)*R,z+h) for i in range(K)]
            for j in range(len(prof2)-1): F+=[[o+j*K+i,o+j*K+(i+1)%K,o+(j+1)*K+(i+1)%K,o+(j+1)*K+i] for i in range(K)]; MI+=[prof2[j+1][2]]*K
    obj('Lumbini Buddha statues',V,F,[M_white,mat('Robe',(.45,.10,.03)),mat('Statue skin',(.85,.78,.66))],cS,MI)
def clock(x,y):
    z=float(samp(ROAD,x,y))-1; V,F=[],[]
    def bx(h,z0,z1): box(V,F,[(x-h,y-h),(x+h,y-h),(x+h,y+h),(x-h,y+h)],z1,z0)
    bx(4,z,z+3); bx(2.2,z+3,z+15); bx(2.8,z+15,z+21); o=len(V); V+=[(x-3.2,y-3.2,z+21),(x+3.2,y-3.2,z+21),(x+3.2,y+3.2,z+21),(x-3.2,y+3.2,z+21),(x,y,z+27)]; n=len(F); F+=[[o,o+1,o+4],[o+1,o+2,o+4],[o+2,o+3,o+4],[o+3,o,o+4]]
    MI=[0]*n+[1]*4
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
        o=len(V); V+=[(x+dx*2.9-dy*math.cos(t)*2,y+dy*2.9+dx*math.cos(t)*2,z+18+math.sin(t)*2) for t in np.linspace(0,2*math.pi,16,endpoint=False)]; F.append(list(range(o,o+16))); MI.append(2)
    obj('Hpa-An Clock Tower model',V,F,[M_white,M_gold,mat('Clock face',(.02,.05,.12))],cS,MI)
INFO=[]
for n,la,lo_,k,far in SIGHTS:
    x,y=xy(la,lo_); assert X0<x<X1 and Y0<y<Y1,n; up=None
    if k=='cave': up=cave(n,x,y)
    elif k=='buddhas': buddhas(x,y)
    elif k=='clock': clock(x,y)
    elif k=='stupa': px,py=xy(16.90463,97.75016); stupa('Taung Wine Pagoda',px,py,18)
    z=float(samp(ROAD,x,y)); top=60 if 'Kyauk' in n else 42
    pin(n,x,y,z+top-14,14,cN); label(n,x,y,z+top+2,6,cN)
    if far: pin(n+' far',x,y,z+45,far-45,cF); label(n,x,y,z+far+90,300,cF)
    INFO.append((n,x,y,z,up,k))
print('sights',len(INFO))
x,y=xy(16.8902634,97.6362745); pin('Hpa-An far',x,y,60,700,cF); label('HPA-AN',x,y,880,560,cF)
j=int(np.searchsorted(gy,xy(16.866,LO)[1])); xs=gx[(WM[j])&(gx<xy(LA,97.63)[0])&(gx>xy(LA,97.60)[0])]
if len(xs): label('Thanlwin River',float(np.median(xs)),gy[j],90,300,cL,board=False)
label('Map data (c) OpenStreetMap contributors (ODbL). Heights: Terrain Tiles.',0,Y0-30,-125,330,cL,board=False,turn=False)
for e in els:
    t=e.get('tags',{}); nm=t.get('name:en','')
    if e['type']=='node' and t.get('place')=='village' and nm.isascii() and nm:
        x,y=xy(e['lat'],e['lon'])
        if X0<x<X1 and Y0<y<Y1: label(nm,x,y,float(samp(Z,x,y))+45,130,cV,board=False)
cV.hide_render=True; bpy.context.view_layer.layer_collection.children['Village labels'].hide_viewport=True
cN.hide_render=True; bpy.context.view_layer.layer_collection.children[cN.name].hide_viewport=True
