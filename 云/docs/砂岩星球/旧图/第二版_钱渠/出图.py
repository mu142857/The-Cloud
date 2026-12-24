# 出图：在 云/ 下跑
#   "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B docs/砂岩星球/出图.py
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode=True
from PIL import Image,ImageDraw,ImageFont
import 第一段 as S
from 第一段 import lch,G,T,W,H
OUT=S.HERE; FONT='/System/Library/Fonts/Hiragino Sans GB.ttc'
F=lambda s,b=True: ImageFont.truetype(FONT,s,index=2 if b else 0)
INK=(40,34,40); PAPER=(244,238,230); RED=(190,52,44); GREEN=(24,122,72); BLUE=(28,92,170); TEAL=(20,110,104); DIM=(104,94,96)
class Lab:
    def __init__(s,d): s.d=d; s.u=[]; s.bad=0
    def put(s,t,x,y,c=INK,size=24,anchor='m',line=None,bg=PAPER):
        f=F(size); bb=s.d.multiline_textbbox((0,0),t,font=f,spacing=6); w,h=bb[2]-bb[0]+16,bb[3]-bb[1]+14
        x0=x-w/2 if anchor=='m' else x if anchor=='l' else x-w; r=(x0,y,x0+w,y+h)
        for q in s.u:
            if r[0]<q[2] and q[0]<r[2] and r[1]<q[3] and q[1]<r[3]: s.bad+=1; print('  重叠',t.replace('\n','/'))
        iw,ih=s.d.im.size
        if r[0]<0 or r[1]<0 or r[2]>iw or r[3]>ih: s.bad+=1; print('  出界',t.replace('\n','/'),r)
        s.u.append(r)
        if line: s.d.line([((r[0]+r[2])/2,r[3] if line[1]>r[3] else r[1]),line],fill=c,width=3); s.d.ellipse([line[0]-5,line[1]-5,line[0]+5,line[1]+5],fill=c)
        s.d.rounded_rectangle(r,7,fill=bg,outline=c,width=2); s.d.multiline_text((x0+8-bb[0],y+7-bb[1]),t,font=f,fill=c,spacing=6)
def dash(d,pts,c,w=4,on=16,off=11):
    for (a,b),(e,f) in zip(pts,pts[1:]):
        n=math.hypot(e-a,f-b); k=0
        while k<n: u,v=k/n,min(1,(k+on)/n); d.line([(a+(e-a)*u,b+(f-b)*u),(a+(e-a)*v,b+(f-b)*v)],fill=c,width=w); k+=on+off
def arrow(d,p,q,c,w=5):
    t=math.atan2(q[1]-p[1],q[0]-p[0]); d.line([p,q],fill=c,width=w); d.polygon([q]+[(q[0]-20*math.cos(t+s),q[1]-20*math.sin(t+s)) for s in(.45,-.45)],fill=c)

def long(L,Z=2):
    y0=84; vh=540; top=y0+vh+70; ph=(H-44)*Z; oy=top-44*Z
    im=Image.new('RGB',(W*Z,top+ph+230),PAPER); d=ImageDraw.Draw(im); lab=Lab(d)
    for i,(k,n) in enumerate(zip(S.SHOTS,S.SCREENS)):
        im.paste(S.view(L,**k).resize((960,540),0),(i*960,y0))
        if i: d.rectangle([i*960-3,y0,i*960+3,y0+vh],fill=PAPER)
        d.text((i*960+20,20),f'第 {i+1} 屏 · {n}',font=F(38),fill=INK)
        d.text((i*960+20+d.textlength(f'第 {i+1} 屏 · {n}',font=F(38))+24,32),'游戏里看到的样子（色块示意，不是正式美术）',font=F(22,False),fill=DIM)
    d.text((20,top-52),'布局：3360×440 像素，不切屏、不进门，一口气走完。虚线框是一屏 480×270；角色是真实大小。',font=F(26),fill=INK)
    # 布局：主层 + 钱渠 + 淡的中景
    b=Image.new('RGBA',(W,H),(226,218,212,255)); m=L['mid'].copy()
    for i in range(7):
        cx=i*480; cy=S.camy(G(cx+200)); q=m.crop((round(cx*.62),round(cy*.62),round(cx*.62)+480,round(cy*.62)+270)); 
        fade=Image.new('RGBA',(480,270),(226,218,212,0)); a=q.split()[3].point(lambda v:v*32//100); q.putalpha(a); b.alpha_composite(q,(cx,cy))
    b.alpha_composite(L['aqueduct']); b.alpha_composite(L['main'])
    im.paste(b.crop((0,44,W,H)).convert('RGB').resize((W*Z,ph),0),(0,top)); d=ImageDraw.Draw(im); lab.d=d
    P=lambda x,y:(x*Z,oy+y*Z)
    # 视线：能看到的那一块，84 像素
    ov=Image.new('RGBA',im.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
    VIO=(112,60,140)
    def cone(x,f,ey):
        q=x+S.SIGHT*f; od.polygon([P(x+8*f,ey),P(q,ey-14),P(q,G(q)),P(x+8*f,ey+6)],fill=VIO+(70,),outline=VIO+(255,))
    guys=[('dozer','watch',7,1250,-1),('pacer','walk',1,1626,-1),('pacer','walk',3,1794,1),('pacer','walk',1,2536,-1),('pacer','walk',3,2690,1),('dozer','watch',7,2768,-1),('sentry','watch',0,3325,-1)]
    for w_,a,i,x,f in guys: cone(x,f,G(x)-(28 if w_=='dozer' else 50 if w_=='sentry' else 42))
    im.paste(ov,(0,0),ov); d=ImageDraw.Draw(im); lab.d=d
    k=Image.new('RGBA',(W,H),(0,0,0,0))
    for w_,a,i,x,f in guys+[('porter','walk',2,870,-1),('counter','count',5,1978,1),('kid','toss',4,3165,-1)]:
        q,ax,ay,e=S.folk(w_,a,i,f); k.alpha_composite(q,(x-ax,round(G(x))+1-ay))
    for x in (235,1036,2190,3060): k.alpha_composite(S.OCTO,(x-48,round(G(x))-60))
    k=k.crop((0,44,W,H)).resize((W*Z,ph),0); im.paste(k,(0,top),k); d=ImageDraw.Draw(im); lab.d=d
    for p_ in (S.B,S.C): y_=G(p_['lo'])+24; arrow(d,P(1710 if p_ is S.B else 2632,y_),P(p_['lo'],y_),VIO,6); arrow(d,P(1710 if p_ is S.B else 2632,y_),P(p_['hi'],y_),VIO,6)
    for a,b_ in S.gaps(): d.line([P(x,G(x)+9) for x in range(int(a),int(b_)+1,4)],fill=(60,190,110),width=9)
    for i in range(7):
        cx=i*480; cy=S.camy(G(cx+200 if i!=4 else 2190)); x0,y1=P(cx,cy); x2,y2=P(cx+480,cy+270); x0+=3;x2-=3
        dash(d,[(x0,y1),(x2,y1),(x2,y2),(x0,y2),(x0,y1)],(120,104,110),3)
    # 两条路
    hi=[P(2172,248),P(2130,T(2130)-8),P(2244,T(2244)-8),P(2576,T(2576)-8),P(2624,T(2624)-8),P(3040,T(3040)-8),P(3066,246),P(3112,276),P(3150,G(3150)-6)]
    hi=[P(2212,248)]+hi[2:]
    dash(d,hi,BLUE,6)
    ty=lambda s:P(0,s)[1]
    lab.put('拴船的桩子\n往左什么都没有',150,ty(212),line=P(32,298)); lab.put('降落点',470,ty(262))
    lab.put('渠口冻住的一股废钱：第一次踩上去，哗啦响',1160,ty(180),RED,line=P(596,250))
    lab.put('背陶片的人，不抓你\n在他旁边变成罐子试一次',1720,ty(372),GREEN,line=P(870,340))
    lab.put('① 打瞌睡的\n睡 7 秒，抬头看 2.5 秒',2500,ty(372),VIO,line=P(1250,340)); 
    lab.put('② 踱步的：左右走，走到头停一下再转身。等他走过去',3420,ty(382),VIO)
    lab.put('数陶片的老人',3950,ty(256),line=P(1978,306)); lab.put('塌口：碎钱坡 26°，这一屏什么危险都没有\n第一次看见旗和镇子',4400,ty(150),line=P(2200,250))
    lab.put('走上面：谁也看不见你，但拿不到下面的东西',5330,ty(166),BLUE)
    lab.put('③ 两个连着：踱步的走到头，瞌睡的吓一跳，假装醒着；他一走又睡了',5290,ty(382),VIO)
    lab.put('第一栋房子，整栋拿钱砌的',6130,ty(362),line=P(3050,300)); 
    lab.put('站岗的：先远远\n看见，第二段才用',6590,ty(362),VIO,line=P(3325,312))
    y=top+ph+22; x=20
    for c,t in(((60,190,110),'绿条：站在这里能变成旁边那件东西；没绿条的地方只能变鼓包'),((112,60,140),'紫色：这个人看得到的地方，84 像素；箭头是他来回走的路'),(BLUE,'蓝虚线：上面那条路，不想躲就走')):
        d.rectangle([x,y+6,x+50,y+26],fill=c); d.text((x+62,y),t,font=F(28),fill=INK); x+=62+d.textlength(t,font=F(28))+70
    seg=['空。影子朝右，\n天平也在右边','踩上钱坡，看清废钱；\n变成罐子，试一次','他睡着就走过去，\n几乎不会失败','变成一垛钱，\n等他从面前走过去','松一口气，\n站在高处看见旗和镇子','前面学的两样，\n放在一起用一次','走到第一栋钱房子，\n直接进镇子']
    for i,t in enumerate(seg): d.multiline_text((i*960+24,y+60),t,font=F(34),fill=INK,spacing=10)
    print('长图标签问题',lab.bad); im.save(os.path.join(OUT,'01_第一段_整条.png'),optimize=True)
    for n,a,b_ in(('左',0,2880),('中',2880,5760),('右',3840,6720)): im.crop((a,0,b_,im.height)).save(os.path.join(OUT,f'01_第一段_{n}.png'),optimize=True)

def hides(L):
    J=S.JAR; K=S.STK
    R1=[(dict(px=1036,men=[('dozer','sleep',0,1250,-1,'z')]),'他坐着睡。\n先站远处看清楚'),(dict(px=1036,octo=J,men=[('dozer','watch',7,1250,-1,None)]),'抬头看一眼，2.5 秒。\n看得很近，照不到你'),
        (dict(px=1190,men=[('dozer','sleep',4,1250,-1,'z')]),'又睡了，7 秒。\n从他面前走过去'),(dict(px=1330,men=[('dozer','watch',7,1250,-1,None)]),'他再抬头的时候，\n你已经在他身后')]
    R2=[(dict(px=1485,octo=K,men=[('pacer','walk',1,1626,-1,None)]),'他朝你走过来。\n你是一垛钱'),(dict(px=1600,men=[('pacer','walk',3,1745,1,None)]),'他转身走远，\n跟到下一垛旁边'),
        (dict(px=1704,octo=K,men=[('pacer','walk',5,1735,-1,None)]),'他走回来，\n从你面前擦过去'),(dict(px=1800,men=[('pacer','walk',1,1660,-1,None)]),'他背对着你，\n往前跑')]
    R3=[(dict(px=2385,octo=K,men=[('pacer','walk',1,2560,-1,None),('dozer','sleep',0,2768,-1,'z')]),'先等踱步的转身，\n和上次一样'),(dict(px=2606,octo=K,men=[('pacer','watch',2,2727,1,None),('dozer','watch',7,2768,-1,'!')]),'他走到头，瞌睡的吓一跳，\n假装一直醒着'),
        (dict(px=2606,octo=K,men=[('pacer','walk',3,2572,-1,None),('dozer','sleep',2,2768,-1,'z')]),'他从你面前走回去，\n瞌睡的又睡了'),(dict(px=2720,men=[('pacer','walk',1,2545,-1,None),('dozer','sleep',4,2768,-1,'z')]),'一个背对着，一个睡着，\n跑过去')]
    w=4*960+3*16+40; im=Image.new('RGB',(w,3*750+30),PAPER); d=ImageDraw.Draw(im)
    for r,(row,t) in enumerate(((R1,'① 打瞌睡的 · 只教一件事：他睡着你就走'),(R2,'② 踱步的 · 只教一件事：等他转身'),(R3,'③ 两个连着 · 没有新东西，把前面两样用一次'))):
        y=16+r*750; d.text((20,y),t,font=F(38),fill=(112,60,140))
        for i,(k,c) in enumerate(row):
            x=20+i*976; im.paste(S.view(L,**k).resize((960,540),0),(x,y+60)); d.multiline_text((x+6,y+610),f'{i+1}. '+c.replace('\n','\n    '),font=F(32),fill=INK,spacing=8)
    im.save(os.path.join(OUT,'02_三次躲藏.png'),optimize=True)

def planet():
    w,h=1760,560; b=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(b)
    b.paste(S.daysky(w,360),(0,0)); d.rectangle([0,300,w,h],fill=lch(.90,.04,68))
    g=lambda x:330 if x<200 else 330-(x-200)*.02 if x<1210 else 310
    for a,e,t in((30,260,292),(420,640,284),(760,900,296)): S.heap(d,a,e,325,t,.84,.045,52,a)
    gx,by=1010,g(1010); S.scale(d,gx,by,.335,.66,.045,42)
    pit=[(1210,310),(1226,352),(1268,356),(1284,404),(1332,408),(1350,462),(1560,470),(1590,404),(1640,398),(1664,346),(1700,340),(1716,308),(w,306)]
    d.polygon([(1210,310),(1716,308)]+[p for p in reversed(pit[:-1])],fill=lch(.78,.05,56))
    for i,(a,e,t) in enumerate(((1300,1390,430),(1450,1560,440))): pass
    pts=[(x,g(x)) for x in range(0,1211,10)]+pit
    d.polygon(pts+[(w,h),(0,h)],fill=lch(.54,.07,36))
    for k,(o,l) in enumerate([(16,.53),(40,.47),(80,.42),(130,.37)]): d.polygon([(x,min(h,y+o+2*math.sin(x/40+k))) for x,y in pts]+[(w,h),(0,h)],fill=lch(l,.055,28))
    d.line(pts,fill=lch(.80,.065,62),width=3)
    ty=lambda x:g(x)-26
    d.polygon([(150,ty(150)),(1212,ty(1200)-8),(1212,ty(1200)),(150,ty(150)+8)],fill=lch(.61,.06,40)); d.line([(150,ty(150)),(1212,ty(1200)-8)],fill=lch(.68,.07,52),width=2)
    for x in range(168,1200,28): d.rectangle([x,ty(x)+6,x+4,g(x)],fill=lch(.50,.05,34))
    S.heap(d,96,190,331,304,.60,.095,40,3); S.heap(d,268,318,330,312,.60,.095,40,4)
    import random; r=random.Random(5)
    for x in range(330,452,13): S.stack(d,x,g(x)+1,9,r.randint(10,17),.52,x,bh=3)
    for x,ww,hh in((474,24,20),(506,18,34),(530,28,24),(566,20,44),(592,34,30),(634,22,38),(664,26,22)):
        d.rectangle([x,g(x)-hh,x+ww,g(x)+1],fill=lch(.57,.075,40)); d.rectangle([x,g(x)-hh,x+5,g(x)],fill=lch(.70,.07,54)); d.rectangle([x-1,g(x)-hh-2,x+ww+1,g(x)-hh],fill=lch(.68,.06,56)); d.rectangle([x+5,g(x)-10,x+10,g(x)],fill=lch(.32,.04,20))
    bx=752; d.rectangle([bx,g(bx)-62,bx+66,g(bx)+1],fill=lch(.70,.03,75)); d.rectangle([bx,g(bx)-62,bx+10,g(bx)],fill=lch(.80,.03,80)); d.rectangle([bx-4,g(bx)-67,bx+70,g(bx)-62],fill=lch(.50,.05,190))
    for q in(8,24,40): d.rectangle([bx+q,g(bx)-50,bx+q+7,g(bx)-34],fill=lch(.45,.055,190))
    d.rectangle([bx+26,g(bx)-18,bx+38,g(bx)],fill=lch(.30,.04,200)); d.rectangle([bx+30,g(bx)-132,bx+32,g(bx)-67],fill=lch(.42,.03,60)); d.polygon([(bx+33,g(bx)-131),(bx+72,g(bx)-126),(bx+66,g(bx)-117),(bx+71,g(bx)-108),(bx+33,g(bx)-112)],fill=lch(.55,.075,185))
    for x,y,s in((1240,352,1),(1304,404,1.3),(1610,398,1.2),(1680,340,.9)):
        d.polygon([(x-13*s,y),(x-11*s,y-14*s),(x-4*s,y-22*s),(x+4*s,y-22*s),(x+11*s,y-14*s),(x+13*s,y)],fill=lch(.50,.07,34)); d.pieslice([x-5*s,y-9*s,x+5*s,y+7*s],180,360,fill=lch(.28,.03,20))
    d.pieslice([1604,387,1616,407],180,360,fill=lch(.78,.12,60)); d.polygon([(1608,372),(1613,372),(1626,330),(1640,300),(1620,322)],fill=lch(.66,.02,40))       # 还在冒烟的那一座
    d.line([(1180,by-196),(1400,404-0),(1400,466)],fill=lch(.36,.03,30),width=1)
    d.rectangle([1392,452,1408,466],fill=lch(.36,.03,30))
    d.ellipse([52,306,84,334],fill=lch(.50,.03,70))
    Z=2; top=150; im=Image.new('RGB',(w*Z,top+h*Z+300),PAPER); im.paste(b.convert('RGB').resize((w*Z,h*Z),0),(0,top)); d=ImageDraw.Draw(im); lab=Lab(d); P=lambda x,y:(x*Z,top+y*Z)
    d.text((24,20),'整颗星球：一条钱渠串到底，去的时候沿着钱往回走，回来的时候坐着钱滑回飞船',font=F(44),fill=INK); d.text((24,86),'侧面示意，长短和高低都不按比例。',font=F(28,False),fill=DIM)
    ret=[P(x,y) for x,y in((1150,by-190),(1150,ty(1150)-16),(1150,ty(1200)-16),(700,ty(700)-12),(200,ty(200)-12))]; dash(d,ret,RED,8,26,14); arrow(d,ret[-1],P(168,ty(168)-6),RED,8)
    go=[P(x,g(x)+10) for x in(84,1200)]; dash(d,go,BLUE,7,22,14); q=[(1200,320),(1214,362),(1258,366),(1274,414),(1322,418),(1340,472),(1396,478)]; dash(d,[P(*v) for v in q],BLUE,7,22,14)
    dash(d,[P(1406,462),P(1406,404),P(1190,by-204)],BLUE,7,22,14)
    lab.put('飞船',68*Z,top+262*Z,line=P(68,308)); lab.put('钱渠',250*Z,top+240*Z,line=P(250,ty(250))); lab.put('上层的旗',700*Z,top+158*Z,TEAL,line=P(786,g(752)-122)); lab.put('小职员的屋子 + 星际银行',640*Z,top+212*Z,TEAL,line=P(764,g(752)-50))
    lab.put('这头压着一枚新钱',890*Z,top+262*Z,TEAL,line=P(1010-420*.335,by-18)); lab.put('那头是一座山的废钱，翘在天上',1190*Z,top+16*Z,RED,line=P(1160,by-236)); lab.put('大天平',1010*Z,top+70*Z,line=P(1010,by-190))
    lab.put('只有这座窑还在冒烟',1560*Z,top+240*Z,line=P(1610,378)); lab.put('坐吊篮上到高的那头',1420*Z,top+150*Z,BLUE,line=P(1302,260)); lab.put('拔掉销子，钱冲下来，坐着它回飞船',420*Z,top+196*Z,RED,line=P(470,ty(470)-14))
    segs=[(0,460,'第一段\n空码头和钱垛场','3360 像素。这次做细'),(460,730,'第二段\n钱砌的镇子','约 2880'),(730,900,'第三段\n旗下面','约 1440'),(900,1210,'第四段\n天平脚下','约 1920'),(1210,1716,'第五段\n挖空的坑','约 2880，往下 800'),(1716,1760,'','')]
    y=top+h*Z+14
    for i,(a,e,t,n) in enumerate(segs[:-1]):
        d.rectangle([a*Z+4,y,e*Z-4,y+10],fill=[(176,96,66),(150,72,60),(20,110,104),(130,104,90),(110,60,56)][i]); d.multiline_text((a*Z+10,y+24),t,font=F(34),fill=INK,spacing=8); d.text((a*Z+10,y+122),n,font=F(26,False),fill=DIM)
    d.text((24,y+196),'第六段 · 上天平，坐着钱回家：从高盘子拔销子，沿钱渠一路滑回第一段，把走过的地方倒着再看一遍。',font=F(32),fill=RED)
    print('总图标签问题',lab.bad); im.save(os.path.join(OUT,'00_整颗星球.png'),optimize=True)

if __name__=='__main__':
    L=S.build(); planet(); long(L); hides(L)
    print({f:os.path.getsize(os.path.join(OUT,f))//1024 for f in sorted(os.listdir(OUT)) if f.endswith('.png')})
