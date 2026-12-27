import sys
R=sys.argv[1]; s=open(R+'/game/game_v2.js',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("async function load(){","async function load(){if(!window.DecompressionStream)throw Error('This browser is too old for the game. Please update Chrome, or on iPhone update iOS to 16.4 or newer.');")
r("sr=(K.d?1:0)-(K.a?1:0)","sr=clamp((K.d?1:0)-(K.a?1:0)+(K.sx||0),-1,1)")
r("f=(key.w?1:0)-(key.s?1:0),r=(key.d?1:0)-(key.a?1:0),l=hypot(f,r)||1,run=key.run","f=(key.w?1:0)-(key.s?1:0)+(key.sy||0),r=(key.d?1:0)-(key.a?1:0)+(key.sx||0),l=max(1,hypot(f,r)),run=key.run||hypot(key.sx||0,key.sy||0)>.93")
r("sh:0,n:.5}]","sh:0,n:.5},{res:.44,tree:220,bld:850,sh:0,n:.35}]")
r("t=1/Math.tan(cam.fov*PI/360),as=w/h,","as=w/h,t=1/Math.tan(cam.fov*PI/360)*clamp(.55+.45*as,.72,1),")
r("click anywhere on the map. Press M to close.</p>'","'+(touch?'tap':'click')+' anywhere on the map.'+(touch?'':' Press M to close.')+'</p>'")
r("'Press M to choose where to go'","(touch?'Tap the map to pick a place':'Press M to choose where to go')")
r("$('#hint').textContent=foot?(v?'F: get in the '+VT[v.ty].n:me.swim?'Swim to the shore':''):'';","$('#hint').textContent=foot?(v&&!touch?'F: get in the '+VT[v.ty].n:me.swim?'Swim to the shore':''):'';document.body.classList.toggle('foot',foot);if(touch){const b=$('#bdoor');b.textContent=foot?'Get in':'Get out';b.style.visibility=!foot||v?'visible':'hidden'}")
# big map labels stay readable when the map is small
r("paintBig(){const c=","paintBig(){const mf=clamp($('#big').width/($('#big').clientWidth||700)/2.17,1,3),c=")
r("c.font='bold 21px Trebuchet MS'","c.font=`bold ${21*mf}px Trebuchet MS,sans-serif`")
r("c.arc(x,y,9,0,7)","c.arc(x,y,9*mf**.6,0,7)"); r("abs(u[1]-y)<22&&","abs(u[1]-y)<22*mf&&"); r("abs(Z(-o[2])-y)<18&&","abs(Z(-o[2])-y)<18*mf&&")
r("lx=x+16+w>bigC.width?x-16-w:x+16","lx=x+16*mf+w>bigC.width?x-16*mf-w:x+16*mf"); r("c.lineWidth=5;c.strokeStyle='#12262acc'","c.lineWidth=5*mf;c.strokeStyle='#12262acc'"); r("lx,y+7)","lx,y+7*mf)",2)
r("c.rotate(PI-pl.h);c.fillStyle='#fff';c.strokeStyle='#000'","c.rotate(PI-pl.h);c.scale(mf,mf);c.fillStyle='#fff';c.strokeStyle='#000'")
r("foot?'none':'block';$('#speed b')","foot?'none':'';$('#speed b')")
r("if(e.code=='KeyC'){cam.mode=(cam.mode+1)%3;cam.r=0}","if(e.code=='KeyC')nextView();")
a=s.index("if(e.code=='KeyR'){"); b=s.index("if(e.code=='KeyM')"); s=s[:a]+"if(e.code=='KeyR')toRoad();"+s[b:]
a=s.index("if(e.code=='KeyN'&&ac){"); b=s.index("});\naddEventListener('keyup'"); s=s[:a]+"if(e.code=='KeyN')sound()"+s[b:]
r("addEventListener('blur',()=>{for(const k in key)key[k]=false;hornOn(false)});","addEventListener('blur',()=>letGo());")
a=s.index("let drag=null;"); b=s.index("(async()=>{const b=$('#go')")
s=s[:a]+"""let drag=null;cv.addEventListener('pointerdown',e=>{if(drag)return;drag=[e.clientX,e.clientY,e.pointerId];try{cv.setPointerCapture(e.pointerId)}catch(_){}});cv.addEventListener('pointermove',e=>{if(!drag||drag[2]!==e.pointerId)return;const k=touch?1.5:1;cam.off-=(e.clientX-drag[0])*.005*k;cam.pit=clamp(cam.pit+(e.clientY-drag[1])*.004*k,-.25,1.1);drag=[e.clientX,e.clientY,e.pointerId];cam.idle=0});for(const t of['pointerup','pointercancel','lostpointercapture'])cv.addEventListener(t,e=>{if(drag&&drag[2]===e.pointerId)drag=null});
"""+open(R+'/game/touch.js',encoding='utf8').read()+s[b:]
r("if(G.fr=!G.fr)mini()","G.fr=(G.fr||0)+1;if(G.fr%(touch?4:2)==0)mini()")
r("if(started&&document.hasFocus()){","if(started&&(touch?!document.hidden:document.hasFocus())){")
r("if(slow>2.5&&lvl<4)","if(slow>(touch?1.5:2.5)&&lvl<(touch?5:4))")
r("b.blur();audio();","b.blur();document.body.classList.add('play');phoneStart();audio();")
open(R+'/game/game.js','w',encoding='utf8').write(s)
h=open(R+'/game/template_v2.html',encoding='utf8').read()
def t(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a); h=h.replace(a,b)
t('content="width=device-width,initial-scale=1"','content="width=device-width,initial-scale=1,viewport-fit=cover"')
t("user-select:none}","user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;overscroll-behavior:none;touch-action:manipulation}")
t("</style>","""#pad,#bclose,.t{display:none}#gl{touch-action:none}
.touch{--l:max(12px,env(safe-area-inset-left));--r:max(12px,env(safe-area-inset-right));--t:max(10px,env(safe-area-inset-top));--b:max(14px,env(safe-area-inset-bottom))}
.touch .t{display:table}.touch .k{display:none}.touch.play #pad{display:block}
.touch #mini{left:var(--l);top:var(--t);bottom:auto;width:104px;height:104px;pointer-events:auto}
.touch #where{left:calc(var(--l) + 116px);top:var(--t);bottom:auto;right:180px;font-size:15px;line-height:1.25}.touch #where small{font-size:12px}
.touch #speed{left:calc(var(--l) + 116px);right:auto;top:calc(var(--t) + 58px);bottom:auto;display:flex;align-items:baseline;gap:5px}.touch #speed b{font-size:34px}
.touch #found{right:var(--r);top:calc(var(--t) + 52px);font-size:14px;max-width:210px}.touch #found small{font-size:12px}
.touch #credit{left:0;right:0;text-align:center;font-size:9px;bottom:1px}.touch #toast{top:34%;width:76%}.touch #hint{bottom:auto;top:52%}
#toast{z-index:1}#map,#start{z-index:3}.touch #toast{width:auto;max-width:76%;background:#12303acc;border-radius:8px;padding:5px 16px;font-size:17px}.touch:not(.play) .hud:not(#credit){visibility:hidden}
#pad>*{position:fixed;touch-action:none}#pad button{padding:0;color:#fff;background:#12303a99;border:2px solid #ffffff66;border-radius:50%;font-size:14px;display:flex;align-items:center;justify-content:center;text-shadow:0 1px 2px #0008}#pad button:hover{background:#12303a99}#pad button.on,#pad button:active{background:#ffbf47;color:#1b1408;text-shadow:none}
#pad svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
#stick{left:0;bottom:0;width:44vw;max-width:360px;height:min(52vh,300px)}#ring{position:absolute;left:calc(var(--l) + 8px);bottom:calc(var(--b) + 8px);width:124px;height:124px;border-radius:50%;border:2px solid #ffffff66;background:#12303a55}#ring.on{border-color:#fff}#knob{position:absolute;left:33px;top:33px;width:54px;height:54px;border-radius:50%;background:#f6f1e4cc}
#bgas{width:88px;height:88px;right:var(--r);bottom:calc(var(--b) + 10px)}#bbrk{width:72px;height:72px;right:calc(var(--r) + 98px);bottom:var(--b)}#pad #bgas{background:#2c7a4baa;font-size:18px}#pad #bbrk{background:#a33a2aaa;font-size:15px}#pad #bgas.on,#pad #bbrk.on{background:#ffbf47}
#bslide{width:58px;height:58px;right:calc(var(--r) + 84px);bottom:calc(var(--b) + 82px)}#bhorn{width:58px;height:58px;right:var(--r);bottom:calc(var(--b) + 108px)}#bjump{width:80px;height:80px;right:var(--r);bottom:calc(var(--b) + 10px)}
#pad #bdoor{width:auto;height:44px;padding:0 16px;border-radius:22px;right:calc(var(--r) + 150px);bottom:calc(var(--b) + 92px)}.foot #pad #bdoor{height:56px;border-radius:28px;font-size:18px;background:#ffbf47;color:#1b1408;text-shadow:none;right:calc(var(--r) + 92px);bottom:calc(var(--b) + 22px)}
#bjump,.foot #bgas,.foot #bbrk,.foot #bslide,.foot #bhorn{visibility:hidden}.foot #bjump{visibility:visible}
#bview,#broad,#bsnd{width:46px;height:46px;top:var(--t)}#bsnd{right:var(--r)}#broad{right:calc(var(--r) + 54px)}#bview{right:calc(var(--r) + 108px)}
.touch #start div{max-height:100%;overflow:auto;touch-action:pan-y}.touch #map #list{touch-action:pan-y;max-height:92%}.touch #list a{padding:12px 9px}
.touch #bclose{display:block;position:fixed;right:var(--r);top:var(--t);padding:10px 20px;font-size:16px;z-index:4}
@media(orientation:portrait){.touch #where{right:12px;top:calc(var(--t) + 52px);left:calc(var(--l) + 116px)}.touch #speed{left:var(--l);top:calc(var(--t) + 110px)}.touch #found{top:calc(var(--t) + 108px)}#map{flex-direction:column;gap:10px;justify-content:flex-start;padding:62px 12px 12px}#map canvas{height:auto;width:min(100%,46vh)}#map #list,.touch #map #list{width:100%;flex:1;min-height:0;max-height:none}#pad #bdoor{right:var(--r);bottom:calc(var(--b) + 176px)}}
@media(max-width:560px){h1{font-size:46px}}
@media(max-height:480px){h1{font-size:34px;margin-bottom:4px}#start p{font-size:14px;margin-bottom:6px}#start table{margin-bottom:8px;border-spacing:0 1px;font-size:14px}#start div{padding:10px 24px}#start{align-items:center}#map canvas{height:88vh}}
</style>""")
t("<table><tr><td>W A S D","""<table class="t"><tr><td>Left thumb</td><td>Steer, or walk (push far to run)</td></tr><tr><td>Gas / Brake</td><td>Drive. Hold Brake to go backwards</td></tr><tr><td>Get out</td><td>Walk around, or take another vehicle</td></tr><tr><td>Round map</td><td>Tap it to choose where to go</td></tr><tr><td>Swipe</td><td>Look around</td></tr></table>
<table class="k"><tr><td>W A S D""")
t('<div id="map">','''<div id="pad"><div id="stick"><div id="ring"><div id="knob"></div></div></div><button id="bgas">Gas</button><button id="bbrk">Brake</button><button id="bslide">Slide</button><button id="bhorn">Horn</button><button id="bjump">Jump</button><button id="bdoor">Get out</button><button id="bview" aria-label="Change camera"></button><button id="broad" aria-label="Back to the road"></button><button id="bsnd" aria-label="Sound on or off"></button></div>
<div id="map"><button id="bclose">Close</button>''')
open(R+'/game/template.html','w',encoding='utf8').write(h)
