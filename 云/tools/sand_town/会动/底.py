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
