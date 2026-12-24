"""砂岩星球定稿：白天，离恒星近，热。python3 定稿.py 飞船|上街|地下 出图；不带参数全出。"""
import sys; from 光 import *
WX=150; SV=.02; SX,SY,SR=322,100,43        # 太阳：屏幕位置（镜头在飞船那屏时）和半径。跟镜头 .02 慢慢移
SKY=ramp([(.710,.066,32),(.765,.064,38),(.818,.060,47),(.865,.056,59),(.895,.055,68),(.935,.055,80),(.965,.040,90)],17)
#   地面：深梅子 → 深红褐 → 砖红 → 橙 → 杏 → 米
G=ramp([(.165,.036,352),(.205,.048,8),(.26,.062,18),(.335,.078,27),(.43,.092,35),(.54,.098,44),(.66,.092,54),(.78,.078,66),(.88,.056,78),(.945,.034,88)],19)
def glow(X,Y,sx,rx=1.,ry=1.15): return np.hypot((X-sx)*rx,(Y-SY)*ry)
def sky(sx=SX,w=None):
    l=Lay(SV); X,Y=l.grid(); d=glow(X,Y,sx)+(fbm(l.w,H,90,14,3)-.5)*26; v=1-np.clip((d-SR)/330,0,1)**.80
    n=fbm(l.w,H,150,4.2,8,3); th=.66; c=(n>th)&(Y<140)&(Y>16); v=v+np.where(c,np.clip((n-th)*3.2,0,.075),0)          # 几丝干的薄云：比天亮一点点
    l.idx(Y>=0,clean(tone(np.clip(v,0,.999),17),3),SKY); m=np.hypot(X-sx,Y-SY)<SR+4; l.put(m,lch(.975,.045,96)); m=np.hypot(X-sx,Y-SY)<SR; l.put(m,(255,254,246)); return l
def shimmer(l,y0,y1,a=1.6,seed=1):
    """热浪：一行行左右错开一点，越近地平线越厉害。"""
    r=noise(l.h,1,2.2,9,seed)[0]-.5; b=l.a.copy()
    for y in range(y0,y1): k=int(round(r[y]*2*a*((y-y0)/(y1-y0)))); l.a[y]=np.roll(b[y],k,0)
def far(sx=SX,L=((-150,20,122,21),(150,232,140,22),(238,262,166,25),(404,548,112,27),(530,600,146,28))):
    l=Lay(.08); X,Y=l.grid(); HZ=184
    for x0,x1,top,sd in L:
        m,v=mesa(l,x0,x1,HZ+2,top,sd,light=1 if (x0+x1)/2<sx else -1); b=bands(l,sd+40,(3,8),2.); q=.40+.34*np.exp(-glow(X,Y,sx,1,.8)/170)+(v-.5)*.42; clay(l,m,q+.06,b,.40+.16*min(1,(top-100)/60)); 
    # 晒裂的盐碱滩，和热气里晃着的倒影
    m=Y>=HZ; q=np.clip(.96-np.abs(X-sx)/900-(Y-HZ)*.010+(noise(l.w,H,80,2.2,6)-.5)*.14,0,.999); l.idx(m,clean(tone(q,6),1),ramp([(.80,.06,45),(.87,.055,62),(.93,.045,78),(.975,.025,90)],6))
    src=l.a.copy(); k=noise(l.w,H,46,1.7,61)
    for y in range(HZ+1,HZ+13):
        s=HZ-int((y-HZ)*2.1); row=np.roll(src[s],int(round(np.sin(y*2.1)*2)),0); u=(src[s,:,3]>0)&(k[y]>.36+.03*(y-HZ)); l.a[y,u,:3]=np.round(row[u,:3]*.55+AIR.reshape(3)*.45)
    shimmer(l,146,200,2.2,5); return l
def dust(sx=SX,carts=(('二',410),('三',-330),('一',590))):
    """贴着地飘的热沙尘，扁的、一条条的；牛车。"""
    l=Lay(.22); X,Y=l.grid(); D=ramp([(.72,.075,42),(.79,.072,54),(.86,.062,66),(.92,.05,78),(.965,.03,90)],8)
    n=fbm(l.w,H,120,6.5,31,3); c=curve(X[0],[(-260,196),(-60,192),(90,190),(200,180),(330,172),(450,178),(600,190),(800,184),(1000,194)]); m=(Y>=c[None]+(n-.5)*26)&(Y<215); q=.30+.55*np.exp(-glow(X,Y,sx,1,1)/150)+(n-.5)*.5-np.clip((Y-186)/40,0,1)*.15; l.idx(despeck(despeck(m,4),4),clean(tone(np.clip(q,0,.99),8),3),D)
    c=195+(line1(l.w,60,7)-.5)*6; m=Y>=c[None]; gl,fc=gullies(l,c[None],12,30); clay(l,m,.36+.30*np.exp(-glow(X,Y,sx,1,.8)/130)+(fbm(l.w,H,50,3,13)-.5)*.3,bands(l,33,(1.5,4),1.5,gl*.2),.34)
    for nn,x in carts:
        o=load(f'art/sand_town/背景/牛车{nn}.png')[:,:52]; y=int(np.interp(x+26,X[0],c))-23; k=o[...,3]>127; q=np.zeros(o.shape,np.uint8); q[k,:3]=lch(.36,.065,24); q[edge(k),:3]=lch(.80,.09,60); q[k,3]=255; l.paste(q,x,y)
    return l
def hills(l,crest,seed,v0,near,air,sx,th=(3,8),s=22,rim=.95,dark=.20,R=120,fold=5.):
    """一道粘土坡：夹层、冲沟、朝太阳的沟壁亮、坡顶一条亮边。"""
    X,Y=l.grid(); m=Y>=crest[None]; gl,fc=gullies(l,crest[None],seed,s); b=bands(l,seed+5,th,fold,gl); side=np.sign(sx-X)*np.clip(np.abs(sx-X)/60,.0,1)
    q=v0+near*np.exp(-glow(X,Y,sx,1,.8)/R)+fc*side*.20+(fbm(l.w,H,26,4,seed+7)-.5)*.16; q=np.where(b==3,q-.03,q); i=clay(l,m,q,b,air,1.,dark,2)
    e=m&(Y<crest[None]+1.2); T=np.array(GLOW)*(1-air)+AIR.reshape(3)*air; T2=np.array(RIM)*(1-air)+AIR.reshape(3)*air; hot=np.exp(-np.abs(X-sx)/170)+(noise(l.w,1,16,9,seed+9)-.5)*.5      # 亮边只在朝太阳的地方有，一段一段的
    if rim: l.put(e&(hot>.36)&(hot<.60),T.round()); l.put(e&(hot>=.60),T2.round())
    return m
def tower(l,x,ft,top,rw,sd,sx,v0,near,air,dark=.20,rim=True):
    X,Y=l.grid(); hm,v=hoodoo(l,x,ft,top,rw,sd,light=1 if x<sx else -1); b=bands(l,sd+90,(3,9),1.5); q=v0+near*np.exp(-glow(X,Y,sx,1,.8)/120)+(v-.5)*.34; clay(l,hm,q,b,air,1.,dark)
    if rim: s=1 if x>sx else -1; e=edge(hm,s,0); e&=line1(H,13,sd+7,2)[:,None]+(top+60-Y)*.003>.50; l.put(e,      # 只有几段亮，越往下越少
        (np.array(RIM2)*(1-air)+AIR.reshape(3)*air).round())
    return hm
def ridgeA(sx=SX):
    l=Lay(.42); X,Y=l.grid(); c=curve(X[0],[(-500,186),(-400,176),(-330,186),(-240,196),(-150,186),(-90,160),(-40,138),(-8,132),(14,137),(34,152),(52,157),(70,151),(84,156),(104,176),(130,190),(170,201),(230,208),(330,211),(420,205),(456,192),(490,172),(530,150),(560,146),(590,158),(620,176),(660,190),(760,202),(860,186),(920,166),(960,170),(1000,190)])+(line1(l.w,22,9)-.5)*8
    for x,t,w,sd in((118,122,9,4),(146,158,6,5),(-250,92,13,6),(706,120,11,8),(672,156,8,9)): tower(l,x,np.interp(x,X[0],c)+5,t,w,sd,sx,.40,.25,.18)
    hills(l,c,12,.50,.34,.15,sx,(3.5,10),24,fold=4.); return l
def ridgeB(sx=SX):
    l=Lay(.70); X,Y=l.grid(); c=curve(X[0],[(-800,206),(-200,196),(-40,188),(40,196),(120,208),(200,216),(300,219),(420,214),(500,203),(600,197),(700,205),(800,212),(960,198),(1100,204)])+(line1(l.w,26,19)-.5)*7
    g=Tone(l.w,H); r=np.random.RandomState(7)
    for x in r.uniform(-330,1150,22): tuft(g,x+l.off,np.interp(x,X[0],c)+2,5,r.uniform(6,13),4,int(x)+500,w0=1.8)
    l.put(g.M,G[3]); hills(l,c,15,.24,.30,.05,sx,(3,7),20); return l
def relief(l,wl):
    """地上的起伏：裂缝、每块泥高低、车辙。ground 照它画，cast 照它打断影子。"""
    w=l.w; X,Y=l.grid(); d=Y-wl[None]; rut=np.zeros((H,w),bool); lip=rut.copy()
    for off,sd in((12,3),(28,4)):
        p=wl+off+(line1(w,150,sd,2)-.5)*16; z=Y-p[None]; W=3.5+(line1(w,40,sd+9,2)-.5)*3; rut|=(z>=0)&(z<W); lip|=(z>=W)&(z<W+2)
    ck,cv,cd=cracks(w,H,34,9.5,5,.62,4); z=(d>5)&(fbm(w,H,90,16,77,2)>.40); return dict(缝=ck&z,块=np.where(z,cv-.5,0),辙=rut,辙边=lip)
def ground(l,wl,shadow,sx,seed=51,lift=0.):
    """迎着太阳的干地：晒得发白的裂泥、两道车辙。shadow：影子有多浓，0～1，cast() 给的（给真假也行）。"""
    w=l.w; X,Y=l.grid(); xs=X[0]; c=wl-curve(xs,[(-480,8),(-200,4),(20,8),(110,3),(300,2),(400,7),(520,5),(960,6)])+(line1(w,15,14)-.5)*3; m=Y>=c[None]; d=Y-wl[None]; g=relief(l,wl); a=np.asarray(shadow,float)
    n=fbm(w,H,34,4.4,seed,4); hot=np.exp(-np.abs(X-sx)/210); q=.58+hot*.34+(n-.5)*.42-np.clip(d,0,50)*.0052+np.where(np.abs(d-1)<2.4,.12,0)+lift
    q=q-g['辙']*.20+g['辙边']*.10+g['块']*.16-g['缝']*.30
    s=.135+(n-.5)*.20+hot*.05-g['缝']*.13+g['块']*.11-g['辙']*.04+g['辙边']*.08      # 影子里泥块、裂缝还看得见
    i=clean(tone(np.clip(q*(1-a)+np.minimum(q,s)*a,0,.965),19),2,m); l.idx(m,i,G); return m,c
def lean_at(cx,sx=SX):
    """影子往哪边斜：太阳左边的往左，右边的往右，离得越远越斜；正底下的也至少斜 .8，不然像倒影。"""
    t=(cx-sx)/85.; return float(np.clip(t,-1.5,1.5) if abs(t)>.8 else (.8 if t>0 else -.8))
def cast(l,mask,wl,cx,lean=None,k=2.1,seed=41,sx=SX):
    """把一个物件的影子铺在地上，返回影子有多浓（0～1）。不是倒影：压扁到 1/k，往一侧斜，细节糊掉只留大块，
    越远边越虚、越淡，泥块和车辙把它的边错开。lean：每往下 1 往右斜多少，不给就按太阳算。"""
    if lean is None: lean=lean_at(cx,sx)
    X,Y=l.grid(); w=l.w; g=relief(l,wl); d=Y-wl[None]; e=np.clip(d+g['块']*10*np.clip(d/8,0,1)+g['辙']*5-g['辙边']*3,0,80)
    # 先把物件自己的细节抹掉：开一遍再合一遍，尖的、细的、小洞都没了；脚底往下补满，影子才接得住脚
    M=mask.copy(); xi=np.arange(w); fy=np.clip(wl.round().astype(int)-3,0,H-1); foot=np.zeros(w,bool)
    for t in range(2): foot|=mask[np.clip(fy-t,0,H-1),xi]
    M|=foot[None]&(Y>=wl[None]-5); B=box(box(M*1.,5),4); N=box(M*1.,2)
    top=np.nonzero(mask.any(1))[0]; ln=np.clip((np.median(wl[mask.any(0)])-top[0])/k,8,60) if len(top) else 20.; f=np.clip(e/ln,0,1)      # f：离脚 0，影子尖 1
    xo=(X-cx-lean*e)/(1+e*.006)+cx; sx_=np.clip((xo+l.off).round().astype(int),0,w-1); sy_=np.clip((wl[sx_]-3-e*k).round().astype(int),0,H-1)
    v=B[sy_,sx_]; near_=np.clip((e-.5)/5,0,1); v=v*near_+N[sy_,sx_]*(1-near_)-.10*np.exp(-np.clip(d-1,0,9)/1.2)
    v=box(v,1); r=f*.30; edge_=(noise(w,H,13,3.4,seed)-.5)*(.22+r)+g['块']*.55*np.clip(e/14,0,1)
    a=np.clip((v-.42+edge_)/(.10+r*1.5)+.5,0,1); a*=1-.62*np.clip((f-.25)/.75,0,1); return np.where(d>-2,a,0)
OCT=lambda: load('art/characters/octo/octo.png')[:,:96]
def octo_lit(sun=1):
    """章鱼：逆光也还是全屏最艳的砖红，顶上和朝太阳那边一圈光。"""
    O=OCT(); k=O[...,3]>127; o=relight(O,lambda L:np.where(L>.8,L*.99,L*.90+.005),(.020,.018),1.15); e=edge(k); e|=edge(k,-sun,0); e[54:]&=edge(k)[54:]; e2=shift(e,0,1,False)&k&~e; e2[40:]=False; o[e2,:3]=lch(.70,.165,44); o[e,:3]=RIM2; top=e.copy(); top[26:]=False; X=np.arange(96)[None]; top&=(X*sun>40*sun-(0 if sun>0 else -16)); o[top,:3]=RIM; return o
def near(sx=SX,ox=312,who=True,part=None):
    """part 只画一部分：'晒' 地上没有任何影子；'影' 整片地都在影子里；'东西' 只有飞船、树、台子、房子、石柱，不勾亮边。"""
    rim=part!='东西'
    l=Lay(1.); X,Y=l.grid(); w=l.w; xs=X[0]; wl=walk(xs+WX); sy=int(walk(330))+5-54; blank=lambda: Lay(1.)
    ship=load('art/cloud_town/ship_parked.png'); t=deadtree(1.06,light=(-.8,-.3)); im=np.zeros(t.T.shape+(4,),np.uint8); im[t.M]=255; tx,ty=540-WX-170,int(walk(540))-250; pf=platform(); hs=house(); py=int(280-405.2+224); hy=int(233-405.2+224); oy=int(round(walk(ox+WX)))-60
    S=np.zeros((H,w))
    for a,x,y,cx,ln in[t_ for t_ in((ship,264-WX,sy,185,None),(im,tx,ty,390,None),(pf,680-WX,py,690,-.9),(hs,1050-WX,hy,1010,-.9),(OCT(),ox-48,oy,ox,None)) if who or t_[3]!=ox]: b=blank(); b.paste(a,x,y); S=np.maximum(S,cast(l,b.a[...,3]>0,wl,cx,ln,sx=sx))
    PI=[(-330,64,17,31),(-262,138,12,33)]
    for cx,top,rw,sd in PI: b=blank(); hm,_=hoodoo(b,cx,walk(cx+WX)+4,top,rw,sd); S=np.maximum(S,cast(l,hm,wl,cx,-.9))
    near.S=S.copy()
    if part=='晒': S[:]=0
    if part=='影': S[:]=1
    m,c=ground(l,wl,S,sx); r=np.random.RandomState(3)
    for x in r.uniform(-460,940,22):     # 陶片
        x=float(x); y=int(np.interp(x,xs,wl)+r.uniform(6,34)); L=r.randint(4,9); P=poly(w,H,[(x+l.off,y),(x+l.off+L*.75,y-1.4),(x+l.off+L,y-.5),(x+l.off+L*.7,y+2),(x+l.off+L*.2,y+2)]); l.put(P,G[5]); e=edge(P); l.put(e&(S<.4),G[11])
    if part in('晒','影'): return l
    if part=='东西': l.a[:]=0
    for cx,top,rw,sd in PI: tower(l,cx,walk(cx+WX)+4,top,rw,sd,sx,.24,.12,.03,rim=rim)
    l.paste(backlit(ship,60,sx,264-WX,bounce=1.9,rimh=44,rim=rim),264-WX,sy)
    l.paste(backlit(pf,122,sx+400,680-WX,rim=rim),680-WX,py); sh=np.zeros(hs.shape[:2],bool); l.paste(backlit(hs,171,sx+400,1050-WX,house_shade(hs),rim=rim),1050-WX,hy)
    e0=t.M&rim
    T=ramp([(.17,.035,350),(.215,.045,5),(.27,.055,18),(.34,.062,28),(.43,.066,38)],7); im[t.M,:3]=T[clean(tone(np.clip(.05+t.T*.55,0,.99),7),1,t.M)][t.M]; TX,TY=np.meshgrid(np.arange(360)+tx,np.arange(270)+ty); g=np.exp(-glow(TX,TY,sx)/110); e=edge(t.M,1,0)&e0; R=ramp([(.44,.09,34),(.62,.11,46),(.80,.095,64),(.94,.055,84)],8); im[e,:3]=R[tone(np.clip(g*1.35,0,.99),8)][e]; e2=shift(e,1,0,False)&t.M&~e&e0; im[e2,:3]=R[tone(np.clip(g*.75,0,.99),8)][e2]; l.paste(im,tx,ty)
    near.octo=(ox-48,oy); return l
def house_shade(hs): return np.zeros(hs.shape[:2],bool)
def front():
    l=Lay(1.35); X,Y=l.grid(); g=Tone(l.w,H)
    for x,n,h,s,sd in((24,15,62,20,3),(66,8,36,12,4),(-560,15,60,20,8),(900,16,62,22,9),(500,8,32,12,5)): tuft(g,l.off+x,272,n,h,s,sd,w0=4)
    l.put(g.M,G[1]); c=curve(X[0],[(-700,262),(-300,274),(-60,244),(30,250),(130,268),(210,279),(400,279),(520,262),(700,276),(900,252),(1300,270)])+(line1(l.w,20,31)-.5)*5; m=Y>=c[None]; l.idx(m,clean(tone(np.clip(.06+(fbm(l.w,H,30,4,33)-.5)*.10,0,.99),19)),G); return l
def halo(sx=SX):
    l=Lay(SV); l.add=True; X,Y=l.grid(); d=glow(X,Y,sx,1,1.05)+(noise(l.w,H,34,16,2)-.5)*12
    for R,c in((118,(8,6,3)),(82,(9,7,4))): m=(d<R)&(Y<214); l.a[m,:3]+=np.array(c,np.uint8); l.a[m,3]=255
    return l
def ship_screen(): L=par([sky,far,dust,ridgeA,halo,ridgeB,near,front],6); ox=312; return L,(ox-48,int(round(walk(ox+WX)))-60)
def finish(L,at,k,i=6,octo=octo_lit):
    """调彩度，最后贴章鱼：它不过彩度这一道。"""
    import copy; R=[]
    for j,l in enumerate(L): n=copy.copy(l); n.a=l.a if getattr(l,'add',False) else sat(l.a,k); n.a=n.a.copy(); R.append(n)
    if at: R[i].paste(octo(),*at)
    return R
def nums(n,a):
    L=lum(a); p=np.percentile(L,[5,50,95]).round().astype(int).tolist(); b=lambda y0,y1: round(float((np.abs(np.diff(a[y0:y1].astype(int),axis=1)).sum(-1)>0).mean()*100),1); lab=rgb2lab(a); C=np.hypot(lab[...,1],lab[...,2]); hue=np.degrees(np.arctan2(lab[...,2],lab[...,1]))%360
    print(n,'最暗5/中间/最亮5',p,'暗<45 %d%%'%round((L<45).mean()*100),'亮>220 %d%%'%round((L>220).mean()*100),'彩度中位 %.3f 95%% %.3f'%tuple(np.percentile(C,[50,95])),'冷色(110-330) %.1f%%'%(((hue>110)&(hue<330)&(C>.02)).mean()*100),'变色 天/中/地',b(0,90),b(100,180),b(226,270))
# ================================================================ 上街
import json
sys.path.insert(0,str(ROOT/'tools/sand_town')); import 街拼 as J
C,UP=200,44; B=ROOT/'art/sand_town/标杆_镇里'; SX2=283      # 镜头往东走了 1952，太阳照 .02 挪了 39
GX,GY=np.meshgrid(np.arange(W0),np.arange(H))
def full(im,x,y): l=Lay(0); l.paste(np.array(im.convert('RGBA')) if isinstance(im,Image.Image) else im,x,y); return l.a
def part(n): return np.array(Image.open(B/f'_层/{n}.png').convert('RGBA')),json.loads((B/f'_层/{n}.json').read_text())
def slow(n,k): im,(x,y)=part(n); return full(im,int(round(x-C-(2590-C)*(1-k))),y+UP)
def weeds(a):
    """街后破墙头上那两撮草，剪影像小手，拿掉。"""
    c=a.astype(int); z=((GX>=243)&(GX<=251)&(GY>=188)&(GY<=198))|((GX>=274)&(GX<=282)&(GY>=196)&(GY<=206)); return z&(a[...,3]>127)&(c[...,1]-c[...,2]>22)
def town_back():
    l=Lay(0); l.a=sky(SX2).a[:,int(SV*480):][:,:W0].copy(); f=Lay(0)
    for x0,x1,top,sd in((-60,44,126,21),(196,262,150,25)): m,v=mesa(f,x0,x1,186,top,sd,light=1); clay(f,m,.52+(v-.5)*.42,bands(f,sd+40,(3,8),2.),.46)
    m=GY>=184; f.idx(m,clean(tone(np.clip(.95-np.abs(GX-SX2)/900+(noise(W0,H,80,2.2,6)-.5)*.14,0,.99),6)),ramp([(.80,.06,45),(.87,.055,62),(.93,.045,78),(.975,.025,90)],6)); shimmer(f,140,200,2.,5)
    # 镇子后面那座粘土山
    r=Lay(0); c=curve(GX[0],[(-10,214),(300,214),(360,190),(392,150),(416,124),(440,112),(462,116),(490,132)])+(line1(W0,20,9)-.5)*8; hills(r,c,12,.50,.30,.22,SX2,(3.5,10),24,fold=4.)
    return [l,f,r]
def town_mid():
    a=Lay(0); a.a=hazy(slow('后二',.6),.42,.45,.60); b=Lay(0); b.a=hazy(slow('后一',.82),.18,.55,.47); return [a,b]
def street():
    l=Lay(0); d=GY-224; cl=full(J.lay('cliff'),-C,UP); up=full(J.lay('upper'),-C,UP); k=up[...,3]>127; cl[k]=up[k]; L=rgb2lab(cl[...,:3])[...,0]; m=GY>=224
    # 崖面背着太阳：夹层看得清，越往下越暗
    b=bands(l,58,(3,9),3.); clay(l,m,.47+(L-.64)*2.1-np.clip(d,0,60)*.0085+(fbm(W0,H,30,5,71)-.5)*.12,b,.0,.92,.18,2)
    stair=(GX-429>(270-GY)*(51/46.)-3)&m; mat=(GX>=96)&(GX<133)&m
    for z,kk in((stair,1.),(mat,1.)): q=np.where(z[...,None],cl,0).astype(np.uint8); l.paste(backlit(q,270,bounce=.3,rim=False),0,0)
    l.paste(backlit(full(J.lay('lower'),-C,UP),300,soft=True,bounce=.5),0,0)
    # 街沿：太阳擦着路面过来，一条发白的边
    n=noise(W0,1,16,9,19)[0]; c=224-curve(GX[0],[(-10,3),(60,1),(206,1),(238,3),(272,1),(400,1),(440,4),(490,2)])+(line1(W0,13,14)-.5)*2; hot=np.exp(-np.abs(GX-SX2)/260); z=(GY>=c[None])&(d<2.4+(n[None]-.5)*3); l.idx(z,clean(tone(np.clip(.62+hot*.30+(n[None]-.5)*.25-(d>1)*.14,0,.96),19)),G)
    # 街后的矮墙、杆子
    o=Lay(0); im,(x,y)=part('街后'); im=full(im,x-C,y+UP); im[weeds(im)]=0; o.paste(backlit(im,224,SX2,bounce=.9),0,0); it=json.loads((B/'件.json').read_text())
    pc=lambda n: full(np.array(Image.open(B/f'件/{n}.png').convert('RGBA')),it[n]['x']-C,it[n]['y']+UP)
    o.paste(backlit(pc('晾绳'),224,SX2,rim=False),0,0)
    for n in('晾_条纹单子','晾_小褂','晾_袜子'): o.paste(through(pc(n)),0,0)
    o.paste(backlit(pc('鸽子_木杆'),130,SX2),0,0); o.paste(l.a,0,0)
    sc=np.abs(np.sin(GX*np.pi/11.))*2.2
    for h in J.WK['houses']:
        if h['id'] not in('piao','bank'): continue
        im=Image.new('RGBA',(W0,H))
        for n in('屋身','室内','前墙','前景'):
            p=J.hs(h['id'],n)
            if p: t=Image.new('RGBA',(W0,H)); t.paste(p,(h['at'][0]-C,h['at'][1]+UP)); im.alpha_composite(t)
        im=np.array(im)
        if h['id']=='piao': sh=((GY>=98)&(GY<114+sc)&(GX<206))|((GY>=164)&(GY<180+(noise(W0,1,14,9,4)[0][None]-.5)*2)&(GX<206))
        else: sh=((GY>=107)&(GY<113)&(GX>286)&(GX<390))|((GY>=162)&(GY<166)&(GX>286)&(GX<390))
        q=backlit(im,224,SX2,shade=sh,bounce=2.3,base=.095,reach=150)
        if h['id']=='bank': z=(GX>=383)&(GX<404)&(GY>=50)&(GY<72)&(im[...,3]>127); t=through(im); q[z]=t[z]
        o.paste(q,0,0)
    for p in J.WK['props']:
        if p['id'] in('洗衣盆','银行门口的花缸'): im=J.prop(p['id']); o.paste(backlit(full(im,p['at'][0]-C,J.foot(p)-im.height+UP),224,SX2,bounce=1.15),0,0)
    for n in('鸽子_屋脊一','鸽子_屋脊二'): o.paste(backlit(pc(n),90,SX2),0,0)
    im,(x,y)=part('墙根'); q=full(np.where(im[...,3:]>200,im,0).astype(np.uint8),x-C,y+UP); q[(q[...,1].astype(int)<q[...,0]-12)]=0; o.paste(backlit(q,240,bounce=.8,soft=True),0,0)
    z=((GX-240)/34)**2+((GY-225.5)/3.4)**2<1; o.put(z&(GY>=223),G[3]); return o
def town_front():
    l=Lay(0); g=Tone(W0,H); tuft(g,64,270,14,30,13,4,w0=3); c=curve(GX[0],[(-10,257),(40,259),(110,274),(380,276),(440,268),(490,264)])+(line1(W0,22,31)-.5)*5
    l.put(g.M,G[1]); jar(l,4,190,100,38,-.16,G[:9],3,hole=(14,.44,13,.10),lo=-.05,gain=.95,light=(.75,-.35,.4)); k=l.a[...,3]>0; k&=GY>185; k&=GX<60; e=edge(k,-1,0)&(GY<258)&(GX>8); l.put(e,G[11]); l.a[:,0]=l.a[:,1]=l.a[:,2]
    m=GY>=c[None]; l.idx(m,clean(tone(np.clip(.06+(fbm(W0,H,30,4,33)-.5)*.10,0,.99),19)),G); return l
def town_halo(): l=halo(SX2); o=Lay(0); o.add=True; o.a=l.a[:,int(SV*480):][:,:W0].copy(); return o
def town_screen(): a=town_back(); b=town_mid(); return a+b+[town_halo(),street(),town_front()],(238-48,224-60)
# ================================================================ 地下
def cellar_screen():
    """泥窖：窖顶塌了一处，光柱斜下来；左边洞口外头是晒白的天。光从左上往右下，每往下 1 往右 .52。"""
    SL=.52; hx=(148,188); top=lambda x: curve(x,[(-10,64),(40,70),(96,58),(150,44),(186,42),(240,52),(320,46),(400,58),(490,50)])
    X,Y=GX,GY; wl=224.; y0=40; q=X-(Y-y0)*SL; shaft=(q>hx[0]+2)&(q<hx[1]-2)&(Y>y0-8)
    c0=(top(X[0])+(line1(W0,16,21)-.5)*9)[None]
    # 外头
    a=Lay(0); a.idx(Y>=0,clean(tone(np.clip(.98-(Y-20)*-.0-np.abs(X-60)/420+(noise(W0,H,80,8,3)-.5)*.1,0,.99),17)),SKY); m,v=mesa(a,20,120,190,150,22,light=-1); clay(a,m,.62+(v-.5)*.4,bands(a,62,(3,7),2.),.42); m=Y>=188; a.idx(m,clean(tone(np.clip(.90+(noise(W0,H,60,2.5,6)-.5)*.2-(Y-188)*.004,0,.99),6)),ramp([(.80,.06,45),(.87,.055,62),(.93,.045,78),(.975,.025,90)],6))
    l=Lay(0); E=.30*np.exp(-np.clip(X-84,0,999)/70.)*np.clip((Y-70)/70,.2,1)+np.exp(-((q-167)/46.)**2)*.13*np.clip((Y-30)/60,0,1)
    # 后墙：挖出来的，镐印一道道，夹层还在；左边是洞口
    mouth=((X-52-(noise(1,H,14,26,5)[:,:1]-.5)*7)/46.)**2+((np.minimum(Y,150)-150)/74.)**2+(noise(W0,H,9,8,6)-.5)*.10<1
    hole=(q>hx[0]+(noise(W0,H,7,7,7)-.5)*10-np.clip(12-Y,0,12)*.8)&(q<hx[1]+(noise(W0,H,7,7,8)-.5)*10+np.clip(12-Y,0,12)*.8)&(Y<c0-3+(noise(W0,1,9,9,17)[0][None]-.5)*15-np.abs(q-168)*.16)
    wall=~mouth&(Y<232); pick=noise(W0,H,16,4,11)-.5; gl,fc=gullies(l,np.full(W0,40.)[None],77,34); clay(l,wall,.20+E*1.15+pick*.07+fc*.03+(fbm(W0,H,70,44,12)-.5)*.14,bands(l,81,(8,20),4.,gl*.3),.0,.95,.17,4,.5)
    # 洞口厚度：朝里的那一圈，左边背光、右边接光
    rim_=box(mouth*1.,4)>.02; z=rim_&~mouth&wall; clay(l,z&(X>60),np.where(X>60,.62,.2)+pick*.12,bands(l,81,(8,20),4.,gl*.3),.0,1.,.18,1,.5)
    # 壁龛和架子
    for x,y,w_,h_ in((354,96,30,24),): z=(np.abs(X-x)<w_/2)&(Y<y+h_)&(Y>y+10-np.sqrt(np.clip(1-((X-x)/(w_/2))**2,0,1))*12); l.put(z,G[0]); jar(l,x-4,y+8,16,6,0,G[:8],5,lo=.05,gain=.8,bands=()); l.put((np.abs(X-x)<w_/2+2)&(np.abs(Y-y-h_)<1.4),G[7])
    # 窖顶：厚厚一层土，底边坑洼，垂着树根
    c=top(X[0])+(line1(W0,16,21)-.5)*9; m=(Y<c[None])&~hole; clay(l,m,.07+(noise(W0,H,40,10,22)-.5)*.10+np.exp(-((X-hx[0]-17)/34.)**2)*np.clip((Y-8)/50,0,1)*.42*(X>hx[1]-8),bands(l,91,(7,16),4.),.0,.95,.16,4,.5); e=m&~shift(m,0,-1,False); l.put(e&(np.abs(X-190)<34),G[9])
    l.a[hole]=0
    g=Tone(W0,H); r=np.random.RandomState(5)
    for x,L_,sd in((118,40,1),(206,58,2),(217,34,3),(252,26,4),(352,40,5),(361,24,6)):      # 树根：主根慢慢弯着往下，旁边分出细须
        y=float(top(np.array([x]))[0])-6; rr=np.random.RandomState(sd); s=rr.choice([-1,1]); P=[(x+s*(3*np.sin(t*3.2)+t*t*5),y+L_*t) for t in np.linspace(0,1,6)]; g.limb(P,3.2,1,lo=.1,hi=1)
        for t0,ln in((2,.42),(3,.30)): px,py=P[t0]; s=-s; g.limb([(px,py),(px+s*2.2,py+L_*ln*.5),(px+s*2.6,py+L_*ln)],1.7,1,lo=.1,hi=.9)
    g.M&=Y>c0-1; l.idx(g.M,tone(np.clip(.10+g.T*.16+E*.9+shaft*.25,0,.99),19),G)
    # 撑顶的木头
    for x,w_ in((288,8),(424,9)): z=(np.abs(X-x-(noise(H,1,50,9,x)[0][:,None]-.5)*4)<w_/2)&(Y>top(X[0])[None]-4)&(Y<229); u=(X-x)/(w_/2); l.idx(z,clean(tone(np.clip(.17-u*.10+(noise(W0,H,1.8,20,x)-.5)*.13+E*np.clip(.6-u*.5,0,1)*1.1,0,.99),19),1,z),G)
    z=(np.abs(Y-60-(X-232)*.0-(noise(W0,1,60,9,9)[0][None]-.5)*5)<4.2)&(X>272)&(X<481); l.idx(z,clean(tone(np.clip(.19-(Y-60)*.022+(noise(W0,H,22,1.6,14)-.5)*.13+E*.5,0,.99),19),1,z),G)
    # 码着的湿罐子
    for row,(y,xs0) in enumerate([(222,[318,348,379,408,446]),(196,[333,364,394]),(171,[349,379])]):
        for x in xs0: H0=r.uniform(28,33); b=r.uniform(12.5,15.5); p=pot(W0,H,dict(h=H0,r=[(0,b*.55),(.05,b*.6),(.10,b*.46),(.15,b*.45),(.24,b*.72),(.45,b),(.66,b*.9),(1,b*.5)]),x,y-H0+1,r.uniform(-.05,.05),light=(-.85,-.35,.4),rings=.1,seed=int(x+y)); f=.05+p.T**1.3*(.34+.12*np.exp(-(x-300)/60)); f=f+np.where(np.abs(p.V/H0-r.choice([.32,.4,.5]))<.03,.05,0); l.idx(p.M,clean(tone(np.clip(f,0,.99),19),1,p.M),G); e=edge(p.M,1,0)&(p.V/H0>.06); l.put(e,G[9 if x<330 else 7])
    # 地
    n=fbm(W0,H,34,4.4,51,4); d=Y-wl; c=wl-curve(X[0],[(-10,4),(120,3),(240,2),(400,6),(490,5)])+(line1(W0,15,14)-.5)*3; m=Y>=c[None]; cx=167+(224-y0)*SL; wob=fbm(W0,H,9,4,95)-.5; pool=((X-cx-2-d*.3)/40)**2+((d-6)/14)**2+wob*1.5<1
    v=.15+(n-.5)*.22-np.clip(d,0,50)*.0018+.55*np.exp(-np.clip(X-60,0,999)/52.)*np.clip(1-d/60,0,1); ck,cv,cd=cracks(W0,H,34,9.5,5,.62,4); v=np.where(ck&(d>5),v-.06,v)+(cv-.5)*.03*(d>5); v=np.where(pool,.90+(n-.5)*.35-np.abs(X-cx-d*.3)*.004,v); l.idx(m,clean(tone(np.clip(v,0,.97),19),2),G)
    for x,y,L_ in((150,238,8),(178,250,10),(286,236,9),(330,246,7),(262,252,6),(120,247,7)): P=poly(W0,H,[(x,y),(x+L_*.75,y-1.6),(x+L_,y),(x+L_*.7,y+2),(x+L_*.2,y+2)]); l.put(P,G[7]); l.put(edge(P),G[11 if x<200 else 9])
    # 章鱼：光柱里亮，出了光柱压暗，还是砖红
    O=OCT(); ox=int(cx)-6; oy=164; h,w_=O.shape[:2]; gx,gy=np.meshgrid(np.arange(w_)+ox-48,np.arange(h)+oy); qq=gx-(gy-y0)*SL; k=O[...,3]>127; A=relight(O,lambda L:np.where(L>.8,L,np.clip(-.05+L*1.15,0,.93)),(.016,.018),1.12); D_=relight(O,lambda L:np.where(L>.8,L*.9,L*.74),(.012,.002),.98); im=np.where(((qq>hx[0]-2)&(qq<hx[1]+4))[...,None],A,D_).astype(np.uint8); im[edge(k)&(qq>hx[0]-2)&(qq<hx[1]+4),:3]=RIM
    z=((X-ox-6)/33)**2+((Y-225)/4)**2<1; l.put(z&(Y>221),G[5])
    bm=Lay(0); bm.add=True; ok=(Y>y0-10)&(Y<228); m=ok&shaft&~hole; bm.a[m,:3]+=np.array((34,25,14),np.uint8); bm.a[m,3]=255; nn=noise(W0,H,60,22,5)-.5; m=ok&~hole&(q>hx[0]+8+nn*8)&(q<hx[0]+21+nn*12); bm.a[m,:3]+=np.array((22,16,9),np.uint8); bm.a[m,3]=255
    for i in range(40): y=int(r.uniform(y0+14,214)); x=int(hx[0]+(y-y0)*SL+r.uniform(3,hx[1]-hx[0]-5)); bm.a[y,x:x+1+(i%5==0),:3]=(96,80,54); bm.a[y,x:x+1+(i%5==0),3]=255
    oc=Lay(0); f=Lay(0); c=curve(X[0],[(-10,262),(60,266),(150,279),(330,279),(430,262),(490,254)])+(line1(W0,22,31)-.5)*4; jar(f,456,150,132,52,.10,G[:10],4,lo=-.05,gain=.86,n=10,sun=G[9]); jar(f,390,208,74,29,-.12,G[:10],6,lo=-.02,gain=.82,n=10,sun=G[10]); m=Y>=c[None]; f.idx(m,clean(tone(np.clip(.05+(fbm(W0,H,30,4,33)-.5)*.10,0,.99),19)),G); g=Tone(W0,H); tuft(g,14,272,14,26,14,4,w0=3); f.put(g.M,G[1])
    cellar_screen.im=im; return [a,l,bm,oc,f],(ox-48,oy)
# ================================================================ 出图
from PIL import ImageDraw,ImageFont
OUT=ROOT/'art/sand_town/定调一屏'; FIN=OUT/'定稿'; TIER=dict(淡=.80,正=1.)      # 推荐「正」
SCR=dict(飞船=(ship_screen,6),上街=(town_screen,6),地下=(cellar_screen,3))
NAMES='天 远山 沙尘和牛车 远坡 光晕_叠亮 近坡 主层 前景'.split()
def make(n,k=1.): f,i=SCR[n]; L,at=f(); return finish(L,at,k,i,(lambda: cellar_screen.im) if n=='地下' else octo_lit),L,at
def layers():
    """飞船那屏的分层。6_主层.png 里有章鱼（和旧的格式一样）；6_主层_没有章鱼.png 给能走的场景用。"""
    R,L,at=make('飞船'); D=OUT/'分层/定稿'; D.mkdir(parents=True,exist_ok=True); info=[]
    for i,(l,k) in enumerate(zip(R,NAMES)): assert set(np.unique(l.a[...,3]))<={0,255},k; f=f'{i}_{k}.png'; Image.fromarray(l.a).save(D/f); info.append(dict(文件=f,速度=l.v,叠亮=bool(getattr(l,'add',False))))
    Image.fromarray(near(who=False).a).save(D/'6_主层_没有章鱼.png'); Image.fromarray(octo_lit()).save(D/'章鱼_逆光.png'); [Image.fromarray(near(who=False,part=q).a).save(D/f'主层_{n}.png') for n,q in(('地_晒','晒'),('地_影','影'),('东西','东西'))]; Image.fromarray(np.round(near.S*255).astype(np.uint8)).save(D/'主层_影_浓淡.png'); (D/'层.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)); P=[]
    for d in(-480,0,480):
        p=flat(R,d); P.append(p); o=np.zeros((H,480,3),int)
        for q in info: im=np.array(Image.open(D/q['文件'])).astype(int); x=int(round(q['速度']*(480+d))); c=im[:,x:x+480]; m=c[...,3]>0; o=np.where(m[...,None],np.minimum(o+c[...,:3],255) if q['叠亮'] else c[...,:3],o)
        print(d,'分层叠回去和成品差',int(np.abs(o-p.astype(int)).max()))
    save(np.concatenate(P,1),FIN/'飞船_左中右三屏.png')
def sheet():
    I=lambda p: Image.open(OUT/p).convert('RGB'); G_=[('上一版乙',I('乙.png')),('定稿 飞船 正（推荐）',I('定稿/飞船_正.png')),('定稿 飞船 淡',I('定稿/飞船_淡.png')),('上一版上街',I('上街/上街_甲.png')),('定稿 上街 正（推荐）',I('定稿/上街_正.png')),('定稿 上街 淡',I('定稿/上街_淡.png'))]
    W=Image.new('RGB',(2920,1560),(34,22,24)); d=ImageDraw.Draw(W); ft=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',26)
    for i,(t,a) in enumerate(G_): x,y=10+i%3*970,i//3*590; d.text((x,y+7),t,font=ft,fill=(240,226,206)); W.paste(a.resize((960,540),0),(x,y+44))
    for i,(t,a) in enumerate([G_[0],G_[1],G_[3],G_[4],('地下',I('定稿/地下.png'))]): x=10+i*580; d.text((x,1187),t.replace('（推荐）','')+' 缩到 160×90',font=ft,fill=(240,226,206)); W.paste(a.resize((160,90),Image.BOX).resize((560,315),0),(x,1230))
    W.save(FIN/'对照.png')
def before():
    """改前改后并排：左改前，右改后。"""
    O=FIN/'改前'; I=lambda p: Image.open(p).convert('RGB'); ft=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',24); W=Image.new('RGB',(1950,1990),(34,22,24)); d=ImageDraw.Draw(W); y=0
    for t,f,b,k in(('影子：飞船那屏','飞船_正.png',(0,0,480,270),2),('影子：装车台','飞船_左中右三屏.png',(1040,140,1360,270),3),('碎白线：上街那屏','上街_正.png',(190,150,430,240),4)):
        for i,(n,p) in enumerate((('改前',O/f),('改后',FIN/f))): d.text((10+i*970,y+8),t+'，'+n,font=ft,fill=(240,226,206)); c=I(p).crop(b); W.paste(c.resize((c.width*k,c.height*k),0),(10+i*970,y+42))
        y+=42+(b[3]-b[1])*k+12
    W.crop((0,0,1950,y)).save(O/'改前改后.png')
def dump():
    """打印说明里要用的色号。"""
    hx=lambda c: '#%02x%02x%02x'%tuple(int(v) for v in np.round(c)[:3])
    for n,P in(('天',SKY),('地',G),('空气',AIR),('亮边 RIM,RIM2,GLOW',[RIM,RIM2,GLOW])): print(n,' '.join(hx(c) for c in P))
    for t,a in(('近处',.0),('近坡',.05),('远坡',.15),('远山',.45)):
        T=table(a)
        for b,k in enumerate('粉 橙 米 砖红 黄 灰玫瑰'.split()): print(t,k,' '.join(hx(c) for c in T[b]))
if __name__=='__main__':
    FIN.mkdir(parents=True,exist_ok=True); w=sys.argv[1:] or ['飞船','上街','地下','分层','对照','改前改后']
    for n in w:
        if n in SCR:
            for t,k in (TIER if n!='地下' else dict(正=1.)).items(): a=flat(make(n,k)[0]); f=n if n=='地下' else f'{n}_{t}'; save(a,FIN/f'{f}.png'); save(a,FIN/f'{f}_4倍.png',4); nums(f,a)
        else: dict(分层=layers,对照=sheet,改前改后=before,色号=dump)[n]()
