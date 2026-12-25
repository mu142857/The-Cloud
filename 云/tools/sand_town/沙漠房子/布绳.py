"""绳、绳结、木橛、挂着的布、席子和席卷（2026-12-25，集市街面）。h 是 厚.厚。
每根绳两头都要拴在看得见的东西上：匝 = 绕在杆子上几道、打个结、垂一截绳头；橛 = 墙上钉的木橛；绳 = 一格不断的线（一列只画一格的写法，坡一陡就断成点，别再用）。
布和席在中层：明暗只差两三档，靠褶子、编纹认，不靠对比。"""
from 厚 import *
阶=.024
def 档(v): return np.round(v/阶)*阶
def 绳(h,点,k='席',v=.40,垂=0.,粗=1):
    """过几个点的一根绳，两点之间往下坠 垂 格。逐格连着画，八个方向都不断。"""
    P=[]
    for (x0,y0),(x1,y1) in zip(点,点[1:]):
        n=int(max(abs(x1-x0),abs(y1-y0))*3)+2; u=np.linspace(0,1,n); P+=[(a,b) for a,b in zip(x0+(x1-x0)*u,y0+(y1-y0)*u+垂*4*u*(1-u))]
    m=np.zeros_like(h.M); last=None
    for x,y in P:
        i,j=int(round(y))-h.y0,int(round(x))-h.x0
        if last and abs(i-last[0])+abs(j-last[1])==2 and 0<=last[0]<m.shape[0] and 0<=j<m.shape[1]: m[last[0],j]=True      # 拐角补一格，边挨着边
        if 0<=i<m.shape[0] and 0<=j<m.shape[1]: m[i:i+粗,j]=True
        last=(i,j)
    h.put(m,k,v,True,True); return m
def 匝(h,x,y,w=4,n=3,k='席',v=.46,尾=5,往=1,竖=False):
    """绕在杆子上的绳：n 道，一道压一道，上头亮底下暗，旁边一个结，垂一截散了头的绳尾。竖 = 杆子是横的，绳竖着绕。"""
    X,Y=h.X,h.Y; x,y=int(round(x)),int(round(y)); a=x-(n if 竖 else w)//2; q=h.box(a,y,a+n-1,y+w-1) if 竖 else h.box(a,y,a+w-1,y+n-1); h.dv(shift(q,1,1,False)&h.M&~q,-.07); h.put(q,k,v,True,True)
    e=q&((X==a) if 竖 else (Y==y)); h.dv(e,.09); e=q&((X==a+n-1) if 竖 else (Y==y+n-1)); h.dv(e,-.10); e=q&((Y==y+w-1) if 竖 else (X==a+w-1)); h.dv(e,-.05)
    kx,ky=(a+(n if 往>0 else -1),y+w-1) if 竖 else (a+(w if 往>0 else -1),y+n//2); q=h.box(kx,ky,kx,ky+1); h.put(q,k,v-.03,True,True)
    if 尾: 绳(h,[(kx,ky+1),(kx+往,ky+2+尾*.5),(kx+往*(1 if 尾<6 else 2),ky+1+尾)],k,v-.07)
def 橛(h,x,y,往=1,v=.46):
    """钉在墙里的一截木橛：头是亮的，底下有影子"""
    x,y=int(round(x)),int(round(y)); q=h.box(x-1,y,x+1,y+2); h.dv(shift(q,1,2,False)&h.M&~q,-.10); h.put(q,'木',v,True,True); h.dv(q&(h.Y==y),.12); h.dv(q&(h.Y==y+2),-.12)
def 挂布(h,吊,下,k,v,seed=0,褶=.055,亮=.05,坠=.07,线=7,补=None,边=(2.2,2.2),破=()):
    """拿几个点吊着的一片布。褶子从每个吊点放出来，越远越散；两个吊点中间往下坠、最薄、透光；底边卷过一道，磨毛了。"""
    X,Y=h.X,h.Y; xs=X[0]; g=np.random.RandomState(seed+11); x0,x1=吊[0][0],吊[-1][0]; T=np.full(xs.shape,1e4); 肚=np.zeros(xs.shape)
    for (a,ya),(b,yb) in zip(吊,吊[1:]): u=(xs-a)/(b-a); q=(u>=0)&(u<=1); w=4*u*(1-u); T[q]=(ya+(yb-ya)*u+w*min(1+(b-a)*坠,5))[q]; 肚[q]=w[q]
    f=np.interp(xs,*zip(*下)); f=np.convolve(np.pad(f,4,'edge'),np.ones(9)/9,'valid'); B=f-2+h.lx(11)*3+h.lx(3)*1.8; L=x0+h.ly(13)*边[0]+np.clip(Y-吊[0][1]-3,0,99)*.13; R=x1-h.ly(11)*边[1]-np.clip(Y-吊[-1][1]-3,0,99)*.16
    m=(X>=L)&(X<=R)&(Y>=np.round(T)[None])&(Y<=B[None]); t=np.clip((Y-T[None])/np.maximum(B-T,1)[None],0,1); D=np.zeros(X.shape); 晃=h.lx(19)[None]*.09+h.lx(7)[None]*.05
    兜=np.zeros(xs.shape); 移=np.zeros(xs.shape); 淡=np.ones(xs.shape)                                          # 每一兜重心偏的地方、褶的疏密都不一样，不是一个模子
    for i,((a,_1),(b,_2)) in enumerate(zip(吊,吊[1:])): u=(xs-a)/(b-a); q=(u>=0)&(u<=1); p=g.choice([.34,.62,.70] if i%2 else [.40,.30,.58]); e=np.log(.5)/np.log(p); uu=np.clip(u,0,1)**e; 兜[q]=(4*uu*(1-uu))[q]; 移[q]=(g.uniform(-.08,.08)+(u-.5)*g.uniform(-.34,.34))[q]; 淡[q]=(1 if i%2 else .72)
    c=t/(.20+.80*兜[None]**.8)*(.86+.28*淡[None])+移[None]+晃; D+=亮*np.clip(肚,0,1)[None]*(t>.30)*(t<.86)                                    # 兜着的弧褶：在吊点底下挤在一起，到中间散开
    for a,w1,w2,k1 in((.30,.055,.10,.75),(.55,.060,.12,1.),(.80,.050,.09,.8)): 断=h.lx(9)[None]*(1 if a<.4 else -1)>-.17; D-=褶*k1*断*((c>=a)&(c<a+w1+.02*肚[None])); D+=褶*.75*k1*断*((c>=a+w1+.02*肚[None])&(c<a+w1+w2))
    for i,(a,ya) in enumerate(吊):
        for dx,sl,长 in((-1.2,-.10,.95),(1.6,.13,.70)) if 0<i<len(吊)-1 else ((1.4 if i==0 else -1.6,.10 if i==0 else -.12,.9),): z=X-a-dx-sl*(Y-ya); q=(t<长)&(肚[None]<.55); D-=褶*1.15*(q&(np.abs(z)<.6+.05*(Y-ya))); D+=褶*.9*(q&(z>=.6+.05*(Y-ya))&(z<2.0+.09*(Y-ya)))
    h.put(m,k,档(v+D),False,True); h.dv(m&~shift(m,0,1,False)&(h.lx(5)[None]>-.16),.075); h.dv(m&~shift(m,0,-1,False),-.075); e=shift(m&~shift(m,0,-1,False),0,-3,False)&m; h.dv(e&(h.lx(7)[None]>-.12),-.03)
    if 补: a,b,w,H,kk,dv=补; q=h.poly([(a,b),(a+w,b-1),(a+w+1,b+H),(a-1,b+H-1)])&m; h.K[q]=ID[kk]; h.dv(q,dv); h.dv(q&(~shift(q,0,1,False)|~shift(q,1,0,False)),-.035)
    for a,b,rx,ry in 破: h.cut(h.ell(a,b,rx,ry)&m)
    for _ in range(线):
        c=int(g.uniform(x0+4,x1-4)); j=c-h.x0
        if m[:,j].any(): y1=int(Y[m[:,j],0].max()) if False else h.y0+np.nonzero(m[:,j])[0].max(); n=g.randint(1,4); h.put(h.box(c,y1+1,c,y1+n),k,v-.075,True,True)
    return m
def 编(h,m,seed=0,深=.042):
    """席子的编纹：横着一根根长草丝，稀密不匀，磨平的地方断开；竖着三道经线，压住的地方草丝略弯。画短了、画粗了就像砖。席面要标硬边（put 的倒数第二个 True），不然细线出图时会被抹掉。"""
    X,Y=h.X,h.Y; g=np.random.RandomState(seed+5); xs=np.nonzero(m.any(0))[0]; ys=np.nonzero(m.any(1))[0]; x0,x1=xs[0]+h.x0,xs[-1]+h.x0; y=ys[0]+h.y0+3.; u=(X-x0)/(x1-x0)
    while y<ys[-1]+h.y0-1:
        a=g.uniform(-.2,.45); b=a+g.uniform(.45,.9); h.dv(m&(np.abs(Y-y-.9*np.abs(np.sin(u*np.pi*3)))<.5)&(u>a)&(u<b),-深*g.uniform(.7,1.1)); y+=g.choice([3,4,4,6])
    for c in(.17,.5,.83): q=m&(np.abs((u-c)*(x1-x0)-h.ly(21)*1.2)<.5); h.dv(q,-深*.9); h.dv(shift(q,1,0,False)&m,深*.6)
def 席片(h,x0,x1,y0,yb,k='席',v=.44,seed=0,卷=True):
    """挂着的一张席子：上头穿一根竹竿，两头拴绳；下沿还打着卷。y0 是竹竿，yb 是底。"""
    X,Y=h.X,h.Y; L=x0+h.ly(17)*2; R=x1+h.ly(19)*2.4; 底=yb-(5 if 卷 else 0)+h.lx(14)*2; m=(X>=L)&(X<=R)&(Y>=y0)&(Y<=底[None]); u=(X-x0)/(x1-x0)
    弯=.030*np.sin(u*7.+.6+(Y-y0)*.02)-.045*np.clip((u-.62)/.38,0,1)+.035*np.exp(-((u-.34)/.2)**2); h.put(m,k,档(v+弯+(h.ns(9,11)-.5)*.06),True,True); 编(h,m,seed); 沿=m&(~shift(m,1,0,False)|~shift(m,-1,0,False)); h.put(沿,k,v+.045,False,True)
    h.dv(m&(np.abs(Y-y0-(yb-y0)*.46-h.lx(20)[None]*4)<.7),-.05); h.dv(m&(np.abs(Y-y0-(yb-y0)*.46-1.4-h.lx(20)[None]*4)<.7),.03)       # 中间一道折过的印
    h.dv(m&(Y<y0+4),-.045); q=h.box(x0-3,y0-1,x1+3,y0+1); h.put(q,'木',.40+(h.ns(9,2)-.5)*.06,True,True); h.dv(q&(Y==y0-1),.10); h.dv(q&(Y==y0+1),-.09)
    if 卷:
        c=yb-3.; m2=(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=c); h.put(m2&~h.M,k,v,False,True); q=(X>=L-1)&(X<=R+1)&(np.abs(Y-c)<=2.9+h.lx(12)[None]*1.2); h.dv(m&(Y>c-7)&(Y<c-2.5),-.055); q|=(X>=x0)&(X<=x1)&(np.abs(Y-c)<=2.4); h.put(q,k,档(v+.05-.030*(Y-c)-.045*np.clip((u-.62)/.38,0,1)),False,True); h.dv(q&((X_:=np.round(X).astype(int))%5==(np.round(Y).astype(int)%2)),-.030)
        for a in(x1+1,): e=h.ell(a,c,2.2,2.9); h.put(e,k,v-.02,True,True); h.put(h.ell(a,c,1.1,1.6),k,v-.13,True,True); h.put(h.ell(a,c,.5,.6),k,v+.03,True,True)
    return m
def 席卷(h,x,yb,w,H,倾=0,k='席',v=.42,seed=0,绑=(.30,.74),向=1):
    """立着靠墙的一卷：筒身是圆的，外头那层的边压着一道影子；篾纹一圈一圈绕着走；顶上看得见一圈圈卷进去；拦腰两道草绳。向 = 光在哪边。"""
    X,Y=h.X,h.Y; g=np.random.RandomState(seed+3); t=np.clip((yb-Y)/H,0,1); cx=x+倾*t+h.ly(23)*1.2; r=w/2*(1+.05*np.sin(t*5+seed)); u=(X-cx)/r; 顶=yb-H+(u*u-1)*-1.6; m=(np.abs(u)<=1)&(Y>=yb-H)&(Y<=yb+.5)
    h.投(m,3,.06); s=u*向; V=v+.060*np.clip(1-np.abs(s-.35)/.42,0,1)-.075*np.clip((-s-.15)/.85,0,1)-.030*(s>.86); h.put(m,k,档(V+(h.ns(3,15)-.5)*.045),True,True)
    弧=Y+1.7*np.sqrt(np.clip(1-u*u,0,1)); a=yb-H+g.uniform(5,8)
    while a<yb-3: h.dv(m&(np.abs(弧-a)<.55)&(h.ns(5,3)>.34),-.036); a+=g.uniform(3.2,5.6)
    缝=g.uniform(-.35,.3); q=m&(np.abs((u-缝-.10*np.sin(t*4))*r)<.55); h.dv(q,-.075); h.dv(shift(q,-向,0,False)&m&~q,.040)
    for f in 绑: y=yb-H*f; q=m&(np.abs(弧-y)<=1.05); h.dv(shift(q,0,2,False)&m,-.05); h.put(q,'米',v+.05,True,True); h.dv(q&(弧>y),-.08); a=cx[np.clip(int(y)-h.y0,0,len(cx)-1),0]+向*r*.3 if np.ndim(r)==0 else x+倾*f; 绳(h,[(a,y+1),(a+1,y+5)],'米',v-.01)
    cy=yb-H; ct=x+倾; R=w/2; e=np.hypot((X-ct)/R,(Y-cy)/2.4); q=e<=1; h.put(q,k,v+.085,True,True); th=np.arctan2((Y-cy)/2.4,(X-ct)/R)/(2*np.pi); 圈=(e*2.4+th)%1; h.dv(q&(圈<.40)&(e>.12),-.135); h.dv(q&(e<=.22),-.16); h.dv(q&(Y>cy+1.2),-.03)
    for _ in range(3): a=ct+g.uniform(-.8,.8)*R; h.put(h.box(int(a),int(cy)-g.randint(3,5),int(a),int(cy)-1),k,v+.02,True,True)
    h.dv(m&(Y>yb-3),-.05); return m
def 横卷(h,x0,x1,yb,H,k='席',v=.42,seed=0,绑=(.3,.72),向=0):
    """躺着的一卷，左头对着人：头上一圈圈卷进去；筒身上亮下暗三档，两三根长草丝；草绳勒一道浅浅的腰；右头散着几根草。"""
    X,Y=h.X,h.Y; g=np.random.RandomState(seed+7); cy=yb-(H-1)/2; u=(X-x0)/(x1-x0); r=H/2; s=(Y-cy)/r; m=(X>=x0)&(X<=x1+np.round(h.ly(2)*3))&(np.abs(s)<=1)&(Y<=yb); h.投(m,2,.06)
    h.put(m,k,v+.055*(s<-.55)-.055*(s>.25)-.055*(s>.72),True,True)
    for d,a,b in((-1,.34,.95),(2,.18,.62)): h.dv(m&(np.round(Y-cy)==d)&(u>a)&(u<b),-.042)
    for f in 绑: a=int(round(x0+(x1-x0)*f)); q=m&(X>=a)&(X<=a+1); h.dv(shift(q,2,0,False)&m,-.05); h.put(q,'米',v+.07,True,True); h.dv(q&(s>.2),-.07)
    e=np.hypot((X-x0)/(H*.42),(Y-cy)/(H/2)); q=e<=1; h.put(q,k,v+.13,True,True); th=np.arctan2((Y-cy)/(H/2),(X-x0)/(H*.42))/(2*np.pi); h.dv(q&((e*1.7+th)%1<.40)&(e>.2),-.16); h.dv(q&(e<=.26),-.20)
    for b in(-.3,.45): c=int(x1)-1; y=int(cy+b*r); h.put(h.box(c,y,c+g.randint(2,4),y),k,v-.02,True,True)
    return m
def 叉杆(h,x,y,yb,斜=0,k='木',v=.44):
    """撑头顶篷的一根长杆：树枝去了皮，顶上天生一个杈，布的接头就搁在杈口里（x,y）。中间接过一回，两道绳。"""
    X,Y=h.X,h.Y; t=np.clip((Y-y)/(yb-y),0,1); c=x+斜*t+1.2*np.sin(t*7.)*t; w=1.05+.55*t; q=(np.abs(X-c)<=w)&(Y>=y+4)&(Y<=yb); h.put(q,k,v+(h.ns(2,17)-.5)*.08,True,True); h.dv(q&~shift(q,1,0,False),.09); h.dv(q&~shift(q,-1,0,False),-.07)
    for s,H in((-1,5),(1,7)): h.杆([(x+s*3.4,y-H+2),(x+s*2.4,y+2),(x,y+6)],k,v+.02,2)
    for a in(.40,.52): m=(np.abs(X-c)<=w+1)&(np.abs(Y-y-(yb-y)*a)<1.2); h.put(m,'席',.46,True,True); h.dv(m&(Y>y+(yb-y)*a),-.12)
def 接头(h,x,y):
    """两幅布在杈口上接着：布边攥成一把，绳绕三道，垂一截绳头。只占五格宽，两边的布另外晃。"""
    q=h.box(x-2,y-1,x+2,y+4); h.put(q,'席',.50,True,True); [h.dv(q&(h.Y==y+i),-.14) for i in(0,2,4)]; h.dv(q&(h.X>x+1),-.05); 绳(h,[(x+1,y+5),(x+2,y+8),(x+1,y+12)],'席',.40)
