"""高一屏的大墙怎么不平：一层泥一层泥摞上去的塔（一天摞一层，干了再摞），两头的角翘起来；后来抹过几回新泥，没抹到的地方露着老层；上头淌水冲出沟。
都只差一两档，远看还是一整座塔，近看有东西。"""
import numpy as np
from 厚 import *
def _移(m,dx,dy): return shift(m,dx,dy,False) if 'shift' in globals() else np.roll(np.roll(m,dy,0),dx,1)
def 新泥(h,m,块):
    """后来抹的几大片。块 = [(cx,cy,rx,ry)…]。返回蒙版，边上有一道厚度"""
    p=np.zeros_like(m)
    for i,(cx,cy,rx,ry) in enumerate(块):
        d=((h.X-cx)/rx)**2+((h.Y-cy)/ry)**2+(h.ns(26,15)-.5)*1.1+(h.ns(8,5)-.5)*.45; p|=m&(d<1)
    return p
def 泥层(h,m,cx,hw,y0,y1,块=(),翘=7,高=(16,25),淡=1.):
    """m 里铺泥层；cx、hw 是塔的中线和半宽。每层：上沿鼓出来接光，下沿缩进去压一道影；同一层分两三天，颜色不一样"""
    r=np.random.default_rng(h.seed*17+3); X,Y=h.X,h.Y; u=np.clip((X-cx)/hw,-1.15,1.15); 抬=翘*np.abs(u)**2.6; 泥=新泥(h,m,块); 老=m&~泥; y=y1+3.; k=0
    while y>y0-20:
        H=r.uniform(*高); 上=y-H-抬+h.lx(34)[None]*5+h.lx(9)[None]*1.6; 下=y-抬+(h.lx(34)[None]*0); 下=上+H; b=老&(Y>=上)&(Y<下); t=(Y-上)/H
        断=sorted(r.uniform(-1,1,int(r.integers(1,4)))); 段=sum((u>d+.04*np.sin(Y*.5+k)).astype(int) for d in 断); 色=r.uniform(-.030,.030,5)[段]
        磨=np.clip((h.ns(30,9)-.22)*3.6,0,1)                # 有的地方磨平了，层就看不出来
        h.dv(b,(色+np.where(t<.16,.050,np.where(t<.42,.012,np.where(t<.74,-.012,-.034)))*磨)*淡); 
        if k%4==1: q=b&(段==int(r.integers(0,2)))&(h.ns(16,7)>.30); h.K[q]=ID['粉' if k%8==1 else '席']; h.dv(q,.0 if k%8==1 else -.02)
        沿=b&(Y-上<1.0+(h.lx(6)[None]>.12)); h.dv(沿&(h.ns(11,4)>.32),.045*淡); 底=b&(下-Y<1.6+(h.lx(8)[None]>.05)*1.); h.dv(底&(h.ns(15,5)>.22),-.075*淡)
        for d in 断:                                          # 一天和一天接头的地方：一道斜的缝
            缝=b&(np.abs(X-(cx+d*hw)-(Y-上)*.35-np.sin(Y*.7)*.8)<.8)&(t>.12); h.dv(缝&(h.ns(5,6)>.36),-.045*淡)
        for _ in range(int(r.integers(1,4))):                # 掉了一角：边上亮，里头暗
            a=cx+r.uniform(-.9,.9)*hw; w,g=r.uniform(4,11),r.uniform(2,4.5); q=b&(((X-a)/w)**2+((Y-下-1)/g)**2+(h.ns(4,3)-.5)*.7<1); h.dv(q,-.055*淡); h.dv(_移(q,0,1)&~q&b,.03*淡)
        y-=H; k+=1
    if 泥.any():
        h.dv(泥,.018+(h.ns(40,22)-.5)*.05); 弧=np.sin((np.hypot(X-cx+hw*.8,(Y-y1)*1.3)+h.ns(18,18)*14)*.42); h.dv(泥&(弧>.80)&(h.ns(17,7)>.52),-.026); h.dv(泥&(弧<-.86)&(h.ns(17,7)>.55),.024)      # 手抹的弧
        h.dv(泥&~_移(泥,0,1),.05); h.dv(老&_移(泥,0,1),-.075); h.dv(老&_移(泥,0,2)&~_移(泥,0,1),-.04); h.dv(泥&~_移(泥,1,0),.03)
def 水沟(h,m,L):
    """L = [(x, 从哪, 到哪, 多宽)…]：雨水从上头冲下来的沟，越往下越浅，左边沿接光"""
    X,Y=h.X,h.Y
    for i,(x,a,b,w) in enumerate(L):
        t=np.clip((Y-a)/(b-a),0,1); c=x+np.interp(Y,[a,b],[0,(-1)**i*3])+h.ly(26)*5+h.ly(7)*1.4; W=w*(1-.65*t); q=m&(Y>=a)&(Y<b+h.lx(5)[None]*18)&(np.abs(X+.5-c)<W/2); 浅=1-t*.6; h.dv(q,-.062*浅); h.dv(m&(Y>=a)&(Y<b)&(X+.5-c>=W/2)&(X+.5-c<W/2+1.1)&(h.ns(3,9)>.36),.035*浅)

# ---------------------------------------------------------------- 一整只大陶缸的身子
def 陶身(h,m,L,Q,v,棱=(),波=(),崩=(),碱=None,烟=()):
    """m 是缸身，L、Q 每行的左右边，v 是原来的明暗。纹路都按缸是圆的来排：越靠两边越挤。
    棱 = [y…] 手指一下下捏过的凸棱；波 = [(y0,几道,幅)…] 梳子划的水波；崩 = [(x,y,rx,ry)…] 崩掉的皮；碱 = 泛碱的那条高度；烟 = [(x,y底,y顶,宽)…]"""
    n0=h.n; X,Y=h.X,h.Y; R=(Q-L)/2; u=np.clip((2*X-L-Q)/(Q-L),-1,1); s=np.arcsin(u*.985)*R; 磨=np.clip((h.ns(40,18)-.30)*3.4,0,1)
    h.dv(m,(h.ns(52,1.15)-.5)*.055*(.5+.5*磨)+(h.ns(90,5)-.5)*.045)                       # 拉坯、抹坯留下的横丝
    拍=np.sin(s/8.5+np.floor(Y/12)*2.4+h.ns(20,20)*3)*np.sin(Y/12*np.pi); h.dv(m&(拍>.55)&(h.ns(14,9)>.48),.022); h.dv(m&(拍<-.6)&(h.ns(14,9)>.50),-.026)      # 拍子拍出来的浅坑
    for k,(y,道,幅) in enumerate(波):
        for j in range(道):
            c=y+j*3.4+幅*np.sin(s/(9.5+k*1.7)+k*2+.35*np.sin(s/31.))+h.lx(40)[None]*4; q=m&(np.abs(Y+.5-c)<.78)&(磨*(.6+.8*h.ns(22,12))>.38); h.dv(q,-.075); h.dv(shift(q,0,1,False)&~q&m,.042)
    for k,y in enumerate(棱):
        c=y+h.lx(80)[None]*5+h.lx(18)[None]*1.5; 捏=np.sin(s/3.4+.8*np.sin(s/23.)+k); 高=3.0+.9*捏; t=(Y+.5-c)/高; 在=m&(np.abs(t)<1)&(h.ns(26,30)+.25*磨>.36); h.dv(m&(t>=1)&(Y+.5-c<高+3.2)&shift(在,0,3,False),-.075); h.dv(在,np.where(t<-.45,.085,np.where(t<.25,.030,-.050))+.028*捏*(t>-.5)); h.dv(在&(捏<-.72)&(t>-.6),-.040)
    for i,(x,y,a,b) in enumerate(崩):                                                       # 崩掉一层皮：上沿有影，下沿接光，里头是没烧透的灰芯
        d=((X-x)/a)**2+((Y-y)/b)**2+(h.ns(7,5)-.5)*1.2; q=m&(d<1); h.K[q]=ID['粉' if i%3 else '席']; h.dv(q,-.03+(h.ns(5,4)-.5)*.06); h.dv(q&~shift(q,0,1,False),-.095); h.dv(m&~q&shift(q,0,1,False),.055); h.dv(q&~shift(q,1,0,False),-.05)
    if 碱:
        c=碱+h.lx(70)[None]*8+h.lx(11)[None]*5; q=m&(np.abs(Y-c)<2.2+3.2*(h.ns(15,4)-.3))&(h.ns(9,3)>.42); h.K[q]=ID['米']; h.dv(q,.035); h.dv(m&(Y>c+3),-.022)      # 潮气爬到的那条线
    for x,yb,yt,w in 烟:
        t=np.clip((yb-Y)/(yb-yt),0,1); c=x+t*6+h.ly(20)*8*t; q=m&(Y<=yb)&(Y>yt)&(np.abs(X-c)<w*(.55+.6*t)*(1+.5*(h.ns(9,14)-.5))); h.dv(q,-.075*(1-t)); h.dv(q&(np.abs(X-c)<w*.35),-.045*(1-t))
    h.n=n0
def 提耳(h,x,y,w,H,k,v,断=False):
    """缸肩上的一只大耳：一条泥压上去，两头按扁；底下透着缝。断 = 只剩两头的茬"""
    n0=h.n; X,Y=h.X,h.Y; t=(Y-y)/H
    if 断:
        for yy in (y,y+H): q=((X-x)/(w*.62))**2+((Y-yy)/(w*.5))**2+(h.ns(4,3)-.5)*.7<1; h.投(q,3,.10); h.put(q,k,v); h.dv(q&(Y<yy-1),.10); z=((X-x)/(w*.36))**2+((Y-yy)/(w*.28))**2<1; h.put(z,'粉',v-.02); h.dv(z&~shift(z,0,1,False),-.09)
    else:                                                                                   # 侧着看的一只耳：上头粗、往外拱出去、下头收回来贴住，中间透着缝
        T=np.linspace(-np.pi/2,np.pi/2,60); px=x+w*np.cos(T)**.75; py=y+H/2+H/2*np.sin(T); 粗=2.7+1.7*np.exp(-np.cos(T)*3.2)-.3*np.sin(T); D=np.full(X.shape,99.)
        for a_,b_,r_ in zip(px,py,粗): D=np.minimum(D,np.hypot(X-a_,(Y-b_)*.92)-r_)
        q=D<0; 缝_=(X>=x-1)&((((X-x)/w)**2+((Y-y-H/2)/(H/2))**2)<1)&~q; h.dv(shift(q,4,4,False)&~q&~缝_,-.085); h.K[缝_&h.M]=ID['黄']; h.V[缝_&h.M]=np.minimum(h.V,v-.20)[缝_&h.M]; h.put(q,k,v+(h.ns(3,9)-.5)*.06)
        h.dv(q&~shift(q,0,1,False),.11); h.dv(q&~shift(q,1,0,False)&(Y>y+4),.07); h.dv(q&~shift(q,-1,0,False),-.10); h.dv(q&~shift(q,0,-1,False),-.09)
        for yy in (y,y+H): h.dv((((X-x+1)/5.5)**2+((Y-yy)/4.2)**2<1)&~q&h.M,.035)              # 两头抹平的泥
    h.n=n0
