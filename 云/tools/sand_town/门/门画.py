"""画门的零件。都在原大的像素上画：布 = numpy 的 RGBA，坐标 = 前墙那张图里的坐标。"""
import numpy as np
from PIL import Image

def hexs(*s): return [tuple(int(h[i:i+2],16) for i in (0,2,4)) for h in s]
木 = hexs('2c1410','3d1f19','4f2d24','633c2f','78503c','8f664b','a87f5e')      # 暗 → 亮
泥 = hexs('5a2f27','74443a','8c5a4c','a06c5a','b27f69','c49680')
瓦 = hexs('6d2f22','8c4230','a9563c','c06e4c')
铜 = hexs('5a3a1c','8a6430','b8934a','e8cf8c')
粉 = hexs('5c2e29','733d35','8d5145','a4675a','b87d6b','cd9a83')
影 = (46,20,17)

def rnd(seed): return np.random.default_rng(seed)
def put(a,x,y,c,al=255):
    h,w=a.shape[:2]
    if 0<=x<w and 0<=y<h: a[y,x]=(*c,al)
def box(a,x0,y0,x1,y1,c,al=255):                         # 右下不含
    a[max(y0,0):max(y1,0),max(x0,0):max(x1,0)]=(*c,al)
def mul(a,x0,y0,x1,y1,k):
    p=a[y0:y1,x0:x1,:3].astype(float); a[y0:y1,x0:x1,:3]=np.clip(p*np.array(k),0,255).round()

def 木板门(w,h,板,seed,磨=(.5,.45),横=(.2,.68),补=None):
    """一扇关着的木门：竖板宽窄不一、板缝、木纹、节疤，两根横档带钉子，手常碰的地方磨亮，底下踢花了"""
    r=rnd(seed); a=np.zeros((h,w,4),np.uint8); x=0
    for i,pw in enumerate(板):
        base=[2,3,2,3,3,2][i%6]
        for xx in range(x,min(x+pw,w)):
            t=base
            if xx==x: t+=1                               # 每块板左边吃一点光
            if xx==x+pw-1: t=0                           # 板缝
            for y in range(h): a[y,xx]=(*木[max(0,min(6,t))],255)
        for _ in range(max(1,pw//3)):                    # 木纹：长短不一的竖线
            xx=x+1+int(r.integers(0,max(1,pw-2))); y0=int(r.integers(0,h-8)); L=int(r.integers(6,h//2))
            for y in range(y0,min(h,y0+L)):
                if xx<w and xx!=x+pw-1: a[y,xx]=(*木[base-1],255)
        if pw>=6 and r.random()<.7:                      # 节疤
            kx,ky=x+2+int(r.integers(0,pw-4)),int(r.integers(h//3,h-9)); put(a,kx,ky,木[0]); put(a,kx+1,ky,木[1]); put(a,kx,ky-1,木[base+1]); put(a,kx+1,ky+1,木[base+1])
        x+=pw
    for f in 横:                                         # 横档：三像素厚，上沿亮、底下一道影
        y=round(h*f); box(a,1,y,w-1,y+3,木[4]); box(a,1,y,w-1,y+1,木[5]); box(a,1,y+3,w-1,y+4,木[0])
        for xx in range(3,w-2,1):
            if r.random()<.16: put(a,xx,y+1,木[3])
        x=0
        for pw in 板: put(a,min(x+pw//2,w-2),y+1,木[1]); put(a,min(x+pw//2,w-2),y,木[6]); x+=pw
    mx,my=round(w*磨[0]),round(h*磨[1])                  # 磨亮的一片：手推的地方
    for y in range(-5,6):
        for xx in range(-3,4):
            if xx*xx/9+y*y/25<=1 and 0<=mx+xx<w and a[my+y,mx+xx,:3].sum()>170 and (xx+y*3)%5: a[my+y,mx+xx,:3]=np.minimum(a[my+y,mx+xx,:3]*1.22+4,255)
    for xx in range(w):                                  # 底下：土和踢痕
        n=int(r.integers(2,6))
        for y in range(h-n,h):
            if a[y,xx,:3].sum()>150: a[y,xx,:3]=(a[y,xx,:3]*.62+np.array(泥[3])*.38).round()
    box(a,0,h-1,w,h,木[0])
    return a

def 把手(a,x,y):
    box(a,x-1,y-3,x+2,y+4,木[1]); put(a,x,y-2,铜[2])
    for p,c in (((-1,0),1),((-1,1),2),((-1,2),1),((0,3),2),((1,2),1),((1,1),2),((1,0),1),((0,-1),3)): put(a,x+p[0],y+p[1],铜[c])

def 铰链(a,y,左=True,L=7):
    w=a.shape[1]
    for i in range(L):
        x=i if 左 else w-1-i; put(a,x,y,hexs('5b4038')[0]); put(a,x,y+1,hexs('2a1412')[0])
    x=L if 左 else w-1-L; put(a,x,y,hexs('5b4038')[0])
    for i in (1,4): put(a,i if 左 else w-1-i,y,hexs('9a7a62')[0])

def 转开(leaf,k,左=True):
    """往里推开到 k（0 关着，1 贴到门框边）。正面看就是一格格变窄、背过光去变暗，外沿露一线门板的厚度"""
    h,w=leaf.shape[:2]; n=max(3,round(w*np.cos(k*np.pi/2*.93))); out=np.zeros_like(leaf); src=leaf if 左 else leaf[:,::-1]
    pick=np.minimum((np.arange(n)+.5)*w/n,w-1).astype(int); part=src[:,pick].copy(); part[...,:3]=(part[...,:3]*(1-.42*np.sin(k*np.pi/2))).round()
    d=round(2*np.sin(k*np.pi/2)); out[:,:n]=part
    if d:
        e=min(w,n+d); out[:,n:e]=(*木[3],255); out[:,e-1:e]=(*木[1],255); out[0:1,n:e]=(*木[4],255)
    return out if 左 else out[:,::-1]

def 门洞影(w,h,厚=4,拱=0):
    """门洞自己的样子：hole = 哪些像素是空的；shade = 洞里乘几成亮（上沿和两边是墙的厚度，越往里越亮，看得见屋里）"""
    Y,X=np.mgrid[0:h,0:w]; hole=np.ones((h,w),bool)
    if 拱:
        cx=(w-1)/2; hole=~((Y<拱)&(((X-cx)/(w/2))**2+((Y-拱)/拱)**2>1))
    return hole
