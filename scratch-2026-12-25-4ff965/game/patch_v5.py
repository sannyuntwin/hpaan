import sys,re,json,gzip,math
import numpy as np
R=sys.argv[1]; s=open(R+'/game/game.js',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
raw=gzip.decompress(open(R+'/game/data.bin','rb').read()); hd=json.loads(raw[4:4+int.from_bytes(raw[:4],'little')])
ns={}; exec(re.search(r"SIGHTS=\[.*?\)\]",open(R+'/sights_part.py',encoding='utf8').read(),re.S).group(0),ns)
g={q[0]:q for q in ns['SIGHTS']}; A=np.array([(g[q[0]][1],g[q[0]][2],q[1],q[2]) for q in hd['sights']])
fx=np.polyfit(A[:,1],A[:,2],1); fy=np.polyfit(A[:,0],A[:,3],1)
els={e['id']:e for e in json.load(open(R+'/mapdata/osm/hpaan_map.json',encoding='utf8'))['elements'] if e['type']=='way'}
# real pitch outlines from OpenStreetMap; the stadium name comes from Wikidata Q18350190, whose position falls on the first pitch
F=[];S=[]
for i,n in((453582368,'Hpa-An Stadium'),(1268315565,'Football Field (Bar Kat)'),(1268315656,'Football Field (Kawt Kyaik)'),(859691365,'Small Football Field (Zwegabin)')):
    P=[(float(np.polyval(fx,p['lon'])),-float(np.polyval(fy,p['lat']))) for p in els[i]['geometry'][:4]]
    cx=sum(p[0] for p in P)/4; cz=sum(p[1] for p in P)/4; a=(P[1][0]-P[0][0],P[1][1]-P[0][1]); b=(P[2][0]-P[1][0],P[2][1]-P[1][1])
    if math.hypot(*a)<math.hypot(*b): a,b=b,a
    l=math.hypot(*a); F.append([n,round(cx,1),round(cz,1),round(a[0]/l,4),round(a[1]/l,4),round(l/2,1),round(math.hypot(*b)/2,1)]); S.append([n,round(cx,1),round(-cz,1),'field'])
print(F)
r("D.sights.push(...[","D.fields="+json.dumps(F)+";D.sights.push(..."+json.dumps(S)+",...[")
r(" for(const g of rc.values())layers.road.push(g.up());await tick();",""" // football fields: striped grass, white lines and goals, laid on the real ground
 for(const F of D.fields){const[n,cx,cz,ax,az,hl,hw]=F,bx=az,bz=-ax,g=chunkGet(rc,cx,cz),k=min(1,hl/50),W=(u,v,e)=>{const x=cx+ax*u+bx*v,z=cz+az*u+bz*v;return[x,terrain(x,z)+e,z]};
  F.at=(x,z)=>[(x-cx)*ax+(z-cz)*az,(x-cx)*bx+(z-cz)*bz];F.W=W;
  const quad=(P,m,c)=>{const o=g.n;for(const p of P)g.v(p[0],p[1],p[2],0,1,0,m,c,0,0,0);g.i.push(o,o+1,o+2,o,o+2,o+3)},nu=2*round(hl/5),nv=2*round(hw/5),mu=hl+3,mv=hw+3;
  for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const u=-mu+2*mu*i/nu,U=-mu+2*mu*(i+1)/nu,v=-mv+2*mv*j/nv,V_=-mv+2*mv*(j+1)/nv;quad([W(u,V_,.04),W(u,v,.04),W(U,v,.04),W(U,V_,.04)],2,i%2?[104,146,64]:[90,130,54])}
  const line=(u,v,U,V_)=>{const l=hypot(U-u,V_-v),q=max(1,round(l/5)),du=(U-u)/l*.09,dv=(V_-v)/l*.09;for(let i=0;i<q;i++){const a=i/q,b=(i+1)/q,p=mix(u,U,a),P=mix(u,U,b),w=mix(v,V_,a),w2=mix(v,V_,b);quad([W(p-dv-du,w+du-dv,.12),W(p+dv-du,w-du-dv,.12),W(P+dv+du,w2-du+dv,.12),W(P-dv+du,w2+du+dv,.12)],0,[244,244,238])}},rect=(u,v,U,V_)=>{line(u,v,U,v);line(U,v,U,V_);line(U,V_,u,V_);line(u,V_,u,v)},ring=(u,v,r,a,b)=>{const q=max(6,round((b-a)*5));for(let i=0;i<q;i++){const t=mix(a,b,i/q),T=mix(a,b,(i+1)/q);line(u+cos(t)*r,v+sin(t)*r,u+cos(T)*r,v+sin(T)*r)}};
  rect(-hl,-hw,hl,hw);line(0,-hw,0,hw);ring(0,0,9.15*k,0,2*PI);ring(0,0,.15,0,2*PI);const gw=max(2,3.66*k),gh=max(2,2.44*k),gd=2*k+.4;
  const beam=(p,q,t,c)=>{const d=norm([q[0]-p[0],q[1]-p[1],q[2]-p[2]]),e=norm(cross(d,abs(d[1])>.9?[1,0,0]:[0,1,0])),f=cross(d,e),K=[[1,1],[-1,1],[-1,-1],[1,-1]].map(([i,j])=>[0,1,2].map(m=>(e[m]*i+f[m]*j)*t));for(let i=0;i<4;i++){const a=K[i],b=K[(i+1)%4];g.poly([p.map((v,m)=>v+a[m]),q.map((v,m)=>v+a[m]),q.map((v,m)=>v+b[m]),p.map((v,m)=>v+b[m])],0,c)}};
  for(const s of[-1,1]){const pa=min(20.15*k,hw*.8),E=s*hl;line(E,-pa,E-s*16.5*k,-pa);line(E-s*16.5*k,-pa,E-s*16.5*k,pa);line(E-s*16.5*k,pa,E,pa);line(E,-9.15*k,E-s*5.5*k,-9.15*k);line(E-s*5.5*k,-9.15*k,E-s*5.5*k,9.15*k);line(E-s*5.5*k,9.15*k,E,9.15*k);ring(E-s*11*k,0,.15,0,2*PI);const t=Math.acos(5.5/9.15);ring(E-s*11*k,0,9.15*k,(s>0?PI:0)-t,(s>0?PI:0)+t);
   const w=[248,248,244],nt=[205,210,212],y=W(E,0,0)[1],p=(u,v,e)=>{const q=W(E+s*u,v,0);q[1]=y+e;return q};for(const v of[-gw,gw]){beam(p(0,v,-.8),p(0,v,gh),.06,w);beam(p(0,v,gh),p(gd,v,0),.03,w);const q=W(E,v,0);gC.add(q[0]-2,q[2]-2,q[0]+2,q[2]+2,[q[0],q[2],.12,y+gh])}beam(p(0,-gw,gh),p(0,gw,gh),.06,w);beam(p(gd,-gw,.03),p(gd,gw,.03),.03,w);
   for(let i=1;i<14;i++){const v=mix(-gw,gw,i/14);beam(p(0,v,gh),p(gd,v,0),.008,nt)}for(let i=1;i<6;i++)beam(p(gd*i/6,-gw,gh*(1-i/6)),p(gd*i/6,gw,gh*(1-i/6)),.008,nt)}}
 for(const g of rc.values())layers.road.push(g.up());await tick();""")
# one simple covered stand at the stadium, on whichever long side is free
r("  if(k=='edu'){","""  if(n=='Hpa-An Stadium'){const F=D.fields[0],hw=F[6],W=F.W,SL=26;const ok=s=>{for(let u=-SL-2;u<=SL+2;u+=3)for(let v=hw+5;v<=hw+15;v+=3){const p=W(u,s*v,0);if(hitB(p[0],p[2],1.5,p[1]+1)||roadAt(p[0],p[2],1e9,2)||waterAt(p[0],p[2])>p[1])return false}return true},s=ok(1)?1:ok(-1)?-1:0;G.stand=s;
   if(s){const v0=hw+6,y=max(...[-SL,0,SL].flatMap(u=>[v0,v0+8].map(v=>W(u,s*v,0)[1]))),q=(u,e,v)=>{const p=W(u,s*(v0+v),0);return[p[0],y+e,p[2]]},bx=(u0,e0,a0,u1,e1,a1,m,c)=>{const a=q(u0,e0,a0),b=q(u1,e0,a0),c_=q(u1,e0,a1),d=q(u0,e0,a1),e=q(u0,e1,a0),f=q(u1,e1,a0),i=q(u1,e1,a1),j=q(u0,e1,a1),z_=s>0;for(const P of[[a,b,f,e],[b,c_,i,f],[c_,d,j,i],[d,a,e,j],[e,f,i,j],[d,c_,b,a]])g.poly(z_?P:P.reverse(),m,c)};
    for(let i=0;i<6;i++){bx(-SL,-2.5,1+i*1.1,SL,.55+i*.5,8,0,[186,182,170]);bx(-SL+.5,.55+i*.5,1.45+i*1.1,SL-.5,.72+i*.5,1.95+i*1.1,0,i%2?[196,60,52]:[44,92,160])}bx(-SL,-2.5,7.8,SL,6.6,8.05,0,[222,214,194]);for(let u=-SL;u<=SL;u+=SL/2)bx(u-.12,-2.5,1,u+.12,6.9,1.24,0,[170,172,172]);bx(-SL-1,6.6,-.4,SL+1,6.85,8.6,9,[72,120,104]);
    const c=[[-SL,1],[SL,1],[SL,8.05],[-SL,8.05]].map(([u,v])=>q(u,0,v)),p=new Float32Array(c.flatMap(t=>[t[0],t[2]])),X_=c.map(t=>t[0]),Z_=c.map(t=>t[2]),B={p,t:y+6.8,x0:min(...X_),x1:max(...X_),z0:min(...Z_),z1:max(...Z_)};gB.add(B.x0-3,B.z0-3,B.x1+3,B.z1+3,B);blds.push(B)}}
  if(k=='edu'){""")
r("-z>D.Y1-30)return;","-z>D.Y1-30)return;for(const F of D.fields){const q=F.at(x,z);if(abs(q[0])<F[5]+6&&abs(q[1])<F[6]+(F==D.fields[0]?17:6))return}")
r("s[4]?'#7b4fc9':'#1d6f86'","s[4]?'#7b4fc9':s[3]=='field'?'#2f9e44':'#1d6f86'",2)
r("Purple dots are universities and colleges.","Purple dots are universities and colleges, green dots are football fields.")
r("s[4]?' edu':''","s[4]?' edu':s[3]=='field'?' field':''"); r("s[4]?'edu':''","s[4]?'edu':s[3]=='field'?'field':''")
open(R+'/game/game.js','w',encoding='utf8').write(s)
h=open(R+'/game/template.html',encoding='utf8').read()
for a,b in((".tag.edu{",".tag.field{background:#23703add}.tag.edu{"),("#list a.edu{","#list a.field{color:#9be3a8}#list a.edu{")):
    assert h.count(a)==1,a; h=h.replace(a,b)
open(R+'/game/template.html','w',encoding='utf8').write(h)
s=open(R+'/game/game.js',encoding='utf8').read()
r("&&!(roadAt(x,z,y+1))","&&!roadAt(x,z,1e9,1.8)")
r("if(bl&&v.sp<.4){v.wait+=dt;","if(bl&&v.sp<.4){v.wait+=dt;if(v.wait>1.5&&bl.ph!==undefined&&bl!=me)aside(bl,v);")
r("function driveV(v,dt){","function aside(p,v){if(p.dg>0||p.fall)return;const b=(p.x-v.x)*-cos(v.h)+(p.z-v.z)*sin(v.h),q=b<0?-1:1;p.dg=.6;p.dx=-cos(v.h)*q;p.dz=sin(v.h)*q}\nfunction shoo(){for(const p of PD){const dx=p.x-car.x,dz=p.z-car.z,a=dx*sin(car.h)+dz*cos(car.h),b=dx*-cos(car.h)+dz*sin(car.h);if(a>0&&a<16&&abs(b)<2.6)aside(p,car)}}G.shoo=shoo;\nfunction driveV(v,dt){")
r("function hornOn(o){if(!ac)return;","function hornOn(o){if(o)shoo();if(!ac)return;")
open(R+'/game/game.js','w',encoding='utf8').write(s)
