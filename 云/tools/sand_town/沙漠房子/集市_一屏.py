"""集市最挤的一屏（西半条街，下午）：先定主次，过了再往下画。坐标用 集市.json 那一套，屏幕左上角 (8790,558)。
主角：卖罐子的那个条纹棚。太阳就在它背后，只有它有鲜颜色、亮边和密的货。
配角：布庄二楼窗口垂下来的一幅长布。
别的：布庄一整面墙；晾布架合成两大幅素布，货是一堆剪影；后排房子和大篷布贴着天色；桥身两三块明暗。
python 集市_一屏.py <出图文件夹> [章鱼x]"""
from 厚 import *; from PIL import Image as _I, ImageFilter; from 细_暗渠 import 压平; from 细_布和罐 import 幅
CX,CY=8790,558; 日=(8940,658); _dk=[(8630,778.8),(8942,766.3),(9000,764),(9150,758),(9284,753.3),(9330,751.6)]
街=lambda x: np.interp(x,*zip(*_dk))
def new(seed,base=.40,foot=764,x0=CX-20,y0=CY-10,x1=CX+500,y1=CY+280,bounce=.10,reach=26): return 厚(x0,y0,x1,y1,seed,base,bounce,reach,foot)
def 透(h,m,a=.16,r=46): d=np.hypot(h.X-日[0],h.Y-日[1]); h.dv(m,np.floor(a*np.exp(-np.clip(d-34,0,999)/r)*22)/22)            # 太阳在布后头，近的地方透亮
def 大布(h,上,下,k,v,褶=4,深=.05,seed=0,光=.12):
    """一大片布：上沿、下沿各一条折线（平滑过）。里头只有几道宽褶，两三档明暗。"""
    X,Y=h.X,h.Y; xs=X[0]; f=lambda P: np.interp(xs,np.linspace(P[0][0],P[-1][0],200),np.interp(np.linspace(P[0][0],P[-1][0],200),*zip(*P))); sm=lambda a: np.convolve(np.pad(a,6,'edge'),np.ones(13)/13,'valid')
    x0,x1=上[0][0],上[-1][0]; T=sm(f(上)); B=sm(f(下)); u=(xs-x0)/(x1-x0); m=(X>=x0)&(X<=x1)&(Y>=T[None])&(Y<=B[None]); t=np.clip((Y-T[None])/np.maximum(B-T,1)[None],0,1); g=np.random.RandomState(seed); e=np.sort(g.uniform(.06,.94,褶))
    V=np.full(X.shape,v); s_=1
    for a in e: V=V+s_*深*(u[None]+(t-.5)*g.uniform(-.05,.05)>a); s_=-s_
    V=V-.05*(t<.16+.10*(h.ns(20,4)-.5)); h.put(m,k,V,False,True); 透(h,m,光); h.dv(m&~shift(m,0,-1,False),-.07); return m
def 剪影(h,x0,x1,yb,H,k,v,seed=0,形='卷'):
    """一堆货，合成一个轮廓：里头只差一点点。"""
    g=np.random.RandomState(seed); x=x0; A=np.zeros_like(h.M)
    while x<x1-4:
        w=g.randint(8,15); hh=H*g.uniform(.55,1.)
        q=h.box(x,yb-hh,min(x+w-1,x1),yb)&~h.box(x,yb-hh,x,yb-hh)&~h.box(x+w-1,yb-hh,x+w-1,yb-hh) if 形=='卷' else h.ell(x+w/2,yb-hh*.45,w*.62,hh*.5)|h.box(x+w*.3,yb-hh,x+w*.7,yb-hh*.6); h.put(q&~A,k,v+g.uniform(-.025,.025),True,True); A|=q; x+=w-1
    A&=h.Y<=yb; h.dv(A&~shift(A,0,1,False),.06); return A
def 布卷(h,L,v):
    """码着的布卷，看见的是卷头：圆的，中间一圈淡淡的螺纹。"""
    for x,y,rr,k in L: x,y=x+.5,y+.5; q=h.ell(x,y,rr+.35,rr*.9+.35); h.put(q,k,v+(x%3-1)*.012,True,True); d=np.hypot(h.X-x,(h.Y-y)/.9); h.dv(q&(np.abs(d-rr*.52)<.7),-.05); h.dv(q&~shift(q,0,1,False),.10); h.dv(q&(h.Y>y+rr*.45),-.05)
def 罐(h,x,yb,w,H,k,v,neck=.55,亮=.30):
    """主角的货：一只只看得清，暗的身子，朝太阳那边一道亮边。"""
    t=(yb+.5-h.Y)/H; hw=w/2*np.interp(t,[0,.10,.35,.62,.80,.88,1],[.52,.68,.97,1.,.72,neck,neck+.14]); m=(t>=0)&(t<=1)&(np.abs(h.X-x)<=hw); sd=1 if 日[0]>x else -1; h.put(m,k,v+(h.ns(7,3)-.5)*.05-.06*sd*(x-h.X)/(w/2),True,True)
    r=m&~shift(m,-sd,0,False)&(t>.30); h.dv(r,亮); h.dv(m&~shift(m,0,1,False),亮*.9); h.dv(m&(np.abs(t-.86)<.05),-.07); return m
# ================================================================ 各层
def 后排():
    """最后一排：贴着天色的几层剪影，高高低低，里头只有一两个淡窗洞。"""
    h=new(11,.80); X,Y=h.X,h.Y
    for p,k,v in(([(8766,628),(8786,626),(8787,641),(8812,643),(8813,662),(8840,664),(8842,800),(8766,800)],'布粉',.63),([(9196,612),(9203,612),(9204,592),(9238,590),(9239,611),(9258,613),(9259,634),(9302,632),(9302,800),(9196,800)],'布粉',.64),([(9096,618),(9128,616),(9129,634),(9166,637),(9167,654),(9216,652),(9216,800),(9096,800)],'布粉',.57)):
        q=h.poly(p); q=shift(q,0,0,False)&~((~shift(q,0,3,False))&(h.ns(9,4)>.62)); h.put(q,k,v+.10*np.clip((Y-640)/110,0,1),False,True); xs=[a for a,_ in p]; h.dv(q&(X>max(xs)-(max(xs)-min(xs))*.36+h.ly(30)*10),-.04)
    for x,y,w in((9218,604,4),(9112,634,4),(8776,642,4)): h.dv(h.拱(x,y+8,w+1,9,rd=.4),-.07)
    return h
def 后摊():
    """后头那排摊子合成一整块：一条起伏的棚顶线，底下一片暗，不画东西。"""
    h=new(13,.5); X,Y=h.X,h.Y; xs=X[0]; 杆=[(8760,700),(8806,694),(8836,704),(8952,698),(9096,690),(9126,686),(9178,700),(9214,688),(9258,696),(9310,684)]; T=np.zeros(h.w)
    for (x0,y0),(x1,y1) in zip(杆,杆[1:]): u=(xs-x0)/(x1-x0); q=(u>=0)&(u<=1); T[q]=(y0+(y1-y0)*u+4*u*(1-u)*min(7+(x1-x0)*.12,16))[q]
    m=(Y>=T[None])&(Y<=街(X)+1); h.put(m,'粉',.36,False,True); b=m&(Y<T[None]+11+h.lx(18)[None]*8); h.put(b,'布粉',.42,False,True); h.dv(m&~b&(Y<T[None]+34+h.lx(30)[None]*10),-.06); [h.dv(h.box(x-1,y,x+1,800)&m,-.05) for x,y in 杆]; return h
def 大篷():
    """后头高高拉起来的一大片篷布，从布庄屋顶兜到右边的高杆。最大的一道起伏。"""
    h=new(12,.6); [h.杆([(9262,590),(9264,680),(9262,756)],'木',.34,3)]
    m=大布(h,[(9086,632),(9116,642),(9160,653),(9204,644),(9240,618),(9263,594)],[(9086,644),(9112,680),(9150,706),(9190,704),(9226,676),(9252,636),(9263,606)],'米',.70,0,.0,3,.05); X,Y=h.X,h.Y; u=(X-9086)/177
    for a,b,d in((.16,.10,-.05),(.40,.02,.05),(.66,-.10,-.06),(.84,-.12,.04)): h.dv(m&(u+b*(Y-650)/40+h.ly(24)*.05>a),d)          # 褶子从两头的角上放出来
    h.dv(m&(Y>np.interp(X,[9086,9150,9190,9263],[668,694,692,602])+h.lx(20)[None]*5),-.05); return h
def 布庄():
    F=764; h=new(21,.36,F); X,Y=h.X,h.Y; m,_=h.体(8960,9101,631,772,'米',bat=(1,1),wob=.8,base=.335,tex=.15,patch=0,top=[(8960,630),(9101,630)],rnd=1); 压平(h,m,.28,14); h.dv(m&(X>9052+h.ly(40)*22+(Y-630)*.12),-.05)
    h.泥檐(8955,9105,630,5,2,'米'); h.檐影(8961,9100,637,7,.07)
    for x in(8984,9038): W=h.拱(x,684,20,30,rd=.18); g=h.窗(W,4,k='粉',sill=False); h.V[W]=np.minimum(h.V[W],.30); h.put(g&(np.round(X)==x-1),'木',.24)
    q=h.box(9080,650,9090,664); h.dv(q,-.09)                                    # 一个小透气窗
    # 楼下敞开的铺面：一整块暗，里头一排布卷只看得见轮廓
    o=h.box(8976,718,9042,749); h.put(o,'洞',.14,True,True); 剪影(h,8979,9040,748,20,'粉',.20,4); h.过梁(8972,9046,714,4,.30); h.平台(8973,9045,749,4,'木',.0); h.dv(h.box(8974,753,9044,762)&h.M,-.04)
    h.木门(9070,F-3,28,57,v=.30,ajar=0,seed=1,t=4,plank=9); h.过梁(9052,9088,700,3,.30); 布卷(h,((9067,623,7,'米'),(9054,623,7,'布粉'),(9061,613,6.5,'米')),.36); h.cut(Y>街(X)+1); return h
def 长布():
    """配角：二楼窗口垂下来的一幅，压过铺面的一角。"""
    h=new(22,.5); h.杆([(9017,679),(9058,679)],'木',.34,2); [h.dv(h.box(x,678,x+1,681),.10) for x in(9017,9057)]; q=幅(h,9020,9055,680,54,'米',.60,3,5,2,5,0,0,None,2,.6); 透(h,q,.05); return h
def 晾架():
    h=new(23,.4); [h.杆([(x,656),(x+d,700),(x,int(街(x)))],'木',.28,3) for x,d in((9135,1),(9238,-1))]
    g=int(街(9210)); 布卷(h,((9190,g-6,7,'粉'),(9203,g-6,7.4,'粉'),(9216,g-7,7.4,'粉'),(9228,g-7,6.6,'粉'),(9197,g-17,7,'粉'),(9210,g-17,7,'粉'),(9222,g-17,6.4,'粉'),(9205,g-27,6.4,'粉')),.24)
    幅(h,9190,9229,660,50,'米',.50,3,8,3,11,0,0,None,3,.7); 幅(h,9141,9189,660,79,'布粉',.33,4,9,3,-5,0,0,None,4,.7)
    q=h.box(9131,656,9243,658); h.put(q,'木',.36); h.dv(q&(h.Y==656),.12); q=h.box(9141,659,9229,661); h.put(q,'木',.24); h.cut(h.Y>街(h.X)+1); return h
def 糖铺():
    """只露一条边：一面墙，一片素布挑出来。"""
    h=new(24,.36,772); X=h.X; m,_=h.体(8740,8810,692,780,'粉',bat=(0,1),wob=.8,base=.30,tex=.1,patch=0,top=[(8740,692),(8810,692)],rnd=1); 压平(h,m,.3,12); h.泥檐(8740,8813,692,5,3,'粉'); h.cut(h.Y>街(X)+1)
    h.檐影(8770,8811,732,8,.07); h.杆([(8831,716),(8832,int(街(8832)))],'木',.26,2); 大布(h,[(8768,706),(8800,711),(8836,715)],[(8768,730),(8786,736),(8804,729),(8822,737),(8836,730)],'布粉',.30,3,.05,2,.0); return h
def 棚架():
    """木架子：收了摊也在（进 lower）。梁顶 y666 是她踩的。"""
    h=new(31,.4); 梯(h,8942,660,int(街(8942)))
    for x,d in((8848,1),(8932,-1)): q=h.box(x-1,666,x+2,int(街(x))); h.put(q,'木',.26+(h.ns(2,18)-.5)*.08); h.dv(q&(h.X>=x+2 if 日[0]>x else h.X<=x-1),.26)
    q=h.box(8842,666,8950,669); h.put(q,'木',.34); h.dv(q&(h.Y==666),.34); return h
def 货():
    """棚子底下：一整块暗，罐子一只挨一只。"""
    h=new(32,.3); X,Y=h.X,h.Y; F=街(X); q=(X>=8850)&(X<=8931)&(Y>=668)&(Y<=F); d=np.hypot(X-日[0],Y-日[1]); h.put(q,'洞',.10+.16*np.exp(-np.clip(d-26,0,999)/20)+(h.ns(20,14)-.5)*.03,True,True)
    for y,x0,x1 in((710,8851,8931),(733,8851,8931)): z=h.box(x0,y,x1,y+2); h.put(z,'木',.26); h.dv(z&(Y==y),.16)
    for x,w,H,k,v in((8857,10,13,'陶',.32),(8868,9,16,'米',.33),(8878,11,11,'陶',.36),(8889,8,15,'釉',.33),(8900,12,12,'陶',.35),(8911,8,16,'米',.38),(8922,11,13,'陶',.42)): 罐(h,x,709,w,H,k,v,亮=.36)
    for x,w,H,k,v in((8858,13,15,'陶',.32),(8872,9,12,'米',.32),(8883,13,17,'陶',.35),(8897,10,11,'釉',.33),(8909,13,16,'陶',.36),(8923,11,13,'米',.38)): 罐(h,x,732,w,H,k,v,亮=.36)
    # 摊台：搭着一块布，上头是最大的三只
    b=(X>=8862)&(X<=8934)&(Y>=748)&(Y<=F-1); h.put(b,'木',.24+(h.ns(3,20)-.5)*.05); 大布(h,[(8860,746),(8936,746)],[(8860,757),(8876,761),(8896,756),(8916,762),(8936,757)],'米',.40,4,.06,7,.10); z=h.box(8859,745,8937,746); h.put(z,'米',.72,True,True)
    for x,n in((8863,5),(8906,4)):                                             # 两摞碗
        for j in range(n): q=h.box(x-4+(j%2),742-j*3,x+4+(j%2),744-j*3)&~h.box(x-4+(j%2),744-j*3,x-4+(j%2),744-j*3); h.put(q,('米','陶')[j%3==1],.40+.03*j,True,True); h.dv(q&(Y==742-j*3),.20); h.dv(q&(X>x+2),.10)
    罐(h,8876,745,18,24,'陶',.48,.5,.34); 罐(h,8896,745,14,17,'釉',.46,.6,.34); 罐(h,8915,745,20,27,'陶',.52,.48,.36); 罐(h,8929,745,9,12,'米',.52,.6,.34); return h
def 条纹棚():
    h=new(33,.6); X,Y=h.X,h.Y; xs=X[0]; n=9; u=(xs-8842)/109*n; i=np.clip(np.floor(u),0,n-1); f=u-i; 兜=690+4.5*np.sin(np.pi*(xs-8842)/109)+5.5*np.sin(np.pi*np.clip(f,0,1))**.7+h.lx(30)*3
    m=(X>=8842)&(X<=8950)&(Y>=670)&(Y<=兜[None]); t=np.clip((Y-670)/24,0,1); 黄=(i%2==0)[None]&m; v=.50-.13*(t>.50+.12*(h.ns(16,5)-.5))-.05*(f>.62)[None]; h.put(m,'布白',v-.16,True,True); h.put(黄,'布黄',v[黄] if 0 else v,True,True); 透(h,m,.40,19); h.dv(m&~shift(m,0,-1,False),-.12); h.dv(m&(Y<672),-.10); return h
def 门口罐():
    a=new(41,.4); 罐(a,8852,int(街(8852))+1,28,38,'陶',.44,.46,.34); b=new(42,.4); 罐(b,8822,int(街(8822))+1,20,26,'米',.36,.55,.20); return a,b
def 桥():
    """桥面和桥身。归 sand-land，这里先给一版压平的，好看主次。"""
    h=new(51,.3); X,Y=h.X,h.Y; d=Y-街(X); m=d>=0; v=.285+.05*np.exp(-((X-8954)/95)**2)*np.clip(1-d/70,0,1)-.03*np.clip(d/70,0,1); h.put(m,'粉',v,False,True); g=np.random.RandomState(7); y0=9.
    while y0<100:
        H=g.uniform(15,21); x=CX-40+g.uniform(0,30); 亮=y0<30
        while x<CX+510:
            w=g.uniform(26,62); q=(X>x+.5)&(X<x+w-1)&(d>y0+.5)&(d<y0+H-1); z=g.choice([0,0,.02,.02,-.02]); h.V[q]=.285+.05*np.exp(-((x+w/2-8954)/95)**2)*np.clip(1-y0/70,0,1)-.03*min(y0/70,1)+z
            if g.rand()<.42: h.dv(q&(~shift(q,0,1,False))&(h.ns(12,3)>.35),.035)            # 只有几块石头看得见上沿和侧缝
            if g.rand()<.24: h.dv(q&(~shift(q,-1,0,False))&(h.ns(3,9)>.35),-.04)
            x+=w
        y0+=H
    s=(d>=0)&(d<7+h.lx(30)[None]*2); h.put(s,'黄',.47,False,True); h.dv(s&(d<1),.32); h.dv(s&(d>=4.5),-.12); h.dv((d>=7)&(d<14+h.lx(24)[None]*8),-.07); lx=np.exp(-((X-8954-d*.2)/11)**2); h.dv(s,np.floor(.30*lx*12)/12)
    q=(np.abs(X-9000)<=11)&(d>=0)&(d<9); h.put(q,'木',.30); h.put((np.abs(X-9000)<=8)&(d>=2)&(d<12),'洞',.13,True,True); 梯(h,9000,int(街(9000))+3,CY+280,.27); return h
def 最前():
    """两样，大而平：左下一只大罐的肩膀，右上一角兜下来的篷布。最暗留在深暖褐。"""
    h=new(61,.2); X,Y=h.X,h.Y; t=(Y-752)/74; hw=np.interp(t,[0,.05,.10,.20,.34,.55,.8,1.2],[27,28,23,25,40,54,60,62]); q=(np.abs(X-8788)<=hw)&(t>=0); h.put(q,'粉',.150,False,True); h.dv(q&(X>8788+hw*.45+h.ly(26)*8),.035); h.dv(q&(t<.05),.05)
    m=大布(h,[(9170,540),(9300,540)],[(9170,545),(9196,556),(9222,573),(9244,584),(9262,588),(9280,583),(9300,566)],'布粉',.0,0,0,3,.0); h.K[m]=ID['粉']; h.V[m]=.165; u=(X-9170)/130
    for a,b,z in((.30,.5,.03),(.52,.35,-.03),(.74,.1,.03)): h.dv(m&(u-b*(Y-540)/60+h.ly(20)*.05>a),z)
    h.dv(m&~shift(m,0,-3,False),-.03); return h
from 细_上街 import 梯
# ================================================================ 拼
雾=np.array([244,204,164])
def 图(h,air=0,rim=0,shade=False):
    a=np.array(h.出(rim=False,shade=shade)).astype(float)
    if rim: b=np.array(h.出(rim=True,shade=shade)).astype(float); a=a+(b-a)*rim
    a[...,:3]=a[...,:3]*(1-air)+雾*air; a[...,3]=np.where(a[...,3]>127,255,0); return np.clip(a,0,255).astype(np.uint8)
def 影上(im,h,dx,dy,k):
    """这一层往左下落一片影子在后头的东西上（太阳在后面偏上，影子朝着看的人）。"""
    A=np.array(im); 只=im.info.get('占'); M=np.zeros((270,480),bool); oy,ox=CY-h.y0,CX-h.x0; m=h.M[oy:oy+270,ox:ox+480]
    for i in range(1,6): M|=shift(m,round(dx*i/5),round(dy*i/5),False)
    M&=~m; M&=A[...,3]>0; A[M,:3]=(A[M,:3]*k).astype(np.uint8); return _I.fromarray(A)
def 天():
    import importlib.util; f=Path(__file__).resolve().parents[1]/'把关/拼屏.py'; sys.path.insert(0,str(f.parent)); av=sys.argv; sys.argv=av[:1]; sp=importlib.util.spec_from_file_location('拼屏_',f); K=importlib.util.module_from_spec(sp); sp.loader.exec_module(K); sys.argv=av
    im=_I.new('RGBA',(480,270)); K.S.ids=np.zeros((270,480),int); K.S.mode='露天'; K.backdrop(im,6830,181); a=np.array(im)[:,:420]; a=np.pad(a,((0,0),(0,60),(0,0)),'reflect'); a[180:]=a[179:180]; return _I.fromarray(a),K
def 层表():
    大,小=门口罐()
    return [('后排',后排(),.50,.10,None),('后摊',后摊(),.40,0,None),('大篷',大篷(),.22,.35,None),('糖铺',糖铺(),.18,.2,None),('布庄',布庄(),.30,.35,None),('长布',长布(),.20,.1,(3,4,.90)),('晾架',晾架(),.24,.2,None),('桥',桥(),.02,0,None),('棚架',棚架(),0,.6,None),('货',货(),0,0,None),('条纹棚',条纹棚(),0,.8,None),('小罐',小,.05,.4,None),('大罐',大,0,.6,None)]
def 屏(章=None,前=True,L=None):
    im,K=天(); L=L or 层表()
    for n,h,air,rim,s in L:
        if s: im=影上(im,h,*s)
        im.alpha_composite(_I.fromarray(图(h,air,rim)),(0,0),(CX-h.x0,CY-h.y0,CX-h.x0+480,CY-h.y0+270))
    if 章: t=K.D.octo_lit(); t=t if hasattr(t,'getbbox') else _I.fromarray(np.asarray(t).astype(np.uint8)); c=_I.new('RGBA',im.size); c.paste(t,(章-CX-48,round(街(章)-CY)-61)); im.alpha_composite(c)
    if 前: h=最前(); im.alpha_composite(_I.fromarray(图(h,.05,0)),(0,0),(CX-h.x0,CY-h.y0,CX-h.x0+480,CY-h.y0+270))
    return im.convert('RGB'),K
if __name__=='__main__':
    O=Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True); 章=int(sys.argv[2]) if len(sys.argv)>2 else 9010; im,K=屏(章); im.save(O/'集市_一屏.png'); im.resize((1920,1080),0).save(O/'集市_一屏_4倍.png'); print(K.measure(np.array(im),'露天'))
