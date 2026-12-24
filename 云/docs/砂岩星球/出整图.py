# 出整颗星球和各大区的图。跑法： "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B 出整图.py
import os,sys,math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw
import 画 as P, 画大区 as A, 星球 as S, 出图 as O
from 出图 import F,INK,PAPER,DIM
from 画 import lch,q,rc,rough,R
BAD=[0]; CK=dict(走=(255,250,240),台阶=(255,250,240),桥=(255,250,240),梯子=(255,206,70),吊筐=(255,206,70),洞=(98,214,200),单向=(238,104,84))
NUM={'tw':'1','js':'2','aq':'3','lg':'4','dk':'5','ds':'6','yh':'7','xk':'8','cc':'9','ms':'10'}
class Auto:
    k=.16                                     # 自己找空位的标签
    def __init__(s,im,box): s.im=im; s.d=ImageDraw.Draw(im); s.u=[]; s.box=box; s.lines=[]; g=np.asarray(im.convert('L')).astype(float); e=np.zeros_like(g); e[:,1:]+=abs(np.diff(g,axis=1))>14; e[1:]+=abs(np.diff(g,axis=0))>14; s.I=np.pad(e.cumsum(0).cumsum(1),((1,0),(1,0)))
    def busy(s,r):                              # 这块地方画了多少东西：尽量别盖住
        a,b,c,e=[int(k) for k in r]; a,b=max(a,0),max(b,0); c,e=min(c,s.im.width),min(e,s.im.height); return s.I[e,c]-s.I[b,c]-s.I[e,a]+s.I[b,a]
    def block(s,r): s.u.append(r)
    def put(s,t,sub,x,y,size=30,far=420,step=16):
        f,g=F(size),F(int(size*.8),False); w=max(s.d.textlength(t,font=f),max([s.d.textlength(k,font=g) for k in sub.split('\n')]) if sub else 0)+24; n=len(sub.split('\n')) if sub else 0; h=size+18+n*int(size*1.08); best=None
        for dy in list(range(-far,far+1,step)):
            for dx in range(-far,far+1,step):
                cx,cy=x+dx,y+dy; r=(cx-w/2,cy-h/2,cx+w/2,cy+h/2)
                if r[0]<s.box[0] or r[1]<s.box[1] or r[2]>s.box[2] or r[3]>s.box[3]: continue
                if r[0]-8<x<r[2]+8 and r[1]-22<y<r[3]+22: continue
                if any(r[0]-6<k[2] and k[0]<r[2]+6 and r[1]-6<k[3] and k[1]<r[3]+6 for k in s.u): continue
                a=(min(max(x,r[0]+10),r[2]-10),r[3] if y>r[3] else r[1] if y<r[1] else cy); a=a if not r[1]<=y<=r[3] else ((r[2] if x>r[2] else r[0]),cy)
                c=math.dist(a,(x,y))+(30 if y<r[1] else 0)+.25*abs(dx)+s.k*s.busy(r)
                for k in s.u:                                     # 引线不许穿过别的标签
                    for i in range(1,10): u,v=a[0]+(x-a[0])*i/10,a[1]+(y-a[1])*i/10; c+=400*(k[0]<u<k[2] and k[1]<v<k[3])
                for (p1,p2) in s.lines: c+=300*cross(a,(x,y),p1,p2)
                if best is None or c<best[0]: best=(c,r,a)
        if not best: BAD[0]+=1; print('  放不下',t); return
        if best[0]>=300: BAD[0]+=1; print('  线会撞',t,round(best[0]))
        s.u.append(best[1]); s.lines.append((best[2],(x,y))); s.todo=getattr(s,'todo',[])+[(best[1],best[2],(x,y),t,sub,f,g,size)]
    def draw(s):
        for r,a,p,*_ in s.todo: s.d.line([a,p],fill=INK,width=3); s.d.ellipse([p[0]-7,p[1]-7,p[0]+7,p[1]+7],fill=PAPER,outline=INK,width=3)
        for r,a,p,t,sub,f,g,z in s.todo:
            s.d.rounded_rectangle(r,8,fill=PAPER,outline=INK,width=2); s.d.text((r[0]+12,r[1]+6),t,font=f,fill=INK)
            for i,k in enumerate(sub.split('\n') if sub else []): s.d.text((r[0]+12,r[1]+12+z+i*int(z*1.08)),k,font=g,fill=DIM)
def cross(a,b,c,d):
    s=lambda p,q_,r:(q_[0]-p[0])*(r[1]-p[1])-(q_[1]-p[1])*(r[0]-p[0]); return s(a,b,c)*s(a,b,d)<0 and s(c,d,a)*s(c,d,b)<0
def wrap(t,n=13):
    if len(t)<=n: return t
    c=[i for i,k in enumerate(t) if k in '，。' and 4<=i<=n]; i=c[-1]+1 if c else len(t)//2+1; return t[:i]+'\n'+wrap(t[i:],n)
def dash(d,a,b,c,w):
    n=max(1,int(math.dist(a,b)//22))
    for i in range(n):
        u,v=i/n,(i+.55)/n; p=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t); d.line([p(u),p(v)],fill=INK,width=w+5); d.line([p(u),p(v)],fill=c,width=w)
def routes(d,r,T,w):
    for rd in sorted(S.REG[r]['roads'],key=lambda k:k[3]=='单向'):
        L=[T(x,y-7) for x,y in S.line(r,rd)]
        if rd[3]=='单向': [dash(d,a,b,CK['单向'],w) for a,b in zip(L,L[1:])]
        else: d.line(L,fill=INK,width=w+5,joint='curve'); d.line(L,fill=CK[rd[3]],width=w,joint='curve')
def gate_lines(d,r,T,w):
    v=S.REG[r]
    for g,(p,x,y) in v['gates'].items():
        a=v['places'][p][1:]; 
        if g in 'WE' or r=='aq' or g=='水路': L=[T(a[0]+(x-a[0])*i/30,(S.G(r,a[0]+(x-a[0])*i/30) if g in 'WE' or '上' in g else a[1]+(y-a[1])*i/30)-7) for i in range(31)]; d.line(L,fill=INK,width=w+5,joint='curve'); d.line(L,fill=CK['走'],width=w,joint='curve')
def title(d,n,name,sub): d.text((30,24),n+'  '+name,font=F(54),fill=INK); d.text((60+d.textlength(n+'  '+name,font=F(54)),44),sub,font=F(30,False),fill=DIM)
def legend(d,x,y):
    for c,t in(('走','地上走、台阶、桥'),('梯子','梯子、吊筐'),('洞','洞里走'),('单向','只能下去')):
        (dash(d,(x,y+18),(x+70,y+18),CK[c],8) if c=='单向' else (d.line([(x,y+18),(x+70,y+18)],fill=INK,width=13),d.line([(x,y+18),(x+70,y+18)],fill=CK[c],width=8))); d.text((x+84,y),t,font=F(28),fill=INK); x+=84+d.textlength(t,font=F(28))+44
SUB=dict(js='长在一座老桥上的集，桥上桥下四层都在卖东西',cc='外面的船停在这儿，警察也住在这儿',dk='人都住在地底下，上面看着是一片空地',xk='一个大圆坑，坑底天天排戏',yh='全星球最平、最白的地方',ds='一整块翻起来的大石头，羊爬得比人高',lg='太阳照不到的一条深沟，往下走越来越凉',ms='沙子埋一层，他们就往上盖一层',aq='上面是一串井口，底下是一条水')
CROP=dict(js=(40,1600),cc=(120,1240),dk=(20,1360),xk=(120,1440),yh=(120,1120),ds=(150,1760),lg=(170,2440),ms=(20,1700),aq=(0,1120))
def region(r,img):
    v=S.REG[r]; k=.62 if r!='lg' else .72; y0,y1=CROP[r]; m=130; w,h=int(v['w']*k),int((y1-y0)*k); im=Image.new('RGB',(w,h+m+90),PAPER); im.paste(img.crop((0,y0,v['w'],y1)).resize((w,h),1).convert('RGB'),(0,m)); d=ImageDraw.Draw(im); T=lambda x,y:(x*k,m+(y-y0)*k)
    title(d,NUM[r],v['name'],SUB[r]+f"。{v['w']}×{v['h']} 像素，方框是一屏"); gate_lines(d,r,T,6); routes(d,r,T,6); legend(d,30,h+m+28)
    L=Auto(im,(8,m+6,w-8,h+m-8)); fx,fy={'js':(1000,470),'cc':(2300,640),'dk':(1530,640),'xk':(2010,860),'yh':(3440,430),'ds':(3080,960),'lg':(1600,1010),'ms':(2330,560),'aq':(1240,170)}[r]; a,b=T(fx,fy),T(fx+480,fy+270); d.rectangle([*a,*b],outline=INK,width=5); d.rectangle([a[0]+5,a[1]+5,b[0]-5,b[1]-5],outline=PAPER,width=2)
    if r=='js':
        import 集市布局 as J
        for x_ in [k[2] for k in J.STALLS]: X,Y=T(x_,J.D(x_)-118); d.polygon([(X-15,Y-22),(X+15,Y-22),(X,Y)],fill=(232,72,96),outline=INK)
        X=w-560; d.polygon([(X,h+m+36),(X+30,h+m+36),(X+15,h+m+60)],fill=(232,72,96),outline=INK); d.text((X+44,h+m+30),'偷窃小游戏的三个摊位',font=F(28),fill=INK)
    P_=dict(sorted(v['places'].items(),key=lambda k:k[0]!='sc')); [L.block((T(*p[1:])[0]-9,T(*p[1:])[1]-13,T(*p[1:])[0]+9,T(*p[1:])[1]+5)) for p in P_.values()]
    for i,p in P_.items(): L.put(p[0],wrap(S.NOTE[r][i]),*T(p[1],p[2]-4),30,560 if r in('lg','ds','ms','js','cc') else 430)
    to={(a if s==0 else b):(b if s==0 else a) for a,b,*_ in S.LINK for s in(0,1)}; nm={('tw.车'):'陶瓦镇 车马店'}
    for g,(p,x,y) in v['gates'].items():
        o=to[f'{r}.{g}'].split('.')[0]; n=next(l[2] for l in S.LINK if f'{r}.{g}' in l[:2]); X,Y=T(min(max(x,14),v['w']-14),y-6); L.put(({'W':'← ','E':'→ '}.get(g,'往里走 '))+S.REG[o]['name'],n,min(max(X,16),w-16),min(Y,h+m-24),26,430)
    L.draw(); im.save(f"{HERE}/区/{NUM[r]}_{v['name']}.png"); print(v['name'],im.size)
# ---------------------------------------------------------------- 警力图：底图压淡，只留路、点和旗
LC={0:(120,170,120),1:(236,170,60),2:(120,50,150)}; LN={0:'没有警察',1:'少：一两个，懒散',2:'多'}
WHY={'js.zj':'人多，税也多','js.gl':'查人的站在楼底下','js.xs':'一个坐着，只看车','cc.tc':'盯着装船','cc.ck':'收上来的东西都在这儿','cc.zd':'都住这儿','cc.jl':'看门的在睡觉','cc.fp':'盯拆船的，常睡着','cc.lk':'一个坐着，看盐车','cc.cd':'一个，在数箱子','yh.zw':'一个，数盐','xk.kt':'两个，不当班，来看戏','tw.che':'一个，住店，晌午睡觉'}
def police(im,TT,xa,ym,ha,A_,B_,s,NUM,front,back):
    for x,y,w,h in(A_,B_,(xa,ym,int(4800*s),ha)): c=im.crop((x,y,x+w,y+h)); im.paste(Image.blend(c,Image.new('RGB',c.size,PAPER),.5),(x,y))
    d=ImageDraw.Draw(im); d.rectangle([0,0,W6,150],fill=PAPER); d.text((30,30),'哪儿有警察',font=F(76),fill=INK); d.text((460,34),'绿的地方可以放松逛。紫的地方警察多，都有别的路绕过去，没有一处非去不可。',font=F(38),fill=INK); d.text((460,88),'地面上看旗子：没有旗就没有警察，一面旗是少，一排旗是多。',font=F(32,False),fill=DIM)
    for r,T in TT.items():
        for rd in S.REG[r]['roads']: k=S.POLR.get((r,rd[0],rd[1]),0); L=[T(x,y-7) for x,y in S.line(r,rd)]; d.line(L,fill=INK,width=(4,12,18)[k],joint='curve') if k else None; d.line(L,fill=LC[k],width=(5,8,14)[k],joint='curve')
    [d.line([TT['tw'](x,y) for x,y in p],fill=LC[0],width=5) for _,p in S.town_lines()]
    L=Auto(im,(10,160,W6-10,im.height-150))
    for r,T in TT.items():
        for i,p in S.REG[r]['places'].items(): k=S.POL.get(r+'.'+i,0); x,y=T(p[1],p[2]-6); z=(8,15,24)[k]; d.ellipse([x-z,y-z,x+z,y+z],fill=LC[k],outline=INK,width=3); L.block((x-z,y-z,x+z,y+z))
    LV={r:max([S.POL.get(r+'.'+p,0) for p in S.REG[r]['places']]) for r in S.REG}
    def big(r,x,y): f,g=F(50),F(32); t=NUM[r]+'  '+S.REG[r]['name']; u={0:'没有',1:'少',2:'多'}[LV[r]]; w=d.textlength(t,font=f)+d.textlength(u,font=f)+80; q_=(x-w/2,y,x+w/2,y+76); d.rounded_rectangle(q_,12,fill=LC[LV[r]] if LV[r]!=0 else (92,138,96)); d.text((q_[0]+20,y+8),t,font=f,fill=PAPER if LV[r]!=1 else INK); d.text((q_[2]-20-d.textlength(u,font=f),y+8),u,font=f,fill=PAPER if LV[r]!=1 else INK); L.block(q_)
    for r in back: big(r,TT[r](S.REG[r]['w']/2,0)[0],A_[1]-90)
    for r in front: big(r,TT[r](S.REG[r]['w']/2,0)[0],B_[1]+B_[3]+14)
    big('aq',xa+4800*s/2,ym+ha+14); tx,ty=3480,A_[1]+A_[3]+50; L.block((tx-20,ty-10,tx+960,ty+400))
    d.text((tx,ty),'一天四段，各在哪儿（一共 16 个）',font=F(42),fill=INK)
    for i,n in enumerate(S.DAY): d.text((tx+240+i*170,ty+70),n,font=F(36),fill=INK)
    for j,(r,v) in enumerate(S.SHIFT.items()):
        y=ty+126+j*52; d.text((tx,y),S.REG[r]['name'],font=F(36),fill=INK)
        for i,n in enumerate(v): d.text((tx+240+i*170,y),str(n) if n else '没有',font=F(36,n>3),fill=LC[2] if n>3 else INK if n else (92,138,96))
    for k,t in WHY.items(): r,p=k.split('.'); P_=S.REG[r]['places'][p]; x,y=TT[r](P_[1],P_[2]-6); L.put(P_[0],wrap(t,9),x,y,30,460)
    L.draw(); y=im.height-66; x=40
    for k in(0,1,2): d.ellipse([x,y,x+40,y+40],fill=LC[k],outline=INK,width=3); d.text((x+54,y),LN[k],font=F(32),fill=INK); x+=110+d.textlength(LN[k],font=F(32))
    im.save(HERE+'/警力图.png'); print('警力图',im.size)
W6=6060
# ---------------------------------------------------------------- 整颗星球
SOIL=dict(js=(.66,.075,48),cc=(.62,.055,50),tw=(.55,.075,36),dk=(.71,.09,74),xk=(.60,.08,30),yh=(.80,.035,45),ds=(.62,.085,34),lg=(.63,.07,44),ms=(.84,.06,74)); 
def road(a,b,w,h,g,n):                          # 两个大区之间的空路，土色从这边慢慢变到那边
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); A_,B_=SOIL[a],SOIL[b]; ga,gb=g; Y=lambda x:ga+(gb-ga)*x/w+7*math.sin(x/170)
    for x in range(0,w,20):
        t=x/w; hb=B_[2]; m=tuple(A_[i]+(B_[i]-A_[i])*t for i in range(3)); q(d,[(x,Y(x)),(x+20,Y(x+20)),(x+20,h),(x,h)],lch(*m))
        for k,o in enumerate((16,44,86,140,215,310,430,580,760,980)): o*=1.0; Y(x)+o<h and rc(d,x,Y(x)+o,x+20,h,lch(max(.30,m[0]-.03*(k+1)*(.93**k)),max(.03,m[1]-.004*k),m[2]-k*1.5))
        rc(d,x,Y(x)-1,x+20,Y(x)+3,lch(m[0]+.14,m[1]*.8,m[2]+14))
    x=w//2; y=Y(x); r=R(len(n)); z=1.6                      # 夸大一点，缩小了才看得见
    if n=='麦子路': [A.pile(d,k,k+170,Y(k),30,(.86,.10,86),k) for k in range(300,1100,200)]; P.ox(d,x,y,1); 
    if n=='赶集路': [(P.basket(d,k,Y(k),30,28),A.F_(d,k+70,Y(k),1,'stand',A.COLS[i%6],hat=(.86,.05,84))) for i,k in enumerate(range(200,1050,210))]; P.ox(d,x,y,1); [(rc(d,k,Y(k)-190,k+5,Y(k),lch(.52,.05,50)),q(d,[(k+5,Y(k)-190),(k+70,Y(k)-172),(k+5,Y(k)-150)],lch(*A.COLS[k%5]))) for k in(120,560,1000)]
    if n=='盐车路': [rc(d,k,Y(k)-1,k+r.randint(20,60),Y(k)+4,lch(.98,.006,80)) for k in range(20,880,70)]; P.ox(d,x,y,-1); rc(d,x+70,y-46,x+190,y-18,lch(.60,.06,54)); A.pile(d,x+76,x+184,y-44,44,(.96,.01,80),4)
    if n=='草人路':
        for i,k in enumerate(range(260,1000,180)): yy=Y(k); rc(d,k,yy-96,k+5,yy,lch(.52,.05,50)); rc(d,k-34,yy-76,k+38,yy-71,lch(.52,.05,50)); q(d,[(k-32,yy-74),(k+36,yy-74),(k+26,yy-26),(k-20,yy-26)],lch(*[(.60,.15,28),(.80,.11,85),(.56,.08,190),(.66,.10,345)][i%4])); d.ellipse([k-12,yy-104,k+16,yy-78],fill=lch(.82,.09,84))
    if n=='旱船路': q(d,[(x-190,y-70),(x+200,y-84),(x+150,y+4),(x-140,y+4)],lch(.56,.06,44)); q(d,[(x-190,y-70),(x+200,y-84),(x+196,y-72),(x-186,y-58)],lch(.72,.06,60)); rc(d,x-6,y-250,x+4,y-70,lch(.52,.05,50)); A.cloth(d,x,y-240,x+180,y-90,4,2); rc(d,x-120,y-118,x-40,y-68,lch(.66,.06,60)); A.window(d,x-96,y-106,22,18)
    if n=='白脚印路': [d.ellipse([k,Y(k)-2,k+14,Y(k)+4],fill=lch(.97,.01,80)) for k in range(30,900,30) if r.random()<1-k/1100]
    if n=='石堆路': [q(d,[(k-a*.7,Y(k)),(k-a*.3,Y(k)-a),(k+a*.25,Y(k)-a*1.08),(k+a*.7,Y(k))],lch(.70-.02*(i%3),.05,50)) for i,(k,a) in enumerate(((240,34),(460,60),(720,128),(960,72),(1180,40)))]
    if n=='篱笆路': [rc(d,k,Y(k)-max(4,86*(1-k/1300)),k+8,Y(k),lch(.56,.05,52)) for k in range(60,1300,38)]
    if n=='秋千路': A.trees(d,x,y,2.6,300,((.52,.07,110),(.60,.08,104),(.70,.08,98)),4,spread=50); rc(d,x+60,y-236,x+190,y-228,lch(.48,.05,46)); [d.line([(x+k,y-230),(x+k,y-44)],fill=lch(.45,.03,50),width=4) for k in(126,170)]; rc(d,x+118,y-46,x+178,y-38,lch(.66,.06,56))
    return im
def planet(tw,pol=False):
    s=.155; front=['yh','tw','js','dk','xk','cc']; back=['ds','lg','ms']; LK={(l[0].split('.')[0],l[1].split('.')[0]):l for l in S.LINK if l[5] in '近远'}; W_=6060; M=30
    def strip(ids,wrapl,H_,gy,x0):               # gy：大区之间的路对齐在这条线上
        w=sum(S.REG[r]['w'] for r in ids)+sum(LK[(a,b)][3] for a,b in zip(ids,ids[1:]))+wrapl[3]; c=A.sky(w,H_,gy); x=0; pos={}; last=ids[-1]; n=ids+[None]; half=wrapl[3]//2
        rd=road(last,ids[0],wrapl[3],H_-gy+900,(900,900),wrapl[2]); c.alpha_composite(rd.crop((half,900-gy if gy<900 else 0,wrapl[3],900-gy+H_ if gy<900 else rd.height)).crop((0,0,wrapl[3]-half,H_)),(0,max(0,gy-900))); x=wrapl[3]-half; ends=[('L',x)]
        for i,r in enumerate(ids):
            v=S.REG[r]; im=(tw if r=='tw' else A.DRAW[r]()); g=v['gates']['W'][2]; y=gy-g; pos[r]=(x,y); c.alpha_composite(road(r,r,v['w'],H_,(gy+30,gy+30),''),(x,0)); r=='tw' and rc(ImageDraw.Draw(c),x,y+v['h']-2,x+v['w'],H_,im.getpixel((v['w']//2,v['h']-3))); top=max(0,-y); c.alpha_composite(im.crop((0,top,v['w'],v['h'])),(x,y+top)); x+=v['w']
            if i<len(ids)-1: l=LK[(r,ids[i+1])]; g2=v['gates']['E'][2]+y; im=road(r,ids[i+1],l[3],H_,(g2,gy),l[2]); c.alpha_composite(im,(x,0)); pos[l[2]]=(x+l[3]//2,g2); x+=l[3]
        g2=S.REG[last]['gates']['E'][2]+pos[last][1]; rd=road(last,ids[0],wrapl[3],H_,(g2,gy),wrapl[2]); c.alpha_composite(rd.crop((0,0,half,H_)),(x,0)); pos[wrapl[2]]=(x+half-60,g2); return c,pos
    HB,GB=3500,1420; HF,GF=2000,1000
    cb,pb=strip(back,LK[('ms','ds')],HB,GB,0); cf,pf=strip(front,LK[('cc','yh')],HF,GF,0)
    top=170; yb=top+190; hb=int(HB*s); ym=yb+hb+230; ha=int(1120*s); yf=ym+ha+300; hf=int(HF*s); im=Image.new('RGB',(W_,yf+hf+250),PAPER); d=ImageDraw.Draw(im)
    xb=(W_-int(cb.width*s))//2; xf=(W_-int(cf.width*s))//2; im.paste(cb.resize((int(cb.width*s),hb),1).convert('RGB'),(xb,yb)); im.paste(cf.resize((int(cf.width*s),hf),1).convert('RGB'),(xf,yf))
    a=A.aq(); k=A.sky(*a.size,430); k.alpha_composite(a); xa=int((xb+pb['lg'][0]*s)-120-4800*s+260); im.paste(k.resize((int(4800*s),ha),1).convert('RGB'),(xa,ym)); d.rectangle([xa,ym,xa+int(4800*s),ym+ha],outline=INK,width=3)
    d.text((M,30),'砂岩星球',font=F(76),fill=INK); d.text((380,34),f'十个大区，{sum(len(v["places"]) for v in S.REG.values())} 个地方。它是个小圆球：横着一直走会绕回来，近的一圈和远的一圈之间也有路。',font=F(38),fill=INK); d.text((380,88),'每一段都是横着看的样子，按同一个比例画；小方框是一屏大小',font=F(32,False),fill=DIM)
    TT={}
    for r in back: TT[r]=lambda x,y,p=pb[r]:(xb+(p[0]+x)*s,yb+(p[1]+y)*s)
    for r in front: TT[r]=lambda x,y,p=pf[r]:(xf+(p[0]+x)*s,yf+(p[1]+y)*s)
    TT['aq']=lambda x,y:(xa+x*s,ym+y*s)
    # 往里走的路
    def curve(A1,B1,c,w=9):
        L=[]; 
        for i in range(41): t=i/40; e=t*t*(3-2*t); L.append((A1[0]+(B1[0]-A1[0])*e,A1[1]+(B1[1]-A1[1])*t))
        d.line(L,fill=INK,width=w+6,joint='curve'); d.line(L,fill=c,width=w,joint='curve'); [d.ellipse([p[0]-12,p[1]-12,p[0]+12,p[1]+12],fill=c,outline=INK,width=4) for p in(A1,B1)]; return L[len(L)//({'岔渠':4,'窖水路':3}.get(l[2],2))]
    mids={}
    for l in S.LINK:
        if l[5]!='里': continue
        (x,g),(y,h)=l[0].split('.'),l[1].split('.'); A1=TT[x](*S.REG[x]['gates'][g][1:]); B1=TT[y](*S.REG[y]['gates'][h][1:]); mids[(l[2],l[0])]=curve(A1,B1,CK['洞'] if l[2] in('水路','岔渠','窖水路') else (255,206,70))
    for r in list(back)+['aq']+front:
        for rd in S.REG[r]['roads']:
            L=[TT[r](x,y-7) for x,y in S.line(r,rd)]; d.line(L,fill=(255,250,240),width=2)
    if pol: return police(im,TT,xa,ym,ha,(xb,yb,int(cb.width*s),hb),(xf,yf,int(cf.width*s),hf),s,NUM,front,back)
    bx,by=3560,yb+hb+60; T_=['近的一圈 79 屏，跑一圈 4 分多钟','远的一圈 41 屏，跑一圈 2 分钟多','从飞船跑到最远的地方，一分半','','省脚的走法：','牛车队，一天停近的一圈四处','木盆，从凉沟漂到陶瓦镇','风帆车，在盐湖上','扮成一样货，被人装车捎走']; d.text((bx,by),'走一趟要多久',font=F(44),fill=INK)
    for i,t in enumerate(T_): d.text((bx,by+66+i*46),t,font=F(34,False),fill=INK if t else DIM)
    L=Auto(im,(10,top+4,W_-10,im.height-100)); L.block((bx,by,bx+640,by+490))
    fr=TT['tw'](2480,640); d.rectangle([fr[0],fr[1],fr[0]+96,fr[1]+54],outline=INK,width=4); d.rectangle([fr[0]-3,fr[1]-3,fr[0]+99,fr[1]+57],outline=PAPER,width=3)
    def big(t,sub,x,y):
        f,g=F(50),F(30,False); w=max(d.textlength(t,font=f),d.textlength(sub,font=g))+36; r=(x-w/2,y,x+w/2,y+112); d.rounded_rectangle(r,12,fill=INK); d.text((r[0]+18,y+8),t,font=f,fill=PAPER); d.text((r[0]+18,y+68),sub,font=g,fill=(236,214,190)); L.block(r)
    for r in back: v=S.REG[r]; x,_=TT[r](v['w']/2,0); big(NUM[r]+'  '+v['name'],SUB[r],x,yb-124)
    for r in front: v=S.REG[r]; x,_=TT[r](v['w']/2,0); big(NUM[r]+'  '+v['name'],SUB.get(r,'烧陶、烧瓦的小镇，飞船停在它左边'),x,yf+hf+12)
    big(NUM['aq']+'  暗渠',SUB['aq'],xa+4800*s/2,ym+ha+14)
    PT=[('js','zj','主街'),('js','ld','鼓楼'),('js','hx','桥洞里的木廊'),('js','sk','牲口市'),('cc','cb','外来的货船'),('cc','zd','警察驻地'),('cc','fc','废船堆'),('ds','gz','罐子林'),('tw','di','飞船'),('tw','che','车马店'),('tw','shu','槐树下'),('tw','yaobei','两根窑烟囱'),('dk','td','鸽塔，地上唯一的高东西'),('dk','xs','杏树院'),('xk','xt','戏台'),('xk','bp','遮阳大布'),('yh','dt','大盐堆'),('yh','zt','澡堂'),('yh','hx','湖心石'),
        ('ds','sd','石头顶，全星球最高'),('ds','lf','挂布的缝'),('ds','yq','羊圈'),('lg','cp','茶棚'),('lg','gd','沟底，水从这儿走'),('ms','fz','风筝台'),('ms','lj','一百年前的老街'),('aq','dg','大缸，里面卖茶'),('aq','tq','淘渠人家')]
    for r in TT:
        for p in S.REG[r]['places'].values(): x,y=TT[r](p[1],p[2]); L.block((x-5,y-8,x+5,y+2))
    for m in mids.values(): L.block((m[0]-8,m[1]-8,m[0]+8,m[1]+8))
    for l in S.LINK:
        if l[2] in pb or l[2] in pf: (o,yy)=(pb[l[2]],yb) if l[2] in pb else (pf[l[2]],yf); xx=(xb if l[2] in pb else xf); X,Y=xx+o[0]*s,yy+o[1]*s-14; L.put(l[2],wrap(l[4],10),X,Y,32,360)
    for r,p,t in PT: v=S.REG[r]['places'][p]; L.put(t,'',*TT[r](v[1],v[2]-(170 if p=='yaobei' else 6)),33,320)
    see={l[2]:l[4] for l in S.LINK if l[4]}; seen=set()
    for (n,a_),m in mids.items():
        if n in seen: continue
        seen.add(n); L.put(n,wrap(see.get(n,'往里走，沿着井口' if n=='渠上路' else '坐木盆漂下来'),12),*m,33,420)
    L.draw(); y=im.height-66; x=40
    for c,t in(((255,206,70),'往里走的路'),(CK['洞'],'水里、洞里走'),((255,250,240),'大区里面的路')): d.line([(x,y+20),(x+80,y+20)],fill=INK,width=15); d.line([(x,y+20),(x+80,y+20)],fill=c,width=9); d.text((x+96,y),t,font=F(32),fill=INK); x+=96+d.textlength(t,font=F(32))+60
    d.text((x,y),'左右两头是接着的：从最右边走出去，就从最左边进来。',font=F(32),fill=INK); im.save(HERE+'/整颗星球.png'); print('整图',im.size)
if __name__=='__main__':
    os.makedirs(HERE+'/区',exist_ok=True); w=sys.argv[1:]
    if not w or 'p' in w: tw=P.scene(False,True,False); planet(tw); planet(tw,True)
    for r in A.DRAW:
        if not w or r in w: a=A.DRAW[r](); b=A.sky(*a.size,A.HOR[r]); b.alpha_composite(a); region(r,b)
    print('标签问题',BAD[0])
