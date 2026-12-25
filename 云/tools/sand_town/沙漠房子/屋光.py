"""屋里打磨用的几样（2026-12-25）。r 是 厚.里。每间只有一处主光：破口 → 光柱 → 落地，别处照离光多远沉下去；单件脚下的影子画在室内这张上（单件的大小和位置不动）。"""
from 厚 import *
def 破(r,x0,x1,y,n=4,seed=0,棍=1,厚_=3):
    """屋顶的破口：边是烂的，看得见屋顶的厚度，搭着一两根没断干净的苇杆。不是一条白杠。"""
    g=np.random.RandomState(seed+71); X,Y=r.X,r.Y; c=(x0+x1)/2; w=(x1-x0)/2; u=(X-c)/w; 下=y+n*(1-np.abs(u)**2.4)+r.lx(4)[None]*3.2+r.lx(2)[None]*1.6
    圈=(np.abs(u)<=1.28)&(Y>=y)&(Y<=下+厚_)&r.M; r.put(圈,'粉',.27+(r.ns(3,2)-.5)*.10,True,True); r.dv(圈&(X>c),.17); r.dv(圈&(Y>=下+厚_-1.2),.07)      # 右边那截断面朝着光
    m=(np.abs(u)<1)&(Y>=y)&(Y<=下)&r.M; r.put(m,'布黄',.86,True,True); q=m&shift(m,2,0,False)&shift(m,-1,0,False)&(Y<=下-1); r.put(q,'布白',.95,True,True)
    for i in range(棍): x=c+w*g.uniform(-.55,.45); r.杆([(x,y),(x+g.uniform(1,3),y+n+g.uniform(1,4))],'木',.19)
def 沉(r,px,py,R=60,d=.10,ax=1.,on=None):
    """离主光越远越沉，边不是正圆；只动墙和远处的东西，留得住形状"""
    D=np.hypot((r.X-px)*ax,r.Y-py)+(r.ns(22,14)-.5)*24; t=np.clip((D-R)/(R*1.1),0,1); m=r.M if on is None else r.M&on; m=m&(r.K!=ID['布白']); r.dv(m&(r.V>.17),-np.floor(d*t*26)/26)
def 晕(r,px,py,R,d,ax=1.,on=None,掺=16):
    """灯和亮处往外化开：边是歪的，不是一圈圈圆"""
    D=np.hypot((r.X-px)*ax,r.Y-py)+(r.ns(17,12)-.5)*掺+(r.ns(6,5)-.5)*掺*.35; r.dv(r.M if on is None else r.M&on,np.floor(d*np.exp(-np.clip(D,0,None)/R)*30)/30)
def 座(r,x0,x1,yb,h=12,往=1,d=.075):
    """单件背后墙上和脚下的影子。往 = 1 光从左边来，影子往右；-1 反过来"""
    X,Y=r.X,r.Y; a,b=(x1-2,x1+h*.42) if 往>0 else (x0-h*.42,x0+2); t=np.clip((yb-Y)/h,0,1); s=(b-a)*(1-t*.55); m=(Y<=yb)&(Y>yb-h)&((X>=a)&(X<=a+s) if 往>0 else (X<=b)&(X>=b-s)); r.dv(m&~r.C,-d); r.dv(m&r.C,-d*.5)
    q=r.box(x0-1,yb-1,x1+1,yb)|(r.box(x0+2,yb-3,x1-2,yb)); r.dv(q,-.09)
def 外头(r,m,日,R=40,地=None):
    """后墙上的窗洞：外头是太阳照着的天。离太阳近的最亮，一档一档，边是歪的。地 = 远处的坡从哪一行开始"""
    d=np.hypot(r.X-日[0],(r.Y-日[1])*1.25)+(r.ns(14,4)-.5)*12; t=np.clip(d/R,0,1.4); r.put(m,'布粉',np.floor((.76-.15*t)*24)/24,False,True); q=m&(d<R*.72); r.K[q]=ID['布黄']; r.V[q]=(np.floor((.92-.18*d/R)*22)/22)[q]; q=m&(d<R*.26); r.K[q]=ID['布白']; r.V[q]=.95
    if 地: q=m&(r.Y>地+r.lx(12)[None]*3); r.K[q]=ID['布粉']; r.V[q]=.54
def 后窗(r,x0,y0,x1,y1,日,R=40,地=None,框='木',台=True):
    """后墙上的一扇窗：左边和上边看得见墙的厚（背光），右边那截墙厚照得到光，底下一条窗台。返回能看出去的那块。"""
    o=r.box(x0,y0,x1,y1); r.put(r.box(x0-2,y0-2,x1+2,y1+2),框,.27+(r.ns(9,3)-.5)*.06,True,True); r.put(o,'粉',.30,True,True); r.put(o&(r.X>x1-3),'黄',.56,True,True); m=r.box(x0+2,y0+2,x1-3,y1); 外头(r,m,日,R,地)
    if 台: q=r.box(x0-3,y1+1,x1+3,y1+3); r.put(q,框,.40,True,True); r.dv(q&(r.Y==y1+1),.20); r.dv(r.box(x0-2,y1+4,x1+4,y1+6),-.06)
    return m
def 柱光(r,p,y1,w,落=True,**k): r.光(p,y1,w,land=落,**k)
def 小图(w,h,seed,画,foot=None):
    """一件小东西，画在自己那么大的图上"""
    q=厚(0,0,w,h,seed,.36,bounce=.03,reach=12,foot=h-1 if foot is None else foot); 画(q); return q.出(rim=False,shade=True)

def 照(a,lx,ly,R=16,k=.16,暖=.6,只=None):
    """小物件「照着光」的那张：光从 (lx,ly) 来，近处亮、朝光的边再亮一点。轮廓一个像素不动"""
    m=a[...,3]>0; H,W=m.shape; Y,X=np.mgrid[:H,:W]+0.; d=np.hypot(X-lx,Y-ly); z=rgb2lab(a[...,:3]); dx=int(np.sign(round((W/2-lx)/max(W,1)*3))); 边=m&(~shift(m,dx,0,False)|~shift(m,0,1 if ly<H/2 else -1,False)); g=k*np.exp(-d/R)*(1.+.7*边); g=np.where(m if 只 is None else m&只,np.floor(g*40)/40,0)
    z[...,0]+=g; z[...,1]+=g*.05*暖; z[...,2]+=g*.16*暖; o=a.copy(); o[...,:3]=np.where(m[...,None],lab2rgb(z),a[...,:3]); return o
def 里窗(r,cx,yb,w,H,seed=0,暗=-.36,板=0.,格=0,花=None,方=False,rd=.25,框=.33):
    """后墙上和外头对着的一扇窗，压得暗，不跟屋里的主光抢。板 = 从左边关过来几成；格 = 几根竖棂；花 = 窗台上那盆草的 x（跟外头是同一盆）"""
    X,Y=r.X,r.Y; o=r.box(cx-w/2,yb-H+1,cx+w/2,yb) if 方 else r.拱(cx,yb,w,H,rd=rd); 圈=(shift(o,-2,0,False)|shift(o,2,0,False)|shift(o,0,-2,False))&~o; r.put(圈,'黄',框+(r.ns(5,4)-.5)*.08,True,True); r.put(o,'粉',.24,True,True); r.put(o&~shift(o,-3,0,False),'黄',框+.09,True,True); 空=shift(o,2,2,False)&shift(o,-3,0,False)&o
    外头(r,空,(cx+w,yb-H-2),w*1.7); r.K[空&(r.K==ID['布黄'])]=ID['布粉']; r.dv(空,暗)
    for i in range(格): x=round(cx-w/2+2+(w-5)*(i+1)/(格+1)); r.put(空&(np.abs(X-x)<.6),'木',.25,True,True)
    if 板: q=空&(X<cx-w/2+2+(w-4)*板+(Y-yb)*.03); r.put(q,'木',.32+(r.ns(2,12)-.5)*.10,True,True); r.dv(q&(np.abs(Y-yb+H*.4)<1),.07)
    if 花 is not None: q=r.poly([(花-2.5,yb-4),(花+2.5,yb-4),(花+1.5,yb),(花-1.5,yb)]); r.put(q,'陶',.36,True,True); [r.杆([(花,yb-5),(花+dx,yb-5-L)],'叶',.27,1) for dx,L in((-3,5),(0,8),(2,6))]
    q=r.box(cx-w/2-3,yb+1,cx+w/2+3,yb+2); r.put(q,'木',.40,True,True); r.dv(q&(Y==yb+1),.12); return 空
