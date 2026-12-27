import sys
R=sys.argv[1]; s=open(R+'/game/game.js',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("// ---------- main loop",open(R+'/game/ball.js',encoding='utf8').read()+"\n// ---------- main loop")
r("if(foot)stepFoot(1/120);if(++i%4==0)","if(foot)stepFoot(1/120);time+=1/120;stepBalls(1/120);if(++i%4==0)")
r("if(foot)stepFoot(1/120);acc-=1/120}","if(foot)stepFoot(1/120);stepBalls(1/120);acc-=1/120}")
r("<R)drawVeh(u,v);","<R)drawVeh(u,v);drawBalls(u);")
r("trafficGraph();place(bk);","trafficGraph();initBalls();place(bk);")
r("if(e.code=='KeyC')nextView();","if(e.code=='KeyC')nextView();if(e.code=='KeyE')kickDown();")
r("if(e.code=='KeyH')hornOn(false)});","if(e.code=='KeyH')hornOn(false);if(e.code=='KeyE')kickUp()});")
r("const letGo=()=>{","const letGo=()=>{kickAt=0;")
r("hold('#bhorn',","hold('#bkick',()=>kickDown(),()=>kickUp());hold('#bhorn',")
r("$('#hint').textContent=foot?(v&&!touch?","const nb=nearBall();document.body.classList.toggle('nearball',!!nb);$('#hint').textContent=foot?(nb&&!touch?'E: kick (hold for a harder shot)':v&&!touch?")
r("<small>${t||","<small>${t||(onField()?'Goals scored: '+goals:'')||")
r("if(foot)pin(car.x,car.z,'#c21a1c',7);","if(foot)pin(car.x,car.z,'#c21a1c',7);for(const b of balls)if(hypot(b.x-pl.x,b.z-pl.z)<150)pin(b.x,b.z,'#111',5);")
# the phone's Kick button must appear at once, so check it every frame
r("const tags=[];let hudT=0;function hud(dt){","const tags=[];let hudT=0;function hud(dt){if(touch)document.body.classList.toggle('nearball',!!nearBall()||kickAt>0);")
open(R+'/game/game.js','w',encoding='utf8').write(s)
h=open(R+'/game/template.html',encoding='utf8').read()
def t(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a); h=h.replace(a,b)
t('<button id="bjump">Jump</button>','<button id="bjump">Jump</button><button id="bkick">Kick</button>')
t("#bview,#broad,#bsnd{width","#pad #bkick{width:84px;height:84px;right:var(--r);bottom:calc(var(--b) + 100px);background:#ffbf47;color:#1b1408;text-shadow:none;font-size:18px;visibility:hidden}.foot.nearball #pad #bkick{visibility:visible}#pad #bkick.on{background:#fff}\n#bview,#broad,#bsnd{width")
t("<tr><td>Round map</td>","<tr><td>Kick</td><td>Appears near a football. Hold for a harder shot</td></tr><tr><td>Round map</td>")
t("<tr><td>M</td>","<tr><td>E</td><td>Kick a football. Hold for a harder shot</td></tr><tr><td>M</td>")
open(R+'/game/template.html','w',encoding='utf8').write(h)
s=open(R+'/game/game.js',encoding='utf8').read()
# near a ball the camera moves up and to the side, so the ball stays in view; aiming direction is unchanged
r("ht=.55+cam.pit*D_;let r=D_;","bn=cam.bn=mix(cam.bn||0,balls.some(b=>hypot(b.x-m.x,b.z-m.z)<7)?1:0,min(1,3*dt)),ht=.55+cam.pit*D_+bn*.75;let r=D_;")
r("cam.e=e;cam.t=[m.x+s,m.y+1.45,m.z+c]}","e[0]-=c*bn;e[2]+=s*bn;cam.e=e;cam.t=[m.x+s-c*bn,m.y+1.45-bn*.1,m.z+c+s*bn]}")
r("m.s=n}","if(m.kick>0){m.kick-=dt;m.ph=PI/2;m.amp=1.25*min(1,m.kick*8)}m.s=n}")
open(R+'/game/game.js','w',encoding='utf8').write(s)
h=open(R+'/game/template.html',encoding='utf8').read()
t("@media(max-width:560px){","@media(min-width:1000px){body:not(.touch) #hint{bottom:15%}}\n@media(max-width:560px){")
open(R+'/game/template.html','w',encoding='utf8').write(h)
s=open(R+'/game/game.js',encoding='utf8').read()
# keep house corners off the streets: pull any wall that stands on a street back to its edge
r("p[i*2]=x;p[i*2+1]=z;B.x0=min(B.x0,x);B.x1=max(B.x1,x);B.z0=min(B.z0,z);B.z1=max(B.z1,z)}bp+=n*2;","p[i*2]=x;p[i*2+1]=z}offRoad(p,n,g0);for(let i=0;i<n;i++){const x=p[i*2],z=p[i*2+1];B.x0=min(B.x0,x);B.x1=max(B.x1,x);B.z0=min(B.z0,z);B.z1=max(B.z1,z)}bp+=n*2;")
r("function inPoly(b,x,z){","""function offRoad(p,n,g0){const o=p.slice();for(let it=0;it<8;it++){let any=false,cx=0,cz=0;for(let i=0;i<n;i++){cx+=p[i*2]/n;cz+=p[i*2+1]/n}
 for(let i=0;i<n;i++){const j=(i+1)%n,l=hypot(p[j*2]-p[i*2],p[j*2+1]-p[i*2+1]),m=max(1,Math.ceil(l));for(let q=0;q<m;q++){const t=q/m,x=mix(p[i*2],p[j*2],t),z=mix(p[i*2+1],p[j*2+1],t);
  for(const k of gR.at(x,z)){if(segC[k]>4)continue;const ax=px[k],az=pz[k],dx=px[k+1]-ax,dz=pz[k+1]-az,L=hypot(dx,dz)||1,u=clamp(((x-ax)*dx+(z-az)*dz)/L/L,0,1),d=hypot(x-ax-dx*u,z-az-dz*u),w=segW[k]/2+.3;if(d>=w)continue;let nx=-dz/L,nz=dx/L;if((cx-ax)*nx+(cz-az)*nz<0){nx=-nx;nz=-nz}const e=w-((x-ax)*nx+(z-az)*nz)+.02;if(e<=0)continue;any=true;
   for(const v of q?[i,j]:[i]){p[v*2]+=nx*e;p[v*2+1]+=nz*e}break}}}
 if(!any)break}for(let i=0;i<n;i++)if(hypot(p[i*2]-o[i*2],p[i*2+1]-o[i*2+1])>9){G.keptB=(G.keptB||0)+1;p.set(o);return}for(let i=0;i<n*2;i++)if(p[i]!=o[i]){G.movedB=(G.movedB||0)+1;return}}
function inPoly(b,x,z){""")
r("G.hitB=hitB;","G.hitB=hitB;G.jam=()=>{let n=0,tot=0,at=[];for(let k=0;k<segW.length;k++){if(!(segW[k]>0)||segC[k]>4)continue;const dx=px[k+1]-px[k],dz=pz[k+1]-pz[k],L=hypot(dx,dz);if(!L||!gR.at(px[k]+dx/2,pz[k]+dz/2).includes(k))continue;for(let d=0;d<L;d+=3){const x=px[k]+dx*d/L,z=pz[k]+dz*d/L;tot++;let free=0;for(let o=-segW[k]/2+1;o<=segW[k]/2-1;o+=.5)if(!hitB(x-dz/L*o,z+dx/L*o,1,mix(py[k],py[k+1],d/L)+.3))free++;if(!free){n++;if(at.length<12)at.push([x|0,z|0,segC[k]])}}}return{n,tot,at,moved:G.movedB,kept:G.keptB,houses:blds.length}};")
open(R+'/game/game.js','w',encoding='utf8').write(s)
