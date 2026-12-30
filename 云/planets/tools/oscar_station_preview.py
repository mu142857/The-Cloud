"""奥斯卡星两站的离线合成。不开引擎，照 oscar_hall.gd 的顺序和公式拼：视差、人群上色、光锥、湿地倒影、暗角。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_station_preview.py

写出 planets/docs/奥斯卡两站_重画对照.png、奥斯卡两站_去色.png，planets/art/oscar/station/{central,visit}.png，
和开发者地图的两张缩略图 art/dev_warp/home__oscar_{central,visit}.png。
主角的触手在游戏里是现算的，这里只画个大概；雨、涟漪、窗的闪烁没画。
"""
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import oscar_station_art as art
ROOT=Path(__file__).resolve().parents[2]
def load(p): return np.asarray(Image.open(ROOT/p).convert('RGBA')).copy()
class View:
    def __init__(s): s.a=np.zeros((270,480,3),float)
    def put(s,img,x,y,mul=None):
        x=int(round(x));y=int(round(y));h,w=img.shape[:2]
        x0,x1=max(0,x),min(480,x+w);y0,y1=max(0,y),min(270,y+h)
        if x0>=x1 or y0>=y1:return
        p=img[y0-y:y1-y,x0-x:x1-x].astype(float);al=p[...,3:]/255
        c=p[...,:3]*(1 if mul is None else np.array(mul))
        s.a[y0:y1,x0:x1]=s.a[y0:y1,x0:x1]*(1-al)+c*al
    def tile(s,img,off,y):
        w=img.shape[1];off=int(round(off))%w
        for k in(-off,w-off):s.put(img,k,y)
    def add(s,img,cx,cy):
        h,w=img.shape[:2];x=int(round(cx-w/2));y=int(round(cy-h/2))
        x0,x1=max(0,x),min(480,x+w);y0,y1=max(0,y),min(270,y+h)
        if x0>=x1 or y0>=y1:return
        p=img[y0-y:y1-y,x0-x:x1-x].astype(float)
        s.a[y0:y1,x0:x1]=np.minimum(255,s.a[y0:y1,x0:x1]+p[...,:3]*p[...,3:]/255)
    def cone(s,cx,y0,y1,tw,bw,col=(.78,.86,.9),al=(.22,.13,0)):
        for y in range(max(0,y0),min(270,y1)):
            t=(y-y0)/(y1-y0);a=np.interp(t,[0,.55,1],al);hw=tw/2+(bw-tw)/2*t
            x0,x1=max(0,int(cx-hw+.5)),min(480,int(cx+hw+.5))
            if x1>x0:s.a[y,x0:x1]=np.minimum(255,s.a[y,x0:x1]+np.array(col)*255*a)
    def beam(s,pts,al,col):
        """和 oscar_hall.gd 的 _beam 一样：每个角各有强弱，这里按两个三角形插值。"""
        Y,X=np.mgrid[0:270,0:480]+.5;g=np.zeros((270,480))
        for i,j,k in((0,1,2),(0,2,3)):
            (ax,ay),(bx,by),(cx,cy)=pts[i],pts[j],pts[k];d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
            u=((by-cy)*(X-cx)+(cx-bx)*(Y-cy))/d;w=((cy-ay)*(X-cx)+(ax-cx)*(Y-cy))/d;q=1-u-w
            g=np.where((u>=0)&(w>=0)&(q>=0),u*al[i]+w*al[j]+q*al[k],g)
        s.a[:]=np.minimum(255,s.a[...,:3]+g[...,None]*np.array(col)*255)
    def wet(s,ground,near=.4,far=.18,tint=(.78,.86,.97),keep=.55,streak=.95,addm=.16,persp=.0125,slen=.35,ripple=1.2,cam=0):
        src=s.a.copy()/255;out=src.copy();rng=np.random.default_rng(3)
        tint=np.array(tint)
        for y in range(ground+1,270):
            d=y-ground;dep=min(1,max(0,(d-1)/(270-ground-2)))
            band=d//2;off=int(np.floor(np.sin(band*1.9+2)*ripple*(.2+.8*dep)+.5))
            sy=max(0,int(np.floor(ground+1-d*(1+persp*d)+.5)))
            xs=np.clip(np.arange(480)+off,0,479);k=near+(far-near)*dep
            col=src[y]*(1+(keep-1)*k/near)+src[sy][xs]*tint*k
            acc=np.zeros((480,3))
            for q in(150,112,88,62,38,24):
                c=src[max(0,ground-q)][xs];l=c@np.array([.3,.59,.11]);t=np.clip((l-.4)/.22,0,1);acc=np.maximum(acc,c*(t*t*(3-2*t))[:,None])
            gap=np.repeat(np.random.default_rng(band//2*7+1).random(480),1)<.12
            if d>=2:col=col+np.minimum(acc*tint*streak*(1-dep*slen)*(~gap)[:,None],addm)
            out[y]=np.floor(col*48+.5)/48
        s.a=np.clip(out,0,1)*255
    def vig(s,strength=.55,tint=(.92,.93,.95)):
        Y,X=np.mgrid[:270,:480];px=((X+.5)/240-1)*1.2;py=(Y+.5)/135-1
        v=np.clip((np.hypot(px,py)-.7)/.95,0,1);v=(v*v*(3-2*v))[...,None]
        s.a*=1+(np.array(tint)*(1-strength)-1)*v
    def img(s):return Image.fromarray(np.clip(s.a,0,255).round().astype(np.uint8))
_h={}
def hood(size,typ,frame,left,lo=None,hi=None,rim=None,tint=None,glow=(.38,.49,.525)):
    fw={11:14,18:18,30:26,90:66,100:72,110:79}[size]
    if size not in _h:_h[size]=load(f'art/city/hood_{size}.png')
    t=_h[size][typ*size:typ*size+size,frame*fw:frame*fw+fw].copy()
    if lo is not None:
        g=t[...,0].astype(float);lo,hi,rim=map(np.array,(lo,hi,rim));k=np.clip((g-30)/146,0,1)[...,None]
        c=lo+(hi-lo)*k;c[g>190]=(hi+rim)/2;c[g>225]=glow;c[g>248]=rim
        t[...,:3]=np.clip(c*255,0,255)
    else:t[...,:3]=t[...,:3]*np.array(tint)
    return t[:,::-1] if left else t
def crowd(v,size,feet,n,direc,seed,camoff,area=960,types=10,**kw):
    rng=np.random.default_rng(seed);gap=area/n;x0=rng.random()*area
    for i in range(n):
        x=(x0+i*gap+rng.uniform(-.08,.08)*gap)%area;h=hood(size,int(rng.integers(types)),int(rng.integers(8)),direc<0 if direc else i%2==0,**kw)
        for k in(-area,0,area):v.put(h,x+k-camoff-h.shape[1]/2,feet-size+1)
BACK=dict(lo=(.012,.02,.024),hi=(.169,.18,.192),rim=(.294,.302,.318))
MID=dict(lo=(0,.004,.004),hi=(.212,.22,.235),rim=(.447,.459,.475))
NEAR=dict(lo=(0,0,.004),hi=(.094,.106,.118),rim=(.271,.282,.294))
def law(cam):
    v=View();dy=-40
    v.put(load('art/city/sky.png'),0,0)
    for n,r in(('ridge',.06),('far',.18),('midfar',.38),('mid',.62)):
        v.tile(load(f'art/city/{n}.png'),cam*r,dy)
        q=dict(far=(11,133,40,3,(.471,.478,.494)),midfar=(18,155,30,5,(.424,.435,.447)),mid=(30,177,22,7,(.38,.388,.404))).get(n)
        if q:crowd(v,q[0],q[1]+dy,q[2],0,q[3],cam*r,tint=q[4])
    v.tile(load('art/city/main.png'),cam,dy)
    crowd(v,90,223+dy,16,-1,11,cam,**BACK);crowd(v,100,226+dy,12,1,14,cam,**MID)
    for lx in(130.5,370.5,610.5,850.5,1090.5,1330.5):v.cone(lx-cam,78,188,7,78)
    crowd(v,110,228+dy,3,-1,12,cam,**NEAR)
    v.wet(188,cam=cam)
    for lx in(131,371,611,851,1091,1331):
        v.add(load('art/city/glow_halo.png'),lx-cam,77);v.add(load('art/city/glow_pool.png'),lx-cam,198)
    v.tile(load('art/city/front.png'),cam*1.4,dy);v.vig();return v.img()


D='planets/art/oscar/station/'
FONT=ImageFont.truetype(str(ROOT/'fonts/PixelFont_ui.ttf'),14)
def text(v,s,cx,cy,c):
    m=Image.new('L',(480,270));d=ImageDraw.Draw(m);d.fontmode='1';d.text((round(cx),cy),s,font=FONT,fill=255,anchor='mm')
    v.a[np.asarray(m)>0]=c
def hero(v,x,left=False,y=218):
    m=Image.new('RGBA',(80,72));d=ImageDraw.Draw(m)
    for a,b,c in((-6,-24,(74,34,52)),(6,24,(74,34,52)),(-4,-15,(140,64,64)),(4,16,(140,64,64)),(0,-6,(107,47,60)),(1,8,(107,47,60))):
        d.line((38+a,52,38+(a+b)//2,60,38+b,65),fill=c+(255,),width=3)
    h=load('art/characters/hero/hero_small.png')[:72,:80]
    a=np.asarray(m).copy();k=h[...,3]>0;a[k]=h[k];a[...,:3]=(a[...,:3]*np.array([.85,.89,.92])).astype(np.uint8)
    v.put(a[:,::-1] if left else a,x-38,y-66)
def train(v,x):
    c=load('art/flashback/train_car.png')[:,::-1];v.put(c,x,85)
PL=dict(lo=(.02,.012,.016),hi=(.215,.175,.17),rim=(.5,.38,.3));PL2=dict(lo=(.012,.008,.01),hi=(.145,.12,.125),rim=(.36,.28,.23))
class Folk:
    """照 oscar_folk.gd：同样的名单、同样的位置，过了 t 秒。"""
    WALK=dict(heron=(0,36,20),walrus=(1,22,42),ibex=(3,30,20),mice=(4,20,32),tortoise=(5,14,40))
    WAIT=dict(heron_up=(0,20),toad_up=(1,30),tortoise=(2,40),toad_box=(3,30),hare=(4,14),ibex=(5,20),mice=(6,32))
    def __init__(s,v,cam,t,lights,x0=0,four=None,**dye):s.v,s.cam,s.t,s.lights,s.x0,s.four,s.dye=v,cam,t,lights,x0,four,dye
    def side(s,x):
        g=np.array(s.lights,float)-x;n=1/(1+(g/90)**2)
        return round(float(np.clip(.5+(n*g/(abs(g)+24)).sum()/n.sum()*(6 if s.four else 1.6),0,1))*4)/4
    def draw(s,tex,row,cell,frame,x,feet,way,wide):
        q=s.side(x);x+=s.x0-s.cam;m=q if way>0 else 1-q;a=max(0,round(x-wide/2));b=min(480,round(x+wide/2))
        if b>a:s.v.a[feet+1:feet+3,a:b]*=.35
        q=load(D+f'people/{tex}.png')[row*100:row*100+100,frame*cell:frame*cell+cell];l,r=[cloth(u,*s.four)if s.four else art.dye(u,**s.dye)for u in(q,q[...,[1,1,1,3]])];q=(l*(1-m)+r*m+.5).astype(np.uint8)
        s.v.put(q if way>0 else q[:,::-1],round(x-cell/2),feet-99)
    def stroll(s,who,x,feet,way,speed,left,span):
        row,step,wide=s.WALK[who];s.draw('walk',row,112,int((x*.37+s.t)*speed/step*8)%8,left+(x+way*speed*s.t-left)%span,feet,way,wide)
    def hurry(s,x,feet,way,v,left,span):s.draw('lawyer',0,72,int(s.t*v/39.58*8)%8,left+(x+way*v*s.t-left)%span,feet,way,24)
    def stay(s,who,x,feet,way,frame=0):s.draw('wait',s.WAIT[who][0],112,frame,x,feet,way,s.WAIT[who][1])
def central(cam=280,hx=None,hy=218,left=False,people=True,t=2.,stairs=False,alpha=1.,kiosk=0,walker=None,veil=0.):
    """商业城站台，镜头左边缘在 cam（0 到 280）。stairs：主角在门厅里，画在过路的人后面，再盖上门框和扶手。"""
    v=View();c=D+'central/'
    v.put(load(c+'sky.png'),0,0);v.put(load(c+'far.png'),-round(cam*.12),0)
    v.put(load('planets/art/oscar/metro/gold.png'),246-round(cam*.16),25)
    k=round(cam*.26);v.put(load(c+'block.png'),-k,0)
    for x,y,on,i in json.loads((ROOT/c/'windows.json').read_text()):
        if on and 0<=x-k<479:v.a[y:y+2,x-k:x-k+2]=((221,149,67),(236,175,86),(245,198,113))[i]
    v.put(load(c+'stage.png'),-cam,0);q=load('art/flashback/train_car.png')[:,:343][:,::-1];v.put(q,291-cam,85);v.put(load(c+'wall.png'),-cam,0)
    text(v,'商业城',483-cam,33,(239,198,128));text(v,'出站',110-cam,32,(251,230,184))
    for i,h in enumerate((3,6,4,8,5)):
        x=709+i*4-cam
        if 0<=x<479:v.a[148-h:148,x:x+2]=(228,170,94)
    def me():
        if walker is not None:
            x=round(walker.x)-cam;g=round(walker.ground(0));w=15 if stairs else 24
            for w,q,o in((w,1,.34),(round(w*.66),2,.58)):v.a[g-q:g+2-q,max(0,x-w):x+w]*=1-(1-o)*alpha*(.45 if stairs else 1)
            walker.draw(v,cam,alpha);return
        if hx is None:return
        x=hx-cam;y=hy-1
        for w,q,o in((24,1,.34),(16,2,.58)):v.a[y+1-q:y+3-q,max(0,x-w):x+w]*=o
        o=v.a.copy();hero(v,x,left,hy);v.a=o+(v.a-o)*alpha
    if stairs:me();v.put(load(c+'door.png'),-cam,0)
    if people:
        L=[30,110,190,471,592,716];who=lambda n,l=L:Folk(v,cam,t,l,four=DYE[n])
        for w,x in(("walrus",360),("mice",780),("tortoise",1200)):who(w).stroll(w,x,213,-1,10,-130,1260)
        who("ibex",[592]).stay("ibex",484,215,1);who("heron_up",[716]).stay("heron_up",743,214,-1);who("toad_up",[716]).stay("toad_up",677,215,1)
    machine(v,'planets/art/oscar/metro/',248-cam,625-cam,kiosk)
    if not stairs:me()
    v.wet(218,tint=(.9,.88,.88),streak=.3,addm=.05);v.put(load(c+'front.png'),-round(cam*1.32),0);v.vig(.3,(.95,.92,.92));v.a=v.a*(1-veil)+np.array((13,20,27))*veil;return v.img()
def machine(v,at,kx,rx,frame=0):
    v.a[218:219,max(0,kx-22):max(0,kx+22)]*=.4
    v.put(load(at+'kiosk.png')[:,frame*52:frame*52+52],kx-26,140);v.put(load(at+'reader.png')[:,:16],rx-8,148)
_c=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
DYE={n:(a.split(),r)for n,a,r in(
    ("walrus","1c1219 332029 573638 7d5748","efc680"),
    ("mice","161a22 283040 454f61 737a80","efc680"),
    ("tortoise","181a17 2e2d26 4b4636 776c52","efc680"),
    ("ibex","1a141f 2b2434 46394a 6f5a5a","efc680"),
    ("heron_up","1c1520 332837 594853 8a7066","fbe6b8"),
    ("toad_up","1c151b 332929 554338 846648","fbe6b8"),
)}
def cloth(t,four,rim):
    """oscar_folk.gdshader 的四档那一路。"""
    g=t[...,0].astype(float);k=np.clip((g-30)/146,0,1);s=np.array([_c('#'+h)for h in four]);r=np.array(_c('#'+rim))
    c=np.stack([np.interp(k,(0,1/3,2/3,1),s[:,i])for i in range(3)],-1);c[g>190]=(s[3]+r)/2;c[g>225]=_c('#efc680');c[g>248]=r
    t=t.copy();t[...,:3]=np.clip(c*255,0,255);return t
BR=dict(lo=(.02,.012,.016),hi=(.23,.18,.16),rim=(.66,.47,.29),glow=(.7,.5,.3));QU=dict(lo=(.012,.016,.018),hi=(.21,.19,.175),rim=(.56,.45,.3));KI=dict(lo=(.004,.008,.01),hi=(.19,.2,.215),rim=(.42,.45,.47))
CB=dict(lo=(.012,.02,.024),hi=(.15,.16,.17),rim=(.3,.315,.335));CM=dict(lo=(0,.004,.004),hi=(.2,.21,.225),rim=(.42,.435,.45))
VDYE={n:(a.split(),r)for n,a,r in(("walrus","12161b 1d232b 353e48 59636a","9ba5a5"),("heron","171715 282723 46433c 6e695c","aaaa9e"),("toad_box","181711 2c2921 4c4735 766e50","d0ae77"),("tortoise","141817 242b27 3f4a41 667161","d0ae77"),
    ("hare","11151b 1c252f 333f4a 59666f","a5afaf"),("ibex","171512 2b261d 4b4335 716755","a5afaf"),("mice","131616 1e2525 343e3d 586564","a5afaf"))}
INK=(222,212,190)
def sweep_light(o,dx,t):
    """照 oscar_hall.gd 的 sweep_light()。"""
    rd=lambda q:int(np.floor(abs(q)+.5)*np.sign(q));lean=rd(51*np.sin(t*.42))-90
    for w in(32,19):
        for y in range(92,165):
            u=(y-91.5)/73;h=rd(2.5+(w-2.5)*u);c=rd(537.5+(lean-.5)*u)+dx;a,b=max(0,c-h),min(480,c+h)
            if b>a:o[y,a:b]=o[y,a:b]*.93+np.array((189,214,227))*.07
def shaft(o,p,cx,y):
    h,w=p.shape[:2];x=cx-w//2;a,b=max(0,x),min(480,x+w)
    if b>a:o[y:y+h,a:b]=np.minimum(255,o[y:y+h,a:b]+p[:,a-x:b-x,:3])
def visit(cam,hx=None,car=True,people=True,left=False,sweep=0.,t=2.,walker=None,front=None,dark=.34):
    v=View();E=D+'visit/'
    v.put(load(E+'sky.png'),0,0)
    for n,r in(('ridge',.06),('far',.18),('midfar',.38)):v.tile(load(E+n+'.png'),cam*r,0)
    k=round(cam*.5);v.put(load(E+'yard.png'),-k,0)
    rng=np.random.default_rng(9);y=load(E+'walkers.png')
    for i in range(18):
        r,q=int(rng.integers(4)),int(rng.integers(8));w=y[r*11:r*11+11,q*14:q*14+14][:,::-1];v.put(w,i*53+rng.uniform(-8,8)-k,135)
    sweep_light(v.a,-k,sweep)
    v.put(load(E+'fence.png'),-round(cam*.74),0);v.put(load(E+'stage.png'),-cam,0)
    if car:train(v,-46-cam)
    text(v,'探监区',142-cam,54,INK);text(v,'探监登记',516-cam,60,INK)
    g=load('art/characters/empire_cha/empire_cha.png')[:42,:80][:,::-1];v.put(g,495-cam,111)
    def who(n,l,x0=0):return Folk(v,cam,t,[l],x0,four=VDYE[n])
    if people:
        keep=v.a.copy();Folk(v,cam,t,[432],-120,lo=(.035,.042,.046),hi=(.155,.17,.18),rim=(.33,.355,.365)).hurry(780,212,1,42,20,960)
        who("walrus",432,-120).stroll("walrus",300,215,1,14,20,960);who("heron",432,-120).stroll("heron",620,215,1,14,20,960)
        z=max(0,383-cam);v.a[:,z:]=keep[:,z:]
    v.put(load(E+'near.png'),-cam,0)
    if people:
        for n,l,x,f,w in(("toad_box",530,414,212,1),("tortoise",530,478,213,1),("hare",770,812,214,1),("ibex",770,926,212,-1),("mice",1291,1090,213,1)):who(n,l).stay(n,x,f,w)
    shaft(v.a,load(E+'beam.png'),312-cam,70);shaft(v.a,load(E+'beam_booth.png'),1291-cam,86)
    machine(v,E,383-cam,345-cam)
    if walker is not None:walker.draw(v,cam)
    elif hx:hero(v,hx-cam,left)
    v.wet(218,near=.3,far=.12,tint=(.84,.88,.9),streak=.34,addm=.06,cam=cam);v.put(load(E+'front.png'),-round(cam*1.32)if front is None else -front,0);v.vig(dark,(.95,.95,.95));return v.img()


def sheet(shots, path, grey=False):
    """上下排开，整数倍，不插值。"""
    k = 2
    out = Image.new("RGB", (480 * k, (270 * k + 26) * len(shots)), (24, 24, 26))
    d = ImageDraw.Draw(out); d.fontmode = "1"
    for i, (name, im) in enumerate(shots):
        y = i * (270 * k + 26)
        d.text((8, y + 13), name, font=FONT, fill=(200, 200, 200), anchor="lm")
        out.paste((im.convert("L").convert("RGB") if grey else im).resize((480 * k, 270 * k), Image.NEAREST), (0, y + 26))
    if grey:                                  # 去色的那张缩回一倍：远看主次
        out = Image.new("RGB", (480, 278 * len(shots)), (24, 24, 26))
        for i, (_, im) in enumerate(shots):
            out.paste(im.convert("L").convert("RGB"), (0, 278 * i))
    out.save(ROOT / path)


def main():
    c, v = central(280, 592), [visit(x, h) for x, h in ((0, 110), (480, 705), (960, 1236))]
    shots = [("兜帽大街（法务部，作者的城市）", law(480)), ("商业城站台", c), ("探监区 1  站台", v[0]), ("探监区 2  登记窗口和候见厅", v[1]), ("探监区 3  三部电话和隔离墙", v[2])]
    sheet(shots, "planets/docs/奥斯卡两站_重画对照.png")
    sheet(shots, "planets/docs/奥斯卡两站_去色.png", True)
    strip = Image.new("RGB", (960, 270))                    # 左右两头各一屏
    strip.paste(central(0), (0, 0)); strip.paste(central(280), (480, 0)); strip.save(ROOT / D / "central.png")
    strip = Image.new("RGB", (1440, 270))
    for i, x in enumerate((0, 480, 960)):
        strip.paste(visit(x), (x, 0))
    strip.save(ROOT / D / "visit.png")
    c.resize((160, 90), Image.BOX).save(ROOT / "art/dev_warp/home__oscar_central.png")
    visit(577, 700).resize((160, 90), Image.BOX).save(ROOT / "art/dev_warp/home__oscar_visit.png")


if __name__ == "__main__":
    main()
