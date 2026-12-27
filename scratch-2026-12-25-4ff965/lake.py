import json
d=json.load(open('mapdata/osm/hpaan_map.json',encoding='utf8'))['elements']
la,lo=16.8183061,97.6406921
for e in d:
    t=e.get('tags',{})
    g=[p for m in e.get('members',[]) for p in m.get('geometry',[]) if p] or [p for p in e.get('geometry',[]) if p]
    if not g: continue
    a=[p['lat'] for p in g]; b=[p['lon'] for p in g]
    near=min(a)-.0005<la<max(a)+.0005 and min(b)-.0005<lo<max(b)+.0005 and max(a)-min(a)<.03
    if t.get('landuse')=='basin' or (near and not t.get('building')):
        print('NEAR' if near else '    ',e['type'],e['id'],ascii({k:v for k,v in t.items() if k in('landuse','natural','water','basin','highway','place','name:en','leisure','intermittent')}),'%.4f %.4f size %dx%dm'%(sum(a)/len(a),sum(b)/len(b),(max(b)-min(b))*106500,(max(a)-min(a))*110660),[m['role'] for m in e.get('members',[])])
