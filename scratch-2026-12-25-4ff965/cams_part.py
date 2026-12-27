cams=[cam('Overview',(-70,-520,400),(0,-12,0),42),cam('Town and mountain',gp(16.913,97.612,1100),gp(16.862,97.645,60),32),cam('Town sights',gp(16.8755,97.6245,520),gp(16.8868,97.6325,0),30)]
cams[0].data.clip_start=5
for n,x,y,z,up,k in INFO:
    d=np.array([-.35,-.94]) if up is None else -up; hill=n in('Mount Zwegabin','Mount Taung Wine','Hpa-Pu Hill','Kyar Inn Pagoda'); D=330 if hill else 130 if k in('cave','clock') else 190
    p=np.array([x,y])+d*D; h=max(z+D*.38,float(samp(ROAD,*p))+D*.3)
    for u in np.linspace(.1,.9,17):   # raise the camera until nothing on the ground blocks it
        q=p+(np.array([x,y])-p)*u; g=float(samp(ROAD,*q))+6; h=max(h,(g-(z+15)*u)/(1-u))
    cams.append(cam('Sight - '+n,(p[0]/U,p[1]/U,h/U),(x/U,y/U,(z+(28 if 'Kyauk' in n else 18))/U),35))
for c in cams[3:]: c.data.clip_start=.1
sc.camera=cams[0]
