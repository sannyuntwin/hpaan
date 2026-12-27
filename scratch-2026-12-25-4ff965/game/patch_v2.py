import sys
R=sys.argv[1]; s=open(R+'/game/game_v1.js',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
# people shader variant
r("${I?'layout(location=6)in vec4 aI;layout(location=7)in vec2 aJ;':'uniform mat4 uM;'}","${I==2?'layout(location=6)in vec4 aI;layout(location=7)in vec3 aJ;layout(location=8)in vec3 aK;layout(location=9)in vec3 aL;':I?'layout(location=6)in vec4 aI;layout(location=7)in vec2 aJ;':'uniform mat4 uM;'}")
r("void main(){${I?`float c=","void main(){${I==2?`vec3 q=aP,n0=aN;int pt=int(aS*25.5+.5);if(pt>0){float sw=sin(aJ.x)*aJ.y*(pt==1||pt==4?1.:-1.)*(pt>2?.8:1.),yy=pt>2?1.38:.9,c=cos(sw),s=sin(sw);q.y-=yy;q.yz=vec2(q.y*c+q.z*s,q.z*c-q.y*s);n0.yz=vec2(n0.y*c+n0.z*s,n0.z*c-n0.y*s);q.y+=yy;}q.y+=abs(cos(aJ.x))*aJ.y*.05;{float c=cos(aJ.z),s=sin(aJ.z);q.yz=vec2(q.y*c+q.z*s,q.z*c-q.y*s);n0.yz=vec2(n0.y*c+n0.z*s,n0.z*c-n0.y*s);q.y+=s*.14;}float c=cos(aI.w),s=sin(aI.w);mat3 R=mat3(c,0,-s,0,1,0,s,0,c);P=R*q+aI.xyz;N=R*n0;C=aC*aC*(aU.x>1.5?aL*aL:aU.x>.5?aK*aK:vec3(1));`:I?`float c=")
r("uniform sampler2DShadow uS;uniform float uT;","uniform sampler2DShadow uS;uniform float uT;uniform vec3 uC;")
r("if(S>.5){re+=.25;c*=1.1;}","if(S>.5)c*=uC*uC;")
r("G.s1=prog(VS(1),SF);","G.s1=prog(VS(1),SF);G.s2=prog(VS(2),SF);G.pp=prog(VS(2),FS);")
# one-way streets
r("const f=D.RM[r],n=D.RM[r+1]","const f=D.RM[r]&15,ow=D.RM[r]>>4,n=D.RM[r+1]"); r("const R={o,n,c,br,w:wd,","const R={o,n,c,br,ow,w:wd,")
# old single car model replaced by life.js
a=s.index("let carB,carW;function cars(){"); b=s.index("// ---------- directions"); s=s[:a]+"let carW;\n"+s[b:]
a=s.index("function drawCar(u){"); b=s.index("const QL=["); s=s[:a]+s[b:]
# driving physics per vehicle, only when seated
r("const th=(key.w?1:0)-(key.s?1:0),sr=(key.d?1:0)-(key.a?1:0),hb=key.hb,","const K=foot?NOK:key,T=VT[c.ty],th=(K.w?1:0)-(K.s?1:0),sr=(K.d?1:0)-(K.a?1:0),hb=K.hb||foot,")
r("mx=cl<2?44:cl==2?38:cl<5?24:17;","mx=min(T.mx,cl<2?44:cl==2?38:cl<5?24:17);")
r("9.5*max(0,1-vf/mx)","T.a*max(0,1-vf/mx)")
r("c.roll=mix(c.roll,clamp(yr*vf*.006,-.07,.07),min(1,8*dt))","c.roll=c.ty==2?0:mix(c.roll,clamp(yr*vf*.006,-.07,.07),min(1,8*dt));c.lean=mix(c.lean||0,c.ty==2?clamp(-yr*vf*.075,-.6,.6):0,min(1,7*dt))")
r("for(const L of[1.25,-1.25]){const p=hitB(c.x+FX*L,c.z+FZ*L,.92,c.y+.3)","crash(c);for(const L of[T.L,-T.L]){const p=hitB(c.x+FX*L,c.z+FZ*L,T.r,c.y+.3)")
r("function camera(dt){const c=car,","function camera(dt){if(foot)return footCam(dt);const c=car,")
# drawing
r("cx=car.x+V.f[0]*45,cz=car.z+V.f[2]*45,C=[cx,car.y,cz]","cx=pl.x+VW.f[0]*45,cz=pl.z+VW.f[2]*45,C=[cx,pl.y,cz]")
r("const e=cam.e,V=look(e,cam.t)","const e=cam.e,VW=look(e,cam.t)"); r("mul(pr,V.m)","mul(pr,VW.m)"); r("[...V.r,...V.u,...V.f.map(v=>-v)]","[...VW.r,...VW.u,...VW.f.map(v=>-v)]")
r("drawCar(G.s0.u);","drawCar(G.s0.u,true);fillPeople();gl.useProgram(G.s2.p);gl.uniformMatrix4fv(G.s2.u.uV,false,LP);drawPeople();")
r("use(P1);drawCar(P1.u);","use(G.pp);drawPeople();use(P1);drawCar(P1.u);")
r("sh:1}","sh:1,n:1}",4); s=s.replace("bld:1900,sh:1,n:1","bld:1900,sh:1,n:.85").replace("bld:1400,sh:1,n:1","bld:1400,sh:1,n:.65"); r("sh:0}","sh:0,n:.5}")
# map and messages follow the player, in a vehicle or on foot
a=s.index("const TS=960"); b=s.index(" if(ac){const v=abs(car.sp)"); s=s[:a]+s[a:b].replace("car.","pl.")+s[b:]
r("$('#speed b').textContent=round(abs(pl.sp)*3.6);","$('#speed').style.display=foot?'none':'block';$('#speed b').textContent=round(abs(pl.sp)*3.6);")
r(" hudT-=dt;if(hudT<0){hudT=.25;"," hudT-=dt;if(hudT<0){hudT=.25;{const v=foot&&nearVeh();$('#hint').textContent=foot?(v?'F: get in the '+VT[v.ty].n:me.swim?'Swim to the shore':''):'';}")
r("for(const s of D.sights)pin(s[1],-s[2],found.has(s[0])?'#d9a520':'#1d6f86',8);","for(const s of D.sights)pin(s[1],-s[2],found.has(s[0])?'#d9a520':'#1d6f86',8);if(foot)pin(car.x,car.z,'#c21a1c',7);")
r("started&&!mapOpen()?.035+(key.w?.035:0):0","started&&!foot&&!mapOpen()?.035+(key.w?.035:0):0")
r("f=46+g*105;","f=(46+g*105)*[1,.85,1.7,1.4][car.ty];"); r("sg.gain.setTargetAtTime(!car.air","sg.gain.setTargetAtTime(!foot&&!car.air")
# loop
r("G.sim=(s)=>{for(let t=0;t<s;t+=1/120)step(1/120)}","G.sim=(s)=>{let i=0;for(let t=0;t<s;t+=1/120){step(1/120);if(foot)stepFoot(1/120);if(++i%4==0)live(1/30)}};G.step=step;G.stepFoot=stepFoot;G.live=live")
r("while(acc>=1/120){step(1/120);acc-=1/120}","while(acc>=1/120){step(1/120);if(foot)stepFoot(1/120);acc-=1/120}live(dt)")
r("Space:'hb'}","Space:'hb',ShiftLeft:'run',ShiftRight:'run'}")
r("if(e.code=='KeyR'){respawn();toast('Back on the road')}","if(e.code=='KeyF'&&!mapOpen())useDoor();if(e.code=='KeyR'){if(foot){const n=nearNode(me.x,me.z),k=rep[n.i];Object.assign(me,{x:px[k],y:py[k]+.1,z:pz[k],vx:0,vz:0,vy:0,air:false,swim:false})}else respawn();toast('Back on the road')}")
r("place(bk);G.sim(.5);","trafficGraph();place(bk);G.sim(.4);live(.016,true);G.sim(1.5);")
r("KeyH')hornOn(true)","KeyH'&&!foot)hornOn(true)")
s=s.replace("// ---------- main loop",open(R+'/game/life.js',encoding='utf8').read()+"\n// ---------- main loop")
open(R+'/game/game.js','w',encoding='utf8').write(s)
t=R+'/game/template.html'; h=open(t,encoding='utf8').read()
if 'id="hint"' not in h:
    h=h.replace('<div id="toast"','<div id="hint" class="hud"></div><div id="toast"').replace("#toast{","#hint{left:50%;bottom:16%;transform:translateX(-50%);font-size:20px;font-weight:bold}\n#toast{")
    h=h.replace("<tr><td>W A S D / arrows</td><td>Drive and steer</td></tr><tr><td>Space</td><td>Handbrake, for sliding round corners</td></tr>","<tr><td>W A S D / arrows</td><td>Drive, or walk when on foot</td></tr><tr><td>F</td><td>Get out, or get into any vehicle close by</td></tr><tr><td>Shift / Space</td><td>On foot: run / jump. In a car, Space is the handbrake</td></tr>")
    h=h.replace("Put the car back on the road","Go back to the road").replace("Drive around the real streets of Hpa-an, cross the Thanlwin River and find all the famous places.","Drive and walk the real streets of Hpa-an, cross the Thanlwin River and find all the famous places.")
    open(t,'w',encoding='utf8').write(h)
x=R+'/game/export_data.py'; e=open(x,encoding='utf8').read()
if 'oneway' not in e:
    e=e.replace("RM.append((c|(8 if br else 0),","ow=1 if t.get('oneway') in('yes','1','true') or t.get('junction')=='roundabout' else 2 if t.get('oneway')=='-1' else 0\n        RM.append((c|(8 if br else 0)|ow<<4,"); assert 'ow<<4' in e; open(x,'w',encoding='utf8').write(e)
