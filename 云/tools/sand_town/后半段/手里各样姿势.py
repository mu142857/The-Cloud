"""碗和湿菜，她每种姿势各拼一格，照 look_hero.gd 的 bowl_at()。在 cloud_steam 下：python3 -B 这个文件 出图文件夹 湿菜图在哪个文件夹"""
import sys,json; from PIL import Image,ImageDraw,ImageFont; S=sys.argv[1]; 夹=sys.argv[2] if len(sys.argv)>2 else S+'/后'
I=lambda p:Image.open(p).convert('RGBA'); 主=I('art/hero/hero.png'); 骑=I('art/hero/ride.png'); B=json.load(open('data/hero_ride.json')); 菜=I(夹+'/湿菜.png'); 手=I(夹+'/湿菜_手.png'); 碗=I('art/newlook/noodle/碗.png').crop((0,0,22,18))
BOWL=[(58,48),(58,48),(58,49),(64,49),(55,46),(57,48),(62,54),(64,60),(65,65),(65,65),(62,48),(67,47)]
字=ImageFont.truetype('/System/Library/Fonts/PingFang.ttc',16) if __import__('os').path.exists('/System/Library/Fonts/PingFang.ttc') else ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',16)
def 格(c,r): return 主.crop((c*80,r*76+4,c*80+80,r*76+76))
def 骑格(i):
    q=B['cells'][i]; o=Image.new('RGBA',(184,150)); o.alpha_composite(骑.crop((q[0],q[1],q[0]+q[2],q[1]+q[3])),(q[4],q[5])); return o
低=I(夹+'/湿菜_放低.png'); 低手=I(夹+'/湿菜_放低_手.png')
def 贴(o,样,x,y,朝=1,行=0,手要=True,放=False):
    if 样!='碗' and 放:
        c=低.crop((0,行*56,56,行*56+56)).copy(); c.alpha_composite(低手); c=c if 朝>0 else c.transpose(0); return o.alpha_composite(c,(max(0,x-(20 if 朝>0 else 35)),y-20))
    if 样=='碗': o.alpha_composite(碗 if 朝>0 else 碗.transpose(0),(x-(9 if 朝>0 else 12),y-17))
    else:
        c=菜.crop((0,行*56,56,行*56+56)).copy()
        if 手要: c.alpha_composite(手)
        if 朝<0: c=c.transpose(0)
        o.alpha_composite(c,(x-(24 if 朝>0 else 31),y-36))
地=I(夹+'/湿菜_地上.png')
张=[]
def 加(名,做):
    for k,样 in enumerate(('碗','菜')): 张.append((名,k,做(样)))
def 站(c,r,底,朝=1,放=False):
    def f(样):
        o=Image.new('RGBA',(184,150)); g=格(c,r); g=g if 朝>0 else g.transpose(0); o.alpha_composite(g,(54,34)); bx=底[0] if 朝>0 else 79-底[0]; 贴(o,样,54+bx,34+底[1],朝,放=放); return o
    return f
加('端着',站(0,10,BOWL[0])); 加('转身前半',站(12,4,(43,46),-1,True)); 加('转身后半',站(13,4,(43,46),1,True))
for i in (6,7,8): 加(f'蹲下 {i}',站(i,10,BOWL[i]))
def 放下(样):
    if 样=='碗': return 站(9,10,BOWL[9])(样)
    o=Image.new('RGBA',(184,150)); o.alpha_composite(格(9,10),(54,34)); o.alpha_composite(地.crop((0,0,56,56)),(54+65-23,34+66-40)); return o
加('松手',放下)
def 坐(k):
    def f(样): o=骑格(B['first']['sit_bowl']+k*21+3*3+1); q=B['sit_bowl_at'][k]; o.alpha_composite(骑格(B['first']['out_bowl']+k*4)); 贴(o,样,q[0],q[1],1 if 样=='碗' else -1,放=True); return o
    return f
加('坐吊篮 左',坐(0)); 加('坐吊篮 中',坐(2)); 加('坐吊篮 右',坐(4))
def 袋(样): i=B['first']['sack_bowl']+10*5*2; o=骑格(i); o.alpha_composite(骑格(i+1)); 贴(o,样,54,88,1 if 样=='碗' else -1,放=True); return o
加('骑粮袋',袋)
def 爬(样):
    sys.path.insert(0,'../云/art/sand_town/主角/_design'); import climb_sim as M, numpy as np; h=M.Climber(lambda x,y:y>=400,100,300); h.rungs=[180+i*9 for i in range(16)]; h.lx=100+M.OFF; 
    for t in range(60): h.climb(1/60,100,250)
    n=h.hands[0]; n.at=n.goal=M.V(h.px-38+18,h.py-70+51); n.t=1.; n.hold=False
    a=Image.fromarray(h.paint(1/60)); o=Image.new('RGBA',(184,150)); d=ImageDraw.Draw(o); x=92+(M.OFF); [d.rectangle((x+e,0,x+e+1,149),fill=(120,78,50,255)) for e in (-6,5)]; [d.rectangle((x-5,y,x+5,y+1),fill=(150,100,62,255)) for y in range(5,150,9)]
    from climb_sim import CO; o.alpha_composite(a.crop((CO[0]-92,CO[1]-100,CO[0]+92,CO[1]+50))); 贴(o,样,54+18,34+43,1 if 样=='碗' else -1,放=True); return o
加('爬梯子',爬)
n=len(张)//2; W=Image.new('RGB',(4*468,-(-n//2)*300),(196,140,116)); d=ImageDraw.Draw(W)
for 名,k,o in 张:
    i=[a for a,b,c in 张[::2]].index(名); x,y=(i%2*2+k)*468,i//2*300; q=o.crop((20,24,176,122)).resize((468,294),0); W.paste(q,(x,y),q); d.text((x+6,y+4),名,(20,10,10),字)
W.save(S+'/k.png'); print(W.size)
