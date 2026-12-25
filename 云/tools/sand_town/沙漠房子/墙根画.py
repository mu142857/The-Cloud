"""墙根第 1、2 轮：十五栋房子挨着地的那一圈。只在游戏里现在这张 前墙.png 上加，墙的颜色、轮廓、门洞不动；
茶馆、药铺、写信的三家，墙原来短两行（屋里从墙底下漏出来），补到木台上。
python3 -B 墙根画.py [块/屋 …]    出 待审/墙根（第 2 轮 墙根二）/<块>/<屋>/前墙.png（整张）和 贴片.png（只有改过的格子，同样大小）、探到地面.png。
原.png 是没画墙根以前的前墙，重跑都从它起，装过了再跑也不会叠两遍；谁重画了前墙，先删掉那家的 原.png，在贴之前重跑"""
import sys,json; from pathlib import Path; import numpy as np; from PIL import Image
HH=Path(__file__).resolve().parent; G=HH.parents[3]/'cloud_steam'; OUT=HH.parents[2]/'art/sand_town/沙漠房子/待审/墙根'; 二={'sand_huaishu/mian','sand_huaishu/gang','sand_zhenxi/che','sand_ji_s2/tang','sand_ji_s3/guan'}      # 没审过的放 待审/墙根二，待审/墙根 装图的时候会整夹扫进去
DOOR=json.loads((G/'data/doors.json').read_text())['houses']
c3=lambda s:np.array([int(s[i:i+2],16) for i in (0,2,4)],float)
class 墙:
    def __init__(s,k,补=0,seed=1):
        s.k=k; b,h=k.split('/'); 夹=OUT if s.k not in 二 else OUT.with_name('墙根二'); 底=夹/b/h/'原.png'; 底.parent.mkdir(parents=True,exist_ok=True); 底.exists() or 底.write_bytes((G/f'art/newlook/areas/{b}/houses/{h}/前墙.png').read_bytes()); s.a=np.array(Image.open(底).convert('RGBA')).astype(float); s.原=s.a.copy(); s.H,s.W=s.a.shape[:2]; s.r=np.random.default_rng(seed)
        A=s.a[...,3]>0; low=A.copy(); low[:s.H-60]=False; s.b=np.where(low.any(0),s.H-1-low[::-1].argmax(0),-1); s.锁=np.zeros((s.H,s.W),bool); s.地=np.zeros((s.H,s.W,4)); s.有土=np.zeros(s.W,bool)
        for d in DOOR[k]['doors']: x0,y0,x1,y1=d['hole']; s.锁[y0:y1,x0-1:x1+1]=True
        s.补底=补
        if 补:                                                     # 墙补到台面上：照上头那行往下长，越往下越暗
            台=int(np.median(s.b[s.b>=0]))+补
            for x in range(s.W):
                y=s.b[x]
                if y<0: continue
                t=y-补-1; 缺=台-y
                for j in range(1,缺+1): s.a[y+j,x]=[*(s.a[max(t,0) if not s.锁[t,x] else y,x,:3]*(.86 if j<缺 else .72)),255]
                s.b[x]=max(y,台)
    def 探(s,x,d,c):
        if 0<=x<s.W and s.b[x]>=0 and s.b[x]+d<s.H and not any(q['hole'][0]-3<=x<=q['hole'][2]+3 for q in DOOR[s.k]['doors']): s.地[s.b[x]+d,x]=[*c,255]
    def 可(s,y,x): return 0<=x<s.W and 0<=y<s.H and s.a[y,x,3]>0 and not s.锁[y,x]
    def 混(s,y,x,c,k=1.):
        if s.可(y,x): s.a[y,x,:3]=s.a[y,x,:3]*(1-k)+np.asarray(c)*k
    def 形(s,x0,x1,h,尖=.5,碎=.35,跑=(2,5)):
        """一段高低：两头收到 0，尖在 尖 处，一截一截的（每截 2～5 格宽），不是波浪"""
        n=x1-x0; t=(np.arange(n)+.5)/n; p=np.where(t<尖,t/max(尖,1e-3),(1-t)/max(1-尖,1e-3)); p=np.sin(np.clip(p,0,1)*np.pi/2)**.8; o=np.zeros(n); i=0
        while i<n: w=int(s.r.integers(*跑)); o[i:i+w]=p[min(i+w//2,n-1)]*h*(1+碎*(s.r.random()*2-1)); i+=w
        return o
    def 坡(s,x0,x1,h,尖=.4,抖=.5):
        """土的上沿：两头贴着地慢慢起来，相邻两列最多差 1 格"""
        n=x1-x0; t=(np.arange(n)+.5)/n; p=np.where(t<尖,t/max(尖,.02),(1-t)/max(1-尖,.02)); p=np.clip(p,0,1); p=p*p*(3-2*p); u=s.r.uniform(.15,.85); w=s.r.uniform(.12,.22); p=np.maximum(p*np.interp(t,np.linspace(0,1,5),s.r.uniform(.72,1.,5)),.62*np.exp(-((t-u)/w)**2)*np.minimum(1,np.minimum(t,1-t)*7)); m=max(3,n//5)
        z=np.interp(np.arange(n),np.linspace(0,n-1,m),s.r.random(m)*2-1)*抖*np.minimum(1,p*2); o=np.round(p*h+z)
        for i in range(1,n): o[i]=min(o[i],o[i-1]+1)
        for i in range(n-2,-1,-1): o[i]=min(o[i],o[i+1]+1)
        return np.maximum(o,0)
    def 湿(s,x0,x1,h,c,k=.4,尖=.5,碎=.45):
        a=s.形(x0,x1,h,尖,碎,(3,8)); b=s.形(x0,x1,h*.55,尖,碎,(3,7))
        for i,x in enumerate(range(x0,x1)):
            if not 0<=x<s.W or s.b[x]<0: continue
            for d in range(int(round(a[i]))): s.混(s.b[x]-d,x,c,k*(1.55 if d<b[i] else 1.))
    块=["011 110","0110 1111 0110","01 11 10","0011 1110","110 111 011","010 011 110 100","11 11","00110 11111"]
    def 溅(s,x0,x1,h,c,n,k=.5):
        for _ in range(n):
            m=s.块[int(s.r.integers(len(s.块)))].split(); x=int(s.r.integers(x0,x1)); d=int(h*s.r.random()**1.9)+1; f=s.r.random()<.5; kk=k*(1-.45*d/h)
            if not 0<=x<s.W or s.b[x]<0: continue
            y=s.b[x]-d
            for j,q in enumerate(m):
                for i,v in enumerate(q[::-1] if f else q):
                    if v=='1': s.混(y-j,x+i,c,kk)
    def 堆(s,x0,x1,h,色,尖=.4,粒=True,探=True):
        """积的土：亮中暗三档，背阴那边一块暗的，底下压一道更暗的；色=(亮,中,暗)"""
        亮,中,暗=[c3(q) for q in 色]; p=s.坡(x0,x1,h,尖); n0=int((x1-x0)*.42); q=s.坡(x0+n0,x1,h*.7,.4,.8)
        厚=np.repeat(s.r.integers(0,3,(x1-x0)//4+1),4)
        for i,x in enumerate(range(x0,x1)):
            if not 0<=x<s.W or s.b[x]<0: continue
            H=int(round(p[i])); s.有土[x]|=H>0; Q=int(round(q[i-n0])) if i>=n0 and i-n0<len(q) else 0
            for d in range(H):
                c=中*.5+暗*.5 if d<Q-1 and d<H-1 else 中
                if d==0 and s.补底: c=暗*.55+c*.45
                if H>2 and d>=H-1-厚[i] and x<x0+(x1-x0)*(尖+.12): c=亮*.28+中*.72       # 朝光那半边薄薄一片，不是一圈
                s.混(s.b[x]-d,x,c,1.)
            if H and s.可(s.b[x]-H,x): s.混(s.b[x]-H,x,暗,.18)             # 土靠墙那一道
        if 探 and h>=3:                                              # 摊到地面上的一两行，另存，不进墙
            L=x1-x0; u0=x0+int(L*(.05+.06*s.r.random())); u1=x0+int(L*(.88+.08*s.r.random())); v0=u0+int((u1-u0)*(.2+.2*s.r.random())); v1=u1-int((u1-u0)*(.25+.2*s.r.random()))
            for x in range(u0,u1): s.探(x,1,亮*.6+中*.4 if x<v1 else 中)
            if h>=5:
                for x in range(v0,v1): s.探(x,2,亮*.45+中*.55)
        if 粒:
            for _ in range(max(1,(x1-x0)//9)):
                x=int(s.r.integers(x0+2,max(x0+3,x1-3))); d=int(max(p[x-x0]-2,0)*s.r.random())
                c=亮 if s.r.random()<.4 else 暗; [s.混(s.b[min(x+i,s.W-1)]-d,x+i,c,.4) for i in range(int(s.r.integers(2,5)))]
    def 石(s,x0,w,h,色,歪=0.):
        """压进地里的石头：上沿削过角，左上亮、右下暗，底下让土埋掉一行"""
        亮,中,暗=[c3(q) for q in 色]; cut=max(1,w//5); top=np.full(w,float(h)); 
        for i in range(w):
            l,r_=i,w-1-i
            if l<cut: top[i]-= (cut-l)*(h*.32/cut)+1
            if r_<cut+1: top[i]-=(cut+1-r_)*(h*.4/(cut+1))+.6
        top+=np.linspace(歪,-歪,w); xm=x0+w//2; base=s.b[min(max(xm,0),s.W-1)]
        for i in range(w):
            x=x0+i; t=int(round(max(top[i],1)))
            for d in range(t):
                f=i/w; g=d/max(t,1); c=中
                if g>.62 and f<.68: c=亮
                if f>.6+.25*g or g<.22: c=暗
                s.混(base-d,x,c,1.)
            s.混(base-t,x,暗,.35)
        for i in range(-2,w+2): 0<=x0+i<s.W and s.混(s.b[x0+i],x0+i,暗*.7,.6)
        if w>=8 and not s.补底: [s.探(x0+i,1,暗 if i>w*.5 else 中) for i in range(1,w-1)]
    def 贴地(s,x0,x1,c='2c1512',k=.5):
        x=x0
        while x<x1:
            w=int(s.r.integers(4,13)); e=int(s.r.choice([1,1,2])); kk=k*(.7+.5*s.r.random())
            for q in range(x,min(x+w,x1)):
                if 0<=q<s.W and s.b[q]>=0 and not s.有土[q]:
                    for d in range(e): s.混(s.b[q]-d,q,c3(c),kk*(1 if d==0 else .55))
            x+=w
    def 印(s,x,d,图,色,k=1.):
        """手画的小东西：图=几行字，空格不画；d=底下离墙脚几格"""
        R=图.strip('\n').split('\n'); base=s.b[min(max(x+len(R[0])//2,0),s.W-1)]-d
        for j,q in enumerate(R):
            for i,v in enumerate(q):
                if v in 色: s.混(base-(len(R)-1-j),x+i,c3(色[v]),k)
    def 流(s,x,y0,c,k,长,宽=1):
        """水往下淌的一道：连着的，越往下越淡，偶尔歪一格"""
        for d in range(长):
            if d and s.r.random()<.12: x+=int(s.r.choice([-1,1])); 
            for i in range(宽): s.混(y0+d,x+i,c,k*(1-.5*d/长))
    def 存(s):
        b,h=s.k.split('/'); o=np.clip(np.round(s.a),0,255).astype(np.uint8); d=(OUT if s.k not in 二 else OUT.with_name('墙根二'))/b/h; d.mkdir(parents=True,exist_ok=True); Image.fromarray(o).save(d/'前墙.png'); m=(o!=np.round(s.原).astype(np.uint8)).any(-1); p=o.copy(); p[~m]=0; Image.fromarray(p).save(d/'贴片.png'); g=np.round(s.地).astype(np.uint8); (d/'探到地面.png').unlink(missing_ok=True); g.any() and not s.补底 and Image.fromarray(g).save(d/'探到地面.png'); print(s.k,'改了',int(m.sum()),'格，探到地面',0 if s.补底 else int((g[...,3]>0).sum()))
土=('9a6646','845238','5f3728'); 深=c3('4a2a20'); 泥=c3('6b4130'); 石灰=('a58468','866450','5c3f35'); 砖=('a4553a','83402d','572a22')
def cha():                                                          # 茶馆：窗下泼茶脚、倒茶渣；右边喝茶的人靠着墙蹭
    s=墙('sand_ji_x4/cha',2,11); s.湿(56,108,13,c3('5a3324'),.3,.55); s.流(63,128,c3('5a3324'),.42,16,2); s.流(88,128,c3('5a3324'),.36,17,1); s.流(97,128,c3('5a3324'),.4,14,2)
    s.堆(70,112,6,('6e4a30','513122','381f18'),.45); s.湿(204,268,8,c3('6a4030'),.26,.4); s.溅(206,266,9,泥,9,.4); s.堆(13,48,5,土,.2); s.溅(14,60,10,泥,8,.4)
    s.堆(160,200,3,('a47c62','8a624c','64402f'),.45); s.石(172,8,5,石灰,.5); s.石(184,5,3,石灰); s.堆(266,314,7,土,.8); s.石(291,9,5,砖,.4); s.石(304,6,4,砖,-.3); s.湿(110,133,6,泥,.25)
    s.贴地(13,133); s.贴地(160,314); return s
def yao():                                                          # 药铺：门边倒药渣，洗药的水泼在左边，矮台底下积灰
    s=墙('sand_ji_x3/yao',2,23); s.湿(11,38,12,c3('54402a'),.34,.6); s.溅(12,38,14,c3('54402a'),7,.4); s.堆(11,24,3,土,.2)
    s.堆(70,106,6,('6b4b2f','4d3222','331d17'),.3); s.印(78,2,"a..a\n.aba\n..b.",{'a':'8a6540','b':'2e1a15'}); s.印(86,2,"aa..\n.baa",{'a':'8a6540','b':'2e1a15'})
    s.堆(100,118,3,土,.7); s.湿(116,137,5,c3('2c1713'),.45); s.堆(136,190,3,土,.6); s.堆(170,208,6,土,.8); s.石(189,8,5,石灰,.4); s.石(200,5,3,砖)
    s.贴地(11,38); s.贴地(70,208); return s
def xin():                                                          # 写信的木屋：板脚吸水发黑、烂了两处；涮笔的水从窗台往下淌
    s=墙('sand_ji_x2/xin',2,37); x=12
    while x<96:
        w=int(s.r.integers(6,12)); h=int(s.r.integers(3,10)); [s.湿(x,min(x+w,96),h,c3('3d2119'),.3,.5,.1)]; x+=w
    s.流(68,105,c3('2e1b1c'),.5,13,2); s.流(74,105,c3('2e1b1c'),.42,15,1); s.湿(60,86,7,c3('2e1b1c'),.36,.45)
    s.印(28,0,"..aa..\n.aabaa\nabbbba",{'a':'482820','b':'1f0e0e'}); s.印(50,0,".aa.\nabba",{'a':'482820','b':'1f0e0e'})
    s.印(123,0,"abbbbbbbbbbcbbbbbbbbbbbbbba.\nbbbcbbbbbbbbbbbdbbbbbbcbbbbb\nbbbbbbbbcbbbbbbbbbbbbbbbbbbb\nccccbbbbbbbccccccbbbbbccccc.",{'a':'8d6348','b':'7a5039','c':'61392b','d':'3a201a'}); s.湿(123,152,4,c3('3d2119'),.28)
    s.堆(12,26,3,土,.15,False); s.印(38,0,".ab.\nabbc\n.cc.",{'a':'b89a7c','b':'a08064','c':'74543f'}); s.贴地(12,96); s.贴地(122,153); return s
def bu():                                                           # 布庄：染缸水年年泼在墙脚，留下一层一层的水印
    s=墙('sand_ji_s2/bu',0,41); s.湿(18,100,13,c3('6d3a3c'),.24,.6); s.湿(34,92,9,c3('5b2f38'),.26,.5); s.湿(20,60,5,c3('7d5a2c'),.34,.4); s.流(84,149,c3('6d3a3c'),.4,7,2)
    s.堆(7,44,6,土,.2); s.石(25,9,5,石灰,.5); s.堆(88,103,3,土,.6); s.湿(130,148,9,泥,.35,.7); s.堆(132,148,4,土,.8); s.印(56,0,"..aa...\n.abbaa.\nabbcbba",{'a':'8c5a58','b':'70433f','c':'4c2b2b'})
    s.贴地(7,103); s.贴地(130,148); return s
def zhan():                                                         # 客栈：牲口和脚夫带的泥，溅得高；墙角一块挡车轮的石头；门边刮鞋底的泥
    s=墙('sand_ji_s3/zhan',0,53); s.湿(8,68,8,泥,.34,.35); s.溅(9,66,19,c3('5e3829'),26,.55); s.石(8,14,10,石灰,.8); s.堆(18,58,4,土,.12); s.堆(50,68,4,('7d4c35','653a2a','44261e'),.7); s.石(38,7,4,石灰)
    s.湿(95,109,9,泥,.36,.4); s.溅(96,110,14,c3('5e3829'),6,.5); s.湿(141,159,10,泥,.34,.6); s.堆(134,159,5,土,.9); s.石(146,6,4,砖); s.贴地(8,68); s.贴地(95,110); s.贴地(140,159); return s
def liang2():                                                       # 粮行：扬出来的谷壳扫到墙脚，一个耗子洞
    s=墙('sand_ji_s4/liang2',0,61); 壳=('b08a54','936d3e','68472c'); s.湿(13,35,7,泥,.3); s.堆(13,35,4,壳,.15); s.堆(61,96,4,壳,.12); s.堆(84,132,3,土,.5); s.印(138,0,"..aaa..\n.abbba.\nabbbbba\nabbbbba",{'a':'5a3025','b':'22100f'}); s.堆(143,156,2,壳,.3)
    s.湿(148,184,8,c3('4a2a22'),.3,.7); s.堆(146,184,6,土,.85); s.石(160,10,5,砖,.4); s.石(175,6,3,石灰); s.贴地(13,35); s.贴地(62,138); s.贴地(146,184); return s
def gu():                                                           # 敲鼓的家：大鼓天天贴着墙滚进滚出，蹭出两道弧；换下来的鼓钉木楔堆在墙角
    s=墙('sand_ji_s3/gu',0,71); s.湿(10,45,7,泥,.28,.3)
    for cx,R in ((31,14),(39,10)):                                  # 只剩朝外那半边，蹭得宽、边是糊的
        for x in range(cx-R,cx-R//4):
            e=int(round((R*R-(x-cx)**2)**.5*.8))
            for d in range(4 if x%7 else 3): s.混(s.b[x]-e+d,x,c3('5a3224'),(.2,.3,.26,.14)[d])
    s.堆(10,44,5,土,.15); s.石(19,8,4,石灰,.4); s.印(36,0,"...ab.\n.ab.cc\nabcabb",{'a':'a8764e','b':'80523a','c':'4c2a20'}); s.湿(73,93,12,c3('4a2a22'),.3,.7); s.堆(73,93,5,土,.9); s.石(80,5,3,砖); s.贴地(10,46); s.贴地(73,93); return s
def cai():                                                          # 菜铺：一天泼几遍水，墙脚总是湿的，发暗绿；掉的老菜帮子
    s=墙('sand_ji_s4/cai',0,83); 苔=c3('4b4328'); 叶={'a':'76703f','b':'575430','c':'38351f'}
    s.湿(13,30,17,c3('4a2d22'),.32,.4); s.湿(13,28,6,苔,.36,.3); s.堆(13,30,4,('6f4a35','573728','3a231b'),.2); s.印(17,0,"..aab.\n.abbbc\nabcbc.",叶)
    s.湿(99,115,14,c3('4a2d22'),.32,.6); s.湿(101,114,5,苔,.34,.5); s.印(103,0,".aab..\nabbcab\n.ccbbc",叶); s.湿(140,164,15,c3('41241d'),.32,.6); s.湿(142,164,6,苔,.4,.7); s.堆(140,164,4,('6f4a35','573728','3a231b'),.8); s.印(149,2,"..aa.\n.abbc\nabbc.",叶)
    s.贴地(13,30); s.贴地(99,115); s.贴地(140,164); return s
def bie():                                                          # 老瘪的棚：铁皮从脚底往上锈，锈穿两处；外头的沙子吹到墙根；漏的机油一摊
    s=墙('sand_ji_x3/bie',0,97); 锈=c3('7c3a22'); 沙=('b07c56','966244','6b4030')
    s.湿(14,31,9,锈,.36,.4); s.湿(37,97,12,锈,.32,.3); s.湿(46,78,6,c3('5c2618'),.4,.5); s.湿(121,143,10,锈,.36,.5)
    s.印(62,3,"..cc......\n.cbbbc.cc.\ncbbbbbbbbc\nbbbbbbbbbb\nbbbbbbbbb.",{'c':'6b3222','b':'46211d'}); s.堆(37,82,6,沙,.12); s.堆(76,95,3,沙,.8); s.堆(14,31,4,沙,.1); [s.探(x,1,c3('8d5f42')) for x in range(38,96) if not s.地[s.b[x]+1,x,3]]; s.湿(80,96,7,c3('24110f'),.45,.55); s.流(88,97,c3('24110f'),.5,16,1); s.堆(121,143,5,沙,.7)
    s.贴地(14,31); s.贴地(37,97); s.贴地(121,143); return s
def xie():                                                          # 歇脚屋：没人天天扫，风把沙子堆上墙；过路人坐着靠出来一片深的
    s=墙('sand_qu_s3/xie',0,101); 沙=('cd9e6c','b98a5e','8c5f40')
    s.湿(107,131,17,c3('74472f'),.26,.45,.2); s.湿(37,69,7,c3('74472f'),.28,.3); s.堆(32,66,6,沙,.1); s.堆(55,70,3,沙,.4); s.石(60,6,3,石灰); s.堆(94,139,10,沙,.84); s.石(108,9,5,石灰,.5); s.溅(38,66,9,c3('74472f'),6,.4); s.贴地(32,70); s.贴地(93,139); return s
# ---- 第 2 轮
亮土=('b58862','9c7050','6f4835'); 草={'a':'a9824d','b':'7f5c36','c':'5a3d27'}
def mian():                                                         # 面铺：下面的水往门外一泼，台子左头总是湿的；揉面的粉落在台脚；右边柴堆下掉的树皮
    s=墙('sand_huaishu/mian',0,111); s.湿(20,60,9,c3('4e2c20'),.34,.3); s.湿(20,42,5,c3('3f231b'),.3,.4); s.堆(20,44,4,亮土,.15); s.湿(112,150,6,c3('b79a80'),.26,.55); s.湿(124,146,3,c3('c2a88e'),.3,.5); s.堆(128,150,3,亮土,.7)
    s.湿(180,227,8,c3('4a2a1e'),.28,.6); s.堆(180,227,6,('8a5f42','6c4631','472b20'),.6); s.印(188,3,"..abb..\n.abbcc.\nabbccc.",{'a':'9a6b48','b':'71472f','c':'49291d'}); s.印(210,2,"aab...\n.abbbc\n..cccc",{'a':'9a6b48','b':'71472f','c':'49291d'}); s.印(200,1,".aaaabb.\ncccccccc",{'a':'8a5d3e','b':'71472f','c':'40241a'})
    s.贴地(20,150); s.贴地(178,227); return s
def gang():                                                         # 缸婆家：缸外头渗水，墙脚一圈水印，干了留下发白的碱；门边抹手的泥浆；碎缸片
    s=墙('sand_huaishu/gang',0,123); s.湿(96,159,15,c3('5a2a1f'),.3,.55); s.湿(104,152,8,c3('4a2119'),.32,.5)
    for a,b in ((99,112),(121,137),(146,156)): s.湿(a,b,4,c3('a5806a'),.34,.5,.5)
    for x,d in ((32,17),(37,14),(41,19)): [s.混(s.b[x+i]-d+j,x+i+j//3,c3('a06a4c'),(.55,.48,.4,.3,.2)[j//2]) for j in range(9) for i in range(2+(j<4))]
    s.堆(30,47,4,亮土,.2); s.堆(74,98,5,亮土,.3); s.堆(134,159,6,亮土,.8); s.印(80,1,"..aaa.\n.abbbb\nabbbcc",{'a':'b4623f','b':'8f4830','c':'5c2c20'}); s.印(143,3,".aab...\nabbbbb.\n.ccbbbc",{'a':'b4623f','b':'8f4830','c':'5c2c20'}); s.印(152,1,"aab\nbbc",{'a':'a5704f','b':'80503a','c':'5c2c20'})
    s.贴地(30,48); s.贴地(74,159); return s
def che():                                                          # 车马店：牲口蹄子带的烂泥溅得老高；车轴天天蹭柱子，蹭出一道油黑；草料拖了一地
    s=墙('sand_zhenxi/che',0,137); s.湿(105,134,11,泥,.36,.6); s.溅(106,133,24,c3('5e3829'),18,.55); s.湿(230,241,9,泥,.36,.4); s.溅(230,241,20,c3('5e3829'),7,.5); s.湿(257,263,8,泥,.34)
    for d in range(11,18): [s.混(s.b[x]-d,x,c3('4a2c21'),(.16,.3,.44,.5,.42,.28,.14)[d-11]*(1-.5*abs(x-58)/9)) for x in range(50+(d%3),67-(d%2)*2) if s.b[x]>=0]
    s.堆(48,69,5,亮土,.2); s.堆(108,134,6,('8c6040','6b4530','452a1f'),.7); s.堆(230,242,4,('8c6040','6b4530','452a1f'),.3); s.石(50,8,5,石灰,.4)
    s.印(109,1,"......aa..\n..aaaab...\naabbb.aaab\n.cbbbbbccc",草); s.印(122,3,"aa......\n.abaa...\n..bbbaab\n...ccbbb",草); s.印(231,1,"...aab\naaabb.\n.ccbbb",草)
    s.贴地(48,70); s.贴地(105,134); s.贴地(230,263); return s
def tang():                                                         # 糖铺：熬糖溢出来，顺着窗台往下淌，干成一道道焦糖色；灶灰倒在右边墙角
    s=墙('sand_ji_s2/tang',0,149); 焦=c3('6b3417')
    for x,l,w,k in ((74,13,2,.5),(78,6,1,.4),(92,9,1,.42),(110,5,1,.4),(114,16,2,.5),(119,8,1,.42)):
        s.流(x,106,焦,k,l,w)
    s.湿(60,96,7,c3('74401f'),.32,.45); s.湿(104,130,8,c3('74401f'),.38,.5); s.湿(136,169,10,c3('3a2421'),.3,.6); 灰=('8d7766','6f5a4d','483632')
    s.堆(132,169,6,灰,.75); s.印(140,2,".aab..\nabbbcc\nbbccc.",{'a':'5d4034','b':'3b2520','c':'241413'}); s.印(158,3,"..aa.\n.abbc\nabbcc",{'a':'5d4034','b':'3b2520','c':'241413'})
    s.湿(8,28,7,泥,.3,.4); s.堆(8,24,4,土,.2); s.堆(56,78,3,土,.3); s.石(58,6,3,石灰); s.贴地(8,25); s.贴地(56,169); return s
def guan():                                                         # 罐子铺：磕破的罐子扫到墙脚，裹罐子的干草散着；大罐子挪来挪去，墙上蹭出印
    s=墙('sand_ji_s3/guan',0,163); 片={'a':'b2623f','b':'8c472f','c':'58291e'}; 灰片={'a':'a58468','b':'7d5e4b','c':'4f362d'}
    s.湿(12,25,8,泥,.32,.4); s.堆(12,25,4,土,.2); s.湿(56,150,6,泥,.26,.6); s.堆(56,84,5,土,.35); s.堆(96,151,7,土,.75)
    s.印(62,2,"..aab..\n.abbbb.\nabbbccc",片); s.印(71,1,".aaa.\nabbbc\n.ccc.",灰片); s.印(104,1,"aab...\n.bbbb.\n..cccc",灰片); s.印(122,3,"...aaa.\n..abbbb\n.abbbcc\nabbccc.",片); s.印(134,4,"ab...\nbbba.\n.ccbb\n...cc",片); s.印(143,1,".aabb\nabbcc",灰片)
    s.印(110,2,"....aa..\naaaabbaa\n..cbbbb.",草); s.印(82,0,"...aa.\naabbba\n.cbb.c",草)
    for x0,d,w in ((58,13,9),(97,16,8)): [s.混(s.b[x]-d-i-(x-x0)//4,x,c3('5a3224'),(.18,.3,.24,.12)[i]) for x in range(x0,x0+w) for i in range(4)]
    s.贴地(12,25); s.贴地(56,151); return s
ALL=dict(mian=mian,gang=gang,che=che,tang=tang,guan=guan,cha=cha,yao=yao,xin=xin,bu=bu,zhan=zhan,liang2=liang2,gu=gu,cai=cai,bie=bie,xie=xie)
if __name__=='__main__':
    for n,f in ALL.items():
        if not sys.argv[1:] or n in sys.argv[1:]: f().存()
