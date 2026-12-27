# Real positions of buildings and trees for the game. Reads mapdata/osm and mapdata/real (see get_real_positions.ps1),
# writes game/areas.bin. Needs: pip install numpy shapely rasterio
import json,math,random,struct,sys,gzip
import numpy as np, rasterio
from rasterio.windows import from_bounds
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely import STRtree,affinity,make_valid
ROOT=sys.argv[1] if len(sys.argv)>1 else '.'; REAL=sys.argv[2] if len(sys.argv)>2 else ROOT+'/mapdata/real'; OUT=sys.argv[3] if len(sys.argv)>3 else ROOT+'/game/areas.bin'
random.seed(5); KX,KY=106536.0,110660.0; X=lambda lo:(lo-97.64)*KX; Z=lambda la:-(la-16.8575)*KY
seen={}
for f in ('hpaan_map','part_a','part_b'):
    for e in json.load(open(f'{ROOT}/mapdata/osm/{f}.json',encoding='utf8')).get('elements',[]): seen[(e['type'],e['id'])]=e
P=lambda q:(X(q['lon']),Z(q['lat']))
def rings(e):
    if e.get('geometry'): return [[P(q) for q in e['geometry']]]
    return [[P(q) for q in m['geometry']] for m in e.get('members',[]) if m.get('geometry') and m.get('role')!='inner']
def poly(r):
    try:
        p=Polygon(r); p=p if p.is_valid else p.buffer(0); return p if p.area>1 else None
    except Exception: return None
osm=[];home=[];no=[];roads=[];rw=[];rh=[]
WD={'trunk':5.5,'primary':5.5,'secondary':5.5,'trunk_link':5.5,'primary_link':5.5,'tertiary':3.75,'tertiary_link':3.75,'unclassified':3.75,'residential':2.75,'service':2.75,'living_street':2.75,'track':1.8,'path':1.1,'footway':1.1,'steps':1.1}
for e in seen.values():
    t=e.get('tags',{}); h=t.get('highway')
    if t.get('building'): osm+=[p for r in rings(e) if len(r)>3 for p in [poly(r)] if p]
    elif h in WD and e.get('geometry') and len(e['geometry'])>1: roads.append(LineString([P(q) for q in e['geometry']])); rw.append(WD[h]); rh.append(h)
    elif t.get('landuse')=='residential' and t.get('amenity')!='prison': home+=[p for r in rings(e) if len(r)>3 for p in [poly(r)] if p]
    elif t.get('landuse') in('military','religious','basin','education','cemetery') or t.get('natural')=='water' or t.get('leisure') or t.get('aeroway') or t.get('amenity')=='prison':
        no+=[p for r in rings(e) if len(r)>3 and r[0]==r[-1] for p in [poly(r)] if p]
rect=lambda a,b,c,d:box(a,c,b,d)
EAST=[rect(4313,4957,-2490,-1180),rect(4393,4962,-3560,-2720),rect(4318,4751,-2700,-2500)]  # new wards: the building data is older than the houses
own=[rect(4469,4710,-2530,-2210),rect(4328,4469,-2500,-2200),rect(654,1047,-2520,-2080)]    # stadium, its neighbours and the campus are modelled by hand
PN=lambda *l:Polygon([(-262.6+a*6.34,-7655.4+b*6.34) for a,b in l]);PS=lambda *l:Polygon([(1223.2+a*3.52,-307.2+b*3.52) for a,b in l])
water=[LineString([(a[0],a[1]),(b[0],b[1])]).buffer(max(a[2],b[2])*.55+min(a[2],b[2])*.45) for l in json.load(open(ROOT+'/game/creek.json')) for a,b in zip(l,l[1:])]+[Polygon(l).buffer(5) for l,_ in json.load(open(ROOT+'/game/ponds.json'))]
RUN=LineString([(4137,-4625),(3389,-3446)]).buffer(48); water.append(RUN)
# villages under trees, where the building data misses most houses: (area, chance next to the street, chance in the second row)
FILL=[(PS((640,55),(840,75),(1065,125),(1100,260),(1065,420),(1105,560),(1115,700),(1235,832),(1100,790),(1020,735),(900,610),(835,440),(780,290),(640,205)),.8,.5),(PS((1190,90),(1260,60),(1350,340),(1480,370),(1620,440),(1720,560),(1880,740),(1840,760),(1660,600),(1560,480),(1330,400),(1240,260)),.55,.2),(PS((1080,395),(1330,395),(1400,520),(1340,700),(1230,740),(1120,690),(1120,560)),.5,.2),(PS((590,80),(700,120),(700,280),(560,280)),.5,.3),
 (PN((440,60),(520,100),(590,200),(640,300),(640,470),(560,560),(520,660),(440,690),(385,700),(400,560),(440,430)),.55,.25),(PN((640,285),(900,285),(1040,480),(900,480),(860,700),(740,700),(720,480),(640,470)),.7,.45),(PN((915,0),(1200,0),(1200,72),(915,72)),.7,.5),(PN((1145,170),(1258,170),(1258,310),(1145,310)),.6,.3),(PN((1190,310),(1262,310),(1262,500),(1190,480)),.7,.4),(PN((1005,310),(1190,310),(1190,480),(1060,450),(1005,430)),.16,.08),(PN((1000,72),(1235,72),(1235,195),(1000,195)),.08,.03),(PN((1255,295),(1700,295),(1700,335),(1255,335)),.4,.15),(PN((740,690),(1100,690),(1660,590),(1910,580),(1910,620),(1670,640),(1300,800),(1100,827),(740,827)),.55,.2)]
FT=STRtree([f[0] for f in FILL])
# around the sights: more houses on village streets, but only near real ones
SIGHT=[(8250,12850,1900),(74,4337,1700),(3571,5469,1700),(2200,3400,1500),(-5760,4300,1900),(12000,-5200,1900),(-3000,976,1500),(-7300,2473,1900),(-15300,-12600,1500),(7100,3200,1900),(-15560,-12589,1500)]
ds=rasterio.open(REAL+'/landcover.tif'); w=from_bounds(97.483,16.722,97.768,16.99,ds.transform); L=ds.read(1,window=w); T=ds.window_transform(w)
cover=lambda x,z:L[min(L.shape[0]-1,max(0,int((16.8575-z/KY-T.f)/T.e))),min(L.shape[1]-1,max(0,int((x/KX+97.64-T.c)/T.a)))]
RT,OT,WT=STRtree(roads),STRtree(osm),STRtree(water)
def clear_road(p):
    """Our streets are drawn a little wider than the real ones: move a building back a few metres, or make it smaller."""
    q=p
    for k in range(7):
        worst=None
        for i in RT.query(q.buffer(6.2)):
            d=roads[i].distance(q)-rw[i]-.75
            if d<0 and (worst is None or d<worst[0]): worst=(d,i)
        if worst is None: return q
        d,i=worst; c=q.centroid; n=roads[i].interpolate(roads[i].project(c)); dx,dz=c.x-n.x,c.y-n.y; l=math.hypot(dx,dz)
        if l<.5: return None
        if k<4: m=min(-d+.05,2.4); q=affinity.translate(q,dx/l*m,dz/l*m)
        else: q=affinity.scale(q,.82,.82)
        if q.centroid.distance(p.centroid)>5.5 or q.area<11: return None
    return None
real=[];st=dict(osm=0,road=0,site=0)
for l in open(REAL+'/buildings.geojsonl',encoding='utf8'):
    g=json.loads(l)['geometry']; g=g['coordinates'][0] if g['type']=='Polygon' else g['coordinates'][0][0]
    p=poly([(X(a),Z(b)) for a,b,*_ in g])
    if not p or p.geom_type!='Polygon' or p.area<14 or not(-16400<p.centroid.x<13200 and -14000<p.centroid.y<14500): continue
    if any(osm[i].intersection(p).area>.12*min(p.area,osm[i].area) for i in OT.query(p)): st['osm']+=1; continue
    if any(s.intersects(p) for s in own) or any(water[i].intersects(p) for i in WT.query(p)): st['site']+=1; continue
    q=clear_road(p)
    if q is None: st['road']+=1; continue
    real.append(q)
# buildings must not stand in each other after being moved
Tq=STRtree(real); keep=[True]*len(real)
for i,p in enumerate(real):
    if keep[i]:
        for j in Tq.query(p):
            if j!=i and keep[j] and p.intersection(real[j]).area>.25*min(p.area,real[j].area): keep[j if real[j].area<p.area else i]=False
real=[p for p,k in zip(real,keep) if k]; print('real buildings',len(real),'left out: same as OpenStreetMap',st['osm'],', in a road',st['road'],', own sites',st['site'])
# new wards only: houses along the real streets where the pictures of the data are too old
allb=osm+real; AT=STRtree(allb); near=lambda x,z:sum(allb[i].centroid.distance(Point(x,z))<75 for i in AT.query(Point(x,z).buffer(75))); HT,NT=STRtree(home),STRtree(no); added=[]; grid={}
for ln,wd,h in zip(roads,rw,rh):
    big=h in('trunk','primary','secondary')
    if not big and h not in('residential','unclassified','tertiary','living_street','service'): continue
    c=list(ln.coords)
    for a,b in zip(c,c[1:]):
        S=math.hypot(b[0]-a[0],b[1]-a[1])
        if S<9: continue
        ux,uz=(b[0]-a[0])/S,(b[1]-a[1])/S
        for sd,row in((-1,0),(1,0),(-1,1),(1,1)):
            s=3+random.random()*4
            while s<S-4:
                W=random.choice((7,8,8,9,10,11)); D=random.choice((8,9,10,11,12)); o=wd+2+random.random()*2.6+D/2+row*(13+random.random()*2)
                x=a[0]+ux*(s+W/2)-uz*o*sd; z=a[1]+uz*(s+W/2)+ux*o*sd; s+=W+1.8+random.random()*3; pt=Point(x,z)
                east=any(r.contains(pt) for r in EAST)
                f=max((FILL[i][1+row] for i in FT.query(pt) if FILL[i][0].contains(pt)),default=0)
                if not f and not east and h not in('service',) and any(math.hypot(x-a,z-b)<c for a,b,c in SIGHT) and near(x,z)>=3: f=(.5,.22)[row]
                if not(-16400<x<13200 and -14000<z<14500) or big and not f or not(east or f or cover(x,z)==50) or random.random()>(.9 if east and not row else .6 if east else f or (.55 if not row else .25)): continue
                if any(s_.contains(pt) for s_ in own) or any(no[i].contains(pt) for i in NT.query(pt)) or any(water[i].distance(pt)<12 for i in WT.query(pt.buffer(13))): continue
                p=affinity.translate(affinity.rotate(box(-W/2,-D/2,W/2,D/2),math.degrees(math.atan2(uz,ux)),origin=(0,0)),x,z); m=p.buffer(1.0 if east else 4 if f else 17)
                if any(allb[i].intersects(m) for i in AT.query(m)) or any(roads[i].distance(p)<rw[i]+.8 for i in RT.query(p.buffer(6.4))): continue
                k=(int(x//24),int(z//24))
                if any(q.intersects(p.buffer(1.2)) for i in(-1,0,1) for j in(-1,0,1) for q in grid.get((k[0]+i,k[1]+j),())): continue
                grid.setdefault(k,[]).append(p); added.append(p)
print('added along streets in new or missed blocks',len(added),'of them in the eastern wards',sum(any(r.contains(p.centroid) for r in EAST) for p in added))
R,G=[],[]
for p in real+added:
    c=list(p.exterior.coords)[:-1]; r=p.minimum_rotated_rectangle
    if r.geom_type=='Polygon' and p.area>.90*r.area:
        q=list(r.exterior.coords); a=math.hypot(q[1][0]-q[0][0],q[1][1]-q[0][1]); b=math.hypot(q[2][0]-q[1][0],q[2][1]-q[1][1])
        if a<62 and b<62: R.append((r.centroid.x,r.centroid.y,math.atan2(q[1][1]-q[0][1],q[1][0]-q[0][0])%math.pi,a,b)); continue
    c=list(p.simplify(.4).exterior.coords)[:-1]
    if len(c)<=24: G.append((p.centroid.x,p.centroid.y,c))
R.sort(key=lambda q:(int(q[0]//512),int(q[1]//512)))
u=lambda v,o:int(round((v+o)*16)); xs=[u(q[0],17000) for q in R]; zs=[u(q[1],15000) for q in R]
b=struct.pack('<III',len(R),len(G),0)
for v in(xs,zs): b+=bytes(q&255 for q in v)+bytes(q>>8&255 for q in v)+bytes(q>>16 for q in v)
b+=bytes(min(255,int(q[2]/math.pi*256)) for q in R)+bytes(max(4,min(255,round(q[3]*4))) for q in R)+bytes(max(4,min(255,round(q[4]*4))) for q in R)
for x,z,c in G: b+=struct.pack('<BII',len(c),u(x,17000),u(z,15000))+b''.join(struct.pack('<hh',round((a-x)*16),round((d-z)*16)) for a,d in c)
b+=b'\0'*(-len(b)%4); off=len(b); tree=(L==10); H,W=tree.shape
b+=struct.pack('<IIdddd',W,H,T.c,T.a,T.f,T.e)+np.packbits(tree).tobytes(); b=b[:8]+struct.pack('<I',off)+b[12:]
z=gzip.compress(b,9); open(OUT,'wb').write(z); print('rectangles',len(R),'other shapes',len(G),'bytes',len(b),'packed',len(z),'tree cover %.0f%%'%(tree.mean()*100))
