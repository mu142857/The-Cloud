"""小奥斯卡 · 凉沟。用 AI Oscar 的 venv 与 PYTHONPATH，在 planets 下运行。"""
from pathlib import Path
from random import Random
from math import sin, cos, pi
import json
import numpy as np
from oscarkit.canvas import Canvas, rgba

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'art/newlook'
def save(c, file):
    path = ART / file
    assert path.relative_to(ROOT.parent).as_posix() not in json.loads((ROOT.parent/'art/手改清单.json').read_text())['files']
    assert set(np.unique(c.a[...,3])) <= {0,255}
    c.save(path)

def boughs():
    c=Canvas(480,270)
    y,x = np.indices((270,480))
    r=Random(151)
    rng=np.random.default_rng(974)
    def grain(w,h):
        return rng.uniform(-1,1,(270//h+1,480//w+1))[y//h,x//w]
    def paint(mask,v,colors):
        ramp=np.array([rgba(k) for k in colors.split()])
        c.a[mask]=ramp[np.rint(v[mask]).astype(int).clip(0,len(ramp)-1)]
    bark='190f09 21130b 29190f 332114 40291a 533720 69472a 805c34 9e7943 b69958 d9c179'
    # 斜向砂岩。凹进山体的暗面、凸出的岩脊，左边树影落在上面。
    t=y+.12*x+3*np.sin(x/28)+grain(11,4)*1.1+grain(5,2)*.5
    u=t%29
    v=2.7+grain(31,13)*.42+grain(9,4)*.19+grain(4,2)*.11+.45*np.sin(t/5)
    v+=1.1*(u<3)-1.25*(u>26)-.55*(u>22)+.43*np.sin(x/13+t/38)
    v-=1.9*np.exp(-abs(x-390)/16)+np.clip((y-200)/25,0,1.3)
    v+=np.clip((99-y)/20,0,1)
    stone=(x>=376)&(y>70+9*np.sin(x/17)+grain(5,4)*3)&(y<226)
    paint(stone, v,'1b100c 24150f 2d1b14 382417 442e21 543824 6a482a')
    # 一棵大树与一棵背光的幼树。木纹绕过树瘤，在根部沿受力方向分叉。
    fleck=grain(7,7)*.6+grain(3,4)*.34+grain(2,2)*.16
    bend=4*np.sin(y/30)+np.sin(y/8)+fleck
    flare=np.clip((y-154)/74,0,1)**3.2
    for left in (True,False):
        if left:
            edge=113+bend+flare*61
            d=edge-x
            mask=(d>=0)&(y>=56+8*np.sin(x/19)+fleck*5)&(y<228)
            a=x-4*np.sin(y/44)-flare*np.maximum(0,x-35)*.44
            knots=[(32,104,13,20),(87,71,7,10),(103,185,6,15),(9,165,7,10)]
        else:
            edge=359+3*np.sin(y/26)+fleck-flare*10
            d=x-edge
            mask=(d>=0)&(d<28+flare*20+bend)&(y>47+7*np.sin(x/13)+fleck*4)&(y<227)
            a=d-flare*(d-14)*.37
            knots=[(373,134,7,12)]
        for px,py,w,h in knots:
            a=a+(x-px)*1.9*np.exp(-((x-px)/w)**2-((y-py)/h)**2)
        g=a+np.sin(.29*a+.058*y)*1.25+.64*np.sin(.09*y+a*.5)+fleck
        ridges=np.sin(.46*g)+.46*np.sin(.9*g+1)+.26*np.sin(2.65*g)
        v=2.8+.76*ridges+.53*np.sin(a/5.4+y/73)+.46*fleck+.37*grain(5,17)
        v+=np.exp(-d/12)*(2+1.7*np.sin(.17*y+x*.13))*(d>=0)
        v+=2.9*(d<2)+1.2*(d<1)
        v-=1.4*np.clip((90-y)/32,0,1)+.9*(y>221)
        for px,py,w,h in knots:
            l=np.hypot((x-px+np.sin(y*.2))/w,(y-py)/h)+fleck*.08
            v=np.where(l<1.12,2.95+np.cos(5*pi*l)*1.5+(py-y)/h-.9*(l<.42),v)
        paint(mask,v,bark)
        # 零星苔衣。根部与背阴侧较密，留整片未长苔的树皮给身高线。
        for px,py,w,h in ([(11,75,13,16),(83,109,9,15),(37,208,12,16),(120,213,19,14)] if left else [(383,76,8,16),(389,190,8,21),(370,222,21,5)]):
            moss=np.hypot((x-px)/w,(y-py)/h)+fleck*.47+grain(4,5)*.25
            paint(mask&(moss<1),2+.55*fleck+.56*np.sin(x/4)-.9*moss+(py-y)/h,'1c1908 252409 31330f 424518 5c5e22 76752b')
    # 白灰扇贝、黄泥螺和两排身高线。
    for xx,ys,col in ((57,[209,192,171,159,151],'c1b59a'),(79,[206,186,170,154,150],'a16a35')):
        for k,b in enumerate(ys):
            w=[6,4,7,5,6][k]
            c.line(xx-w,b+1,xx+w,b+(k%2),col)
            c.line(xx-w+1,b,xx+w-2,b-1+k%2,col)
    c.polyline([(51,142),(50,137),(53,133),(57,132),(62,133),(64,137),(63,142),(51,142)],'c1b59a')
    for a in (53,57,61): c.line(a,134,57,142,'c1b59a')
    c.polyline([(round(79+t*.59*cos(t)),round(137+t*.59*sin(t))) for t in np.arange(.3,12.7,.15)],'a16a35')
    # 成对绕结，受力端拉紧。吊床绳另画在角色动画上。
    for px,w,side in [(94,17,1),(371,14,-1)]:
        for k in range(4):
            for j in range(-w,w+1):
                b=86+3*k+round((1-(j/w)**2)*2+sin(j*.13+k*2)*.9)
                c.put(px+j,b+2,'27180d')
                c.put(px+j,b+1,'644224')
                c.put(px+j,b,'b59058' if (j+2*k)%4 and j*side>-7 else '88653d')
        for k in range(3):
            a=px+(w-6+k*2)*side
            c.line(a,86,a-3*side,98,'452c17')
            c.line(a+side,86,a-2*side,97,'ad8549')
    # 沿树隙向上爬的野藤与叶背透光
    for px,py,length,side in [(22,175,116,1),(374,196,129,1),(404,112,49,-1),(99,86,39,-1),(39,223,29,-1)]:
        for i in range(length):
            a=round(px+side*5*sin(i/13)+i*side*.07)
            b=py-i
            c.put(a,b,'444115')
            c.put(a+1,b,'302c0f')
            if i%6: continue
            s=side*(-1 if i%12 else 1)
            w=r.randint(4,10)
            l=r.randint(5,12)
            c.poly([(a,b),(a+s*3,b-2),(a+s*w,b),(a+s*(w+1),b+l),(a+s*3,b+l-3)],'202509')
            c.poly([(a,b),(a+s*3,b-2),(a+s*w,b),(a+s*(w+1),b+l)],r.choice(['414918','353d11','515722']))
            c.line(a+s*2,b-1,a+s*5,b-1,'66672a')
    return c

def grapes():
    """按原来七根梗的尺寸构图，透光处只点几粒亮色。"""
    c=Canvas(224,56)
    src=json.loads((ART/'lianggou/踩上去会动/件.json').read_text())
    bits=next(t for t in src['things'] if t['name']=='葡萄')['bits']
    cols='36371c 474a22 5a6027 727c30 8e993e a9ae49 c6c561 dbd57a f3e591'.split()
    for i,bit in enumerate(b for b in bits if b['kind']=='摆'):
        w,h=bit['cell'][2:]
        ox=i*32
        mid=ox+w//2
        r=Random(325+i)
        rad=3 if w<22 else 4
        top=round(h*.22)
        c.polyline([(mid,0),(mid-1,4),(mid+1,top),(mid-2,top+6)],cols[1])
        c.line(mid,0,mid+1,top-1,cols[3])
        c.line(mid,top-3,mid+w//3,top+3,cols[2])
        c.line(mid,top-3,mid-w//3,top+4,cols[2])
        # 密排的内层果粒处于背光面，果梗不能透出天空。
        c.poly([(mid,top-2),(ox+w-3,top+3),(ox+w-4,top+8),
                (mid+2,h-6),(mid-1,h-4),(ox+3,top+8),(ox+3,top+2)],cols[1])
        for row,cy in enumerate(range(top+1,h-rad+1,rad+1)):
            u=(cy-top)/(h-top)
            span=max(0,(w/2-rad-1)*(1-u**1.66))
            count=max(1,round(span*2/(rad*1.53))+1-(row%2 if span<5 else 0))
            for j in range(count):
                shift=0 if count==1 else (2*j/(count-1)-1)*span
                a=round(mid+shift)+r.choice([-1,0,0,1])
                b=min(h-rad-1,cy+r.randint(-1,1))
                size=rad if count<3 or row%2 else rad-0.5
                k=r.choice([2,3,3,4])+(shift<0)+(u>.64)-(u<.2)
                c.ellipse(a,b,size,size,cols[max(k-2,0)])
                c.ellipse(a,b-1,size-.35,size-1,cols[k])
                c.ellipse(a-1,b-1,size-2,size-2,cols[k+1])
                if r.random()<.34: c.put(a-1,b-size+1,cols[min(k+3,8)])
        for side in [-1,1]:
            c.poly([(mid,top-2),(mid+side*4,top-5),(mid+side*(w//2-1),top-4),(mid+side*5,top),(mid,top+1)],'4d5e26')
            c.line(mid,top-2,mid+side*(w//2-2),top-4,'788237')
    return c

def stopper():
    """两格。缸底的黄铜放水口、拴了红布条的软木塞。共同锚点是孔的中心。"""
    c = Canvas(32,14)
    ink, copper, gold, lit = '291910','764126','bc8040','f8d58b'
    c.ellipse(5,7,5,5,ink)
    c.ellipse(5,7,4,4,copper)
    c.ellipse(5,6,4,3,gold)
    c.ellipse(5,7,3,3,ink)
    c.line(4,3,6,3,lit)
    c.put(2,5,lit)
    c.line(4,10,6,10,gold)
    c.poly([(17,5),(23,4),(25,6),(25,9),(18,10)],ink)
    c.poly([(18,6),(23,5),(23,8),(18,8)],copper)
    c.line(18,6,23,5,gold)
    c.ellipse(24,7,2,4,ink)
    c.ellipse(24,7,1,3,gold)
    c.line(23,5,24,4,lit)
    c.polyline([(25,7),(29,7),(30,5),(28,4),(26,6),(28,9),(29,11)],'742122')
    c.polyline([(25,6),(28,4),(29,5),(28,6),(26,6),(27,9),(29,10)],'d45130')
    c.line(27,5,28,4,'ffac64')
    return c

if __name__=='__main__':
    save(stopper(),'big_ear/水塞.png')
    save(grapes(),'lianggou/葡萄串.png')
    c=boughs()
    save(c,'nooks/树后_枝干.png')
    c.a[:,:,:3]=np.rint(c.a[:,:,:3]*[.80,.64,.6]).astype(np.uint8)
    save(c,'nooks/树后_枝干_傍晚.png')
