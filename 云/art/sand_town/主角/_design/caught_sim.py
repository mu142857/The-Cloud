"""被抓时的大衣，一共 15 格：0～7 吸在飞碟的光里（下摆往上翻，近处的手按着帽子）、8～14 被警察提着后领（远处的手按着帽子，近处的先乱抓后垂着）。
cells() 给 云/planets/tools/hero_make.py 用，放在 hero.png 第 5 行；squeeze() 是挤门洞的三格，第 6 行。原图的帽子、脸、上半身照搬，下摆和胳膊是新画的。直接跑会出 a.png 看样子：python3 -B caught_sim.py 出图路径"""
import sys
import numpy as np, math
import hero_sim as S, climb_sim as M
G=[(20,28,42),(28,44,54),(36,58,62),(48,80,74),(70,104,86),(94,132,104)]
IV=M.IVORY; rnd=M.rnd
def blank(): return np.zeros((72,80,4),np.uint8)
def lerp(a,b,k): return a+(b-a)*k
def skirt(o,up,ph,top=43,half=7.,cx=40.,L=11.):
    """腰带底下的前片。up = 翻起来几成：越靠边翻得越高，正中只鼓起来"""
    S_=np.linspace(-1,1,260); T=np.linspace(0,1,60); depth=np.full((72,80),-1e9)
    for s in S_:
        a=abs(s); sg=1 if s>=0 else -1; w=math.sin(s*6.+ph)
        end=math.radians(lerp(16*a,60+92*a,up*min(1,a*1.5))+w*9*up)
        x,y=cx+s*half,float(top); lng=L*(1+.55*up*a)
        for t in T:
            ang=end*min(1,.25+t*1.05)*min(1,.4+t); x+=sg*math.sin(ang)*lng/60*(.35+.65*a if a<.5 else 1); y+=math.cos(ang)*lng/60
            X,Y=int(math.floor(x)),int(math.floor(y))
            if not(0<=X<80 and 0<=Y<72): continue
            d=a+t*.01                                                 # 边上的盖着中间的
            if d<depth[Y,X]: continue
            depth[Y,X]=d
            f=math.sin(s*13.+.6); lit=2.9-1.5*(s*.5+.5)-.9*t*(1-up*a)+(.9 if f>.75 else -1.0 if f<-.72 else 0)
            if ang>math.radians(95): lit=1.0 if f<.4 else 1.8     # 翻过来露出来的里子，暗
            if t>.93: lit+=.7 if ang>math.radians(80) else -.6
            o[Y,X]=(*G[int(np.clip(rnd(lit),0,5))],255)
    return o
def elbow(ps):
    """胳膊弯在哪：(第几段, 弯了多少度, 往哪边弯)。整条都在慢慢弯的，算弯得最急的那一处"""
    v=[(b[0]-a[0],b[1]-a[1]) for a,b in zip(ps,ps[1:])]; w=[]
    for (ax,ay),(bx,by) in zip(v,v[1:]): w.append(math.atan2(ax*by-ay*bx,ax*bx+ay*by))
    s=sum(w); g=[max(q*(1 if s>0 else -1),0)**2 for q in w]; return (sum((k+1)*q for k,q in enumerate(g))/max(sum(g),1e-9),abs(math.degrees(s)),1 if s>0 else -1)
def tube(o,ps,r0,r1,cols):
    """一只袖子。不是一根粗细一样的管子：上臂鼓、往袖口收；肘外侧顶出一块骨头、受光，里侧布挤着，压一道暗褶、挨着一道亮棱（12-30 接头）"""
    ys,xs=np.mgrid[:72,:80]; best=np.full((72,80),99.); lv=np.zeros((72,80)); uu=np.zeros((72,80)); sd=np.zeros((72,80)); al=np.zeros((72,80)); n=len(ps)-1
    ek,turn,sg=elbow(ps); L=[0.]
    for a,b in zip(ps,ps[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    ei=min(int(ek),n-1); el=L[ei]+(L[ei+1]-L[ei])*(ek-ei); bend=min(max((turn-35)/50,0),1)*(1 if min(el,L[-1]-el)>4 else 0)      # 弯得不多的不加
    for k in range(n):
        a,b=np.array(ps[k]),np.array(ps[k+1]); d=b-a; q=np.hypot(*d); t=np.clip(((xs-a[0])*d[0]+(ys-a[1])*d[1])/max(d@d,1e-6),0,1); wx=xs-a[0]-d[0]*t; wy=ys-a[1]-d[1]*t; m=np.hypot(wx,wy); u=(k+t)/n; s=L[k]+q*t-el; side=np.sign(d[0]*wy-d[1]*wx)*sg      # side：1 弯里，-1 弯外
        r=r0+(r1-r0)*u+.35*np.exp(-((s+max(el,6)*.5)/4)**2)*(r0>2.4)+bend*np.where(side<0,.55,0)*np.exp(-(s/2.2)**2)-.25*bend*np.exp(-((s-5)/2.5)**2)
        m=m-r; z=m<best; best[z]=m[z]; uu[z]=u[z]; al[z]=s[z]; sd[z]=(side*np.hypot(wx,wy)/r)[z]; lv[z]=((wx*-.55+wy*-.8)/r*1.7+1.9)[z]
    m=best<=0; lv=np.clip(np.floor(lv),0,3).astype(int)
    if bend>.25:
        c=al-(sd-.3)*1.6; f=(sd>-.15)&(np.abs(c)<.62); g=(sd>.1)&(np.abs(c-1.3)<.62); lv=np.where(g,np.minimum(lv+1,3),lv); lv=np.where(f,np.maximum(lv-1,0),lv)
        if bend>.7: f=(sd>.35)&(np.abs(al+2.6+(sd-.3)*1.2)<.55); lv=np.where(f,np.maximum(lv-1,0),lv)
        h=(sd<-.35)&(np.abs(al)<1.5); lv=np.where(h,np.minimum(lv+1,3),lv)
    for y,x in np.argwhere(m): o[y,x]=(*cols[lv[y,x]],255)
    c=m&(uu>=.9)
    for y,x in np.argwhere(c): o[y,x]=(*M.CUFF[0 if lv[y,x]>1 else 1],255)
def bez(a,b,c,d,n=12): return [tuple((1-t)**3*np.array(a)+3*t*(1-t)**2*np.array(b)+3*t*t*(1-t)*np.array(c)+t**3*np.array(d)) for t in np.linspace(0,1,n+1)]
def glove(o,g,x,y,dim=0,flip=False,turn=False):
    K="LMDK"; rows=[r[::-1] for r in g] if flip else g
    if turn: rows=rows[::-1]
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            if ch!=".": o[y+j,x+i]=(*IV[K[min(3,K.index(ch)+dim)]],255)
PRESS=["..LLLL.",".LLLLLM","LLMLMLM","MMDMDDD"]      # 按在帽子上的手，手指朝前
def back(o,up,ph):
    """后片：从腰上往两边、往上兜起来，露出来的是里子（暗），翻过来的那道边受光"""
    ys,xs=np.mgrid[:72,:80]; dx=xs+.5-40; dy=46.5-(ys+.5); R=np.hypot(dx,dy); A=np.degrees(np.arctan2(dx,dy))      # A：0 正上，-90 正左，90 正右
    for sg,a0,wide,long in ((-1,103,50,25.5),(1,101,42,22.5)):
        a=A*sg; low=lerp(150,a0,up)+4*math.sin(ph+sg); hi=low-wide*up; v=(low-a)/max(low-hi,1)
        r=(long*(.72+.28*up)+1.7*np.sin(v*7.5-ph*1.0+sg)+1.1*np.sin(v*3.+ph))*(1-.16*np.abs(v-.45)**1.3)
        m=(v>=0)&(v<=1)&(R<=r)&(R>4); f=np.sin(v*11.+sg*.8+.25*math.sin(ph)); lit=1.5+.5*(sg<0)+np.where(f>.7,.9,np.where(f<-.6,-1.1,0))-.7*(R<11)
        rim=m&(R>r-1.5); lit=np.where(rim,3.4 if sg<0 else 2.6,lit); lit=np.where(m&~rim&(R>r-2.6),np.minimum(lit,.6),lit)
        for y,x in np.argwhere(m): o[y,x]=(*G[int(np.clip(rnd(lit[y,x]),0,5))],255)
    return o
SH_L,SH_R=(34.,38.),(46.5,38.5)
def lifted(up,ph,k):
    """被吸着。k = 手按到帽子上几成"""
    o=blank()
    if up>.5: back(o,up,ph)
    # 远处那只手：往外甩，跟着风上下摆
    e=(58+math.sin(ph)*1.5,36-9*up+math.cos(ph)*1.6); q=blank(); tube(q,bez(SH_R,(51,43),(56,41-3*up),e),2.7,2.3,M.FAR_); m=q[...,3]>0; o[m]=q[m]; glove(o,M.OPEN,rnd(e[0])-1,rnd(e[1])-5,1)
    f=skirt(blank(),up*.9,ph,L=11-3.6*up); m=f[...,3]>0; o[m]=f[m]
    t=M.TORSO.copy(); t[44:]=0; m=t[...,3]>127; o[m]=t[m]; h=M.HEADS[0]; m=h[...,3]>127; o[m]=h[m]; hat=np.zeros((72,80),bool); hat[:19]=S.HATS[0]
    m=np.zeros((72,80),bool); c=S.SHEET[:,:80]; m=(c[...,3]>127)&(c[...,1]>c[...,0]); m[:26]=m[33:]=False; o[m]=c[m]
    if up>.5: o[26:28,39:42]=(74,34,52,255); o[25,40:42]=(107,47,60,255)       # 嘴张着
    # 近处那只手：从后脑勺旁边绕上去按住帽顶
    top=(27.5,9.); hd=(lerp(31.,top[0],k),lerp(50.,top[1],k)); el=(lerp(31,20.5,k),lerp(44,27.,k)); tube(o,bez(SH_L,(lerp(32,24,k),lerp(40,37,k)),el,(hd[0]-1.,hd[1]+3)),2.9,2.4,M.NEAR); glove(o,PRESS if k>.8 else M.OPEN,rnd(hd[0])-2,rnd(hd[1])-3)
    return o,hat

def clean(o):
    iv=lambda y,x:o[y,x,0]>105 and o[y,x,1]>100
    """补掉一两格的洞、削掉冒出来的单格"""
    a=o[...,3]>127
    for y in range(1,71):
        for x in range(1,79):
            n=[(y,x-1),(y,x+1),(y-1,x),(y+1,x)]; k=[q for q in n if a[q]]
            if not a[y,x] and len(k)>=3 and a[y,x-1] and a[y,x+1]: o[y,x]=o[y,x-1]
            if a[y,x] and len(k)<=1 and not iv(y,x): o[y,x]=0
            if a[y,x] and not iv(y,x) and a[y,x-1]!=a[y,x+1] and not a[y-1,x] and (not a[y+1,x] or not a[y+2 if y<70 else y+1,x]) and x>54:
                o[y:y+2,x]=0      # 胳膊肘外头冒出来的一两格
    return o
def scruff(up,ph,limp):
    """被攥着后领提起来：整件大衣让那只手往上揪，领子顶到脸上，肩膀耸着，下摆短一截。攥住的那点在 (33,28)。
    远处那只手从前面按住帽子；近处那只一开始乱抓，后来垂着晃（limp 0→1）"""
    o=blank(); r=3; sw=math.sin(ph)
    f=skirt(blank(),up,ph,top=43-r,L=10.5); m=f[...,3]>0; o[m]=f[m]
    t=M.TORSO.copy(); t[44:]=0; t=np.roll(t,-r,0); m=t[...,3]>127
    h=M.HEADS[0]; hm=h[...,3]>127; o[m]=t[m]; o[hm]=h[hm]
    c=S.SHEET[:,:80]; cm=(c[...,3]>127)&(c[...,1]>c[...,0]); cm[:26]=cm[34:]=False; q=np.zeros_like(c); q[cm]=c[cm]; q=np.roll(q,-r,0); k=q[...,3]>127; o[k]=q[k]      # 领子挡住下巴
    # 后领被揪成一个尖，褶子从那儿散到肩上
    for j,(x0,x1) in enumerate([(31,34),(31,35),(30,35),(30,36),(30,36),(31,36),(31,36),(32,36)]):
        for x in range(x0,x1): o[27+j,x]=(*G[int(np.clip([5,4,3,2,4,3][(x-x0+j//2)%6]-(j>5),0,5))],255)
    hat=np.zeros((72,80),bool); hat[:19]=S.HATS[0]
    # 近处那只
    a=(33.,36.); e=(lerp(22+2*sw,30+2.4*sw,limp),lerp(33+4*sw,49.,limp)); tube(o,bez(a,(29,39),(lerp(24,29,limp)+sw,lerp(41,44,limp)),e),2.7,2.3,M.NEAR); g=M.OPEN if limp<.5 else M.OPEN[::-1]; glove(o,g,rnd(e[0])-3,rnd(e[1])-(5 if limp<.5 else -1))
    # 远处那只：从身前抬上来，按住前头的帽檐
    hd=(48.5,12.); tube(o,bez((48.5,35.5),(55,38),(57,27),(hd[0]+2.5,hd[1]+3.5)),2.7,2.3,M.FAR_); glove(o,[r_[::-1] for r_ in PRESS],rnd(hd[0])-2,rnd(hd[1])-2,1)
    return clean(o),hat
ROW=[("L",(.35,0,.45)),("L",(.75,.6,1))]+[("L",(1,k*math.pi/3,1)) for k in range(6)]+[("S",(.55,0,0)),("S",(.45,2.6,0.)),("S",(.2,1.,.6))]+[("S",(.12+.05*math.sin(k*math.pi/2),k*math.pi/2,1.)) for k in range(4)]
def cells():
    out=[]
    for w,a in ROW:
        o,h=(lifted if w=="L" else scruff)(*a); out.append((clean(o),h))
    return out

def drop(o,rows,cols):
    """叠掉几行几列：下面的往上提、两边的往中间收。脚底不动，正中不动"""
    keep=[y for y in range(72) if y not in rows]; q=blank(); q[72-len(keep):]=o[keep]; l=[x for x in range(39) if x not in cols]; r=[x for x in range(39,80) if x not in cols]; out=blank(); out[:,39-len(l):39]=q[:,l]; out[:,39:39+len(r)]=q[:,r]; return out
#   帽子叠哪几行、脸叠哪几行、大衣叠哪几行；帽檐收哪几列、大衣收哪几列；整个人再往下坐几格
SQUEEZE=[([5,9],[20],[35,44,48],[23,25,51,53],[30,50],3),
         ([3,5,9,11],[20,24],[31,35,37,44,46,48,50],[23,24,25,27,48,50,51,53],[30,31,49,50],6),
         ([3,5,7,9,11,13],[20,23,25],[31,33,35,36,37,43,44,46,48,50,51],[23,24,25,26,27,28,47,48,50,51,52,53],[29,30,31,48,49,50],8)]
def squeeze(lv):
    """挤门洞：侧过身，一只手把帽子往下压，帽檐贴着脑袋，大衣收成一条。lv = 0～2 越来越窄"""
    hr,fr,cr,hc,cc,low=SQUEEZE[lv]; hat=np.zeros((72,80),bool); hat[:19]=S.HATS[0]
    t=M.TORSO.copy(); t[:26]=0; body=drop(t,[],cc); keep=[y for y in range(26,54) if y not in cr]; o=blank(); y0=54-len(keep)+low; o[y0:54+low]=body[keep]; hd=S.SHEET[:,:80].copy(); hd[28:]=0; face=hd.copy(); face[hat]=0; face[:,49:]=0; hh=hd.copy(); hh[~hat]=0
    f2=drop(face,[],[25,26]+[27]*(lv>1)+[47]*(lv>1)); fk=[y for y in range(13,28) if y not in fr]; fy=y0+2-len(fk); m=np.zeros((72,80),bool); q=blank(); q[fy:fy+len(fk)]=f2[fk]; m=q[...,3]>127; o[m]=q[m]
    ck=[y for y in range(26,34) if y not in cr]; c=blank(); c[y0:y0+len(ck)]=body[ck]; m=(c[...,3]>127)&(c[...,1]>c[...,0]); o[m]=c[m]                      # 衣领盖在下巴前头
    h2=drop(hh,[],hc); m2=drop(np.dstack([hat*255]*4).astype(np.uint8),[],hc)[...,0]>0; hk=[y for y in range(19) if y not in hr]; hy=fy+(19-13)-len(hk)+1+min(lv,1); q=blank(); mk=np.zeros((72,80),bool)
    for n,y in enumerate(hk):
        if 0<=hy+n<72: q[hy+n]=h2[y]; mk[hy+n]=m2[y]
    for y in range(1,72):                                          # 帽箍底下那道缝用上头的颜色补
        for x in range(1,79):
            if mk[y-1,x] and not mk[y,x] and mk[y+1:y+3,x].any(): q[y,x]=q[y-1,x]; mk[y,x]=True
    m=q[...,3]>127; o[m]=q[m]; top=np.nonzero(mk.any(1))[0][0]
    a=(33.+lv*.5,y0+10.-lv*2); hand=(30.,top+7.-lv); tube(o,bez(a,(27.5+lv*.7,y0+9-lv),(25.5+lv,y0-2),(hand[0]-1.5,hand[1]+4)),2.7,2.2,M.NEAR); glove(o,PRESS,rnd(hand[0])-2,rnd(hand[1])-1)
    return clean(o),mk
if __name__=="__main__":
    from PIL import Image
    fr=[a for a,h in cells()]+[squeeze(i)[0] for i in range(3)]
    im=Image.new("RGB",(80*5,76*4),(200,160,120))
    for i,f in enumerate(fr): q=Image.fromarray(f); im.paste(q,(i%5*80,i//5*76+4),q)
    im.resize((2000,1520),0).save(sys.argv[1])
