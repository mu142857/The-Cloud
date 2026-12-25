"""粮水铺大个守着的水缸，补三口（第四口是原来的 屋里的水缸，只加水印）。每口两张：满、浅。
没上釉的缸会出汗：里头水到哪儿，外头就湿到哪儿。满的湿到脖子、水面齐着缸沿；浅的只湿一圈底，缸口是黑的。
  水缸三口.py    出 待审/屋里的东西/水缸_*.png；名字带 _光 的是照着水窖的光，原位用"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path; from 屋光 import *; from PIL import Image as _I
C=Path(__file__).resolve().parents[3]/'art/sand_town'; 出=C/'沙漠房子/待审/屋里的东西'
# 名：中心 x、宽、高（都是镇坐标，脚 180）、从底到口的胖瘦、泥色、底色深浅
缸={'水缸_粮袋前':dict(x=714,w=22,h=26,形=([0,.10,.45,.74,.88,1],[.60,.72,1.,.94,.72,.78]),k='黄',v=.33),
   '水缸_矮胖':dict(x=761,w=24,h=23,形=([0,.12,.50,.80,.91,1],[.62,.80,1.,.90,.80,.86]),k='粉',v=.39),
   '水缸_细高':dict(x=784,w=17,h=28,形=([0,.08,.34,.62,.84,.93,1],[.66,.62,.84,1.,.74,.66,.80]),k='米',v=.36)}
口=3                                                     # 缸口那圈往上多出来几格
def 一口(名,满,亮=.56):
    g=缸[名]; w,H_=g['w'],g['h']+口
    def f(h):
        X,Y=h.X,h.Y; c=(w-1)/2; B=H_-1; T=口; t=(B+.5-Y)/(B+.5-T); hw=(w/2-.2)*np.interp(t,*g['形']); u=(X-c)/np.maximum(hw,1); 身=(t>=0)&(Y>=T)&(np.abs(X-c)<=hw)
        r=(w/2-.2)*g['形'][1][-1]; 圈=((X-c)/(r+.2))**2+((Y-T)/2.6)**2<=1; 里_=((X-c)/(r-1.7))**2+((Y-T)/1.5)**2<=1
        h.put(身,g['k'],g['v']-.13*u**2*np.sign(u)-.04*(u<-.75)+(h.ns(7,2.4)-.5)*.07)
        for y0 in {22:(9,18),24:(11,),17:(12,20)}[w]: e=身&(np.abs(Y-y0-1.3*u*u*-1)<.6); h.dv(e,-.05)                                        # 拉坯留下的圈
        if w==22:                                                                                                                      # 半边浇过釉，往下淌得有长有短
            釉=身&(Y<11+h.lx(4)[None]*7+h.lx(2)[None]*2); h.K[釉]=ID['灰']; h.dv(釉,.05); h.dv(身&~釉&shift(釉,0,1,False),-.08); h.dv(釉&(u<-.35)&(u>-.6)&(Y>6)&(Y<12),.10)
        if w==24:                                                                                                                      # 裂过一道，拿泥抹平，又锔了三只铜扒
            缝=[(15,6),(13,10),(15,14),(12,19)]; m=np.zeros_like(身)
            for a,b in zip(缝,缝[1:]): m|=h.box(0,a[1],w,b[1])&(np.abs(X-np.interp(Y,[a[1],b[1]],[a[0],b[0]]))<1.7)
            h.K[m&身]=ID['米']; h.dv(m&身,.03); h.杆(缝,'粉',v=.22)
            for y0,x0 in((8,14),(12,14),(17,13)): h.杆([(x0-2.5,y0),(x0+2.5,y0)],'布黄',v=.44)
        if w==17:                                                                                                                      # 肩上一圈绳，系着小木牌；口沿磕掉一块
            q=身&(np.abs(Y-9-.8*u*u*-1)<1.1); h.put(q,'布麻',.47-.12*u); h.dv(q&(Y>9.4),-.12); q=h.box(9,10,13,14); h.put(q,'木',.46); h.dv(q&(Y<11),.10); h.dv(q&(X>=13),-.08); h.杆([(10,12),(12,12)],'木',v=.26)
        y湿=T+(3.2 if 满 else (B-T)*.70); 湿=身&(Y>y湿+1.1*(h.lx(6)[None]-.5)*2-.9*u*u); h.dv(湿,-.085); 沿=湿&~shift(湿,0,1,False); h.dv(沿,-.035)
        if 满:
            for x0,L in((int(c-w*.24),H_*.42),(int(c+w*.30),H_*.27)): q=身&(np.abs(X-x0-.6*np.sin(Y/3.))<.7)&(Y<T+L); h.dv(q,.12)                                   # 漫出来的两道水，连着往下淌
        h.dv(身&(Y>=B-1),-.06); h.dv(身&(Y>T)&(Y<=T+2),-.05)
        h.put(圈,g['k'],g['v']+.07-.05*u); h.dv(圈&(Y<T-1),.05)
        if 满: h.put(里_,'米',.42); h.dv(里_&(Y<T),-.10); h.put(里_&(np.abs(Y-T-.4)<.7)&(X>c-r*.5)&(X<c+r*.35),'布黄',亮)
        else: h.put(里_,'粉',.10); h.dv(里_&(Y>=T+1),.07)
        if w==17: q=h.box(1,0,4,1)&圈; h.K[q]=ID['粉']; h.dv(q,-.14)
    return 小图(w,H_,61+w,f)
def 原缸(满):
    a=np.array(_I.open(C/'逆光/小物件/屋里的水缸.png').convert('RGBA')); H_,W=a.shape[:2]; Y,X=np.mgrid[0:H_,0:W]; y=(13 if 满 else 32)+1.2*np.sin(X/3.1)-2.4*((X-W/2)/(W/2))**2; q=(a[...,3]>0)&(Y>y); b=a.astype(float); b[q,:3]*=[.78,.76,.78]; e=q&(Y<=y+1); b[e,:3]*=.88; a=b.astype(np.uint8); return a
def 全():
    o={}
    for n,g in 缸.items():
        for 满 in(True,False):
            a=np.asarray(一口(n,满)); 映=np.asarray(一口(n,满,.72 if g['x']>740 else .60)); k=f"{n}_{'满' if 满 else '浅'}"; o[k]=a; lx=775-(g['x']-g['w']//2); d=abs(775-g['x']); o[k+'_光']=照(映,float(np.clip(lx,-14,g['w']+14)),2.,16 if d<30 else 13,.24 if d<30 else .13)
    for 满 in(True,False): k=f"屋里的水缸_{'满' if 满 else '浅'}"; a=原缸(满); o[k]=a; o[k+'_光']=照(a,-6,20,16,.20)
    return o
if __name__=='__main__':
    出.mkdir(parents=True,exist_ok=True)
    for n,a in 全().items(): a=np.asarray(a); assert set(np.unique(a[...,3]))<={0,255},n; _I.fromarray(a.astype(np.uint8)).save(出/f'{n}.png',optimize=True); print(n,a.shape[1::-1])
