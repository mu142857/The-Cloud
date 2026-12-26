"""门槛一家一条：踩低的地方真的凹下去一格，不在正中、边不齐；七家做得重些。画在工程现在的前墙上，只留变了的格子当补丁。
python3 -B 门槛.py            出 待审/门槛/<块>_<屋>.png（补丁）、原_<块>_<屋>.png（盖住的那些格子原来什么样）
python3 -B 门槛.py 装 <工程>   先对一遍：盖住的格子和出图时一样才贴，有一格对不上那扇就不动。加「写」才写
行：Y1 是门洞底下第一行（槛面），Y1+1 是槛的立面，再往下是墙脚。她落脚的线、门洞都不动"""
import sys,json; from pathlib import Path
import numpy as np; from PIL import Image
H=Path(__file__).resolve().parent; R=H.parents[3]; O=H.parents[2]/'art/sand_town/沙漠房子/待审/门槛'; 区='art/newlook/areas'
hexs=lambda *s:[tuple(int(h[i:i+2],16) for i in (0,2,4)) for h in s]
k=lambda c,m:tuple(int(np.clip(v*m,0,255)) for v in c)
混=lambda a,b,t:tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))
class 槛:
    def __init__(s,a,h,seed):
        s.a=a; s.X0,_,s.X1,s.Y=h; s.r=np.random.default_rng(seed); y=s.Y; m=(s.X0+s.X1)//2; s.亮=tuple(int(v) for v in a[y,m,:3]); s.面=tuple(int(v) for v in a[y,s.X0+2,:3]); s.立=tuple(int(v) for v in a[y+1,s.X0+2,:3])
        s.暗=混(k(s.面,.55),(70,30,26),.45); s.d=np.zeros(a.shape[1],int)
    def 点(s,x,y,c):
        if 0<=x<s.a.shape[1] and 0<=y<s.a.shape[0] and s.a[y,x,3]: s.a[y,x,:3]=c
    def 底(s,左,右):
        """重铺一条：槛面、立面都有慢慢的深浅；两头伸进墙里的长短各家不同，多出来的那截还给墙"""
        y=s.Y; p=s.r.random(3)*6; x0,x1=s.X0-左,s.X1+右; s.x0,s.x1=x0,x1
        for x in range(s.X0-6,s.X1+6):
            if x0<=x<x1:
                v=np.sin(x*.17+p[0])+.5*np.sin(x*.29+p[1]); s.点(x,y,k(s.面,1.05 if v>.7 else .95 if v<-.7 else 1)); w=np.sin(x*.14+p[2]); s.点(x,y+1,k(s.立,1.08 if w>.5 else .94 if w<-.5 else 1))
            elif x<s.X0-3 or x>=s.X1+3:                                      # 墙面接下来
                for q in (y,y+1): c=s.a[y-1-(q-y),x]; c[3] and s.点(x,q,tuple(int(v) for v in c[:3]))
        s.点(x0,y,k(s.面,.84)); s.点(x1-1,y,k(s.面,.8))
    def 凹(s,x0,x1,深=1,磨=1.):
        """x0～x1（从门洞左边数）踩低了：前沿低一格，看得见后头的暗；磨圆的棱最亮，两头收成一格一格的缓坡"""
        y=s.Y; a,b=s.X0+x0,s.X0+x1; c=a+(b-a)*(.36+.28*s.r.random())
        for x in range(a,b):
            t=(x-a+.5)/(c-a) if x<c else (b-x-.5)/(b-c); s.d[x]=1
            s.点(x,y,混(s.面,s.暗,min(1,.35+1.3*t))); s.点(x,y+1,混(s.面,k(s.亮,1.02),min(1,.15+1.25*t)*磨)); 底=s.a[y+2,x]; 底[3] and s.点(x,y+2,混(tuple(int(v) for v in 底[:3]),s.立,.5 if .2<t else .25))
            if 深>1 and t>.55: s.点(x,y+1,混(s.面,s.暗,.7)); s.点(x,y+2,k(s.亮,.98)); s.点(x,y+3,k(s.立,.95))
        s.点(a-1,y,混(s.面,s.亮,.7)); s.点(b,y,混(s.面,s.亮,.4))
    def 磕(s,x,n=2): [s.点(s.X0+x+i,s.Y,k(s.立,.95 if i else .8)) for i in range(n)]; s.点(s.X0+x+n,s.Y,混(s.面,s.亮,.6))
    def 裂(s,x): s.点(s.X0+x,s.Y,k(s.立,.8)); s.点(s.X0+x,s.Y+1,k(s.立,.62)); s.点(s.X0+x+1,s.Y+2,k(s.立,.8)); s.点(s.X0+x+1,s.Y,混(s.面,s.亮,.5))
    def 沙(s,x,n,c):
        for i in range(n): t=1-abs(i-n*.4)/(n*.62); s.点(s.X0+x+i,s.Y+1,混(s.立,c,.75 if t>.35 else .4)); t>.45 and s.点(s.X0+x+i,s.Y,混(s.面,c,.7))
# ---------------------------------------------------------------- 重的七家
def 车马店(s):
    """牲口天天踏过来：两个前蹄落的坑，一深一浅，槛边让车轴磕掉一角，缝里卡着草"""
    s.底(5,3); s.凹(3,12,2); s.凹(16,22); s.磕(24); s.裂(13); 草=hexs('8a6e4a'); [s.点(s.X0+x,s.Y+1,草[0]) for x in (13,14)]
def 粮行(s):
    """麻袋在槛上拖一把再上肩：左边那扇前头拖出一道长的凹，漏的粮食聚在右头"""
    s.底(3,5); s.凹(2,14,2); 粮=hexs('7d5a36','977044','b38a56'); X=s.X0
    for i,x in enumerate(range(17,27)): t=(1,1,2,2,2,1,2,1,1,0)[i]; s.点(X+x,s.Y+1,粮[t]); 1<i<8 and s.点(X+x,s.Y,粮[(t+i)%2+1])
    s.点(X+15,s.Y+1,粮[0])
def 漂姐家(s):
    """湿衣裳一路滴水：槛是湿的，右头让水冲出一道口子，水顺着口子往外淌，两边泛白碱"""
    s.底(4,5); s.凹(4,11); 湿=(66,44,42); y=s.Y; X=s.X0
    for x in range(2,21): c=s.a[y+1,X+x,:3]; s.点(X+x,y+1,混(tuple(c),湿,.34)); c=s.a[y,X+x,:3]; s.点(X+x,y,混(tuple(c),湿,.2))
    for q,(x0,x1) in enumerate(((15,18),(15,19),(16,20),(16,21))): [s.点(X+x,y+q,混(湿,(150,120,110),.62 if x==x0+1 and q else .1)) for x in range(x0,x1)]
    for x in range(20,25): s.点(X+x,y+1,混(s.面,(190,166,150),.45 if x<23 else .2))                      # 水干了留下的一片白碱
def 淘渠人家(s):
    """渠水泡过的木槛，胀起来又塌下去：左半截鼓着，右半截烂低了，槛下积一层淤泥，长苔"""
    s.底(4,4); s.凹(12,21); X=s.X0; y=s.Y; 泥=hexs('3c2720','4e352b'); 苔=hexs('44402a','545033')
    for x in range(-3,27): n=2+(1 if np.sin(x*.5+1)>.2 else 0); [s.点(X+x,y+q,混(泥[0 if q==n else 1],s.立,.3)) for q in range(2 if not 12<=x<21 else 3,n+1)]
    for x,c in ((-3,0),(-2,1),(-1,1),(0,1),(1,0)): s.点(X+x,y+1,苔[c])
    s.点(X-1,y,苔[1]); s.裂(8)
def 通铺西(s):
    """原来的石槛早碎了，剩左边一截；右边垫一块车板凑数，板头翘着，底下塞着半块砖"""
    s.底(5,4); X=s.X0; y=s.Y; 木=hexs('3d1f19','633c2f','8f664b','a87f5e'); s.凹(1,7); 砖=hexs('7d3a28','a5543a')
    for x in range(9,28): 
        起=1 if x>22 else 0; s.点(X+x,y,木[3] if not 13<=x<18 else 木[2]); s.点(X+x,y+1,木[1] if (x*3)%7 else 木[2]); s.点(X+x,y+2,木[0] if x<26 else k(s.立,.7))
    for x in range(13,18): s.点(X+x,y,木[1]); s.点(X+x,y+1,木[3])
    s.点(X+8,y,k(s.立,.6)); s.点(X+8,y+1,k(s.立,.5)); [s.点(X+x,y+2,砖[1 if x<23 else 0]) for x in range(20,25)]; s.点(X+27,y,木[2]); s.点(X+11,y,木[0]); s.点(X+25,y,木[0])
def 糖铺(s):
    """小孩踮着脚在这儿等，右边踩得最低；化了的糖淌下来一道，沾着灰，黑亮黑亮"""
    s.底(3,4); s.凹(12,21,2); X=s.X0; y=s.Y; 糖=hexs('4a2418','7a3f24','b8763e')
    for x,q,c in ((5,0,1),(6,0,2),(7,0,1),(8,0,1),(5,1,1),(6,1,2),(7,1,0),(6,2,1),(6,3,0),(9,0,0)): s.点(X+x,y+q,糖[c])
    s.磕(1)
def 缸婆家(s):
    """碎缸片一片挨一片立着码的，长短不齐；踩得多的那几片矮了，缺了一片，露着泥"""
    s.底(4,3); X=s.X0; y=s.Y; 瓦=[k(s.立,.75),s.立,s.面,s.亮]; x=-4; i=0
    while x<s.X1-X+3:
        w=(3,4,2,3,5,3,2,4,3)[i%9]; 低=5<=x<14; 缺=i==5
        for j in range(w):
            if x+j>=s.X1-X+3: break
            e=j==w-1
            if 缺: s.点(X+x+j,y,k(s.立,.5)); s.点(X+x+j,y+1,k(s.立,.72)); continue
            if 低: s.点(X+x+j,y,k(s.立,.55)); s.点(X+x+j,y+1,瓦[0] if e else 瓦[3]); s.点(X+x+j,y+2,瓦[0] if e else 瓦[1])
            else: s.点(X+x+j,y,瓦[1] if e else 瓦[2 if i%2 else 3]); s.点(X+x+j,y+1,瓦[0] if e else 瓦[1])
        x+=w; i+=1
# ---------------------------------------------------------------- 轻的十家：只踩凹，偏一边
def 银行(s): s.底(5,5); s.凹(12,20); s.裂(6)                             # 来人站右边敲小窗
def 敲鼓的家(s): s.底(2,5); s.凹(3,10); s.磕(22)
def 赶鸟人家(s): s.底(5,2); s.凹(10,16)
def 通铺东(s): s.底(3,3); s.凹(2,13); s.裂(16)
def 布庄(s): s.底(4,2); s.凹(11,22)
def 写信的(s): s.底(2,5); s.凹(5,11,磨=.8)
def 驼叔家(s): s.底(4,3); s.凹(12,23); s.沙(-2,8,(196,150,110))
def 茶馆(s): s.底(5,4); s.凹(2,12); s.磕(19,3)
def 菜铺(s): s.底(2,3); s.凹(9,19,磨=.9)
def 药铺(s): s.底(5,3); s.凹(15,24); s.裂(9)
家={'sand_zhenxi/che#0':车马店,'sand_ji_s4/liang2#0':粮行,'sand_huaishu/piao#0':漂姐家,'sand_qu_x2/tao#0':淘渠人家,'sand_yaopo/pu#0':通铺西,'sand_ji_s2/tang#0':糖铺,'sand_huaishu/gang#0':缸婆家,
   'sand_huaishu/bank#0':银行,'sand_ji_s3/gu#0':敲鼓的家,'sand_huaishu/shu#0':赶鸟人家,'sand_yaopo/pu#1':通铺东,'sand_ji_s2/bu#0':布庄,'sand_ji_x2/xin#0':写信的,'sand_huaishu/tuo#0':驼叔家,'sand_ji_x4/cha#0':茶馆,'sand_ji_s4/cai#0':菜铺,'sand_ji_x3/yao#0':药铺}
def 墙(P,键): b,h=键.split('/'); return P/区/b/'houses'/h/'前墙.png'
def 出(P=R/'cloud_steam'):
    O.mkdir(parents=True,exist_ok=True); B=json.loads((P/'data/doors.json').read_text())['houses']; 图={}
    for i,(q,fn) in enumerate(家.items()):
        键,n=q.split('#'); a0=图.setdefault(键,[np.array(Image.open(墙(P,键)).convert('RGBA'))]*2); a=a0[1].copy(); fn(槛(a,B[键]['doors'][int(n)]['hole'],40+i)); 图[键]=[a0[0],a]
    for 键,(旧,新) in 图.items():
        m=(旧!=新).any(-1); assert (旧[...,3]==新[...,3]).all(); f=键.replace('/','_')+'.png'
        for 名,a in ((f,新),('原_'+f,旧)): p=a.copy(); p[~m]=0; Image.fromarray(p).save(O/名)
        ys,xs=np.nonzero(m); print(键,int(m.sum()),'格 行',ys.min(),'~',ys.max())
def 装(P,写):
    坏=0
    for f in sorted(O.glob('原_*.png')):
        n=f.name[2:]; 键=next(q for q in 家 if q.split('#')[0].replace('/','_')+'.png'==n).split('#')[0]; g=墙(P,键); a=np.array(Image.open(g).convert('RGBA')); 旧=np.array(Image.open(f)); 新=np.array(Image.open(O/n)); m=新[...,3]>0
        if a.shape!=新.shape: print(键,'尺寸变了'); 坏+=1; continue
        if (a[m]==新[m]).all(): print(键,'已经装过'); continue
        d=int((a[m]!=旧[m]).any(-1).sum())
        if d: print(键,'盖住的地方有',d,'格跟出图时不一样，没动'); 坏+=1; continue
        if 写: a[m]=新[m]; Image.fromarray(a).save(g)
        print(键,'写好' if 写 else '对得上',int(m.sum()),'格')
    print('对不上',坏,'家')
if __name__=='__main__': 装(Path(sys.argv[2]),'写' in sys.argv) if '装' in sys.argv else 出()
