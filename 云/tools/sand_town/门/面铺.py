"""面铺的布帘：两幅面口袋布，挂在一根去了皮的树枝上，底边缝进小石子坠着；沾着面粉。出 前墙、洞影、帘子七个样子（一幅左一幅右）"""
import sys; from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H)); from 门画 import *
R=H.parents[3]; SRC=R/'cloud_steam/art/newlook/areas/sand_huaishu/houses/mian/前墙.png'; OUT=R/'云/art/sand_town/门/面铺'
X0,X1,Y0,Y1=152,175,124,160
样子=((0,0),(.3,.5),(.68,1),(1,1),(.55,2.4),(.12,3),(0,-2.2),(0,1.2))      # (掀开几成, 底边整个往前荡几像素)：垂着、掀起三格、落下两格、荡回来两格
def 一幅(w,h,s,荡,seed,左):
    """从上面的环往下挂的一幅布。s 掀开几成：底边往边上收、往上提，褶变密"""
    r=rnd(seed); out=np.zeros((h+2,w+14,4),np.uint8); ph=r.random()*6
    for y in range(h+1):
        t=y/h; b=t**.8; ww=w*(1-.74*s*b); 移=round(荡*t**1.6*(1 if 左 else -1)); up=round(2.2*max(s,0)*(1-abs(t-1)))
        for x in range(int(round(ww))):
            u=x/max(ww,1); f=np.sin(u*(9.5)+ph+t*1.1)+.45*np.sin(u*21+ph*2-t*2.2); sharp=.8+.9*max(s,0)*b
            v=2.75+f*sharp*(.45+.55*t)*.8-(.9 if t<.1 else .4 if t<.17 else 0)
            if u>.9: v-=.7
            if x==0: v+=.8
            hem=h-1-round(1.2*np.sin(u*3.1+ph)*(1 if s<.5 else .4))-up
            if y>hem: continue
            c=粉[int(np.clip(round(v),0,5))]
            q=u*w                                        # 布自己的坐标：织进去的两条旧边、补丁、面粉手印都跟着布走
            if .60<t<.645 or .69<t<.715: c=泥[int(np.clip(round(v)-1,0,5))]
            if 左 and 3<=q<8 and .30<t<.50: c=hexs('7d5a44','94705a','a98468','bb9a7c')[int(np.clip(round(v)-1,0,3))]
            if 左 and .285<t<.52 and (2.4<q<3 or 8<=q<8.7) and y%2: c=粉[1]
            if not 左 and t>.74 and (int(q)*5+y*3)%7<(t-.70)*11: c=hexs('a87a62','c49a80')[int(v>2.6)]
            if y>=hem-1: c=粉[int(np.clip(round(v)-1.4,0,4))]
            if y==hem and x%4==1: c=hexs('9a8672')[0]     # 坠着的小石子
            xx=x+移+(0 if 左 else 0)
            if 0<=xx+4<out.shape[1]: out[y,xx+4]=(*c,255)
    return out if 左 else out[:,::-1]
def 做():
    a=np.array(Image.open(SRC).convert('RGBA')); r=rnd(3)
    # 旧帘子、旧门影抹掉
    for y in range(Y0-1,Y1+1):
        for x in range(X0-3,X1+4):
            a[y,x]=a[y,X1+6+((x*7+y*3)%9)] if x>(X0+X1)//2 else a[y,X0-6-((x*5+y*3)%6)]
    for y in range(Y0,Y1):                                # 门框：抹了灰的土，手扶的一侧沾了面粉发白
        j=(0,1,1,0,0,1,0,0)[(y//5)%8]
        for x in range(X0-3-j,X0): put(a,x,y,泥[4 if x==X0-3-j else 3])
        for x in range(X1,X1+3+j): put(a,x,y,泥[1 if x==X1+2+j else 2])
        if 136<y<151:                                    # 白的一片：两头淡、中间实
            m=1-abs(y-143)/8; put(a,X1,y,泥[4 if m>.25 else 3]); put(a,X1+1,y,泥[5 if m>.6 else 4 if m>.35 else 2])
    for x in range(X0-6,X1+6):                            # 门槛：一整块木头，中间踩出一道凹
        mid=abs(x-(X0+X1)/2)<7
        for i in range(3): 
            if not(mid and i==0): put(a,x,Y1-1+i,木[(6 if mid and i==1 else 5 if i==0 else 4 if i==1 else 2)])
    a[Y0:Y1-1,X0:X1]=0
    s=np.zeros_like(a)
    for y in range(Y0,Y1-1):
        for x in range(X0,X1):
            d=min((y-Y0)*.8,(x-X0)*1.6,(X1-1-x)*2.2+1); s[y,x]=(*影,255 if d<1 else 220 if d<3 else 150 if d<6 else 90)
    box(s,X0,Y0,X0+2,Y1-1,泥[0])
    rod=Y0+2; F=[]; w=(X1-X0-1)//2+1; h=Y1-1-rod-5
    for k in 样子:
        c=np.zeros((*a.shape[:2],4),np.uint8); im=Image.fromarray(c)
        for 左,x in ((False,X1),(True,X0+1)):
            p=Image.fromarray(一幅(w,h,*k,5 if 左 else 9,左)); im.alpha_composite(p,(x-4 if 左 else x-p.width+4,rod+1))
        c=np.array(im); c[:Y0]=0; c[:,:X0+1]=0; c[:,X1:]=0
        for x in range(X0+1,X1): put(c,x,rod-1,木[6]); put(c,x,rod,木[4]); put(c,x,rod+1,木[1]) if c[rod+1,x,3] else None      # 树枝：两头插进墙里
        for x in (X0+8,X0+17): put(c,x,rod-1,木[4]); put(c,x,rod,木[2])
        for x in range(X0+3,X1-1,4): 
            for i in range(3): put(c,x,rod-1+i,粉[3 if i<2 else 1])                               # 布环
        F.append(c)
    return a,s,F
if __name__=='__main__':
    a,s,F=做(); OUT.mkdir(parents=True,exist_ok=True); Image.fromarray(a).save(OUT/'前墙.png'); Image.fromarray(s).save(OUT/'洞影.png')
    for i,f in enumerate(F): Image.fromarray(f).save(OUT/f'门_{i}.png')
