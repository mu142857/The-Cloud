"""三个方向、每个方向七张 160x90 的小黑白稿，只有四级明暗。出一张拼图。"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import random, math
ROOT=Path(__file__).resolve().parents[3]; OUT=ROOT/'art/sand_town/定调一屏'
T=[22,82,158,236]
oc=Image.open(ROOT/'art/characters/octo/octo.png').convert('RGBA').crop((0,0,96,80)).resize((32,27),0).split()[3]
sh=Image.open(ROOT/'art/cloud_town/ship_parked.png').convert('RGBA').resize((47,18),0).split()[3]
class C:
    def __init__(s,bg): s.im=Image.new('L',(160,90),T[bg]); s.d=ImageDraw.Draw(s.im)
    def p(s,t,*xy): s.d.polygon(xy,fill=T[t]); return s
    def r(s,t,x0,y0,x1,y1): s.d.rectangle((x0,y0,x1,y1),fill=T[t]); return s
    def e(s,t,x,y,rx,ry=None): ry=ry or rx; s.d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=T[t]); return s
    def l(s,t,w,*xy): s.d.line(xy,fill=T[t],width=w); return s
    def octo(s,t,x,y=75,flip=0): m=oc.transpose(0) if flip else oc; s.im.paste(T[t],(x-16,y-20),m); return s
    def ship(s,t,x,y=76,flip=0): m=sh.transpose(0) if flip else sh; s.im.paste(T[t],(x,y-18),m); return s
    def blob(s,t,pts,seed=1,n=9,r=7):
        R=random.Random(seed)
        for (x,y,k) in pts:
            for i in range(n): s.e(t,x+R.uniform(-k,k),y+R.uniform(-k*.5,k*.4),R.uniform(r*.5,r)*k/9)
        return s
    def tree(s,t,x,y=75,k=1.0,w=3,lean=0):
        def b(x0,y0,a,L,w,n):
            x1=x0+math.cos(a)*L; y1=y0-math.sin(a)*L; s.l(t,max(1,round(w)),x0,y0,x1,y1)
            if n: b(x1,y1,a+.55,L*.72,w*.62,n-1); b(x1,y1,a-.62,L*.66,w*.6,n-1)
        b(x,y,math.pi/2+lean,17*k,w,4); return s
    def jar(s,t,x,y,h): s.e(t,x,y-h*.5,h*.36,h*.45); s.r(t,int(x-h*.2),int(y-h),int(x+h*.2),int(y-h*.8)); s.r(t,int(x-h*.22),int(y-3),int(x+h*.22),y); return s
def mesa(c,t,x,w,y,h): return c.p(t,x,y,x+w*.12,y-h,x+w*.8,y-h,x+w,y)
def cloudtower(c,x,y,k=1,a=3,b=2,seed=2):
    c.blob(b,[(x+4*k,y-6*k,14*k),(x+16*k,y-2*k,12*k),(x-16*k,y-2*k,11*k)],seed)
    c.blob(a,[(x-2*k,y-16*k,12*k),(x-3*k,y-30*k,10*k),(x+10*k,y-22*k,9*k),(x-15*k,y-7*k,8*k)],seed+1); return c
L=[]
def add(g,name,c,pick=0): L.append((g,name,c.im,pick))
# ---------------- 甲
c=C(1); cloudtower(c,112,54,1.25); mesa(c,2,0,40,56,6); c.r(3,0,55,160,66); c.p(0,0,63,60,66,110,72,160,74,160,90,0,90); c.ship(0,14,77); c.octo(2,84); add('甲','1 一座云塔，前面全在影子里',c)
c=C(2); c.p(1,0,0,160,0,160,14,120,22,70,18,30,26,0,22); c.blob(1,[(30,20,9),(75,16,9),(120,18,9)],3); c.r(3,0,50,160,74); c.p(0,0,74,160,74,160,90,0,90); c.ship(1,20); c.octo(0,92); add('甲','2 云底当盖子，中间一条白',c)
c=C(2); c.r(3,0,52,160,75); c.p(0,0,0,70,0,58,12,64,24,46,40,40,75,0,75); c.p(0,40,75,84,75,96,80,0,90,0,75); c.r(1,84,76,160,90); c.octo(1,98); c.ship(0,112); add('甲','3 崖头投下影子',c)
c=C(1); cloudtower(c,40,50,1.1,seed=8); c.r(2,0,50,160,75); c.p(3,60,50,160,50,160,75,118,75); c.p(0,0,58,70,60,104,75,160,78,160,90,0,90); c.ship(0,30); c.octo(0,128); add('甲','4 影子的边斜着切过地面',c)
c=C(1); c.blob(3,[(120,30,14),(96,40,10),(140,38,12)],4); c.p(2,0,60,60,52,110,56,160,48,160,90,0,90); c.p(3,60,60,120,58,160,60,160,75,40,75); c.p(0,0,70,50,76,160,78,160,90,0,90); c.tree(0,30,75,1.5,5); c.ship(0,76); c.octo(1,60); add('甲','5 枯树压左边',c)
# 选：上面深天+斜着压过来的大云，影子盖住前面和左半边，章鱼站在影子的豁口里
c=C(1); c.blob(2,[(20,20,17),(52,17,16),(84,20,13),(112,26,9)],6); c.blob(3,[(30,4,14),(62,4,14),(92,10,11),(118,20,8)],7); c.p(1,0,24,30,30,80,28,112,32,96,38,50,38,0,42)
mesa(c,1,0,34,56,16); c.r(3,0,56,160,72); c.p(1,0,56,46,58,70,62,58,66,0,70); c.p(0,0,64,52,69,72,72,72,90,0,90); c.p(1,72,72,112,71,126,75,160,75,160,90,72,90); c.p(2,74,70,122,70,130,75,70,75); c.p(0,60,78,110,82,160,78,160,90,0,90); c.ship(0,14,76); c.octo(0,98); add('甲','6 云斜压下来，影子开了个豁口',c,1)
c=C(3); c.e(2,80,10,60,14); c.r(2,0,50,160,75); c.r(0,0,75,160,90); c.ship(0,56); c.octo(1,120); c.p(0,60,76,104,76,98,79,64,79); add('甲','7 只有脚下短影',c)
# ---------------- 乙
def sky(c,x,y): c.e(2,x,y,64,40); c.e(3,x,y,26,17); return c
c=sky(C(1),118,50); c.r(1,0,60,160,75); c.r(0,0,75,160,90); c.tree(0,130,75,1.4,4); c.ship(0,20); c.octo(0,88); add('乙','1 太阳挂在枯树后面',c)
c=sky(C(1),62,56); c.p(1,0,64,50,60,100,64,160,58,160,90,0,90); c.p(0,0,74,60,75,160,76,160,90,0,90); c.ship(0,40,76); c.octo(0,112); add('乙','2 飞船挡住太阳',c)
c=sky(C(1),104,50); c.p(2,0,62,70,58,160,62,160,75,0,75); c.r(0,0,75,160,90); c.p(0,0,0,16,0,13,40,20,75,30,90,0,90); c.l(0,5,12,30,40,12,74,8,96,-2); c.l(0,3,40,12,56,20,70,18); c.l(0,2,56,20,64,28); c.ship(0,34); c.octo(0,112); add('乙','3 大树框住左上，太阳在右',c)
c=sky(C(2),80,50)
for x,w,h in [(4,16,60),(40,8,34),(66,6,22),(110,9,30),(134,20,66)]: c.p(1 if h<50 else 0,x,75,x+2,75-h,x+w-1,74-h,x+w+2,75)
c.r(0,0,75,160,90); c.octo(0,88); add('乙','4 石柱像树干',c)
c=sky(C(1),40,66); c.r(1,0,72,160,78); c.r(0,0,77,160,90); c.ship(0,70,78); c.octo(0,134,77); add('乙','5 地平线压到最低',c)
c=sky(C(1),124,48); c.p(1,0,48,30,50,64,58,110,64,160,66,160,90,0,90); c.p(2,20,62,90,60,160,64,160,70,60,70); c.p(0,0,58,24,60,56,70,100,75,160,75,160,90,0,90); c.tree(0,26,62,2.0,6,.12); c.ship(0,58,76); c.octo(0,124); c.p(3,66,69,118,67,150,72,120,74,70,73); add('乙','6 坡从左上斜下来，树在坡上，尘在光里',c,1)
c=sky(C(1),80,40); c.p(0,0,40,40,60,60,75,100,75,120,60,160,36,160,90,0,90); c.octo(0,80); add('乙','7 夹在两坡中间',c)
# ---------------- 丙  装车的大草棚
def out(c,x0,x1): c.r(3,x0,26,x1,60); c.r(2,x0,58,x1,75); return c
def floor(c): c.r(0,0,75,160,90); return c
c=C(1); out(c,20,140); c.r(0,0,0,160,20)
for x in (18,70,122,150): c.r(0,x,18,x+3,75)
floor(c); c.octo(0,96); add('丙','1 平顶棚，四根柱子',c)
c=C(0); c.p(3,40,30,120,30,120,60,40,60); c.r(2,40,58,120,75); floor(c); c.jar(0,24,90,56).jar(0,142,90,64); c.octo(1,80); add('丙','2 从两只大缸中间看出去',c)
c=C(1); c.p(0,0,0,160,0,160,12,0,30); out(c,84,150)
for x in (20,52,84): c.p(2,x,14,x+9,14,x+37,75,x+22,75)
floor(c); c.octo(3,66); c.r(0,84,14,87,75); add('丙','3 斜棚顶漏三道光',c)
c=C(0); c.p(3,30,34,70,28,70,66,30,66); c.octo(2,110); c.p(2,70,8,82,8,134,75,96,75); floor(c); c.octo(0,114); add('丙','4 一个洞一道光',c)
c=C(3); c.r(2,0,56,160,75); c.p(0,0,0,160,0,160,20,120,30,80,18,40,34,0,20); floor(c); c.r(0,38,30,40,75); c.r(0,118,28,120,75); c.octo(0,80); add('丙','5 布棚垂下来',c)
c=C(1); c.p(0,0,0,160,0,160,10,96,16,0,34); out(c,0,58); c.r(1,60,20,160,75)
for i,(x,y) in enumerate([(118,75),(134,75),(150,75),(126,59),(142,59),(156,59),(134,43),(150,43),(146,28)]): c.jar(0,x,y,17)
c.p(2,66,20,82,19,112,75,84,75); c.p(3,72,20,77,20,106,75,94,75); floor(c); c.p(3,86,74,112,74,114,76,84,76); c.r(0,57,20,61,75); c.octo(0,97); c.l(0,1,0,60,57,60); add('丙','6 罐子山，一道光',c,1)
c=C(0)
for x in range(10,160,26): c.p(2,x,0,x+5,0,x+25,75,x+14,75)
floor(c); c.octo(3,80); add('丙','7 满棚漏光',c)
f=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',13)
W=Image.new('L',(7*(240+8)+8,3*(135+26)+8),50); d=ImageDraw.Draw(W); cnt={}
for g,n,im,pk in L:
    i=cnt.get(g,0); cnt[g]=i+1; x=8+i*248; y=8+'甲乙丙'.index(g)*161
    if pk: d.rectangle((x-4,y-4,x+243,y+138),fill=255)
    W.paste(im.resize((240,135),0),(x,y)); d.text((x,y+138),g+n,fill=255 if pk else 170,font=f)
W.save(OUT/'小黑白稿.png'); print(W.size)
