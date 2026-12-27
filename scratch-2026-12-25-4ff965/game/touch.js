// ---------- phones and tablets: touch controls
let touch=false;const ICON={view:'<path d="M3 8h4l2-3h6l2 3h4v11H3z"/><circle cx="12" cy="13" r="3.6"/>',road:'<path d="M5 12a7 7 0 1 0 2.2-5.1M7 3v4.4h4.4"/>',snd:'<path d="M4 9.5v5h3.5L12 18.500V5.500L7.500 9.500zM15.500 9a4.200 4.200 0 0 1 0 6M18 6.500a8 8 0 0 1 0 11"/>',mute:'<path d="M4 9.500v5h3.500L12 18.500V5.500L7.500 9.500zM16 9.500l5 5M21 9.500l-5 5"/>'},svg=k=>`<svg viewBox="0 0 24 24">${ICON[k]}</svg>`;
function setTouch(){if(touch)return;touch=G.touch=true;document.body.classList.add('touch');$('#bview').innerHTML=svg('view');$('#broad').innerHTML=svg('road');$('#bsnd').innerHTML=svg('snd');if(lvl<2){lvl=2;Q=QL[2]}}
const nextView=()=>{cam.mode=(cam.mode+1)%3;cam.r=0},toRoad=()=>{if(foot){const n=nearNode(me.x,me.z),k=rep[n.i];Object.assign(me,{x:px[k],y:py[k]+.1,z:pz[k],vx:0,vz:0,vy:0,air:false,swim:false})}else respawn();toast('Back on the road')},sound=()=>{if(!ac)return;mute=!mute;G.master.gain.value=mute?0:.5;if(touch)$('#bsnd').innerHTML=svg(mute?'mute':'snd');toast(mute?'Sound off':'Sound on')};
const letGo=()=>{for(const k in key)key[k]=false;key.sx=key.sy=0;hornOn(false);stickOff();document.querySelectorAll('#pad .on').forEach(b=>b.classList.remove('on'))};
function hold(id,on,off){const b=$(id);let p=null;const up=e=>{if(e.pointerId!==p)return;p=null;b.classList.remove('on');off&&off()};b.addEventListener('pointerdown',e=>{e.preventDefault();if(p!==null)up({pointerId:p});p=e.pointerId;try{b.setPointerCapture(p)}catch(_){}b.classList.add('on');on()});for(const t of['pointerup','pointercancel','lostpointercapture'])b.addEventListener(t,up)}
const kb=(id,k)=>hold(id,()=>key[k]=true,()=>key[k]=false);kb('#bgas','w');kb('#bbrk','s');kb('#bslide','hb');kb('#bjump','hb');hold('#bhorn',()=>hornOn(true),()=>hornOn(false));
for(const[i,f]of[['#bdoor',()=>useDoor()],['#bview',nextView],['#broad',toRoad],['#bsnd',sound]])$(i).onclick=()=>{if(started){f();hudT=0}};$('#bclose').onclick=()=>closeMap();$('#mini').onclick=()=>{if(started){letGo();openMap()}};
// the stick appears under the left thumb: it steers, or walks
let sp_=null,sc=[0,0];const zone=$('#stick'),ring=$('#ring'),knob=$('#knob'),SR=52;
function stickOff(){sp_=null;key.sx=key.sy=0;ring.style.transform=knob.style.transform='';ring.classList.remove('on')}
function stickTo(e){let x=e.clientX-sc[0],y=e.clientY-sc[1];const l=hypot(x,y);if(l>SR){x*=SR/l;y*=SR/l}knob.style.transform=`translate(${x}px,${y}px)`;const m=hypot(x,y)/SR,d=m<.12?0:(m-.12)/.88/m;key.sx=x/SR*d;key.sy=-y/SR*d}
zone.addEventListener('pointerdown',e=>{e.preventDefault();if(sp_!==null)return;sp_=e.pointerId;try{zone.setPointerCapture(sp_)}catch(_){}const r=ring.getBoundingClientRect(),z=zone.getBoundingClientRect(),q=SR+14;sc=[clamp(e.clientX,z.left+q,max(z.left+q,z.right-q)),clamp(e.clientY,z.top+q,z.bottom-q)];ring.style.transform=`translate(${sc[0]-r.left-r.width/2}px,${sc[1]-r.top-r.height/2}px)`;ring.classList.add('on');stickTo(e)});
zone.addEventListener('pointermove',e=>{if(e.pointerId===sp_)stickTo(e)});for(const t of['pointerup','pointercancel','lostpointercapture'])zone.addEventListener(t,e=>{if(e.pointerId===sp_)stickOff()});
if(matchMedia('(pointer:coarse)').matches)setTouch();addEventListener('pointerdown',e=>{if(e.pointerType=='touch')setTouch()},true);
for(const t of['contextmenu','gesturestart'])addEventListener(t,e=>{if(touch)e.preventDefault()});
// calls, screen lock and switching apps
let wl=null;const awake=async()=>{try{wl=await navigator.wakeLock.request('screen')}catch(e){}};
function phoneStart(){if(!touch)return;awake();try{const r=document.documentElement.requestFullscreen?.({navigationUI:'hide'});r&&r.catch(()=>{})}catch(e){}}
document.addEventListener('visibilitychange',()=>{if(document.hidden){letGo();ac&&ac.suspend()}else{ac&&ac.resume();if(started&&touch)awake()}});
cv.addEventListener('webglcontextlost',e=>{e.preventDefault();toast('Reloading the game…')});cv.addEventListener('webglcontextrestored',()=>location.reload());
