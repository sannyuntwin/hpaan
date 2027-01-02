# Builds the game from the files in this folder:   python game/pack.py "C:\path\to\hpaan"
#   "Hpa-An Drive.html"  one file with everything inside: open it with a double click
#   web/                 the same game for the website: a small page and its files, so that it opens fast
import base64,glob,gzip,hashlib,json,os,re,sys
R=sys.argv[1]
r=lambda f:open(f'{R}/game/{f}',encoding='utf8').read()
rb=lambda f:open(f'{R}/game/{f}','rb').read()
# textures/lo.bin and md.bin hold the same pictures in small and middle size, made with pictures()
def pictures(folder):
    # one file: length of the list, the list, then all pictures
    head,body={},b''
    for k in 'cnlk':
        head[k]=[]
        for f in sorted(glob.glob(f'{glob.escape(R)}/game/{folder}/{k}[0-9]*.webp')) if k!='k' else [f'{R}/game/{folder}/sky.webp']:
            d=open(f,'rb').read();head[k].append([len(body),len(d)]);body+=d
    h=json.dumps(head,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
    return len(h).to_bytes(4,'little')+h+body
z=lambda b:gzip.compress(b,9,mtime=0)
# the sculptures go into a file of their own
do=r('do.js');ani={}
for mark in('const ANI=','Object.assign(ANI,'):
    p=0
    while(p:=do.find(mark+'{"',p))>=0:
        v,e=json.JSONDecoder().raw_decode(do,p+len(mark));ani.update(v);do=do[:p]+mark+'{}'+do[e:];p+=len(mark)
def sculptures():
    head,body={},b''
    for n,a in ani.items():
        q=head[n]={k:v for k,v in a.items() if not isinstance(v,str)}
        for k,v in a.items():
            if isinstance(v,str):d=base64.b64decode(v);q[k]=[len(body),len(d)];body+=d
    h=json.dumps(head,separators=(',',':')).encode();return len(h).to_bytes(4,'little')+h+body
js=r('game.js').replace('/*@@REAL@@*/',r('real.js')).replace('/*@@DO@@*/',do).replace('/*@@UI@@*/',r('ui.js'))
F={'data':rb('data.bin'),'areas':rb('areas.bin'),'ani':z(sculptures()),'ppl':z(rb('people.bin'))}
T=r('template.html').replace('/*@@LANG@@*/',r('lang.js')).replace('/*@@THREE@@*/',r('three.min.js'));T=re.sub(r'@@F:([a-z0-9-]+)@@',lambda m:'data:font/woff2;base64,'+base64.b64encode(rb('fonts/'+m[1]+'.woff2')).decode(),T);bg=rb('textures/start.jpg');b64=lambda b:base64.b64encode(b).decode()
one=T.replace('@@BG@@','data:image/jpeg;base64,'+b64(bg)).replace('<!--@@LOADER@@-->','').replace('<!--@@FILES@@-->','\n'.join(f'<script id="{k}" type="application/octet-stream">{b64(v)}</script>' for k,v in {**F,'tex':pictures('textures')}.items())).replace('@@JS@@',js)
open(R+'/Hpa-An Drive.html','w',encoding='utf8',newline='\n').write(one)
# the website: every file has a mark of its content in its name, so browsers can keep it until it changes
W=R+'/web';os.makedirs(W+'/a',exist_ok=True);open(W+'/fonts-license.txt','w',encoding='utf8').write(r('fonts/LICENSE.txt'))
for f in glob.glob(glob.escape(W)+'/a/*'):os.remove(f)
def put(name,ext,b):
    n=f'a/{name}.{hashlib.sha256(b).hexdigest()[:10]}.{ext}';open(f'{W}/{n}','wb').write(b);return n
PPL=F.pop('ppl');F['texlo']=rb('textures/lo.bin');L={k:['/'+put(k,'bin',v),len(v)] for k,v in F.items()}
M={k:['/'+put(k,'bin',v),len(v)] for k,v in {'ppl':PPL,'texmd':rb('textures/md.bin'),'texhi':pictures('textures')}.items()}
load='<script>'+r('loader.js').replace('@@FIRST@@',json.dumps(L)).replace('@@LATER@@',json.dumps(M))+'</script>'
web=T.replace('@@BG@@','/'+put('start','jpg',bg)).replace('<!--@@LOADER@@-->',load).replace('<!--@@FILES@@-->','').replace('@@JS@@',js)
web=web.replace("VER=''","VER='"+hashlib.sha256(web.encode()).hexdigest()[:10]+"'",1)
open(W+'/index.html','w',encoding='utf8',newline='\n').write(web)
print(len(one),'web first',sum(v[1] for v in L.values())+len(z(web.encode())),'later',{k:v[1] for k,v in M.items()},'page',len(z(web.encode())),{k:v[1] for k,v in L.items()})
