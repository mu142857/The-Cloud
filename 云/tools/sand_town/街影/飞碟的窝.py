"""飞碟夜里趴的窝：二在鱼干底下压扁了，三是好的，四歪着快散了。在 cloud_steam 下跑 python3 -B ../云/tools/sand_town/街影/飞碟的窝.py
出 云/art/sand_town/街影/飞碟的窝/：窝_二、三、四 的 _后、_前（84×34，前沿压在机身前面，后沿在机身后面，最底一行贴着顶子，横里正中是窝心）、
机身_晒.png（124×86 一格，12 格，加亮的：太阳从顶上往下爬，只在机身自己身上，对着机身.png 平着那一行）、草屑.png（12 格，起飞时抖下来的）、件.json。"""
import json, math, numpy as np; from PIL import Image
D='../云/art/sand_town/街影/飞碟的窝/'; W,H=84,34
枝=[(66,34,27),(92,48,33),(124,68,42),(160,96,56),(206,140,86)]
def 窝(名,种,布,东西,宽=0,歪=0,厚=0,豁=None):
    r=np.random.default_rng(种); 后=np.zeros((H,W,4),np.uint8); 前=后.copy()
    沿=lambda x,前面: (H-15-厚 if 前面 else H-21-厚)+歪*(x-W/2)/38+3.2*(abs(x-W/2)/(W/2))**2*(-1 if 前面 else .6)+1.1*math.sin(x*.33+种)+(0 if not 豁 else 豁[1]*max(0,1-abs(x-豁[0])/7))      # 豁 = 哪儿塌了一块、塌多深。碗口：前沿两头翘
    底=lambda x: H-1-max(0,abs(x-W/2)-23-宽)**1.35*.36-.9*math.sin(x*.8+种)*(abs(x-W/2)>22)
    def 点(a,x,y,c):
        x=round(x);y=round(y)
        if 0<=x<W and 0<=y<H: a[y,x]=(*c,255)
    for a,前面 in ((后,False),(前,True)):
        半=(39 if 前面 else 35)+宽
        for x in range(round(W/2-半),round(W/2+半)):
            for y in range(math.ceil(沿(x,前面)),math.floor(底(x))+1):
                v=(y-沿(x,前面))/max(1,底(x)-沿(x,前面)); 点(a,x,y,枝[0] if v>.55 or not 前面 else 枝[1])
        for k in range(105 if 前面 else 36):                                    # 一根根枝子：多半短，几根长的横过去戳到外头；上头的亮
            g=r.random(); n=int(r.integers(4,9) if g<.55 else r.integers(10,17) if g<.86 else r.integers(20,34)); 长=n>=20
            x0=W/2+r.uniform(-半+(-3 if 长 else 2),半-(n-5 if 长 else 6)); u=r.uniform(0,1); s=r.uniform(-.3,.3)*(.6 if 长 else 1)+歪/38; b=r.uniform(-.02,.02)*(.3 if 长 else 1)
            c=枝[min(4,max(0,int((1-u)*3.4+r.uniform(-.4,.9))))] if 前面 else 枝[int(r.integers(0,2))]
            for i in range(n):
                x=x0+i; m=min(max(x,W/2-半+1),W/2+半-1); t=沿(m,前面); d=底(m); y=t+u*(d-t)+s*(i-n/2)+b*(i-n/2)**2
                if t-(2 if 长 else 1)<=y<=d: 点(a,x,y,c)
        for k in range(11 if 前面 else 9):                                      # 支棱出来的
            x=W/2+r.uniform(-半+1,半-1); n=int(r.integers(2,5) if r.random()<.6 else r.integers(6,12)); s=min(.9,max(-.9,(x-W/2)/半*1.1+r.uniform(-.4,.4))); y=沿(x,前面)+1
            if y>=底(x): continue                                               # 那儿已经没有窝了，别悬着
            for i in range(n): 点(a,x+s*i,y-i*.75,枝[3 if i>n-3 and 前面 else 2 if 前面 else 1])
    x0,n,c=布                                                                   # 一条布头，搭在前沿上垂下来
    for i in range(n):
        for j in range(int(9+2.2*math.sin(i*.9+种)-abs(i-n/2)*.5)):
            f=(1.0,.78,.9,.66)[(i+j//4)%4]; 点(前,x0+i,沿(x0+i,True)-1+j,tuple(int(v*f*(1.12 if j<1 else 1)) for v in c))
    if 东西=='鱼':                                                               # 掉下来的一条鱼干，横搭在沿上，尾巴戳在外头
        形=("......................XX.","......XXXXXXXX......XbbX.","...XXbbbbbbbbbXX...XbbX..",".XXobbdbbdbbdbbbXXXbbX...","XXbbblbblbblbblbbbbblX...",".XXllllllllllllXXXXllX...","...XXXXXXXXXXXX....XllX..","....................XXXX.")
        色={'X':(58,30,26),'b':(166,92,58),'d':(118,60,42),'l':(224,152,100),'o':(250,206,140)}
        for v,行 in enumerate(形):
            for u,k in enumerate(行):
                if k!='.': 点(前,2+u,沿(16,True)-3+v-(u-8)*.12,色[k])
    if 东西=='散':                                                               # 低的那头散下来的，躺在顶子上
        for x0,y0,n,s,c in ((61,2,19,-.05,2),(66,4,15,.16,3),(58,1,12,0,1),(70,1,13,-.12,2),(63,6,13,.38,3),(4,1,9,-.1,1),(73,3,8,.3,4)):
            for i in range(n): 点(前,x0+i,min(H-1,H-1-y0+s*i),枝[c])
    if 东西=='罐':
        for i in range(-4,5):
            for j in range(-4,5):
                if i*i+j*j<20: 点(前,64+i,H-19+j,(156,84,54) if i<1 else (112,56,40))
        for i in range(-3,4): 点(前,64+i,H-24,(196,122,80))
    if 东西=='勺':
        for i in range(13): 点(前,14+i*.7,H-13-i,(176,112,66))
        for i in range(-2,3):
            for j in range(-2,3):
                if i*i+j*j<7: 点(前,24+i,H-27+j,(196,130,78))
    if 东西=='轮':
        for q in range(60):
            t=q/60*2*math.pi; 点(前,66+6.5*math.cos(t),H-15+6.5*math.sin(t),(150,88,52) if t>math.pi else (104,56,38))
        for q in range(-6,7): 点(前,66+q,H-15,(120,66,42)); 点(前,66,H-15+q,(120,66,42))
    Image.fromarray(后).save(D+f'窝_{名}_后.png'); Image.fromarray(前).save(D+f'窝_{名}_前.png')
窝('二',8,(55,12,(196,132,104)),'鱼',3,.8,-6); 窝('三',14,(24,9,(172,104,58)),'罐',1,-1.6,0); 窝('四',21,(20,13,(136,62,56)),'散',-9,6.5,0,(50,6))
b=np.array(Image.open('art/newlook/drone/机身.png').convert('RGBA'))[3*86:4*86,:124]; h=b[...,3]>0; 帧=[]
for f in range(12):
    y,x=np.mgrid[0:86,0:124]; 线=10+f*6.2+1.6*np.sin(x*.28)+1.1*np.sin(x*.11+2); L=b[...,:3].mean(-1)/255
    v=np.clip((线-y)/9,0,1); v=np.floor(v*4)/4*(.35+1.1*L); e=(abs(y-线)<1.3)*.25*(L>.12); v=(v+e)*h; 帧.append(np.dstack([v*92,v*58,v*30,np.full_like(v,255)]))
Image.fromarray(np.hstack(帧).astype(np.uint8)).save(D+'机身_晒.png')
r=np.random.default_rng(5); q=[(r.uniform(-34,34),r.uniform(0,8),r.uniform(-9,9),r.uniform(0,.35),int(r.integers(2,5)),r.uniform(0,6)) for _ in range(26)]; 帧=[]
for f in range(12):
    a=np.zeros((64,110,4),np.uint8)
    for x,y,v,s,n,p in q:
        t=f/11*1.25-s
        if t<0: continue
        X=55+x+v*t*2.2; Y=10+y+26*t*t+6*t; k=1-max(0,t-.6)/.5
        for i in range(n):
            px=round(X+i*math.cos(p+t*4)); py=round(Y+i*math.sin(p+t*4)*.6)
            if 0<=px<110 and 0<=py<64 and k>.1: a[py,px]=(*枝[3 if i else 4],int(255*min(1,round(k*4)/4)))
    帧.append(a)
Image.fromarray(np.hstack(帧)).save(D+'草屑.png')
for n in '二三四':                                                             # 空窝：前后两张叠起来，一张图
    a=Image.open(D+f'窝_{n}_后.png'); b=Image.open(D+f'窝_{n}_前.png'); a.alpha_composite(b); a.save(D+f'窝_{n}_空.png')
json.dump({"_":"镇坐标。顶 = 窝心正下方那块顶子；窝图左上角 = (x-42, y-33)。睡着时灯心在 (x, y-24)，机身用平着那一行","一格毫秒":100,
 "窝":{"西街的飞碟":{"图":"窝_二","顶":[7368,212],"灯心":[7368,191],"机身中心":[7368,175]},"东街的飞碟":{"图":"窝_三","顶":[8572,150],"灯心":[8572,126],"机身中心":[8572,110]},"粮行街的飞碟":{"图":"窝_四","顶":[9247,209],"灯心":[9247,185],"机身中心":[9247,169]}},
 "晒":{"格":12,"一格毫秒":100,"格宽高":[124,86],"灯心":[62,56],"停":"放完停在第 11 格，滑出去的 0.6 秒里淡到没有"},
 "草屑":{"格":12,"一格毫秒":100,"格宽高":[110,64],"左上角":"窝的顶子那一点 (x-55, y-34)，不跟着机身走","从哪掉":"窝口前沿往下，1.2 秒落完，只放一遍"},
 "睡":{"眼皮":3,"眼乘":[0.62,0.36,0.27],"机身乘":0.74,"呼吸":[1,3.2]},
 "醒":[[0.0,"太阳从顶上往下爬：机身_晒 0～11 格，一格 0.1 秒，机身乘 0.74 慢慢到 1"],[1.0,"眼皮 4、3、4、3，各 0.12 秒"],[1.5,"眼皮到 1，抖一下（机身的 刹抖）"],[1.7,"草屑.png 0～11 格；机身竖着升 14 像素，头 0.3 秒慢"],[2.4,"升降到 lens_y，同时横着滑到 start；晒亮的那层跟着淡掉"],[3.0,"灯亮，从这一趟的头上开始飞"]]},open(D+'件.json','w'),ensure_ascii=False,indent=1)
