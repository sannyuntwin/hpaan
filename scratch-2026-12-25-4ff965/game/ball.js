// ---------- footballs: one on every pitch. Positions are kept in pitch directions: u along, v across, y up
const balls=G.balls=[],BR=.2;let ballM=null,goals=0,kickAt=0;G.goals=()=>goals;try{goals=+localStorage.getItem('hpaan-goals')||0}catch(e){}
function initBalls(){const g=new Geo(),t=(1+sqrt(5))/2,I=[];for(const a of[-1,1])for(const b of[-t,t])I.push(norm([0,a,b]),norm([a,b,0]),norm([b,0,a]));const mid=(a,b)=>norm([a[0]+b[0],a[1]+b[1],a[2]+b[2]]),sub=(a,b,c,d)=>{if(d){const p=mid(a,b),q=mid(b,c),s=mid(c,a);sub(a,p,s,d-1);sub(p,b,q,d-1);sub(s,q,c,d-1);sub(p,q,s,d-1);return}const m=norm([a[0]+b[0]+c[0],a[1]+b[1]+c[1],a[2]+b[2]+c[2]]),k=I.some(v=>dot(v,m)>.935)?[24,24,28]:[246,246,242],o=g.n;for(const p of[a,b,c])g.v(p[0]*BR,p[1]*BR,p[2]*BR,...p,0,k,0,0,0);g.i.push(o,o+1,o+2)};
 for(let i=0;i<12;i++)for(let j=i+1;j<12;j++)for(let k=j+1;k<12;k++)if(dot(I[i],I[j])>.4&&dot(I[j],I[k])>.4&&dot(I[i],I[k])>.4){const f=dot(cross([0,1,2].map(q=>I[j][q]-I[i][q]),[0,1,2].map(q=>I[k][q]-I[i][q])),I[i])>0;sub(I[i],f?I[j]:I[k],f?I[k]:I[j],3)}ballM=g.up();
 for(const F of D.fields){const k=min(1,F[5]/50),b={F,hl:F[5],hw:F[6],gw:max(2,3.66*k),gh:max(2,2.44*k),gd:2*k+.4,k,ax:F[3],az:F[4],O:[[1,0,0],[0,1,0],[0,0,1]]};b.gy=[-1,1].map(s=>F.W(s*F[5],0,0)[1]);putBall(b,0,0);balls.push(b)}}
function putBall(b,u,v){b.u=u;b.v=v;b.vu=b.vv=b.vy=0;const p=b.F.W(u,v,0);b.x=p[0];b.z=p[2];b.y=p[1]+.04+BR;b.in=0;b.t=0;b.out=0;b.cd=0}
const loc=(b,x,z)=>b.F.at(x,z),lv=(b,x,z)=>[x*b.ax+z*b.az,x*b.az-z*b.ax];
function cheer(){burst(1100,1.3,.22);burst(600,1.6,.2);if(ac)[523,659,784,1047].forEach((f,i)=>{const o=ac.createOscillator(),g=ac.createGain(),t=ac.currentTime+i*.13;o.frequency.value=f;g.gain.setValueAtTime(.12,t);g.gain.exponentialRampToValueAtTime(.001,t+.6);o.connect(g);g.connect(G.master);o.start(t);o.stop(t+.6)})}
function stepBalls(dt){for(const b of balls){if(hypot(b.x-pl.x,b.z-pl.z)>220)continue;b.cd=max(0,b.cd-dt);
 if(b.in){b.t-=dt;if(b.t<=0){const s=b.in;putBall(b,s*(b.hl-17*b.k),0);continue}}
 // me, on foot: running into the ball pushes it along
 const hit=(u,v,vu,vv,R,e,add)=>{const du=b.u-u,dv=b.v-v,d=hypot(du,dv)||.001;if(d>R)return false;const nu=du/d,nv=dv/d,r=(b.vu-vu)*nu+(b.vv-vv)*nv;b.u+=nu*(R-d);b.v+=nv*(R-d);if(r<0){b.vu-=nu*(r*(1+e)-add);b.vv-=nv*(r*(1+e)-add)}return true};
 if(!b.in&&!b.cd){if(foot){if(b.y-BR<me.y+1.5){const p=loc(b,me.x,me.z),q=lv(b,me.vx,me.vz);if(hit(p[0],p[1],q[0],q[1],.33+BR,.15,me.sp>1?.5:0)&&me.sp>1&&hypot(b.vu,b.vv)>me.sp+2.2){const k=(me.sp+2.2)/hypot(b.vu,b.vv);b.vu*=k;b.vv*=k}}}
  for(const c of[car,...V])if(abs(c.x-b.x)<5&&abs(c.z-b.z)<5&&b.y-BR<c.y+1.3&&(c==car||c.park||c.sp>0)){const T=VT[c.ty],f=clamp((b.x-c.x)*sin(c.h)+(b.z-c.z)*cos(c.h),-T.L,T.L),p=loc(b,c.x+sin(c.h)*f,c.z+cos(c.h)*f),w=c==car?[c.vx,c.vz]:c.park?[0,0]:[sin(c.h)*c.sp,cos(c.h)*c.sp],q=lv(b,...w),s=hypot(...w);if(hit(p[0],p[1],q[0],q[1],T.r+BR,.35,0)&&s>6)b.vy=max(b.vy,min(7,s*.25))}
  // people on the pitch pass it back
  for(const p of PD)if(!p.fall&&abs(p.x-b.x)<.75&&abs(p.z-b.z)<.75&&b.y-BR<p.y+1.2){const o=loc(b,p.x,p.z);if(hypot(b.u-o[0],b.v-o[1])>.62)continue;const m=foot&&hypot(me.x-p.x,me.z-p.z)<45?loc(b,me.x,me.z):[0,0],du=m[0]-o[0],dv=m[1]-o[1],d=hypot(du,dv)||1,s=min(13,5+d*.32);b.vu=du/d*s;b.vv=dv/d*s;b.vy=1.4;b.u=o[0]+du/d*.66;b.v=o[1]+dv/d*.66;p.h=atan2(b.ax*du+b.az*dv,b.az*du-b.ax*dv);b.cd=.12;burst(260,.08,.15);break}}
 const ou=b.u;b.vy-=9.8*dt;const dr=1-.09*hypot(b.vu,b.vv)*dt*.35;b.vu*=dr;b.vv*=dr;b.u+=b.vu*dt;b.v+=b.vv*dt;b.y+=b.vy*dt;
 let gr=b.F.W(b.u,b.v,0);const G_=max(gr[1]+(abs(b.u)<b.hl+3&&abs(b.v)<b.hw+3?.04:0),surface(gr[0],gr[2],b.y).h)+BR;
 if(b.y<=G_){b.y=G_;if(b.vy<-1.1){if(b.vy<-3)burst(200,.05,.06);b.vy*=-.58;b.vu*=.93;b.vv*=.93}else{b.vy=0;const s=hypot(b.vu,b.vv),q=s?max(0,s-(1.1+s*.28)*dt)/s:0;b.vu*=q;b.vv*=q}}
 // goals: posts, bar and net
 const s=b.u>0?1:-1,y0=b.gy[s>0?1:0],h=b.y-y0,au=abs(b.u),av=abs(b.v);
 if(b.in){const U=s*b.hl,d=max(0,au-b.hl);if(d>b.gd-BR-.05){b.u=s*(b.hl+b.gd-BR-.05);b.vu*=-.1;b.vv*=.6}if(d<BR&&b.vu*s<0){b.u=U+s*BR;b.vu=0}if(av>b.gw-BR){b.v=Math.sign(b.v)*(b.gw-BR);b.vv*=-.1}const top=b.gh*(1-d/b.gd)-BR+.1;if(h>top&&h>BR+.1){b.y=max(G_,y0+max(top,0));b.vy=min(b.vy,0);b.vu*=.9}}
 else if(au>b.hl-1&&au<b.hl+b.gd+.6&&av<b.gw+.6&&h<b.gh+.6){
  for(const[v0,v1,h0,h1]of[[-b.gw,-b.gw,0,b.gh],[b.gw,b.gw,0,b.gh],[-b.gw,b.gw,b.gh,b.gh]]){const cv_=clamp(b.v,v0,v1),ch=clamp(h,h0,h1),du=b.u-s*b.hl,dv=b.v-cv_,dh=h-ch,d=hypot(du,dv,dh)||.001,R=BR+.06;if(d<R){const n=[du/d,dv/d,dh/d],r=b.vu*n[0]+b.vv*n[1]+b.vy*n[2];b.u+=n[0]*(R-d);b.v+=n[1]*(R-d);b.y+=n[2]*(R-d);if(r<0){b.vu-=1.6*r*n[0];b.vv-=1.6*r*n[1];b.vy-=1.6*r*n[2];if(r<-2){burst(1500,.25,.25);b.post=(b.post||0)+1}}}}
  if(abs(b.u)>b.hl&&abs(ou)<=b.hl&&abs(b.v)<b.gw&&b.y-y0<b.gh){b.in=s;b.t=2.8;goals++;try{localStorage.setItem('hpaan-goals',goals)}catch(e){}toast('GOAL!  Goals scored: '+goals);cheer();hudT=0}
  else if(abs(b.u)>b.hl+.1){const d=abs(b.u)-b.hl;if(d<b.gd+BR&&abs(b.v)<b.gw+BR&&b.y-y0<b.gh*(1-d/b.gd)+BR){if(abs(ou)>=b.hl+b.gd+BR-.3&&b.vu*s<0){b.u=s*(b.hl+b.gd+BR);b.vu*=-.3}else if(abs(b.v)>b.gw-.3){b.v=Math.sign(b.v)*(b.gw+BR);b.vv*=-.3}else{b.vy=max(b.vy,.5);b.vu+=s*6*dt;b.y+=dt*2}}}}
 gr=b.F.W(b.u,b.v,0);const w=hitB(gr[0],gr[2],BR,b.y);if(w){const n=lv(b,w[0],w[1]),l=hypot(...n)||1,r=(b.vu*n[0]+b.vv*n[1])/l;b.u+=n[0];b.v+=n[1];if(r<0){b.vu-=1.55*r*n[0]/l;b.vv-=1.55*r*n[1]/l}gr=b.F.W(b.u,b.v,0)}
 const mx=gr[0]-b.x,mz=gr[2]-b.z,l=hypot(mx,mz);b.x=gr[0];b.z=gr[2];if(l>1e-5&&l<2){const a=l/BR,k=[mz/l,0,-mx/l],c=cos(a),n=sin(a);b.O=b.O.map(v=>{const x=cross(k,v),d=dot(k,v)*(1-c);return norm(v.map((q,i)=>q*c+x[i]*n+k[i]*d))})}
 // lost balls come back
 if(!b.in){const o=max(abs(b.u)-b.hl,abs(b.v)-b.hw);b.out=o>5&&hypot(b.vu,b.vv)<.6?b.out+dt:0;if(o>45||b.out>4||waterAt(b.x,b.z)>b.y||!isFinite(b.u+b.v+b.y))putBall(b,isFinite(b.u)?clamp(b.u,-b.hl+4,b.hl-4):0,isFinite(b.v)?clamp(b.v,-b.hw+3,b.hw-3):0)}}}
const nearBall=()=>foot?balls.find(b=>!b.in&&hypot(b.x-me.x,b.z-me.z)<2.1&&abs(b.y-me.y)<1.8):null,onField=()=>balls.find(b=>{const p=loc(b,pl.x,pl.z);return abs(p[0])<b.hl+15&&abs(p[1])<b.hw+15});
function kickDown(){if(foot&&!kickAt)kickAt=time||.001}
function kickUp(){if(!kickAt)return;const p=clamp((time-kickAt)/.8,0,1);kickAt=0;const b=nearBall();if(b)kick(b,p)}
function kick(b,p){const y=cam.yaw+cam.off,s=10+p*16,q=lv(b,sin(y)*s+me.vx*.4,cos(y)*s+me.vz*.4);b.vu=q[0];b.vv=q[1];b.vy=1.2+p*4.6;b.cd=.35;me.h=y;me.kick=.3;burst(180,.12,.3+p*.2)}G.kick=kick;G.nearBall=nearBall;
function drawBalls(u){if(ballM)for(const b of balls)if(hypot(b.x-pl.x,b.z-pl.z)<190){const O=b.O;gl.uniformMatrix4fv(u.uM,false,new Float32Array([...O[0],0,...O[1],0,...O[2],0,b.x,b.y,b.z,1]));put(ballM)}}
