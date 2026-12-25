"""鼓楼的门洞、梁头、台子撑脚、底箱、绳桥两头（2026-12-25，集市街面第 2 轮）。h 是 厚.厚，坐标是集市的。集市_街.py 里的 鼓楼 / 鼓楼_箱 / 绳桥 用。
门洞是正着看进去的一条深过道：拱一圈套一圈，越往里越小越暗，正中间，不露侧墙；尽头一点后街的天光，右边一截楼梯脚往上拐进墙里。
外墙上的斜影子都要有东西：露出来的梁头才有影子，锯掉的只剩一个黑榫眼。"""
from 布绳 import *
def 门洞(h,cx,F,w,H,墙):
    X,Y=h.X,h.Y; 底=F+6; 圈=[(w,H,底,.300),(w-13,H-8,底-1,.215),(w-24,H-17,底-3,.160),(w-34,H-25,底-5,.120)]; A=[h.拱(cx,b,a,c,rd=.55) for a,c,b,_ in 圈]; o=A[0]
    # 拱口一圈石头：十来块，几条缝，不满
    环=h.拱(cx,底,w+13,H+8,rd=.55)&~o&墙; h.dv(环,.040); th=np.arctan2(X-cx,(底-w/2)-Y); g=np.random.RandomState(5)
    for a in(-1.62,-1.05,-.62,-.20,.24,.71,1.20,1.70): h.dv(环&(np.abs(th-a-g.uniform(-.06,.06))*np.hypot(X-cx,Y-(底-w/2))<.6)&(Y<底-14),-.085)
    h.dv(环&(th>-.62)&(th<-.20),.03); h.dv(环&(th>.71)&(th<1.2),-.03); h.dv(环&~shift(环,0,1,False)&(Y<底-w/2),.05); h.投(o,3,.07)
    for i,(q,(a,c,b,v)) in enumerate(zip(A,圈)):
        h.put(q,'黄',v+(h.ns(9,13)-.5)*.035,True,True); h.C|=q
        if i: e=(shift(q,1,0,False)|shift(q,-1,0,False)|shift(q,0,-1,False))&~q&o&(h.lx(9)[None]+h.ly(7)>-.42); h.dv(e,.055+.02*i)      # 每一圈的里沿接着尽头来的光
    # 内壁上几块石头的缝，只在第一圈
    [h.dv(A[0]&~A[1]&(np.abs(Y-y-(np.abs(X-cx)-w/2)*.3)<.6),-.05) for y in(底-22,底-41,底-60)]
    # 尽头：一扇小拱，看得见后街的天和一截屋顶
    ex=cx-7; eb=底-7; e=h.拱(ex,eb,21,37,rd=.5); h.put(e,'布黄',np.where(Y<eb-26,.74,np.where(Y<eb-17,.67,.60)),True,True)
    q=e&(Y>eb-13-3*(X>ex+1)-2*(X>ex+6)); h.put(q,'米',.47,True,True); h.dv(q&(np.abs(X-ex-5)<1)&(np.abs(Y-eb+10)<2),-.16); q=e&(Y>eb-4); h.put(q,'黄',.52,True,True)
    for s,d in((1,.16),(-1,.10)): r=shift(e,s,0,False)&~e&A[3]; h.dv(r,d)
    h.dv(shift(e,0,-1,False)&~e&A[3],.12)
    # 地：光从尽头铺过来，越近越宽越淡
    地=o&(Y>eb)&~e; 宽=11+(Y-eb)*3.1; h.put(地,'黄',.215,True,True); q=地&(np.abs(X-ex-(Y-eb)*.2+h.ly(3)*3)<宽); h.dv(q,.09); h.dv(q&(np.abs(X-ex)<宽*.55)&(Y<eb+5),.10); [h.dv(地&(np.abs(Y-y)<.5)&(h.lx(13)[None]>-.2),-.05) for y in(eb+3,)]
    # 楼梯脚：贴着右边，五级往上，拐进拱肩后头
    内=A[1]; sx=cx+7; 踏=[]
    for i in range(7): 踏.append(内&(X>=sx+i*4.6)&(Y>=eb+3-i*5.4-4.4)&(Y<=eb+4))
    st=np.zeros_like(内)
    for q in 踏: st|=q
    h.投(st,2,.04); h.put(st,'黄',.225+(h.ns(5,5)-.5)*.04,True,True); 顶=st&~shift(st,0,1,False); h.put(顶,'黄',.40+.13*(X<cx+22),True,True); h.put(shift(顶,0,1,False)&st&~顶,'黄',.31,True,True); h.dv(st&~shift(st,1,0,False)&~顶,.075); h.dv(st&(X>cx+27),-.055); h.dv(st&(Y>eb+1),-.03)
    # 扶手绳：下头绕在一根短桩上
    p=h.box(sx-2,eb-16,sx-1,eb+3); h.put(p,'木',.24,True,True); h.dv(p&(X<sx-1.5),.14); 匝(h,sx-1,eb-14,4,2,'席',.40,3,-1); 绳(h,[(sx,eb-14),(sx+14,eb-25),(sx+26,eb-41)],'席',.36,2.)
    return o
def 梁头(h,x,y,长=5,r=3,v=.44):
    """露在墙外的一截圆木：头是亮的，影子跟着它的长短走。"""
    X,Y=h.X,h.Y; q=h.ell(x+.5,y+.5,r-.4,r-.4)
    for i in range(1,长+1): z=shift(q,i,i,False)&~q&h.M; h.dv(z&~shift(q,i-1,i-1,False),-.085 if i<长 else -.05)
    h.put(q,'木',v,True,True); h.dv(q&(Y<y),.13); h.dv(q&((X>x+1)|(Y>y+1)),-.12); h.dv(h.box(x,y,x,y)&q,-.10)
def 榫眼(h,x,y): q=h.box(x,y,x+2,y+2); h.put(q,'黄',.17,True,True); h.dv(shift(q,0,1,False)&~q&h.M,.06)
def 撑(h,a,b,w=2,v=.30):
    """台子底下的一根斜撑：b 是顶在墙上的脚，脚底下垫一块木头，影子落在垫木下头。"""
    q=h.box(b[0]-2,b[1]-1,b[0]+2,b[1]+3); h.投(q,3,.10); h.杆([a,b],'木',v,w); h.put(q,'木',v+.05,True,True); h.dv(q&(h.Y==b[1]-1),.10); h.dv(q&(h.Y>b[1]+2),-.07)
