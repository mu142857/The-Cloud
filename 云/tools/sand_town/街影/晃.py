"""布和它的影子一起晃的样子（和 air.gdshader 的 shade 一样算）：python3 -B 晃.py 出图.gif x y 从第几秒 [noon|evening]   十八拍，约 40 秒"""
import sys; A=sys.argv[1:]
from 影 import *
def 挪(t,x0,秒):
    """t = 一张影子图，x0 = 它左边在镇上哪一列。布的影子照风左右挪，别的不动"""
    import swing; a=np.array(t); m=a[...,3]; o=a.copy(); W=m.shape[1]
    for i in range(W):
        c=m[:,i]; k=(c>0)&(c<253)
        if not k.any(): continue
        x=x0+i; g=int(np.floor(swing.wave(秒-x/95+49.6,2.8)*2.6+.5)); there=m[:,i-g]>=230 if 0<=i-g<W else c>=230; o[k,i,3]=np.where(there[k],255,0)
    return Image.fromarray(o)
if __name__=='__main__':
    x,y,起=int(A[1]),int(A[2]),float(A[3]); 段=A[4] if len(A)>4 else 'noon'; T=开(x,y,段); W0=T.wides; 条=[q for q in json.loads((O/'影.json').read_text()) if 段 in q['when']]; 图=[Image.open(R/q['pic']).convert('RGBA') for q in 条]; F=[]
    for n in range(18):
        秒=起+n*.2; T.CLOCK=秒; 做=[0]
        def wides(im,s,o):
            if s==[['main',2]] and not 做[0]:
                做[0]=1
                for q,t in zip(条,图):
                    if q['at'][0]<x+480 and q['at'][0]+t.width>x: t=挪(t,q['at'][0],秒); T.put(im,T.world(t,*q['at']) if T.TINT else t,q['at'][0]-T.X0,q['at'][1]-T.Y0)
            return W0(im,s,o)
        T.wides=wides; X,Y=x-T.X0,y-T.Y0; F.append(T.whole(False).crop((X,Y,X+480,Y+270)).convert('RGB'))
    F[0].save(A[0],save_all=True,append_images=F[1:],duration=200,loop=0)
