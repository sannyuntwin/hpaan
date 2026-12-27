# Turns the map data into one compact file for the game (run inside Blender).
import sys,re,json,gzip
ROOT=sys.argv[-1]
# The big map (all caves) comes from build_hpaan_sights.py. The middle point stays the one of the first, smaller map, so
# places that game.js knows by position (football fields, universities) stay where they are.
src=open(ROOT+'/build_hpaan_sights.py',encoding='utf8').read().split('# ---- buildings')[0]
a,b=src.split("bv,bf=[],[]; nb=0")
src=a
for old,new in(("LA,LO=(S+N)/2,(W+E)/2","LA,LO=16.8575,97.640"),("X0,Y0=-X1,-Y1","X0,Y0=xy(S,W)"),("NX,NY=960,930","NX,NY=1160,1120"),("np.where(WM,LEV-2,LEV-.3)","np.where(WM,LEV-6,LEV-.5)")):
    assert src.count(old)==1,old; src=src.replace(old,new)
exec(compile(src,'terrain','exec'))
def tri(A,x,y):
    fx=np.clip((np.asarray(x,float)-X0)/(X1-X0)*(NX-1),0,NX-1.001); fy=np.clip((np.asarray(y,float)-Y0)/(Y1-Y0)*(NY-1),0,NY-1.001)
    i=fx.astype(int); j=fy.astype(int); u=fx-i; v=fy-j; a=A[j,i]; b=A[j,i+1]; c=A[j+1,i+1]; d=A[j+1,i]
    return np.where(u>=v,a+(b-a)*u+(c-b)*v,a+(d-a)*v+(c-d)*u)
qx=lambda x:np.clip(np.rint((np.asarray(x)-X0)*4),0,1e6).astype('<u4'); qy=lambda y:np.clip(np.rint((np.asarray(y)-Y0)*4),0,1e6).astype('<u4'); qz=lambda z:np.clip(np.rint((np.asarray(z)+60)*80),0,65535).astype('<u2')
KL={}
for c,(ks,wd) in enumerate(((('trunk','primary','secondary','trunk_link','primary_link'),11),(('tertiary','tertiary_link','unclassified'),7.5),(('residential','service','living_street'),5.5),(('track',),3.6),(('path','footway','steps'),2.2))):
    for k in ks: KL[k]=(c,wd)
RM,RP=[],[]; names=['']; roadpts={}; longb=[]
def zz(x,y,w):
    o=w*.4; return np.max([tri(ROAD,x,y)]+[tri(ROAD,x+dx,y+dy) for dx,dy in((o,0),(-o,0),(0,o),(0,-o))],0)
for e in els:
    t=e.get('tags',{})
    if e['type']!='way': continue
    h=t.get('highway'); w=t.get('waterway')
    if h in KL: c,wd=KL[h]
    elif w in('river','stream','canal','ditch','drain') and not t.get('tunnel'): c,wd=5,{'river':14,'stream':5,'canal':6}.get(w,2.5)
    else: continue
    nm=t.get('name:en') or t.get('name') or ''
    if c==5 or not nm.isascii(): nm=''
    if nm not in names: names.append(nm)
    br=t.get('bridge') not in(None,'no') and c<5
    for p in runs(pts(e['geometry']),12):
        x,y=p[:,0],p[:,1]; s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
        if c==5:
            z=tri(Z,x,y)+.05
            if samp(WM.astype(float),x,y).mean()>.6: continue
        elif br:
            u=s/s[-1]; z=zz(x[:1],y[:1],wd)[0]*(1-u)+zz(x[-1:],y[-1:],wd)[0]*u+np.sin(math.pi*u)*min(9 if wd>=7 else 1.5,s[-1]*.014)+.15
            if s[-1]>100: longb.append((round(s[-1]),c,round(float(z.max()),1),round(float(z[0]),1),round(float(z[-1]),1)))
        else: z=zz(x,y,wd)+.15
        ow=1 if t.get('oneway') in('yes','1','true') or t.get('junction')=='roundabout' else 2 if t.get('oneway')=='-1' else 0
        RM.append((c|(8 if br else 0)|ow<<4,len(p),int(wd*10),names.index(nm))); RP.append(np.stack([qx(x),qy(y),qz(z)],1))
        if c<=2:
            for k in range(len(p)-1):
                n=max(1,int((s[k+1]-s[k])/3))
                for q in range(n): X,Y=p[k]+(p[k+1]-p[k])*q/n; roadpts.setdefault((int(X//30),int(Y//30)),[]).append((X,Y))
print('road runs',len(RM),'pts',sum(map(len,RP)),'names',len(names),'long bridges',longb)
def inside(r,x,y):
    c=False
    for (ax,ay),(bx,by) in zip(r,r[1:]+r[:1]):
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax: c=not c
    return c
BM,BP,BI=[],[],[]; drop=0; tops=[]
for e in els:
    t=e.get('tags',{}); b=t.get('building')
    if not b or e['type']=='node' or b=='roof': continue
    for r in rings(e)[:1]:
        if not all(X0+5<x<X1-5 and Y0+5<y<Y1-5 for x,y in r) or len(r)>250: continue
        ar=area(r)
        if ar<0: r=r[::-1]; ar=-ar
        if ar<6: continue
        q=np.array(r); lo,hi=q.min(0),q.max(0)
        if any(lo[0]<X<hi[0] and lo[1]<Y<hi[1] and inside(r,X,Y) for gi in range(int(lo[0]//30),int(hi[0]//30)+1) for gj in range(int(lo[1]//30),int(hi[1]//30)+1) for X,Y in roadpts.get((gi,gj),())): drop+=1; continue
        try: h=float(t['building:levels'])*3.2
        except(KeyError,ValueError): h=(3.2 if ar<60 else 3.6 if ar<110 else 6.4 if ar<600 else 8.5)*random.uniform(.95,1.12)
        g=tri(ROAD,q[:,0],q[:,1]); top=max(float(g.mean())+h,float(g.max())+2.4)
        ty=1 if b=='hospital' or t.get('amenity')=='hospital' else 2 if b in('temple','pagoda','mosque','church','monastery') or t.get('amenity')=='place_of_worship' else 3 if ar>=400 else 0
        tr=[] if len(r)==4 and ar<900 else [i for f in tessellate_polygon([[Vector((*p,0)) for p in r]]) for i in f]
        BM.append((len(r),ty,qz(g.min()),qz(top),len(tr))); BP.append(np.stack([qx(q[:,0]),qy(q[:,1])],1)); BI+=tr; tops.append((r,lo,hi,top))
print('buildings',len(BM),'left out because a road runs through them',drop)
marks=[]
for e in els:
    t=e.get('tags',{}); nm=t.get('name:en') or t.get('name','')
    if e['type']!='node' or not(t.get('building')=='pagoda' or (t.get('amenity')=='place_of_worship' and ('Pagoda' in nm or t.get('religion')=='buddhist'))): continue
    x,y=xy(e['lat'],e['lon'])
    if not(X0<x<X1 and Y0<y<Y1): continue
    base=max([tp for r,lo,hi,tp in tops if lo[0]<x<hi[0] and lo[1]<y<hi[1] and inside(r,x,y)],default=None)
    marks.append([round(x,1),round(y,1),round(float(tri(ROAD,x,y)) if base is None else base,1),26 if 'Zwe Ka' in nm or 'Shweyin' in nm else 18 if base is None else 11,1 if 'Kyauk Ka Lat' in nm else 0])
ns={}; exec(re.search(r"SIGHTS=\[.*?\)\]",open(ROOT+'/sights_part.py',encoding='utf8').read(),re.S).group(0),ns)
sights=[]
for n,la,lo_,k,_ in ns['SIGHTS']:
    x,y=xy(la,lo_)
    if X0+20<x<X1-20 and Y0+20<y<Y1-20: sights.append([n,round(x,1),round(y,1),k])
vill=[[t['name:en'],round(xy(e['lat'],e['lon'])[0]),round(xy(e['lat'],e['lon'])[1])] for e in els for t in[e.get('tags',{})] if e['type']=='node' and t.get('place') in('village','quarter') and t.get('name:en','').isascii() and t.get('name:en')]
w=np.array(wv)
# heights and road points are stored as differences, split into byte planes, and colours at half detail: about 40% smaller
def planes(a,n):
    d=np.diff(a.astype(np.int64),axis=0,prepend=0); return np.concatenate([(d>>(8*k)&255).astype('u1').T.ravel() for k in range(n)])
cc=(C[::2,::2,:3]+C[1::2,::2,:3]+C[::2,1::2,:3]+C[1::2,1::2,:3])/4
arr={'dH':planes(qz(Z).T,2),'C2':(np.rint(np.sqrt(np.clip(cc,0,1))*255/3)*3).clip(0,255).astype('u1').ravel(),'WV':np.stack([qx(w[:,0]),qy(w[:,1]),qz(w[:,2])],1).ravel(),'WI':np.array([i for f in wf for k in range(1,len(f)-1) for i in(f[0],f[k],f[k+1])],'<u4'),
 'RM':np.array(RM,'<u2').ravel(),'dRP':planes(np.concatenate(RP),3),'BM':np.array(BM,'<u2').ravel(),'BP':np.concatenate(BP).ravel(),'BI':np.array(BI,'u1')}
hd={'X0':X0,'Y0':Y0,'X1':X1,'Y1':Y1,'NX':NX,'NY':NY,'names':names,'marks':marks,'sights':sights,'vill':vill,'arr':{}}; blob=b''
for k,v in arr.items():
    blob+=b'\0'*(-len(blob)%4); hd['arr'][k]=[v.dtype.str[1:],len(blob),int(v.size)]; blob+=v.tobytes()
j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); out=gzip.compress(len(j).to_bytes(4,'little')+j+blob,9); open(ROOT+'/game/data.bin','wb').write(out)
print('raw',len(blob),'packed',len(out),{k:v[2] for k,v in hd['arr'].items()},'sights',[s[0] for s in sights],'marks',len(marks))
