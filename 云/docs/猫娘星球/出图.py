# 猫娘星球的总房间图： python3 -B 出图.py   → 总房间图.png、第一环.png
# 只画框、路、门、捷径、小房间，不画美术。图例照砂岩星球第七版的总房间图。
import sys,math,os
sys.dont_write_bytecode=True
from PIL import Image,ImageDraw,ImageFont
import 房间 as V
ROOM=V.ROOM; S=.3; TOP=330; PAD=30
# 各场景线程画好的图：放在哪个文件夹、哪张图、贴在这一间的哪儿（底/顶/中/叠在上一张上面）
ARTDIR=os.environ.get('CAT_ART','/mnt/project-files/cat_planet')
ART=dict(ms=[('ms/整个公园_刚落地_3倍.png','底')],bh=[('bh/整片田_3倍.png','底')],wj=[('street_v6/整条街_3倍.png','底')],
         pj=[('pj/大堂_空场_3倍.png','底'),('pj/吊床层_空场_3倍.png','叠')],pk=[('pk/炮口广场_没有人_3倍.png','底')],
         sd=[('sd/猫砂荒地_荒漠_3倍.png','底')],dm=[('dm_v4/掉毛坡_占位人物_3倍.png','底')],tx=[('tx/两屏全图_3倍.png','底')],
         ng=[('ng/样板段_3倍.png','底')],ht=[('ht/top_带占位人物_3倍.png','顶'),('ht/mid_带占位人物_3倍.png','中'),('ht/bottom_带占位人物_3倍.png','底')],
         zt=[('zt/大池子_2倍.png','底')],dp=[('launch_bay/发射场_全图_不带人.png','底左')],zx=[('zx/整条巷子_3倍.png','底')],
         hs=[('hs/哄睡厅_2倍.png','底')],bz=[('bz/包装线_静态_2倍.png','底')])
BASE=(46,42,52)
FONT=next(p for p in('/System/Library/Fonts/Hiragino Sans GB.ttc','/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc') if os.path.exists(p))
F=lambda s:ImageFont.truetype(FONT,s)
INK,PAPER,DIM=(58,42,40),(250,244,234),(130,108,100)
KC={V.居:(214,120,60),V.厂:(40,44,60),V.道:(30,126,132),V.荒:(112,140,60)}
SKY={V.居:(255,238,196),V.厂:(236,232,222),V.荒:(244,240,214)}; GND={V.居:(226,170,110),V.厂:(150,150,160),V.荒:(196,190,130)}
CAVE={V.居:((120,84,70),(250,226,190)),V.厂:((52,56,74),(206,210,220)),V.道:((120,72,56),(240,200,150)),V.荒:((150,128,96),(236,222,190))}
RED,YEL,GRN,BLU,ROAD=(214,40,40),(255,206,70),(60,190,90),(60,120,230),(252,250,244)
X0=min(v['rect'][0] for v in ROOM.values()); Y0=min(v['rect'][1] for v in ROOM.values())
X1=max(v['rect'][0]+v['rect'][2] for v in ROOM.values()); Y1=max(v['rect'][1]+v['rect'][3] for v in ROOM.values())
T=lambda p:(PAD+(p[0]-X0)*S,TOP+(p[1]-Y0)*S)
NS=lambda px:px/S/480
def dash(d,L,c,w,on=16,off=11):
    for a,b in zip(L,L[1:]):
        n=math.dist(a,b); k=0
        while k<n:
            e=min(k+on,n); f=lambda t:(a[0]+(b[0]-a[0])*t/n,a[1]+(b[1]-a[1])*t/n); d.line([f(k),f(e)],fill=c,width=w); k+=on+off
def road(d,L,sm,w=5):
    d.line(L,fill=INK,width=w+4,joint='curve')
    if sm: d.line(L,fill=BLU,width=w,joint='curve'); dash(d,L,ROAD,w-2,7,9)
    else: d.line(L,fill=ROAD,width=w,joint='curve')
def label(d,t,x,y,size=15,c=INK,bg=PAPER,anchor='mb'):
    f=F(size); w=d.textlength(t,font=f); x0=x-w/2 if anchor[0]=='m' else x; y0=y-size-5 if anchor[1]=='b' else y
    d.rectangle([x0-3,y0-1,x0+w+3,y0+size+4],fill=bg,outline=DIM); d.text((x0,y0),t,font=f,fill=c)
def draw(first_only=False,out='总房间图.png',art=False):
    W,H=int(PAD*2+(X1-X0)*S),int(TOP+(Y1-Y0)*S+PAD); im=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(im)
    bad,E,D0,D1,res,steps,nbs=V.check(True); assert not bad,bad
    num=V.NUM
    lockdoor={}
    for a,b,k,_ in V.LINK:
        for g in(a,b): lockdoor[g]=V.LK.get(a,V.LK.get(b))
    for r,v in ROOM.items():                                  # 底色
        x,y,w,h=v['rect']; a,b=T((x,y)),T((x+w,y+h)); dim=first_only and r not in V.FIRST
        if v.get('cave'):
            c0,c1=CAVE[v['kind']]; d.rectangle([*a,*b],fill=c0)
            for L,k in [(V.line(r,e),e[3]) for e in v['E']]+[(V.dline(r,g),q[3]) for g,q in v['D'].items()]:
                for p,q in zip(L,L[1:]):
                    up=abs(q[1]-p[1])>abs(q[0]-p[0])*2.2; hh=90 if V.small(k) else 230
                    P_=[T((x+p[0],y+p[1])),T((x+q[0],y+q[1]))]
                    if up: d.line(P_,fill=c1,width=int((70 if V.small(k) else 110)*S))
                    else: d.polygon([P_[0],P_[1],(P_[1][0],P_[1][1]-hh*S),(P_[0][0],P_[0][1]-hh*S)],fill=c1); d.ellipse([P_[1][0]-8,P_[1][1]-hh*S,P_[1][0]+8,P_[1][1]],fill=c1)
        else:
            d.rectangle([*a,*b],fill=SKY[v['kind']]); tp=v['top']; d.polygon([T((x+p[0],y+p[1])) for p in tp]+[T((x+w,y+h)),T((x,y+h))],fill=GND[v['kind']])
        if dim: ov=Image.new('RGB',(int(b[0]-a[0]),int(b[1]-a[1])),PAPER); im.paste(Image.blend(im.crop((int(a[0]),int(a[1]),int(a[0])+ov.width,int(a[1])+ov.height)),ov,.72),(int(a[0]),int(a[1])))
    if art:                                                   # 把场景图按原来的宽高比贴进框里，不拉伸，没画到的地方留素底
        for r,v in ROOM.items():
            x,y,w,h=v['rect']; a,b=T((x,y)),T((x+w,y+h)); a=(int(a[0]),int(a[1])); bw,bh=int(b[0])-a[0],int(b[1])-a[1]; d.rectangle([*a,a[0]+bw,a[1]+bh],fill=BASE); yb=a[1]+bh
            for fn,where in ART.get(r,[]):
                p=os.path.join(ARTDIR,fn)
                if not os.path.exists(p): print('没有',p); continue
                g=Image.open(p).convert('RGB'); k=min(bw/g.width,bh/g.height); g=g.resize((max(1,int(g.width*k)),max(1,int(g.height*k))),Image.LANCZOS)
                gy={'底':a[1]+bh-g.height,'顶':a[1],'中':a[1]+(bh-g.height)//2,'叠':yb-g.height}[where[0]]; im.paste(g,(a[0] if where.endswith('左') else a[0]+(bw-g.width)//2,gy)); yb=gy
    # 两样认路用的大东西：大炮的炮管、合同
    if not art: d.line([T((16403,1603)),T((18826,-762))],fill=(28,30,40),width=int(300*S)); d.line([T((16403,1603)),T((18826,-762))],fill=(84,90,110),width=int(180*S)); d.ellipse([T((16080,1280))[0],T((16080,1280))[1],T((16730,1930))[0],T((16730,1930))[1]],fill=(28,30,40))
    if not art: d.line([T((11520,270)),T((11520,2330))],fill=(255,252,240),width=int(150*S)); [d.line([T((11450,y)),T((11590,y))],fill=DIM,width=1) for y in range(330,2300,60)]
    marks=[]
    pth,rp=V.ring(E,V.RING[0][2],True)                         # 第一个环
    for L in ([] if art else rp): d.line([T(p) for p in L],fill=GRN,width=22,joint='curve')
    for r,v in ([] if art else ROOM.items()):                 # 路
        x,y,w,h=v['rect']
        for e in v['E']:
            L=[T((x+p[0],y+p[1])) for p in V.line(r,e)]; lk=V.LK.get(f'{r}:{e[0]}-{e[1]}')
            if lk is not None: d.line(L,fill=INK,width=9); dash(d,L,RED,5); marks.append((L[len(L)//2],lk+1))
            else:
                road(d,L,V.small(e[3]))
                if V.base(e[3])=='单向': arrow(d,L[-2],L[-1])
        for g,q in v['D'].items():
            L=[T((x+p[0],y+p[1])) for p in V.dline(r,g)]; lk=lockdoor[f'{r}.{g}']
            if lk is not None: d.line(L,fill=INK,width=9); dash(d,L,RED,5)
            else: road(d,L,V.small(q[3]))
    for a,b,k,_ in V.LINK:                                    # 门
        (ra,ga),(rb,gb)=a.split('.'),b.split('.'); A=T(V.wx(ra,ROOM[ra]['D'][ga][1:3])); B=T(V.wx(rb,ROOM[rb]['D'][gb][1:3])); m=((A[0]+B[0])/2,(A[1]+B[1])/2); lk=V.LK.get(a,V.LK.get(b)); kd=ROOM[ra]['D'][ga][3]
        if lk is not None: marks.append((m,lk+1))
        else:
            d.rectangle([m[0]-8,m[1]-8,m[0]+8,m[1]+8],fill=BLU if V.small(kd) else YEL,outline=INK,width=2)
            if '单向' in (V.base(kd),V.base(ROOM[rb]['D'][gb][3])): d.polygon([(m[0]-6,m[1]-4),(m[0]+6,m[1]-4),(m[0],m[1]+6)],fill=INK)
    for r,v in ROOM.items():                                  # 框、小房间、字
        x,y,w,h=v['rect']; a,b=T((x,y)),T((x+w,y+h)); fr=r in V.FIRST
        d.rectangle([*a,*b],outline=GRN if fr else KC[v['kind']],width=7 if fr else 4)
        for s in ([] if art else v['small']):
            p=T((x+s[1],y+s[2])); d.polygon([(p[0]-9,p[1]),(p[0]-9,p[1]-10),(p[0],p[1]-19),(p[0]+9,p[1]-10),(p[0]+9,p[1])],fill=YEL,outline=INK); label(d,s[0],p[0],p[1]-22,16)
        for k,pl in ([] if art else v['P'].items()):
            p=T((x+pl[1],y+pl[2])); d.ellipse([p[0]-5,p[1]-5,p[0]+5,p[1]+5],fill=PAPER,outline=INK,width=2)
            if not any(abs(s[1]-pl[1])<260 and abs(s[2]-pl[2])<120 for s in v['small']): label(d,pl[0],p[0],p[1]+9,15,DIM,anchor='mt')
        t=f"{num[r]} {v['name']}"; f=F(30); tw=d.textlength(t,font=f); d.rectangle([a[0],a[1],a[0]+tw+22,a[1]+62],fill=KC[v['kind']]); d.text((a[0]+10,a[1]+4),t,font=f,fill=(255,255,255)); d.text((a[0]+10,a[1]+40),f"{w/480:.1f}×{h/270:.1f} 屏",font=F(15),fill=(255,255,255))
    for m,n in marks: lockmark(d,m,n)
    # 标题和图例
    d.text((PAD,18),'猫娘星球　总房间图　把画好的场景放进去' if art else '猫娘星球　第二版　总房间图' if not first_only else '猫娘星球　第一个环：先做这一圈',font=F(54),fill=INK)
    notes=[f'{len(ROOM)} 间大房间，每个框就是一间，大小按真的比例。上面那排在镇子后面、更高；下面两层在地底下。',
           '一落地是逗猫公园。地下第二层从左到右是发货的流水线：哄睡、盖章、装胶囊排队、上膛发射。炮管斜着穿出地面，镇上哪儿都看得见炮口。纸箱巷在大炮后面，中后期才到。',
           '大个子保安钻不进蓝色的小猫洞，被追的时候往蓝线里跑。除了猫窝街区和地下的大炮，房间都是建议。']
    if art: notes=['每个框还是总图上那一间，位置和大小没动。框里是那一间现在画好的图，按原来的宽高比放大到贴满框的宽或高，没有拉伸。',
                  '框里深色的空处是这一间还没画到的地方。爬架公寓只画了大堂和吊床层两屏，合同井画了上中下三屏。','黄方块是一开始就开着的口，蓝方块是小猫洞，红圈是堵住的捷径。']
    for i,t in enumerate(notes): d.text((PAD,92+i*30),t,font=F(21),fill=INK)
    lx,ly=PAD,196; f=F(19)
    def item(draw_,t):
        nonlocal lx
        draw_(lx,ly); d.text((lx+64,ly),t,font=f,fill=INK); lx+=64+d.textlength(t,font=f)+34
    item(lambda x,y:road(d,[(x,y+12),(x+54,y+12)],False),'能走的路')
    item(lambda x,y:road(d,[(x,y+12),(x+54,y+12)],True),'小猫洞：只有小个子和章鱼钻得过')
    item(lambda x,y:d.rectangle([x+19,y+4,x+35,y+20],fill=YEL,outline=INK,width=2),'房间之间，一开始就开着')
    item(lambda x,y:(d.line([(x,y+12),(x+54,y+12)],fill=INK,width=9),dash(d,[(x,y+12),(x+54,y+12)],RED,5),lockmark(d,(x+27,y+12),5)),'堵住的捷径，号码对着房间表')
    item(lambda x,y:d.polygon([(x+18,y+22),(x+18,y+12),(x+27,y+3),(x+36,y+12),(x+36,y+22)],fill=YEL,outline=INK),'能进去的小房间')
    item(lambda x,y:(d.rectangle([x+19,y+4,x+35,y+20],fill=YEL,outline=INK,width=2),d.polygon([(x+21,y+8),(x+33,y+8),(x+27,y+18)],fill=INK)),'只能单向走')
    lx=PAD; ly+=38
    for k in(V.居,V.荒,V.道,V.厂): item(lambda x,y,k=k:d.rectangle([x,y+2,x+54,y+22],fill=KC[k]),k)
    item(lambda x,y:d.line([(x,y+12),(x+54,y+12)],fill=GRN,width=14),'第一个环：先做这一圈')
    item(lambda x,y:d.rectangle([x,y,x+54,y+24],outline=GRN,width=5),'第一个环里的房间')
    sx,sy=lx+10,ly-8; d.rectangle([sx,sy,sx+480*S,sy+270*S],outline=INK,width=3); d.text((sx+480*S+12,ly),'一屏这么大',font=f,fill=INK)
    im.save(os.path.join(V.HERE,out)); print(out,im.size)
def lockmark(d,m,n): d.ellipse([m[0]-16,m[1]-16,m[0]+16,m[1]+16],fill=RED,outline=(255,255,255),width=2); t=str(n); f=F(20); d.text((m[0]-d.textlength(t,font=f)/2,m[1]-13),t,font=f,fill=(255,255,255))
def arrow(d,a,b):
    m=((a[0]+b[0])/2,(a[1]+b[1])/2); an=math.atan2(b[1]-a[1],b[0]-a[0]); d.polygon([(m[0]+12*math.cos(an),m[1]+12*math.sin(an)),(m[0]+9*math.cos(an+2.5),m[1]+9*math.sin(an+2.5)),(m[0]+9*math.cos(an-2.5),m[1]+9*math.sin(an-2.5))],fill=INK)
if __name__=='__main__': draw(); draw(True,'第一环.png'); draw(False,'场景拼图.png',True)
