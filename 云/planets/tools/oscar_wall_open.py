"""布局草图：在现在的街面图上打洞，看不留大墙是什么样。只拼图，不写进 art/。python oscar_wall_open.py 出图.png"""
import sys
import numpy as np; from PIL import Image, ImageDraw
import oscar_wall_check as W, oscar_mall_long as LG; from oscar_look import rock as R, parts as PA, stage as ST, west as WE, ground as GR, replay as RP, scenes as SC; from oscar_mall import layout as L
def art(w,h,f): c=PA.room(w,h); f(c); return R.image(ST.dusk(c))
def hole(m,x0,y0,x1,y1): m.paste(Image.new("RGBA",(x1-x0,y1-y0)),(x0,y0))
def arches(m,x0,x1,y,yb,n,pier=26,rise=.62,seed=0,l=2.9):
    """把 x0–x1、y 往下整片打通：一排拱，拱脚落在细墩上。y 是楼板底"""
    w=x1-x0; h=yb-y; hole(m,x0,y,x1,yb)
    def f(c):
        s=(w-pier)/n; R.smooth(c,c.box(0,0,w,h),l-np.clip(PA.yy/200,0,1)*1.2,seed+1,60,34,.3); a=c.m>0
        for i in range(n):
            cx=pier+s*i+(s-pier)/2; r=(s-pier)/2; cy=8+r*rise; o=R.ring(c,cx,cy,r,r+9,l+.5,seed+i,a,rise,5)|(c.box(cx-r,cy,cx+r,h)); c.m[o]=0
    m.alpha_composite(art(w,h,f),(x0,y))
def build(m):
    # A 地下：城架在拱上，脚底下看得见下面的城
    arches(m,1512,1806,1613,1860,2,seed=3); arches(m,1806,2860,1656,1860,6,seed=20); arches(m,2860,4650,1616,1860,10,seed=40)
    # B 大台基肚子打通成一条穿堂，接上店街和金街
    cols=[(1960,24),(2180,24),(2400,24),(2620,24)]; keep=[(m.crop((x-18,1236,x+18,1384)),x-18) for x,_ in cols]; hole(m,1880,1252,2836,1368); [m.alpha_composite(k,(x,1236)) for k,x in keep]
    m.alpha_composite(art(956,24,lambda c: PA.balustrade(c,0,956,24,20,"stone",4.4,8,110)),(1880,1346))
    # D 梯子那面墙：改成楼缝，梯子靠在典当行的墙头柱上
    hole(m,1716,1412,1846,1590); m.alpha_composite(art(130,26,lambda c: PA.balustrade(c,0,130,26,22,"stone",4.4,8,120)),(1716,1564)); h,x,y=WE.hatch(); m.alpha_composite(R.image(ST.dusk(h)),(x,y))
    # E 大台阶底下各开一个拱
    for x0,x1 in ((1955,2045),(2755,2845)):
        def f(c): a=c.box(0,0,90,110); o=R.ring(c,45,52,36,44,3.4,x0,a,1,5)|c.box(14,52,76,110); [R.quoins(c,p,q,52,110,3.2,p,0,None,0) for p,q in ((1,9),(81,89))]; c.m[o]=0; q=c.box(9,52,81,110)&(c.m==0); f.o=o
        im=art(90,110,f); z=Image.new("L",(90,110)); z.putdata([255 if v else 0 for v in f.o.ravel()]); m.paste(Image.new("RGBA",(90,110)),(x0,1080),z); m.alpha_composite(im,(x0,1080))
    # G 会员街底下
    arches(m,4236,4640,1478,1590,2,seed=60)
    return m
if __name__ == "__main__": build(W.street()).save(sys.argv[1])
