from 底子 import *
WX=208   # 镜头居中时，屏幕 0 = 世界 208
CL=ramp([(.36,.055,275),(.45,.055,270),(.57,.047,262),(.70,.035,255),(.83,.022,240),(.94,.016,100),(.985,.012,98)],10)
# 晒到的地：越近越红、最亮处发白；影子里的地：紫褐
LIT=ramp([(.50,.115,38),(.62,.12,44),(.74,.10,54),(.85,.07,68),(.93,.045,82),(.97,.025,92)],9)
SHD=ramp([(.17,.04,325),(.24,.052,345),(.32,.066,5),(.40,.075,18),(.47,.08,26)],7)
AIR=(196,214,216); AIRS=(112,136,168)
def sky():
    s=Lay(0); X,Y=s.grid(); w=s.w
    v=np.clip((Y+(noise(w,H,90,7,3)-.5)*14+(X-240)*.035)/160,0,1)
    p=ramp([(.38,.085,242),(.51,.088,235),(.66,.072,226),(.80,.045,214),(.91,.03,120)],14); s.idx(Y>=0,clean(tone(v**1.1,14)),p); return s
def lid(seed=11,warp=3.4,mix=.6):
    s=Lay(.05); w=s.w; X=s.X()
    top=lambda x: curve(480-(x-s.off),[(-60,-40),(170,-60),(232,-28),(262,2),(300,20),(330,50),(356,58),(376,63),(392,71),(402,80),(407,87),(560,87)])
    base=lambda x: curve(480-(x-s.off),[(-60,112),(120,108),(300,101),(350,98),(376,93),(396,90),(407,88),(560,88)])
    m,v=cumulus(w,H,top,base,seed=seed,light=(-.5,-.8,.35),dark=44,warp=warp,mix=mix)
    v=v-np.clip((X-250)/230,0,1)[None]*.22; Y=np.arange(H)[:,None]; m&=~((v<.16)&(Y<top(X)[None]+7)); m=despeck(despeck(m,4),4)
    s.idx(m,clean(clean(tone(np.clip((box(v*m,1)/np.maximum(box(m*1.,1),.05)*.6+v*.4-.08)/.78,0,.999),10),3,m),2,m,2),CL); return s
def lid_long():
    """长云带，速度 .30：中间那屏和 lid() 一个像素不差，左边是一片空天，右边接上云尾。屏幕走一屏，云挪 144。"""
    s=Lay(.30); X=s.X(); o=lid(); a0=int(s.off-o.off); Y=np.arange(H)[:,None]
    top=lambda x: curve(480-(x-s.off),[(-150,90),(-128,66),(-104,40),(-84,6),(-66,-30),(-40,-50),(170,-60),(232,-28),(262,2),(300,20),(330,50),(356,58),(376,63),(392,71),(402,80),(407,87),(560,87)])
    base=lambda x: curve(480-(x-s.off),[(-150,95),(-120,101),(-60,112),(120,108),(300,101),(350,98),(376,93),(396,90),(407,88),(560,88)])
    m,v=cumulus(s.w,H,top,base,seed=11,light=(-.5,-.8,.35),dark=44,warp=3.4,mix=.6); v=v-np.clip((X-250)/230,0,1)[None]*.22; m=despeck(despeck(m,4),4)
    h=(Y>top(np.arange(s.w))[None]+12)&(Y<base(np.arange(s.w))[None]-12)&~m&(X[None]>470); v=np.where(h,box(v*m,5)/np.maximum(box(m*1.,5),.05),v); m|=h
    q=np.clip((box(v*m,1)/np.maximum(box(m*1.,1),.05)*.6+v*.4-.08)/.78,0,.999)
    # 480～504 之间把旧云的明暗慢慢换成新的，接缝就看不出来
    P=CL.astype(int); idx=np.abs(o.a[...,None,:3].astype(int)-P[None,None]).sum(-1).argmin(-1); old=np.zeros((H,s.w)); om=np.zeros((H,s.w),bool); old[:,a0:a0+o.w]=(idx+.5)/10; om[:,a0:a0+o.w]=o.a[...,3]>0
    k=np.clip((X-480)/24,0,1)[None]; k=np.where(om,k,1); q=q*k+old*(1-k); m=np.where(X[None]<480,om,m)
    s.idx(m,clean(clean(tone(q,10),3,m),2,m,2),CL); s.a[:,a0:a0+int(480+o.off)]=o.a[:,:int(480+o.off)]; return s
def shade(l,y0,edge,seed,amp=10):
    """云影：右边。edge：每一行影子的边在哪。"""
    X,Y=l.grid(); e=np.interp(Y[:,0],*zip(*edge)); return X< e[:,None]+(fbm(l.w,l.h,26,5,seed)-.5)*amp*4
def patches(l,lst,seed):
    X,Y=l.grid(); m=np.zeros(X.shape,bool); n=(fbm(l.w,l.h,22,6,seed)-.5)*.9
    for x,y,a,b in lst: m|=((X-x)/a)**2+((Y-y)/b)**2+n<1
    return m
def far():
    l=Lay(.10); X,Y=l.grid(); FL=fade(ramp([(.58,.08,30),(.72,.08,45),(.86,.05,70),(.93,.03,85)],6),AIR,.45); FS=fade(ramp([(.30,.06,320),(.40,.065,340),(.50,.06,0)],6),AIRS,.55)
    for x0,x1,top,sd in [(-60,40,136,3),(150,196,140,5)]: m,v=mesa(l,x0,x1,153,top,sd); l.idx(m,clean(tone(v,6)),FL)
    for x0,x1,top,sd in [(300,520,104,8),(262,330,130,12)]: m,v=mesa(l,x0,x1,153,top,sd); l.idx(m,clean(tone(v,6)),FS)
    # 盐湖：全画面最亮的一条
    c=151+(noise(l.w,1,40,9,2)[0]-.5)*1.5; m=(Y>=c[None])&(Y<176); s=np.clip((Y-c[None])/14,0,.999); s=s+(noise(l.w,H,60,2.5,4)-.5)*.5
    l.idx(m,clean(tone(np.clip(s,0,.999),4)),np.array([(255,252,240),(250,243,226),(236,226,210),(226,206,188)],np.uint8))
    return l
def plainA():
    l=Lay(.24); X=l.X(); c=161+(line1(l.w,70,6)-.5)*7+curve(X,[(-400,2),(60,4),(330,-3),(900,0)])
    lit=shade(l,0,[(0,330),(150,330),(175,300),(200,250),(270,200)],7)|patches(l,[(560,168,70,5)],4)
    land(l,c,lit,fade(LIT,AIR,.30),fade(SHD,AIRS,.42),21,.66,70,3,.7,1.2,.004); return l
def plainB():
    l=Lay(.42); X=l.X(); c=curve(X,[(-600,176),(-120,182),(40,186),(190,181),(330,172),(480,166),(700,178),(1100,174)])+(line1(l.w,46,9)-.5)*7
    lit=shade(l,0,[(0,262),(165,262),(185,250),(205,215),(270,160)],8)|patches(l,[(620,186,90,7),(780,190,60,6)],5)
    land(l,c,lit,fade(LIT,AIR,.14),fade(SHD,AIRS,.22),31,.55,54,4,.75,1.6,.004); return l
def ridge():
    l=Lay(.70); X=l.X(); c=curve(X,[(-800,196),(-200,200),(0,206),(120,207),(250,202),(330,188),(420,180),(520,186),(700,200),(900,192),(1300,200)])+(line1(l.w,30,12)-.5)*6
    lit=shade(l,0,[(0,268),(190,268),(210,246),(270,200)],9,7)|patches(l,[(690,206,80,9)],6)
    land(l,c,lit,fade(LIT,AIR,.05),fade(SHD,AIRS,.07),41,.5,40,4,.8,1.8,.004); return l
def ground():
    l=Lay(1.0); w=l.w; X,Y=l.grid(); xs=X[0]; wl=walk(xs+WX)
    hump=curve(xs,[(-480,9),(-300,5),(-140,10),(20,6),(200,5),(250,7),(316,15),(400,12),(520,6),(760,9),(960,6)])
    c=wl-hump+(line1(w,17,14)-.5)*3
    lit=shade(l,0,[(0,300),(205,300),(224,288),(236,262),(244,200),(250,90),(262,-60),(270,-120)],10,7)|patches(l,[(716,222,96,13)],7)
    d=Y-wl[None]
    # 路面：踩白了的一条，两道车辙
    road=np.exp(-((d-2)/7)**2)*.28; ex=road-np.clip(d-8,0,60)*.007
    for off,sd in((11,3),(25,4)):
        p=wl+off+(line1(w,150,sd,2)-.5)*16; q=Y-p[None]; W=3.2+(line1(w,40,sd+9,2)-.5)*3; ex=ex+np.where((q>=0)&(q<W),-.30+.10*q/W,0)+np.where((q>=W)&(q<W+2),.16,0)
    m,v=land(l,c,lit,LIT,SHD,51,.60,44,4.5,.55,1.2,0,.18,extra=ex)
    # 裂开的干泥，只在晒到的那一片
    ck,cv,cd=cracks(w,H,30,9,5,.55); z=patches(l,[(120,250,120,13),(716,246,80,12)],15)&(d>7)
    ck&=z; l.a[ck&lit,:3]=LIT[2]; l.a[ck&~lit,:3]=SHD[1]
    # 埋着的旧路：树东边路面上露出一片石板
    for a,b,sd in((352,452,61),(-330,-250,62),(842,930,63)):
        st,ck,cv=paving(l,a,b,wl[int((a+b)/2+l.off)]+8,22,sd); ok=d>5
        for P,q in((LIT,lit),(SHD,~lit)):
            n=len(P); l.idx(st&ok&q,np.clip((n*.52+cv*n*.34).astype(int),0,n-1),P); l.put(ck&ok&q,P[1]); u=shift(ck,0,1,False)&st&ok&q; l.put(u,P[n-2])
    return l,lit
def place(l,lit):
    """飞船、枯树、装车台，按光重新上色。"""
    x0=264-WX; ship=load('art/cloud_town/ship_parked.png'); y=int(walk(330))+5-54
    X,Y=l.grid(); wl=walk(X[0]+WX)
    # 晌午的影子：短、贴着船底往右漏一点
    def cast(x,rx,ry,dy=1):
        yy=np.interp(x,X[0],wl)+dy; m=((X-x)/rx)**2+((Y-yy)/ry)**2+(noise(l.w,H,9,3,int(x)+999)-.5)*.35<1; m&=(l.a[...,3]>0); idx=clean(tone(np.clip(.35+(fbm(l.w,H,20,3,5)-.5)*.6,0,.99),7)); l.idx(m,idx,SHD)
    cast(x0+80,80,7,4)
    s=relight(ship,lambda L:.05+L*1.0,(.004,.0),1.15,rim=None)
    # 上沿晒亮：离轮廓顶边 1、2 像素
    m=s[...,3]>0; e1=m&~shift(m,0,1,False); e2=shift(e1,0,1,False)&m; s[e1,:3]=(240,230,204); s[e2,:3]=(140,150,142); e3=shift(e2,0,1,False)&m; s[e3,:3]=lab2rgb(rgb2lab(s[e3,:3])+np.array([.10,0,.01]))
    # 船底接到地面反光
    b1=m&~shift(m,0,-3,False)&~shift(m,0,-3,False); s[b1&~e1,:3]=(84,58,56)
    l.paste(s,x0,y)
    t=deadtree(1); T=ramp([(.13,.03,320),(.20,.04,340),(.30,.05,5),(.42,.055,25),(.58,.055,45)],7)
    im=np.zeros(t.T.shape+(4,),np.uint8); ti=clean(tone(t.T,7),1,t.M); ti[228:]=np.maximum(ti[228:],2); im[t.M,:3]=T[ti][t.M]; im[t.M,3]=255; e=t.M&~shift(t.M,1,0,False); e[:160]=False; e[236:]=False; im[e,:3]=(176,128,98); tx=540-WX; ty=int(walk(540)); l.paste(im,tx-170,ty-250)
    # 装车台、货、旗子：在影子里，只有豁口那一段晒着
    pf=platform(); x1,y1=680-WX,int(280-405.2+224); xs=np.arange(pf.shape[1])+x1; sun=np.abs(xs-700)<52+6*np.sin(xs/9)
    A=relight(pf,lambda L:-.02+L*1.07,(.012,.012),1.25); B=relight(pf,lambda L:-.02+L*.56,(.012,-.030),.75); l.paste(np.where(sun[None,:,None],A,B),x1,y1)
    l.paste(relight(house(),lambda L:-.02+L*.62,(.012,-.028),.8),1050-WX,int(233-405.2+224))
    # 西边的石柱
    for cx,top,rw,sd in((-372,84,17,3),(-306,150,12,6)):
        ft=walk(cx+WX)+4; cast(cx+26,46,6,2); m,v=hoodoo(l,cx,ft,top,rw,sd); l.idx(m,clean(tone(v,8),2,m),ramp([(.30,.07,10),(.44,.10,28),(.60,.11,42),(.78,.09,58),(.93,.05,80)],8))
    return l
def octo(l,sx,PAL=None):
    o=load('art/characters/octo/octo.png')[:,:96]; wy=int(round(walk(sx+WX))); X,Y=l.grid()
    m=((X-sx-4)/33)**2+((Y-wy-1)/4.2)**2<1; m&=l.a[...,3]>0; l.a[m,:3]=SHD[2]
    o=relight(o,lambda L:np.where(L>.8,L,np.clip(-.10+L*1.17,0,.93)),(.012,.012),1.15); l.paste(o,sx-48,wy-60); return l
def front():
    l=Lay(1.35); X,Y=l.grid(); F=ramp([(.15,.035,318),(.18,.04,328),(.22,.045,345),(.31,.055,5),(.42,.06,22)],6)
    c=curve(X[0],[(-700,262),(-300,268),(-60,256),(40,258),(130,274),(330,276),(430,262),(520,256),(700,272),(1000,262),(1300,270)])+(line1(l.w,22,31)-.5)*5
    g=Tone(l.w,H); tuft(g,l.off+96,268,26,34,16,4,w0=3); tuft(g,l.off+456,272,40,50,26,6,w0=3); tuft(g,l.off+820,268,30,48,18,9,w0=3); tuft(g,l.off-420,268,30,48,18,12,w0=3)
    l.idx(g.M,tone(g.T*.9,6),F)
    F2=ramp([(.15,.035,318),(.19,.045,332),(.23,.05,350),(.31,.06,10),(.40,.07,28),(.50,.07,40)],7)
    jar(l,8,184,104,42,-.20,F2,3,hole=(15,.40,12,.10),sun=(236,206,170))
    jar(l,1118,188,110,48,.24,F2,8,hole=(-12,.44,17,.075),sun=None)
    m=Y>=c[None]; v=.35+(fbm(l.w,H,30,4,33)-.5)*.6+np.where(Y-c[None]<2,.3,0); l.idx(m,clean(tone(np.clip(v,0,.99),6)),F)
    return l
def near():
    g,lit=ground(); place(g,lit); octo(g,246); return g
def build(): return par([sky,lid,far,plainA,plainB,ridge,near,front])
if __name__=='__main__':
    L=build(); a=flat(L); print(np.percentile(lum(a),[1,5,25,50,75,95,99]).round())
