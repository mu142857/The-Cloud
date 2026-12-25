"""傍晚墙暗下来，这几处的亮边没跟着暗，一圈圈跳出来：罐子铺门洞里的一摞罐子、门口两只大缸。
python3 -B 傍晚收边.py      从留底的老图改起，写进 成品/guan/前墙.png 和 成品、待审 的 集市/罐子铺的罐一、罐二.png
老图：成品/guan/前墙_跳前.png、待审/集市/罐子铺的罐*_跳前.png"""
import shutil; import numpy as np; from PIL import Image
from 外墙加厚 import 成,进,出
审=成.parent/'待审/集市'
def 底(p):
    q=p.with_name(p.stem+'_跳前.png')
    if not q.exists(): shutil.copy2(p,q)
    return np.array(Image.open(q).convert('RGBA'))
def 压(L,顶,比): return np.where(L>顶,顶+(L-顶)*比,L)
def 写(a,o,m,*P):
    b=a.copy(); b[m,:3]=np.clip(np.round(出(o[m])),0,255)
    for p in P: Image.fromarray(b).save(p)
def 门洞():                                                    # 门楣底下最暗，越往下越亮；罐子的亮边只比罐身亮一档，发黄的那只收成土色
    p=成/'guan/前墙.png'; a=底(p); o=进(a[...,:3]); H,W=a.shape[:2]; Y,X=np.mgrid[:H,:W]; m=(X>=26)&(X<53)&(Y>=59)&(Y<117)&(a[...,3]>0)
    L=o[...,0]; 罐=m&(L>.33); 黄=罐&(X>=38)&(X<47)&(Y>=71)&(Y<84); C=np.hypot(o[...,1],o[...,2])
    o[黄,1]=C[黄]*np.cos(np.deg2rad(62))*.9; o[黄,2]=C[黄]*np.sin(np.deg2rad(62))*.9; L[黄]-=.05
    白=罐&(L>.62)&~黄; L[罐]=压(L,.56,.30)[罐]; k=np.clip((C[白])/.09,0,1); o[白,1]+=(1-k)*.030; o[白,2]+=(1-k)*.020              # 亮边原来发白，压下来以后补一点罐子自己的橙
    L[罐]-=(np.round((1-(Y-59)/58)*3)/3*.075)[罐]; 写(a,o,m,p)
def 缸(n,顶):
    p=审/(n+'.png'); a=底(p); o=进(a[...,:3]); m=(a[...,3]>0)&(o[...,0]>顶); o[...,0]=压(o[...,0],顶,.35); 写(a,o,m,p,成/'集市'/(n+'.png'))
if __name__=='__main__': 门洞(); 缸('罐子铺的罐一',.60); 缸('罐子铺的罐二',.59)
