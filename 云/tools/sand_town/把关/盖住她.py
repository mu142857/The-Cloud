"""最前面的剪影会不会整个盖住她：沿着路每 12 格算一次，报出盖住六成以上要走多远。只读，不改东西。
在 cloud_steam 下：python3 -B 盖住她.py 单.json [挪位置.json]   单.json 是 傍晚走.py 那种位置单，挪位置.json 是 {件名: {at…}}，还没装的新件写在 "加新": [整条, …] 里。纱、网也按实心算，报出来的要再看一眼图。"""
import json,numpy as np
import sys; 单=json.load(open(sys.argv[1])); J=json.load(open('data/maps/sand_jing.json'))['wide']
g=lambda v:v*v*(3-2*v); u=lambda c,a,b:min(1,max(0,(c-a)/(b-a)))
改=json.load(open(sys.argv[2])) if len(sys.argv)>2 else {}; J+=改.pop('加新',[])
点=[]
for p,q in zip(单,单[1:]):
    if p['号'].rstrip('0123456789')!=q['号'].rstrip('0123456789') or abs(q['脚'][0]-p['脚'][0])>300: continue
    for t in np.linspace(0,1,21)[:-1]: 点.append((p['号'],*[p['镜头'][k]*(1-t)+q['镜头'][k]*t for k in(0,1)],*[p['脚'][k]*(1-t)+q['脚'][k]*t for k in(0,1)]))
出=[]
for w in J:
    if w['over'][0]!='最前' or 'solid' not in w or w.get('look')=='old': continue
    n=w['pic'].split('/')[-1][:-4]; w={**w,**改.get(n,{})}; m=np.array([[c=='#' for c in r] for r in w['solid']]); 盖=[]
    for h,cx,cy,fx,fy in 点:
        f=w.get('fade_y',[-9e9,-8e9,8e9,9e9])
        if not f[0]<cy<f[3]: continue
        k=g(u(cy,*f[:2]))*(1-g(u(cy,*f[2:])))
        d=cx-w['ref']; x=w['at'][0]+d-int(d*w['speed']); y=w['at'][1]; hh=w['size'][1]; a=w.get('flat',[0,0])
        if a[0]: y=min(y,cy)
        if a[1]: y=max(y,cy+270-hh)
        if w.get('leave'): y+=(1-k)*w['leave']*max(y+hh-cy if w['leave']<0 else cy+270-y,0)
        elif k<.4: continue
        c=0; N=0
        for yy in range(int(fy-58),int(fy-6),6):
            for xx in range(int(fx-16),int(fx+17),6):
                N+=1; i,j=int((yy-y)//8),int((xx-x)//8); c+=0<=i<m.shape[0] and 0<=j<m.shape[1] and m[i,j]
        盖.append((c/N,h))
    if 盖:
        z=[v for v,_ in 盖]; 出.append((sum(v>.6 for v in z)*12,max(z),n,w['size'],max(盖)[1],w.get('part')))
for r in sorted(出,reverse=True)[:16]: print('盖住六成以上 %4d 格路  最多 %.2f  %s %s %s %s'%r)
