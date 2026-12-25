"""把每扇门单拎出来：关着、开到一半、全开，4 倍。python3 -B -W ignore 门谱.py 出夹 [--新]
关着 = 前墙 + 第 0 格；一半、全开后头垫的是屋里那张图和门洞里的暗，跟游戏里一样（墙还没动的那 0.2 秒）。--新 用 待审/新门 里重画的"""
import sys,json; from pathlib import Path
import numpy as np; from PIL import Image
H=Path(__file__).resolve().parent; R=H.parents[3]; N=R/'cloud_steam/art/newlook/areas'; 出=Path(sys.argv[1]); 出.mkdir(parents=True,exist_ok=True); 新夹=H.parents[2]/'art/sand_town/沙漠房子/待审/新门'
B=json.loads((R/'cloud_steam/data/doors.json').read_text())['houses']; P=Image.open(R/'cloud_steam/art/newlook/doors.png').convert('RGBA')
名={'yan':'瓦匠家','mian':'面铺','bank':'银行','gu':'敲鼓的家','che':'车马店','zhan':'赶集客栈','gang':'缸婆家','piao':'漂姐家','shu':'赶鸟人家','pu':'通铺','tang':'糖铺','bu':'布庄','liang2':'粮行','xin':'写信的','tao':'淘渠人家','bie':'老瘪的棚','tuo':'驼叔家','cha':'茶馆','cai':'菜铺','yao':'药铺','pi':'拉坯铺','liang':'粮水铺','peng':'坯棚','guan':'罐子铺','xie':'歇脚屋','cong':'葱家','jie':'两姐妹家','lao':'姥姥家','quan':'泉眼洞'}
def 图(k,n): b,h=k.split('/'); f=N/b/'houses'/h/(n+'.png'); return Image.open(f).convert('RGBA') if f.exists() else None
def 一扇(k,i,新=False):
    d=B[k]['doors'][i]; x0,y0,x1,y1=[int(v) for v in d['hole']]; w=名.get(k.split('/')[1],k); w='大缸茶铺' if k=='sand_qu_s2/gang' else '凉了的窑'+('西头','东头')[i] if k=='sand_yaopo/yao' else '通铺'+('西门','东门')[i] if k=='sand_yaopo/pu' else w
    夹=新夹/w; 用新=新 and (夹/'洞影.png').exists(); 门夹_=夹 if (夹/'门_0.png').exists() else 新夹.parents[2]/'门'/w; 凉=k.startswith('sand_lg'); 墙=图(k,'前墙'); 屋,身=图(k,'室内'),图(k,'屋身'); r=[]
    K=[0,2,4] if d.get('kind')=='木' else [0,1,3] if d.get('kind') else [0]
    for f in K:
        W=Image.new('RGBA',墙.size,(0,0,0,0))
        if 凉: 墙_=屋; W.alpha_composite(屋)
        for q in ([身] if 身 else [])+([屋] if not 凉 else []): W.alpha_composite(q.crop((0,0,*W.size)))
        if not 凉: W.alpha_composite(墙)
        if 用新: W.alpha_composite(Image.open(夹/'洞影.png').convert('RGBA')); W.alpha_composite(Image.open(门夹_/f'门_{f}.png').convert('RGBA'))
        else:
            if 'shade' in d: c=d['shade']; W.alpha_composite(P.crop((c[0],c[1],c[0]+c[2],c[1]+c[3])),tuple(d['shade_at']))
            if d.get('kind'): c=d['cell']; W.alpha_composite(P.crop((c[0]+c[2]*f,c[1],c[0]+c[2]*(f+1),c[1]+c[3])),tuple(d['at']))
        r.append(W.crop((x0-9,y0-9,x1+9,y1+4)))
    return w,d.get('kind') or '敞',r
if __name__=='__main__':
    from PIL import ImageDraw,ImageFont
    F=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',22); 块=[]
    for k in B:
        for i in range(len(B[k]['doors'])):
            w,t,r=一扇(k,i,'--新' in sys.argv); hh=max(q.height for q in r); I=Image.new('RGB',(sum(q.width+2 for q in r)*4,hh*4+30),(20,16,16)); x=0
            for q in r: b=Image.new('RGB',q.size,(120,90,80)); b.paste(q,(0,0),q); I.paste(b.resize((q.width*4,q.height*4),0),(x,30)); x+=(q.width+2)*4
            ImageDraw.Draw(I).text((4,2),f'{w} {t}',font=F,fill=(240,220,200)); 块.append((w,I)); I.save(出/f'{w}.png')
    页,x,y,高=[],0,0,0; W=Image.new('RGB',(1600,1500),(60,30,60)); n=0
    for w,I in 块:
        if x+I.width>1600: x=0; y+=高+8; 高=0
        if y+I.height>1500: W.save(出/f'排_{n}.png'); n+=1; W=Image.new('RGB',(1600,1500),(60,30,60)); x=y=高=0
        W.paste(I,(x,y)); x+=I.width+12; 高=max(高,I.height)
    W.save(出/f'排_{n}.png'); print(len(块),n+1)
