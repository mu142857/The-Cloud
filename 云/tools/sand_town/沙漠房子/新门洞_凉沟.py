"""凉沟两个敞着的门洞重画：葱家（洞里平黑）、姥姥家（草帘一根根短直条）。画在崖那张大图上，只换洞里那一块。
出 待审/新门/<名>/门洞.png（56×64，只有改过的格子不透明）和 位置.json：左上角在 凉沟/<块>/6_后排.png 和 cloud_steam 的 areas/<块>/main.png 上的坐标，两张同一个位置"""
import sys,json; from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H)); from 新门 import *
C=H.parents[3]/'cloud_steam/art/newlook/areas'; 草_=众门.草
def 开(块,at): return np.array(Image.open(C/块/'main.png').convert('RGBA').crop((*at,at[0]+68,at[1]+76)))
def 洞格(a,x0,x1,y0,y1): lum=a[...,:3].astype(int).sum(-1); m=np.zeros(a.shape[:2],bool); m[y0:y1,x0:x1]=(lum[y0:y1,x0:x1]<62); m[m.sum(1)<14]=False; return m
def 葱家():
    块,at='sand_lg_kou',(1350,948); a=开(块,at); b=a.copy(); hx,hy=20,14; r=np.array(Image.open(C/块/'houses/cong/室内.png').convert('RGBA').crop((74,34,102,88)))
    m=洞格(a,hx,hx+30,hy,hy+54); ys,xs=np.nonzero(m); y1=ys.max()+1; x0,x1=xs.min(),xs.max()+1
    for y,x in zip(ys,xs):
        c=r[min(53,y-hy),min(27,x-hx),:3].astype(float); t=(y-hy)/54; k=.34+.20*t-(.10 if x<x0+3 else 0)-(.12 if y<ys.min()+5 else 0); a[y,x,:3]=(c*k+np.array((14,8,6))*(1-k)).round()
    葱皮=hexs('3d2a1c','6a4a30','96704a','bd9468'); 叶=hexs('2a2f18','414a24','5d6a34')
    for sx,n in ((x0+5,5),(x0+12,4)):                                                       # 门里头梁上挂着两辫葱头，编在一起，越往下越小；叶子扎在顶上
        yy=ys.min()+2; [put(a,sx,q,葱皮[1]) for q in range(yy,yy+4)]; put(a,sx-1,yy+4,叶[1]); put(a,sx+1,yy+4,叶[2]); put(a,sx,yy+4,叶[1]); put(a,sx-1,yy+3,叶[0]); yy+=5
        for q in range(n):
            ox=(-1,1,0,-1,1)[q]; w=3 if q<n-1 else 2
            for dy in range(3):
                for dx in range(-1,w-1): put(a,sx+ox+dx,yy+dy,葱皮[2 if dy==0 and dx>=0 else 1 if dy<2 else 0])
            put(a,sx+ox+w-2,yy,葱皮[3]) if q%2==0 else None; yy+=3
    地=hexs('2e1c12','4a2f1d','7a5734','a98452')
    for j,y in enumerate(range(y1-5,y1)):                                                   # 外头的光斜着进来一片；踩进来的泥
        for x in range(x0,x1):
            if not m[y,x]: continue
            u=(x-x0)/(x1-x0)+(4-j)*.06; put(a,x,y,地[3 if .30<u<.86 and j>1 else 2 if .24<u<.90 else 1])
    for x,y,w in ((x0+6,y1-2,3),(x0+12,y1-3,2)): box(a,x,y,x+w,y+1,地[1])
    收_(b,a,'葱家',块,at)
def 姥姥家():
    块,at='sand_lg_yao',(453,652); a=开(块,at); b=a.copy(); hx,hy=20,14; r=np.array(Image.open(C/块/'houses/lao/室内.png').convert('RGBA').crop((87,38,114,92)))
    X0,X1,Y0=24,46,19; lum=a[...,:3].astype(int); m=np.zeros(a.shape[:2],bool); q=lum[Y0:66,X0:X1]; m[Y0:66,X0:X1]=(q.sum(-1)<130)|((q[...,1]>=q[...,0]*.86)&(q[...,2]<q[...,1]*.75))      # 洞里的黑，加原来那几根草
    ys,xs=np.nonzero(m); y1=ys.max()+1; x0,x1=xs.min(),xs.max()+1
    for y,x in zip(ys,xs):
        c=r[min(53,y-hy),min(26,x-hx),:3].astype(float); t=(y-hy)/54; k=.36+.20*t-(.10 if x>x1-4 else 0)-(.12 if y<Y0+6 else 0); a[y,x,:3]=(c*k+np.array((14,8,6))*(1-k)).round()
    地=hexs('2e1c12','4a3420','7a6238','a8905a')
    for j,y in enumerate(range(y1-5,y1)):
        for x in range(x0,x1):
            if m[y,x]: u=(x1-x)/(x1-x0)+(4-j)*.06; put(a,x,y,地[3 if .28<u<.80 and j>1 else 2 if .22<u<.85 else 1])
    # 草帘：一把一把草并着编的，两道草绳横着勒住；她天天从左边进出，左半边让手拨到一边，搭着不再垂直
    c=np.zeros_like(a); 色=hexs('2f2716','4b3f22','6c5c33','8c7a46','aa9759','c4b377'); r_=rnd(401); 上=Y0+1; W=x1-x0
    for x in range(x0,x1):
        i=(x-x0); 把=i//3; u=i%3; 长=(27,29,26,31,33,30,34,32)[把%8]+int(r_.integers(-2,3)); 相=(把*1.7)%6
        for y in range(上,上+长):
            t=(y-上)/34; 移=-(1.6*t*t)*(1 if i<W*.45 else .35)+.6*t*np.sin(y*.16+相); xx=int(round(x+移)); v=2.6+(.9 if u==1 else -.8 if u==0 else .1)+(.5 if i>W*.55 else -.3)+(.6 if np.sin(y*.23+x*1.9)>.8 else 0)-(1.2 if t<.10 else 0)-(.7 if np.sin(y*.17+x*2.7)>.88 else 0)
            if 0<=xx<a.shape[1] and m[min(y,75),xx]: c[y,xx]=(*色[int(np.clip(round(v),0,5))],255)
    空=(c[...,3]==0)&(np.roll(c[...,3],1,1)>0)&(np.roll(c[...,3],-1,1)>0); c[空]=np.roll(c,1,1)[空]
    for y0 in (上+9,上+21):                                                                 # 两道草绳：顺着草把一鼓一鼓，不是直线
        for x in range(x0,x1):
            y=y0+round(.7*np.sin((x-x0)*.35+y0)); 
            if c[y,x,3]: put(c,x,y,色[4 if (x-x0)%3 else 3]); put(c,x,y+1,色[1])
    影子=(c[...,3]==0)&m&((np.roll(c[...,3],1,1)>0)|(np.roll(c[...,3],1,0)>0)); a[影子,:3]=(a[影子,:3]*.6).astype(np.uint8); q=c[...,3]>0; a[q]=c[q]
    收_(b,a,'姥姥家',块,at)
def 收_(b,a,n,块,at):
    d=(a!=b).any(-1); assert (a[...,3]==b[...,3]).all(); f=np.zeros_like(a); f[d]=a[d]; D=O/n; D.mkdir(parents=True,exist_ok=True); Image.fromarray(f).save(D/'门洞.png'); (D/'位置.json').write_text(json.dumps({'块':块,'左上':list(at),'大小':[a.shape[1],a.shape[0]]},ensure_ascii=False)); print(n,int(d.sum()))
    W=Image.new('RGB',(2*70,76)); W.paste(Image.fromarray(b).convert('RGB'),(0,0)); W.paste(Image.fromarray(a).convert('RGB'),(70,0)); W.save(D/'前后.png')
if __name__=='__main__': 葱家(); 姥姥家()
