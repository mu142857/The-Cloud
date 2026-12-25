"""瓦匠家的木门：门洞 23×38，门框是泥抹的，框边嵌三片瓦，门槛是立着码的旧瓦。出 前墙（洞空出来）、洞影、门扇五格"""
import sys; from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H)); from 门画 import *
R=H.parents[3]; SRC=R/'cloud_steam/art/newlook/areas/sand_huaishu/houses/yan/前墙.png'; OUT=R/'云/art/sand_town/门/瓦匠家'
X0,X1,Y0,Y1=43,66,164,202                                 # 门洞（右下不含），前墙图里的坐标
def 做():
    a=np.array(Image.open(SRC).convert('RGBA')); h,w=a.shape[:2]; r=rnd(7)
    wall=a[168:200,X1+3:X1+12,:3].reshape(-1,3)
    # 1 旧门、旧门影抹掉，用旁边的墙补
    for y in range(Y0-3,Y1+2):
        for x in range(X0-3,X1+3):
            s=a[y,X1+4+((x*5+y*3)%7)] if x>(X0+X1)//2 else a[y,X0-5-((x*5+y*3)%6)]
            a[y,x]=s
    # 2 门框：抹平的一圈泥，左边受光亮、右边暗，边是手抹的，不直
    L=[0,0,1,1,0,0,0,1,1,1,0,0]
    for y in range(Y0-4,Y1):
        j=L[(y//4)%12]; jj=L[(y//3+5)%12]
        for x in range(X0-4-j,X0): put(a,x,y,泥[5 if x==X0-4-j else 4 if x<X0-1 else 3])
        for x in range(X1,X1+4+jj): put(a,x,y,泥[2 if x>=X1+3+jj else 3])
    # 3 过梁：一根旧木头，两头伸进墙里，劈过的面，底下一道影
    for x in range(X0-7,X1+5):
        t=Y0-6+(1 if x<X0-4 or 50<x<57 else 0)
        for y in range(t,Y0): put(a,x,y,木[5 if y==t else 2 if y==Y0-1 else 4 if (x//5+y)%4 else 3])
    for x,y in ((X0-7,Y0-5),(X1+4,Y0-5),(X0-7,Y0-1),(X1+4,Y0-1)): a[y,x]=a[y-5,x]
    for i in (3,11,18): box(a,X0+i,Y0-4,X0+i+4,Y0-3,木[2])
    # 4 框上嵌的瓦：手艺人自己家，剩下的瓦当花边。每片上沿亮、下沿暗、缺一角
    for i,(x,y) in enumerate(((X0-4,Y0+4),(X0-4,Y0+17),(X1+1,Y0+10),(X1+1,Y0+25))):
        c=瓦 if i%2==0 else 泥; box(a,x,y,x+3,y+6,c[2]); box(a,x,y,x+3,y+1,c[3]); box(a,x,y+5,x+3,y+6,c[0]); box(a,x+2,y+1,x+3,y+5,c[1])
        if i==1: a[y+5,x]=(*泥[3],255)
    # 5 门槛：旧瓦立着码一排，中间踩低了一像素、磨亮
    for x in range(X0-6,X1+6):
        k=(x-X0+6)//3; mid=abs(x-(X0+X1)/2)<6; c=瓦[[1,2,1,2,2,0,2,1,2,1,2,2][k%12]]
        t=Y1-1+(1 if mid else 0)
        for y in range(Y1-1,Y1+2): a[y,x]=a[y,x] if y<t else (*(瓦[3] if y==t and mid else c if (x-X0+6)%3 else 瓦[0]),255)
    a[Y0:Y1-1,X0:X1]=0
    # 6 门洞自己的厚度：上沿两层暗、左边一条（右下是太阳照不到的内侧）
    s=np.zeros_like(a)
    for y in range(Y0,Y1-1):
        for x in range(X0,X1):
            d=min(y-Y0,(x-X0)*1.6,(X1-1-x)*2.2+1)
            s[y,x]=(*影,255 if d<1 else 215 if d<3 else 150 if d<6 else 96)
    box(s,X0,Y0,X0+2,Y1-1,泥[0]); box(s,X0,Y0,X1,Y0+2,泥[0]); box(s,X0+2,Y0+2,X1,Y0+3,影)
    # 7 门扇：五块板，一块后来换的浅板；左边两个铰链，右边铜环
    lw,lh=X1-X0-2,Y1-1-Y0-2; leaf=木板门(lw,lh,[5,4,3,5,4],11,磨=(.72,.52))
    x5=9
    for y in range(lh-2):                                  # 第三块是新换的：颜色浅，断口在底下
        for x in range(x5,x5+2):
            if leaf[y,x,:3].sum()>120: leaf[y,x,:3]=np.minimum(leaf[y,x,:3].astype(int)+(26,20,12),255)
    铰链(leaf,6); 铰链(leaf,lh-9); 把手(leaf,lw-5,round(lh*.5),'瓦')
    leaf[0]=(*影,255)
    F=[]
    for k in (0,.36,.58,.8,1):
        c=np.zeros_like(a); c[Y0+2:Y1-1,X0+2:X1]=转开(leaf,k); F.append(c)
    return a,s,F
if __name__=='__main__':
    a,s,F=做(); OUT.mkdir(parents=True,exist_ok=True); Image.fromarray(a).save(OUT/'前墙.png'); Image.fromarray(s).save(OUT/'洞影.png')
    for i,f in enumerate(F): Image.fromarray(f).save(OUT/f'门_{i}.png')
