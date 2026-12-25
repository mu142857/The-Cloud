"""每间三格：她站在门外、门正化开、她站在门里，世界位置钉死，看门窗、天、人和脚跳不跳。屋里的光和窗外的天用 街影/屋里三段.py 算，是真的那个时辰。不开 Godot。
python3 -B -W ignore 门里门外.py 出夹 [--早上|--傍晚] [--新] [块/屋 …]     一间存一张 屋_段.png（三格并排，原大）和 数.jsonl（脚、门洞、镜头）。不写屋名 = 全部
--新 = 把 待审/门里门外/areas/ 的 贴片_室内 / 贴片_前墙 / 贴片_屋身 叠上去、照 挖_前墙 挖透再拍；再加 --样 = 糖铺屋里那团金光也叠上（光归 sand-air）"""
import sys,json; from pathlib import Path; A=sys.argv[1:]; 出=Path(A[0]).resolve(); 段='morning' if '--早上' in A else 'evening' if '--傍晚' in A else 'noon'; H=Path(__file__).resolve().parent; 审=H.parents[2]/'art/sand_town/沙漠房子/待审/门里门外/areas'
sys.argv=['x',str(出)]+[a for a in A if a in ('--早上','--傍晚')]; sys.path[:0]=[str(H),str(H.parent/'街影')]
import 进出门 as D; L=D.L; import numpy as np; from PIL import Image; import 屋里三段 as R
def 图(k,f): return L.R/f'art/newlook/areas/{k.replace("/","/houses/")}/{f}.png'
if '--新' in A:
    for q in 审.glob('*/houses/*/贴片_*.png'):
        if q.stem=='贴片_无光': continue      # 贴在 shafts 上的，见下面
        p=L.R/'art/newlook/areas'/q.relative_to(审).parent/q.name[3:]; b=Image.open(p).convert('RGBA'); b.alpha_composite(Image.open(q).convert('RGBA'))
        if '--样' in A and q.name=='贴片_前墙.png' and (样:=q.with_name('样_金光_室内.png')).exists():      # 光还没做，先看个样子。糖铺灶边那圈亮墙是「糖铺炉火」自己画的，十六格都叠
            光=np.array(Image.open(样).convert('RGBA'))
            for 名,角 in (('糖铺炉火',(13,57)),('糖铺炉火_晚',(8,43))):
                p2=L.R/f'art/jing/新/火/{名}.png'; e=np.array(Image.open(p2).convert('RGBA')); w,h_=(144,71) if 名=='糖铺炉火' else (161,85)
                for oy in range(0,e.shape[0],h_):
                    for ox in range(0,e.shape[1],w): c=e[oy:oy+h_,ox:ox+w]; s=光[角[1]:角[1]+c.shape[0],角[0]:角[0]+c.shape[1]]; d=c[:s.shape[0],:s.shape[1]]; k=(s[...,3]>0)&(d[...,3]>0); y,x=np.mgrid[:d.shape[0],:d.shape[1]]; 远=np.hypot((x+角[0]-95)/23.,(y+角[1]-103)/15.5); 灶=(y+角[1]>=103)&(x+角[0]<107); g=np.floor(np.clip(1.8-远,0,.8)/.2+.5)*.07*~灶; f=d[...,:3]*(1+g[...,None]*np.array([1.3,1.,.6])); f[k]=s[k][:,:3]; d[...,:3]=np.clip(f,0,255)
                for r in (p2,p2.relative_to(L.R)): L._pics[str(r)]=Image.fromarray(e)
        if (挖:=q.with_name('挖_'+q.name[3:])).exists(): e=np.array(b); e[np.array(Image.open(挖).convert('RGBA'))[...,3]>0]=0; b=Image.fromarray(e)      # 挖透的口子，后头就是屋里
        for r in (p,p.relative_to(L.R)): L._pics[str(r)]=b
    无=出/'_无光'; 无.mkdir(parents=True,exist_ok=True)
    for q in (L.R/R.无光).glob('*.png'):
        b=Image.open(q).convert('RGBA'); 块,屋_=q.stem.rsplit('_',1); 贴=审/块/'houses'/屋_/'贴片_无光.png'
        if 贴.exists(): e=np.array(b); f=np.array(Image.open(贴).convert('RGBA')); g=f[...,3]>0; e[g,:3]=f[g,:3]; b=Image.fromarray(e)      # A 记着哪里是窗洞，不动
        b.save(无/q.name)
    R.无光=无
_真={}; _藏=set()
柱=('sand_ji_x4/cha',)      # 晌午也按没有光柱的那张算，不用画死在 室内.png 上的那条
透={'cha':(.62,.5,.44)}      # 挖透的口子后头的人：门关着压到这么暗，和 indoor.gd 的 THROUGH 一样
def 备(h):
    """屋里那张换成算好光的；屋里的小件它已经画进去了，原来的就不再画"""
    k=h['key']; p=图(k,'室内'); t=L.pic(str(p)).convert('RGBA'); 键=(t.size,hash(t.tobytes()))
    if (段!='noon' or k in 柱) and 键 not in _真:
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
        m.world=天; w2=m.person
        def 人(s):
            if '--新' in A and s.get('who')=='sand_teller' and s.get('house')=='cha': s=s|{'at':206}      # 往左 24 格，扇子不被拱柱挡住
            t,x,y=w2(s); h,q=D.此
            if '--新' not in A or s.get('house') not in 透 or h is None: return t,x,y
            f=np.array(透[s['house']]); a=np.array(t.convert('RGBA')).astype(float); 开=1-min(max(float(L.at_shown(q)) if hasattr(L,'at_shown') else D.sm(0,1,q['open']),0),1); a[...,:3]*=1-(1-f)*开; return Image.fromarray(a.round().astype(np.uint8)),x,y
        m.person=人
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
