import json,sys,glob
sys.stdout.reconfigure(encoding='utf8'); S={}
for f in glob.glob(sys.argv[1]+'/mapdata/osm/edu?_?.json'):
    for e in json.load(open(f,encoding='utf8'))['elements']: S[e['type'],e['id']]=e
print(len(S))
for e in S.values():
    b=e.get('bounds'); c=(e['lat'],e['lon']) if 'lat' in e else ((b['minlat']+b['maxlat'])/2,(b['minlon']+b['maxlon'])/2)
    print(e['type'],e['id'],'%.5f,%.5f'%c,'' if not b else '%dx%dm'%((b['maxlon']-b['minlon'])*106500,(b['maxlat']-b['minlat'])*110600),{k:v for k,v in e['tags'].items() if k!='source'})
