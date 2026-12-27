import sys,json
for e in json.load(sys.stdin)['elements']:
    c=e.get('center',e); t=e['tags']
    print(e['type'][0],e['id'],'%.5f %.5f'%(c['lat'],c['lon']),'IN' if 16.79<c['lat']<16.925 and 97.58<c['lon']<97.70 else 'out',ascii({k:v for k,v in t.items() if k in('name','name:en','tourism','historic','natural','waterway','amenity','leisure','ele','religion','alt_name')}))
