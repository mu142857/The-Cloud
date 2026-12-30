"""暗渠的接头（12-30 连接处）：每次从 云/docs/连接处/旧图/集市暗渠凉沟/ 的原样改起，跑几遍都一样。只动接头那几格，颜色都从旁边取。
坐标写的都是图里的；游戏里的 = 图里的 + 这块的左上角（x1 640、x2 1840、x3 3040、s4 4240，纵 -1400；s1～s4 地上 -1960）。
  python3 -B 暗渠.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path; import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent)); from 集市散件 import 图,开,存,色
区=图/'newlook/areas'; 渠=图/'jing/新/渠'
树色=[色(c) for c in ('240503','33110b','421e18','512c24','613b31','714a3f')]; 亮=色('f7c795')
是=lambda a,c: (a==np.array(c,np.uint8)).all(-1)
def 空(a,y,x): return a[y,x,3]==0 or tuple(a[y,x])==亮
def 边(y,点): return int(round(np.interp(y,[p[0] for p in 点],[p[1] for p in 点])))
def 枯树():
    """井口那棵枯树：右边的大枝和主干断开了，主干右边横着裂了一道，左边有个直角肩，细枝一格亮一格暗像点线"""
    f=区/'sand_qu_s4/cliff.png'; a=开(f)
    左=((306,957),(312,957),(327,956)); 右=((285,981),(294,978),(300,976),(306,974),(312,972),(318,970),(327,968))
    for y in range(306,328):                                                     # 大枝往下接进主干，一路收过去
        l,r=边(y,左),边(y,右)
        for x in range(l,r+1):
            t=(x-l)/(r-l); a[y,x]=树色[3 if t<.28 else 2 if t<.6 else 1 if t<.88 else 0]
        for x in range(953,l):
            if 空(a,y,x): a[y,x]=树色[1]
    for y in range(286,307):                                                     # 大枝右边的豁口
        r=边(y,右)
        for x in range(r-9,r+1):
            if 空(a,y,x): a[y,x]=树色[0 if x>r-2 else 1]
    肩=((336,956),(341,955),(345,954),(348,953),(350,952),(352,951))
    for y in range(336,353):                                                     # 主干左边的直角肩改成慢慢放宽
        l=边(y,肩)
        for x in range(l,960):
            if 空(a,y,x) or x==956: a[y,x]=树色[3]
        a[y,l]=亮
    for y in range(355,362):
        for x in range(962,973):
            if 空(a,y,x): a[y,x]=树色[0 if x>970 else 1]
    for y in range(371,377):                                                     # 左边的板根接到主干上
        for x in range(944,950):
            if not any(tuple(a[y,x])==c for c in 树色): a[y,x]=树色[1]
    木=np.zeros(a.shape[:2],bool)
    for c in 树色: 木|=是(a,c)
    木[:,:840]=木[388:]=False; 木[:,1060:]=False; 亮边=是(a,亮)
    移=lambda m,i,j: np.roll(np.roll(m,i,0),j,1)
    八=[(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j]
    树=木|(亮边&np.any([移(木,i,j) for i,j in 八],0))
    洞=(a[...,3]==0)&(sum(移(树,i,j).astype(int) for i,j in 八)>=6); a[洞]=树色[1]; 树|=洞
    芯=np.all([移(树,i,j) for i in (0,1,2) for j in (0,1,2)],0); 粗=np.any([移(芯,-i,-j) for i in (0,1,2) for j in (0,1,2)],0)
    a[树&亮边&~粗]=色('8d5a45')                                                  # 细枝：亮边收成暖棕，连成一条
    近=芯.copy()
    for _ in range(3): 近=np.any([移(近,i,j) for i,j in 八+[(0,0)]],0)
    枝=是(a,色('8d5a45'))
    for _ in range(12):                                                          # 整段都是亮边的枝梢也一起收
        枝|=是(a,亮)&~近&np.any([移(枝,i,j) for i,j in 八],0)
    a[枝]=色('8d5a45')
    存(f,a)
    f=区/'sand_qu_s4/main.png'; m=开(f); 长=[5,8,6,4,7,9,6,5,8,10,7,5,6,9,7,4,6,8,5,7,9,6,4,6,8,5]
    for i,x in enumerate(range(947,973)):                                        # 井圈的三块石头横在树干上，换成树干往井里扎下去
        for k in range(长[i]):
            y=385+k; c=a[384-k%6,x]
            m[y,x]=c if tuple(c) in 树色 else 树色[1]
    return f,m
def 石(m,f):
    """东口台阶底下补土时留下的几个方块和一道竖直的接缝"""
    底=lambda x: next(b for b,e in ((453,137),(463,151),(473,165),(478,180),(483,199),(489,216),(493,230),(497,247)) if x<e)
    旧=m.copy(); r=np.random.default_rng(5); 晃=0; 界=[]
    for y in range(440,560):
        if y%3==0: 晃=int(np.clip(晃+r.integers(-2,3),-4,4))
        界.append(int(np.interp(y,(488,504,512,522,545),(234,216,204,188,164)))+晃)
    for x in range(124,236):
        for y in range(底(x),545):
            if x<界[y-440]: q=123-(x-124)
            elif x<204 and y>=498+(203-x)//3: q=204+(203-x)                          # 再往上右边是台阶，不能照过来
            else: continue
            if 旧[y,q,3]: m[y,x]=旧[y,q]
    旧=m.copy(); w=8                                                             # 接缝在 622：右边的土层往左伸，长短不一；左下角是洞，离洞边三格就停
    for y in range(481,540):
        if y%2: w=int(np.clip(w+r.integers(-3,4),3,17))
        for k in range(1,w+1):
            if 旧[y,max(0,622-k-4):622-k+1,0].max()>0x60 or not 旧[y,622-k-3:622-k+1,3].all(): break
            m[y,622-k]=旧[y,621+k]
    存(f,m)
def 拱沿():
    """西头砖拱上的亮边一格一格断着：每一级都补满，连成一条"""
    f=区/'sand_qu_x1/cliff.png'; a=开(f); o=a.copy()
    for y in range(194,207):
        for x in range(36,63):
            if o[y,x,3] and not o[y-1,x,3]: a[y,x]=色('f7c795')
    存(f,a)
def 大缸斜撑():
    f=区/'sand_qu_s2/houses/gang/屋身.png'; a=开(f)
    for y in range(110,119):
        for x in range(452-y,457-y):
            if not a[y,x,3]: a[y,x]=色('45231d')
    存(f,a)
def 晾绳():
    """陶婆家门前三块布，绳子和墙一个颜色，看着是飘着的"""
    f=区/'sand_qu_x2/houses/tao/前墙.png'; a=开(f)
    for x in range(121,216):
        t=(x-121)/94; y=int(round(53+1.4*4*t*(1-t))); a[y,x]=色('341510')
    for x in (120,215): a[52:55,x:x+2]=色('7a5040'); a[54,x:x+2]=色('341510')
    存(f,a)
def 皮子():
    """挂在墙上的皮子没有东西吊着：加一根横木两只木钉"""
    f=区/'sand_qu_x2/lower.png'; a=开(f)
    a[362,117:142]=色('7a4a38'); a[363,117:142]=色('4a241b'); a[364,118:141]=色('2f0f0a')
    for x in (121,136): a[360:365,x:x+2]=色('6e4434'); a[364,x:x+2]=色('2f0f0a')
    存(f,a)
def 石柱():
    """撑水渠的石柱，一块和一块之间漏着后面的墙：缝里填上暗的灰泥"""
    for 块,左,柱 in (('x3',3040,((4097,4119),(4225,4246))),('x4',4240,((4352,4373),))):
        f=区/f'sand_qu_{块}/cliff.png'; a=开(f)
        for l,r in 柱:
            q=a[245:300 if 块=='x3' else 285,l-左:r-左]; v=q[...,:3].astype(int); q[(v[...,0]-v[...,2]>=0x40)&(q[...,3]>0)]=色('260b09')
        存(f,a)
def 土块():
    """x3 下面的土：一块方补丁、一道竖直的断边、水边一个直角"""
    底=开(渠/'渠底土_x3.png'); r=np.random.default_rng(9)
    for x in range(900,909): 底[50:68,x]=底[50:68,2*909-x]
    f=渠/'近岸_x3.png'; a=开(f)
    for y in range(52,73):
        for x in range(866,904):
            b=底[y-2,x+6]
            if a[y,x,3]: a[y,x]=b if b[3] else 底[y-2,2*908-x-6]
    存(f,a)
    f=区/'sand_qu_x3/main.png'; m=开(f); 崖=开(区/'sand_qu_x3/cliff.png'); 叶=[色(c) for c in ('25250a','1e1c06','191902','141201')]; w=6
    斜=dict(zip(range(320,332),(19,16,13,9,6,3,1,1,3,6,8,5)))                      # 底下那块亮一点的红土：左头收成顺着土层的尖
    for y in range(300,332):
        if y>=320: w=斜[y]
        elif y%2: w=int(np.clip(w+r.integers(-3,4),2,14))
        for k in range(w):
            if y<320 or tuple(崖[y,653+k]) not in 叶: m[y,653+k]=底[y-235,652-k] if y<320 else 底[min(y,328)-235,652]
    存(f,m)
    f=渠/'渠底土_x3.png'
    for y in range(127,143):
        for k in range(int((y-127)*.9+r.integers(0,2))):
            if not 底[y,1037+k,3]: 底[y,1037+k]=底[y,1036-k]
    存(f,底)
if __name__=='__main__':
    石(*枯树()[::-1]); 拱沿(); 大缸斜撑(); 晾绳(); 皮子(); 石柱(); 土块()
