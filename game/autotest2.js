Storage.prototype.setItem=()=>{};
G.go=function*(name,maxT=1600){const D=G.D,c=G.car,k=G.key;G.goTo(name);let P=(G.path()||[]).slice();if(!P.length)return [name,'no route'];
const X=i=>D.X0+D.RP[i*3]/4,Z=i=>-(D.Y0+D.RP[i*3+1]/4),W=a=>Math.atan2(Math.sin(a),Math.cos(a)),L=P.length-1;G.place(P[0]);
let i=0,t=0,stuck=0,ev=[],resets=0,rev=0,sink=0,seen=new Set();c.h=Math.atan2(X(P[Math.min(2,L)])-c.x,Z(P[Math.min(2,L)])-c.z);
while(t<maxT){while(i<L&&Math.hypot(X(P[i])-c.x,Z(P[i])-c.z)<Math.max(6,c.sp*.55))i++;
const a=P[Math.max(0,i-1)],b=P[i],l=Math.hypot(X(b)-X(a),Z(b)-Z(a))||1,tx=X(b)-(Z(b)-Z(a))/l*1.4,tz=Z(b)+(X(b)-X(a))/l*1.4;
if(i==L&&Math.hypot(tx-c.x,tz-c.z)<9)break;const e=W(Math.atan2(tx-c.x,tz-c.z)-c.h),j=Math.min(L,i+4),e2=Math.abs(W(Math.atan2(X(P[j])-c.x,Z(P[j])-c.z)-c.h));
let want=Math.max(5,20*(1-Math.min(1,Math.max(Math.abs(e),e2)*1.3)));const fx=Math.sin(c.h),fz=Math.cos(c.h);
for(const v of [...G.V,...G.PD]){const dx=v.x-c.x,dz=v.z-c.z,A=dx*fx+dz*fz,B=Math.abs(-dx*fz+dz*fx);if(A>0&&A<6+c.sp*1.3&&B<1.9)want=Math.min(want,Math.max(0,(A-5)*.8))}
if(rev>0){rev-=1/30;k.a=true;k.d=false;k.w=false;k.s=true}else{k.a=e>.04;k.d=e<-.04;k.w=c.sp<want;k.s=c.sp>want+1.5&&c.sp>.3}
G.sim(1/30);t+=1/30;if(!isFinite(c.x+c.y+c.z)){ev.push('NaN');break}if(c.sink>0)sink=1;for(const p of G.PD)if(p.fall)seen.add(p);
stuck=Math.abs(c.sp)<.7?stuck+1/30:0;if(stuck>9){rev=1.2;stuck=0;if(++resets>12){ev.push('stuck@'+[c.x|0,c.z|0]);break}}yield}
k.w=k.a=k.s=k.d=false;return [name,i>=L&&!ev.length&&t<maxT,Math.round(t),'blocked'+resets,'knocked'+seen.size,'water'+sink,ev.join()]};
G.o=[];G.it=null;G.run=ms=>{const e=performance.now()+ms;while(performance.now()<e&&G.o.length<G.D.sights.length){G.it=G.it||G.go(G.D.sights[G.o.length][0]);const r=G.it.next();if(r.done){G.o.push(r.value);G.it=null}}return JSON.stringify({n:G.o.length,ok:G.o.filter(a=>a[1]===true).length,o:G.o})};
