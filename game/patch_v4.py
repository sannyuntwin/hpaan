import sys,re,json,gzip
import numpy as np
R=sys.argv[1]; s=open(R+'/game/game.js',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
raw=gzip.decompress(open(R+'/game/data.bin','rb').read()); hd=json.loads(raw[4:4+int.from_bytes(raw[:4],'little')])
ns={}; exec(re.search(r"SIGHTS=\[.*?\)\]",open(R+'/sights_part.py',encoding='utf8').read(),re.S).group(0),ns)
g={q[0]:q for q in ns['SIGHTS']}; S=[(g[q[0]][1],g[q[0]][2],q[1],q[2]) for q in hd['sights']]
A=np.array(S); fx=np.polyfit(A[:,1],A[:,2],1); fy=np.polyfit(A[:,0],A[:,3],1)
print('fit error m',abs(np.polyval(fx,A[:,1])-A[:,2]).max().round(2),abs(np.polyval(fy,A[:,0])-A[:,3]).max().round(2))
# positions: OpenStreetMap way 383881949, way 383868093, node 3844207085, node 6277745186; last number = campus size in metres
E=[('Hpa-An University',16.8756731,97.6515835,175),('Technological University',16.8505404,97.6445987,155),('Computer University',16.8366337,97.5964357,120),('Hpa-An Education College',16.8595362,97.6683858,95)]
L=[[n,round(float(np.polyval(fx,o)),1),round(float(np.polyval(fy,a)),1),'edu',z] for n,a,o,z in E]
for q in L: assert hd['X0']+30<q[1]<hd['X1']-30 and hd['Y0']+30<q[2]<hd['Y1']-30,q
r("D=G.D=await load();","D=G.D=await load();D.sights.push(..."+json.dumps(L)+");")
# campus buildings get the pale-wall, red-roof look and no shop shutters
r("-m[1]-Zf(D.BP[bp+1]))<70)?2:","-m[1]-Zf(D.BP[bp+1]))<70)||D.sights.some(m=>m[4]&&hypot(m[1]-X(D.BP[bp]),-m[2]-Zf(D.BP[bp+1]))<m[4])?2:")
# a wide blue gate sign with a flagpole where the road reaches the campus
r("  if(n=='Lumbini Garden')","""  if(k=='edu'){let b=null,bd=1e9;for(const q of runs)if(q.c<4&&!q.br)for(let i=q.o;i<q.o+q.n;i++){const d=hypot(px[i]-x,pz[i]-z);if(d<bd){bd=d;b=[px[i],pz[i],q.w]}}
   const ux=(x-b[0])/bd,uz=(z-b[1])/bd;let P=null;for(let d=b[2]/2+4;d<max(30,bd)&&!P;d+=2)for(const t of[0,.5,-.5,1,-1]){const X_=b[0]+(ux*cos(t)-uz*sin(t))*d,Z_=b[1]+(uz*cos(t)+ux*sin(t))*d;if([-4,-2,0,2,4].every(w=>{const a=X_-uz*w,c=Z_+ux*w;return!hitB(a,c,1.2,terrain(a,c)+.5)&&!roadAt(a,c,1e9,1)&&waterAt(a,c)<terrain(a,c)})){P=[X_,Z_];break}}
   if(P){const[X_,Z_]=P,h=terrain(X_,Z_),bx=(u0,y0,v0,u1,y1,v1,m,c)=>{const q=(u,yy,v)=>[X_-uz*u+ux*v,h+yy,Z_+ux*u+uz*v],a=q(u0,y0,v0),b=q(u1,y0,v0),c_=q(u1,y0,v1),d=q(u0,y0,v1),e=q(u0,y1,v0),f=q(u1,y1,v0),i=q(u1,y1,v1),j=q(u0,y1,v1);for(const F of[[a,b,f,e],[b,c_,i,f],[c_,d,j,i],[d,a,e,j],[e,f,i,j]])g.poly(F,m,c)};
    bx(-3.6,-1,-.35,3.6,.7,.35,0,[196,186,166]);bx(-3.2,.7,-.14,3.2,2.5,.14,0,[34,72,140]);bx(-2.7,1.75,-.18,2.7,2.05,.18,0,WHT);bx(-2,1.2,-.18,2,1.4,.18,0,GOLD);for(const u of[-3.4,3.4])bx(u-.3,-1,-.4,u+.3,3,.4,0,WHT);bx(4.4,-1,-.06,4.52,9,.06,0,WHT);bx(4.52,7.5,-.02,6.7,8.05,.02,0,[254,203,0]);bx(4.52,6.95,-.02,6.7,7.5,.02,0,[52,178,51]);bx(4.52,6.4,-.02,6.7,6.95,.02,0,[234,40,57]);
    for(const f of[-1,1]){const F=[];for(let i=0;i<10;i++){const t=i*PI/5,q=i%2?.23:.6;F.push([5.61+sin(t)*q,7.2+cos(t)*q])}const W=([u,yy])=>[X_-uz*u+ux*.05*f,h+yy,Z_+ux*u+uz*.05*f];for(let i=0;i<10;i++){const T=[W([5.61,7.2]),W(F[i]),W(F[(i+1)%10])];g.poly(f>0?T:T.reverse(),0,[255,255,255])}}
    for(const w of[-3,-1,1,3]){const a=X_-uz*w,c=Z_+ux*w;gC.add(a-3,c-3,a+3,c+3,[a,c,1,h+3])}(G.gates??={})[n]=[X_,Z_,ux,uz]}}
  if(n=='Lumbini Garden')""")
# purple pins for places of study
r("found.has(s[0])?'#d9a520':'#1d6f86'","found.has(s[0])?'#d9a520':s[4]?'#7b4fc9':'#1d6f86'",2)
r("for(const s of D.sights){const x=X(s[1]),y=Z(-s[2]);","for(const s of[...D.sights].sort((a,b)=>(b[4]?1:0)-(a[4]?1:0))){const x=X(s[1]),y=Z(-s[2]);")
r("anywhere on the map.'+","anywhere on the map. Purple dots are universities and colleges.'+")
r("e.className='tag'+(isT?' go':found.has(s[0])?' done':'')","e.className='tag'+(isT?' go':found.has(s[0])?' done':s[4]?' edu':'')")
r("if(found.has(s[0]))a.className='done';","a.className=found.has(s[0])?'done':s[4]?'edu':'';")
open(R+'/game/game.js','w',encoding='utf8').write(s)
h=open(R+'/game/template.html',encoding='utf8').read()
for a,b in((".tag.done{",".tag.edu{background:#5a37a0dd}.tag.done{"),("#list a.done{color:#ffd27a}","#list a.done{color:#ffd27a}#list a.edu{color:#cdb6ff}"),("and find all the famous places.","and find all the famous places and universities.")):
    assert h.count(a)==1,a; h=h.replace(a,b)
open(R+'/game/template.html','w',encoding='utf8').write(h)
s=open(R+'/game/game.js',encoding='utf8').read()
r("function respawn(){const s=car.safe;[car.x,car.y,car.z,car.h]=s;","function respawn(){const s=car.safe;[car.x,car.y,car.z,car.h]=s;for(let i=V.length-1;i>=0;i--)if(hypot(V[i].x-car.x,V[i].z-car.z)<16)V.splice(i,1);")
open(R+'/game/game.js','w',encoding='utf8').write(s)
