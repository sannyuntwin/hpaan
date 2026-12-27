s=open('build_hpaan.py',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("S,W,N,E=16.790,97.580,16.925,97.700","S,W,N,E=16.725,97.485,16.985,97.765")
r("els=json.load(open(ROOT+'/mapdata/osm/hpaan_map.json',encoding='utf8'))['elements']","els=list({(e['type'],e['id']):e for p in 'ab' for e in json.load(open(f'{ROOT}/mapdata/osm/part_{p}.json',encoding='utf8'))['elements']}.values())")
r("range(3705,3709)","range(3703,3710)"); r("range(6316,6320)","range(6314,6321)"); r("3705*256","3703*256"); r("6316*256","6314*256")
r("NX,NY=540,630","NX,NY=960,930"); r("step=18","step=22")
r(".get('landuse')=='basin')]",".get('landuse')=='basin') or (e['type']=='way' and e.get('tags',{}).get('leisure')=='swimming_pool')]")
r("if big and river is not None: lev=river","if big: print('big water',e['id'],e['tags'].get('water'),round(lev,1))\n    if big and river is not None and abs(lev-river)<4: lev=river")
r("24 if 'Zwe Ka Bin' in nm","26 if 'Zwe Ka Bin' in nm or 'Shweyinhmyaw' in nm")
a=s.index("# ---- labels"); b=s.index("# ---- light, sky, cameras")
s=s[:a]+open('sights_part.py',encoding='utf8').read()+s[b:]
a=s.index("cams=[cam("); b=s.index("sc.render.engine=")
s=s[:a]+open('cams_part.py',encoding='utf8').read()+s[b:]
a=s.index("bpy.ops.wm.save_as_mainfile(")
s=s[:a]+open('end_part.py',encoding='utf8').read()
r("sp.clip_end=3000","sp.clip_end=5000")
open('build_hpaan_sights.py','w',encoding='utf8').write(s)
