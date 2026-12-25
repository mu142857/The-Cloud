"""没人叫你去的地方（玩法_一片一片.md 第七节），头三处。只画马脚和里头的东西，盖在现有的图上，不改底图。
  没人叫你去.py    出 待审/没人叫你去/*.png 和 件.json（镇坐标、哪一层、几拍）"""
import sys,json,math; sys.dont_write_bytecode=True; from pathlib import Path; H=Path(__file__).resolve().parent; sys.path[:0]=[str(H.parent/'land'),str(H.parent)]
import numpy as np; from PIL import Image
from 集桥 import Board,L,STONE,WOOD,bn,wave,cellrand,KG
C=H.parents[2]/'art/sand_town'; 出=C/'沙漠房子/待审/没人叫你去'; 游=H.parents[3]/'cloud_steam/art/newlook/areas'; 件={}
def 读(块,名): return np.array(Image.open(游/块/f'{名}.png').convert('RGBA'))
def 色(B,m,l,a,b):                                         # 直接给亮度和色（OKLab），一档一档
    l=np.broadcast_to(l,B.X.shape); z=np.stack([np.round(l*48)/48,np.broadcast_to(a,l.shape)+0.,np.broadcast_to(b,l.shape)+0.],-1); B.a[m,:3]=KG.lab2rgb(z)[m]; B.a[m,3]=255
def 存(名,a,at,层,**k): a=np.asarray(a).astype(np.uint8); assert set(np.unique(a[...,3]))<={0,255},名; 出.mkdir(parents=True,exist_ok=True); Image.fromarray(a).save(出/f'{名}.png',optimize=True); 件[名]=dict(at=list(at),层=层,size=[a.shape[1],a.shape[0]],**k)
# ---------------------------------------------------------------- 一、大烟囱脚的黑门洞
def 门洞():
    x0,y0,w,h=2482,96,78,60; 主=读('sand_yaopo','main')[y0+270:y0+270+h,x0-1440:x0-1440+w]; 顶_=y0+np.argmax(主[...,3]>0,0); q=读('sand_yaopo','lower'); s=np.s_[y0+270:y0+270+h,x0-1440:x0-1440+w]; B=Board(x0,y0,w,h); a=q[s].copy(); X,Y=B.X,B.Y
    # 原来的窗洞太小，她钻不进；门前那根杆子正好挡在当中。先把这两样抹掉，拿两边的砖补上
    杆=(np.abs(X-2509)<=2)&(Y>=103)
    for d in(6,-6,8,-8): o=杆&~(np.abs(X+d-2509)<=2)&(np.roll(a,-d,1)[...,3]>0); a[o]=np.roll(a,-d,1)[o]; 杆&=~o
    # 檐上那截绳和红布的残影：一行一行拿两边的檐接过去
    檐=(X>=2496)&(X<=2521)&(Y>=99)&(Y<=110); t=(X-2496)/25.
    for j in range(3,15):
        l_,r_=a[j,[10,11,12,13],:3].astype(float),a[j,[40,41,42,43],:3].astype(float); k=檐[j]&(a[j,[10,11,12,13,40,41,42,43],3].min()>0); n=np.floor((X[j]+4*np.floor(j/4))/9).astype(int)
        for i in np.where(k)[0]: a[j,i,:3]=(l_[int(3.99*cellrand(np.float64(n[i]),np.float64(j//3),81))] if bn(X[j:j+1,i:i+1],Y[j:j+1,i:i+1],7,3,82)[0,0]*.25+t[j,i]<.5 else r_[int(3.99*cellrand(np.float64(n[i]),np.float64(j//3),83))]); a[j,i,3]=255
    a[:, 48:]=0
    身=a[...,3]>0; B.a=a.copy(); 砖=身&(Y>108); lab=KG.rgb2lab(a[...,:3]); 行=np.floor((Y-109)/6); 列=np.floor((X+5*np.mod(行,2)+3*cellrand(行,1,71))/11); 缝=(np.mod(Y-109,6)<1)|(np.mod(X+5*np.mod(行,2)+3*cellrand(行,1,71),11)<1)
    新=(np.abs(X-2508)<16)&砖; 底=.335-.0022*(X-2490)+.030*(cellrand(列,行,72)-.5)-.030*缝*(bn(X,Y,17,9,73)>-.2)+.012*(bn(X,Y,13,7,74)>.3); 色(B,新,底,.036,.044)
    cx,门宽,顶,脚=2508,10.5,113,148; u=(X-cx)/门宽; 高=顶+7*(1-np.sqrt(np.clip(1-u*u,0,1))); 洞=(np.abs(u)<=1)&(Y>=高)&身; 外=(np.abs((X-cx)/(门宽+4))<=1)&(Y>=顶-4+9*(1-np.sqrt(np.clip(1-((X-cx)/(门宽+4))**2,0,1))))&身&~洞
    an=np.floor(np.where(Y<顶+8,np.arctan2(X-cx,顶+9-Y)*4.6+50,(Y-顶)/5.+np.where(X<cx,0,20))); an_=np.where(Y<顶+8,np.arctan2(X-cx,顶+9-Y)*4.6+50,(Y-顶)/5.+np.where(X<cx,0,20)); 圈缝=an_-an<.17; 色(B,外,.375+.045*(cellrand(an,3,75)-.5)-.055*圈缝-.030*(X>cx)*(np.abs(u)>1)+.020*(Y<顶-2),.050,.052)
    内=洞&((np.abs(u)>.80)|(Y<高+2.5)); 色(B,洞,.165,.020,.014); 色(B,内,np.where(X<cx,.215,.250)+.02*(cellrand(np.floor(Y/5),1,76)-.5),.032,.028)      # 门洞有厚度，朝光那边亮一点
    熏=身&~洞&(np.hypot((X-cx)/15,(Y-顶+3)/9)+.35*bn(X,Y,9,6,77)<1)&(Y<顶+5); lab=KG.rgb2lab(B.a[...,:3]); lab[...,0]=np.where(熏,lab[...,0]-.055,lab[...,0]); lab[...,1:]=np.where(熏[...,None],lab[...,1:]*.8,lab[...,1:]); B.a[熏,:3]=KG.lab2rgb(lab)[熏]      # 门头熏黑一片
    # 门槛踩凹了；门里淌出一小摊灰，灰上一串小脚印，都朝里
    g=顶_[None]+0.; 槛=(np.abs(X-cx)<13.5)&(Y>=146+1.2*np.exp(-((X-cx)/6)**2))&(Y<g+1); 色(B,槛,np.where(Y<147+1.2*np.exp(-((X-cx)/6)**2),.52,.36)-.05*((X==2501)|(X==2515))+.02*(X>cx),.040,.052)
    灰=(Y>=g)&(Y<g+4.6)&(((X-cx-2)/17)**2+((Y-g-.5)/3.8)**2+.45*bn(X,Y,9,3,78)<1)&~槛; 色(B,灰,.50+.06*(bn(X,Y,9,3,79)>.1)-.05*(bn(X,Y,7,3,80)>.4),.022,.030)
    for i,x in enumerate((2553,2548,2542,2537,2531,2526,2520,2515,2510)):      # 小脚丫：前头圆、后跟窄，左脚右脚一上一下
        y=int(顶_[x-x0])+(1 if i%2 else 3); 脚印=((X>=x)&(X<x+3)&(Y==y))|((X>=x)&(X<x+2)&(Y==y+1)); 色(B,脚印&(Y>=g),.60 if x>2527 else .33,.040,.050)
    B.a[..., 3]=np.where((B.a[...,3]>0),255,0); 存('烟囱脚_门洞',B.a,(x0,y0),'小物件（props），盖在 lower 上',说='门洞 21×35，脚在 148'); return B.a
# ---------------------------------------------------------------- 一、烟囱里头：一整屏，单独一间
def 豆子蹲():
    """现成的豆子第 0 格：脚收到杯子底下，整个人矮下去五格。"""
    a=np.array(Image.open(C.parents[0]/'characters/_新设计/正式/sand_kid/sand_kid.png').convert('RGBA'))[:68,:80]; y=np.where(a[...,3].any(1))[0]; x=np.where(a[...,3].any(0))[0]; b=a[y[0]:y[-1]+1,x[0]:x[-1]+1]; 脚=b[-3:]; c=b[:-5].copy(); k=(c[-1:,:,3]==0)&(脚[-1:,:,3]>0); c[-1:][k]=脚[-1:][k]; return c
def 里头(晚=False):
    B=Board(0,0,480,270); X,Y=B.X,B.Y; cx,地=240,226; 口=(240,30,41,12)
    v=np.clip((地-Y)/(地-口[1]),0,1.25); hw=94-53*np.clip(v,0,1)**.80+1.4*wave(Y,31,401); u=(X-cx)/hw; 洞=(np.abs(u)<1)&(Y<地)&(Y>口[1]-14); 天=((X-口[0])/口[2])**2+((Y-口[1])/口[3])**2<1
    后=洞&(Y>=口[1])
    # 砌在外头那一圈的断面：里层一排立砖让烟熏黑了，外层大石块，再往外沉进暗里
    离=np.abs(X-cx)-hw; 行=np.floor((Y+2*wave(X,60,402))/9); 列=np.floor((X+9*np.mod(行,2))/19); 缝=(np.mod(Y+2*wave(X,60,402),9)<1)|(np.mod(X+9*np.mod(行,2),19)<1); l=.262+.024*(cellrand(列,行,403)-.5)*(bn(X,Y,37,23,430)>-.1)-.024*缝*(bn(X,Y,31,17,404)>.22)-.0016*np.clip(离-10,0,60)+.012*(bn(X,Y,47,21,405)>.2); 色(B,~后,np.maximum(l,.155),.030,.024)
    里=(~后)&(离<9+1.5*wave(Y,17,406))&(Y>口[1]-6)&(Y<地); 行2=np.floor(Y/5); 色(B,里,.300+.050*(cellrand(行2,np.sign(X-cx),407)-.5)-.05*(np.mod(Y,5)<1)-.030*(离>7)+.030*(X<cx)*(Y>150)-.05*np.clip((150-Y)/110,0,1),.044,.036)
    # 后墙：抬头看，一圈一圈的砖中间往下坠，越高坠得越多
    坠=(12*v+.5)*np.sqrt(np.clip(1-u*u,0,1)); y=Y-坠; an=np.arcsin(np.clip(u,-1,1)); 行=np.floor(y/(8-2.2*v)); fy=y/(8-2.2*v)-行; 角=(an+1.6)*7.5+.5*np.mod(行,2)+.35*cellrand(行,1,408); 列=np.floor(角); fx=角-列; 缝=(fy<.14)|(fx<.055/np.maximum(np.cos(an),.25))
    光心=cx-14+30*(1-v); 近=np.exp(-((X-光心)/(30+22*(1-v)))**2)
    l=.300+.085*近+.10*np.clip((v-.72)/.28,0,1)**1.6-.075*np.abs(u)**2.6+.036*(cellrand(列,行,409)-.5)+.014*(bn(X,Y,41,19,410)>.2); l=l-.036*缝*(bn(X,Y,37,23,411)>-.35)+.022*(~缝)*(fy<.34)*近
    掉=cellrand(列,行,412)>.965; l=np.where(掉&~缝,l-.075+.04*(fy>.75),l)
    # 烟灰：从半腰那个进烟的洞往上淌成一大片，底下几道短的
    cx2,cy2=202,132; 灰=np.clip(1-np.abs(X-cx2-.16*(cy2-Y)-6*wave(Y,43,413))/(16+.22*np.maximum(cy2-Y,0)),0,1)*(Y<cy2+4); l=l-.070*np.floor(np.clip(灰*1.6+.3*bn(X,Y,13,31,414),0,1)*4)/4; l=l-.034*(bn(X,Y,9,70,415)>.42)*(v>.35)
    色(B,后,np.maximum(l,.17),.034+.010*近,.032+.022*近+.012*(v>.8))
    o=((X-cx2)/12)**2+(np.minimum(Y-cy2,0)/12)**2; 圈=后&(Y<cy2+13)&(o<1.75)&(np.abs(X-cx2)<16); 进=后&(Y<cy2+13)&(o<1)&(np.abs(X-cx2)<12); k=np.floor(np.where(Y<cy2,np.arctan2(X-cx2,cy2-Y)*4+30,(Y-cy2)/5+40*(X>cx2))); 色(B,圈,.285+.05*(cellrand(k,2,416)-.5)-.03*(Y<cy2-4),.040,.034); 色(B,进,.150+.030*(X>cx2+8),.018,.012); 色(B,圈&(Y>cy2+10),.36,.040,.044)
    # 口上那块圆天，沿上一圈砖厚
    沿=(((X-口[0])/(口[2]+5))**2+((Y-口[1])/(口[3]+4.5))**2<1)&~天; k=np.floor(np.arctan2((Y-口[1])*3.2,X-口[0])*6.4); fk=np.arctan2((Y-口[1])*3.2,X-口[0])*6.4-k; 色(B,沿,np.where(Y>口[1],.60,.30)+.05*(cellrand(k,3,417)-.5)-.09*(fk<.13)-.06*(Y>口[1])*np.abs(X-cx)/46,.040,.058)
    云=bn(X+.0*Y,Y,43,6,418)+.4*bn(X,Y,15,3,419); 色(B,天,np.where(云>.25,.955,np.where(云>-.2,.915,.875)) if not 晚 else np.where(云>.25,.86,np.where(云>-.2,.79,.73)),.022 if not 晚 else .078,.058 if not 晚 else .096)
    # 地：一层软灰，太阳落在当中一摊；切面底下是灰、炭和碎砖
    g=np.round(地+1.2*wave(X,37,420)+3.0*np.clip((np.abs(X-cx)-62)/34,0,1)**2*-1); 边=93-.55*np.maximum(Y-地,0)+5*bn(0*X+np.sign(X-cx)*50,Y,9,6,431)+3*bn(X,Y,9,5,432); 面=(Y>=g)&(np.abs(X-cx)<np.where(Y<g+3,96,边));  d=Y-g; 摊=np.exp(-((X-(cx+16))/31)**2); 色(B,面,np.where(d<1,.43+.33*np.floor(摊*5)/5,np.where(d<4,.35+.22*np.floor(摊*5)/5,.265+.05*np.floor(摊*3)/3*(d<9)-.0016*d+.016*(bn(X,Y,23,7,421)>.2)-.02*(bn(X,Y,29,5,422)>.35))),.034+.016*摊,.030+.026*摊)
    for i in range(26):
        x,y_=148+184*cellrand(np.float64(i),1.,423),地+9+28*cellrand(np.float64(i),2.,424)**1.2; a,b=2+4*cellrand(np.float64(i),3.,425),1.4+1.8*cellrand(np.float64(i),4.,426); q=面&(np.abs((X-x)/a)**2.6+np.abs((Y-y_)/b)**2.6<1); t=cellrand(np.float64(i),5.,427); 色(B,q,(.17 if t<.45 else .33)+.035*(Y<y_-b*.3),.018 if t<.45 else .055,.012 if t<.45 else .045)
    # 光：从圆口斜着落下来，一档一档，越往下越宽越淡
    中=cx-10+26*np.clip((Y-口[1])/(地-口[1]),0,1.05); 宽=26+7*np.clip((Y-口[1])/(地-口[1]),0,1); e=np.abs(X-中-1.2*wave(Y,53,428))/宽; 柱=(Y>口[1]+口[3]*np.sqrt(np.clip(1-((X-口[0])/口[2])**2,0,1)))&(Y<g)&(e<1); k=柱*(.105-.045*np.clip((Y-口[1])/(地-口[1]),0,1))*np.where(e<.45,1.,np.where(e<.78,.68,.36)); lab=KG.rgb2lab(B.a[...,:3]); lab[...,0]+=np.round(k*60)/60; lab[...,1]+=k*(.24 if not 晚 else .42); lab[...,2]+=k*(.26 if not 晚 else .34); B.a[...,:3]=KG.lab2rgb(lab)
    墙=B.a.copy()
    # 他拿手指头在烟灰上抹出来的画：一只杯子、一圈圈、一只鸟，露出底下的砖色。左边低处，他够得着
    def 抹(点,厚=.62):
        m=np.zeros(X.shape,bool)
        for (a,b),(c,d_) in zip(点,点[1:]):
            n=int(max(abs(c-a),abs(d_-b))*2)+1
            for t in np.linspace(0,1,n): m|=(np.abs(X-(a+(c-a)*t))<=厚)&(np.abs(Y-(b+(d_-b)*t))<=厚)
        lab=KG.rgb2lab(B.a[...,:3]); lab[...,0]=np.where(m&后,lab[...,0]+.075,lab[...,0]); lab[...,2]=np.where(m&后,lab[...,2]+.010,lab[...,2]); B.a[m&后,:3]=KG.lab2rgb(lab)[m&后]
    抹([(166,190),(168,199),(177,199),(179,190),(166,190)]); 抹([(179,192),(183,192),(183,196),(179,197)]); t=np.linspace(0,4.4*np.pi,46); 抹([(196+(1+.52*a)*math.cos(a),186+(1+.52*a)*.9*math.sin(a)) for a in t]); 抹([(211,193),(214,190),(217,193),(220,190),(223,193)])
    # 该他搬的瓦：一摞靠在右边墙根，绳子还捆着，一片没动
    for i in range(9):
        y_=地-3-3*i; x=293+1.5*math.sin(i*1.7)+(1 if i%3==0 else 0); w=13+(i%2); q=(np.abs(X-x)<=w)&(Y>=y_+2.2*((X-x)/w)**2-1)&(Y<y_+2.2*((X-x)/w)**2+1.6); 色(B,q,.40+.05*(i%3==1)-.03*(i%4==2)+.07*(Y<y_+2.2*((X-x)/w)**2-.1)*(X<x+4)-.05*(X>x+6),.075,.058)
    for x in (286,300): q=(np.abs(X-x-.5*wave(Y,9,429))<.7)&(Y>=地-29)&(Y<地-1); 色(B,q,.37-.03*(X>x),.034,.046)
    q=(np.abs(Y-(地-29.5-2*np.sin(np.clip((X-286)/14,0,1)*np.pi)))<.8)&(X>=286)&(X<=300); 色(B,q,.42,.034,.050)
    # 他坐的破垫子，面前排着一溜捡来的碎陶片
    q=(((X-214)/19)**2+((Y-(地-1))/3.2)**2<1)&(Y<g+1); 色(B,q,.36+.05*(Y<地-2.5)-.03*(np.mod(X+Y,7)<1.5),.040,.050)
    for x,y_,a,b,c in((237,地,3.4,4,.50),(245,地,2.4,6,.42),(253,地,4.4,3,.60),(262,地,2.6,5,.46)): q=(Y<=y_)&(Y>y_-b)&(np.abs(X-x)<=a*(1-.55*(y_-Y)/b)); 色(B,q,c+.08*(Y<=y_-b+1),.062,.066)
    B.a[...,3]=255; 名='烟囱里头'+('_傍晚' if 晚 else ''); 存(名,B.a,(0,0),'单独一间，一整屏',说='脚站在 y 226，能走 x 152～328'); return B.a
if __name__=='__main__': 门洞(); 里头(); 里头(True); 存('豆子_蹲着',豆子蹲(),(196,0),'烟囱里头',说='只在晌午；底边对 y 225'); (出/'件.json').write_text(json.dumps(件,ensure_ascii=False,indent=1)); print(list(件))
