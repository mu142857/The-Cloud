"""八扇重画的门。python3 -B 新门.py [名字…]，出 待审/新门/<名>/洞影.png、门_0…4.png，和 门/<名>/ 里的同尺寸同名，审过直接盖过去再跑 装门.py。前墙（门框、门槛）不动
每扇从这家人的日子来：谁一天进出多少回、手里抱着什么、门是拿什么拼的"""
import sys; from pathlib import Path
H=Path(__file__).resolve().parent; sys.path[:0]=[str(H.parent/'门')]
from 门画 import *; import 众门; from 门边 import 边 as 门边, 车马上, 合页, 门轴
O=H.parents[2]/'art/sand_town/沙漠房子/待审/门边'; 门夹=H.parents[2]/'art/sand_town/门'
铁=hexs('241613','3a2622','533a33','71544a','92705f','b8937a'); 石=众门.石; 草=众门.草
角=(0,26,50,72,85)
def 度(c,k): return tuple(int(np.clip(v*k,0,255)) for v in c)
def 板面(w,h,宽,seed,色=木,底=4,横=False,差=(0,1,0,0,1,0)):
    """几块板拼的面。板缝只暗两档、不是黑的；每块板自己的深浅、木纹、节疤，板头高矮不齐。横=True 是横着钉的"""
    if 横: return np.ascontiguousarray(板面(h,w,宽,seed,色,底,False,差).transpose(1,0,2))
    r=rnd(seed); a=np.zeros((h,w,4),np.uint8); x=0
    for i,p in enumerate(宽):
        t=底-差[i%6]; box(a,x,0,min(x+p,w),h,色[t]); 
        for _ in range(max(1,p//2)):                                   # 木纹：一段一段慢慢歪的长纹，暗一档或亮一档
            q=x+int(r.integers(0,max(1,p-1))); y=int(r.integers(-8,h-6)); L=int(r.integers(10,max(12,h*2//3))); s=-1 if r.random()<.62 else 1
            for j in range(L):
                if j==L//2 and r.random()<.5: q=min(max(x,q+int(r.integers(-1,2))),x+p-2)
                if 0<=y+j<h and q<w: put(a,q,y+j,色[int(np.clip(t+s,0,6))])
        if p>=5 and h>20:
            if r.random()<.6: ky=int(r.integers(5,h-6)); kx=x+p//2; put(a,kx,ky,色[max(0,t-2)]); put(a,kx-1,ky,色[t-1]); put(a,kx,ky-1,色[t+1]); put(a,kx,ky+1,色[t-1])
        if x>0:
            for y in range(h): put(a,x,y,色[max(0,t-2)]) if x<w else None
            y=int(r.integers(1,max(2,h-8))); L=int(r.integers(5,12)); [put(a,x+1,min(h-1,y+j),色[min(6,t+1)]) for j in range(L) if x+1<w]       # 缝边崩起来的一段
        x+=p
    return a
def 污(a,cx,cy,rx,ry,c,k,seed=0):
    """一块脏、一块磨亮：边上虚，不是圆片"""
    r=rnd(seed); h,w=a.shape[:2]
    for y in range(max(0,int(cy-ry*1.4)),min(h,int(cy+ry*1.4)+1)):
        for x in range(max(0,int(cx-rx*1.4)),min(w,int(cx+rx*1.4)+1)):
            d=((x-cx)/rx)**2+((y-cy)/ry)**2+.22*np.sin(x*.5+y*.33+seed)+.14*np.sin(y*.7-x*.4+seed*2)
            if d<1 and a[y,x,3]: q=k*(1 if d<.35 else .72 if d<.68 else .4); a[y,x,:3]=(a[y,x,:3]*(1-q)+np.array(c)*q).round()
def 蹭(a,cy,ry,c,off):
    """麻袋一趟趟横着蹭过去的一道白：一行行长短不齐，两扇门连着，不是圆斑"""
    h,w=a.shape[:2]
    for y in range(int(cy-ry),int(cy+ry)+1):
        r=rnd(y*7+1); k=.40*(1-((y-cy)/ry)**2)*(.6+.5*r.random()); x0=int(r.integers(0,7)); x1=22-int(r.integers(0,7))
        for x in range(w):
            if x0<=x+off<x1: 混点(a,x,y,c,k)
def 混点(a,x,y,c,k):
    if 0<=x<a.shape[1] and 0<=y<a.shape[0] and a[y,x,3] and k>0: a[y,x,:3]=(a[y,x,:3]*(1-k)+np.array(c)*k).round()
def 厚边(a,色=木,t=4):
    """门扇自己的上沿一线亮、左边贴着合页那条暗、底下一线暗"""
    h,w=a.shape[:2]; box(a,0,0,w,1,色[min(6,t+1)]); box(a,0,h-1,w,h,色[0]); [put(a,0,y,色[max(0,t-1)]) for y in range(1,h-1)]
def 带铰(a,y,L,粗=2):
    """锻出来的长合页：根上宽，到头收成一个尖；两颗钉"""
    for i in range(L):
        g=粗 if i<L-3 else 1; box(a,i,y,i+1,y+g,铁[3 if i<L-2 else 2]); put(a,i,y,铁[4]) if i<L-3 else None; put(a,i,y+g,铁[0])
    for i in (3,max(5,L-5)): put(a,i,y+粗-1,铁[5] if i==3 else 铁[1])
def 转(leaf,deg,沿,左=True):
    """真往里转：门面按角度收窄，越往里越暗；转出来的是这扇门自己的边（沿 = 门边.py 画的一条和它多厚），伸在外头的横档、绳圈跟着出来"""
    if not 左: return 转(leaf[:,::-1],deg,沿)[:,::-1]
    条,厚=沿; 出=max(0,int(np.nonzero(条[...,3].any(0))[0].max())+1-厚)
    h,w=leaf.shape[:2]; s,c=np.sin(np.radians(deg)),np.cos(np.radians(deg)); n=max(2,round(w*c)); d=round(厚*s); out=np.zeros_like(leaf)
    pick=np.minimum((np.arange(n)+.5)*w/n,w-1).astype(int); f=leaf[:,pick].astype(float); u=(np.arange(n)+.5)/n; f[...,:3]*=(1-.16*s-.34*s*u)[None,:,None]
    if deg>80:                                                           # 只剩两三格宽了：百叶、合页压成一格一格的点，抹匀，暗下去
        for x in range(n): q=f[:,x,3]>0; f[q,x,:3]=(f[q,x,:3]*.18+np.median(f[q,x,:3],axis=0)*.82)*.8
    out[:,:n]=f.round()
    if d:
        o=round(出*s) if deg>=70 else 0; 取=[min(厚-1,int((i+.5)*厚/d)) for i in range(d)]+[厚+min(出-1,int((i+.5)*出/o)) for i in range(o)]
        for i,x in enumerate(取):
            if n+i<w: q=条[:,x,3]>0; out[q,n+i,:3]=np.clip(条[q,x,:3]*(.92-.16*s),0,255).round(); out[q,n+i,3]=255
    e=n+d                                                               # 门落在屋里地上的影子：开得越大越短
    高=厚+1; 长=max(2,min(4,厚-1))
    for i in range(长):
        al=round(120*(1-i/长)**1.1)
        for y in range(h-高+round(i*高/长),h):
            if deg and e+i<w and out[y,e+i,3]==0: put(out,e+i,y,影,al)
    return out
def 洞(shape,X0,X1,Y0,Y1,墙色,斜=(.12,.62),深=86):
    """门洞：右边一条墙的厚度吃着光，顶上暗，屋里的东西隐约看得见，外头的光从门口斜着铺进去一片"""
    s=np.zeros((*shape,4),np.uint8); 地=hexs('5c382a','7a4d37','a77450','d3a06e')
    for y in range(Y0,Y1):
        for x in range(X0,X1):
            v=(y-Y0)/(Y1-Y0); d=min(y-Y0-2,(x-X0-2)*1.3); al=深+max(0,60-d*11)-26*v; q=(x-X0)/(X1-X0)-斜[0]+(.95-v)*.42; al-=(54 if .06<q<斜[1]-斜[0]-.06 else 27)*(v>.34)*(1 if v<.62 or q>.12 else .6) if 0<q<斜[1]-斜[0] and v>.34 else 0; s[y,x]=(*影,int(np.clip(al,40,235)))
    厚=3
    for y in range(Y0+2,Y1):                                             # 墙的厚度（右边那面朝着光）
        for i in range(厚): put(s,X1-厚+i,y,度(墙色,(.62,.74,.86)[i]*(.8 if y<Y0+5 else 1)*(1.05 if (y//5)%3==1 else 1)))
    暗=lambda k: tuple(int(墙色[i]*k*.6+(92,46,40)[i]*k*.9) for i in range(3)); box(s,X0,Y0,X0+2,Y1,暗(.62)); box(s,X0,Y0,X1,Y0+2,暗(.5)); box(s,X0+2,Y0+2,X1,Y0+3,影)
    for j,y in enumerate(range(Y1-5,Y1)):
        for x in range(X0+2,X1-厚+(j>2)):
            u=(x-X0)/(X1-X0)+(4-j)*.055; 亮=斜[0]<u<斜[1]; put(s,x,y,地[(3 if j>2 else 2) if 亮 else 1 if j>2 else 0],255 if 亮 or j>0 else 190)
    return s
# ---------------------------------------------------------------- 八家
def 瓦匠家(w,h):
    """一天抱着湿坯进出几十趟，手上全是泥：拿胳膊肘和脚开门。门是两块厚板，手高的地方糊着干了的泥，脚踢的地方钉了一片旧瓦"""
    l=板面(w,h,[7,8,7],201,底=4); 泥色=(196,158,130)
    for y in (6,): box(l,1,y,w-1,y+3,木[5]); box(l,1,y,w-1,y+1,木[6]); box(l,1,y+3,w-1,y+4,木[2]); put(l,4,y+1,木[2]); put(l,w-5,y+1,木[2])
    污(l,w-7,h*.40,5,4.4,泥色,.5,1); 污(l,6,h*.5,3.2,5,泥色,.24,7)
    for i,L in enumerate((4,6,5,3)): [混点(l,w-11+i*2,int(h*.40)+3+j,泥色,.62-.08*j) for j in range(L)]                                       # 四根手指往下一抹
    y=h-10
    for i,(x,q) in enumerate(((1,7),(8,6),(14,w-15))):                                                                                                   # 三片旧瓦当踢脚，高矮不齐
        t=(2,1,2)[i]; dy=(0,1,0)[i]; box(l,x,y+dy,x+q,h-1,瓦[t]); box(l,x,y+dy,x+q,y+dy+1,瓦[3]); box(l,x+q-1,y+dy+1,x+q,h-1,瓦[0]); put(l,x+q//2,y+dy+2,木[1]); box(l,x+1,h-3,x+q-1,h-2,瓦[max(0,t-1)])
    污(l,w*.6,h-4,5,3,泥色,.3,9); 把手(l,w-5,round(h*.43),'瓦'); 厚边(l); 门轴(l,泥[1:],1); return [(l,True,round(h*.43))]
def 银行(w,h):
    """最重的一扇。关着门办事，来人先敲，里头拉开小窗看一眼：眼睛高的地方一扇小窗，窗沿让手搭得发亮"""
    l=板面(w,h,[7,7,7],211,底=3); 
    for x0,x1 in ((0,3),(w-3,w)): box(l,x0,0,x1,h,木[3]); [put(l,x0,y,木[4]) for y in range(h)]; [put(l,x1-1,y,木[1]) for y in range(h)]
    for y,g in ((3,4),(h-7,5)): box(l,0,y,w,y+g,铁[2]); box(l,0,y,w,y+1,铁[4]); box(l,0,y+g-1,w,y+g,铁[1]); box(l,0,y+g,w,y+g+1,木[1]); [ (box(l,x,y+1,x+2,y+3,铁[4]),put(l,x+1,y+2,铁[1])) for x in (2,w//2-1,w-4)]
    x0,x1,y=5,w-5,10; box(l,x0-1,y-1,x1+1,y+7,木[4]); box(l,x0-1,y-1,x1+1,y,木[5]); box(l,x0,y,x1,y+6,影); box(l,x0,y+1,x1-3,y+6,木[3]); box(l,x0,y+1,x1-3,y+2,木[2]); box(l,x1-4,y+1,x1-3,y+6,木[5]); box(l,x0+2,y+3,x0+5,y+4,木[5]); box(l,x0+2,y+4,x0+5,y+5,木[1])      # 小窗的拉板没拉严，右边露着一条黑
    box(l,x0-2,y+7,x1+2,y+9,木[5]); box(l,x0-2,y+7,x1+2,y+8,木[6]); box(l,x0+1,y+7,x1-2,y+8,hexs('c9a274')[0]); box(l,x0-2,y+9,x1+2,y+10,木[1])                      # 窗沿，胳膊肘搭亮的
    m=h-12; box(l,w-8,m-2,w-4,m+3,铁[2]); box(l,w-8,m-2,w-4,m-1,铁[4]); box(l,w-8,m+2,w-4,m+3,铁[0]); box(l,w-6,m,w-5,m+2,影); 污(l,7,m,4,3,(170,120,90),.25,3); 厚边(l,t=3); return [(l,True,m)]
def 车马店(w,h):
    """牲口认门。上半扇白天一直敞着，扣在里头，牛脖子能伸出来；下半扇拦着，顶上一条让牲口啃得坑坑洼洼、蹭得发白"""
    m=17; l=np.zeros((h,w,4),np.uint8); b=板面(w,h-m,[6,5,6,6],221,底=4); l[m:]=b; r=rnd(5)
    for x in range(w): n=(0,0,0,1,1,2,2,2,2,1,1,1,1,0,0,0,0,1,1,1,1,0,0,0)[x%24]; l[m:m+n,x]=0; [put(l,x,m+n+j,(hexs('bd9168')[0],hexs('a2775a')[0],木[5])[j]) for j in range(3)]      # 啃过的上沿
    box(l,1,m+6,w-1,m+9,木[5]); box(l,1,m+6,w-1,m+7,木[6]); box(l,1,m+9,w-1,m+10,木[2]); box(l,1,h-6,w-1,h-3,木[5]); box(l,1,h-6,w-1,h-5,木[6]); box(l,1,h-3,w-1,h-2,木[2])
    n=h-6-(m+9)
    for i in range(n): x=2+round(i*(w-7)/(n-1)); y=m+9+i; box(l,x,y,x+5,y+1,木[5]); put(l,x+4,y,木[6]); put(l,x-1,y,木[2])                                      # 斜撑从上合页拉到下角
    污(l,w*.5,h-3,9,3,(150,112,86),.4,6); 带铰(l,m+7,8); 带铰(l,h-5,8)
    for i,(x,y) in enumerate(((0,0),(1,0),(2,0),(3,1),(3,2))): put(l,w-5+x-1,m+11+y,铁[5 if i<3 else 3])                                                    # 弯钩：扣在门框上
    [put(l,0,y,木[3]) for y in range(m+3,h-1)]; box(l,0,h-1,w,h,木[0]); u=板面(w,m-1,[6,5,6,6],227,底=3); box(u,0,0,w,1,木[5]); box(u,1,m-6,w-1,m-3,木[4]); box(u,1,m-6,w-1,m-5,木[5]); box(u,0,m-2,w,m-1,木[1]); 带铰(u,4,7); return [(l,True,m+10)],u
def 漂姐家(w,h):
    """屋里常年是湿衣裳，门得透气：上半截是百叶的斜条，下半截一块板，水泼得发白，脚下一截总是潮的"""
    白=hexs('3a2420','573c31','6f5143','856452','987661','ac8a72','c09f83'); l=板面(w,h,[7,6,7],231,色=白,底=4)
    for x0,x1 in ((0,3),(w-3,w)): box(l,x0,0,x1,h,白[4]); [put(l,x0,y,白[5]) for y in range(h)]; [put(l,x1-1,y,白[2]) for y in range(h)]
    m=h-14
    for y in range(3,m):                                                                                                                                  # 百叶：每片三行，亮沿、面、缝；有一片掉了一头，歪着
        j=(y-3)%4; i=(y-3)//4; c=(白[5],白[4],白[3],白[1])[j]
        for x in range(3,w-3): put(l,x,y,c)
        if j==1: [put(l,x,y,白[3]) for x in range(4+(i*5)%7,9+(i*5)%7)]
    y=3+4*2
    for x in range(3,w-3): d=round((x-3)*3/(w-7)); box(l,x,y,x+1,y+4,白[0]); put(l,x,y+d,白[5]); put(l,x,y+d+1,白[4]) if y+d+1<y+5 else None
    for yy,g in ((0,3),(m,3),(h-4,4)): box(l,0,yy,w,yy+g,白[4]); box(l,0,yy,w,yy+1,白[6]); box(l,0,yy+g-1,w,yy+g,白[2])
    线=h-6
    for x in range(w):
        for y in range(线-(1 if (x*7)%11<4 else 0)-(1 if 6<x<13 else 0),h): l[y,x,:3]=(l[y,x,:3]*.62+np.array((78,52,46))*.38).round()
    [put(l,w-5+(1 if j in (3,4) else 0),m+4+j,粉[5 if j<4 else 4]) for j in range(6)]; box(l,w-6,m+1,w-4,m+4,白[1]); put(l,w-6,m+1,白[6]); put(l,w-5,m+2,白[6]); 合页(l,5,'皮'); 合页(l,m+6,'皮',1); box(l,0,h-1,w,h,白[0]); return [(l,True,m+1)],None,dict(边=白,底=4)
def 通铺西门(w,h):
    """赶路的人住一宿就走，门坏了随手拿东西钉：一张旧板车的车厢板横过来当门，短了一截，底下漏着屋里的光"""
    l=np.zeros((h,w,4),np.uint8); n=h-6; b=板面(w,n-2,[6,8,5,9,6],241,底=4,横=True,差=(1,0,-1,1,0,2)); l[2:n]=b; r=rnd(8)
    漆=(116,128,96)
    for y in range(2,n):                                                                                                                                  # 车厢板上的旧漆，剩几片
        for x in range(w):
            v=2 if 6<=x<w-6 and 9<=y<14 and x<13+1.8*np.sin(y*2.1) and not(x>10 and y==9) else 0
            if v>1.2 and 8<y<16: l[y,x,:3]=(l[y,x,:3]*.62+np.array(漆)*.38).round()
    for x0,t in ((2,5),(w-6,4)): box(l,x0,1,x0+4,n+1,木[t]); [put(l,x0,y,木[6]) for y in range(1,n+1)]; [put(l,x0+3,y,木[2]) for y in range(1,n+1)]; [put(l,x0+1+(q%2),y,铁[1]) for q,y in enumerate((5,13,19,28))]
    for x in range(w): k=(0,0,1,1,0,2,1,0,0,1,0)[x%11]; l[n+1-k:n+2,x]=0 if not (2<=x<6 or w-6<=x<w-2) else l[n+1-k:n+2,x]
    污(l,w*.5,n-4,8,4,(150,106,80),.3,5); 把手(l,w-4,round(h*.44),'绳'); 合页(l,6,'鞋底'); 合页(l,n-7,'绑',1); return [(l,True,round(h*.42))]
def 粮行(w,h):
    """扛着粮袋进出，一扇不够宽，做成对开的。肩膀高的地方让麻袋蹭得又光又白；右边那扇底下锯了个猫洞"""
    a=w//2; L=[]
    for i,q in enumerate((a,w-a)):
        l=板面(q,h,[6,q-6] if i==0 else [5,q-5],251+i,底=4)
        for y in (4,h//2+3,h-8): box(l,0,y,q,y+3,木[5]); box(l,0,y,q,y+1,木[6]); box(l,0,y+3,q,y+4,木[2])
        蹭(l,h*.31,6.5,(200,160,122),i*a); 厚边(l)
        L.append(l)
    l,r_=L; [put(l,a-1,y,木[1]) for y in range(1,h)]; [put(r_,0,y,木[5]) for y in range(1,h)]
    for y in range(h-10,h-1):                                                                                                                              # 猫洞：圆顶，边上磨亮
        d=max(0,2-(y-(h-10))); [put(r_,x,y,影) for x in range(3+d,9-d)]; put(r_,2+d,y,hexs('b98c62')[0]); put(r_,9-d,y,木[5])
    box(r_,5,h-11,7,h-10,hexs('b98c62')[0]); 把手(l,a-3,round(h*.47),'环'); 带铰(l,5,7); 带铰(l,h-7,7)
    f=r_[:,::-1].copy(); 带铰(f,5,6); 带铰(f,h//2+4,6); r_=f[:,::-1]; return [(l,True,round(h*.47)),(r_,False,None)]
def 写信的(w,h):
    """替人写信要亮：上半截糊纸的格子，里头点着灯，纸透着黄；有一格破了，拿写废的信补上。门板上留着没人来取的两封"""
    l=板面(w,h,[8,7,7],261,底=4); 纸=hexs('7d5c45','9d7857','b9946a','cdab7c','dcc094'); m=26
    for x0,x1 in ((0,3),(w-3,w)): box(l,x0,0,x1,h,木[4]); [put(l,x0,y,木[5]) for y in range(h)]; [put(l,x1-1,y,木[2]) for y in range(h)]
    box(l,3,3,w-3,m,木[2]); 列=((3,8),(9,13),(14,w-3)); 行=((4,10),(11,18),(19,m-1))
    for i,(x0,x1) in enumerate(列):
        for j,(y0,y1) in enumerate(行):
            for y in range(y0,y1):
                for x in range(x0,x1): d=np.hypot((x-w*.42)/9,(y-15)/11); put(l,x,y,纸[int(np.clip(round(4-d*2.4+.4*np.sin(x*.9+y*.5)),0,4))])
            box(l,x0,y0,x1,y0+1,纸[0 if j==0 else 1])
    x0,x1=列[2]; y0,y1=行[1]; box(l,x0+1,y0+1,x1,y1-1,纸[3]); box(l,x0+1,y1-2,x1,y1-1,纸[1]); [box(l,x0+2,y0+2+q*2,x1-1-(q%2),y0+3+q*2,纸[1]) for q in range(2)]                               # 补上去的旧信，字迹是两道短的
    x0,x1=列[0]; y0,y1=行[2]; put(l,x0,y1-1,影); put(l,x0,y1-2,影); put(l,x0+1,y1-1,影)                                                                                # 纸角戳破了一点
    box(l,0,0,w,3,木[5]); box(l,0,0,w,1,木[6]); box(l,0,m,w,m+3,木[5]); box(l,0,m,w,m+1,木[6]); box(l,0,m+3,w,m+4,木[2]); box(l,0,h-5,w,h-1,木[4]); box(l,0,h-5,w,h-4,木[5])
    for x,y,a,b,t in ((5,m+6,7,5,3),(8,m+9,8,5,2)): box(l,x,y,x+a,y+b,纸[t]); box(l,x,y,x+a,y+1,纸[t+1]); box(l,x,y+b,x+a,y+b+1,木[2]); [put(l,x+a//2-abs(q),y+2-abs(q)//2,纸[t-1]) for q in range(-2,3)]
    污(l,w-5,m+7,3,4,(200,150,110),.4,3); box(l,w-5,m+5,w-3,m+10,木[2]); [put(l,w-5,m+5+q,铜[3 if q<2 else 2]) for q in range(4)]; 带铰(l,6,3); 带铰(l,h-12,6); box(l,0,h-1,w,h,木[0]); return [(l,True,m+7)]
def 淘渠人家(w,h):
    """渠一涨水就漫进来：门口常年插着一块挡水板，进出都跨过去。门是从渠里捞的船板拼的，每块木头吸水不一样，黑到的高度也不一样，水顺着木纹往上洇"""
    宽=[4,5,4,5,4]; l=板面(w,h,宽,271,底=4,差=(0,1,0,-1,1,0)); 高=(22,14,27,18,12); 板=np.repeat(np.arange(5),宽)[:w]; r=rnd(31); 湿=np.array((46,38,30))
    for x in range(w):
        b=板[x]; 根=h-高[b]-int((0,3,1,6,2,0,4,1)[(x*5+b*3)%8]); 尖=int(r.integers(3,8))                                                  # 每一列木纹洇到哪儿，不齐
        for y in range(max(0,根-尖),h):
            k=.20 if y<根 else .42 if y<根+4 else .56 if y<h-12 else .64; l[y,x,:3]=(l[y,x,:3]*(1-k)+湿*k).round()
    for x in range(w):                                                                                                                                   # 板头是船帮削下来的斜口，上头漏一点光
        n=max(0,3-x//4) if x<13 else 0; l[:n,x]=0; put(l,x,n,木[5])
    for x in range(1,w-1): y=9+round(x*2/w); box(l,x,y,x+1,y+3,木[5]); put(l,x,y,木[6]); put(l,x,y+3,木[2])
    把手(l,w-4,18,'绳'); 合页(l,14,'船绳')
    挡=np.zeros((h,w,4),np.uint8); b=板面(w,9,[5,4],277,底=4,横=True); 挡[h-9:]=b; box(挡,0,h-9,w,h-8,木[6]); 污(挡,w*.45,h-9,7,1.6,(214,176,132),.6,2); [put(挡,x,y,(66,54,38)) for x in range(w) for y in range(h-2-(1 if 4<x<11 or x>17 else 0),h)]; box(挡,0,h-1,w,h,木[0])
    for x in (2,w-4): box(挡,x,h-9,x+2,h,木[3]); [put(挡,x,y,木[5]) for y in range(h-9,h)]
    return [(l,True,20)],None,dict(挡=挡)
def 赶鸟人家(w,h):
    """一早出去赶鸟，门上那根横杆倒成了鸟站的地方：杆子底下一道道白的。门是劈开的柳条编的，断过一根，新补的那根颜色浅"""
    l=np.zeros((h,w,4),np.uint8); l[:]=(*木[1],255); r=rnd(281)
    for x in range(w):                                                                                                                                   # 柳条一根根横着走，绕过竖桩时一前一后，所以是弯的、连着的，不是一截截
        for y in range(h):
            t=(y+1.3*np.sin((x-3)*np.pi/5+(0 if ((y+1)//3)%2 else np.pi))*.8)/2.6; 行=int(np.floor(t)); u=t-行; 前=np.sin((x-3)*np.pi/5+行*np.pi)>0; 色=(3,2,3,3,2,4,3,2,3,3,2,3,3)[行%13]
            l[y,x]=(*混色(草[int(np.clip(色+(1 if u<.4 and 前 else 0)-(1 if u>.72 else 0),0,5))],木[int(np.clip(色+(1 if u<.4 else 0)-(1 if u>.72 else 0),0,6))],.5),255)
    for x0 in (0,w-3): box(l,x0,0,x0+3,h,木[4]); [put(l,x0,y,木[5]) for y in range(h)]; [put(l,x0+2,y,木[2]) for y in range(h)]
    box(l,0,0,w,2,木[4]); box(l,0,h-3,w,h,木[3]); box(l,0,h-3,w,h-2,木[4]); y=8; box(l,0,y,w,y+3,木[5]); box(l,0,y,w,y+1,木[6]); box(l,0,y+3,w,y+4,木[1]); 白=(188,170,146)
    for x,k,L in ((4,.75,8),(5,.55,5),(9,.6,4),(12,.8,10),(13,.7,7),(16,.5,3)): [混点(l,x+(1 if q>5 and x==12 else 0),y+q,白,k-.045*q) for q in range(L)]                                         # 鸟粪，从杆子上往下淌
    把手(l,w-4,18,'绳'); 合页(l,5,'绑'); 合页(l,h-9,'绑',1); 厚边(l); return [(l,True,18)]
def 糖铺(w,h):
    """糖招苍蝇，上半截绷着纱；来买糖的都是小孩，门腰那根横木让小手推得漆都没了，黏黏地发亮"""
    枣=hexs('32150f','4b2119','672f24','803f31','985441','b06e56'); l=板面(w,h,[7,8,7],291,色=枣+枣[5:],底=3); m=26; 纱=hexs('2b1613','3a211b','4a2e26','5b3c31','6e4d3f')
    for y in range(4,m):
        for x in range(3,w-3): v=1.6+.9*np.sin((x+y*.55)*.33+.6)+.35*np.sin(x*1.1-y*.4); put(l,x,y,纱[int(np.clip(round(v),0,4))])                                  # 绷紧的纱，斜着一道亮
    for x0,b,t,c in ((4,5,8,瓦[1]),(10,4,6,(96,62,44)),(15,4,9,瓦[1])): y=m-2; [put(l,x,yy,度(c,.86 if x>x0 else 1.05)) for x in range(x0,min(w-3,x0+b)) for yy in range(y-t+(1 if x in (x0,x0+b-1) else 0),y)]      # 纱后头柜上的糖罐，只看得见影
    for i in range(5): [put(l,w-4-q,4+i,枣[1] if q<4-i else 纱[0]) for q in range(5-i)]; put(l,w-4-(5-i),4+i,纱[4])                                                       # 右上角纱脱了一角，卷下来
    for x0,x1 in ((0,3),(w-3,w)): box(l,x0,0,x1,h,枣[3]); [put(l,x0,y,枣[4]) for y in range(h)]; [put(l,x1-1,y,枣[1]) for y in range(h)]
    box(l,0,0,w,4,枣[3]); box(l,0,0,w,1,枣[5]); box(l,0,3,w,4,枣[1]); box(l,0,m,w,m+5,枣[3]); box(l,0,m,w,m+1,枣[5]); box(l,0,m+4,w,m+5,枣[1])
    for x in range(3,w-1):                                                                                                                                    # 小手推的那一截：漆磨没了，露出木头
        e=1 if x<6 or x>w-4 else 0; [put(l,x,y,木[5 if y==m+1+e else 4]) for y in range(m+1+e,m+4)]
    污(l,w-7,m+2,4,1.6,(214,176,128),.5,4); 污(l,w-8,m+8,3.4,3.4,(150,96,66),.35,6); 污(l,6,m+9,2.6,3,(150,96,66),.25,8)
    for x in range(w): n=(3,3,4,4,4,5,5,4,3,3,3,4,5,6,6,5,4,4,3,3,4,4)[x%22]; [put(l,x,y,木[3 if y>h-3 else 4]) for y in range(h-n,h)]                                   # 门脚的漆踢光了
    合页(l,8,'铜片'); 合页(l,h-12,'铜片'); 厚边(l,枣,3); return [(l,True,m+2)],None,dict(边=枣+枣[5:],底=3)
def 布庄(w,h):
    """怕灰怕潮，门拿零头布絮了棉花包起来，外头两道木条压着。抱着布卷进出，肩膀那块蹭得发亮；底下一角磨破了，露着木头"""
    l=板面(w,h,[7,8,7],301,底=2); 褐=hexs('46302a','5c4037','755346','8d6858','a58070','b99684'); 赭=hexs('4e3823','66492e','80603d','99774f','b08e64','c4a67d'); 灰=hexs('3d3a2c','524d3b','6a634d','827a62','9a9179','b0a78e')
    段=((0,16,((0,13,褐),(13,w,赭))),(16,33,((0,9,灰),(9,w,褐))),(33,h,((0,15,赭),(15,w,灰))))
    for y0,y1,列 in 段:
        for x0,x1,c in 列:
            for y in range(y0,y1):
                for x in range(x0,x1):
                    a,b=(x-x0+.5)/(x1-x0),(y-y0+.5)/(y1-y0); 鼓=1-max(abs(a-.44)*2,abs(b-.42)*2)**2.6; v=1.0+2.4*鼓+.7*(.5-a)+.8*(.5-b)+.45*np.sin(x*.8+y*.5+x0)*(1-鼓); put(l,x,y,c[int(np.clip(round(v),0,5))])
            for y in range(y0+2,y1-2):                                                                                                                        # 缝口上揪出来的两三道褶
                if y in (y0+4,y0+10): [put(l,x0+1+q,y+q//2,c[2]) for q in range(3 if y==y0+4 else 4) if y+q//2<y1-1]
    污(l,w-8,20,5,6,(196,164,138),.32,5)
    for x in range(8):                                                                                                                                        # 磨破的那角：布边卷着，里头是木头
        for y in range(h-9+x,h): put(l,x,y,木[2 if (x+y)%5 else 1])
        put(l,x,h-10+x,赭[4]); put(l,x,h-11+x,赭[5]); put(l,x,h-9+x,木[0])
    for y in (15,32): box(l,0,y,w,y+3,木[4]); box(l,0,y,w,y+1,木[6]); box(l,0,y+3,w,y+4,度(褐[0],.9)); [ (put(l,x,y+1,木[2]),put(l,x+1,y+1,木[6])) for x in (3,12,w-4)]
    把手(l,w-4,25,'绳'); [put(l,0,y,木[1]) for y in range(1,h)]; box(l,0,h-1,w,h,木[0]); return [(l,True,25)]
def 敲鼓的家(w,h):
    """做鼓的人家：门板就是箍鼓身剩下的弧板，一块块鼓出来，绳箍勒着；当中绷一张退下来的旧鼓皮，来人拍它"""
    l=np.zeros((h,w,4),np.uint8); 宽=[4,5,6,5,4]; x0=0; r=rnd(311); cx,cy,R=w/2-.5,h*.42,9
    for i,b in enumerate(宽):
        for x in range(x0,min(w,x0+b)):
            u=(x-x0+.5)/b; 圆=(1-abs((x+.5)/w-.46)*1.9)*1.5; 
            for y in range(h): v=2.5+圆+1.0*np.sin(np.pi*min(1,u*1.15))-(.9 if x==x0+b-1 else 0)+(.6 if np.sin(y*.13+x*2.1+i)>.93 else 0)-(.7 if np.sin(y*.09+x*1.7+i*2)>.9 else 0); put(l,x,y,木[int(np.clip(round(v),0,6))])
        x0+=b
    弧=lambda x,y: y+round(3*(1-((x+.5-w/2)/(w/2))**2))
    for y0 in (3,h-11):
        for x in range(w): [put(l,x,弧(x,y0)+k,草[(4,3,2)[k]-(1 if (x+k)%4==0 else 0)]) for k in range(3)]; put(l,x,弧(x,y0)+3,木[1])
    for i in range(8):                                                                                                                                         # 从箍上斜拉到鼓皮的绳，每根都连着两头
        上=i<4; f=(i%4+.5)/4; xa=round(2+f*(w-5)); ya=弧(xa,3)+3 if 上 else 弧(xa,h-11)-1; t=(-(.80-.53*(i%4)) if 上 else (.80-.53*(i%4))); an=-np.pi/2+(f-.5)*2.0 if 上 else np.pi/2-(f-.5)*2.0; xb,yb=cx+np.cos(an)*R,cy+np.sin(an)*R; n=int(max(abs(xb-xa),abs(yb-ya)))
        for q in range(n+1): x,y=round(xa+(xb-xa)*q/max(n,1)),round(ya+(yb-ya)*q/max(n,1)); put(l,x,y,草[3 if 上 else 2])
    for y in range(h):
        for x in range(w):
            d=np.hypot(x-cx,y-cy)
            if d<R+1.3: 磨=np.hypot((x-cx-1.5)/4.6,(y-cy-1)/3.8)+.2*np.sin(x*1.1+y*.7); put(l,x,y,木[1] if d>=R+.4 else 草[4 if y<cy else 2] if d>R-.8 else 皮[4] if 磨<.75 else 皮[3] if 磨<1.35 or y<cy-4 else 皮[2])
    for q in range(6): put(l,round(cx-6+q*.8),round(cy+3+q*.45),皮[1])                                                                                                       # 裂过一道，没补
    合页(l,14,'皮'); 合页(l,h-15,'皮',1); 厚边(l); return [(l,True,round(h*.62))]
def 混色(a,b,k): return tuple(int(a[i]*(1-k)+b[i]*k) for i in range(3))
皮=众门.皮
八={'瓦匠家':(瓦匠家,'sand_huaishu/houses/yan',(.1,.55)),'银行':(银行,'sand_huaishu/houses/bank',(.3,.72)),'车马店':(车马店,'sand_zhenxi/houses/che',(.05,.7)),'漂姐家':(漂姐家,'sand_huaishu/houses/piao',(.2,.6)),
   '通铺西门':(通铺西门,'sand_yaopo/houses/pu',(.25,.8)),'粮行':(粮行,'sand_ji_s4/houses/liang2',(.12,.9)),'写信的':(写信的,'sand_ji_x2/houses/xin',(.3,.66)),'淘渠人家':(淘渠人家,'sand_qu_x2/houses/tao',(.5,.85)),
   '赶鸟人家':(赶鸟人家,'sand_huaishu/houses/shu',(.35,.8)),'糖铺':(糖铺,'sand_ji_s2/houses/tang',(.1,.6)),'布庄':(布庄,'sand_ji_s2/houses/bu',(.28,.75)),'敲鼓的家':(敲鼓的家,'sand_ji_s3/houses/gu',(.15,.5))}
收=dict(银行=.16,粮行=.1,写信的=.08,布庄=.26,敲鼓的家=.34,糖铺=.08)
帘后={'茶馆':(.2,.72,30),'药铺':(.08,.56,40)}          # 帘子不换，只换帘后那片暗：看得见屋里、墙的厚度和照进来的光
def 画(n):
    fn,p,斜=八[n]; 旧影=np.array(Image.open(门夹/n/'洞影.png').convert('RGBA')); X0,Y0,X1,Y1=众门框(旧影); w,h=X1-X0-2,Y1-Y0-2
    g=fn(w,h); global 把手; 留=把手; 把手=lambda *_: None; 素=fn(w,h); 把手=留; 素=素[0] if isinstance(素,tuple) else 素      # 素 = 没有拉手的门面：转过七成，拉手已经在门边外头了
    扇,上,参=(g if isinstance(g,tuple) else (g,))+(None,)*(3-(len(g) if isinstance(g,tuple) else 1)); 参=参 or {}
    墙=np.array(Image.open(门夹/n/'前墙.png').convert('RGBA')); q=墙[Y0+6:Y1,X1:X1+8].reshape(-1,4); q=q[q[:,3]>0][:,:3]; 墙色=np.median(q,axis=0); s=洞(墙.shape[:2],X0,X1,Y0,Y1,墙色,斜); F=[]
    for 度_ in 角:
        c=np.zeros((h,w,4),np.uint8)
        if 上 is not None:                                               # 上半扇一直敞着：贴在左边，只剩门边
            u=转(上,85,车马上(上.shape[0])); c[1:1+u.shape[0]][u[...,3]>200]=u[u[...,3]>200]; 
        for j,(l,左,_) in enumerate(扇):
            t=转(素[j][0] if 度_>=70 else l,度_,门边[n][j](h),左); x=0 if 左 else w-t.shape[1]; m=t[...,3]>0; c[:,x:x+t.shape[1]][m]=t[m]
        if '挡' in 参: m=参['挡'][...,3]>0; c[m]=参['挡'][m]
        f=np.zeros_like(墙); f[Y0+2:Y1,X0+2:X1]=c; F.append(f)
    if n in 收:
        for f in F+[s]: 众门.混(f,墙色,收[n])
    D=O/n; D.mkdir(parents=True,exist_ok=True); Image.fromarray(s).save(D/'洞影.png'); [Image.fromarray(f).save(D/f'门_{i}.png') for i,f in enumerate(F)]; print(n,(X0,X1,Y0,Y1))
def 缸婆家():
    """只换合页：门板和缸盖照旧，门轴插在门臼里。跟 众门.py 出图一样收色"""
    n='缸婆家'; 原=众门.铰链; 第=[0]
    def 轴(a,y,左=True,L=7):
        if 第[0]==0:
            c=a.copy(); 门轴(a,泥[1:]); h,w=a.shape[:2]; 盖=np.array([[np.hypot(x-(w/2-1),(y-h*.42)*1.04)<8.4 for x in range(w)] for y in range(h)]); a[盖]=c[盖]
        第[0]+=1
    众门.铰链=轴; b=np.array(Image.open(原墙(众门.门[n][0])).convert('RGBA')); a=b.copy(); X0,X1,Y0,Y1,l=众门.门[n][1](a); 众门.铰链=原
    q=b[Y0:Y1,X1+6:X1+16].reshape(-1,4); 墙=np.median(q[q[:,3]>0][:,:3],axis=0); D=O/n; D.mkdir(parents=True,exist_ok=True)
    for i,f in enumerate(众门.五格(a,l,X0,X1,Y0,Y1)): 众门.混(f,墙,众门.收[n]); Image.fromarray(f).save(D/f'门_{i}.png')
    print(n,(X0,X1,Y0,Y1))
def 众门框(a): ys,xs=np.nonzero(a[...,3]>0); return int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1
if __name__=='__main__':
    for n in sys.argv[1:] or [*八,*帘后,'缸婆家']:
        if n=='缸婆家': 缸婆家(); continue
        if n in 八: 画(n); continue
        旧=np.array(Image.open(门夹/n/'洞影.png').convert('RGBA')); X0,Y0,X1,Y1=众门框(旧); 墙=np.array(Image.open(门夹/n/'前墙.png').convert('RGBA')); q=墙[Y0+6:Y1,X1+4:X1+12].reshape(-1,4); q=q[q[:,3]>0][:,:3]
        s=洞(墙.shape[:2],X0,X1,Y0,Y1,np.median(q,axis=0),帘后[n][:2],深=帘后[n][2]); D=O/n; D.mkdir(parents=True,exist_ok=True); Image.fromarray(s).save(D/'洞影.png'); print(n,(X0,X1,Y0,Y1))
