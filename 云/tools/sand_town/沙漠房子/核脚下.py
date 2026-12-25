"""照 集市.json 的走线一条一条核：每一列脚下有没有画，画的东西在那儿有没有一道看得出来的边。只读，不出图。
python 核脚下.py        白天、傍晚都要在的才算（只在某几段摆出来的摊子不算）
空 = 上下三格里什么都没画，人会踩在空处；平 = 有画，可那儿没有边，看不出能站。"""
import json,sys; import numpy as np; from PIL import Image as I
import 集市_尾 as 尾; from 集市_街 import _读桥,_桥,出处
from pathlib import Path
d=json.loads(Path('../../../docs/砂岩星球/集市.json').read_text()); X0,Y0,W,H=7100,150,5800,2100
图=np.zeros((H,W,4),np.uint8)
def 贴(a,x,y):
    x-=X0; y-=Y0; h,w=a.shape[:2]; a0,b0=max(0,-x),max(0,-y); a=a[b0:min(h,H-y),a0:min(w,W-x)]; t=图[y+b0:y+b0+a.shape[0],x+a0:x+a0+a.shape[1]]; m=a[...,3]>0; t[m]=a[m]
P=json.loads((出处/'件.json').read_text()); 铺=False
def 桥():
    for b,(x,y,w,h) in _读桥()['位']['块'].items():
        for n in('main','lower'):
            if (b,n) in _桥: 贴(_桥[b,n],x,y)
_读桥()
for n,p in P.items():
    if p['层'] in('前景','后排','最后'): continue
    if not 铺 and p['先后']>=60: 桥(); 铺=True
    if p['时']: continue
    贴(np.array(I.open(出处/f'{n}.png').convert('RGBA')),*p['at'])
A=图[...,3]>0; L=图[...,:3].astype(float)@[.3,.59,.11]; L[~A]=235
def 核(ls,k,室=False):
    坏=[]
    for l in ls:
        p=np.array(l['points'],float); 列=[]
        if p[0][0]>p[-1][0]: p=p[::-1]
        for x in range(int(np.ceil(p[0][0])),int(p[-1][0])+1):
            y=int(round(np.interp(x,p[:,0],p[:,1])))-Y0; u=x-X0
            if not(0<=u<W and 6<=y<H-8): 列.append((x,'外')); continue
            s=slice(y-3,y+k+1); 列.append((x,'空' if not A[y-1:y+k+1,u].any() else '平' if np.abs(np.diff(L[y-4:y+k+2,u])).max()<9 else ''))
        for 类 in('空','平','外'):
            q=[x for x,c in 列 if c==类]
            if len(q)>(0 if 类=='空' else 5): 坏.append((类,l['id'],l['kind'],len(q),f'{q[0]}～{q[-1]}',f'共 {len(列)} 列'))
    return 坏
外=[l for l in d['lines'] if not l['room'] and l['kind']!='ladder']; r=核([l for l in 外 if l['kind']!='stairs'],3)+核([l for l in 外 if l["kind"]=="stairs"],8)
[print(*x) for x in r]; print('外头',len(外),'条，空',sum(x[0]=='空' for x in r),'平',sum(x[0]=='平' for x in r))
for l in d['lines']:
    if l['kind']!='ladder' or l['room']: continue
    p=np.array(l['points']); x=int(p[:,0].mean()); a,b=int(p[:,1].min()),int(p[:,1].max()); m=A[a-Y0:b-Y0,x-X0-9:x-X0+10].any(1); 
    if (~m).sum()>2: print('梯子断',l['id'],x,a,b,int((~m).sum()))
