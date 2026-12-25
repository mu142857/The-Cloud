"""凉了的窑两头的洞口：原来是一块死黑。改成砖一圈、烟熏过的暗一圈，再往里才黑；底边跟着斜坡走。出 窑口/前墙.png"""
import sys; from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H)); from 门画 import *
R=H.parents[3]; SRC=R/'cloud_steam/art/newlook/areas/sand_yaopo/houses/yao/前墙.png'; O=R/'云/art/sand_town/门/凉了的窑'
砖=hexs('1c0b0a','260f0d','36160f','4d2116','68301f','83412a','9c5437')
from collections import deque
def 洞(a,x,y):
    """从 (x,y) 起连着的黑"""
    黑=(a[...,:3].astype(int).sum(-1)<75)&(a[...,3]>0); m=np.zeros(黑.shape,bool); q=deque([(y,x)]); m[y,x]=True
    while q:
        j,i=q.popleft()
        for v,u in ((j+1,i),(j-1,i),(j,i+1),(j,i-1)):
            if 0<=v<m.shape[0] and 0<=u<m.shape[1] and 黑[v,u] and not m[v,u]: m[v,u]=True; q.append((v,u))
    return m
def 离边(m):
    """每个像素离洞边几步；底边是地，不算边"""
    d=np.full(m.shape,99.); Y,X=np.nonzero(m); 底={x:Y[X==x].max() for x in set(X)}
    e=[(y,x) for y,x in zip(Y,X) if not(m[y,x-1] and m[y,x+1] and m[y-1,x]) and (y<底[x]-3 or x in(X.min(),X.max()))]; E=np.array(e)
    for y,x in zip(Y,X): d[y,x]=np.hypot(E[:,0]-y,E[:,1]-x).min()
    return d,底
def 画(a,x,y,seed):
    m=洞(a,x,y); d,底=离边(m); Y,X=np.nonzero(m); cx=(X.min()+X.max())/2; top=Y.min(); rr=(X.max()-X.min()+1)/2; r=rnd(seed); 高低=r.integers(0,3,64)
    for y,x in zip(Y,X):
        q=d[y,x]; 右=x>cx; 斜=y-(底[x]-底[int(cx)]) if y>top+rr else y                              # 直墙那段的砖缝跟着坡走
        if y<top+rr: k=(np.degrees(np.arctan2(y-(top+rr),x-cx))+180)/22; f=(k-int(k))*rr*.38; i=int(k)
        else: k=(斜-(top+rr)+(2 if 右 else 0)); i=int(k//5)+20; f=k%5
        if q<4: t=3.2+(高低[i%64]-1)*.6+(.8 if 右 else 0)-(1.8 if f<1 else 0)-(1 if q>=3 else 0)      # 第一圈：砖的厚度，右边内侧照着一点外头的光
        elif q<5.5: t=0
        elif q<8: t=1.0+(高低[(i*3+7)%64]-1)*.5-(1 if f<1 else 0)                                      # 第二圈：烟熏黑的
        else: t=0
        到底=底[x]-y
        if 到底<2 and q>=2: t=max(t,2.2 if 到底==0 else 1.0)                                            # 窑底的灰，贴地一线
        a[y,x]=(*砖[int(np.clip(round(t),0,6))],255)
    for i in range(5):                                    # 门口几块碎砖、一撮灰
        x=int(X.min()+4+r.integers(0,X.max()-X.min()-7)); y=底[x]; box(a,x,y-1,x+int(r.integers(1,4)),y,砖[int(r.integers(4,6))])
    return m
if __name__=='__main__':
    a=np.array(Image.open(SRC).convert('RGBA')); b=a.copy(); n=[]
    import json; h=[q for q in json.load(open(R/'cloud_steam/art/areas/sand_yaopo/walk.json')).get('houses',[]) if q['id']=='yao']
    for (x,y),s in zip(eval(sys.argv[1]),(3,9)): m=画(a,x,y,s); n.append((m.sum(),np.nonzero(m)[1].min(),np.nonzero(m)[1].max(),np.nonzero(m)[0].min(),np.nonzero(m)[0].max()))
    print(n); O.mkdir(parents=True,exist_ok=True); Image.fromarray(a).save(O/'前墙.png')
    W=Image.new('RGB',(4*404,404),(200,150,130))
    for i,(_,x0,x1,y0,y1) in enumerate(n):
        c=((x0+x1)//2-25,y0-10,(x0+x1)//2+25,y0+40)
        for j,q in enumerate((b,a)): im=Image.fromarray(q).crop(c).resize((400,400),0); W.paste(im,((i*2+j)*404,0),im)
    W.save('/private/tmp/claude-501/s/258972481156/scratchpad/door/see.png')
