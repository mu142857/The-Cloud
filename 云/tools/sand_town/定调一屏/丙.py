from 底子 import *
WX=540; SL=.52            # 光往右下走：每往下 1 格，往右 .52 格
I=ramp([(.155,.030,322),(.195,.040,335),(.245,.050,350),(.305,.060,8),(.375,.072,24),(.46,.085,37),(.58,.095,50),(.73,.09,64),(.87,.065,78),(.96,.03,90)],19)
OUTG=ramp([(.62,.11,42),(.72,.105,50),(.82,.08,64),(.91,.05,80),(.97,.025,92)],9)
YR=lambda x: np.where(x<470,92-(x-64)*.27,92-406*.27+(x-470)*.9)     # 棚顶那根斜梁
X0,X1=64,508
HOLE=(150,182)            # 棚顶破的那一处（屏幕 x）
def shaft(X,Y,a=0,b=0):
    y0=YR(np.array(sum(HOLE)/2)); q=X-(Y-y0)*SL; return (q>HOLE[0]-a)&(q<HOLE[1]+b)&(Y>y0-6)
SLIT=[(247,1.5),(318,3.0),(327,1.0),(431,1.9)]
def E(X,Y):
    """棚里有多亮：左边敞口漏进来的、光柱、草缝里漏的几条。"""
    e=.42*np.exp(-np.clip(X-X0,0,999)/105.)*np.clip((Y-60)/80,.25,1); e=e+shaft(X,Y)*.95
    y0=YR(X); q=X-(Y-40)*SL
    for a,b in SLIT: e=e+(np.abs(q-a)<b)*.40
    e=np.where((X<X0-6)|(X>X1+8),1.0,e); return e
def sky():
    l=Lay(0); X,Y=l.grid(); v=np.clip((Y+(noise(W0,H,100,8,3)-.5)*18-(X-100)*.02)/165,0,1); p=ramp([(.70,.07,228),(.78,.055,220),(.86,.038,208),(.93,.022,150),(.965,.02,95)],11); l.idx(Y>=0,clean(tone(v,11)),p); return l
def clouds():
    l=Lay(.04); xs=l.X(); p=ramp([(.74,.04,245),(.84,.028,235),(.93,.014,110),(.985,.012,95)],6)
    top=lambda x:curve(x-l.off,[(-60,72),(-20,50),(20,30),(66,40),(104,20),(150,52),(200,74),(560,76)])
    m,v=cumulus(l.w,H,top,lambda x:np.full(len(x),82.)-(x-l.off)*.03,seed=8,R=(9,20),dark=20,light=(-.6,-.75,.3)); m=despeck(m,4); l.idx(m,clean(tone(np.clip(v*1.15,0,.99),6),2,m),p); return l
def far():
    l=Lay(.12); X,Y=l.grid(); p=fade(ramp([(.62,.06,20),(.74,.06,40),(.88,.04,70),(.95,.02,85)],7),(214,226,224),.35)
    for a,b,t,sd in((-90,20,128,31),(196,330,120,32),(420,520,132,33)): m,v=mesa(l,a,b,168,t,sd); l.idx(m,clean(tone(v,7)),p)
    # 盐山
    P=[(56,168),(84,140),(100,126),(108,120),(118,127),(138,144),(150,150),(176,168)]; m=poly(l.w,H,[(x+l.off,y+np.sin(x)*1.2) for x,y in P]); r=X-108-(Y-120)*.25+(noise(l.w,H,10,14,4)-.5)*26
    l.idx(m,clean(np.where(r<0,3,np.where(r<16,1,0))+(noise(l.w,H,8,10,5)>.62)*1,2,m).clip(0,3),np.array([(206,214,224),(224,228,230),(242,242,234),(255,253,243)],np.uint8))
    m=Y>=166; l.idx(m,clean(tone(np.clip((Y-166)/14+(noise(l.w,H,60,2.5,4)-.5)*.6,0,.99),3)),np.array([(255,253,243),(250,243,226),(240,226,204)],np.uint8)); return l
def plain():
    l=Lay(.34); X,Y=l.grid(); c=176+(line1(l.w,60,6)-.5)*6; land(l,c,np.ones((H,l.w),bool),OUTG,OUTG,21,.74,60,3.4,.6,1.2,.003); return l
def ridge():
    l=Lay(.68); X,Y=l.grid(); c=curve(X[0],[(-800,204),(-200,196),(0,206),(120,198),(260,204),(420,198),(700,206),(1100,198)])+(line1(l.w,28,9)-.5)*5; land(l,c,np.ones((H,l.w),bool),OUTG,OUTG,33,.58,40,4,.7,1.8,.004); return l
def lit_im(im,x,y,lo=.46,hi=1.12,warm=(.012,.018),cool=(.012,-.014)):
    """按 E 给一张现成的图打光；E 分成 6 档，边是硬的。"""
    h,w=im.shape[:2]; X,Y=np.meshgrid(np.arange(w)+x,np.arange(h)+y); e=np.clip(np.round(E(X,Y)*6)/6,0,1)[...,None]; o=im.copy(); m=im[...,3]>127
    lab=rgb2lab(im[...,:3]); L=np.clip(lab[...,:1]*(lo+(hi-lo)*e)-.02*(1-e),.07,.96); ab=lab[...,1:]*(.65+.45*e)+np.array(cool)*(1-e)+np.array(warm)*e
    o[...,:3]=lab2rgb(np.concatenate([L,ab],-1)); o[~m]=0; o[m,3]=255; return o
def post(l,x,y0,y1,w,seed,lay=1.0,pal=None,amb=.15):
    X,Y=l.grid(); C=x+(noise(H,1,60,9,seed)[0][:,None]-.5)*5; u=(X-C)/(w/2); m=(np.abs(u)<1)&(Y>=y0)&(Y<y1); v=amb-u*.09+(noise(l.w,H,1.8,22,seed+1)-.5)*.12+np.clip(E(X,Y),0,1)*np.clip(.55-u*.5,0,1)*.62
    kn=((Y+seed*13)%61<2); v=v-kn*.05; l.idx(m,clean(tone(np.clip(v,0,.99),19),1,m),I if pal is None else pal); return m
def shed():
    l=Lay(1.0); X,Y=l.grid(); w=l.w; xs=X[0]; wl=walk(xs+WX); r=np.random.RandomState(5); e=np.clip(E(X,Y),0,1)
    inside=(X>X0)&(X<X1)
    # --- 后面一排草帘：左边卷得高，越往右放得越低
    P=[(84,147,116),(151,213,180),(215,262,171),(262,333,193),(337,421,214),(421,498,214)]
    for i,(a,b,yb) in enumerate(P):
        m=(X>=a+1)&(X<b-1.5+(noise(1,H,3,30,i+3)[:,:1]-.5)*2)&(Y>YR(X)-2)&(Y<yb); s=noise(w,H,34,1.7,40+i); sag=np.sin((X-a)/(b-a)*np.pi)*2.0
        v=.10+(s-.5)*.17+(noise(w,H,2.0,60,50+i)-.5)*.05+(noise(w,H,40,50,55+i)-.5)*.10
        # 光从帘子后头的缝里渗出来：细长的亮草缝，长短不一
        g=noise(w,H,26,1.35,60+i); v=v+np.clip((g-.72)*.5,0,.09)+np.clip(e-.05,0,1)*.17
        l.idx(m,clean(tone(np.clip(v,0,.99),19),1,m),I)
        for q in(a+(b-a)*.25,a+(b-a)*.76):   # 压帘子的两根竖绳
            k=m&(np.abs(X-q)<.6); l.put(k,I[1])
        if yb<200:   # 卷起来的那一卷
            k=(X>=a)&(X<b)&(np.abs(Y-yb-1)<4.6+np.sin(X/5)*.4); u=(Y-yb-1)/5; vv=.17-u*.10+(noise(w,H,13,1.2,80+i)-.5)*.12+.12*(u>.55)*.6; l.idx(k,clean(tone(np.clip(vv,0,.99),19),1,k),I)
            for q in(a+(b-a)*.25,a+(b-a)*.76): l.put(k&(np.abs(X-q)<1.1),I[7])
    # --- 码成山的罐子：靠右，前后两排，草垫着
    for row,(y,xs0) in enumerate([(203,[286,316,346,377,408,438,468]),(176,[300,331,361,392,423,453]),(149,[317,346,377,408,438]),(122,[332,362,392,424]),(96,[378,408])]):
        for k,x in enumerate(xs0):
            H0=r.uniform(29,33); b=r.uniform(13.2,15.2); q=pot(w,H,dict(h=H0,r=[(0,b*.55),(.05,b*.6),(.10,b*.46),(.15,b*.45),(.24,b*.72),(.45,b),(.66,b*.9),(1,b*.5)]),l.off+x,y-H0+1,r.uniform(-.05,.05),light=(-.85,-.35,.4),rings=.1,seed=int(x+y))
            f=.035+q.T**1.3*(.27+.10*np.exp(-(x-280)/70))+np.clip(e,0,1)*(q.T*.55); f=f+np.where((np.abs(q.V/H0-r.choice([.32,.4,.5]))<.03),.05,0); l.idx(q.M,clean(tone(np.clip(f,0,.99),19),1,q.M),I)
            ed=q.M&~shift(q.M,1,0,False)&(q.V/H0>.05); l.put(ed,I[8 if x<330 else 6 if x<390 else 5])
        # 垫草
        if row<4:
            m=(np.abs(Y-y-1-(noise(w,1,5,9,row+7)[0][None]-.5)*3)<1.6)&(X>min(xs0)-13)&(X<max(xs0)+13); l.idx(m,tone(np.clip(.16+(noise(w,H,4,1.2,row+90)-.5)*.2+e*.4,0,.99),19),I)
    # --- 台子、车、货（作者原有的，只换光）
    hs=house(); l.paste(relight(hs,lambda L:.02+L*.98,(.006,.012),1.15),1050-WX,int(233-405.2+224))
    # 地
    hump=curve(xs,[(-480,6),(-200,4),(40,6),(300,3),(620,6),(960,4)]); c=wl-hump+(line1(w,17,14)-.5)*2.4; g=(Y>=c[None]); d=Y-wl[None]; n=fbm(w,H,34,4.2,51,4)
    inn=(X>X0+(d+6)*1.1-8+(fbm(w,H,20,7,91)-.5)*16)&(X<X1+26+(d+6)*1.1+(fbm(w,H,20,7,92)-.5)*16)
    v=.17+(n-.5)*.26-np.clip(d,0,50)*.0020+np.where(np.abs(d)<2,.05,0)+.20*np.exp(-np.clip(X-X0,0,999)/60.)
    for off,sd in((12,3),(27,4)):
        p=wl+off+(line1(w,150,sd,2)-.5)*14; z=Y-p[None]; W=3.4+(line1(w,40,sd+9,2)-.5)*3; v=v+np.where((z>=0)&(z<W),-.10,0)+np.where((z>=W)&(z<W+1.8),.10*np.exp(-np.clip(X-X0,0,999)/260.),0)
    # 光柱落地的那一块：一滩扁的亮
    cx=sum(HOLE)/2+(224-float(YR(np.array(166.))))*SL; wob=(fbm(w,H,9,4,95)-.5); pool=((X-cx-2-d*.30)/39)**2+((d-6)/14)**2+wob*1.5<1; v=np.where(pool,.86+(n-.5)*.42-np.abs(X-cx-4-d*.4)*.004,v)
    for a,b in SLIT:
        x0=a+(224-40)*SL; k=((X-x0-d*.3)/(b*3.2))**2+((d-4)/3.2)**2<1; v=np.where(k&inn,v+.30,v)
    m=g&inn; l.idx(m,clean(tone(np.clip(v,0,.99),19),2),I)
    vo=.60+(n-.5)*.5-np.clip(d,0,60)*.004+np.where(np.abs(d-1)<3,.14,0); ck,cv,cd=cracks(w,H,28,8,5,.55); vo=np.where(ck&(d>9),vo-.3,vo); l.idx(g&~inn,clean(tone(np.clip(vo,0,.99),9),1),OUTG)
    # 棚里地上：碎草和陶片，越靠亮处越看得清
    g2=Tone(w,H); r2=np.random.RandomState(12)
    for i in range(46):
        x=r2.uniform(100,500) if i%3 else r2.uniform(150,330); y=float(np.interp(x,xs,wl))+r2.uniform(5,40); L=r2.uniform(3,8); g2.limb([(x+l.off,y),(x+l.off+L*.5,y-r2.uniform(0,1.6)),(x+l.off+L,y+r2.uniform(-1,1))],1.5,1,lo=.5,hi=.9)
    near_=np.exp(-np.abs(X-235)/70)*.30+np.exp(-np.clip(X-X0,0,999)/70)*.20; k=g2.M&inn; l.idx(k,tone(np.clip(np.where(pool,.50,.26+near_),0,.99),19),I)
    for x,dy,L in((122,14,8),(168,25,10),(186,31,6),(306,17,9),(331,30,7),(352,12,6)):
        y=int(np.interp(x,xs,wl)+dy); P=poly(w,H,[(x+l.off,y),(x+l.off+L*.75,y-2),(x+l.off+L,y),(x+l.off+L*.7,y+2),(x+l.off+L*.2,y+2)]); l.put(P,I[8]); l.put(P&~shift(P,0,-1,False),I[3])
    # 飞船、树：在棚子外头的太阳里
    ship=load('art/cloud_town/ship_parked.png'); s=relight(ship,lambda L:.05+L,(.004,0),1.15); k=s[...,3]>0; e1=k&~shift(k,0,1,False); s[e1,:3]=(240,230,204); sx=264-WX; q=((X-sx-84)/84)**2+((Y-walk(330)-4)/6)**2<1; l.put(q&g,I[5]); l.paste(s,sx,int(walk(330))+5-54)
    t=deadtree(1); T=ramp([(.24,.05,350),(.36,.06,15),(.50,.065,38),(.66,.06,55),(.84,.045,75)],8); im=np.zeros(t.T.shape+(4,),np.uint8); ti=clean(tone(t.T,8),1,t.M); ti[228:]=np.maximum(ti[228:],2); im[t.M,:3]=T[ti][t.M]; im[t.M,3]=255; tx=540-WX; q=((X-tx-24)/40)**2+((d-3)/5)**2<1; l.put(q&g&~inn,OUTG[0]); l.paste(im,tx-170,int(walk(540))-250)
    pf=platform(flags=False); l.paste(lit_im(pf,680-WX,int(280-405.2+224)),680-WX,int(280-405.2+224))
    return l,wl
def roof(l):
    X,Y=l.grid(); w=l.w; yr=YR(X); r=np.random.RandomState(8)
    m1=(X>X0-16)&(X<X1+18)
    th=15+(noise(w,1,23,9,3)[0]-.5)*5; hole=(X>HOLE[0]+(noise(w,H,3,3,5)-.5)*8-2)&(X<HOLE[1]+(noise(w,H,3,3,6)-.5)*8-6)
    m=m1&(Y>yr-th[None])&(Y<yr+1)&~hole; p=(yr-Y)/th[None]
    st=noise(w,H,2.0,7,11)*.5+noise(w,H,26,2.2,12)*.5; v=.10+p*.55+(st-.5)*.45; v=np.where(p>.86,v+.14,v); l.idx(m,clean(tone(np.clip(v,0,.93),19),1,m),I)
    # 檐口垂下来的草
    g=Tone(w,H)
    for x in np.arange(X0-14,X1+16,2.3):
        if HOLE[0]-3<x<HOLE[1]-3: continue
        L=r.uniform(4,13)*(1.5 if r.rand()<.12 else 1); y=float(YR(np.array(x))); g.limb([(x+l.off,y-1),(x+l.off+r.normal(0,1),y+L*.5),(x+l.off+r.normal(0,2),y+L)],2.4,1,lo=.0,hi=.5)
    l.idx(g.M,tone(np.clip(.05+g.T*.18,0,.99),19),I)
    # 破口边上翘着的草
    g=Tone(w,H)
    for i in range(16): 
        s=i%2; x=(HOLE[0] if s==0 else HOLE[1]-4)+r.uniform(-2,2); y=float(YR(np.array(x)))-r.uniform(0,14); g.limb([(x+l.off,y),(x+l.off+(4 if s==0 else -4),y+3),(x+l.off+(8 if s==0 else -7)*r.uniform(.5,1.2),y+r.uniform(4,12))],1.6,1,lo=.3,hi=1)
    l.idx(g.M,tone(np.clip(.25+g.T*.6,0,.99),19),I)
    # 斜梁
    b=(Y>yr-1)&(Y<yr+5.5)&m1; u=(yr+2-Y)/3.4; v=.14+u*.07+(noise(w,H,24,1.6,21)-.5)*.10+np.clip(E(X,Y)-.1,0,1)*.28; l.idx(b,clean(tone(np.clip(v,0,.99),19),1,b),I)
    # 柱子
    for x,ww,sd in((X0+16,8,2),(258,8,3),(424,9,4),(X1-6,9,5)): post(l,x,YR(np.array(x))+2,np.interp(x,X[0],walk(X[0]+WX))+4,ww,sd)
def near():
    l,wl=shed(); roof(l); X,Y=l.grid(); cx=sum(HOLE)/2+(212-float(YR(np.array(166.))))*SL; ox=int(cx)+2; wy=int(round(np.interp(ox,X[0],wl))); near.ox=ox
    q=((X-ox-6)/33)**2+((Y-wy-1)/4)**2<1; l.put(q&(l.a[...,3]>0)&(Y>wy-3),I[5])
    # 光柱：落在章鱼身后的那层尘
    o=load('art/characters/octo/octo.png')[:,:96]; h,w=o.shape[:2]; gx,gy=np.meshgrid(np.arange(w)+ox-48,np.arange(h)+wy-60); e=shaft(gx,gy,2,6)
    A=relight(o,lambda L:np.where(L>.8,L,np.clip(-.09+L*1.20,0,.93)),(.012,.016),1.12); B=relight(o,lambda L:np.where(L>.8,L*.9,L*.70),(.01,-.004),.95); im=np.where(e[...,None],A,B).astype(np.uint8)
    k=o[...,3]>127; t1=k&~shift(k,0,1,False)&e; im[t1,:3]=(255,206,150); l.paste(im,ox-48,wy-60); return l
def beam():
    """光柱：叠亮的一层，两档，硬边；跟着棚子走（速度 1）。"""
    l=Lay(1.0); l.add=True; X,Y=l.grid(); y0=float(YR(np.array(166.))); n=(noise(l.w,H,60,22,5)-.5); q=X-(Y-y0)*SL; ok=(Y>y0-12)&(Y<walk(X+WX)+4)
    m=ok&(q>HOLE[0]-1)&(q<HOLE[1]-3); l.a[m,:3]+=np.array((30,23,13),np.uint8); l.a[m,3]=255
    m=ok&(q>HOLE[0]+5+n*8)&(q<HOLE[0]+17+n*12); l.a[m,:3]+=np.array((20,15,9),np.uint8); l.a[m,3]=255
    for a,b in SLIT:
        z=X-(Y-40)*SL; m=(np.abs(z-a)<b)&(Y>YR(X)+4)&(Y<205); l.a[m,:3]+=np.array((13,9,6),np.uint8); l.a[m,3]=255
    r=np.random.RandomState(3)
    for i in range(34):
        y=r.uniform(y0+14,214); x=HOLE[0]+(y-y0)*SL+r.uniform(1,HOLE[1]-HOLE[0]-5); xi,yi=int(x+l.off),int(y); s=1 if r.rand()<.8 else 2; l.a[yi:yi+s,xi:xi+s,:3]=(96,82,58)
    return l
def front():
    l=Lay(1.35); X,Y=l.grid(); r=np.random.RandomState(3)
    c=curve(X[0],[(-700,266),(-300,276),(-40,262),(60,264),(150,278),(330,279),(430,262),(520,252),(700,276),(1000,262),(1300,270)])+(line1(l.w,22,31)-.5)*4
    F=I[:9]
    jar(l,455,146,136,54,.10,F,4,lo=-.08,gain=.86,n=9,sun=I[7]); jar(l,386,208,74,30,-.12,F,6,lo=-.04,gain=.78,n=9,sun=I[7])
    jar(l,-620,186,110,46,.16,F,7,lo=-.08,gain=.7,hole=(10,.42,13,.1)); jar(l,1150,176,118,48,-.16,F,9,lo=-.08,gain=.7)
    m=Y>=c[None]; v=.03+(fbm(l.w,H,30,4,33)-.5)*.10; l.idx(m,clean(tone(np.clip(v,0,.99),19)),I)
    g=Tone(l.w,H); tuft(g,l.off+20,274,24,30,18,4,w0=3); tuft(g,l.off-330,274,30,44,20,5,w0=3); tuft(g,l.off+800,274,30,44,20,8,w0=3); l.idx(g.M,tone(g.T*.24,19),I); return l
def build(): return par([sky,clouds,far,plain,ridge,near,beam,front])
if __name__=='__main__':
    L=build(); a=flat(L); print(np.percentile(lum(a),[1,5,25,50,75,95,99]).round())
