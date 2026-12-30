"""凉沟里画死的接头（12-30 连接处）：每次从 云/docs/连接处/旧图/集市暗渠凉沟/ 的原样改起，跑几遍都一样。只动接头那几格。
坐标是各块自己的：沟口 sand_lg_kou 的左上角在沟里 (1000,0)，半腰 sand_lg_yao 在 (1000,1040)，沟底 sand_lg_di 在 (1000,2080)。
  python3 -B 凉沟.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path; import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent)); from 集市散件 import 图,开,存,色
块=图/'newlook/areas'; 口,腰,底=(块/f'sand_lg_{k}/main.png' for k in ('kou','yao','di')); 底崖=块/'sand_lg_di/cliff.png'
同=lambda a,*h: np.any([(a[...,:3]==色(c)[:3]).all(-1) for c in h],0)&(a[...,3]>0)
def 点(a,x,y,c): a[y,x]=c if len(c)==4 else 色(c)
def 空点(a,x,y,c):
    if not a[y,x,3]: 点(a,x,y,c)
def 吊绳(a):
    """细吊绳原来一格亮一格暗，远看是点线：改成一根连着的深绳，亮只留几段长的；错开一格的地方补成边挨边"""
    m=同(a,'4d4122','88794c'); h,w=m.shape
    m&=~(np.roll(m,1,1)&np.roll(m,-1,1))                                          # 横着连三格的不是绳
    长=np.zeros(m.shape,bool)
    for x,y in zip(*np.nonzero(m)[::-1]):
        if 长[y,x]: continue
        绳=[(x,y)]; cx,cy=x,y
        while cy+1<h:
            n=[q for q in (cx,cx-1,cx+1) if 0<=q<w and m[cy+1,q]]
            if not n: break
            cx,cy=n[0],cy+1; 绳.append((cx,cy))
        if len(绳)<24: continue
        for i,(px,py) in enumerate(绳):
            长[py,px]=True; 亮=(i+px*7)%61<9; c=色('88794c' if 亮 else '4d4122'); a[py,px]=c
            if i and 绳[i-1][0]!=px: 空点(a,绳[i-1][0],py,c)
def 补缝(a,x0,x1,y0,y1,c,n=4):
    """石头和石头中间漏出天的缝，填成暗的灰泥；只填四面都有石头的，外轮廓不动"""
    m=a[...,3]>0; 填=[]
    for y in range(y0,y1):
        for x in range(x0,x1):
            if m[y,x]: continue
            横=m[y,x-n:x].any() and m[y,x+1:x+n+1].any(); 竖=m[y-n:y,x].any() and m[y+1:y+n+1,x].any()
            if 横 or 竖: 填.append((x,y))
    for x,y in 填: 点(a,x,y,c)
def 接续(a,x1,y0,y1,步,斜,长):
    """木撑的头差一点没顶到崖上：照最后几格的样子顺着原来的斜度往里伸，只画空着的地方，伸到石头后面为止"""
    样=a[y0:y1,x1-abs(步)+1:x1+1].copy() if 步>0 else a[y0:y1,x1:x1-步].copy()
    for i in range(1,长+1):
        k=(i-1)%样.shape[1] if 步>0 else 样.shape[1]-1-(i-1)%样.shape[1]
        原x=(x1-abs(步)+1+k) if 步>0 else x1+k; x=x1+i if 步>0 else x1-i; d=round((x-原x)*斜)
        for y in range(y0,y1):
            if 样[y-y0,k,3]: 空点(a,x,y+d,tuple(样[y-y0,k]))
def 沟口():
    a=开(口); 吊绳(a)
    for x,向 in ((235,1),(1450,-1)):                                              # 过沟的细绳两头都停在半空：台沿上各立一根短木橛，绳子绕在上面
        for i,c in enumerate(('8d6539','634326','3d2919')):
            for y in range(541,551): 点(a,x-1+i,y,c)
        for i in range(3): 点(a,x-1+i,540,'ae844f')
        for y in (543,545):
            for i in range(-2,3): 点(a,x+i,y,'d2ae72' if y==543 else '7d6446')
    # 小树干分两截画的，上下在一行里横着切齐：把下截的颜色长长短短伸进上截，轮廓一格一格收
    r=np.random.default_rng(7); 原=a.copy()
    for x in range(187,208):
        if x%3==1 or x==187: n=int(r.integers(2,11))
        for k in range(n):
            y=859-k; s=原[861+k%5,x]
            if 原[y,x,3] and s[3] and x>189 and not 同(原[y:y+1,x:x+1],'c3c37c')[0,0]: a[y,x]=s
    for x,y in ((207,860),(207,861),(206,860)): a[y,x]=0
    for y in (856,857,858,859): 空点(a,205 if y>857 else 204,y,'453a13')
    return a
def 连(a,x0,y0,x1,y1,c):
    """两点之间一格挨一格地连一条细线，只画空着的地方；拐弯处补一格，不留只碰到角的"""
    n=max(abs(x1-x0),abs(y1-y0)); 前=None
    for i in range(n+1):
        x,y=round(x0+(x1-x0)*i/max(n,1)),round(y0+(y1-y0)*i/max(n,1)); 空点(a,x,y,c)
        if 前 and 前[0]!=x and 前[1]!=y: 空点(a,前[0],y,c)
        前=(x,y)
def 块们(a,x0,y0,x1,y1):
    from scipy import ndimage as N
    l,n=N.label(a[...,3]>0,np.ones((3,3))); return l,[k for k in range(1,n+1) if (l[y0:y1,x0:x1]==k).any()]
def 挂叶(a,对,远=16):
    """几片大叶子飘在半空，一上一下成对：上头那片的叶柄接到最近的藤上；下头那片从同一个杈口垂下来，绕开上头那片，不从它的边上长出来"""
    from scipy import ndimage as N
    def 头(l,p): k=l[p[1],p[0]]; ys,xs=np.nonzero(l==k); t=ys.min(); return k,int(xs[ys==t].min()),int(t)
    for 上,下,*直 in 对:
        l,_=N.label(a[...,3]>0,np.ones((3,3))); k,x,t=头(l,上); q,u,v=头(l,下); 色柄=tuple(a[t,x]) if int(a[t,x,:3].sum())<200 else '2a3316'
        yy,xx=np.nonzero((a[...,3]>0)&(l!=k)&(l!=q)); 近=(yy<=t-3)&(yy>=t-远)&(abs(xx-x)<=远)
        if not 近.any(): print('叶子',上,'上头没有藤'); continue
        d=(yy[近]-t)**2+(xx[近]-x)**2; i=int(d.argmin()); X,Y=int(xx[近][i]),int(yy[近][i]); 连(a,X,Y,x,t,色柄)
        if 直: 连(a,*直[0],u,v,色柄); continue                                    # 正上方就有叶簇的，直接垂下来
        右=int(np.nonzero(l==k)[1][np.nonzero(l==k)[0]<v].max())+2                   # 上头那片叶子的右沿再让两格
        w=max(u,右); 弯=[(X,Y),(X+(w-X)//2,Y+2),(w-1,Y+6),(w,Y+11),(w,v-4),(u,v)]
        for (x0,y0),(x1,y1) in zip(弯,弯[1:]): 连(a,x0,y0,x1,y1,色柄)
def 补根(a,x0,y0,x1,y1):
    """细根画成了一点一点的：挨着的两点之间补上"""
    from scipy import ndimage as N
    for _ in range(14):
        l,n=N.label(a[y0:y1,x0:x1,3]>0); 小=[k for k in range(1,n+1) if (l==k).sum()<=6]
        做=False
        for k in 小:
            ys,xs=np.nonzero(l==k); oy,ox=np.nonzero((l>0)&(l!=k)); d=(oy[:,None]-ys)**2+(ox[:,None]-xs)**2; i,j=np.unravel_index(d.argmin(),d.shape)
            if d[i,j]<=18 and oy[i]<=ys[j]: 连(a,x0+int(ox[i]),y0+int(oy[i]),x0+int(xs[j]),y0+int(ys[j]),tuple(a[y0+ys[j],x0+xs[j]])); 做=True; break
        if not 做: break
def 踏板(a):
    """左边木楼梯最上面几级踏板悬在斜梁左边：板往右接长，搭到斜梁上"""
    原=a.copy()
    for y in range(727,772):
        行=np.nonzero(原[y,262:345,3])[0]+262
        for u,v in zip(行[:-1],行[1:]):
            if 2<=v-u<=15 and 同(原[y:y+1,v:v+3],'150e03','271e09','2b210c').any() or 2<=v-u<=15 and int(原[y,v,:3].sum())<130:
                for x in range(u+1,v): a[y,x]=原[y,u-1]
def 半腰():
    a=开(腰); 吊绳(a); 补缝(a,296,372,196,224,'1c1607')
    for i,x in enumerate(range(130,172)):                                         # 左边木撑的下头悬在崖底下面：崖底往下鼓一块，把它含住
        列=np.nonzero(a[80:112,x,3]&(同(a[80:112,x:x+1],'817443','271e09','150e03')[:,0]==0))[0]
        if not len(列): continue
        b=80+列[-1]; d=round(14*max(0,np.cos((x-157)/(28 if x<157 else 15)*np.pi/2)))+(x//3%3==0)*(4<abs(x-157)<20)
        if d>2 and 同(a[b:b+1,x:x+1],'907545','5b3a23')[0,0]: a[b,x]=a[b-3,x]           # 原来崖底的亮边现在在石头里面了
        for k in range(1,d+1):
            c=a[max(b-k-3,82),x]; 暗=.62 if k>d-2 else .8; 空点(a,x,b+k,(*[int(v*暗) for v in c[:3]],255))
    踏板(a); 补根(a,226,308,248,334); 补根(a,1198,700,1218,728)
    for x0,y0,x1,y1 in ((235,308,248,336),(1199,705,1216,730)):                    # 细根上亮的几格和天一个颜色，看着还是断的：压暗
        for y in range(y0,y1):
            for x in range(x0,x1):
                if a[y,x,3] and int(a[y,x,:3].sum())>330 and not a[y,x-5:x,3].all(): a[y,x]=色('4a3a18')      # 左边是整根树干的那格是树干的亮边，不动
    挂叶(a,(((424,282),(434,296)),((996,610),(1008,625)),((114,728),(126,740),(125,709))))
    接续(a,1336,176,196,10,.29,9)
    return a
def 起伏(r,n,高):
    """一条高高低低的边：一格一格地走，不出方块"""
    v=np.cumsum(r.choice([-1,0,0,1],n)).astype(float); t=np.arange(n); v-=np.convolve(np.pad(v,20,'edge'),np.ones(41)/41,'valid')
    return np.clip(np.round(v+高*np.sin(t/6.3+1)*.5+高*np.sin(t/2.9)*.35),-高,高).astype(int)
def 接树():
    """最前面那棵大树是上下两张图拼的（沟口 y=1040 那一行），树皮和青苔在一行里横着换：两边顺着树纹、高高低低地互相伸进去"""
    f,g=(图/f'newlook/lianggou/{n}_10_前景远.png' for n in ('沟口','半腰')); 上,下=开(f),开(g); 甲,乙=上.copy(),下.copy(); H=len(上); 差=1970
    b=起伏(np.random.default_rng(11),上.shape[1],11)
    边=lambda q: q[0]>130 and q[1]>120                                            # 受光的那道亮边不搬
    for x in range(上.shape[1]):
        斜=.62 if x>62 else .35
        for k in range(abs(b[x])):
            q=round(2*斜*(k+.5))
            if b[x]>0:
                y=H-1-k; s=乙[k,min(max(x+差-q,0),下.shape[1]-1)]
                if 甲[y,x,3] and s[3] and not 边(s) and not 边(甲[y,x]): 上[y,x]=s
            elif x+差<下.shape[1]:
                s=甲[H-1-k,min(x+q,上.shape[1]-1)]; t=乙[k,x+差]
                if t[3] and s[3] and not 边(s) and not 边(t): 下[k,x+差]=s
    存(f,上); 存(g,下)
def 黑道藤():
    """黑道口三把老藤的顶在一行里切平：每根长短错开，越往上越暗，没进洞顶里"""
    f=图/'newlook/lianggou/黑道_10_前景远.png'; a=开(f); 高=起伏(np.random.default_rng(2),a.shape[1],5)+5
    for x in range(a.shape[1]):
        for y in range(26):
            if not a[y,x,3]: continue
            if y<高[x]: a[y,x]=0
            else: a[y,x,:3]=np.round(a[y,x,:3]*(.45+.55*(y//4*4)/26))
    存(f,a)
def 沟底():
    a=开(底); a[44:66,1759]=0                                                     # 图右边沿上剩的四颗叶子渣
    板=('442419','442419','2b130e')
    for x in range(1406,1379,-1):                                                 # 起吊台下面那根长撑，下头在一行里切平、离崖还差几格：接着画到崖里
        t=283+(1393-x)//2
        for k in range(8): 空点(a,x,t+k,'cc9965' if k==0 else ('2b130e' if k>5 or (x//9)%3==0 else '442419'))
    存(底,a)
    b=开(底崖); m=同(b[216:242,126:140],'22371a'); b[216:242,126:140][m]=色('071408')   # 井边那道直角亮线
    原=b.copy(); e=起伏(np.random.default_rng(5),200,8)                            # 石台底下那条横着切齐的线：做成高高低低的水渍边
    for x in range(915,1110):
        n=e[x-915]
        for k in range(max(n,0)): b[504-k,x]=原[507+k,x]
        for k in range(max(-n,0)): b[505+k,x]=原[502-k,x]
        if n>=0: b[505,x]=原[507,x]
        for y in (503,504,505,506):                                               # 切线上剩的几点亮渣
            if int(b[y,x,:3].sum())>int(原[510,x,:3].sum())+40: b[y,x]=原[510,x]
    存(底崖,b)
def 屋里():
    f=块/'sand_lg_yao/houses/jie/室内.png'; a=开(f)                                # 姐妹家两根晾绳：头上原来什么都没有，钉上钉子、靠墙的一头顶到墙
    for x in (22,23): 点(a,x,37,'371e08')
    for x in (164,165): 点(a,x,40,'250f02')
    for x,y,亮,暗 in ((97,37,'9a8a66','2a1505'),(114,40,'5b3a1f','1a0a01')):
        for k in (-1,0,1): 点(a,x,y+k,暗); 点(a,x+1,y+k,暗)
        点(a,x,y-2,亮); 点(a,x+1,y-2,亮)
    存(f,a)
    f=块/'sand_lg_yao/houses/lao/室内.png'; a=开(f)                                # 姥姥家搁板底下加两只撑脚
    for x,向 in ((129,1),(159,-1)):
        for k,n in enumerate((4,3,2,1)):
            for i in range(n): 点(a,x+向*i,50+k,'4a2b12' if i==0 else '3e230c')
    存(f,a)
    f=块/'sand_lg_kou/houses/cong/室内.png'; a=开(f); 原=a.copy(); r=np.random.default_rng(4); 界=[]   # 种葱那家：抹灰的墙和石头墙一条直线切开，抹灰边掉得参差不齐
    石=lambda p: int(p[0])<66 and int(p[1])<29
    for y in range(20,88):
        c=[x for x in range(98,118) if all(石(原[y,x+i]) for i in range(4))]; 界.append((y,c[0] if c else None))
    n,留=0,0; 全=[x for _,x in 界 if x is not None]; 界=[(y,int(np.median([q for _,q in 界[max(i-5,0):i+6] if q is not None] or 全))) for i,(y,x) in enumerate(界)]
    for y,x in 界:
        if y<32 or y>79: continue
        if 留<=0: n=int(r.integers(-5,6)); 留=int(r.integers(4,9))
        留-=1; 沿=x+n+(留==0)*(1 if n<0 else -1)
        for q in range(x-6,x+10):
            是石=石(原[y,q])
            if q<沿 and 是石: a[y,q]=原[y,x-7]
            elif q>=沿 and not 是石: a[y,q]=原[y,x+10] if 石(原[y,x+10]) else 色('1f0a05')
    存(f,a)
if __name__=='__main__': 存(口,沟口()); 存(腰,半腰()); 接树(); 黑道藤(); 沟底(); 屋里()
