"""2 镇口高台下的绳梯。堵着：上头三节挂着，底下整捆收着，拿一根绳当中勒住，活扣的绳头一根拉到台上、一根垂到沟里（够不着）。
打开：扣一松，捆子往下滚，越滚越小，到底一弹。留下：拉直的梯子，底下两节还带着卷过的弯，软软地搭在地上；勒捆的那根绳挂在台边。"""
from 堵路件 import *
X=-148; 顶,脚=188,555; 框=(-186,170,-108,566)
r0=乱(77); 档=[196.]
while 档[-1]<脚-9: 档.append(档[-1]+r0.uniform(8.6,10.6))
档[-1]=脚-3.
性=[(r0.uniform(-1.3,1.3),r0.uniform(-1.2,1.2),r0.uniform(-1.2,1.0),r0.uniform(-.7,.7)) for _ in 档]      # 斜、左头长、右头长、深浅
def 边(y,往):
    """绳子在两根横档之间往外鼓一点，勒着横档的地方收进来"""
    i=np.clip(np.searchsorted(档,y)-1,0,len(档)-2); a,b=np.array(档)[i],np.array(档)[i+1]; t=np.clip((y-a)/(b-a),0,1); return 往*(6.6+1.25*np.sin(math.pi*t))+.5*np.sin(y/31.)
def 横档(p,x,y,i,晃=0.,短=0.):
    s,a,b,d=性[i%len(性)]; L=-10.2+a+短; R=10.2+b-短
    def f(u,h):
        g=h-s*.09*u-.35*np.sin(u*.5+i); m=(u>L)&(u<R)&(g>-1.45)&(g<1.3); q=3.4+d+(g>.35)*1.7-(g<-.5)*1.3-((u<L+1.2)|(u>R-1.2))*-.9; q=np.where(abs(u-R*.3)<.6,q-1,q); return [(m,'木',q)]
    p.贴(f,x,y)
    for z in (-6.7,6.7):                                       # 两头拿绳子绑死：一道压过横档，影子在下头
        def g(u,h,z=z): h2=h-s*.09*z; m=(abs(u-z)<1.7)&(abs(h2)<2.3); return [(m,'绳',4.3+(h2>.6)*.9-(h2<-1.)*1.8-(u>z+.6)*1.1)]
        p.贴(g,x,y)
def 绳边(p,x,y0,y1,晃=lambda y:0.*y,松=0.):
    Y=p.Y+.5
    for 往 in (-1,1):
        c=x+边(Y,往)+晃(Y); m=(abs(p.X+.5-c)<1.25)&(Y>=y0)&(Y<y1); 股=np.sin((Y+(p.X-c)*1.6)*math.tau/5.2); p.上(m,'绳',3.1+(p.X+.5<c-.2)*.9-(p.X+.5>c+.6)*1.1+(股>.35)*.8)
def 梯(p,到=1e9,晃=lambda y:0.*y,抬=None):
    """从台边挂下来的那一截，放到 到 这一行"""
    到=min(到,脚); 绳边(p,X,顶-6,到,晃)
    for i,y in enumerate(档):
        if y<到-1.5: 横档(p,X+float(晃(np.array([y]))[0]),y+(抬(i) if 抬 else 0),i)
def 台口(p):
    """绳子绕过台子的横木打的结"""
    for z in (-6.6,6.6):
        if z>0: p.贴(lambda u,h:[((abs(u)<1.7)&(h>0)&(h<9),'绳',3.5+(np.floor((h+u*.5)/2.6)%2)*1.1-(u>.7)*1.2)],X+13,190)          # 活扣那根也绕在横木上
        p.贴(lambda u,h:[((abs(u)<2.3)&(h>-1)&(h<10),'绳',3.6+(np.floor((h+u*.5)/2.6)%2)*1.0-(u>.9)*1.4)],X+z,190); p.线([(X+z+1,190),(X+z+2.6,193),(X+z+2,196)],'绳',3.4)
def 捆(p,x,y,n=6,转=0.,勒=True,散=0.):
    """收起来的那一捆：横档一根挨一根，前头压着后头，两边的绳一圈圈鼓出来。n = 还剩多厚；(x,y) 是捆子的上沿正中"""
    H=n*3.7+4; W=9.+n*.35; r=乱(n,31)
    p.贴(lambda u,h:[((abs(u)<W-1)&(h<0)&(h>-H+1),'绳',.9+(np.sin(u*.8+h*.9)>.5)*.7)],x,y+1,转)            # 里头，暗的
    t=math.radians(转); 到=lambda u,h:(x+u*math.cos(t)-h*math.sin(t),y-u*math.sin(t)-h*math.cos(t))
    for 往 in (-1,1):                                          # 两边鼓出来的绳圈，大小错开
        for i in range(max(n-1,1)):
            cy=-3.5-i*3.7*1.02-r.uniform(-.8,.8); R=3.3+r.uniform(-.5,1.1)+散; q=[到(往*(W-2+R*math.cos(a)),cy+R*.95*math.sin(a)) for a in np.linspace(1.75,-1.75,9)]
            p.线(q,'绳',lambda k,o=往:4.6-(k>7)*1.6-(o>0)*.8,2)
    for i in range(n):
        a,b=到(r.uniform(-1.3,1.3),-3.-i*3.7); L=W+r.uniform(-.6,2.2); s=r.uniform(-.09,.09); d=r.uniform(-.7,.6)
        def f(u,h): g=h-s*u-.3*np.sin(u*.45+i); m=(abs(u)<L)&(abs(g)<1.6); return [(m,'木',3.5+d+(g>.4)*1.8-(g<-.6)*1.6+(abs(u)>L-1.3)*1.)]
        p.贴(f,a,b,转)
    if 勒:                                                     # 当中勒两圈，陷进横档之间；前头一个活扣：两只耳朵、一个疙瘩、一截绳头
        for z in (-2.2,1.5): p.贴(lambda u,h,z=z:[((abs(u-z-.06*h-.5*np.sin(h*1.7))<1.1)&(h<1.8)&(h>-H-.8),'绳',4.4-(u>z+.3)*1.3-(h<-H+4)*1.4+(np.sin(h*1.7+1)>.2)*.9)],x,y,转)
        cx,cy=到(.2,-H*.44); p.贴(lambda u,h:[((np.hypot(u,h+1)<5.2),'绳',1.4)],cx,cy)
        for o,g in ((-1,0),(1,1.5)): p.线([(cx,cy-1),(cx+o*4,cy-4+g),(cx+o*7.5,cy-3+g),(cx+o*7.5,cy+1+g),(cx+o*4,cy+2+g),(cx,cy)],'绳',lambda k,o=o:(5.6 if k<9 else 4.2)-(o>0)*.5,2)
        p.线([(cx+1,cy+1),(cx+3,cy+5),(cx+2,cy+9),(cx+4,cy+12)],'绳',5,2)
        p.贴(lambda u,h:[(np.hypot(u*.9,h*1.1)<2.8,'绳',4.4+(h>.5)*1.5-(h<-.9)*1.9)],cx+.5,cy+.5)
    return 到(0,-H)
def 垂绳(p,x,y,到,摆=2.,粗=2):
    """垂下去的一根粗绳，两格宽，一股一股拧着；头上打个疙瘩，散开几缕"""
    Y=p.Y+.5; t=np.clip((Y-y)/(到-y),0,1); c=x+摆*np.sin(t*4.2)*t; m=(abs(p.X+.5-c)<粗/2+.08)&(Y>=y)&(Y<到); p.上(m,'绳',4.0+(p.X+.5<c)*.9-(np.sin((Y+p.X*2)*math.tau/9)>.7)*.5)
    e=x+摆*math.sin(4.2); p.贴(lambda u,h:[(np.hypot(u,h)<2.7,'绳',4.2+(h>.5)*1.2-(h<-.9)*1.6)],e,到)
    for d in (-2,0,2): p.线([(e+d*.3,到+2),(e+d,到+6+abs(d)*-.6)],'绳',3.8)
节=档[3]+4.5
def 堵着():
    p=纸(*框); 台口(p); 梯(p,节); 垂绳(p,X+3,节+22,481,2.4); 捆(p,X,节,7,2.5)
    p.线([(X+1,节+12),(X+13,节+4),(X+14.5,208),(X+13,188)],'绳',lambda i:4.6 if (i//9)%4 else 3.8,1,1.0); return p          # 活扣的另一头，拉到台上
def 松扣():
    p=纸(*框); 台口(p); 梯(p,节); 垂绳(p,X+4,节+30,489,-3.); 捆(p,X+1,节,7,-7,False,1.2); p.线([(X+12,186),(X+16,206),(X+11,222),(X+19,236),(X+15,247)],'绳',5,2); return p
def 放(到,n,转,相):
    p=纸(*框); 台口(p); 晃=lambda y:1.7*np.sin(y/21.+相)*np.clip((y-顶)/90,0,1); 梯(p,到,晃); q=捆(p,X+float(晃(np.array([到]))[0]),到,n,转,False,.6)
    if q[1]<脚-34: 垂绳(p,q[0]+2,q[1]-2,min(q[1]+60,脚-6),4.)
    p.线([(X+12,186),(X+14,204),(X+12,214)],'绳',4.6,2); return p
def 到底():
    p=纸(*框); 台口(p); 梯(p,脚,lambda y:-2.4*np.sin((y-顶)/(脚-顶)*7.5)*np.clip((y-顶)/70,0,1),lambda i:-1.6*((i%2)-.4)*(i>len(档)-9))
    for a,b,c,d in ((1,3,X-14,24),(1,5,X+15,24),(0,8,X,18)): p.贴(灰(a,b,d,False),c,脚+1)
    p.线([(X+12,186),(X+13,204),(X+13.5,216)],'绳',4.6,2); return p
def 通了():
    """拉直了。最底下一节没挂住，软在地上；边上一段松绳盘着；台边吊着勒捆的那根绳，头上还是勒过的弯"""
    p=纸(*框); 台口(p); 梯(p,档[-2]+2,lambda y:.7*np.sin((y-顶)/58.))
    y=档[-2]; p.线([(X-7,y),(X-8.5,y+5),(X-11,脚-1)],'绳',3.6,2); p.线([(X+6,y),(X+8,y+5),(X+7,脚-1)],'绳',3.2,2); 横档(p,X-2,脚-1.6,len(档)-1)
    for k,(l,q) in enumerate(((6.5,0),(5.4,.8),(3.6,-.4))): p.贴(lambda u,h,l=l:[((abs(u)<l)&(h>=0)&(h<1.9+.0*u)&(abs(u)<l-.8*(h>1)),'绳',4.1+(h>1)*.9-(u>l*.4)*1.1-(abs(u)>l-1.2)*.9)],X+16+q,脚-.2-k*1.7)          # 松绳盘了三圈，叠着
    p.线([(X+8,脚-2),(X+11,脚-1)],'绳',3.8,2)
    p.线([(X+12,186),(X+13,199),(X+12.5,207),(X+16,212),(X+13.5,218),(X+16,223)],'绳',lambda i:4.8 if (i//7)%3 else 3.9,2); return p
全=[('0_堵着',堵着),('1_扣松了',松扣),('2_往下滚',lambda:放(300,5,9,0.)),('3_快到底',lambda:放(438,3,-12,2.2)),('4_到底一弹',到底),('5_留下的',通了)]
if __name__=='__main__':
    import sys,os; sys.path.insert(0,os.environ['S']+'/癸'); from 锁 import 拍; o=Image.new('RGB',(6*320,2*540+6))
    for i,(n,f) in enumerate(全):
        p=f(); im=p.图().crop((18,14,66,78)); k=Image.new('RGB',im.size,(214,176,140)); k.paste(im,(0,0),im); 大=globals().setdefault('大',Image.new('RGB',(1460,1040))); 大.paste(k.resize((480,640),0),(i*484,0)) if i<3 else None; im=p.图().crop((10,360,74,396)); k=Image.new('RGB',im.size,(92,44,36)); k.paste(im,(0,0),im); 大.paste(k.resize((640,360),0),((i-4)*650,650)) if i>3 else None
        for j,cy in enumerate((165,330)):
            t=os.environ['S']+f'/癸/锁/新梯_{i}{j}.png'; 拍(-148,400,t,{'rope_ladder':{'upper':[p.裁()]}},cam=[-388,cy],章鱼=False); im=Image.open(t).crop((180,0,287,180 if j==0 else 270)); 
            if j==1: im=im.crop((0,70,107,250))
            o.paste(im.resize((im.width*3,im.height*3),0),(i*322,j*546))
    o.save(os.environ['S']+'/癸/锁/新梯_六拍.png')
    大.save(os.environ['S']+'/癸/锁/新梯_大.png')
