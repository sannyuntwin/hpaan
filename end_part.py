bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/Hpa-An_3D_map_with_sights.blend',compress=True)
os.makedirs(ROOT+'/sight_pictures',exist_ok=True)
for i,c in enumerate(cams):
    sc.camera=c; cF.hide_render=i>0; cL.hide_render=i>0; cN.hide_render=i<2
    k=1 if i<3 else .4; sc.render.resolution_x,sc.render.resolution_y=int(1600*k),int(900*k); bpy.context.view_layer.update()
    sc.render.filepath=f"{ROOT}/sight_pictures/{i:02d} {c.name.replace('Sight - ','')}.png"; bpy.ops.render.render(write_still=True)
W_,H_=640,360; pics=[f"{ROOT}/sight_pictures/{i:02d} {c.name.replace('Sight - ','')}.png" for i,c in enumerate(cams)][3:]
for s_ in range(0,len(pics),15):   # contact sheets for checking
    sh=np.ones((5*H_,3*W_,4),np.float32)
    for q,p in enumerate(pics[s_:s_+15]):
        im=bpy.data.images.load(p); a=np.empty(W_*H_*4,np.float32); im.pixels.foreach_get(a); rr=4-q//3; cc=q%3; sh[rr*H_:(rr+1)*H_,cc*W_:(cc+1)*W_]=a.reshape(H_,W_,4)
    im=bpy.data.images.new('sheet',3*W_,5*H_); im.pixels.foreach_set(sh.ravel()); im.filepath_raw=f'{ROOT}/sheet_{s_//15+1}.png'; im.file_format='PNG'; im.save()
print('objects',len(bpy.data.objects),'cams',len(cams))
