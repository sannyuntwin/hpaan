import bpy,sys,os,numpy as np
ROOT,a,b=sys.argv[-3],int(sys.argv[-2]),int(sys.argv[-1]); sc=bpy.context.scene; os.makedirs(ROOT+'/sight_pictures',exist_ok=True); P=[]
for f in range(a,b+1):
    sc.frame_set(f); k=1 if f<4 else .4; sc.render.resolution_x,sc.render.resolution_y=int(1600*k),int(900*k)
    n=[m.name for m in sc.timeline_markers if m.frame==f][0]; q=f'{ROOT}/sight_pictures/{f:02d} {n}.png'; sc.render.filepath=q; bpy.ops.render.render(write_still=True)
    if f>3: P.append(q)
sh=np.ones((5*360,3*640,4),np.float32)
for i,q in enumerate(P):
    im=bpy.data.images.load(q); v=np.empty(640*360*4,np.float32); im.pixels.foreach_get(v); R=4-i//3; C=i%3; sh[R*360:R*360+360,C*640:C*640+640]=v.reshape(360,640,4)
im=bpy.data.images.new('s',1920,1800); im.pixels.foreach_set(sh.ravel()); im.filepath_raw=f'{ROOT}/sheet_{1 if a<4 else 2}.png'; im.file_format='PNG'; im.save(); print('SHOTS',a,b,len(P))
