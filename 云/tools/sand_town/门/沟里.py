"""沟里那个去暗渠的石头洞口：里头原来是一块死黑。画成一圈石头接一圈暗，水从里头淌出来。出 洞里.png（36×53）、洞框.png（她钻进去时盖在她前面的那圈墙）"""
import sys; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent)); from 门画 import *
W,HH=36,53; 底=(27,11,9)
石=hexs('1f0d0b','29120f','351a15','43231c','523025','664033')
def 拱(w,h,x,y,g):
    """缩进 g 像素的拱，在里面返回到边的距离（近似），外面 -1"""
    cx=(w-1)/2; r=w/2-g; top=g+r
    if y>=top: d=r-abs(x-cx)
    else: d=r-((x-cx)**2+(y-top)**2)**.5
    return d
def 洞():
    a=np.zeros((HH,W,4),np.uint8); r=rnd(4); a[:]=(*底,255)
    行=((0,7,15,21,30,37,46,99),(0,4,12,20,26,35,41,50,99))    # 每道石圈的石头高矮不一，前后两道错开缝
    for n,(g,th,lum) in enumerate(((0,5.2,3.6),(8.5,3.2,1.7))):
        for y in range(HH):
            for x in range(W):
                d=拱(W,HH,x,y,g)
                if d<0: continue
                cx=(W-1)/2; rr=W/2-g; top=g+rr; 右=x>cx; wob=((x*3+y*2)%5==0)*.5
                if d<th+wob:
                    if y>=top: k=y-top+(3 if 右 else 0); i=max(j for j,v in enumerate(行[n]) if v<=k); f=k-行[n][i]; 缝=f<1; 沿=1<=f<2
                    else: k=(np.degrees(np.arctan2(y-top,x-cx))+180)/(26 if n==0 else 34)+.3*n; i=int(k)+20; f=(k-int(k))*rr*.45; 缝=f<1; 沿=False
                    t=lum+((i*5+(2 if 右 else 0))%4-1.5)*.45+(.7 if 右 and n==0 else 0)
                    if 沿: t+=.8
                    if d>th-1: t-=.9
                    if 缝: t=lum-1.7
                    a[y,x]=(*石[int(np.clip(round(t),0,5))],255)
                elif d<th+(4 if n==0 else 2): a[y,x]=(*石[0 if (d<th+2 or n) else 1],255)      # 石圈后面先是一条最暗的，再往里一点点土色
    水=hexs('2a1512','3b2a22','6b5a48','b9a27e')           # 一股细水从里头淌出来
    for x in range(1,W-1):                                # 湿地：只有贴地两行，反着外头的光
        a[HH-1,x]=(*水[1],255)
        if 5<x<30: a[HH-2,x]=(*水[0],255)
    for x,y,L,c in ((7,HH-1,5,2),(14,HH-1,8,3),(25,HH-1,4,2),(12,HH-2,3,1),(18,HH-2,5,2),(16,HH-3,3,0)): box(a,x,y,x+L,y+1,水[c])
    for x0,L in ((9,11),(12,7),(23,14),(26,6)):           # 洞顶垂下来的细根，都从石圈上长出来
        x=x0
        y0=next(y for y in range(HH) if 拱(W,HH,x0,y,0)>=0)
        for i in range(L):
            if y0+i<HH: a[y0+i,x]=(*石[4 if i<L*.5 else 3],255)
            if i in (4,9): x+=1 if x0%2 else -1
    for y in range(HH):
        for x in range(W):
            if 拱(W,HH,x,y,0)<0: a[y,x]=0
    return a
if __name__=='__main__':
    O=Path(__file__).resolve().parents[3]/'art/sand_town/门/沟里洞口'; Image.fromarray(洞()).save(O/'洞里.png')
