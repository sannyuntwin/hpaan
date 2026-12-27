import json,sys,re
sys.stdout.reconfigure(encoding='utf8')
R=sys.argv[1]; seen=set()
for f in('hpaan_map','part_a','part_b'):
    d=json.load(open(f'{R}/mapdata/osm/{f}.json',encoding='utf8')); print(f,len(d['elements']))
    for e in d['elements']:
        t=e.get('tags') or {}; s=' '.join(map(str,t.values()))
        if (e['type'],e['id']) in seen: continue
        if t.get('amenity') in('university','college','school') and t.get('amenity')!='school' or t.get('building') in('university','college') or re.search(r'universit|college|institut|academy|polytech|တက္ကသိုလ်|ကောလိပ်|သိပ္ပံ|သင်တန်း',s,re.I):
            seen.add((e['type'],e['id'])); g=e.get('geometry') or []
            c=e.get('center') or ({'lat':e.get('lat'),'lon':e.get('lon')} if 'lat' in e else ({'lat':sum(p['lat'] for p in g if p)/len(g),'lon':sum(p['lon'] for p in g if p)/len(g)} if g else e.get('bounds')))
            print(e['type'],e['id'],c,len(g),t)
