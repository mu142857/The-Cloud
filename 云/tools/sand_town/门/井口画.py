"""集市五处井口、窖口，加上老窑的井身：水井（石头砌的）、小井（一摞没底的旧罐子）、菜窖口（木板撑的，盖子朝后掀着）、活板二（对开的两扇）、活板三（编的盖子）。
井壁从两边转到后头：口子下面斜斜一小截照着太阳，往下一层层暗，到底接近土的颜色。梯子在 lower 那层，原样从 门/原墙/井_*_lower.png 取，跟着往下暗一点。
出到 云/art/sand_town/门/井口/：名字.png 贴 main（老窑贴 cliff），名字_前.png 贴 lower，位置.json。python3 -B 井口画.py"""
import sys,json; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent)); from 门画 import *
R=Path(__file__).resolve().parents[4]; O=R/'云/art/sand_town/门/井口'
石=hexs('351a15','4a2821','633d30','7d5140','9a6a50','ba8a68','e0b88c'); 陶=hexs('3a1812','5a281c','7c3a28','99503a','b46a4c','cf8a66','eab88e'); 板=hexs('2a1512','42241c','5a3527','74492f','8f6040','ad7d54','d9ab78')
C=30                                                   # 图里正中那一列；地面在第 上 行
def 新(上,深): return np.zeros((上+深,61,4),np.uint8)
def p(a,x,y,色,t):
    if 0<=y<a.shape[0] and 0<=x<a.shape[1]: a[y,x]=(*色[int(np.clip(round(t),0,len(色)-1))],255)
原=lambda n,l: np.array(Image.open(R/f'云/art/sand_town/门/原墙/井_{n}_{l}.png').convert('RGBA'))
def 照(d,j,亮=4.7,底=.5,斜=.8,口=9):
    """井壁上 (d,j) 该多亮：太阳斜着照进来一小截，断口是斜的；再往下慢慢暗，两边转过去的地方更暗"""
    断=口+(d+9)*斜+(j%5==0)
    t=亮-(.5 if j>断-3 else 0) if j<断 else 底+(2.7-底)*max(0,1-(j-断)/62)**1.35
    return t-(.8 if abs(d)>=7 else 0)
def 收暗(a,上,边=8):
    """两边切开的那圈壁：和后壁一样越往下越暗，只是亮一点"""
    for y in range(上+16,a.shape[0]):
        k=1-.50*min(1,(y-上-16)/62); a[y,:,:3]=(a[y,:,:3]*k*np.array([1,.96,.93])).astype(np.uint8)
def 后壁(a,上,深,色,层,缝,r,**k):
    """层 = [(从哪, 多高)]，和两边的石头、罐子、横木一样高低；缝 = 一层里竖缝在哪几列"""
    for n,(y0,h) in enumerate(层):
        竖=缝(n); 偏=r.uniform(-.3,.3,len(竖)+1)
        for j in range(max(0,y0),min(深,y0+h)):
            i=j-y0
            for d in range(-9,10):
                if a[上+j,C+d,3] and abs(d)>7: continue
                t=照(d,j,**k)+偏[sum(d>q for q in 竖)]
                if i==0: t+=.7
                if i==h-1 or d in 竖 and 0<i: t-=1.1
                p(a,C+d,上+j,色,max(t,0))
土=hexs('2c1410','3c1c14','53291c','6d3a28')
def 根(a,上,d,j,长,弯,r):
    """从缝里钻出来的草根：一根主的带两根细的，越往下越细，尽头自己收住"""
    x=float(d)
    for i in range(长):
        x+=弯*np.sin(i*.45)*.5; c=土[3 if i<长*.4 else 2]; a[上+j+i,C+round(x)]=(*c,255)
        if i in(长//3,长//2): q=1 if i==长//3 else -1; [a.__setitem__((上+j+i+m,C+round(x)+q*(1+m//2)),(*土[2],255)) for m in range(1,长//3)]
def 湿(a,上,d,j,长,r):
    """渗水：缝里洇出来一道，颜色压深，边上长一点苔"""
    for i in range(长):
        w=1+(i>3)+(3<i<长*.6)-(i>长*.85)
        for m in range(w): q=a[上+j+i,C+d+m-w//2]; q[:3]=(q[:3]*[.72,.74,.70]).astype(np.uint8)
    for m,i in((-1,2),(0,1),(1,1),(1,2),(-1,3),(2,2),(0,2)): a[上+j+i,C+d+m]=(*((86,78,40) if i<2 else (62,56,32)),255)
def 碎罐(a,上,d,j,k):
    """卡在壁缝里的半只罐子：口朝上，缺了一大块"""
    形=['.oo..o.','oDDo.o.','oDDDDo.','obbbbo.','obbbo..','.obo...']; 色={'o':陶[4],'D':陶[0],'b':陶[3]}
    for y,l in enumerate(形):
        for x,c in enumerate(l):
            if c!='.': a[上+j+y,C+d+x]=(*(np.array(色[c])*k).astype(int),255)
    for x in range(-1,6): a[上+j+6,C+d+x,:3]=(a[上+j+6,C+d+x,:3]*.6).astype(np.uint8)
def 接光(a,n,上,深,长):
    """井身下头接着从井口漏下去的光：光从暗里慢慢亮出来，不是到底一下就亮"""
    m=原(n,'main').astype(float)
    for y in range(上+深,min(上+深+长,m.shape[0])):
        k=np.floor(max(0,min(1,(y-上-深)/长))*7)/7; 边=np.median(m[y,[2,4,6,54,56,58],:3],axis=0)*.94; q=m[y,:,:3]; 亮=(q.sum(1)>边.sum()+24)&(np.abs(np.arange(61)-C)<18)
        a[y][亮]=np.concatenate([(边+(q-边)*(.18+.82*k)),np.full((61,1),255)],1)[亮].astype(np.uint8)
def 水井():
    上,深=9,122; a=新(上,深+40); r=rnd(3); 层=[]
    for 边 in(-1,1):
        y=0; n=0
        while y<深:
            h=int(r.integers(6,11)); 里=int(r.integers(8,11)); 外=int(r.integers(14,18)); L=3+r.integers(-1,2)*.6+(.5 if 边<0 else -.2)
            for j in range(min(h,深-y)):
                for d in range(里,外+1):
                    角=(j in(0,h-1)) and d in(里,外)
                    if 角 and y>0: continue
                    t=L+(.9 if j==1 else 0)-(1 if j>=h-2 else 0)-(1.2 if d==外 else 0)+(.5 if d==里 and 边<0 else 0)
                    if j==0: t=.6
                    if (d*7+j*5+n*3)%23==0: t-=.8
                    p(a,C+边*d,上+y+j,石,t)
            if 边<0: 层.append((y,min(h,深-y)))
            y+=h; n+=1
        # 地上的井圈：两三块磨圆了的石头，挨着口子的那块最高
        x=8
        for w,h in (((5,8),(6,6),(5,3)) if 边<0 else ((6,7),(6,5))):
            for j in range(h):
                for d in range(w):
                    if j==h-1 and d in(0,w-1): continue
                    t=3.4+(2.4 if j==h-1 else .8 if j==h-2 else 0)-(1.6 if j==0 else 0)-(1.3 if d==w-1 else 0)
                    if d==w//2 and j==h-1 and 边<0: t-=1.2          # 绳子磨出来的槽
                    p(a,C+边*(x+d),上-1-j,石,t)
            x+=w
    收暗(a,上); 后壁(a,上,深,石,层,lambda n:[(-4,3),(0,),(-6,5),(-2,6)][n%4],r); 根(a,上,-3,层[4][0],15,.8,r); 根(a,上,4,层[9][0],11,-.7,r); 湿(a,上,4,层[6][0],26,r); 碎罐(a,上,-6,层[10][0]-6,.62); 接光(a,'水井',上,深,40); return a,上
def 小井():
    上,深=8,143; a=新(上,深+34); r=rnd(9); y=-6; n=0; 层=[]
    while y<深:
        h=int(r.integers(13,26)); 色差=r.integers(-1,2)*.5; 歪=int(r.integers(-1,2))
        for j in range(h):
            if y+j>=深: break
            k=j/(h-1); 鼓=np.sin(min(1,k*1.08)*np.pi)*1.7
            for 边 in(-1,1):
                外=round(12.6+鼓)+(歪 if 边>0 else 0); 里=max(8,外-4)
                for d in range(里,外+1):
                    t=2.3+色差+(.9 if .2<k<.45 else 0)-(1.2 if k>.8 else 0)-(1.3 if d==外 else 0)+(.6 if d==里 else 0)
                    if j<2: t=4.6 if j==0 else 2.2                  # 罐口一圈沿
                    if j==h-1: t=.4                                  # 套进下一只的那道缝
                    if 3<j<6 and n%2: t+=.9                          # 有的肩上抹过一道浅的
                    p(a,C+边*d,上+y+j,陶,t)
                if j<2 and y+j<0:                                    # 露出地面的那圈沿往外翻
                    for d in range(外,外+2): p(a,C+边*d,上+y+j,陶,5.6 if j==0 else 2.4)
        层.append((y+1,h-1)); y+=h-1; n+=1
    for d,j in ((12,0),(13,0),(12,1),(11,0)): a[2+j,C+d]=0          # 右边沿上磕掉一块
    收暗(a,上); 后壁(a,上,深,陶,层,lambda n:(),r,亮=4.4,底=.1)
    for y,h in 层:                                                   # 罐子里头拉坯留下的一圈圈，和右边一道磕裂的纹
        for q in range(y+4,y+h-2,4):
            for d in range(-6,7):
                if 0<=q<深 and (d*3+q)%11>2: a[上+q,C+d,:3]=(a[上+q,C+d,:3]*.88).astype(np.uint8)
    for i,d in enumerate((5,5,4,4,3,4,4,5,5,4)): a[上+层[2][0]+3+i,C+d]=(*陶[0],255)
    根(a,上,-2,层[1][0]+层[1][1],14,.7,r); 湿(a,上,2,层[3][0],24,r); 碎罐(a,上,-1,层[4][0]+3,.6); 接光(a,'小井',上,深,34); return a,上
def 菜窖口():
    上,深=24,76; a=新(上,深+34); r=rnd(5)
    for 边 in(-1,1):                                                 # 竖板三条，横着钉两道，板缝里漏土
        头=[0,int(r.integers(-1,1)),int(r.integers(0,2))]
        for i,(d0,d1) in enumerate(((8,10),(11,13),(14,15))):
            for y in range(头[i],深):
                for d in range(d0,d1+1):
                    t=2.3+[.6,0,-.4][i]+(.5 if 边<0 else 0)-(1.6 if d==d1 else 0)-(1 if (y*3+i*17)%29<2 else 0); p(a,C+边*d,上+y,板,t)
        for y0 in(9,31,54):
            for j in range(4):
                for d in range(8,16): p(a,C+边*d,上+y0+j,板,(3.9 if j==0 else 2.9 if j<3 else .4))
            p(a,C+边*12,上+y0+1,铜,1)
    收暗(a,上); 层=[(0,9),(9,4),(13,18),(31,4),(35,19),(54,4),(58,18)]; 后壁(a,上,深,板,层,lambda n:() if n in(1,3,5) else [(-4,2),(-5,0,5),(-2,4)][n//2%3],r,底=.7)
    根(a,上,3,13,13,-.7,r); 根(a,上,-5,35,10,.7,r)
    for i,(d,c) in enumerate(((0,4),(-1,5),(1,5),(0,6),(-1,5),(1,4),(0,5),(0,3))): p(a,C-3+d,上+36+i*2,石,c-1.6); p(a,C-3+d,上+37+i*2,石,c-3)      # 横木上挂着的一辫蒜
    接光(a,'菜窖口',上,深,34); 掀盖(a,上); return a,上
def 掀盖(a,上):
    """朝后掀起来的一块板，看见的是背面：五条板子长短不齐，钉着两根横档、一根斜撑，底下两只铰连着口沿；右边一根木棍撑着，铁环上垂一截拉绳"""
    高=[17,19,20,18,14]; 左=[-14,-8,-2,4,10]
    歪=lambda x: round((14-x)*.09)                                   # 板子左高右低
    for i,(h,x0) in enumerate(zip(高,左)):
        for x in range(x0,x0+5+(i==2)+(i in(0,1,3))):
            for y in range(0,h+歪(x)+1):
                t=2.5+[.2,-.4,.4,0,-.3][i]-(1.2 if x==x0+4+(i==2)+(i in(0,1,3)) else 0)-(1 if (y*5+i*13)%17==0 and x%3 else 0)-(.8 if y<4 else 0)
                if y==h+歪(x): t=5.6
                if y==h+歪(x) and i==4 and x>x0+2: continue           # 角上劈掉一块
                p(a,C+x,上-1-y,板,t)
    for x in range(-11,9):                                           # 斜撑，从左下横档到右上横档
        y=6+round((x+11)*.42)
        for q in(0,1): p(a,C+x,上-1-y-q,板,3.7 if q else 1.3)
    for y0,x1 in((4,14),(14,12)):                                     # 横档：比板子短，钉子露着
        for x in range(-13,x1):
            k=y0+歪(x)
            for q,t in((2,4.6),(1,3.4),(0,.8)): p(a,C+x,上-1-k-q,板,t)
        for x in(-12,-6,0,6,11): p(a,C+x,上-1-y0-歪(x)-1,铜,1)
    for x in(-9,8):                                                  # 铰：铁皮从口沿上来，压过底下那根横档，尖头钉在板上
        for y in range(0,11):
            for q in((0,1,2) if y<8 else (1,)): p(a,C+x+q-1,上-1-y,石,(1.8 if q==0 else .7 if q==1 else 0)+(.8 if y==7 else 0))
        for y in(2,6): p(a,C+x,上-1-y,石,3.4)
        for q in range(-2,3): p(a,C+x+q,上-1,石,2.6 if q<1 else .8); p(a,C+x+q,上,石,.3)
    for y in range(0,16):                                            # 撑棍：脚蹬在口沿外头的土里，头顶着上面那根横档
        x=21-round(y*.62); p(a,C+x,上-1-y,板,4.8 if y<15 else 5.6); p(a,C+x+1,上-1-y,板,1.6)
    for q in(-1,0,1,2,3): p(a,C+21+q,上-1,石,2 if q<2 else 1)
    for x,y in((-3,-11),(-2,-12),(-1,-12),(0,-11),(0,-10),(-1,-9),(-2,-9),(-3,-10)): p(a,C+x,上+y,石,.4 if y>-11 else 3.8)      # 铁环
    for x,y in((-1,-9),(-1,-8),(-2,-7),(-2,-6),(-2,-5),(-1,-4),(-1,-3)): a[上+y,C+x]=(0xb8,0x92,0x68,255)      # 拉绳，绳头散开
    a[上-2,C-2]=a[上-2,C]=(0x9a,0x72,0x50,255)
def 斜板(a,x0,y0,dx,长,厚,色,槽):
    """铰在 (x0,y0) 的一扇，往外斜着立起来，看见的是它的侧面：长条，上沿一线亮"""
    for i in range(长):
        x=x0+round(i*dx); y=y0-i
        for d in range(厚): p(a,x+(d if dx>0 else -d),y,色,(5.4 if (d==0)==(dx>0) and i>1 else 3 if d<厚-1 else 1.2)-(1.4 if i%槽==槽-1 else 0))
    for d in range(厚+1): p(a,x0+round(长*dx)+(d if dx>0 else -d),y0-长,色,6)
def 口框(a,上,色,半,厚,深,seed):
    r=rnd(seed)
    for 边 in(-1,1):
        w=[int(r.integers(0,2)) for _ in range(深)]
        for y in range(深):
            for d in range(8,半+w[y//3*3%深]): p(a,C+边*d,上+y,色,2.6-(1.5 if d>=半-1 else 0)+(1.6 if y==0 else 0)-(y/深)*1.3)
def 活板二():
    上,深=15,14; a=新(上,深); 口框(a,上,板,12,2,13,2); 斜板(a,C-10,上-1,-.34,12,5,板,5); 斜板(a,C+10,上-1,.5,9,5,板,4)
    for x,y in((C-12,上-1),(C-11,上-1),(C+11,上-1),(C+12,上-1)): p(a,x,y,石,1)             # 皮铰链
    return a,上
def 活板三():
    上,深=19,14; a=新(上,深); 口框(a,上,石,13,2,12,6); cx,cy,rr=C+22,上-9,9
    for x in range(12,33):                                            # 编的圆盖平放着，看见的是编了几圈的厚边
        底=0; 厚=5-(x in(12,32))-(x in(12,13,31,32))
        for q in range(厚):
            编=(x+(q//2)*2)//2%2; t=(5.6 if q==厚-1 else 3.6-q%2*.9+(.8 if 编 else -.6)) if q else .8
            if q in(2,): t-=.9
            p(a,C+x,上-1-底-q,板,t)
    for x,q in((21,1),(21,2),(22,3),(23,3),(24,3),(25,2),(25,1)): p(a,C+x,上-1-4-q,石,4.4 if q==3 else 2)      # 提手的绳圈
    return a,上
def 老窑():
    """老窑的井身：窑砖砌的，梯子画死在崖那层里，照原样留着。口子在屋里，照不着太阳，只比土亮一点"""
    m=原('老窑','cliff'); a=np.zeros_like(m); r=rnd(12); 窑=hexs('250b08','35120e','471c16','5a2a20','6d3a2b','80493a'); 梯={(0x39,0x14,0x0e),(0x4f,0x27,0x1f),(0x65,0x3a,0x30),(0x25,0x04,0x02)}; y0=5
    横=[j for j in range(m.shape[0]) if sum(tuple(map(int,m[j,x,:3])) in 梯 for x in range(27,35))>=7]
    n=0
    while y0<192:
        h=int(r.integers(5,8)); 竖=[(25,32),(28,37),(23,30,35)][n%3]; 偏=r.uniform(-.5,.5,4)
        for y in range(y0,min(192,y0+h)):
            for x in range(20,41):
                if not m[y,x,3]: continue
                d=x-C; t=3.6-1.9*min(1,max(0,(y-14)/90))+(1.7*max(0,min(1,(y-84)/40)) if y<124 else 1.0)+偏[sum(x>q for q in 竖)]-(.9 if abs(d)>=9 else 0)-(1 if y==y0+h-1 or x in 竖 else 0)+(.5 if y==y0 else 0)
                p(a,x,y,窑,max(t,0))
        y0+=h; n+=1
    for d,j,l in((-4,40,14),(5,74,12),(-6,118,10)): 根(a,0,d,j,l,.7,r)
    for y in range(192):
        for x in range(20,41):
            if m[y,x,3] and (x in(24,25,35,36) or y in 横 and 24<x<36) and a[y,x,3]: a[y,x]=(*((0x4f,0x27,0x1f) if x in(24,35) and y%9<5 else (0x2b,0x0c,0x09)),255)
    return a,0
def 淡口(a,上,n):
    """原来口子里那块方方正正的暗，改成越往下越淡，接上后头的颜色"""
    m=np.array(Image.open(R/f'云/art/sand_town/门/原墙/口_{n}.png').convert('RGB')).astype(int); D=np.array([0x38,0x1a,0x17]); 行=[j for j in range(20) if (m[j,5:16]==D).all(-1).any()]; 底=行[-1]; 下=np.median(m[底+2,6:15],axis=0)
    for j in 行:
        k=max(0,min(1,(j-2)/(底-1)))**1.3; c=np.round((D*(1-k)+下*k)/6)*6
        for d in range(-7,8):
            if (m[j,10+d]==D).all(): a[上+j,C+d]=(*c.astype(int),255)
前色=np.array([0x38,0x1a,0x17])
def 前(n,a,上):
    """lower 那层：梯子原样，往下暗到七成半；口子旁边原来的暗块换成新画的"""
    l=原(n,'lower'); out=l.copy()
    for y in range(l.shape[0]):
        k=1-.27*min(1,max(0,(y-上-14)/50)); k+=(1-k)*min(1,max(0,(y-(a.shape[0]-44))/34)) if n in('水井','小井','菜窖口') else 0
        for x in range(61):
            if not l[y,x,3]: continue
            if (l[y,x,:3]==前色).all() or abs(x-C)>8 and a[y,x,3]:
                if a[y,x,3]: out[y,x]=a[y,x]
            elif y>上+3 and n in('水井','小井','菜窖口'): out[y,x,:3]=(l[y,x,:3]*k).astype(np.uint8)
    return out
贴={'老窑':(老窑,'sand_yaopo',590,570),'水井':(水井,'sand_ji_x2',820,550),'小井':(小井,'sand_ji_x3',245,530),'菜窖口':(菜窖口,'sand_ji_s5',650,700),'活板二':(活板二,'sand_ji_s2',370,596),'活板三':(活板三,'sand_ji_s3',725,573)}
def 收车辕(im):
    """镇外那辆板车：车辕原来斜着戳在菜窖口上，改成放下来搁在车头底下。别处一个像素不动"""
    a=np.array(im.convert('RGBA')); a[6:,72:]=0; a[:,73:]=0
    for y in range(6,36):
        x=70-round((y-6)*.13); a[y,x]=(0x3c,0x1d,0x18,255); a[y,x+1]=(*((0x6b,0x40,0x33) if y<14 else (0x52,0x2c,0x26)),255)
        if y in(17,18): a[y,x-1:x+3]=(0x6b,0x40,0x33,255)              # 箍着的一圈皮
    for x in range(65,70): a[35,x]=(0x3c,0x1d,0x18,255)
    return Image.fromarray(a)
if __name__=='__main__':
    O.mkdir(parents=True,exist_ok=True); J={}
    for n,(f,b,x,y) in 贴.items():
        a,上=f()
        if n in('活板二','活板三'): a[上:,C-7:C+8]=0; 淡口(a,上,n)
        if n in('水井','小井','菜窖口'): Image.fromarray(a).save(O/f'{n}_后壁.png')       # 没有梯子的，梯子要单独动的时候贴 main 用这张
        if n!='老窑':
            l=前(n,a,上); Image.fromarray(l).save(O/f'{n}_前.png'); 梯=(l[...,3]>0)&(np.abs(np.arange(61)-C)<9)&(np.arange(len(l))[:,None]>=上) if n in('水井','小井','菜窖口') else np.zeros(l.shape[:2],bool); a[梯[:len(a)]]=l[:len(a)][梯[:len(a)]]
        Image.fromarray(a).save(O/f'{n}.png'); J[n]={'图':b+('/cliff.png' if n=='老窑' else '/main.png'),'at':[x-C,y-上]}
    收车辕(Image.open(R/'云/art/sand_town/门/原墙/板车.png')).save(O/'板车.png')
    (O/'位置.json').write_text(json.dumps(J,ensure_ascii=False,indent=1)+'\n')
