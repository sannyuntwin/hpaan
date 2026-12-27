# Builds a 3D map of Hpa-An. 1 Blender unit = 100 m (scene units show real metres).
import bpy,bmesh,json,sys,os,math,random,numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
ROOT=sys.argv[-1]; random.seed(4)
S,W,N,E=16.725,97.485,16.985,97.765
LA,LO=(S+N)/2,(W+E)/2; KY=110660.0; KX=111320*math.cos(math.radians(LA)); U=100.0
def xy(lat,lon): return ((lon-LO)*KX,(lat-LA)*KY)
X1,Y1=xy(N,E); X0,Y0=-X1,-Y1
els=list({(e['type'],e['id']):e for p in 'ab' for e in json.load(open(f'{ROOT}/mapdata/osm/part_{p}.json',encoding='utf8'))['elements']}.values())
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=U
# ---- heights
rows=[]
for y in range(3703,3710):
    r=[]
    for x in range(6314,6321):
        im=bpy.data.images.load(f'{ROOT}/mapdata/terrain/13_{x}_{y}.png'); im.colorspace_settings.name='Non-Color'
        a=np.empty(262144,np.float32); im.pixels.foreach_get(a); a=np.rint(a.reshape(256,256,4)[::-1]*255)
        r.append(a[...,0]*256+a[...,1]+a[...,2]/256-32768); bpy.data.images.remove(im)
    rows.append(np.hstack(r))
H=np.vstack(rows)
def bil(A,fy,fx):
    fy=np.clip(fy,0,A.shape[0]-1.001); fx=np.clip(fx,0,A.shape[1]-1.001)
    j=fy.astype(int); i=fx.astype(int); v=fy-j; u=fx-i
    return (A[j,i]*(1-u)+A[j,i+1]*u)*(1-v)+(A[j+1,i]*(1-u)+A[j+1,i+1]*u)*v
NX,NY=960,930
gx=np.linspace(X0,X1,NX); gy=np.linspace(Y0,Y1,NY); GX,GY=np.meshgrid(gx,gy)
lon=GX/KX+LO; lat=np.radians(GY/KY+LA)
Z=bil(H,(1-np.arcsinh(np.tan(lat))/math.pi)/2*8192*256-3703*256-.5,(lon+180)/360*8192*256-6314*256-.5)
def blur(A,n):
    for _ in range(n):
        P=np.pad(A,1,mode='edge'); A=(P[1:-1,1:-1]*4+P[:-2,1:-1]+P[2:,1:-1]+P[1:-1,:-2]+P[1:-1,2:])/8
    return A
def slope(A): g=np.gradient(A,gy,gx); return np.hypot(g[0],g[1])
B=blur(Z,10); w=np.clip((slope(B)-.06)/.15,0,1); w=blur(w,3); Z=np.maximum(B*(1-w)+Z*w,2.0); PRE=Z.copy()
def samp(A,x,y): return bil(A,(np.asarray(y,float)-Y0)/(Y1-Y0)*(NY-1),(np.asarray(x,float)-X0)/(X1-X0)*(NX-1))
def mask(rings):
    m=np.zeros((NY,NX),bool)
    for r in rings:
        r=np.asarray(r); lo,hi=r.min(0),r.max(0)
        i0,i1=np.searchsorted(gx,[lo[0],hi[0]]); j0,j1=np.searchsorted(gy,[lo[1],hi[1]])
        if i0>=i1 or j0>=j1: continue
        px,py=GX[j0:j1,i0:i1],GY[j0:j1,i0:i1]; q=np.zeros(px.shape,bool)
        for (ax,ay),(bx,by) in zip(r,np.roll(r,-1,0)):
            if ay!=by: q^=((ay>py)!=(by>py))&(px<(bx-ax)*(py-ay)/(by-ay)+ax)
        m[j0:j1,i0:i1]^=q
    return m
def pts(g): return [xy(p['lat'],p['lon']) for p in g if p]
def rings(e):
    if e['type']=='way':
        g=pts(e['geometry']); return [g[:-1]] if len(g)>3 and g[0]==g[-1] else []
    out=[]
    for role in('outer','inner'):
        seg=[pts(m['geometry']) for m in e['members'] if m['type']=='way' and (m['role'] or 'outer')==role]
        while seg:
            c=seg.pop(0); hit=True
            while c[0]!=c[-1] and hit:
                hit=False
                for k,s in enumerate(seg):
                    if s[0]==c[-1]: c+=s[1:]
                    elif s[-1]==c[-1]: c+=s[::-1][1:]
                    else: continue
                    seg.pop(k); hit=True; break
            if c[0]!=c[-1]: print('open ring closed',e['id'],role,len(c))
            else: c=c[:-1]
            if len(c)>2: out.append(c)
    return out
def area(r): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]+r[:1]))/2
# ---- blender helpers
def mat(n,c,rough=.8,metal=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    m.diffuse_color=(*c,1); return m
def coll(n): c=bpy.data.collections.new(n); sc.collection.children.link(c); return c
def obj(n,v,f,mats,c,mi=None,smooth=False):
    me=bpy.data.meshes.new(n); a=np.asarray(v,float)/U; me.from_pydata(a.tolist(),[],f)
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',mi)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update(); o=bpy.data.objects.new(n,me); c.objects.link(o); return o
cT,cW,cR,cB,cP,cL,cV=[coll(n) for n in('Terrain','Water','Roads','Buildings','Pagodas','Labels','Village labels')]
M_water=mat('Water',(.035,.17,.27),.18); M_gold=mat('Gold',(.9,.55,.09),.3,.6); M_white=mat('Whitewash',(.85,.83,.78)); M_rock=mat('Limestone',(.23,.22,.19))
# ---- water
wv,wf=[],[]; river=None; WM=np.zeros((NY,NX),bool); LEV=np.full((NY,NX),1e9)
water=[(rings(e),e) for e in els if e.get('tags',{}).get('natural')=='water' or (e['type']!='node' and e.get('tags',{}).get('landuse')=='basin') or (e['type']=='way' and e.get('tags',{}).get('leisure')=='swimming_pool')]
water=[(r,e) for r,e in water if r]; water.sort(key=lambda t:-abs(area(t[0][0])))
def tess(rs,z):
    fl=[p for r in rs for p in r]; tr=tessellate_polygon([[Vector((*p,0)) for p in r] for r in rs])
    bm=bmesh.new(); vs=[bm.verts.new((p[0],p[1],z)) for p in fl]
    for t in tr:
        try: bm.faces.new([vs[i] for i in t])
        except ValueError: pass
    for co,no in(((X0,0,0),(-1,0,0)),((X1,0,0),(1,0,0)),((0,Y0,0),(0,-1,0)),((0,Y1,0),(0,1,0))):
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    for f in bm.faces:
        if f.normal.z<0: f.normal_flip()
    bm.verts.index_update(); v=[tuple(x.co) for x in bm.verts]; f=[[q.index for q in x.verts] for x in bm.faces]
    ar=sum(x.calc_area() for x in bm.faces); bm.free(); return v,f,ar
ta=ma=0
for rs,e in water:
    b=np.array([p for r in rs for p in r]); b=b[(b[:,0]>X0)&(b[:,0]<X1)&(b[:,1]>Y0)&(b[:,1]<Y1)]
    if len(b)<3: continue
    big=abs(area(rs[0]))>2e6
    lev=float(np.percentile(samp(PRE,b[:,0],b[:,1]),25 if big else 10))-.3
    if big: print('big water',e['id'],e['tags'].get('water'),round(lev,1))
    if big and river is not None and abs(lev-river)<4: lev=river
    if big and river is None: river=lev
    v,f,ar=tess(rs,lev); o=len(wv); wv+=v; wf+=[[i+o for i in t] for t in f]
    m=mask(rs); ta+=ar; ma+=m.sum()*(gx[1]-gx[0])*(gy[1]-gy[0]); 
    d=m.copy(); d[1:]|=m[:-1]; d[:-1]|=m[1:]; d[:,1:]|=d[:,:-1]; d[:,:-1]|=d[:,1:]
    if not m.any():   # pond smaller than a grid cell: lower nearest vertices
        for x,y in b: 
            i=int(round((x-X0)/(X1-X0)*(NX-1))); j=int(round((y-Y0)/(Y1-Y0)*(NY-1))); d[j,i]=True
    WM|=m; LEV[d]=np.minimum(LEV[d],lev)
Z=np.where(LEV<1e8,np.minimum(Z,np.where(WM,LEV-2,LEV-.3)),Z)
print('water area km2: mesh',round(ta/1e6,2),'mask',round(ma/1e6,2),'river level',river)
obj('River, lakes and ponds',wv,wf,[M_water],cW)
# ---- terrain colours
sl=slope(PRE); rng=np.random.default_rng(3); noise=blur(rng.random((NY,NX)),12); noise=(noise-.5)*14; fine=blur(rng.random((NY,NX)),2)-.5
C=np.zeros((NY,NX,4),np.float32); C[...,3]=1
def put(m,c,k=1): m=np.asarray(m,float)[...,None]*k; C[...,:3]=C[...,:3]*(1-m)+np.array(c)*m
put(np.ones((NY,NX)),(.20,.27,.085)); put(np.clip(noise+.4,0,1),(.29,.30,.11),.18)
colors={'residential':(.27,.25,.16),'farmland':(.30,.33,.10),'forest':(.05,.13,.035),'wood':(.05,.13,.035),'orchard':(.11,.20,.05),'industrial':(.30,.28,.25),'quarry':(.42,.38,.31),'religious':(.33,.28,.17),'park':(.13,.30,.08),'golf_course':(.13,.32,.08),'pitch':(.15,.33,.09),'wetland':(.13,.22,.13),'commercial':(.31,.27,.21)}
for e in els:
    t=e.get('tags',{}); k=next((t[q] for q in('landuse','natural','leisure') if t.get(q) in colors),None)
    if k and e['type']!='node': put(blur(mask(rings(e)).astype(float),1),colors[k],.8)
put(np.clip((PRE-32)/40,0,1),(.045,.125,.03)); put(np.clip((sl-.75)/.5,0,1),(.24,.23,.19),.9)
C[...,:3]*=(1+.05*np.clip(noise,-1,1)+.35*fine)[...,None]; put(WM,(.12,.13,.09))
v=np.stack([GX,GY,Z],-1).reshape(-1,3); I=np.arange(NX*NY).reshape(NY,NX)
f=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4).tolist()
M_ter=mat('Ground',(.2,.27,.09),.95); nt=M_ter.node_tree; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='GroundColour'; nt.links.new(at.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
ter=obj('Ground',v,f,[M_ter],cT,smooth=True); ca=ter.data.color_attributes.new('GroundColour','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',C.reshape(-1))
edge=np.concatenate([I[0,:],I[1:,-1],I[-1,-2::-1],I[-2:0:-1,0]]); ev=v[edge]; n=len(ev); lo=ev.copy(); lo[:,2]=-150
obj('Base',np.vstack([ev,lo]),[[i,i+n,(i+1)%n+n,(i+1)%n] for i in range(n)]+[list(range(2*n-1,n-1,-1))],[mat('Base',(.16,.13,.10))],cT)
# ---- roads and streams
def runs(p,step=22):
    out,cur=[],[]
    for k in range(len(p)-1):
        a,b=np.array(p[k]),np.array(p[k+1]); c=max(1,int(np.hypot(*(b-a))/step))
        for q in range(c+(k==len(p)-2)):
            s=a+(b-a)*q/c
            if X0<s[0]<X1 and Y0<s[1]<Y1:
                if not cur or np.hypot(*(s-cur[-1]))>.05: cur.append(s)
            else:
                if len(cur)>1: out.append(np.array(cur))
                cur=[]
    if len(cur)>1: out.append(np.array(cur))
    return out
def ribbon(p,wd):
    d=np.gradient(p,axis=0); d/=np.maximum(np.hypot(d[:,0],d[:,1]),1e-6)[:,None]; nn=np.stack([-d[:,1],d[:,0]],1)*wd/2; return p+nn,p-nn
ROAD=np.maximum(PRE,Z)
cls={'Main roads':(('trunk','primary','secondary','trunk_link','primary_link'),13,(.50,.33,.13),1.5),'Connecting roads':(('tertiary','tertiary_link','unclassified'),8,(.40,.37,.31),1.2),'Streets':(('residential','service','living_street'),5,(.36,.34,.30),1.0),'Tracks and paths':(('track','path','footway','steps'),2.6,(.34,.24,.13),.9)}
bv,bf=[],[]; nb=0
def box(V,F,quad,top,bot):
    o=len(V); V+=[(x,y,bot) for x,y in quad]+[(x,y,top) for x,y in quad]
    F+=[[o,o+1,o+5,o+4],[o+1,o+2,o+6,o+5],[o+2,o+3,o+7,o+6],[o+3,o,o+4,o+7],[o+4,o+5,o+6,o+7]]
for name,(ks,wd,c,off) in cls.items():
    V,F=[],[]
    for e in els:
        t=e.get('tags',{})
        if e['type']!='way' or t.get('highway') not in ks: continue
        for p in runs(pts(e['geometry'])):
            l,r=ribbon(p,wd); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
            if t.get('bridge') not in(None,'no'):
                a,b=samp(ROAD,*p[0]),samp(ROAD,*p[-1]); u=s/s[-1]; z=a+(b-a)*u+off+((9 if wd>=8 else 1.5)*np.sin(math.pi*u)**.6 if s[-1]>150 else .4); zl=zr=z; nb+=1
                th=2.2 if s[-1]>150 else .8
                for k in range(len(p)-1):
                    o=len(bv); bv+=[(*l[k],z[k]-.1),(*r[k],z[k]-.1),(*r[k+1],z[k+1]-.1),(*l[k+1],z[k+1]-.1)]; bv+=[(x,y,h-th) for x,y,h in bv[o:o+4]]
                    bf+=[[o,o+3,o+7,o+4],[o+1,o+5,o+6,o+2],[o+4,o+7,o+6,o+5]]
                if s[-1]>150:
                    for q in np.arange(45,s[-1]-20,45):
                        k=int(np.argmin(abs(s-q))); d=(p[min(k+1,len(p)-1)]-p[k-1]); d/=np.hypot(*d); m=np.array([-d[1],d[0]])*wd*.4; d=d*1.5
                        box(bv,bf,[p[k]-d+m,p[k]-d-m,p[k]+d-m,p[k]+d+m],z[k]-th,float(samp(Z,*p[k]))-4)
            else: zl=samp(ROAD,l[:,0],l[:,1])+off; zr=samp(ROAD,r[:,0],r[:,1])+off
            o=len(V)
            for k in range(len(p)): V+=[(*l[k],zl[k]),(*r[k],zr[k])]
            F+=[[o+2*k,o+2*k+1,o+2*k+3,o+2*k+2] for k in range(len(p)-1)]
    obj(name,V,F,[mat(name,c)],cR)
if bv: obj('Bridges',bv,bf,[mat('Concrete',(.45,.44,.41))],cR)
V,F=[],[]
for e in els:
    k=e.get('tags',{}).get('waterway')
    if e['type']!='way' or k not in('river','stream','canal','ditch','drain') or e['tags'].get('tunnel'): continue
    for p in runs(pts(e['geometry'])):
        l,r=ribbon(p,{'river':14,'stream':6,'canal':7}.get(k,3)); z=samp(Z,p[:,0],p[:,1])+.6; keep=samp(WM.astype(float),p[:,0],p[:,1])<.5; o=len(V)
        for q in range(len(p)): V+=[(*l[q],max(z[q],float(samp(Z,*l[q]))+.4)),(*r[q],max(z[q],float(samp(Z,*r[q]))+.4))]
        F+=[[o+2*q,o+2*q+1,o+2*q+3,o+2*q+2] for q in range(len(p)-1) if keep[q] and keep[q+1]]
obj('Streams and canals',V,F,[M_water],cW)
# ---- buildings
walls=mat('Walls',(.62,.57,.48)); roofs=[mat('Roof rust',(.36,.13,.07)),mat('Roof tin',(.42,.44,.45)),mat('Roof green',(.12,.25,.18)),mat('Roof brown',(.27,.17,.11))]
G={k:([],[],[]) for k in('Homes and small buildings','Larger buildings','Hospitals','Religious buildings')}; cnt=0; TOPS=[]
for e in els:
    t=e.get('tags',{}); b=t.get('building')
    if not b or e['type']=='node': continue
    for r in rings(e)[:1]:
        if not all(X0<x<X1 and Y0<y<Y1 for x,y in r): continue
        a=area(r)
        if a<0: r=r[::-1]; a=-a
        if a<4: continue
        try: h=float(t['building:levels'])*3.2
        except(KeyError,ValueError): h=(3.0 if a<60 else 4.0 if a<200 else 6.0 if a<600 else 8.0)*random.uniform(.88,1.15)
        g='Hospitals' if b=='hospital' or t.get('amenity')=='hospital' else 'Religious buildings' if b in('temple','pagoda','mosque','church','monastery') or t.get('amenity')=='place_of_worship' else 'Larger buildings' if a>=400 else 'Homes and small buildings'
        V,F,MI=G[g]; n=len(r); q=np.array(r); zz=samp(ROAD,q[:,0],q[:,1]); z0=float(samp(Z,q[:,0],q[:,1]).min())-1.5; z1=max(float(zz.mean())+h,float(zz.max())+1.5); o=len(V); rm=1+random.choices(range(4),(4,5,1,3))[0]
        V+=[(x,y,z0) for x,y in r]+[(x,y,z1) for x,y in r]; F+=[[o+i,o+(i+1)%n,o+n+(i+1)%n,o+n+i] for i in range(n)]; MI+=[0]*n
        if n==4 and a<900:
            L=[np.hypot(*(q[(i+1)%4]-q[i])) for i in range(4)]; k=0 if L[0]+L[2]<=L[1]+L[3] else 1   # k = first short side
            m1=(q[k]+q[k+1])/2; m2=(q[(k+2)%4]+q[(k+3)%4])/2; sh=(L[k]+L[k+2])/2; ln=max(np.hypot(*(m2-m1)),.1); ins=min(.3*sh/ln,.45); rz=z1+min(.32*sh,4)
            V+=[(*(m1+(m2-m1)*ins),rz),(*(m2-(m2-m1)*ins),rz)]; A,B2=o+8,o+9; T=[o+4+(k+i)%4 for i in range(4)]
            F+=[[T[0],T[1],A],[T[1],T[2],B2,A],[T[2],T[3],B2],[T[3],T[0],A,B2]]; MI+=[rm]*4
        else: F.append(list(range(o+n,o+2*n))); MI.append(rm if a<400 else 2)
        cnt+=1; TOPS.append((q,q.min(0),q.max(0),max(p[2] for p in V[o:])))
for k,(V,F,MI) in G.items():
    if V: obj(k,V,F,[walls]+roofs,cB,MI)
print('buildings',cnt,'bridges',nb)
# ---- pagodas (stylised)
prof=[(1.0,0),(1.0,.10),(.82,.10),(.82,.2),(.64,.2),(.62,.32),(.5,.46),(.3,.58),(.17,.68),(.12,.8),(.05,.93),(0,1)]
def stupa(n,x,y,h,z=None):
    z=float(samp(ROAD,x,y))-1 if z is None else z; V=[];F=[];K=20
    for r,q in prof: V+=[(x+math.cos(2*math.pi*i/K)*r*h*.42,y+math.sin(2*math.pi*i/K)*r*h*.42,z+q*h) for i in range(K)]
    for j in range(len(prof)-1): F+=[[j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i] for i in range(K)]
    obj(n,V,F,[M_white,M_gold],cP,[0 if j<4 else 1 for j in range(len(prof)-1) for _ in range(K)]); return z+h
np_=0
for e in els:
    t=e.get('tags',{}); nm=t.get('name:en') or t.get('name','')
    if e['type']!='node' or not(t.get('building')=='pagoda' or (t.get('amenity')=='place_of_worship' and ('Pagoda' in nm or t.get('religion')=='buddhist'))): continue
    x,y=xy(e['lat'],e['lon'])
    if not(X0<x<X1 and Y0<y<Y1): continue
    base=None
    for q,a,b,tp in TOPS:
        if a[0]<=x<=b[0] and a[1]<=y<=b[1]:
            c=False
            for (ax,ay),(bx,by) in zip(q,np.roll(q,-1,0)):
                if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax: c=not c
            if c: base=max(base or -99,tp-.6)
    np_+=1; lab=nm if nm.isascii() and nm else f'Pagoda {np_}'
    if 'Kyauk Ka Lat' in nm:   # famous rock pinnacle: too thin for the height data, so modelled by hand
        zb=float(samp(Z,x,y))-3; V=[];F=[];K=24; R=[(17,0),(13,5),(8.5,11),(7,18),(8.5,25),(10,31),(8,36),(5,38)]
        for j,(r,h) in enumerate(R): V+=[(x+math.cos(2*math.pi*i/K)*r*(1+.16*math.sin(i*2.1+j)),y+math.sin(2*math.pi*i/K)*r*(1+.16*math.cos(i*1.7+j*1.3)),zb+h) for i in range(K)]
        for j in range(len(R)-1): F+=[[j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i] for i in range(K)]
        F.append(list(range((len(R)-1)*K,len(R)*K))); obj('Kyauk Ka Lat rock',V,F,[M_rock],cP); stupa(lab,x,y,10,zb+37.5)
    else: stupa(lab,x,y,26 if 'Zwe Ka Bin' in nm or 'Shweyinhmyaw' in nm else 18 if base is None else 12,base)
print('pagodas',np_)
# ---- sights: name, lat, lon, kind, sign height in the far view (None = close view only)
SIGHTS=[('Shweyinhmyaw Pagoda',16.89394,97.63116,'pin',None),('Hpa-An Clock Tower',16.88901,97.63445,'clock',None),('Myo Ma Market',16.89157,97.63500,'pin',None),
('Morning Market',16.89438,97.63485,'pin',None),('Night Market',16.89110,97.62941,'pin',None),('Kan Thar Yar Lake',16.87998,97.63455,'pin',None),('Kan Thar Yar Bridge',16.87698,97.63891,'pin',None),
('Kayin State Cultural Museum',16.87990,97.63066,'pin',None),('Hpa-An River View Point',16.88479,97.62527,'pin',None),('Hpar Me Taung Pagoda',16.87919,97.62121,'pin',None),
('Hpa-Pu Hill',16.90878,97.62594,'pin',350),('Kyar Inn Pagoda',16.85730,97.65647,'pin',350),('Bat Cave',16.84870,97.61095,'cave',350),
('Mount Zwegabin',16.82413,97.66830,'pin',500),('Kyauk Ka Lat Pagoda',16.81831,97.64069,'pin',350),('Chan Thar Gyi Temple',16.81651,97.64120,'pin',None),('Chit Thu Myaing Resort',16.80861,97.64797,'pin',300),
('Lumbini Garden',16.80808,97.67352,'buddhas',300),('Kawgun Cave',16.82313,97.58568,'cave',350),('Shwe Kyar Pwint Cave',16.81275,97.58615,'cave',300),('Yathaypyan Cave',16.83516,97.57020,'cave',500),
('Kaw Ka Taung Cave',16.82827,97.70594,'cave',300),('Lakkana Village',16.83035,97.71332,'pin',1150),('Yae Ta Khon Pool',16.78984,97.68716,'pin',300),('Buddha Valley',16.77558,97.70089,'pin',300),
('Saddan Cave',16.74006,97.71836,'cave',350),('Saddan Cave (boat side)',16.74341,97.71521,'cave',None),('Mount Taung Wine',16.90529,97.75031,'stupa',500),('Eait Hsar Tha Ya Cave',16.90327,97.75715,'cave',None),('Bayin Nyi Cave',16.97124,97.49397,'cave',400)]
cS,cF,cT2,cN=coll('Sight models'),coll('Sight signs - far view'),coll('Sight signs - town view'),coll('Sight signs - close view')
def emat(n,c,e): m=mat(n,c); q=m.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(*c,1); q.inputs['Emission Strength'].default_value=e; return m
M_txt=emat('Sign text',(1,1,.95),1.0); M_pan=emat('Sign board',(.015,.035,.08),.2); M_pin=emat('Sign pin',(.75,.04,.03),.5); M_dark=mat('Cave dark',(.004,.004,.005),1)
DIR=bpy.data.objects.new('Sign direction',None); DIR.empty_display_size=.01; sc.collection.objects.link(DIR)
def face(o):   # signs copy the direction of the current tour camera
    k=o.constraints.new('COPY_ROTATION'); k.target=DIR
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
    V,F,MI=[],[],[]; K=8; prof2=[(2.6,0,0),(2.6,.25,0),(2.4,.3,1),(2.3,.9,1),(1.15,1.15,1),(1.3,2.4,1),(1.05,2.85,1),(.4,3.0,2),(.78,3.5,2),(.7,4.0,2),(.35,4.4,3),(.02,4.8,3)]
    for a in range(16):
        for b in range(10):
            cx,cy=x+(a-7.5)*9,y+(b-4.5)*9; z=float(samp(ROAD,cx,cy))-.3; o=len(V)
            for R,h,_ in prof2: V+=[(cx+math.cos(2*math.pi*i/K)*R,cy+math.sin(2*math.pi*i/K)*R,z+h) for i in range(K)]
            for j in range(len(prof2)-1): F+=[[o+j*K+i,o+j*K+(i+1)%K,o+(j+1)*K+(i+1)%K,o+(j+1)*K+i] for i in range(K)]; MI+=[prof2[j+1][2]]*K
    obj('Lumbini Buddha statues',V,F,[M_white,mat('Robe',(.16,.03,.02)),mat('Statue skin',(.80,.52,.16)),mat('Statue hair',(.03,.025,.02))],cS,MI)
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
    if 16.875<la<16.896: pin(n+' town',x,y,z+15,75,cT2); label(n,x,y,z+97,30,cT2)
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
# ---- light, sky, cameras
su=bpy.data.lights.new('Sun','SUN'); su.energy=5.0; su.angle=.02; su.color=(1,.93,.82); so=bpy.data.objects.new('Sun',su); so.rotation_euler=(math.radians(52),0,math.radians(-112)); sc.collection.objects.link(so)
wo=bpy.data.worlds.new('Sky'); sc.world=wo; wo.use_nodes=True; bg=wo.node_tree.nodes.get('Background') or wo.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.55,.72,.92,1); bg.inputs[1].default_value=.6
def cam(n,p,t,lens):
    c=bpy.data.cameras.new(n); c.lens=lens; c.clip_start=.3; c.clip_end=2000; o=bpy.data.objects.new(n,c); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); return o
def gp(la,lo,h): x,y=xy(la,lo); return (x/U,y/U,h/U)
cams=[cam('Overview',(-70,-520,400),(0,-8,0),54),cam('Town and mountain',gp(16.913,97.612,1100),gp(16.862,97.645,60),32),cam('Town sights',gp(16.8655,97.6235,760),gp(16.8845,97.6305,0),25)]
cams[0].data.clip_start=5
for n,x,y,z,up,k in INFO:
    d=np.array([-.35,-.94]) if up is None else -up; hill=n in('Mount Zwegabin','Mount Taung Wine','Hpa-Pu Hill','Kyar Inn Pagoda'); D=330 if hill else 130 if k in('cave','clock') else 190
    p=np.array([x,y])+d*D; h=max(z+D*.38,float(samp(ROAD,*p))+D*.3)
    for u in np.linspace(.1,.9,17):   # raise the camera until nothing on the ground blocks it
        q=p+(np.array([x,y])-p)*u; g=float(samp(ROAD,*q))+6; h=max(h,(g-(z+15)*u)/(1-u))
    cams.append(cam('Sight - '+n,(p[0]/U,p[1]/U,h/U),(x/U,y/U,(z+(28 if 'Kyauk' in n else 18))/U),35))
for c in cams[3:]: c.data.clip_start=.1
def key(o,path,fr,val,idx=-1):
    if idx>=0: getattr(o,path)[idx]=val
    else: setattr(o,path,val)
    o.keyframe_insert(path,index=idx,frame=fr)
bpy.context.preferences.edit.keyframe_new_interpolation_type='CONSTANT'
for i,c in enumerate(cams):
    m=sc.timeline_markers.new(c.name.replace('Sight - ',''),frame=i+1); m.camera=c
    for ax in range(3): key(DIR,'rotation_euler',i+1,c.rotation_euler[ax],ax)
for co,vis in((cF,[1,0,0,0]),(cL,[1,0,0,0]),(cT2,[0,1,1,0]),(cN,[0,0,0,1])):
    for o in co.objects:
        for q in(0,1,3):
            for pa in('hide_render','hide_viewport'): key(o,pa,q+1,not vis[q])
sc.frame_start,sc.frame_end=1,len(cams); sc.render.fps=1; sc.frame_set(1)
sc.camera=cams[0]
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items else sc.render.engine
sc.render.resolution_x,sc.render.resolution_y=1600,900; sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Medium High Contrast'
except TypeError: pass
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active; sp.shading.type='MATERIAL'; sp.clip_start=.1; sp.clip_end=5000
            if sp.region_3d: sp.region_3d.view_perspective='CAMERA'
j,i=np.unravel_index(Z.argmax(),Z.shape); print('highest ground m',round(float(Z.max())),'at',gy[j]/KY+LA,gx[i]/KX+LO)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/Hpa-An_3D_map_with_sights.blend',compress=True)
print('objects',len(bpy.data.objects),'cams',len(cams),'marker cams',sum(m.camera is not None for m in sc.timeline_markers))
