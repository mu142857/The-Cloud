"""屋里走一遍，第 1 轮：茶馆、敲鼓的家、布庄。只重出这三间的「室内」和三件碰了会动的东西，外墙一张不碰。
python 屋里走一遍.py      出到 art/sand_town/沙漠房子/待审/屋里/：<屋>/室内.png、东西/<名>.png、件.json
墙画在 集市_尾.茶馆里、集市_街.鼓家里 / 布庄里。屋顶、桥挡住的缺口照 成品/<屋>/室内.png 留。
过了审：室内 拷进 成品/<屋>/，重跑 踩上去会动/拆屋里.py（梯子要从新图里再抠一遍），再装图。"""
import sys,json; sys.dont_write_bytecode=True
import 集市_尾 as 尾, 集市_街 as 街_; from 集市_尾 import *; from 屋光 import 小图
from pathlib import Path; from PIL import Image as _I; sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'门')); import 窗光
家=Path(__file__).resolve().parents[3]/'art/sand_town/沙漠房子'; 出_=家/'待审/屋里'
屋={'cha':(尾.茶馆里,(10812,964)),'gu':(街_.鼓家里,(9786,560)),'bu':(街_.布庄里,(8770,548))}; 件_={}
def 东西(名,屋_,块,x,y,w,H,seed,动,说):
    """(x,y) 左上角，集市.json 的坐标"""
    def f(画): a=小图(w,H,seed,画); (出_/'东西').mkdir(parents=True,exist_ok=True); _I.fromarray(a).save(出_/f'东西/{名}.png'); 件_[名]=dict(屋=屋_,块=块,at=[x,y],大小=[w,H],动=动,说=说); return 画
    return f
def 画屋():
    for i,(f,角) in 屋.items():
        J=json.loads((家/f'成品/{i}/说明.json').read_text()); 旧=np.array(_I.open(家/f'成品/{i}/室内.png').convert('RGBA')); a=f(); x,y=J['at'][0]-角[0],J['at'][1]-角[1]; h,w=旧.shape[:2]; a=a[y:y+h,x:x+w].copy(); a[旧[...,3]==0]=0; 缺=(旧[...,3]>0)&(a[...,3]==0); a[缺]=旧[缺]
        if i=='cha': m=(a[...,:3]==(252,242,208)).all(-1)&(a[...,3]>127); a=窗光.paint(a,m,窗光.FAR['街'])       # 东墙那扇窗 sand-touch 画过木框，重出以后得照它的再画一遍，不然退回一块白
        (出_/i).mkdir(parents=True,exist_ok=True); _I.fromarray(a).save(出_/i/'室内.png'); print(i,a.shape,'补',int(缺.sum()),'改了',int(np.any(a!=旧,axis=2).sum()))
def 画东西():
    @东西('茶馆的一串碗','cha','sand_ji_x4',10984,1070,36,24,701,'街_吊','楼板底下的木条上倒扣着五只茶碗，她从底下过，碗碰碗')
    def _(h):
        X,Y=h.X,h.Y; q=h.box(0,0,35,2); h.put(q,'木',.34+(h.ns(9,1.4)-.5)*.10,True,True); h.dv(q&(Y<1),.09)
        for x,L,k,v,w in((4,8,'粉',.44,7),(11,11,'米',.46,7),(18,7,'陶',.42,8),(25,12,'粉',.40,7),(32,9,'米',.42,6)):
            h.杆([(x,3),(x,L)],'席',.44,1); t=(Y-L)/6; q=(t>=0)&(t<=1)&(np.abs(X-x)<=w/2*np.interp(t,[0,.15,.6,1],[.35,.62,.9,1.])); h.put(q,k,v-.10*(X-x)/w,True,True); h.dv(q&(t<.2),.10); h.dv(q&(t>.84),-.12)
    @东西('敲鼓的小鼓','gu','sand_ji_s3',9874,672,13,27,702,'街_吊','挂在楼板底下的小手鼓，两颗珠子拴在边上，一碰就转，珠子打在皮上')
    def _(h):
        X,Y=h.X,h.Y; h.杆([(6,0),(6,8)],'席',.46,1); d=np.hypot(X-6,Y-14); q=d<=6; h.put(q,'红',.40-.06*(X-6)/6,True,True); h.dv(q&(Y<10),.10); q=d<=4.4; h.put(q,'米',.56-.05*(X-6)/5,True,True); h.dv(q&(d<2.2),-.07); h.dv(q&(Y>16),-.05)
        [(h.杆([(x0,15),(x1,19)],'席',.42,1),h.put(h.box(x1-.5,20,x1+.5,21),'陶',.50,True,True)) for x0,x1 in((0,1),(12,11))]; h.put(h.box(5,20,7,26),'木',.36,True,True); h.dv(h.box(5,20,5,26),.08)
    @东西('布庄挂着的长布','bu','sand_ji_s2',8994,641,28,52,703,'街_吊布','两幅刚染的长布搭在杆上，下摆离地板四五格，走过去就荡')
    def _(h):
        X,Y=h.X,h.Y; q=h.box(0,0,27,1); h.put(q,'木',.36,True,True); h.dv(q&(Y<1),.09)
        for c,w,L,k,v,s in((7,12,47,'布粉',.35,1),(20,11,41,'布麻',.40,3)):
            t=(Y-1)/L; e=w/2*(1+.10*t)+.7*np.sin(Y*.16+s); q=(t>=0)&(Y<=L+1.3*np.sin((X-c)*.9+s))&(np.abs(X-c)<=e); u=(X-c)/e; h.put(q,k,v+.075*np.sin((X-c+.5*np.sin(Y*.08+s)*2)*1.25+s)-.06*u-.05*(t>.8)+.03*(t<.12),False,True); h.dv(q&(Y<=2),.09)
            z=q&(np.abs(Y-L*.74-1.2*np.sin((X-c)*.5))<2.6); h.K[z]=ID['布麻' if k=='布粉' else '布粉']; h.dv(z,.05 if k=='布粉' else -.06); h.dv(q&~shift(q,1,0,False),.05)
if __name__=='__main__':
    出_.mkdir(parents=True,exist_ok=True); 画屋(); 画东西(); (出_/'件.json').write_text(json.dumps(dict(_说明='坐标 = 集市.json 那一套，at 是左上角。动 = data/touch.json 里的哪一种',件=件_),ensure_ascii=False,indent=1)); print(list(件_))
