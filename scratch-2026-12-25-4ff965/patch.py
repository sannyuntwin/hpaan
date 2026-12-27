s=open('build_hpaan.py',encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("LEV-1.5)","LEV-5)")
r("noise=(noise-.5)*14","noise=(noise-.5)*14; fine=blur(rng.random((NY,NX)),2)-.5")
r("put(np.clip(noise+.4,0,1),(.29,.30,.11),.5)","put(np.clip(noise+.4,0,1),(.29,.30,.11),.18)")
r("(1+.25*np.clip(noise,-1,1))","(1+.05*np.clip(noise,-1,1)+.35*fine)")
r("cnt=0\n","cnt=0; TOPS=[]\n")
r("        cnt+=1\n","        cnt+=1; TOPS.append((q,q.min(0),q.max(0),max(p[2] for p in V[o:])))\n")
r("    np_+=1; lab=","""    base=None
    for q,a,b,tp in TOPS:
        if a[0]<=x<=b[0] and a[1]<=y<=b[1]:
            c=False
            for (ax,ay),(bx,by) in zip(q,np.roll(q,-1,0)):
                if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax: c=not c
            if c: base=max(base or -99,tp-.6)
    np_+=1; lab=""")
r("24 if 'Zwe Ka Bin' in nm else 18)","24 if 'Zwe Ka Bin' in nm else 18 if base is None else 12,base)")
r("c.objects.link(o)\nx,y=xy(16.8902634","o.visible_shadow=False; c.objects.link(o)\nx,y=xy(16.8902634")
r("su.energy=3.6","su.energy=5.0"); r("math.radians(-62)","math.radians(-112)")
r("(.50,.66,.85,1); bg.inputs[1].default_value=.65","(.42,.62,.90,1); bg.inputs[1].default_value=.5")
r("c.clip_start=.05","c.clip_start=.3")
r("(-45,-190,135),(0,-6,0),42)","(-42,-235,170),(0,-4,0),42)")
r(",0),35)]",",0),35),cam('Kyauk Ka Lat',gp(16.8163,97.6382,75),gp(16.8183,97.6407,22),35)]")
r("bpy.ops.wm.save_as_mainfile(","""for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active; sp.shading.type='MATERIAL'; sp.clip_start=.1; sp.clip_end=3000
            if sp.region_3d: sp.region_3d.view_perspective='CAMERA'
j,i=np.unravel_index(Z.argmax(),Z.shape); print('highest ground m',round(float(Z.max())),'at',gy[j]/KY+LA,gx[i]/KX+LO)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(""")
open('build_hpaan.py','w',encoding='utf8').write(s)
