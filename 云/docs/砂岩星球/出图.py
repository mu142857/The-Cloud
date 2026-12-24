# 跑法： "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B 出图.py
import os,sys,math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import 画 as P, 镇子 as Z
from PIL import Image,ImageDraw,ImageFont
from 镇子 import G,LOW,UP,TOP
INK,PAPER,DIM=(58,42,40),(250,244,234),(130,108,100)
F=lambda s,b=True: ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',s,index=2 if b else 0)
COL=dict(街=(255,250,240),屋顶=(255,206,70),地下=(98,214,200)); BAD=[0]
class Lab:
    def __init__(s,im): s.im=im; s.d=ImageDraw.Draw(im); s.u=[]
    def put(s,t,x,y,to=None,size=26,c=INK,bg=PAPER):
        f=F(size); bb=s.d.multiline_textbbox((0,0),t,font=f,spacing=6); w,h=bb[2]-bb[0]+18,bb[3]-bb[1]+16; r=(x-w/2,y,x+w/2,y+h)
        for q in s.u:
            if r[0]<q[2] and q[0]<r[2] and r[1]<q[3] and q[1]<r[3]: BAD[0]+=1; print('  重叠',t.replace('\n','/'))
        if r[0]<0 or r[1]<0 or r[2]>s.im.width or r[3]>s.im.height: BAD[0]+=1; print('  出界',t.replace('\n','/'),r)
        s.u.append(r)
        if to: a=(min(max(to[0],r[0]+10),r[2]-10),r[3] if to[1]>r[3] else r[1]); s.d.line([a,to],fill=INK,width=3); s.d.ellipse([to[0]-6,to[1]-6,to[0]+6,to[1]+6],fill=bg,outline=INK,width=3)
        s.d.rounded_rectangle(r,8,fill=bg,outline=c,width=2); s.d.multiline_text((r[0]+9-bb[0],y+8-bb[1]),t,font=f,fill=c,spacing=6)
def line(d,pts,k,w=6):
    d.line(pts,fill=INK,width=w+6,joint='curve'); d.line(pts,fill=COL[k],width=w,joint='curve')
gx=lambda a,b,dy=-7:[(x,G(x)+dy) for x in range(a,b+1,10)]
def block(k): return [[(x,y-7) for x,y in p['pts']] for p in Z.paths() if p['k']==k]                   # 「槐树下」这一块，直接用 镇子.py 的路
W0,E0=1968,3392
STREET=[[(0,865)]+gx(10,1490)+[(1500,850),(1950,850)]+gx(1960,W0),gx(E0-2,3730)+gx(3740,5070)+[(5080,852),(5722,852)]+gx(5730,5990),gx(1500,1840),[(1840,1006),(1946,858)],[(1812,1006),(1812,633),(W0,633)],[(E0,633),(3560,633),(3730,845)],[(3327,517),(3390,463)],[(2940,463),(3950,463),(4080,480),(4330,548),(4480,592)],gx(5080,5722)]+block('街')
ROOF=[[(1956,857),(1958,818)],[(1986,817),(1990,789),(2010,759)],[(2116,759),(2126,765)],[(2196,765),(2212,738)],[(2392,737),(2425,733)],[(2495,733),(2545,734),(2556,725)],[(3388,733),(3392,757),(3570,757),(3606,757),(3752,757),(3790,786),(4400,558)]]+[p for p in block('屋顶') if p[0][1]!=LOW-78-7]
UNDER=[[(x,Z.under(x)-7) for x in range(1850,W0,10)],[(E0,Z.under(E0)-7),(3500,1011),(3840,1055),(4060,1063),(4400,1079),(5236,1085),(5262,1082)],[(2790,857),(2790,Z.under(2790)-7)],[(3990,762),(3990,1061)]]+block('地下')
def routes(d,T,w=6):
    for k,L in(('街',STREET),('屋顶',ROOF),('地下',UNDER)):
        for p in L: line(d,[T(*q) for q in p],k,w)
def legend(d,x,y):
    for k,t in(('街','街面、台阶、坡'),('屋顶','屋顶上走'),('地下','地下走')): line(d,[(x,y+17),(x+70,y+17)],k,8); d.text((x+86,y),t,font=F(30),fill=INK); x+=120+d.textlength(t,font=F(30))+40
def frame(d,T,x,y): a,b=T(x,y),T(x+480,y+270); d.rectangle([*a,*b],outline=INK,width=4); d.rectangle([a[0]+4,a[1]+4,b[0]-4,b[1]-4],outline=PAPER,width=2)
def map_(w,wc):
    s=.64; y0,y1=250,1250; h1=int((y1-y0)*s); top=120; k=1.6; bx,by0,by1=1720,400,1120; h2=int((by1-by0)*k); t2=top+h1+150
    im=Image.new('RGB',(3840,t2+h2+30),PAPER); im.paste(w.crop((0,y0,6000,y1)).resize((3840,h1),1).convert('RGB'),(0,top)); im.paste(w.crop((bx,by0,bx+2400,by1)).resize((3840,h2),1).convert('RGB'),(0,t2))
    L=Lab(im); d=L.d; d.text((24,30),'1  陶瓦镇',font=F(52),fill=INK); d.text((330,48),'烧陶、烧瓦的小镇。整片 6000×1400 像素，约 12 屏宽，方框是一屏',font=F(28,False),fill=DIM); legend(d,2560,46)
    T=lambda x,y:(x*s,top+(y-y0)*s); routes(d,T,5); frame(d,T,2480,640)
    for t,x,y,to in(('红土地\n飞船停在这儿',300,560,(330,820)),('← 盐湖\n白脚印路',90,1010,(10,866)),('装车台\n货在这儿装',800,560,(810,790)),('车马店',1170,540,(1170,690)),('往里走 暗渠\n沿着井口',1240,1010,(1240,860)),('往里走 暗渠\n坐木盆的水路',1660,1130,(1650,1006)),('木桥',1590,640,(1600,850)),('吊水架',1640,480,(1812,610)),('上街',2110,420,(2130,633)),('下街',2060,1130,(2160,853)),('晒场',3200,300,(3150,455)),('窑坡\n后面那条正烧着',3840,300,(4100,640)),('碎瓦坡\n烧坏的都倒这儿',5000,480,(4800,720)),('瓜地和瓜棚',5700,560,(5840,735)),('往里走 大石头\n羊道',5800,900,(5930,862)),('→ 集市\n赶集路',5895,1080,(5990,866)),('河沟，全镇的水',1370,1130,(1590,1000)),('泥窖',2880,1130,(2880,975)),('老窑，墩子住这儿',3960,1130,(3960,1060)),('旧土洞',4560,1140,(4560,1086)),('土坑，双胞胎在挖',5480,300+590,(5490,1195)) if 0 else ('土坑，双胞胎在挖',5150,1165,(5440,1195)),('一直往外走，\n会从另一边回来',5640,390,None)): a,b=T(x,y); L.put(t,a,b,T(*to) if to else None,24)
    d.text((24,t2-92),'镇子放大看：谁家是哪一栋',font=F(44),fill=INK); d.text((660,t2-78),'下街在前，上街在它后面高一层，最上面是晒场',font=F(28,False),fill=DIM)
    T=lambda x,y:((x-bx)*k,t2+(y-by0)*k); routes(d,T,6); u=520
    for t,x,y,to in(('漂姐家\n弟弟大个也住',2130,470,(2215,520)),('银行\n小职员住楼上',2440,440,(2490,535)),('粮水铺\n大个站在里面',2640,430,(2712,530)),('驼叔家',2860,500,(2905,570)),('赶鸟人家\n数哥和一屋鸽子',3010,484,(3080,565)),('坯棚',3770,415,(3640,425)),('缸婆家',1985,690,(2050,785)),('面铺\n蒸姨睡后间',2225,650,(2240,765)),('槐树',2470,652,(2500,712)),('拉坯铺，楼上住着\n满姨、焦叔、豆子',2740,652,(2690,765)),('瓦匠家\n檐哥',3000,650,(2950,735)),('泥场',3200,670,(3190,845)),('通铺\n双胞胎',3440,680,(3470,790)),('窑棚\n焦叔的小床',3630,660,(3660,775)),('凉了的窑\n里面能走',3860,560,(3950,745)),('水洞',2180,1055,(2180,970)),('泥窖，一直是凉的',2660,1055,(2660,962)),('老窑\n墩子和牛的草料',3830,1078-10,(3925,1040)),('吊水架',1900,560,(1800,600)),('河沟',1760,1070,(1750,1012))): a,b=T(x,y); L.put(t,a,b,T(*to),26)
    im.save(HERE+'/区/1_陶瓦镇.png')
AREA={'镇子前头':((214,226,222),'gang qiao gou diao'),'下街':((246,214,186),'pi roof xia mian pu shu nichang nijiao'),'上街和晒场':((240,226,176),'shang liang shai'),'窑和老窑':((232,190,176),'yaotou yaobei laoyao'),'镇子外头':((206,214,176),'keng sui gua')}
ART={'缸婆':('counter','count',5),'豆子':('kid','toss',4),'驼叔':('porter','idle',0),'大个':('sentry','idle',0),'数哥':('pacer','idle',0),'瞌叔':('dozer','sleep',0)}
LOOK={'满姨':((.66,.08,34),'b',0),'焦叔':((.50,.05,36),'g',0),'墩子':((.56,.05,60),'b',0),'大坑':((.60,.07,46),'b',0),'二坑':((.60,.05,52),'b',0),'檐哥':((.62,.06,60),'r',0),'蒸姨':((.84,.035,80),'r',0),'漂姐':((.56,.075,345),'b',0),'小职员':((.55,.055,195),'b',(.40,.04,200))}
def day():
    rh,top,c0,cw=116,190,620,620; im=Image.new('RGB',(c0+cw*4+30,top+rh*15+250),PAPER); d=ImageDraw.Draw(im); d.text((30,28),'谁在什么时候在哪',font=F(52),fill=INK); x=560
    for k,(c,_) in AREA.items(): d.rounded_rectangle([x,42,x+40,78],8,fill=c,outline=DIM); d.text((x+52,44),k,font=F(28),fill=INK); x+=100+d.textlength(k,font=F(28))+20
    for i,t in enumerate(Z.DAY): d.text((c0+cw*i+20,top-62),t,font=F(38),fill=INK)
    for r,(n,job,home,L) in enumerate(Z.PEOPLE):
        y=top+r*rh; c=Image.new('RGBA',(90,64),(0,0,0,0)); P.folk(c,*ART[n][:3],45,61) if n in ART else P.fig(ImageDraw.Draw(c),45,60,1,'stand',LOOK[n][0],P.HAIR[LOOK[n][1]],LOOK[n][2] or None)
        c=c.resize((180,128),0).crop((0,14,180,128)); im.paste(c,(10,y),c); d.text((190,y+16),n,font=F(36),fill=INK); d.text((190+d.textlength(n,font=F(36))+16,y+24),job,font=F(25,False),fill=INK); d.text((190,y+66),'住'+home,font=F(24,False),fill=DIM)
        for i,(p,t) in enumerate(L):
            a=c0+cw*i; col=next(c for c,s in AREA.values() if p in s.split()); d.rounded_rectangle([a+6,y+5,a+cw-8,y+rh-7],10,fill=col); d.text((a+24,y+16),Z.PLACE[p],font=F(31),fill=INK); f=F(26,False); d.text((a+24,y+62),t,font=f,fill=INK)
            if d.textlength(t,font=f)>cw-50: BAD[0]+=1; print('  太长',t)
    y=top+rh*15+26; d.text((30,y+6),'这时候没人在的地方',font=F(34),fill=INK)
    for i in range(4):
        used={L[i][0] for *_,L in Z.PEOPLE}; e=[Z.PLACE[p] for p in('mian','pi','gang','pu','yaotou','nichang','shai','gua','keng','laoyao','nijiao','gou') if p not in used]; f=F(28); s='';ln=[]
        for v in e:
            if d.textlength(s+'、'+v,font=f)>cw-50: ln.append(s); s=v
            else: s+=('、' if s else '')+v
        d.multiline_text((c0+cw*i+24,y+8),'\n'.join(ln+[s]),font=f,fill=INK,spacing=14)
    d.text((30,y+150),'瓦匠家、漂姐家、驼叔家、赶鸟人家白天也常常空着，门不锁。',font=F(28,False),fill=DIM); im.save(HERE+'/01_谁在什么时候在哪.png')
def scene_(w,wc):
    B=(1960,460,3400,1000); m=190
    def base(src,title,sub):
        im=Image.new('RGB',(2880,1080+m+150),PAPER); im.paste(src.crop(B).resize((2880,1080),0).convert('RGB'),(0,m)); L=Lab(im); L.d.text((24,24),title,font=F(46),fill=INK); L.d.text((24,96),sub,font=F(27,False),fill=DIM); return im,L
    T=lambda x,y:((x-B[0])*2,m+(y-B[1])*2); o=P.OCTO; w=w.copy(); wc=wc.copy()
    im,L=base(w,'先做成品的一块：槐树下，晌午','1440×540 像素，3 屏宽、2 屏高；方框是一屏。色块只定位置和大小，不是正式美术。'); frame(L.d,T,2196,640)
    for t,x,y,to in(('檐哥在屋脊上睡觉',2150,690,(2304,734)),('这儿缺一片瓦',2230,662,(2297,772)),('蒸姨在卖面，\n双胞胎各坐一头',2060,1010-15,(2262,850)),('驼叔歇脚',2370,1010,(2424,845)),('缸婆挪到树荫里',2500,1010,(2480,848)),('满姨在铺子里午睡',2660,1010,(2634,853)),('豆子拎着焦叔的饭盒',2830,1010,(2856,850)),('墩子在给牛冲凉',3110,1010,(3170,845)),('大个守着粮和水',2830,520,(2738,600)),('漂姐在拉水',2050,560,(2060,605)),('晾坯的竹架，能走',3190,680,(3200,730)),('梯子通上街',2900,665,(2850,690)),('大台阶',2560,663,(2612,668)),('数哥在坡上的棚里吃干粮',3290,480,None)): L.put(t,*T(x,y),T(*to) if to else None,26)
    im.save(HERE+'/02_槐树下_外面.png')
    im,L=base(wc,'同一块，把前墙拿掉','走进门，前面的墙就淡掉，不切画面。住人的屋都有床、有吃饭的地方，还有这家人自己的东西。')
    for t,x,y,to in(('补好的和等着补的',2040,740,(2040,815)),('灶、后间的床',2222,672,(2226,820)),('漏下来的太阳\n正照着小职员',2400,690,(2328,812)),('三口人的床，\n墙上是豆子的画',2700,662,(2664,785)),('拉坯的转盘，满姨在长凳上睡',2640,1010,(2634,853)),('梯子下到泥窖',2810,1010,(2790,900)),('楼下是瓦和瓦刀，楼上睡觉',3010,672,(2945,812)),('漂姐和弟弟，\n一人一张床',2130,480,(2250,572)),('银行：柜台上一大堆，\n换一枚新钱',2400,466,(2488,614)),('粮和水',2830,520,(2700,600)),('数哥家，\n梯子通鸽子房',3010,482,(3146,590)),('泥一块块盖着湿布',3060,1010,(2990,950)),('水洞通河沟',2060,1010,(2110,960))): L.put(t,*T(x,y),T(*to),26)
    im.save(HERE+'/03_槐树下_屋里.png')
def lines_(w):                                    # 直接读 槐树下.json 画，核对数据和图对得上
    import json; D=json.load(open(HERE+'/槐树下.json')); m=130; im=Image.new('RGB',(2880,1080+m+20),PAPER); b=w.crop((1960,460,3400,1000)).convert('RGB'); b=Image.blend(b,Image.new('RGB',b.size,PAPER),.45); im.paste(b.resize((2880,1080),0),(0,m)); d=ImageDraw.Draw(im); T=lambda x,y:(x*2,m+y*2)
    d.text((24,24),'槐树下.json 里能走的线和能变的东西',font=F(46),fill=INK); C=dict(walk=(40,40,40),stairs=(40,40,40),platform=(196,120,0),ladder=(0,124,116)); x=1130
    for k,s in(('walk','地面和台阶'),('platform','能从下面跳上去、按 ↓ 落下来'),('ladder','梯子')): d.line([(x,54),(x+60,54)],fill=C[k],width=9); d.text((x+74,36),s,font=F(28),fill=INK); x+=110+d.textlength(s,font=F(28))+30
    d.rectangle([x,38,x+44,70],outline=(200,30,60),width=4); d.text((x+58,36),'能变的',font=F(28),fill=INK)
    for p in D['props']:
        if p['at'] in('street','upper','roof','under'): d.rectangle([*T(p['x']-p['w']/2,p['foot']-p['h']),*T(p['x']+p['w']/2,p['foot'])],outline=(200,30,60),width=3)
    for p in D['paths']: d.line([T(*q) for q in p['points']],fill=C[p['kind']],width=7)
    for k,(x,y) in D['nodes'].items(): a,b_=T(x,y); d.ellipse([a-7,b_-7,a+7,b_+7],fill=PAPER,outline=INK,width=3)
    for p in D['people']: a,b_=T(p['x'],p['foot']); d.polygon([(a,b_-4),(a-9,b_+12),(a+9,b_+12)],fill=(60,70,170))
    im.save(HERE+'/04_槐树下_能走的线.png')
def lines2_(w):                                   # 读 陶瓦镇其余部分.json 和 槐树下.json，画在一起，看接不接得上
    import json; D=json.load(open(HERE+'/陶瓦镇其余部分.json')); O=json.load(open(HERE+'/槐树下.json')); ox,oy=D['huaishu_offset']; s=1.2; y0,y1=420,1260; half=3000; hh=int((y1-y0)*s); m=130; im=Image.new('RGB',(int(half*s),m+hh*2+50),PAPER); d=ImageDraw.Draw(im)
    C=dict(walk=(40,40,40),stairs=(40,40,40),platform=(196,120,0),ladder=(0,124,116)); d.text((24,24),'陶瓦镇其余部分.json 里能走的线和能变的东西',font=F(46),fill=INK); x=1310
    for k,t in(('walk','地面和台阶'),('platform','能从下面跳上去'),('ladder','梯子')): d.line([(x,54),(x+60,54)],fill=C[k],width=9); d.text((x+74,36),t,font=F(28),fill=INK); x+=110+d.textlength(t,font=F(28))+24
    for c,t in(((200,30,60),'能变的'),((60,70,170),'人')): d.rectangle([x,38,x+44,70],outline=c,width=4); d.text((x+58,36),t,font=F(28),fill=INK); x+=80+d.textlength(t,font=F(28))+24
    d.line([(x,54),(x+60,54)],fill=(170,150,150),width=7); d.text((x+74,36),'已经搭好的槐树下',font=F(28),fill=INK); x+=100+d.textlength('已经搭好的槐树下',font=F(28)); d.ellipse([x+12,42,x+36,66],fill=(255,206,70),outline=INK,width=3); d.text((x+46,36),'接头',font=F(28),fill=INK)
    for row in(0,1):
        a=row*half; b=w.crop((a,y0,a+half,y1)).convert('RGB'); b=Image.blend(b,Image.new('RGB',b.size,PAPER),.45).resize((int(half*s),hh),0); dd=ImageDraw.Draw(b); T=lambda x,y:((x-a)*s,(y-y0)*s)
        for p in O['paths']: dd.line([T(q[0]+ox,q[1]+oy) for q in p['points']],fill=(170,150,150),width=5)
        for p in D['props']: dd.rectangle([*T(p['left'],p['top']),*T(p['left']+p['w'],p['foot'])],outline=(200,30,60),width=3)
        for p in D['lines']: dd.line([T(*q) for q in p['points']],fill=C[p['kind']],width=6)
        for q in D['nodes'].values(): X,Y=T(*q); dd.ellipse([X-6,Y-6,X+6,Y+6],fill=PAPER,outline=INK,width=3)
        for j in D['joins']: X,Y=T(*j['world']); dd.ellipse([X-11,Y-11,X+11,Y+11],fill=(255,206,70),outline=INK,width=3)
        for p in D['people']: X,Y=T(p['x'],p['foot']); dd.rectangle([X-14,Y-58,X+14,Y],outline=(60,70,170),width=3)
        im.paste(b,(0,m+row*(hh+30)))
    im.save(HERE+'/05_陶瓦镇其余部分_能走的线.png')
if __name__=='__main__':
    Z.check(); w,wc=P.scene(False,True),P.scene(True,True); map_(w,wc); day(); scene_(w,wc); lines_(w); lines2_(w); print('标签问题',BAD[0])
