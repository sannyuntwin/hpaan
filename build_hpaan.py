# Builds a 3D map of Hpa-An. 1 Blender unit = 100 m (scene units show real metres).
import bpy,bmesh,json,sys,os,math,random,numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
ROOT=sys.argv[-1]; random.seed(4)
S,W,N,E=16.790,97.580,16.925,97.700
LA,LO=(S+N)/2,(W+E)/2; KY=110660.0; KX=111320*math.cos(math.radians(LA)); U=100.0
def xy(lat,lon): return ((lon-LO)*KX,(lat-LA)*KY)
X1,Y1=xy(N,E); X0,Y0=-X1,-Y1
els=json.load(open(ROOT+'/mapdata/osm/hpaan_map.json',encoding='utf8'))['elements']
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=U
# ---- heights
rows=[]
for y in range(3705,3709):
    r=[]
    for x in range(6316,6320):
        im=bpy.data.images.load(f'{ROOT}/mapdata/terrain/13_{x}_{y}.png'); im.colorspace_settings.name='Non-Color'
        a=np.empty(262144,np.float32); im.pixels.foreach_get(a); a=np.rint(a.reshape(256,256,4)[::-1]*255)
        r.append(a[...,0]*256+a[...,1]+a[...,2]/256-32768); bpy.data.images.remove(im)
    rows.append(np.hstack(r))
H=np.vstack(rows)
def bil(A,fy,fx):
    fy=np.clip(fy,0,A.shape[0]-1.001); fx=np.clip(fx,0,A.shape[1]-1.001)
    j=fy.astype(int); i=fx.astype(int); v=fy-j; u=fx-i
    return (A[j,i]*(1-u)+A[j,i+1]*u)*(1-v)+(A[j+1,i]*(1-u)+A[j+1,i+1]*u)*v
NX,NY=540,630
gx=np.linspace(X0,X1,NX); gy=np.linspace(Y0,Y1,NY); GX,GY=np.meshgrid(gx,gy)
lon=GX/KX+LO; lat=np.radians(GY/KY+LA)
Z=bil(H,(1-np.arcsinh(np.tan(lat))/math.pi)/2*8192*256-3705*256-.5,(lon+180)/360*8192*256-6316*256-.5)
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
water=[(rings(e),e) for e in els if e.get('tags',{}).get('natural')=='water' or (e['type']!='node' and e.get('tags',{}).get('landuse')=='basin')]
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
    if big and river is not None: lev=river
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
def runs(p,step=18):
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
        V,F,MI=G[g]; n=len(r); q=np.array(r); zz=samp(ROAD,q[:,0],q[:,1]); z0=float(samp(Z,q[:,0],q[:,1]).min())-1.5; z1=float(zz.max())+h; o=len(V); rm=1+random.choices(range(4),(4,5,1,3))[0]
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
    else: stupa(lab,x,y,24 if 'Zwe Ka Bin' in nm else 18 if base is None else 12,base)
print('pagodas',np_)
# ---- labels
M_lab=mat('Label',(.95,.95,.92)); M_lab.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,1,.96,1); M_lab.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.7
def label(s,x,y,z,size,c,rot=(60,0,0)):
    cu=bpy.data.curves.new('Label '+s,'FONT'); cu.body=s; cu.align_x='CENTER'; cu.size=size/U; cu.extrude=size/U*.02; cu.materials.append(M_lab)
    o=bpy.data.objects.new('Label '+s,cu); o.location=(x/U,y/U,z/U); o.rotation_euler=[math.radians(a) for a in rot]; o.visible_shadow=False; c.objects.link(o)
x,y=xy(16.8902634,97.6362745); label('Hpa-An',x,y,130,480,cL)
x,y=xy(16.8245085,97.6683928); label('Mount Zwegabin',x,y,float(samp(Z,x,y))+90,420,cL)
x,y=xy(16.8183061,97.6406921); label('Kyauk Ka Lat',x,y,90,260,cL)
j=int(np.searchsorted(gy,xy(16.862,LO)[1])); xs=gx[(WM[j])&(gx<xy(LA,97.63)[0])]
if len(xs): label('Thanlwin River',float(np.median(xs)),gy[j],60,300,cL)
label('Map data (c) OpenStreetMap contributors (ODbL). Heights: Terrain Tiles.',0,Y0-20,-110,170,cL,(90,0,0))
for e in els:
    t=e.get('tags',{}); nm=t.get('name:en','')
    if e['type']=='node' and t.get('place')=='village' and nm.isascii() and nm:
        x,y=xy(e['lat'],e['lon'])
        if X0<x<X1 and Y0<y<Y1: label(nm,x,y,float(samp(Z,x,y))+45,130,cV)
cV.hide_render=True; bpy.context.view_layer.layer_collection.children['Village labels'].hide_viewport=True
# ---- light, sky, cameras
su=bpy.data.lights.new('Sun','SUN'); su.energy=5.0; su.angle=.02; su.color=(1,.93,.82); so=bpy.data.objects.new('Sun',su); so.rotation_euler=(math.radians(52),0,math.radians(-112)); sc.collection.objects.link(so)
wo=bpy.data.worlds.new('Sky'); sc.world=wo; wo.use_nodes=True; bg=wo.node_tree.nodes.get('Background') or wo.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.55,.72,.92,1); bg.inputs[1].default_value=.6
def cam(n,p,t,lens):
    c=bpy.data.cameras.new(n); c.lens=lens; c.clip_start=.3; c.clip_end=2000; o=bpy.data.objects.new(n,c); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); return o
def gp(la,lo,h): x,y=xy(la,lo); return (x/U,y/U,h/U)
cams=[cam('Overview',(-42,-235,170),(0,-4,0),42),cam('Town and mountain',gp(16.913,97.612,1100),gp(16.862,97.645,60),32),cam('Town close-up',gp(16.8995,97.6275,330),gp(16.889,97.6355,0),35),cam('Kyauk Ka Lat',gp(16.8163,97.6382,75),gp(16.8183,97.6407,22),35)]
sc.camera=cams[0]
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items else sc.render.engine
sc.render.resolution_x,sc.render.resolution_y=1600,900; sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Medium High Contrast'
except TypeError: pass
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active; sp.shading.type='MATERIAL'; sp.clip_start=.1; sp.clip_end=3000
            if sp.region_3d: sp.region_3d.view_perspective='CAMERA'
j,i=np.unravel_index(Z.argmax(),Z.shape); print('highest ground m',round(float(Z.max())),'at',gy[j]/KY+LA,gx[i]/KX+LO)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/Hpa-An_3D_map.blend')
for i,c in enumerate(cams):
    sc.camera=c; cL.hide_render=(i>0); sc.render.filepath=f'{ROOT}/preview_{i+1}.png'; bpy.ops.render.render(write_still=True)
print('objects',len(bpy.data.objects),'engine',sc.render.engine)
