"""给 会动/ 里几支脚本用：从 cloud_steam 现在的新画面里取一块不动的底（只读）。坐标是镇坐标。"""
import json,sys; from pathlib import Path
import numpy as np; from PIL import Image
R=Path(__file__).resolve().parents[4]; G=R/'cloud_steam'; O=R/'云/art/sand_town/会动'; sys.path.insert(0,str(G/'tools')); import fresh
块={b['id']:b['at'] for b in json.loads((G/'data/maps/sand.json').read_text())['blocks']}
def 层(b,n):
    w=fresh.walk(b,True); q=next((l for l in w['layers'] if l['name']==n),None); p=G/f'art/newlook/areas/{b}/{n}.png'
    if q is None or not p.exists(): return None,None
    a=q.get('at') or [0,0]; return Image.open(p).convert('RGBA'),(块[b][0]+a[0],块[b][1]+a[1])
def 取(x,y,w,h,层名=('cliff','lower','main'),只=None):
    o=Image.new('RGBA',(w,h))
    for n in 层名:
        for b in 块:
            if 只 and b not in 只: continue
            if b.startswith('sand_lg'): continue
            im,at=层(b,n)
            if im is None or at[0]>=x+w or at[1]>=y+h or at[0]+im.width<=x or at[1]+im.height<=y: continue
            t=im.crop((x-at[0],y-at[1],x-at[0]+w,y-at[1]+h)); o.alpha_composite(t)
    return np.array(o)
def 转(n): return np.cos(2*np.pi*n),np.sin(2*np.pi*n)
def 噪(sd,h,w,gy,gx):
    """顺着横向拉长的平滑噪，-1～1 上下"""
    r=np.random.RandomState(sd); a=r.randn(h//gy+3,w//gx+3).astype(np.float32); return np.array(Image.fromarray(a).resize(((w//gx+3)*gx,(h//gy+3)*gy),Image.BICUBIC))[:h,:w]
def 存(名,F,at,目录=O,**k):
    """一串同样大的 RGBA → 横排格子图。返回的那条和 sand_jing.json 的 wide 一样写法"""
    F=np.array(F); ys,xs=np.where(F[...,3].any(0)); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; F=F[:,y0:y1,x0:x1]; 目录.mkdir(parents=True,exist_ok=True)
    Image.fromarray(np.concatenate(list(F),1)).save(目录/f'{名}.png',optimize=True); return dict(layer=k.pop('layer',名),pic=f'{名}.png',at=[int(at[0]+x0),int(at[1]+y0)],size=[int(x1-x0),int(y1-y0)],cells=len(F),**k)

def 汽(n,N,H,W,源,命=1.02,粗=1.):
    """细热气的浓淡（0～1 多），一圈 N 格、每格 0.1 秒，头尾接得上。源 = (x, y, 从哪一拧开始, 多重, 往哪边偏)：
    口子上最浓，往上变宽，拧一下从中间破成三缕，再一段段断掉。照茶壶那缕来的，个头小"""
    Z=3; YY,XX=np.mgrid[0:H*Z,0:W*Z]/Z+.17; 粒=np.random.RandomState(21).rand(3,40); 圈=N*.1; D=np.zeros(XX.shape)
    for x0,y0,相,重,偏 in 源:
        for s in np.arange(0,圈,.02):
            股=.62+.36*np.sin(2*np.pi*s/圈+相)+.18*np.sin(4*np.pi*s/圈+相*2)
            for 几 in range(3):
                老=n*.1-s+圈*几
                if not 0<=老<命: continue
                k=老/命; 高=2.5*(1-np.exp(-老/.12))+12.*老; 中=x0+偏*老**1.2*1.6+(.1+1.7*老)*np.sin(2*np.pi*s/(圈/2)-2.2*老+相); 开=np.clip((老-.34)/.5,0,1)
                for j in range(3):
                    x=中+(j-1)*3.0*开*重+开*1.1*np.sin(2*np.pi*(s/圈*2+j*.37)+2.6*老); y=y0-高+(-1.,1.4,-2.)[j]*开; w_=(.42+.95*min(老,.5)*(1-.5*开))*粗
                    断=1-np.clip((老-.48)/.4,0,1)*(粒[j,int(s/圈*20)%20]*1.6); q=重*股*max(断,0)*(1-k)**.7*(1+1.2*np.exp(-老/.15))*(1,.9,.75)[j]/(3-2*开); D+=q*np.exp(-((XX-x)**2+(YY-y)**2)/(2*w_*w_))/(.5+w_)*.62
    return D.reshape(H,Z,W,Z).mean((1,3))
