p='build_hpaan_sights.py'; s=open(p,encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("z1=float(zz.max())+h;","z1=max(float(zz.mean())+h,float(zz.max())+1.5);")
a=s.index("def face(o):"); b=s.index("def label(s,x")
s=s[:a]+"""DIR=bpy.data.objects.new('Sign direction',None); DIR.empty_display_size=.01; sc.collection.objects.link(DIR)
def face(o):   # signs copy the direction of the current tour camera
    k=o.constraints.new('COPY_ROTATION'); k.target=DIR
"""+s[b:]
r("cS,cF,cN=coll('Sight models'),coll('Sight signs - far view'),coll('Sight signs - close view')","cS,cF,cT2,cN=coll('Sight models'),coll('Sight signs - far view'),coll('Sight signs - town view'),coll('Sight signs - close view')")
a=s.index("    x_=0") if "    x_=0" in s else None
r("prof2=[(2.2,0,0),(2.2,.8,0),(1.7,.8,1),(1.25,2.0,1),(.9,3.1,1),(.35,3.4,2),(.62,3.9,2),(.5,4.5,2),(0.02,5.0,2)]","prof2=[(2.6,0,0),(2.6,.25,0),(2.4,.3,1),(2.3,.9,1),(1.15,1.15,1),(1.3,2.4,1),(1.05,2.85,1),(.4,3.0,2),(.78,3.5,2),(.7,4.0,2),(.35,4.4,3),(.02,4.8,3)]")
r("mat('Statue skin',(.85,.78,.66))]","mat('Statue skin',(.85,.74,.58)),mat('Statue hair',(.03,.025,.02))]")
r("    INFO.append(","    if 16.875<la<16.896: pin(n+' town',x,y,z+15,75,cT2); label(n,x,y,z+97,30,cT2)\n    INFO.append(")
r("cN.hide_render=True; bpy.context.view_layer.layer_collection.children[cN.name].hide_viewport=True\n","")
r("(0,-12,0),42)","(0,-8,0),54)"); r("gp(16.8755,97.6245,520),gp(16.8868,97.6325,0),30)","gp(16.8655,97.6235,760),gp(16.8848,97.6312,0),32)")
r("sc.camera=cams[0]\nsc.render.engine","""def key(o,path,fr,val,idx=-1):
    if idx>=0: getattr(o,path)[idx]=val
    else: setattr(o,path,val)
    o.keyframe_insert(path,index=idx,frame=fr)
bpy.context.preferences.edit.keyframe_new_interpolation_type='CONSTANT'
for i,c in enumerate(cams):
    m=sc.timeline_markers.new(c.name.replace('Sight - ',''),frame=i+1); m.camera=c
    for ax in range(3): key(DIR,'rotation_euler',i+1,c.rotation_euler[ax],ax)
for co,vis in((cF,[1,0,0,0]),(cL,[1,0,0,0]),(cT2,[0,1,1,0]),(cN,[0,0,0,1])):
    for o in co.objects:
        for q in(0,1,3):
            for pa in('hide_render','hide_viewport'): key(o,pa,q+1,not vis[q])
sc.frame_start,sc.frame_end=1,len(cams); sc.render.fps=1; sc.frame_set(1)
sc.camera=cams[0]
sc.render.engine""") if "sc.camera=cams[0]\nsc.render.engine" in s else None
a=s.index("os.makedirs(ROOT+'/sight_pictures'"); s=s[:a]+"print('objects',len(bpy.data.objects),'cams',len(cams),'marker cams',sum(m.camera is not None for m in sc.timeline_markers))\n"
assert "def key(" in s
open(p,'w',encoding='utf8').write(s)
