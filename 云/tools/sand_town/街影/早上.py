"""早上才生的灶火、刚起的直烟柱。在 cloud_steam 下跑 python3 -B ../云/tools/sand_town/街影/早上.py
出 云/art/sand_town/街影/早上/ 的图和 件.json（每件：图、左上角镇坐标、几格、几毫秒、加亮吗、哪一层）。scripts/morning.gd 画，拼图看 tools/town_map.py --时段 morning。
烙饼那堆火是 早饭火.py 画的，这儿只登记。加一处就在最底下添一行，管口、灶口的坐标从放大图上数。"""
import json, math, shutil, numpy as np; from PIL import Image
D='../云/art/sand_town/街影/早上/'; 件=[]
def 登(图,在,格,层,加=False,毫秒=100): 件.append({"图":图,"在":在,"格":格,"毫秒":毫秒,"层":层,"加":加})
def 存(名,帧): Image.fromarray(np.hstack(帧).astype(np.uint8)).save(D+名+'.png')
def 烟(名,口,高,种,浓=1.0,N=24,W=19):
    """管口 (x,y) 往上一根直烟柱：出口窄而实，往上宽一点、淡掉；团往上走，几乎不歪"""
    r=np.random.default_rng(种); P=高/3; q=r.random((3,4))*2*math.pi; 帧=[]
    for f in range(N):
        a=np.zeros((高,W,4)); t=2*math.pi*f/N
        for i in range(高):
            h=(i+.5)/高; ph=2*math.pi*i/P-t                                    # 花纹一圈正好往上走一团
            c=W/2+.9*h*math.sin(ph*.5*2+q[0,0])*.9+.5*h*math.sin(t+q[0,1]); w=1.7+3.9*h**.8+.75*math.sin(ph+q[1,0])*min(1,h*4)+.35*math.sin(ph*2+q[1,1])
            k=浓*(1-h)**.95*(.86+.14*math.sin(ph+q[2,0]))
            for x in range(W):
                d=(x+.5-c)/w
                if abs(d)<1:
                    s=1.0 if abs(d)<.62 else .55
                    a[高-1-i,x]=(*((240,204,174) if d<.15 else (214,164,136)),math.floor(205*k*s/17)*17)       # 左边亮、右边暗，淡得一档一档
        帧.append(a)
    存(名,帧); 登(名,[口[0]-W//2,口[1]-高],N,"后")
def 灶(名,墩,洞,种,N=12,边=22):
    """墩 = 火苗坐在哪 (x,y)；洞 = 窝口 (左,上,右,下)，上头是圆的。一张火苗，一张加亮的光：洞里亮，洞外只剩一点"""
    l,t0,r_,b=洞; W,H=r_-l+2*边,b-t0+2*边; q=np.random.default_rng(种).random(6)*2*math.pi; y,x=np.mgrid[0:H,0:W]; x=x+.5+l-边; y=y+.5+t0-边
    半=(r_-l)/2; 里=(x>l)&(x<r_)&(y<b)&((y>t0+半)|(np.hypot(x-(l+r_)/2,y-(t0+半))<半)); 光=[]; 火=[]
    for f in range(N):
        w=2*math.pi*f/N; k=.92+.05*math.sin(w+q[0])+.04*math.sin(w*3+q[1]); d=np.hypot(x-墩[0],(y-墩[1]+4)*.85)
        d+=2.2*np.sin(x*.55+y*.23)+1.8*np.sin(x*.21-y*.47)                          # 边不圆
        v=np.where(里,np.clip(1-d/(27*k),0,1)**1.25*.78,np.clip(1-d/(31*k),0,1)**2*.34); v=np.where(里,np.floor(v*9+.35)/9,np.floor(v*26)/26)
        v=np.where(里&(y>墩[1]+1)&(x<墩[0]+9),v*.45,v)                               # 石墩正面背着火，暗着
        光.append(np.dstack([v*186,v*84,v*26,np.full_like(v,255)]))
        a=np.zeros((14,13,4)); Y,X=np.mgrid[0:14,0:13]
        for cx,h,n,p in ((3.6,6,1,q[2]),(6.4,10,2,q[3]),(8.8,8,3,q[4]),(10.6,4,1,q[5])):
            hh=h*(.8+.2*math.sin(w*n+p)); u=np.clip((13-Y)/hh,0,1); m=cx+(1.8*math.sin(w*n+p*1.7)+.7)*u*u; g=2.3*(1-u)**.6
            for s,c in ((1,(206,70,24)),(.7,(242,130,38)),(.38,(255,212,116))): a[(abs(X+.5-m)<g*s)&(u<.55+.45*s)&(Y<14)]=(*c,255)
        火.append(a)
    存(名,火); 登(名,[墩[0]-6,墩[1]-13],N,"后"); 存(名+'_光',光); 登(名+'_光',[l-边,t0-边],N,"后",True)
def 窗(名,框,N=12):
    """屋里生了火，窗格从黑变暖：贴一块三档的橙"""
    l,t0,r_,b=框; 帧=[]
    for f in range(N):
        y,x=np.mgrid[0:b-t0,0:r_-l]; w=2*math.pi*f/N; v=1-np.hypot((x+.5-(r_-l)*.45)/(r_-l),(y+.5-(b-t0))/(b-t0))*(1.05-.06*math.sin(w)-.05*math.sin(w*2+1))
        a=np.zeros((b-t0,r_-l,4)); a[...,3]=255; a[...,:3]=(112,44,24); a[v>.18,:3]=(166,72,30); a[v>.5,:3]=(222,120,48); a[v>.78,:3]=(250,176,88)
        a[0,[0,-1],3]=0; 帧.append(a)
    存(名,帧); 登(名,[l,t0],N,"后")
# 一、槐树后头那栋：三根细管子里两根冒烟，底下两扇窗亮
烟('烟_树后1',(365,216),35,3); 烟('烟_树后2',(377,210),28,8,.8); 窗('窗_树后1',(362,238,368,247)); 窗('窗_树后2',(392,243,400,254))
# 二、崖里两只白灶窝：石墩上生火，烟从窝檐上直着起来
灶('灶_崖里1',(1293,248),(1288,232,1309,270),5); 烟('烟_崖里1',(1300,217),34,12); 灶('灶_崖里2',(1514,229),(1507,215,1531,241),9); 烟('烟_崖里2',(1519,212),30,17,.85)
for n in ('早饭火','早饭火_光'): shutil.copy(f'../云/art/sand_town/街影/早饭火/{n}.png',D+n+'.png')
登('早饭火',[1571-18,397+1-46],12,"人"); 登('早饭火_光',[1571-52,397+5-64],12,"人上",True)
json.dump(件,open(D+'件.json','w'),ensure_ascii=False,indent=1)
