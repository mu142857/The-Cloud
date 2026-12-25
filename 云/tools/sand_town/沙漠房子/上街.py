import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
import 台, 房, 土; import numpy as np; from PIL import Image
from 台 import D, hazy, box
NONE={'后二':None,'后一':None,'叠顶':None,'最前_':None,'脚边':None}
HIDE={k:None for k in('鸽子_屋脊','缸婆_墙','缸婆_沉','下街_沉','缸婆_影','拉坯铺_沉','屋影')}
def stick(a,im,x,y): q=np.array(im); h,w=q.shape[:2]; m=q[...,3]>127; a[y:y+h,x:x+w][m]=q[m][:,:3]
def at_(h,x,y):                                              # 一张 屋 → 左上角在 (x,y) 的图
    im=h.出(shade=True); W=np.zeros((h.h+h.y0-y+4,h.w+h.x0-x+4,4),np.uint8); a=max(0,y-h.y0); b=max(0,x-h.x0); W[h.y0-y+a:h.y0-y+h.h,h.x0-x+b:h.x0-x+h.w]=im[a:,b:]; return W
def slot(n,im,cx,cy):
    """把一张屏幕坐标的图放进慢层 n 的位置。im 的顶是屏幕 y=-20。"""
    import json; q=json.loads((台.P.TN/'_层'/f'{n}.json').read_text()); ox=round(q[0]-2590-(cx-2590)*台.P.SP[n]); oy=q[1]-cy; W=np.zeros((max(270-oy,1)+40,max(480-ox,1),4),np.uint8); h,w=im.shape[:2]; y=-20-oy; a=max(0,-y); W[max(y,0):max(y,0)+h-a,-ox:-ox+w]=im[a:]; return W
def bleed(a,sx,sy=100,r=(54,68,84,102,124,150),k=(.075,.06,.05,.045,.035,.03)):
    """太阳太大太亮，光漫到挨着它的墙上来。分六档，边是碎的。"""
    X,Y=np.meshgrid(np.arange(480),np.arange(270)); d=np.hypot(X-sx,Y-sy)+(D.fbm(480,270,34,22,5)-.5)*46; o=a.astype(float); G=np.array([255,206,140.]); L=D.lum(a); w=np.clip((235-L)/60,0,1)
    for R,K_ in zip(r,k): z=(d<R)&(Y<203); q=(w*K_*z)[...,None]; o=o*(1-q)+G*q
    return np.round(o).astype(np.uint8)
def screen(piao,bank,far,mid,cliff,low,birds=(),px=358,cy=-23):
    cx=px-200; sx=283-.02*(cx-200); f=hazy(far.出(rim=False),.58,.42,.62); m=hazy(mid.出(rim=False),.32,.55,.50)
    a,n=台.show(px,180,{**NONE,**HIDE,'叠顶.png':at_(cliff,185,45),'后二':slot('后二',f,cx,cy),'后一':slot('后一',m,cx,cy)},dict(piao=piao.img(),bank=bank.img(),**{k:(v.出(shade=True),v.x0,v.y0) for k,v in low.items()})); a=bleed(a,sx); [stick(a,台._pic(台.P.TN/'件'/f'{b}.png'),x-cx,y-cy) for b,x,y in birds]; return a,n
def 甲():
    far=房.后排(0,0,[(-10,60,150,'粉',[('塔',30,14,34)]),(56,110,162,'黄',[]),(232,268,158,'粉',[('管',250,3)]),(262,330,168,'米',[('拱',286,10,8)]),(440,490,150,'粉',[('塔',470,16,44,3)])],216,7)
    mid=房.后排(0,0,[(-10,34,140,'黄',[('棚',2,24)]),(30,84,164,'粉',[('管',44,3)]),(236,284,176,'红',[('布',246,22,'布白')]),(278,330,186,'黄',[]),(448,490,166,'米',[('管',470,3)])],216,11)
    return screen(房.漂_甲(),房.行_甲(),far,mid,房.崖_('甲'),dict(mian=房.面_甲(),gang=房.缸_甲()),(('鸽子_屋脊一',266,8),('鸽子_屋脊二',590,34)))
def 乙():
    far=房.后排(0,0,[(-10,40,120,'黄',[('白',)]),(40,80,150,'粉',[('白',)]),(90,130,136,'黄',[('白',)]),(236,272,160,'粉',[('白',)]),(290,330,164,'黄',[]),(446,490,110,'粉',[('白',),('小屋',458,18,18)])],216,17)
    mid=房.后排(0,0,[(-10,30,150,'红',[('白',)]),(30,84,172,'黄',[('布',44,22,'布白')]),(236,276,182,'粉',[]),(276,330,190,'黄',[]),(450,490,160,'红',[('白',)])],216,21)
    return screen(房.漂_乙(),房.行_乙(),far,mid,房.崖_('乙'),dict(mian=房.面_乙(),gang=房.缸_乙()),(('鸽子_屋脊一',246,-22),('鸽子_屋脊二',594,14)))
if __name__=='__main__':
    a,_=dict(甲=甲,乙=乙)[sys.argv[2]](); print(台.K.measure(a)); Image.fromarray(a).save(sys.argv[1]); Image.fromarray(a).resize((1920,1080),0).save(sys.argv[1][:-4]+'_4倍.png')
