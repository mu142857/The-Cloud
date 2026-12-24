# 出砂岩星球的灰盒布局图和房间连接图。跑法（在 云/ 下）：
#   "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" docs/砂岩星球/画图.py
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); YUN = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from 房间数据 import R, OLD, ground_y, gaps, REACH
FONT = '/System/Library/Fonts/Hiragino Sans GB.ttc'
_f = {}
def F(s, b=False):
    if (s,b) not in _f: _f[(s,b)] = ImageFont.truetype(FONT, s, index=2 if b else 0)
    return _f[(s,b)]
BG=(236,233,228); INK=(38,36,42); DIM=(104,100,108)
COL={'地':(92,88,98),'变':(34,120,72),'偷':(176,116,10),'巡':(196,48,44),'出':(30,92,168),'人':(122,62,150)}
NAME={'地':'建筑和地形','变':'能变成的东西','偷':'能偷的东西','巡':'巡逻的人','出':'出入口','人':'住着谁'}
OCTO=Image.open(os.path.join(YUN,'art/characters/octo/octo.png')).convert('RGBA').crop((12,3,84,63))   # 第 0 帧；一帧 96×80，脚底 (48,60)
KEEP=Image.open(os.path.join(YUN,'art/characters/keeper/keeper.png')).convert('RGBA').crop((0,0,40,52)) if os.path.exists(os.path.join(YUN,'art/characters/keeper/keeper.png')) else None

def tw(d,t,f): b=d.textbbox((0,0),t,font=f); return b[2]-b[0]
class Pills:
    def __init__(s,d,area): s.d=d; s.used=[]; s.area=area; s.bad=0; s.todo=[]
    def block(s,r): s.used.append(r)
    def hit(s,r): return any(r[0]<u[2]+3 and u[0]<r[2]+3 and r[1]<u[3]+3 and u[1]<r[3]+3 for u in s.used)
    def put(s,t,c,x,y,size=20):
        f=F(size,True); w=tw(s.d,t,f)+14; h=size+10; ax0,ay0,ax1,ay1=s.area
        cand=[(0,0)]+[(dx,dy) for rad in range(14,190,12) for dx,dy in ((0,-rad),(rad,-rad),(-rad,-rad),(rad,0),(-rad,0),(0,rad),(rad*2,-rad),(-rad*2,-rad))]
        for dx,dy in cand:
            r=[x+dx-w/2,y+dy-h,x+dx+w/2,y+dy]
            if r[0]<ax0+2: r[2]+=ax0+2-r[0]; r[0]=ax0+2
            if r[2]>ax1-2: r[0]-=r[2]-ax1+2; r[2]=ax1-2
            if r[1]<ay0+2 or r[3]>ay1-2: continue
            if not s.hit(r): break
        else: s.bad+=1; print('  放不下', t)
        s.todo.append((t,c,f,r,(x,y) if abs(dx)+abs(dy)>20 else None)); s.used.append(r)
    def draw(s):      # 先画完所有引线，再画标签，线不会压住字
        for t,c,f,r,o in s.todo:
            if o: s.d.line([o,((r[0]+r[2])/2,(r[1]+r[3])/2)],fill=c,width=2)
        for t,c,f,r,o in s.todo:
            s.d.rounded_rectangle(r,6,fill=c); s.d.text((r[0]+7,r[1]+3),t,font=f,fill=(255,255,255))

def room(key,r,labels=True):
    W,H=r['size']; tall=H>W
    k=1.2 if tall else 1920/W if W>=700 else 2.0
    vw,vh=round(W*k),round(H*k); top=112
    legw=1920-vw-70 if tall else 0
    if W<700: legw=1920-vw-70
    side=legw>0
    cw=1920
    im=Image.new('RGB',(cw,top+vh+(40 if side else 900)),BG); d=ImageDraw.Draw(im)
    d.text((24,18),r['name'],font=F(40,True),fill=INK)
    x=24+tw(d,r['name'],F(40,True))+26
    d.text((x,20),f"{W}×{H} 像素 · {r['kind']} · {key}",font=F(22),fill=DIM)
    d.text((x,54),'虚线框 = 一整屏 480×270。绿条 = 站在这里能变成东西；没绿条的地面只能变鼓包。',font=F(22),fill=DIM)
    ox=0 if not side else 24; oy=top
    X=lambda v:ox+v*k; Y=lambda v:oy+v*k
    d.rectangle([ox,oy,ox+vw-1,oy+vh-1],fill=(214,212,210))
    lay=Image.new('RGBA',im.size,(0,0,0,0)); ld=ImageDraw.Draw(lay)
    shade=[(190,187,188),(166,162,166),(140,136,142)]
    def poly(s,c,o=None):
        if isinstance(s,tuple): d.rectangle([X(s[0]),Y(s[1]),X(s[2]),Y(s[3])],fill=c,outline=o,width=2)
        else: d.polygon([(X(a),Y(b)) for a,b in s],fill=c,outline=o)
    if 'wheel' in r:
        cx,cy,rad=r['wheel']; b=lambda q:[X(cx-q),Y(cy-q),X(cx+q),Y(cy+q)]
        d.ellipse(b(rad-30),fill=shade[0]); d.ellipse(b(rad-80),fill=(206,203,203)); d.ellipse(b(60),fill=shade[1])
        for i in range(12):
            a=i*math.pi/6+.2; d.line([(X(cx+50*math.cos(a)),Y(cy+50*math.sin(a))),(X(cx+(rad-60)*math.cos(a)),Y(cy+(rad-60)*math.sin(a)))],fill=shade[1],width=int(12*k))
            c,s=math.cos(a),math.sin(a); q=[(-36,-34),(36,-26),(30,34),(-30,38)]
            d.polygon([(X(cx+(rad-12)*c+u*c-v*s),Y(cy+(rad-12)*s+u*s+v*c)) for u,v in q],fill=shade[2])
        d.rectangle([0,oy,ox-1,oy+vh],fill=BG)
    for n,s,lv in r['地']:
        if s is not None and lv==0: poly(s,shade[0])
    for n,s,lv in r['地']:
        if s is not None and lv: poly(s,shade[lv],(118,114,122))
    g=[(X(a),Y(b)) for a,b in r['ground']]
    if r['ground'][0][0]>0: g=[(X(0),g[0][1])]+g+[(X(W),g[-1][1])]
    d.polygon(g+[(g[-1][0],oy+vh-1),(g[0][0],oy+vh-1)],fill=(122,116,120)); d.line(g,fill=INK,width=5)
    for a,y,b in r['decks']: d.rectangle([X(a),Y(y),X(b),Y(y)+7],fill=INK)
    for l in r['ladders']:
        if l[0]=='stairs': d.line([(X(l[1]),Y(l[2])),(X(l[3]),Y(l[4]))],fill=INK,width=6)
        else:
            x0,a,b=l[:3]
            if '绳' in l[3]: d.line([(X(x0),Y(a)),(X(x0),Y(b))],fill=INK,width=2)
            else:
                for q in(-7,7): d.line([(X(x0+q),Y(a)),(X(x0+q),Y(b))],fill=INK,width=3)
                for yy in range(int(a),int(b),12): d.line([(X(x0-7),Y(yy)),(X(x0+7),Y(yy))],fill=INK,width=2)
    if 'dashed' in r:
        y,t=r['dashed']; 
        for q in range(0,vw,22): d.line([(ox+q,Y(y)),(ox+q+11,Y(y))],fill=(150,60,50),width=3)
    # 巡逻：视线（淡红）+ 地面红线
    def fy(x,y): return ground_y(r,x) if y is None else y
    for n,a,b,s,y in r['巡']:
        up=[(X(q),Y(fy(q,y)-40)) for q in (b,)]
        ld.polygon([(X(b),Y(fy(b,y)-42)),(X(b+s),Y(fy(b,y)-66)),(X(b+s),Y(min(fy(b,y),fy(b+s,y) if y is None else y))),(X(b),Y(fy(b,y)-20))],fill=(230,70,60,60))
        ld.polygon([(X(a),Y(fy(a,y)-42)),(X(a-s),Y(fy(a,y)-66)),(X(a-s),Y(fy(a,y))),(X(a),Y(fy(a,y)-20))],fill=(230,70,60,38))
    im.paste(lay,(0,0),lay); d=ImageDraw.Draw(im)
    clip=[ox,oy,ox+vw,oy+vh]
    if side: d.rectangle([ox+vw,oy,cw,oy+vh],fill=BG)
    # 找一块空地放角色：不压住东西、门、梯子
    busy=[(x-w/2,x+w/2,fy(x,y)) for n,x,w,h,y in r['变']]+[(x-14,x+14,y) for n,x,y in r['出']]+[(x-8,x+8,y) for n,x,y in r['偷']+r['人']]+[(l[0]-9,l[0]+9,l[2]) for l in r['ladders'] if l[0]!='stairs']
    def free(want,lo,hi,yf,half):
        for q in sorted(range(int(lo),int(hi),6),key=lambda q:abs(q-want)):
            if all(q+half<u or q-half>v or abs(yf(q)-yy)>75 for u,v,yy in busy): busy.append((q-half,q+half,yf(q))); return q
        return want
    gx={}
    for n,a,b,s,y in r['巡']:
        pts=[(X(q),Y(fy(q,y))-9) for q in range(a,b+1,10)]; d.line(pts,fill=COL['巡'],width=5)
        for q,sg in((a,1),(b,-1)): yy=Y(fy(q,y))-9; d.polygon([(X(q)-sg*10,yy),(X(q)+sg*4,yy-9),(X(q)+sg*4,yy+9)],fill=COL['巡'])
        if KEEP:
            K=KEEP.resize((round(40*k),round(52*k)),0); m=free((a+b)//2,a+10,b-10,lambda q:fy(q,y),14); gx[n]=m; im.paste(K,(round(X(m)-20*k),round(Y(fy(m,y))-52*k)),K)
    # 绿条
    for n,x,w,h,y in r['变']:
        yy=fy(x,y); a,b=max(0,x-w/2-REACH),min(W,x+w/2+REACH)
        pts=[(X(q),Y(fy(q,None) if (y is None or abs(ground_y(r,x)-yy)<3) else yy)+13) for q in range(int(a),int(b)+1,6)]
        d.line(pts,fill=(52,168,100),width=8)
        d.rounded_rectangle([X(x-w/2),Y(yy-h),X(x+w/2),Y(yy)],4,fill=(150,200,166),outline=COL['变'],width=3)
    for n,x,y in r['偷']: d.ellipse([X(x)-8,Y(y)-8,X(x)+8,Y(y)+8],fill=(250,200,70),outline=COL['偷'],width=3)
    for n,x,y in r['出']:
        d.rounded_rectangle([X(x)-12*k,max(oy+3,Y(y)-56*k),X(x)+12*k,Y(y)],4,outline=COL['出'],width=4)
    if not labels: return im.crop((ox,oy,ox+vw,oy+vh))
    P=Pills(d,clip)
    # 屏幕框 + 角色
    for i,(cx,cy,t) in enumerate(r['cams']):
        q=[X(cx),Y(cy),X(cx+480),Y(cy+270)]; 
        q=[max(q[0],ox+2),max(q[1],oy+2),min(q[2],ox+vw-3),min(q[3],oy+vh-3)]
        for a,b in(((q[0],q[1]),(q[2],q[1])),((q[0],q[3]),(q[2],q[3])),((q[0],q[1]),(q[0],q[3])),((q[2],q[1]),(q[2],q[3]))):
            n=int(math.dist(a,b)//24)+1
            for j in range(n):
                u,v=j/n,(j+.55)/n; d.line([(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u),(a[0]+(b[0]-a[0])*v,a[1]+(b[1]-a[1])*v)],fill=(70,66,78),width=3)
        lab='一屏：'+t; w=tw(d,lab,F(20,True)); ty=q[1]+6 if k<1 else q[3]-34; P.todo.append((lab,(70,66,78),F(20,True),[q[0]+6,ty,q[0]+w+20,ty+30],None)); P.block([q[0]+6,ty,q[0]+w+18,ty+28])
        lv=lambda q:max([v for v in [ground_y(r,q)]+[yy for a,yy,b in r['decks'] if a<=q<=b] if cy+60<=v<=cy+268] or [ground_y(r,q)])
        px=free(cx+220,max(cx+40,r['ground'][0][0]+30),min(cx+440,r['ground'][-1][0]-30),lv,32); py=lv(px)
        O=OCTO.resize((round(72*k),round(60*k)),0); im.paste(O,(round(X(px)-36*k),round(Y(py)-57*k)),O); P.block([X(px)-28*k,Y(py)-46*k,X(px)+28*k,Y(py)])
    if 'dashed' in r:
        t=r['dashed'][1]; w=tw(d,t,F(20)); xx=ox+vw*.40; yy=Y(r['dashed'][0])-30; d.rectangle([ox+24,yy-2,ox+30+w,yy+24],fill=(214,212,210)); d.text((ox+27,yy),t,font=F(20),fill=(150,60,50)); P.block([ox+24,yy-2,ox+30+w,yy+24])
    leg={c:[] for c in COL}
    for n,x,y in r['偷']: P.block([X(x)-10,Y(y)-10,X(x)+10,Y(y)+10])
    for i,(n,x,y) in enumerate(r['出'],1): P.put(f'出{i}',COL['出'],X(x),max(oy+36,Y(y)-58*k)); leg['出'].append((f'出{i}',n))
    for i,(n,x,w,h,y) in enumerate(r['变'],1): P.put(f'变{i}',COL['变'],X(x),Y(fy(x,y)-h)-4); leg['变'].append((f'变{i}',f'{n}  {w}×{h}'))
    for i,(n,x,y) in enumerate(r['偷'],1): P.put(f'偷{i}',COL['偷'],X(x),Y(y)-12); leg['偷'].append((f'偷{i}',n))
    for i,(n,a,b,s,y) in enumerate(r['巡'],1): P.put(f'巡{i}',COL['巡'],X(gx.get(n,(a+b)//2)),Y(fy(gx.get(n,(a+b)//2),y)-54)); leg['巡'].append((f'巡{i}',f'{n}  走 {a}～{b}，看 {s} 远'))
    for i,(n,x,y) in enumerate(r['人'],1): P.put(f'人{i}',COL['人'],X(x),Y(y)-20*k); leg['人'].append((f'人{i}',n))
    j=0
    for n,s,lv in r['地']:
        j+=1
        if s is None: cx,cy=r['wheel'][0]-60,r['wheel'][1]-120
        elif isinstance(s,tuple): cx,cy=(s[0]+s[2])/2,s[1]+24
        else: cx=sum(a for a,b in s)/len(s); cy=min(b for a,b in s)*.7+max(b for a,b in s)*.3
        cx,cy=r.get('lab',{}).get(j,(cx,cy))
        P.put(f'地{j}',COL['地'],X(cx),Y(cy)); leg['地'].append((f'地{j}',n))
    P.draw()
    # 图例
    order=['地','变','偷','巡','出','人']; fs=22; lh=33
    def block(c,x,y,mw):
        d.text((x,y),NAME[c],font=F(24,True),fill=COL[c]); y+=38
        if not leg[c]: d.text((x,y),'没有',font=F(fs),fill=DIM); return y+lh
        for tag,t in leg[c]:
            d.text((x,y),tag,font=F(fs,True),fill=COL[c]); xx=x+58; line=''
            for ch in t:
                if tw(d,line+ch,F(fs))>mw-58: d.text((xx,y),line,font=F(fs),fill=INK); y+=lh-4; line=ch
                else: line+=ch
            d.text((xx,y),line,font=F(fs),fill=INK); y+=lh
        return y
    if side:
        x=ox+vw+34; two=legw>800; y=oy; ys=[oy,oy]; mw=(legw-30)//2 if two else legw
        for i,c in enumerate(order):
            z=ys.index(min(ys)) if two else 0
            ys[z]=block(c,x+z*(mw+30),ys[z],mw)+20
        end=max(max(ys),oy+vh)
    else:
        mw=600; ys=[oy+vh+24]*3
        for i,c in enumerate(order):
            if c=='人' and not leg[c]: continue
            z=i%3; ys[z]=block(c,28+z*(mw+34),ys[z],mw)+16
        end=max(ys)
    im=im.crop((0,0,cw,int(end)+16)); fn=f"{list(R).index(key)+1:02d}_{r['name']}.png"; im.save(os.path.join(HERE,fn)); print(fn,im.size,'放不下的标签',P.bad)
    return room(key,r,False)

def comp(d,cam):
    o=Image.new('RGBA',(480,270))
    for l,k in [('sky',0),('ridge',.06),('distant',.11),('far',.18),('midfar',.38),('mid',.62),('main',1)]:
        p=os.path.join(YUN,'art',d,l+'.png')
        if os.path.exists(p):
            t=Image.open(p).convert('RGBA'); x=int(cam*k); o.alpha_composite(t.crop((x,0,x+480,270)))
    return o.convert('RGB')

def mapimg(thumbs):
    W,H=2000,1500; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im); bw,bh=330,236
    A=lambda p:Image.open(os.path.join(YUN,'art',p)).convert('RGB')
    T={'canyon':comp('canyon',0),'canyon_slot':comp('canyon_slot',0),'canyon_foldshore':A('canyon_foldshore/_preview/主层全貌.png'),'canyon_colorhouse':A('canyon_colorhouse/_preview/final.png'),'canyon_windstairs':A('canyon_windstairs/_preview/final_cam_筛脚.png')}
    T.update(thumbs)
    c=[30,435,835,1235,1640]; q=[190,520,850,1180]
    pos={'canyon_bunks':(0,0),'canyon_countroom':(1,0),'canyon_bigwheel':(2,0),'canyon_redroom':(3,0),'canyon_windstairs':(4,0),'canyon_waterhouse':(0,1),'canyon_wheeltown':(1,1),'canyon_colorhouse':(3,1),'canyon_foldshore':(4,1),'canyon_nailhouse':(0,2),'canyon_benches':(1,2),'canyon_slot':(4,2),'canyon':(2,3)}
    B={k:(c[a],q[b],c[a]+bw,q[b]+bh) for k,(a,b) in pos.items()}
    d.text((30,22),'砂岩星球 · 房间连接图',font=F(44,True),fill=INK)
    d.text((570,38),'一颗小星球，往左走是平路，往右走是山路，绕一圈都到大轮。',font=F(26),fill=DIM)
    L=(70,66,78); S=(196,48,44); G=(34,120,72)
    def line(pts,col=L,dash=False,arrow=False,w=6):
        for a,b in zip(pts,pts[1:]):
            if dash:
                n=max(1,int(math.dist(a,b)//24))
                for i in range(n): u,v=i/n,(i+.55)/n; d.line([(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u),(a[0]+(b[0]-a[0])*v,a[1]+(b[1]-a[1])*v)],fill=col,width=w)
            else: d.line([a,b],fill=col,width=w)
        if arrow:
            a,b=pts[-2],pts[-1]; t=math.atan2(b[1]-a[1],b[0]-a[0]); d.polygon([b]+[(b[0]-22*math.cos(t+s),b[1]-22*math.sin(t+s)) for s in(.45,-.45)],fill=col)
    labs=[]
    def lab(t,x,y,col=L): labs.append((t,x,y,col))
    b=B
    mid=lambda k:((b[k][0]+b[k][2])/2,(b[k][1]+b[k][3])/2)
    # 平路
    line([(b['canyon'][0],1300),(600,1300),(600,b['canyon_benches'][3])]); lab('往左：平路',600,1200)
    line([(600,b['canyon_benches'][1]),(600,b['canyon_wheeltown'][3])]); lab('坑底进镇',600,803)
    line([(b['canyon_wheeltown'][2],600),(910,600),(910,b['canyon_bigwheel'][3])]); lab('镇子左头',910,560)
    line([(b['canyon_wheeltown'][0],600),(b['canyon_waterhouse'][2],600)]); line([(b['canyon_wheeltown'][0],690),(b['canyon_waterhouse'][2],690)])
    lab('正门',398,600); lab('后门',398,690)
    line([(480,b['canyon_wheeltown'][1]),(480,473),(270,473),(270,b['canyon_bunks'][3])]); lab('门',375,473)
    line([(190,b['canyon_bunks'][1]),(190,140),(910,140),(910,b['canyon_bigwheel'][1])]); lab('天窗上一层',560,140)
    line([(b['canyon_bigwheel'][0],300),(b['canyon_countroom'][2],300)]); lab('门',800,300)
    line([(b['canyon_bigwheel'][2],250),(b['canyon_redroom'][0],250)],S); line([(b['canyon_bigwheel'][2],350),(b['canyon_redroom'][0],350)]); lab('钥匙',1200,250,S); lab('天窗',1200,350)
    line([(b['canyon_benches'][0],960),(b['canyon_nailhouse'][2],960)]); lab('吊篮',398,960)
    # 山路
    line([(b['canyon'][2],1300),(1805,1300),(1805,b['canyon_slot'][3])]); lab('往右：山路',1805,1200)
    line([(1805,b['canyon_slot'][1]),(1805,b['canyon_foldshore'][3])]); lab('钻出狭缝',1805,803)
    line([(1720,b['canyon_foldshore'][1]),(1720,b['canyon_windstairs'][3])]); line([(1890,b['canyon_foldshore'][1]),(1890,b['canyon_windstairs'][3])]); lab('低路',1720,473); lab('高路',1890,473)
    line([(b['canyon_foldshore'][0],640),(b['canyon_colorhouse'][2],640)]); lab('门',1602,640)
    line([(b['canyon_windstairs'][0],340),(1602,340),(1602,560),(b['canyon_colorhouse'][2],560)]); lab('后门',1602,440)
    line([(1805,b['canyon_windstairs'][1]),(1805,140),(1070,140),(1070,b['canyon_bigwheel'][1])],G); lab('缆绳滑过去（新接）',1440,140,G)
    # 单向
    line([(1000,b['canyon_bigwheel'][3]),(1000,930),(b['canyon_benches'][2],930)],G,True,True); lab('滑槽：只能下',1000,850,G)
    line([(b['canyon_wheeltown'][2],700),(1400,700),(1400,790),(1190,790),(1190,480),(1340,480),(1340,b['canyon_redroom'][3])][:0] or [(b['canyon_wheeltown'][2],700),(1130,700),(1130,473),(1400,473),(1400,b['canyon_redroom'][3])],S,True,True); lab('变成货，被抬进去',1130,700,S)
    for k,(x0,y0,x1,y1) in B.items():
        old=k in OLD; col=(38,104,92) if old else (196,104,28)
        nm,sz=OLD[k] if old else (R[k]['name'],f"{R[k]['size'][0]}×{R[k]['size'][1]}")
        d.rectangle([x0,y0,x1,y1],fill=(250,248,244),outline=col,width=6)
        t=T[k]; aw,ah=bw-12,134; s=max(aw/t.width,ah/t.height); t2=t.resize((round(t.width*s),round(t.height*s)),0 if s>=1 else 1)
        oy=(t2.height-ah)//2 if k!='canyon_foldshore' else (t2.height-ah)
        oxx=(t2.width-aw)//2
        im.paste(t2.crop((oxx,oy,oxx+aw,oy+ah)),(x0+6,y0+6))
        d.text((x0+14,y0+148),nm,font=F(30,True),fill=INK)
        tag='已画好' if old else '要新做'; w=tw(d,tag,F(22,True)); d.rounded_rectangle([x1-w-30,y0+150,x1-12,y0+182],6,fill=col); d.text((x1-w-21,y0+154),tag,font=F(22,True),fill=(255,255,255))
        d.text((x0+14,y0+194),sz.replace('，横着接两遍 = 1920',' ×2'),font=F(22),fill=DIM)
        if k=='canyon': d.text((x0+206,y0+194),'降落在这',font=F(22,True),fill=S)
    used=[]
    for t,x,y,col in labs:
        w=tw(d,t,F(22,True)); r=[x-w/2-8,y-17,x+w/2+8,y+17]
        for u in list(B.values())+used:
            if r[0]<u[2] and u[0]<r[2] and r[1]<u[3] and u[1]<r[3]: print('  地图标签压住了',t)
        used.append(r); d.rounded_rectangle(r,6,fill=BG,outline=col,width=2); d.text((x-w/2,y-13),t,font=F(22,True),fill=col)
    x,y=30,1215
    for col,dash,t in((L,0,'两边都能走'),(S,0,'要钥匙'),(G,0,'新接的捷径'),(G,1,'只能往箭头那边走')):
        line([(x,y),(x+80,y)],col,dash,dash); d.text((x+96,y-14),t,font=F(24),fill=INK); y+=44
    line([(x,y),(x+80,y)],S,True,True); d.text((x+96,y-14),'变成东西让人抬走',font=F(24),fill=INK)
    d.text((1235,1210-330+20),'已画好 5 间，要新做 8 间。',font=F(24,True),fill=INK); d.text((1235,1210-330+58),'外景 3 间，室内 5 间。',font=F(24),fill=INK)
    im.save(os.path.join(HERE,'00_房间连接图.png')); print('00_房间连接图.png',im.size)

if __name__=='__main__':
    th={k:room(k,r) for k,r in R.items()}
    mapimg(th)
