"""三扇样板的动图：上面现在、下面改后。python3 -B 动图.py 瓦匠家|面铺|沟里"""
from 拼帧 import *
from PIL import ImageDraw
DT=.04; 缩=2
def lerp(a,b,t): return a+(b-a)*t
def 位(t,表):                                            # 表 [(时刻, 值)…]，取最后一个到了的
    v=表[0][1]
    for a,b in 表:
        if t>=a-1e-6: v=b
    return v
_o={}
def 她(anim,i,flip):
    if (anim,i,flip) not in _o:
        cv=Image.new('RGB',(96,80)); fw,fh=OJ['frame']; f=OJ['anims'][anim]['frames']; f=f[i%len(f)]; c=OJ['cols']; t=OI.crop((f%c*fw,f//c*fh,f%c*fw+fw,f//c*fh+fh)); _o[anim,i,flip]=np.array(t.transpose(Image.FLIP_LEFT_RIGHT) if flip else t)
    return _o[anim,i,flip]
def 贴她(a,x,y,cam,anim,i,flip,mul=1.,clip=None):
    """a 是 float 数组。clip = 只在这块里看得见（在墙后面、在洞里）"""
    t=她(anim,i,flip); ax,ay=OJ['anchor']; ax=OJ['frame'][0]-1-ax if flip else ax; x0,y0=int(round(x))-ax-cam[0],int(round(y))-ay-cam[1]
    ys,xs=np.nonzero(t[...,3]>127); Y,X=ys+y0,xs+x0; ok=(X>=0)&(X<480)&(Y>=0)&(Y<270); ys,xs,Y,X=ys[ok],xs[ok],Y[ok],X[ok]
    if clip is not None: k=clip[Y,X]; ys,xs,Y,X=ys[k],xs[k],Y[k],X[k]
    a[Y,X]=t[ys,xs,:3]*mul; return a
def 触手(抬,flip):
    """现成的爬梯那格里举起来的一条触手，搬到缩起来的身子旁边。抬 = 往下挪几像素"""
    t=她('climb',3,False).copy(); Y,X=np.mgrid[0:80,0:96]; t[~((Y<12)|((X>=59)&(Y<44)))]=0; o=np.zeros_like(t); o[抬:]=t[:80-抬]; return o[:,::-1] if flip else o
def 挤(anim,i,flip,宽):
    """挤成不超过这么宽，变窄了就变高，个头不变"""
    t=她(anim,i,flip); ys,xs=np.nonzero(t[...,3]>127); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; w,h=x1-x0,y1-y0; W_=int(min(w,max(16,宽))); H_=h if W_>=w else int(max(min(37,round(h*(w/W_)**.72)),round(h*min(1,W_/w+.12))))
    out=np.zeros_like(t); gx=np.minimum(((np.arange(W_)+.5)*w/W_).astype(int),w-1); gy=np.minimum(((np.arange(H_)+.5)*h/H_).astype(int),h-1); m=(x0+x1)//2; out[y1-H_:y1,m-W_//2:m-W_//2+W_]=t[y0:y1,x0:x1][gy][:,gx]; return out
def 贴图(a,t,x,y,cam,flip,mul=1.,clip=None):
    ax,ay=OJ['anchor']; ax=OJ['frame'][0]-1-ax if flip else ax; x0,y0=int(round(x))-ax-cam[0],int(round(y))-ay-cam[1]; ys,xs=np.nonzero(t[...,3]>127); Y,X=ys+y0,xs+x0; ok=(X>=0)&(X<480)&(Y>=0)&(Y<270); ys,xs,Y,X=ys[ok],xs[ok],Y[ok],X[ok]
    if clip is not None: k=clip[Y,X]; ys,xs,Y,X=ys[k],xs[k],Y[k],X[k]
    a[Y,X]=t[ys,xs,:3]*mul; return a
def 场(cam,open_,前=None,挪={},谁=''):
    """一屏。前 = None 全画；False 去掉挡在这家墙前面的人和东西；'只' 只画它们，返回 RGBA。挪 = {人: 新的 x}"""
    是=lambda q:str(q.get('fades','')).split('/')[-1]==谁 and bool(谁)
    m=tmod(cam[1]<-700); P0=m.P['residents']; W0=m.J['wide'] if m.J else None; bs=[(b,b['w'].get('props',[])) for b in m.B]
    m.P['residents']=[dict(q,at=挪.get(q['who'],q['at'])) for q in P0 if not(前 is False and 是(q))]
    if 前 is False:
        for b,p in bs: b['w']['props']=[q for q in p if not 是(q)]
        if W0: m.J['wide']=[w for w in W0 if not 是(w)]
    m.SHOT=m.CAM=[int(cam[0]),int(cam[1])]; im=m.whole(open_); x,y=cam[0]-m.X0,cam[1]-m.Y0; im=im.crop((x,y,x+480,y+270)).convert('RGB')
    m.P['residents']=P0
    for b,p in bs: b['w']['props']=p
    if W0: m.J['wide']=W0
    return np.array(im).astype(float)
class 屋:
    def __init__(s,key,图,洞,cam,线,挪={}):
        s.h=[q for q in houses() if q['key']==key][0]; s.d=s.h['doors'][0]; s.cam=cam; h=s.h; ox,oy=h['o'][0]+h['at'][0]-cam[0],h['o'][1]+h['at'][1]-cam[1]
        s.old=场(cam,False); s.oldB=场(cam,True); s.B=场(cam,True,挪=挪); s.A=场(cam,False,False,谁=h['h']); s.W=mask(h,cam,('前墙','前景'))
        全=np.abs(s.old-s.A).sum(-1)>0; s.前=全; s.前色=s.old.copy()                          # 挡在墙前面的人和东西：一层，整个一起走
        def full(p):
            c=Image.new('RGBA',(480,270)); c.paste(Image.open(p).convert('RGBA'),(ox,oy)); return np.array(c).astype(float)
        D=OUT/图; new,旧,影=full(D/'前墙.png'),full(R/h['dir']/'前墙.png'),full(D/'洞影.png'); x0,x1,y0,y1=洞; s.H=np.zeros((270,480),bool); s.H[oy+y0:oy+y1,ox+x0:ox+x1]=True; s.H&=new[...,3]==0; s.W|=s.H
        near=np.zeros((270,480),bool); near[oy+y0-14:oy+y1+4,ox+x0-14:ox+x1+14]=True; ok=near&(旧[...,3]>0)&~全
        s.gain=np.median(s.A[ok]/np.maximum(旧[ok][:,:3],1),axis=0); ch=near&(np.abs(new-旧).sum(-1)>0)&(new[...,3]>0); s.A[ch]=np.minimum(new[ch][:,:3]*s.gain,255)
        s.影=影; s.F=[full(p) for p in sorted(D.glob('门_*.png'))]; s.门=(ox+x0,oy+y0,ox+x1,oy+y1); ys,xs=np.nonzero(s.W); s.框=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
        s.X,s.Y=np.meshgrid(np.arange(480),np.arange(270)); s.线=[[ox+v for v in 线[0]],[oy+v for v in 线[1]]]
    def 墙(s,leaf):
        a=s.A.copy(); m=s.H; f=s.F[leaf]; sh=s.影; b=s.B[m]; k=sh[m][:,3:]/255; b=b*(1-k)+sh[m][:,:3]*k; lf=f[m]; on=lf[:,3]>127; b[on]=np.minimum(lf[on][:,:3]*(s.gain*.9),255); a[m]=b; return a
    def 甲(s,r):
        """门洞自己往外长大，一直长到屋子的边。四条边同时到头"""
        L,T,Q,B=[lerp(d,f,r) for d,f in zip(s.门,s.框)]; L,T,Q,B=map(round,(L,T,Q,B)); X,Y=s.X,s.Y; 里=(X>=L)&(X<Q)&(Y>=T)&(Y<B); 角=(np.minimum(X-L,Q-1-X)+(Y-T))<3; 里&=~角
        外=(X>=L-3)&(X<Q+3)&(Y>=T-4)&(Y<B)&~里; return 里,外,(L,T,Q,B)
    def 乙(s,r):
        """顺着墙上本来有的竖线和横线，一块一块滑开。离门近的先走"""
        xs=sorted({s.框[0],s.框[2],*s.线[0]}); ys=sorted({s.框[1],s.框[3],*s.线[1]}); 里=np.zeros((270,480),bool); 外=里.copy(); cx,cy=(s.门[0]+s.门[2])/2,(s.门[1]+s.门[3])/2; C=[]
        for x0,x1 in zip(xs,xs[1:]):
            for y0,y1 in zip(ys,ys[1:]): C.append((np.hypot(max(x0-cx,cx-x1,0),max(y0-cy,cy-y1,0)*1.2),x0,x1,y0,y1))
        far=max(c[0] for c in C)+1
        for d,x0,x1,y0,y1 in C:
            t=sm((r-d/far*.62)/.38); box_=(s.X>=x0)&(s.X<x1)&(s.Y>=y0)&(s.Y<y1)
            if t<=0: continue
            if y1<=s.门[1]: e=round(lerp(y1,y0,t)); 里|=box_&(s.Y>=e); 外|=box_&(s.Y>=e-2)&(s.Y<e)*(t<1)
            elif x0>cx or x1<cx:
                往右=x0>cx; e=round(lerp(x0,x1,t) if 往右 else lerp(x1,x0,t)); 里|=box_&((s.X<e) if 往右 else (s.X>=e)); 外|=box_&((s.X>=e)&(s.X<e+2) if 往右 else (s.X<e)&(s.X>=e-2))*(t<1)
            else: w0,w1=lerp(s.门[0],x0,t),lerp(s.门[2],x1,t); 里|=box_&(s.X>=round(w0))&(s.X<round(w1))&(s.Y>=lerp(s.门[1],y0,t)); 外|=box_&~里&(s.X>=round(w0)-2)&(s.X<round(w1)+2)&(s.Y>=lerp(s.门[1],y0,t)-2)*(t<1)
        return 里,外,None
    def 帧(s,leaf,r,她画,后,前暗,前淡,式='甲'):
        """r 墙退到几成。她画(a, clip) 把她画上去。前暗 / 前淡 = 墙前面的人和东西压暗几成、没了几成"""
        w=s.墙(leaf); 门扇=s.H&(s.F[leaf][...,3]>127)
        if r<=0: a=w; gone=np.zeros((270,480),bool)
        else:
            里,边,_=getattr(s,式)(r); gone=里&s.W; a=np.where((里&(s.W|(s.X>=0)&False))[...,None],s.B,w); a=np.where((~s.W)[...,None],s.A,a)
            if r<.10: a[门扇]=w[门扇]; gone&=~门扇
            if r<1: q=边&s.W&~里; a[q]=np.array([79,45,36]); q2=q&(np.roll(里,-1,0)|np.roll(里,-2,0))&~np.roll(里,1,0); a[q2]=np.array([120,80,60])
        clip=(s.H&~门扇)|gone if 后 else None; 她画(a,clip)
        if 前淡<1:
            q=s.前                                    # 门顶以上的是烟和热气，只淡，不变黑
            c=s.前色[q]*(1-前暗*(s.Y[q]>s.门[1]-10)[:,None]*np.array([.70,.77,.82])); a[q]=a[q]*前淡+c*(1-前淡)
        return a
def 收(a,cam,dx):
    """镜头挪 dx 像素：整张平移，露出来的边用边上一列补（只在裁掉的外圈）"""
    d=int(round(dx)); return np.roll(a,-d,1)
def 存(name,行,裁,步=None):
    x0,y0,x1,y1=裁; n=max(map(len,行)); ims=[]
    for i in range(n):
        W=Image.new('RGB',((x1-x0)*缩,(y1-y0)*缩*len(行)+6*(len(行)-1)),(20,14,12))
        for r,f in enumerate(行): W.paste(Image.fromarray(np.clip(f[min(i,len(f)-1)],0,255).round().astype(np.uint8)).crop(裁).resize(((x1-x0)*缩,(y1-y0)*缩),0),(0,r*((y1-y0)*缩+6)))
        ims.append(W)
    P=ims[0].quantize(255); ims=[m.quantize(255,dither=0) for m in ims]; ims[0].save(OUT/f'{name}.gif',save_all=True,append_images=ims[1:],duration=int(DT*1000),loop=0,disposal=1)
    return ims
def 条(行,裁,每,path,列=9):
    """一串帧拼成一张，自己挑毛病用"""
    x0,y0,x1,y1=裁; f=行[::每]; W=Image.new('RGB',(列*(x1-x0+3),((len(f)+列-1)//列)*(y1-y0+3)),(20,14,12))
    for i,a in enumerate(f): W.paste(Image.fromarray(np.clip(a,0,255).round().astype(np.uint8)).crop(裁),(i%列*(x1-x0+3),i//列*(y1-y0+3)))
    W.save(path)
RUN=95                                                     # 走路每秒几像素，只给动图用
def 缓(t,a,b,力=.5):
    """a 到 b 秒走完，两头慢中间快；力 0 = 匀速，1 = 很弯。比 smoothstep 平，中间那一下不会太猛"""
    t=min(1,max(0,(t-a)/(b-a))); return lerp(t,t*t*(3-2*t),力)
def 进出(s,dr,物,式='甲'):
    x=s.h['o'][0]+s.d[0]; y=s.h['o'][1]+s.d[1]; r0,r1=s.h['rooms'][0][0]+s.h['o'][0],s.h['rooms'][0][2]+s.h['o'][0]; old,new=[],[]; cam=s.cam; 记={}
    L=(((r0+r1)/2-240)-cam[0])*.55 if r1-r0<480 else 0; 门宽=s.门[2]-s.门[0]; dx=(s.门[0]+s.门[2])/2+cam[0]-x
    def 旧(k,q):
        w=sm(k); a=np.where(s.W[...,None]|s.前[...,None],s.old*(1-w)+s.oldB*w,s.old); 贴她(a,q[0],y,cam,q[1],q[2],q[3]); old.append(收(a*veil(s.h,cam,w,(q[0],y,*q[1:])),cam,L*w))
    def 画(q,mul=1.): return lambda a,clip:贴她(a,q[0],y,cam,q[1],q[2],q[3],mul,clip)
    def 新(leaf,r,她画,后,暗,镜,me=None,前淡=None):
        a=s.帧(leaf,r,她画,后,min(1,暗*1.6),sm((r-.35)/.4) if 前淡 is None else 前淡,式); new.append(收(a*veil(s.h,cam,暗,me),cam,L*镜))
    走=lambda t,x0,d,f:(x0+d*RUN*t,'run',int(t/.1)%6,f); me=lambda q:(q[0],y,q[1],q[2],q[3]); f1,f2=dr<0,dr>0
    面积=lambda r:(np.sqrt(1+r*3)-1)                                                                  # 门洞越长越大，露出来的面积才匀
    for t in np.arange(0,.48,DT): q=走(t,x-dr*46,dr,f1); 旧(0,q); 新(0,0,画(q),False,0,0)
    for t in np.arange(0,.2,DT): q=(x,'idle',0,f1); 旧(0,q); 新(0,0,画(q),False,0,0)
    记['进']=len(new)
    for t in np.arange(0,.92,DT):
        旧(min(1,t/.4),(x,'idle',int(t/.1)%6,f1)); leaf=位(t,物['开']); r=面积(缓(t,.24,.80)); 暗=缓(t,.08,.86,.35); 镜=缓(t,.12,.92,1)
        if t<.26:                                         # 手先碰到门，推，门才开
            i=1 if t<.1 else 2; 抬=(15,14,13)[min(2,int(t/.08))]
            def 她(a,clip,i=i,抬=抬): 贴图(a,她_(i,f1),x,y,cam,f1); 贴图(a,触手(抬,f1),x,y,cam,f1)
            新(leaf,r,她,False,暗,镜,(x,y,'curl',i,f1))
        else:
            L_,_,Q_,_=s.甲(r)[2]; 宽=min(门宽-1+(Q_-L_-门宽)*.8,64); c=3 if 宽<36 else 2 if 宽<44 else 1 if 宽<54 else 0; c=c if t<.74 else min(c,位(t,((.74,1),(.82,0)))); px=x+dx*(1-min(1,r*3)); 亮=lerp(.74,1,sm(r*1.4))
            新(leaf,r,lambda a,clip,c=c,宽=宽,px=px,亮=亮:贴图(a,挤('curl' if c else 'idle',c,f1,宽),px,y,cam,f1,亮,clip),True,暗,镜,(x,y,'curl' if c else 'idle',c,f1) if r>.3 else None)
    记['进完']=len(new)
    for t in np.arange(0,.4,DT): q=走(t,x,dr,f1); 旧(1,q); 新(4 if len(s.F)==5 else 3,1,画(q),False,1,1,me(q))
    xe=x+dr*RUN*.4; q=(xe,'idle',0,f1)
    for t in np.arange(0,.24,DT): 旧(1,q); 新(3,1,画(q),False,1,1,me(q))
    for t in np.arange(0,.4,DT): q=走(t,xe,-dr,f2); 旧(1,q); 新(3,1,画(q),False,1,1,me(q))
    记['出']=len(new); 敞=4 if len(s.F)==5 else 3
    for t in np.arange(0,1.16,DT):                        # 出：墙先合到只剩门洞，她从门边探半个头，看一眼，再挤出来
        旧(1-min(1,t/.4),(x,'idle',int(t/.1)%6,f2)); r=面积(1-缓(t,.04,.60)); 暗=1-缓(t,.0,.74,.35); 镜=1-缓(t,.0,.84,1)
        if t<.60:
            L_,_,Q_,_=s.甲(r)[2]; 宽=min(门宽-1+(Q_-L_-门宽)*.8,64); c=min(3 if 宽<36 else 2 if 宽<44 else 1 if 宽<54 else 0,位(t,((0,1),(.1,2),(.2,3)))); px=x+dx*(1-min(1,r*3))+dr*9*缓(t,.42,.58,1)
            新(敞,r,lambda a,clip,c=c,宽=宽,px=px:贴图(a,挤('curl' if c else 'idle',c,f2,宽),px,y,cam,f2,lerp(.74,1,sm(r*1.4)),clip),True,暗,镜,(x,y,'curl' if c else 'idle',c,f2) if r>.3 else None,前淡=1-sm((.55-r)/.4))
        elif t<.84:                                       # 躲在门边：半张脸
            px=x+dx+dr*位(t,((.6,9),(.72,6),(.80,3))); 新(敞,0,lambda a,clip,px=px:贴图(a,挤('curl',3 if t<.72 else 2,f2,门宽-1),px,y,cam,f2,.88,clip),True,暗,镜)
        else: c=位(t,((.84,2),(.94,1),(1.04,0))); q=(x,'curl' if c else 'idle',c,f2); 新(敞,0,画(q),False,暗,镜)
    for t in np.arange(0,1.5,DT): q=走(min(t,.6),x,-dr,f2) if t<.6 else (x-dr*57,'idle',int(t/.1)%6,f2); 旧(0,q); 新(位(t,物['关']),0,画(q),False,0,0)
    记['完']=len(new); return old,new,记
def 她_(i,flip): return 她('curl',i,flip)
木门=dict(开=((0,0),(.1,1),(.16,2),(.21,3),(.27,4)),出=((0,4),),关=((0,4),(.3,3),(.46,2),(.58,1),(.66,0),(.74,1),(.86,0)))      # 开得慢起来，关是自己越来越快、磕一下
布帘=dict(开=((0,0),(.1,1),(.18,2),(.25,3)),出=((0,3),(.42,3)),关=((0,3),(.12,4),(.22,5),(.36,6),(.54,7),(.72,6),(.86,0)))
def 沟里():
    """进：钻进去、画面按洞口的形状收黑；到那头：按洞口的形状张开"""
    cam=[-510,350]; x,y=-308,551; a0=np.array(town(cam,False)).astype(float); 里=np.array(Image.open(OUT/'沟里洞口/洞里.png').convert('RGBA')); hx,hy=184,148; b0=a0.copy(); m=里[...,3]>0; b0[hy:hy+53,hx:hx+36][m]=里[m][:,:3]; H=np.zeros((270,480),bool); H[hy:hy+53,hx:hx+36]=m
    c2=[664,-1319]; d0=np.array(town(c2,False)).astype(float); x2,y2=824,-1118                       # 那一头：站在石柱里侧
    Y,X=np.mgrid[0:270,0:480]
    def 距(cx,yb,w=18.,top=53.):                            # 离洞口这个拱多远（里面是负的）
        yy=Y-(yb-top+w); dx=np.abs(X-cx); up=np.hypot(dx,np.minimum(yy,0))-w; return np.where(yy<0,up,np.maximum(dx-w,Y-yb))
    底=np.array([27,11,9.]); D1,D2=距(202,201),距(x2-c2[0],y2-c2[1]); 尘=np.array([214,184,158.])
    def 孔(a,D,R):
        a=a.copy(); a[D>=R]=底; q=(D>=R-3)&(D<R); a[q]=a[q]*.45+底*.55; q=(D>=R-7)&(D<R-3); a[q]=a[q]*.75+底*.25; return a
    old,new=[],[]
    def 老(t,a,px,py,cam,flip,al,f,pose=('idle',0)):
        o=a.copy(); z=贴她(a.copy(),px,py,cam,*pose,flip); o=o*(1-al)+z*al; return o*(1-f)+尘*f
    for t in np.arange(0,.48,DT):
        q=(x-46+RUN*t,'run',int(t/.1)%6); old.append(老(0,a0,q[0],y,cam,False,1,0,q[1:])); new.append(贴她(b0.copy(),q[0],y,cam,*q[1:],False))
    for t in np.arange(0,.2,DT): old.append(老(0,a0,x,y,cam,False,1,0)); new.append(贴她(b0.copy(),x,y,cam,'idle',0,False))
    水光=lambda a,cx,k:[a.__setitem__((slice(yy,yy+1),slice(cx+q,cx+q+L)),a[yy:yy+1,cx+q:cx+q+L]*(1-k)+np.array(c)*k) for yy,q,L,c in ((203,-20,9,(112,92,70)),(203,4,14,(168,142,110)),(205,-8,10,(84,66,52)),(206,14,7,(112,92,70)))]
    for t in np.arange(0,.64,DT):
        old.append(老(0,a0,x,y,cam,False,1-sm(t/.4),sm(t/.5),('idle',int(t/.1)%6))); c=位(t,((0,0),(.08,1),(.16,2),(.26,3))); 后=t>=.26; k=sm((t-.24)/.34); a=b0.copy()
        贴图(a,挤('curl' if c else 'idle',c,False,35 if 后 else 64),x+(0 if not 后 else 0),y-round(2*k),cam,False,1-k*np.array([.66,.74,.74]),H if 后 else None); a=孔(a,D1,-19+300*(1-缓(t,.02,.66,.4))) if t>.04 else a; 水光(a,202,sm((t-.4)/.2)*.8); new.append(a)
    for i in range(2):                                    # 全黑两帧：只剩她一点轮廓和一线水光，往那头滑过去
        old.append(a0*0+尘); a=a0*0+底; sx=round(lerp(202,160,(i+1)/3)); 贴图(a,她('curl',3,False),sx,201,[0,0],False,np.array([.26,.2,.2])); 水光(a,sx,.8); new.append(a)
    x2o=664+26
    for t in np.arange(0,.76,DT):
        f=1-sm(t/.6); old.append(老(0,d0,x2o,y2,c2,False,1-f,f,('idle',int(t/.1)%6))); c=位(t,((0,3),(.2,2),(.32,1),(.42,0))); k=1-sm(t/.4); a=贴图(d0.copy(),她('curl' if c else 'idle',c,False),x2,y2,c2,False,1-k*np.array([.70,.78,.78])); a=孔(a,D2,-12+430*缓(t,-.04,.74,.3)**1.6); 水光(a,160,.8*(1-sm(t/.2))); new.append(a)
    for t in np.arange(0,.8,DT):
        q=(RUN*t,'run',int(t/.1)%6); old.append(贴她(d0.copy(),x2o+q[0],y2,c2,*q[1:],False)); new.append(贴她(d0.copy(),x2+q[0],y2,c2,*q[1:],False))
    return old,new
def 差(f): g=[np.abs(b-a).mean() for a,b in zip([x.mean(-1) for x in f],[x.mean(-1) for x in f][1:])]; return g
家={'瓦匠家':('sand_huaishu/yan',(43,66,164,201),1,木门,((34,72,108,146),(26,60,102,128)),{}),'面铺':('sand_huaishu/mian',(152,175,124,159),-1,布帘,((66,140,186,222),(84,112)),{'sand_zhiyuan':409})}
def 做屋(n,式='甲'):
    key,洞,dr,物,线,挪=家[n]; d=[q for q in houses() if q['key']==key][0]; X=d['o'][0]+d['doors'][0][0]; Yy=d['o'][1]+d['doors'][0][1]
    return (*进出(屋(key,n,洞,[int(X)-(170 if dr>0 else 310),int(Yy)-201],线,挪),dr,物,式),(60,60,340,220) if dr>0 else (140,60,420,220))
if __name__=='__main__':
    n=sys.argv[1]; T='/private/tmp/claude-501/s/258972481156/scratchpad/door/'
    if n=='沟里': o,w=沟里(); 裁=(0,60,480,270); 存('沟里洞口_现在和改后',[o,w],裁); 条(w[14:46],裁,1,T+'strip.png',7); print(n,'最大一步 现在 %.1f 改后 %.1f'%(max(差(o)),max(差(w)))); print([round(float(v),1) for v in 差(w)]); sys.exit()
    o,w,记,裁=做屋(n); a,b,c,d=记['进'],记['进完'],记['出'],记['完']
    if len(sys.argv)>3:                                  # 放大看：动图.py 名字 大 进或出 第几格,…
        k0=记[sys.argv[3]]; F=[int(v) for v in sys.argv[4].split(',')]; W=Image.new('RGB',(4*504,((len(F)+3)//4)*404)); m=(裁[0]+裁[2])//2-(30 if 裁[0]<100 else -30)
        for i,k in enumerate(F): W.paste(Image.fromarray(np.clip(w[k0+k],0,255).astype(np.uint8)).crop((m-50,130,m+50,210)).resize((500,400),0),(i%4*504,i//4*404))
        W.save(T+'big.png'); sys.exit()
    if len(sys.argv)>2:
        式乙=做屋(n,'乙')[1]; 条(w[a+5:a+22],裁,1,T+'甲.png',6); 条(式乙[a+5:a+22],裁,1,T+'乙.png',6)
    存(n+'_现在和改后',[o,w],裁); 条(w[a-1:b],裁,1,T+'strip.png',6); 条(w[c:c+44],裁,1,T+'strip2.png',7)
    p,q=差(o),差(w); print(n,'进 最大一步 现在 %.1f 改后 %.1f；出 现在 %.1f 改后 %.1f'%(max(p[a:b]),max(q[a:b]),max(p[c:d]),max(q[c:d]))); print(' 进逐帧 现在',[round(float(v),1) for v in p[a:b]]); print(' 进逐帧 改后',[round(float(v),1) for v in q[a:b]])
