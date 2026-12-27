import json,sys,collections,os,bpy,numpy as np
d=json.load(open(sys.argv[-2],encoding='utf8'))['elements']
C=collections.Counter
for k in('building','highway','natural','waterway','landuse','leisure','water','railway','place'):
    print(k,dict(C(e['type'][0]+':'+e['tags'][k] for e in d if k in e.get('tags',{})).most_common(14)))
for e in d:
    t=e.get('tags',{})
    if e['type']=='relation' and t.get('natural')=='water': print('REL',e['id'],t.get('name:en',t.get('name','')).encode('ascii','replace'),[(m['role'],len(m.get('geometry',[])),) for m in e['members']][:12],len(e['members']))
    if e['type']=='node' or t.get('height') or (t.get('building:levels')): print(e['type'],{k:v.encode('ascii','replace').decode() for k,v in t.items() if k in('name','name:en','place','natural','ele','height','building:levels','amenity')},e.get('lat'),e.get('lon'))
T=sys.argv[-1]; rows=[]
for y in range(3705,3709):
    r=[]
    for x in range(6316,6320):
        im=bpy.data.images.load(os.path.join(T,f'13_{x}_{y}.png')); im.colorspace_settings.name='Non-Color'
        a=np.empty(256*256*4,np.float32); im.pixels.foreach_get(a); a=np.rint(a.reshape(256,256,4)[::-1]*255)
        r.append(a[...,0]*256+a[...,1]+a[...,2]/256-32768)
    rows.append(np.hstack(r))
h=np.vstack(rows); print('H',h.shape,h.min(),h.max(),np.percentile(h,[1,10,25,50,75,90,99]))
