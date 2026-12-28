# Builds "Hpa-An Drive.html" from the files in this folder: python game/pack.py "C:\\path\\to\\hpaan"
import base64,glob,json,sys
R=sys.argv[1]
r=lambda f:open(f'{R}/game/{f}',encoding='utf8').read()
b=lambda f:base64.b64encode(open(f,'rb').read()).decode()
T=lambda k:[b(f) for f in sorted(glob.glob(f'{glob.escape(R)}/game/textures/{k}[0-9]*.webp'))]
tex=json.dumps({'c':T('c'),'n':T('n'),'l':T('l'),'k':b(R+'/game/textures/sky.webp'),'p':b(R+'/game/people.bin')})
js=r('game.js').replace('/*@@REAL@@*/',r('real.js')).replace('/*@@DO@@*/',r('do.js')).replace('/*@@UI@@*/',r('ui.js'))
h=r('template.html').replace('@@DATA@@',b(R+'/game/data.bin')).replace('@@AREAS@@',b(R+'/game/areas.bin')).replace('@@TEX@@',tex).replace('/*@@LANG@@*/',r('lang.js')).replace('@@JS@@',js)
open(R+'/Hpa-An Drive.html','w',encoding='utf8').write(h); print(len(h))
