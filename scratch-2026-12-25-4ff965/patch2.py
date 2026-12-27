s=open('build_hpaan.py',encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("if e.get('tags',{}).get('natural')=='water']","if e.get('tags',{}).get('natural')=='water' or (e['type']!='node' and e.get('tags',{}).get('landuse')=='basin')]")
r("LEV-5)","np.where(WM,LEV-2,LEV-.3))")
r("(9*np.sin","((9 if wd>=8 else 1.5)*np.sin")
r("(.42,.62,.90,1); bg.inputs[1].default_value=.5","(.55,.72,.92,1); bg.inputs[1].default_value=.6")
open('build_hpaan.py','w',encoding='utf8').write(s)
