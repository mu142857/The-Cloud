# 传送网草稿的图和秒数（只读 第七版.py 和 第七版_总房间图.png，不改它们）
#   "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B 传送网图.py        画 传送网_图.png，并打印秒数
import sys,math,itertools,importlib
sys.dont_write_bytecode=True
from PIL import Image,ImageDraw
from 出图 import F,INK,PAPER,DIM
V=importlib.import_module('第七版')
JUMP=6                                                    # 钻一次大约几秒（估的）
# 名字, 站在哪个地方, 要先弄通第几号, 卡片放哪（整图坐标的一半）
ST=[('陶瓦镇','tw.shu',None,(1300,1545)),('凉沟','lg.pm',4,(2560,170)),('老街','lj.lou',14,(470,400)),('盐洞','yd.cz',35,(420,1545)),
    ('大窖','cj.tj',21,(3380,1545)),('船场','cc.fh',30,(3060,60)),('戏坑','xk.dj',27,(4560,1545))]
E=V.edges(); ALL=set(range(len(V.LOCK))); GA=V.graph(E,ALL); D={q[1]:V.dij(GA,q[1]) for q in ST}; P=[q[1] for q in ST]
near={p:min((D[p][o],o) for o in P if o!=p) for p in P}
def pos(n): r,p=n.split('.'); x,y=V.wx(r,V.ROOM[r]['P'][p][1:]); return ((90+(x+7600)*.3)/2,(90+(y+6685)*.3)/2)
def table():
    E2=E+[(a,b,'站',JUMP,False,None,None,None) for a,b in itertools.combinations(P,2)]; G2=V.graph(E2,ALL); a,b=V.dij(GA,V.START),V.dij(G2,V.START)
    for n,p,l,_ in ST: print(n,V.NAME(p),'从飞船跑',round(a[p]),'→',round(b[p]),'；离最近的站',round(near[p][0]))
    r=[]
    for i,l in enumerate(V.LOCK):
        e=next(e for e in E if e[5]==i); r.append((round(V.dij(V.graph(E2,ALL-{i}),e[0])[e[1]]-e[3]),i+1,l[0]))
    print('有站以后，每处捷径还省几秒，最少的',sorted(r)[:4],'平均',round(sum(q[0] for q in r)/len(r)))
def draw():
    im=Image.open('第七版_总房间图.png').convert('RGB'); im=im.resize((im.width//2,im.height//2),Image.LANCZOS); im=Image.blend(im,Image.new('RGB',im.size,PAPER),.38); o=Image.new('RGB',(im.width,im.height+190),PAPER); o.paste(im); im=o
    d=ImageDraw.Draw(im,'RGBA'); d.rectangle([0,0,1470,470],fill=PAPER); T=(24,110,104); C={p:pos(p) for p in P}
    def arc(a,b,w,c):
        k=math.dist(a,b)*.16; Q=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-4*k*t*(1-t)) for t in [i/60 for i in range(61)]]; d.line(Q,fill=c,width=w,joint='curve')
    for p in P[1:]: arc(C[P[0]],C[p],13,PAPER+(255,)); arc(C[P[0]],C[p],7,T+(255,))
    f,g=F(38),F(27,False)
    for i,(n,p,l,(cx,cy)) in enumerate(ST):
        x,y=C[p]; t=f'{i+1} {n}·{V.ROOM[p.split(".")[0]]["P"][p.split(".")[1]][0]}'; s=['缸婆家门口，起点'] if l is None else [f'先弄通 {l} 号：{V.LOCK[l-1][0]}',f'最近的站跑过去 {near[p][0]:.0f} 秒']
        w=max(d.textlength(t,font=f),*(d.textlength(u,font=g) for u in s))+36; h=62+36*len(s); r=(cx,cy,cx+w,cy+h); a=(min(max(x,r[0]),r[2]),min(max(y,r[1]),r[3]))
        d.line([a,(x,y)],fill=INK,width=5); d.rounded_rectangle(r,12,fill=(255,251,240),outline=T,width=6); d.text((cx+18,cy+8),t,font=f,fill=INK)
        for k,u in enumerate(s): d.text((cx+18,cy+56+36*k),u,font=g,fill=DIM)
        d.ellipse([x-27,y-27,x+27,y+27],fill=T,outline=(255,251,240),width=5); u=str(i+1); d.text((x-d.textlength(u,font=f)/2,y-25),u,font=f,fill=(255,251,240))
    d.text((45,40),'砂岩星球  传送网草稿',font=F(62),fill=INK)
    for k,u in enumerate(('七口大缸，每口都能到每口。先弄通旁边那条路，才修得好。','线只画了从陶瓦镇出发的，别的站之间也都能到。','红圈是第七版原来的捷径，一处没动。','黑柜和它的几间房里没有站，进去出来都靠自己。')): d.text((45,140+48*k),u,font=F(33,False),fill=INK)
    im.save('传送网_图.png',optimize=True); print(im.size)
if __name__=='__main__': table(); draw()
