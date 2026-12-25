"""每间三格：她站在门外、门正化开、她站在门里，世界位置钉死，看门窗、天、人和脚跳不跳。屋里的光和窗外的天用 街影/屋里三段.py 算，是真的那个时辰。不开 Godot。
python3 -B -W ignore 门里门外.py 出夹 [--早上|--傍晚] [--新] [块/屋 …]     一间存一张 屋_段.png（三格并排，原大）和 数.jsonl（脚、门洞、镜头）。不写屋名 = 全部
--新 = 把 待审/门里门外/areas/ 的 贴片_室内 / 贴片_前墙 / 贴片_屋身 叠上去再拍"""
import sys,json; from pathlib import Path; A=sys.argv[1:]; 出=Path(A[0]).resolve(); 段='morning' if '--早上' in A else 'evening' if '--傍晚' in A else 'noon'; H=Path(__file__).resolve().parent; 审=H.parents[2]/'art/sand_town/沙漠房子/待审/门里门外/areas'
sys.argv=['x',str(出)]+[a for a in A if a in ('--早上','--傍晚')]; sys.path[:0]=[str(H),str(H.parent/'街影')]
import 进出门 as D; L=D.L; import numpy as np; from PIL import Image; import 屋里三段 as R
def 图(k,f): return L.R/f'art/newlook/areas/{k.replace("/","/houses/")}/{f}.png'
if '--新' in A:
    for q in 审.glob('*/houses/*/贴片_*.png'):
        p=L.R/'art/newlook/areas'/q.relative_to(审).parent/q.name[3:]; b=Image.open(p).convert('RGBA'); b.alpha_composite(Image.open(q).convert('RGBA'))
        for r in (p,p.relative_to(L.R)): L._pics[str(r)]=b
_真={}; _藏=set()
def 备(h):
    """屋里那张换成算好光的；屋里的小件它已经画进去了，原来的就不再画"""
    k=h['key']; p=图(k,'室内'); t=L.pic(str(p)).convert('RGBA'); 键=(t.size,hash(t.tobytes()))
    if 段!='noon' and 键 not in _真:
        o=R.屋(k,段,np.array(t).astype(float) if '--新' in A else None,带灯=False); a=np.array(t); a=np.dstack([o,a[...,3]]); _真[键]=Image.fromarray(a.astype(np.uint8))
        _藏.update((h['at'][0]+dx,h['at'][1]+dy) for _,(dx,dy) in R.小件(k)) if k in R.T else None
_t=L.town
def 镇(deep):
    新=deep not in L._town; m=_t(deep)
    if 新:
        w=m.world
        def 天(t,x,y,*a):
            if (x,y) in _藏: return Image.new('RGBA',t.size)
            return _真.get((t.size,hash(t.tobytes()))) or w(t,x,y,*a)
        m.world=天
    return m
L.town=镇
def 拍(k,n=0):
    h=L.house(k,n); 备(h); go=L.Go(h,wait=1.6,out=.2); W=300; 高=200; x=int(round(h['x'])); r=h['rooms']; 左=min(max(x-W//2,int(min(q[0] for q in r))-30),x-40); 左=max(左,x-W+40); 上=int(h['y'])+14-高; P=Image.new('RGB',(W*3+8,高),'white'); 记=[]
    for i,t in enumerate((-9.,.42,1.58)):
        q=L.at(go,t); im,cam=D.格(h,q); im=im.convert('RGB'); P.paste(im.crop((左-cam[0],上-cam[1],左-cam[0]+W,上-cam[1]+高)),(i*(W+4),0)); b=q['body']; a=L.draw_her(q); ys,xs=np.nonzero(a[...,3]>127); 记.append(dict(t=t,脚x=round(float(b.px),1),脚底=int(ys.max()+int(b.py)-100),镜=cam,洞=q['hole'],开=round(q['open'],2)))
    P.save(出/f"{k.replace('/','_')}{'东' if n else ''}_{段}.png"); (出/'数.jsonl').open('a').write(json.dumps(dict(k=k,n=n,名=h['name'],段=段,左上=[左,上],门=h['hole'],屋=h['at'],格=记),ensure_ascii=False)+'\n'); print(h['name'],[(g['脚x'],g['脚底']) for g in 记],flush=True)
if __name__=='__main__':
    出.mkdir(parents=True,exist_ok=True)
    for k in [a for a in A[1:] if '/' in a] or list(L.BOOK['houses']):
        for n in range(len(L.BOOK['houses'][k]['doors'])): 拍(k,n)
