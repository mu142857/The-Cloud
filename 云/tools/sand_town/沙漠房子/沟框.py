"""凉沟四间屋里那圈框（前墙.png）：原来又宽又平，把屋檐的木头盖住了。这里只换颜色，不动轮廓：
上沿和外圈换成外头那面墙真有的木头、墙皮（照进屋以后外头的暗压过），檩子头垂进来几格；里圈留四格墙厚，分出受光和背光。
python3 -B 沟框.py 出图的文件夹      读 云/art/sand_town/凉沟/屋里/<屋>/前墙.png 的原稿（第一次跑时留一份 前墙_宽框.png）和游戏里崖那张 main.png"""
import sys,json; from pathlib import Path; import numpy as np; from PIL import Image
H=Path(__file__).resolve(); 云=H.parents[3]; G=云.parent/'cloud_steam/art/newlook/areas'; 稿=云/'art/sand_town/凉沟/屋里'; 出=Path(sys.argv[1])
块={'sand_lg_kou':(6440,-3445),'sand_lg_yao':(6440,-2405),'sand_lg_an':(5440,-1945)}; 屋={'cong':('sand_lg_kou',(7736,-2517)),'jie':('sand_lg_yao',(7630,-2357)),'lao':('sand_lg_yao',(6826,-1777)),'quan':('sand_lg_an',(6288,-1301))}
亮=lambda c:c@np.array([.3,.59,.11]); 暗=np.array([.27,.2,.155])
def 挪(m,x,y): o=np.zeros_like(m); H_,W_=m.shape; o[max(y,0):H_+min(y,0),max(x,0):W_+min(x,0)]=m[max(-y,0):H_-max(y,0),max(-x,0):W_-max(x,0)]; return o
def 缩(m,n):
    for _ in range(n): m=m&挪(m,1,0)&挪(m,-1,0)&挪(m,0,1)&挪(m,0,-1)
    return m
def 做(id):
    b,at=屋[id]; 旧=稿/id/'前墙_宽框.png'; f=np.array(Image.open(旧 if 旧.exists() else 稿/id/'前墙.png').convert('RGBA')).astype(float); h,w=f.shape[:2]; 框=f[...,3]>127; ox,oy=at[0]-块[b][0],at[1]-块[b][1]
    m=np.array(Image.open(G/b/('cliff.png' if id=='quan' else 'main.png')).convert('RGBA').crop((ox,oy,ox+w,oy+h))).astype(float); 实=m[...,3]>127; Y,X=np.mgrid[:h,:w]; o=f.copy()
    内=~框&(Y>0); 沿=np.nonzero(框.any(1))[0]; 顶,底=沿[0],沿[-1]; 里=np.zeros_like(框); cy=(顶+底)//2; cx=w//2                # 屋里那块：从正中往外漫
    里[cy,cx]=1
    while 1:
        n=(里|挪(里,1,0)|挪(里,-1,0)|挪(里,0,1)|挪(里,0,-1))&~框
        if (n==里).all(): break
        里=n
    远=np.full((h,w),99); q=里.copy()
    for d in range(1,40):
        q=(q|挪(q,1,0)|挪(q,-1,0)|挪(q,0,1)|挪(q,0,-1))&(框|里); 远[(远==99)&q&框]=d
    r=np.random.default_rng(7+len(id)*3); 抖=np.repeat(r.integers(0,2,h//3+1),3)[:h][:,None]
    窗=框&(亮(f[...,:3])>120); 窗=窗|挪(窗,1,0)|挪(窗,-1,0)|挪(窗,0,1)|挪(窗,0,-1)|挪(窗,2,0)|挪(窗,-2,0)
    地=np.nonzero(里.any(1))[0][-1]+1; 厚=4+抖*(X<w//2)+(1-抖)*(X>=w//2)
    外=框&(远>厚)&~窗&(Y<地); 照=np.clip((.34 if id=='quan' else .30)-.045*(远-厚),.2 if id=='quan' else .04,.34)[...,None]; 乘=暗+(1-暗)*照                          # 离屋里越远越暗，到外沿和外头接上
    皮=m[...,:3]*np.minimum(1,95/np.maximum(亮(m[...,:3]),1))[...,None]      # 墙边那道受光的亮边压下来，不然断成一格一格
    o[...,:3]=np.where((外&实)[...,None],皮*乘,o[...,:3]); 天=外&~实; o[...,:3]=np.where(天[...,None],f[...,:3]*np.where(天&~挪(框,0,1),.98,.74)[...,None],o[...,:3])      # 顶在木板上头的那几格：压在板子上的一层泥，顶边亮一档
    if id!='quan':                                               # 屋檐：木板和一根根檩子头，框让到它后头
        c=m[...,:3]; 木=实&((c[...,1]>c[...,0]*.78)&(c[...,1]<=c[...,0])&(c[...,2]<c[...,1]*.7)|(np.abs(c-np.array([21,14,3])).sum(-1)<12))&(Y<顶+13); 核=木.copy()
        for _ in range(2): 核=核|挪(核,1,0)|挪(核,-1,0)|挪(核,0,1)|挪(核,0,-1)
        核=缩(核,2)|木; 檐=核&实&(Y<顶+17)&(框|里)
        k=np.clip(.10+.022*(Y-顶),.1,.42)[...,None]; o[...,:3]=np.where(檐[...,None],c*(暗+(1-暗)*k),o[...,:3]); o[...,3]=np.where(檐,255,o[...,3])
        影=框&~檐&挪(檐,0,1)|框&~檐&挪(檐,0,2); o[影,:3]*=.72
    else: 檐=np.zeros_like(框)
    埂=框&(Y>地+1)&实; 夯=.40-.07*np.clip(Y-地-2,0,4); 夯=np.where(埂,夯,0)[...,None]                    # 门槛底下就是外头那块地，不另压一条平的厚边
    o[...,:3]=np.where(埂[...,None],皮*(暗+(1-暗)*夯),o[...,:3]); o[...,:3]=np.where((框&(Y==地+1))[...,None],f[...,:3]*.8,o[...,:3])
    厚m=框&(远<=厚)&~窗&(Y<地)&~檐                                    # 墙厚：贴着屋里那一格亮，往外两档暗；左边背光，右边受光
    e=np.where(远==1,1.45,np.where(远==2,1.12,.92))*np.where(X>w//2,1.12,.94)*np.where((Y//5+X//7)%5==0,.9,1.); o[...,:3]=np.where(厚m[...,None],o[...,:3]*e[...,None],o[...,:3])
    左=(Y>顶+8)&(Y<地)&~框&实&(亮(m[...,:3])>105)&(挪(框,-1,0)|挪(框,-2,0)); o[左,:3]=(皮*(暗+(1-暗)*.06))[左]; o[左,3]=255      # 左墙根漏在框外头的一截白边
    o[...,:3]=o[...,:3].round().clip(0,255); return f,o
if __name__=='__main__':
    for id in 屋:
        f,o=做(id); d=出/id; d.mkdir(parents=True,exist_ok=True); Image.fromarray(o.astype(np.uint8)).save(d/'前墙.png'); print(id,'轮廓外多出',int(((o[...,3]>127)&~(f[...,3]>127)).sum()),'格：垂下来的檩子头、左墙根的边')
