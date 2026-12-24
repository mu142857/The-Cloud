from 底子 import *
WX=150; SX,SY=322,126      # 太阳在屏幕上的位置（钉在屏幕上）
G=ramp([(.47,.062,232),(.55,.055,226),(.64,.040,215),(.73,.030,170),(.81,.050,95),(.87,.085,84),(.92,.095,85),(.96,.06,93),(.985,.025,98)],18)
# 剪影：从最暗的梅子色到被光吃掉的橙
D=ramp([(.155,.04,318),(.20,.052,335),(.27,.07,355),(.37,.095,20),(.49,.12,38),(.62,.13,52),(.75,.125,64),(.87,.10,78),(.95,.06,90)],17)
def glow(X,Y,rx=1.0,ry=1.25): return np.hypot((X-SX)*rx,(Y-SY)*ry)
def sky():
    s=Lay(0); X,Y=s.grid(); w=W0
    d=glow(X,Y)+(fbm(w,H,70,16,3)-.5)*34; v=.955-np.clip((d-14)/330,0,1)**.74*.955
    # 一道道薄云：身子暗一档，朝太阳的下沿亮
    n=fbm(w,H,95,6.5,8,4)+(noise(w,H,200,40,9)-.5)*.35; th=.60; c=(n>th)&(Y<150); body=np.clip((n-th)*5,0,.13)
    dn=shift(c,0,-1,False); low=c&~dn; low2=c&~shift(c,0,-2,False)
    v=v-np.where(c,body+.02,0)+np.where(low,.17,0)+np.where(low2&~low,.09,0)
    i=clean(tone(np.clip(v,0,.999),18),2); s.idx(Y>=0,i,G)
    m=np.hypot(X-SX,Y-SY)<15.5; s.put(m,(255,253,240)); return s
def sil(l,m,k,near=.0,R=150,noise_amp=.10,seed=5,top=.0):
    """剪影：k 是底色在 D 里的位置 0..1；离太阳越近越被光吃掉（near）。top：受光的顶边。"""
    X,Y=l.grid(); v=k+near*np.exp(-glow(X,Y,1,.8)/R)+(fbm(l.w,l.h,34,6,seed)-.5)*noise_amp
    e=m&~shift(m,0,1,False); v=v+np.where(e,top*np.exp(-np.abs(X-SX)/260),0); l.idx(m,clean(tone(np.clip(v,0,.999),17),1,m),D)
def far():
    l=Lay(.08); X,Y=l.grid(); A=ramp([(.50,.045,245),(.57,.04,250),(.65,.025,290),(.74,.05,60),(.84,.08,76),(.92,.07,86)],11)
    for x0,x1,top,sd in [(-120,64,112,21),(66,130,148,22),(168,204,164,25),(408,540,128,27),(536,590,150,28)]:
        m,v=mesa(l,x0,x1,186,top,sd,light=1 if x1<SX else -1); q=.10+.62*np.exp(-glow(X,Y,1,.8)/150)+(v-.5)*.24+np.clip((Y-150)/36,0,1)*.22; l.idx(m,clean(tone(np.clip(q,0,.999),11),1,m),A)
    m=Y>=184+(noise(l.w,1,50,9,5)[0]-.5)*2; q=.90-np.abs(X-SX)/800-(Y-184)*.02+(noise(l.w,H,70,2.4,6)-.5)*.12; l.idx(m,clean(tone(np.clip(q,0,.99),11)),A); return l
def dust():
    """牛车队扬起来的沙尘，被太阳从后面照透。"""
    l=Lay(.22); X,Y=l.grid(); r=np.random.RandomState(4)
    top=lambda x:curve(x-l.off,[(-150,199),(124,198),(150,184),(196,172),(262,150),(330,146),(400,150),(470,158),(560,176),(700,190),(900,199)])+(line1(len(x),26,3)-.5)*12
    base=lambda x:np.full(len(x),204.)
    m,v=cumulus(l.w,H,top,base,seed=21,light=(-.2,-.9,.3),R=(10,24),dens=1.0,kids=5,dark=30,warp=5,mix=.6)
    m=despeck(despeck(m,4),4); A=ramp([(.60,.10,48),(.70,.105,58),(.79,.10,70),(.87,.085,80),(.93,.06,90),(.97,.035,96)],10)
    q=.18+.52*np.exp(-glow(X,Y,1,1)/130)+(v-.45)*.42-np.clip((Y-178)/40,0,1)*.2; l.idx(m,clean(tone(np.clip(q,0,.97),10),3,m),A)
    c=195+(line1(l.w,60,7)-.5)*6; m=Y>=c[None]; sil(l,m,.40,.42,130,.16,8,.22)
    for n,x in (('一',92),('二',410),('三',-330),('一',590)):
        o=load(f'art/sand_town/背景/牛车{n}.png')[:,:52,:]; y=int(np.interp(x+26,X[0],c))-23; k=o[...,3]>127
        q=np.zeros(o.shape,np.uint8); q[k,:3]=D[3]; e=k&~shift(k,0,1,False); q[e,:3]=D[9]; q[k,3]=255; l.paste(q,x,y)
    return l
def ridgeA():
    l=Lay(.42); X,Y=l.grid(); c=curve(X[0],[(-500,190),(-160,196),(0,188),(110,196),(230,207),(330,211),(440,203),(520,196),(760,206),(1000,194)])+(line1(l.w,34,9)-.5)*7
    m=Y>=c[None]; sil(l,m,.25,.36,120,.14,12,.34)
    r=np.random.RandomState(5)
    for x,t,w,sd in((46,112,10,4),(82,150,7,5),(-250,96,12,6),(700,120,11,8),(650,158,8,9)):
        ft=np.interp(x,X[0],c)+4; hm,v=hoodoo(l,x,ft,t,w,sd,light=1); q=.27+.30*np.exp(-glow(X,Y,1,.8)/120)+(v-.5)*.16+np.clip((Y-150)/60,0,1)*.08; l.idx(hm,clean(tone(np.clip(q,0,.99),17),1,hm),D)
        e=hm&~shift(hm,-1,0,False); l.put(e&(x<SX),D[10]); e=hm&~shift(hm,1,0,False); l.put(e&(x>SX),D[10])
    return l
def ridgeB():
    l=Lay(.70); X,Y=l.grid(); c=curve(X[0],[(-800,206),(-200,196),(-40,186),(70,199),(170,212),(260,218),(420,216),(520,206),(640,199),(800,212),(1100,204)])+(line1(l.w,26,19)-.5)*6
    g=Tone(l.w,H); r=np.random.RandomState(7)
    for x in r.uniform(-330,1150,26): 
        y=np.interp(x,X[0],c); tuft(g,x+l.off,y+2,5,r.uniform(6,13),4,int(x)+500,w0=1.6)
    sil(l,g.M,.16,.20,100,0,3); m=Y>=c[None]; sil(l,m,.15,.24,110,.16,15,.42); return l
def near():
    l=Lay(1.0); X,Y=l.grid(); w=l.w; xs=X[0]; wl=walk(xs+WX); r=np.random.RandomState(3)
    c=wl-curve(xs,[(-480,8),(-200,4),(20,9),(110,3),(300,2),(400,8),(520,5),(960,6)])+(line1(w,15,14)-.5)*3
    m=Y>=c[None]; d=Y-wl[None]
    # 站在线上的东西
    ob=Lay(1.0); ship=load('art/cloud_town/ship_parked.png'); ob.paste(ship,264-WX,int(walk(330))+5-54)
    t=deadtree(1.06,light=(-.8,-.3)); im=np.zeros(t.T.shape+(4,),np.uint8); im[t.M]=255; tx,ty=540-WX-170,int(walk(540))-250; ob.paste(im,tx,ty)
    pf=platform(); ob.paste(pf,680-WX,int(280-405.2+224)); O=load('art/characters/octo/octo.png')[:,:96]; ox=312; oy=int(round(walk(ox+WX)))-60
    pil=[(-330,70,16,31),(-262,142,11,33)]
    PM=np.zeros((H,w),bool); PV=np.zeros((H,w))
    for cx,top,rw,sd in pil: hm,v=hoodoo(l,cx,walk(cx+WX)+4,top,rw,sd,light=1); PM|=hm; PV=np.where(hm,v,PV)
    # 影子从太阳那边扇开，往镜头这边拉长
    sh=ob.a[...,3]>0; sh|=PM; tmp=Lay(1.0); tmp.paste(O,ox-48,oy); sh|=tmp.a[...,3]>0
    rel=((X-SX+240)%480)-240; org=X-rel; dd=np.clip(d,0,80); xo=org+rel/(1+dd*.017); wob=(noise(w,H,11,2.6,41)-.5)*5
    sx_=np.clip((xo+wob+l.off).round().astype(int),0,w-1); sy_=np.clip((wl[sx_]-2-dd*1.2).round().astype(int),0,H-1); lit=~(sh[sy_,sx_]&(d>-2))
    # 贴地的光：坑坑洼洼，只有鼓起来的地方亮
    n=fbm(w,H,27,4.6,51,4); foc=np.exp(-np.abs(rel)/190)
    q=.17+foc*.43+(n-.5)*.58*(.45+foc)-np.clip(d,0,50)*.0050+np.where(np.abs(d-1)<2.2,.20*foc+.10,0)
    for off,sd in((12,3),(27,4)):
        p=wl+off+(line1(w,150,sd,2)-.5)*16; z=Y-p[None]; W=3.5+(line1(w,40,sd+9,2)-.5)*3; q=q+np.where((z>=0)&(z<W),-.17,0)+np.where((z>=W)&(z<W+2),.14*foc+.03,0)
    s=.07+(n-.5)*.16+foc*.05; ck,cv,cd=cracks(w,H,28,8,5,.55); q=np.where(ck&(d>9),q-.13,q)
    v=np.where(lit,q,np.minimum(q,s)); l.idx(m,clean(tone(np.clip(v,0,.93),17),2),D)
    # 陶片：几块翘着的，朝光那边亮一条
    for x in list(r.uniform(-460,940,26)):
        y=int(np.interp(x,xs,wl)+r.uniform(5,34)); L=r.randint(3,8); P=poly(w,H,[(x+l.off,y),(x+l.off+L*.5,y-r.randint(2,4)),(x+l.off+L,y-1),(x+l.off+L-1,y+2),(x+l.off+1,y+2)]); l.put(P,D[2]); e=P&~shift(P,0,1,False); l.put(e&lit,D[11])
    l.idx(PM,clean(tone(np.clip(.10+PV*.12,0,.99),17),1,PM),D); e=PM&~shift(PM,-1,0,False); l.put(e,D[11]); e2=shift(e,-1,0,False)&PM; l.put(e2,D[6])
    # 飞船：剪影，朝太阳的一侧（右、上）勾光
    a=relight(ship,lambda L:.07+L*.50,(.022,-.006),.7); k0=ship[...,3]>127; e=k0&~shift(k0,0,1,False); xx=np.arange(142)[None]/142; a[e,:3]=lab2rgb(rgb2lab(D[8][None])*(1-xx.T)+rgb2lab(D[14][None])*xx.T)[None].repeat(54,0)[e]
    e=k0&~shift(k0,-1,0,False); e[44:]=False; a[e,:3]=D[13]; l.paste(a,264-WX,int(walk(330))+5-54)
    b=relight(pf,lambda L:.06+L*.36,(.02,.0),.8); k1=pf[...,3]>127; e=k1&~shift(k1,0,1,False); b[e,:3]=D[10]; l.paste(b,680-WX,int(280-405.2+224))
    hs=house(); b=relight(hs,lambda L:.06+L*.36,(.02,.0),.8); k1=hs[...,3]>127; e=k1&~shift(k1,0,1,False); b[e,:3]=D[10]; l.paste(b,1050-WX,int(233-405.2+224))
    im=np.zeros(t.T.shape+(4,),np.uint8); im[t.M,:3]=D[clean(tone(np.clip(.03+t.T*.17,0,.99),17),1,t.M)][t.M]; im[t.M,3]=255
    TX,TY=np.meshgrid(np.arange(360)+tx,np.arange(270)+ty); e=t.M&~shift(t.M,1,0,False); g=np.exp(-glow(TX,TY)/95); im[e,:3]=D[np.clip((5+g*13).astype(int),0,16)][e]; e2=shift(e,1,0,False)&t.M&~e; im[e2,:3]=D[np.clip((2+g*9).astype(int),0,14)][e2]; l.paste(im,tx,ty)
    # 章鱼：压暗但还是红的，顶上和两边一圈光
    o=relight(O,lambda L:np.where(L>.8,L*.98,L*.86-.02),(.022,.012),1.08); k2=O[...,3]>127; e=k2&~shift(k2,0,1,False); e|=k2&~shift(k2,-1,0,False); e[52:]&=~shift(k2,0,1,False)[52:]; e2=shift(e,0,1,False)&k2&~e; o[e,:3]=D[14]; e2[40:]=False; o[e2,:3]=lab2rgb(np.array([.60,.13,.10])); l.paste(o,ox-48,oy)
    return l
def front():
    l=Lay(1.35); X,Y=l.grid(); F=D[:9]
    g=Tone(l.w,H)
    for x,n,h,s,sd in((24,15,64,20,3),(66,8,36,12,4),(-560,15,60,20,8),(900,16,62,22,9),(500,8,32,12,5)): tuft(g,l.off+x,272,n,h,s,sd,w0=4)
    l.put(g.M,D[1])
    c=curve(X[0],[(-700,262),(-300,274),(-60,244),(30,250),(130,268),(210,279),(400,279),(520,262),(700,276),(900,252),(1300,270)])+(line1(l.w,20,31)-.5)*5
    m=Y>=c[None]; v=.05+(fbm(l.w,H,30,4,33)-.5)*.10; l.idx(m,clean(tone(np.clip(v,0,.99),17)),D); return l
def halo():
    """钉在屏幕上的光晕，叠亮用，硬分档。"""
    l=Lay(0); l.add=True; X,Y=l.grid(); d=glow(X,Y,1,1.15)+(noise(W0,H,30,14,2)-.5)*10
    for R,c in((70,(10,7,2)),(44,(12,8,3))): m=(d<R)&(Y<212); l.a[m,:3]+=np.array(c,np.uint8); l.a[m,3]=255
    return l
def build(): return par([sky,far,dust,ridgeA,halo,ridgeB,near,front])
if __name__=='__main__':
    L=build(); a=flat(L); print(np.percentile(lum(a),[1,5,25,50,75,95,99]).round())
