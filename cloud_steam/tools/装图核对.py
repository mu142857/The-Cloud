#!/usr/bin/env python3
"""装完图跑一遍：抽二十来屏，刚装的和原稿并排，放到 云/docs/砂岩星球/打磨/装图核对/。
  python3 -B tools/装图核对.py [屏名里的字 …]      不写 = 全部，八秒左右
刚装的 = town_map.py / lianggou_look.py 照游戏镜头拼；原稿 = 只用 云/ 的图和原画师自己写的坐标拼，不看游戏数据。
再上下左右各错 4 格量哪一格最像：不是 (0, 0) 就是装偏了，像得很低（0.1 以下）就是被别的盖住了、镜头高度不对，或者装错层。
每趟换几屏新的写进 SC，名字用「傍晚」开头的照傍晚拼。"""
import json,subprocess,sys,math
import tempfile
from pathlib import Path
from multiprocessing.pool import ThreadPool
import numpy as np
from PIL import Image,ImageDraw,ImageFont
C=Path(__file__).resolve().parent.parent; T=C.parent/"云/art/sand_town"; S=tempfile.mkdtemp()+"/"
OUT=C.parent/"云/docs/砂岩星球/打磨/装图核对"; OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(C/"tools")); import moved
rd=lambda p:Image.open(moved.held(p)).convert("RGBA")
BLK={'逆光/陶瓦镇/sand_zhenxi':(-1960,0),'逆光/槐树下':(0,0),'逆光/陶瓦镇/sand_yaopo':(1440,-270),'逆光/陶瓦镇/sand_tukeng':(3100,220),'逆光/陶瓦镇/sand_tu_zhong':(0,540),'逆光/陶瓦镇/sand_tu_dong':(1440,680)}
for n in [f"sand_qu_{r}{i}" for r in "sx" for i in(1,2,3,4)]:
    q=json.load(open(T/f"逆光/暗渠/{n}/位置.json"))["块"]; BLK[f"逆光/暗渠/{n}"]=(640+q[0],-1960+q[1])      # 暗渠原点从 凉沟/水道/水道_层.json 的说明反推
FRONT=json.load(open(T/"前景/重画/新件/会动/会动.json"))
FRONT["石锚"]|={"at":[9192,910],"size":[330,118]}      # 换矮的了（傍晚走一遍），会动.json 里还是旧数
ONE={"渠护墙":(T/"暗渠整段/待审/坡和墙/护墙.png",lambda:(lambda q:{"at":q["镇"],"size":q["大小"]})(json.load(open(T/"暗渠整段/待审/坡和墙/位置.json"))["护墙"])),"洞口水":(T/"坑壁洞_水帘/洞口水.png",lambda:next(q for q in json.load(open(T/"坑壁洞_水帘/件.json")) if q["名"]=="洞口水")),"岸脚":(T/"沙漠房子/待审/集市/坡背土/sand_ji_x2_main.png",lambda:{"at":[6670,420],"size":Image.open(T/"沙漠房子/待审/集市/坡背土/sand_ji_x2_main.png").size}),"织毯架":(T/"桥洞/织毯架/织毯架.png",lambda:json.load(open(T/"桥洞/织毯架/织毯架.json"))),"菜窖_亮着的墙洞":(T/"沙漠房子/待审/没人叫你去/菜窖_亮着的墙洞.png",lambda:json.load(open(T/"沙漠房子/待审/没人叫你去/件_集市.json"))["菜窖_亮着的墙洞"])}      # 单独一件：图、写着镇坐标 at 和一格多大的 json
ROOM={"cha":("茶馆",8867,526,"茶馆的一串碗"),"gu":("敲鼓的家",7836,117,"敲鼓的小鼓"),"bu":("布庄",6993,145,"布庄挂着的长布"),"zhan":("客栈",8522,86,"客栈的钥匙牌"),"mian":("面铺",206,238,"面铺挂着的面"),"药铺_yao":("药铺",7851,510,"药铺的一串牙")}      # 名、屋的左上角（镇坐标）、吊着的那件
def layers(kind,cam):
    """返回 [(名, 图, 屏幕x, 屏幕y)]，从后往前"""
    L=[]
    if kind=="沟":
        for f in("沟口","半腰"):
            for q in json.load(open(T/f"凉沟/{f}/层.json"))["从后往前"]:
                if "图" not in q or not any(k in q["图"] for k in("崖身","6_后排","7_前排","7b","8_脚下","10_","12_")): continue
                p=T/"前景/重画/凉沟"/q["图"]; p=p if p.exists() else T/"凉沟"/q["图"]
                s=q["横速"]; x=q["左上"][0]-(cam[0] if s==1 else math.floor((cam[0]-1000)*s+.5)); L.append((q["图"],rd(p),x,q["左上"][1]-cam[1]))
        return L
    if kind=="水道":
        for q in json.load(open(T/"凉沟/水道/水道_层.json"))["从后往前"]:
            if q["名"] in("5_崖身","7b_叶","8_脚下"): L.append((q["名"],rd(T/"凉沟/水道"/q["图"]),q["左上"][0]-cam[0],q["左上"][1]-cam[1]))
        return L
    if kind=="走一遍":
        B=json.load(open(T/"凉沟/走一遍/位置.json"))
        return [(n,(lambda a,c:a.crop((0,0,a.width,a.height//c)))(rd(T/f"凉沟/走一遍/{n}.png"),B[n]["格"]),B[n]["沟"][0]-cam[0],B[n]["沟"][1]-cam[1]) for n in("低崖","豆架","葡萄","卡住的盆","接水")]
    if kind=="沟底":
        for q in json.load(open(T/"凉沟/沟底/层.json"))["从后往前"]:
            n=q.get("名","")or q.get("图","")
            if n in("5_崖身","6_后排","7b_叶","8_脚下"): L.append((n,rd(T/f"凉沟/沟底/{n}.png"),q["左上"][0]-cam[0],q["左上"][1]-cam[1]))
        return L
    if kind.startswith("屋_"):                      # 前墙掀掉以后：原稿的室内和吊着的那件（沙漠房子/待审/屋里）
        q=ROOM[kind[2:]]; W=T/"沙漠房子/待审/屋里"; J=json.load(open(W/"件.json"))["件"][q[3]]; dx,dy=(1960,460) if J["at"][0]>5000 else (0,0)
        return [(want,rd(W/f"{kind[2:]}/室内.png"),q[1]-cam[0],q[2]-cam[1]) for want in ["室内"]]+[(q[3],rd(W/f"东西/{q[3]}.png"),J["at"][0]-dx-cam[0],J["at"][1]-dy-cam[1])]
    if kind in ONE:
        p,q=ONE[kind]; q=q(); return [(kind,rd(p).crop((0,0,*q["size"])),q["at"][0]-cam[0],q["at"][1]-cam[1])]
    order=("cliff","水_0","近岸","main")
    for o in order:
        for b,(x,y) in BLK.items():
            p=T/b/(o+".png")
            if not p.exists() or not(x-10<cam[0]+480 and x+2300>cam[0]): continue
            dx=dy=0
            if o=="水_0": w=json.load(open(T/b/"位置.json"))["动画"]["水"]; dx,dy=w["x"],w["y"]
            L.append((b.split("/")[-1]+"/"+o,rd(p),x+dx-cam[0],y+dy-cam[1]))
    if kind=="下层":
        B=json.load(open(T/"暗渠整段/待审/下层/位置.json"))
        return L+[(n,rd(T/f"暗渠整段/待审/下层/{n}.png").crop((0,0,*B[n]["大小"])),B[n]["镇"][0]-cam[0],B[n]["镇"][1]-cam[1]) for n in("歇脚","漏","窖拱","窖光","漏水","落水","窖碎光")]
    if kind=="三处":
        B=json.load(open(T/"暗渠整段/待审/三处/位置.json"))
        for n in("菜圃","圆印","陶槽","流水","溢水","入渠"):
            q=B[n]; im=rd(T/f"暗渠整段/待审/三处/{n}.png").crop((0,0,*q["大小"])); at={"cliff":1,"main":len(L)}[q["over"][0]]
            i=max(k for k,z in enumerate(L) if z[0].endswith("/cliff"))+1 if q["over"][0]=="cliff" else len(L)
            while q["over"][0]=="cliff" and i<len(L) and L[i][0] in B: i+=1
            L.insert(i,(n,im,q["镇"][0]-cam[0],q["镇"][1]-cam[1]))
    elif kind!="镇":
        q=FRONT[kind]; d=cam[0]-q["ref"]; sx=q["at"][0]-q["ref"]-int(d*q["speed"]//1); im=Image.new("RGBA",tuple(q["size"]))
        p=T/f"前景/重画/新件/会动/{kind}.png"; p=p if p.exists() else T/f"前景/重画/新件/{kind}.png"; a=rd(p)
        if "hang" in q:
            for b in q["hang"]["bits"]: x,y,w,h=b["cell"]; im.alpha_composite(a.crop((x,y,x+w,y+h)),tuple(b["at"]))
        else: im=a
        L.append((kind,im,sx,q["at"][1]-cam[1]))
    return L
def raw(L):
    im=Image.new("RGBA",(480,270),(214,170,130,255)); who=np.full((270,480),-1)
    for i,(n,t,x,y) in enumerate(L):
        big=Image.new("RGBA",(480,270)); l,u=max(0,-x),max(0,-y); r,b=min(t.width,480-x),min(t.height,270-y)
        if l>=r or u>=b: continue
        big.paste(t.crop((l,u,r,b)),(x+l,y+u)); im.alpha_composite(big); who[np.array(big)[...,3]>200]=i
    return im,who
lum=lambda im:np.array(im.convert("RGB")).astype(float)@[.3,.59,.11]
def edge(g): return np.stack([np.diff(g,axis=1,append=g[:,-1:]),np.diff(g,axis=0,append=g[-1:])],-1)
def best(game,rawim,mask):
    a,b=edge(lum(game)),edge(lum(rawim)); a=np.clip(a,-25,25); b=np.clip(b,-25,25); m=mask.copy(); m[:6]=m[-6:]=0; m[:,:6]=m[:,-6:]=0; R={}
    for dy in range(-4,5):
        for dx in range(-4,5):
            A=np.roll(a,(-dy,-dx),(0,1))[m]; B=b[m]; R[dx,dy]=float((A*B).sum()/math.sqrt((A*A).sum()*(B*B).sum()+1e-9))
    k=max(R,key=R.get); return k,R[k],R[0,0],int(m.sum())
SC=[("地窖后墙","镇",(1600,380),"sand_yaopo/cliff"),("土洞口","镇",(2830,400),"sand_yaopo/cliff"),("土坑后墙","镇",(3200,400),"sand_tukeng/cliff"),("槐树底下","镇",(400,330),"槐树下/cliff"),
 ("暗渠一_后墙","镇",(760,-1330),"sand_qu_x1/cliff"),("暗渠一_倒影","镇",(1640,-1200),"sand_qu_x1/水_0"),("暗渠三_后墙和倒影","镇",(3700,-1300),"sand_qu_x3/水_0"),
 ("吊板","吊板_动",(7830,400),"吊板_动"),("棚杆","棚杆",(10440,170),"棚杆"),("线轴","线轴",(3330,-1700),"线轴"),("石锚","石锚",(8640,750),"石锚"),
 ("陶槽","三处",(4080,-1340),"陶槽"),("流水","三处",(4080,-1340),"流水"),("圆印","三处",(3300,-1340),"圆印"),("菜圃","三处",(2230,-1340),"菜圃"),
 ("暗渠头顶的土","镇",(2300,-1700),"sand_qu_s2/main"),("暗渠两层中间的土","镇",(2960,-1560),"sand_qu_s3/main"),
 ("傍晚_土坑后墙","镇",(3200,400),"sand_tukeng/cliff"),("傍晚_陶槽","三处",(4080,-1340),"陶槽"),("傍晚_吊板","吊板_动",(7830,400),"吊板_动"),("傍晚_石锚","石锚",(8640,750),"石锚"),
 ("织毯架","织毯架",(7200,433),"织毯架"),("傍晚_织毯架","织毯架",(7200,433),"织毯架"),("菜窖的墙洞","菜窖_亮着的墙洞",(10270,370),"菜窖_亮着的墙洞"),("傍晚_菜窖的墙洞","菜窖_亮着的墙洞",(10270,370),"菜窖_亮着的墙洞"),
 ("歇脚","下层",(1960,-1240),"歇脚"),("矮拱漏水","下层",(4160,-1270),"漏"),("塌拱","下层",(8020,960),"窖拱"),("傍晚_歇脚","下层",(1960,-1240),"歇脚"),("傍晚_矮拱漏水","下层",(4160,-1270),"漏"),("傍晚_塌拱","下层",(8020,960),"窖拱"),
 ("沉石","沉石",(962,-1320),"沉石"),("傍晚_沉石","沉石",(962,-1320),"沉石"),("洞口水","洞口水",(3330,430),"洞口水"),("傍晚_洞口水","洞口水",(3330,430),"洞口水"),("镇子地底的石头","镇",(900,520),"sand_tu_zhong/main"),("镇东地底的石头","镇",(2100,560),"sand_tu_dong/main"),("集市岸脚","岸脚",(6700,760),"岸脚"),
 ("崖上护墙","镇",(1460,130),"sand_yaopo/cliff"),("土里的大石","镇",(2420,300),"sand_yaopo/main"),
 ("葡萄","走一遍",(1600,600),"葡萄"),("卡住的盆","走一遍",(400,2030),"卡住的盆"),("接水","走一遍",(1780,2310),"接水"),
 ("暗渠护墙","渠护墙",(4380,-1260),"渠护墙"),("傍晚_暗渠护墙","渠护墙",(4380,-1260),"渠护墙"),
 ("低崖","走一遍",(1360,1910),"低崖"),("豆架","走一遍",(1540,1960),"豆架"),
 ("葡萄桥粗绳","沟",(1600,600),"沟口/12_粗绳.png"),("下水道的顶","水道",(300,2010),"5_崖身"),("沟底崖身","沟底",(1200,2050),"5_崖身")]
SC+=[(d+"屋里_"+q[0],"屋_"+k,(q[1]-100,q[2]-50),"室内") for k,q in ROOM.items() for d in ("","傍晚_")]
SC=[(n,k,c if c else (round((FRONT[k]["at"][0]+FRONT[k]["size"][0]/2-FRONT[k]["ref"]-240)/FRONT[k]["speed"])+FRONT[k]["ref"],FRONT[k]["at"][1]+FRONT[k]["size"][1]-250),w) for n,k,c,w in SC if c or k in FRONT]
def game(j):
    n,kind,cam,_=j; p=f"{S}_g_{n}.png"
    cmd=["nice","python3","-B","tools/lianggou_look.py",p,str(cam[0]),str(cam[1])] if kind in("沟","水道","沟底","走一遍") else ["nice","python3","-B","tools/town_map.py","屏",str(cam[0]),str(cam[1]),p,"--newlook","--时段","evening" if n.startswith("傍晚") else "noon"]+["--进屋"]*kind.startswith("屋_")
    r=subprocess.run(cmd,cwd=C,capture_output=True,text=True); return r.returncode,r.stderr[-300:]
if __name__=="__main__":
    pick=[j for j in SC if len(sys.argv)<2 or any(a in j[0] for a in sys.argv[1:])]
    with ThreadPool(4) as P: R=P.map(game,pick)
    F=ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc",20)
    for j,(rc,err) in zip(pick,R):
        n,kind,cam,want=j
        if rc: print(n,"没拼出来",err.strip().split("\n")[-1]); continue
        g=Image.open(f"{S}_g_{n}.png").convert("RGB"); L=layers(kind,cam); im,who=raw(L)
        ids=[i for i,q in enumerate(L) if q[0]==want]; m=np.isin(who,ids)
        if m.sum()<50: print(n,"原稿里看不见",want,m.sum(),[q[0] for q in L]); continue
        k,v,z,c=best(g,im,m); say=f"最像的一格 {k}，像 {v:.2f}；不错位 {z:.2f}；{c} 格"
        o=Image.new("RGB",(1928,576),(30,20,16)); o.paste(g.resize((960,540),0),(0,36)); o.paste(im.convert("RGB").resize((960,540),0),(968,36)); d=ImageDraw.Draw(o)
        d.text((8,6),f"{n}：刚装的（镜头 {cam[0]},{cam[1]}）",font=F,fill=(255,230,190)); d.text((976,6),"原稿    "+say,font=F,fill=(255,230,190)); o.save(OUT/f"{n}.png"); print(n,want,say)
