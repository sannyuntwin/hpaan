import base64,sys
R=sys.argv[1]; r=lambda f:open(f'{R}/game/{f}',encoding='utf8').read()
h=r('template.html').replace('@@DATA@@',base64.b64encode(open(R+'/game/data.bin','rb').read()).decode()).replace('@@JS@@',r('game.js'))
open(R+'/Hpa-An Drive.html','w',encoding='utf8').write(h); print(len(h))
