"""拼一屏的台子：借 sand-key 的 拼屏.py，把旧房子和斜瓦小房子拿掉，换成这里画的。只在内存里换，不写它的文件，也不碰 cloud_steam。
  show(px, py, 换={路径里的一段: 图或 None}, 屋={房子id: (图, 世界x, 世界y)})  → 480×270×3
换：路径里含这一段的图换成给的（左上角不变），None 就是拿掉。屋：整栋外面那张，画在前墙那一层，大小随便。"""
import sys; from pathlib import Path
sys.dont_write_bytecode=True; TT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(TT/'把关'))
import 拼屏 as K, numpy as np; from PIL import Image
P=K.P; D=K.D; _pic=P.pic; SWAP={}; HOUSE={}; HID={h['id']:h for b in P.B.values() for h in b['w'].get('houses',[])}; AT={k:tuple(h['at']) for k,h in HID.items()}; BLK={h['id']:b for b in P.B.values() for h in b['w'].get('houses',[])}
def im_(a): return a if a is None or isinstance(a,Image.Image) else Image.fromarray(np.asarray(a,np.uint8))
def pic(p):
    s=str(p)
    if '/houses/' in s:
        k=s.split('/houses/')[1].split('/')
        if k[0] in HOUSE: r=HOUSE[k[0]][0] if k[1]=='前墙.png' else None; r is not None and K.KEY.__setitem__(id(r),('房子',True,p)); return r
    hit=[k for k in SWAP if k in s]
    if hit: r=SWAP[max(hit,key=len)]; r is not None and K.KEY.__setitem__(id(r),('房子',True,p)); return r
    return _pic(p)
P.pic=pic
def show(px,py,换={},屋={},deep=14,me=True):
    SWAP.clear(); HOUSE.clear(); SWAP.update({k:im_(v) for k,v in 换.items()})
    for k,v in AT.items(): HID[k]['at']=list(v)
    for k,(a,x,y) in 屋.items(): HOUSE[k]=(im_(a),); b=BLK[k]; HID[k]['at']=[x-b['x'],y-b['y']]
    a,m,o=K.shot(px,py,'露天',deep); return a,m
# ------------------------------------------------------------------ 还没换光的地和小东西，在内存里先按定稿的光换好
rgb2lab,lab2rgb,lch,ramp,noise,fbm,line1,curve,box,clean,tone,shift=D.rgb2lab,D.lab2rgb,D.lch,D.ramp,D.noise,D.fbm,D.line1,D.curve,D.box,D.clean,D.tone,D.shift
from 光 import backlit,through,clay,bands,hazy,table,RIM,RIM2,GLOW,AIR
def blank(w,h): l=D.Lay(0); l.w=w; l.h=h; l.a=np.zeros((h,w,4),np.uint8); l.grid=lambda: np.meshgrid(np.arange(w)+0.,np.arange(h)+0.); return l
def plants(a): l=rgb2lab(a[...,:3]); return (a[...,3]>127)&(box(((l[...,1]<.004)&(l[...,2]>.022))*1.,2)>.42)
_g={}
import hashlib,os; CA=Path(os.environ.get('SAND_CACHE','/private/tmp/claude-501/s/354248158221/scratchpad/光缓存')); CA.mkdir(parents=True,exist_ok=True)
def keep(f):
    def g(p):
        if p in _g: return _g[p]
        q=CA/(hashlib.md5((str(p)+str(os.path.getmtime(p) if os.path.exists(p) else 0)+VER).encode()).hexdigest()+'.png')
        if q.exists(): _g[p]=Image.open(q).convert('RGBA'); return _g[p]
        r=f(p); z=q.with_suffix(f'.{os.getpid()}.png'); r is not None and (r.save(z),os.replace(z,q)); _g[p]=r; return r
    return g
VER='11'
@keep
def ground(p):
    """槐树下那块的 cliff、upper、lower、main。上街崖面背着太阳，往下更暗；下街的地在影子里。"""
    if p in _g: return _g[p]
    a=np.array(_pic(p)); n=Path(p).stem; h,w=a.shape[:2]; m=a[...,3]>127; l=blank(w,h); X,Y=l.grid(); L=rgb2lab(a[...,:3])[...,0]; gr=plants(a)&m
    if n in('cliff','upper'):
        d=np.clip(Y-180,0,400); v=.45+(L-.64)*1.9-np.clip(d,0,60)*.0030+np.clip((d-46)/70,0,1)*.24+(fbm(w,h,90,26,77)-.5)*.16+np.where(Y>425,.14,0)+(fbm(w,h,34,6,71)-.5)*.13; clay(l,m,v,bands(l,58,(4,12),3.,big=1.4),.0,.90,.18,2)
        if n=='upper' or True:                                  # 街沿：太阳擦着路面过来
            top=m&~shift(m,0,1,False)&(np.abs(Y-180)<8); nn=line1(w,16,19)[None]; l.put(top,D.G[16]); t2=shift(top,0,1,False)&m; l.put(t2&(nn>.40),D.G[14])
    elif n=='main':
        d=Y-398; v=.565+(L-.60)*1.5-np.clip(d,0,60)*.0014+(fbm(w,h,40,5,33)-.5)*.10+np.where(np.abs(d)<3,.07,0); i=clean(tone(np.clip(v,0,.93),19),1,m); l.idx(m,i,D.G)
    else: l.a=backlit(a,h+30,bounce=.55,soft=True,base=.165)
    if n!='lower' and gr.any(): q=np.where(gr[...,None],a,0).astype(np.uint8); b=backlit(q,h+40,bounce=.3,soft=True,base=.12); k=b[...,3]>0; l.a[k]=b[k]
    l.a[~m]=0; _g[p]=Image.fromarray(l.a); return _g[p]
@keep
def thing(p):
    """小东西：布透光，别的逆光。"""
    if p in _g: return _g[p]
    t=_pic(p)
    if t is None: return None
    a=np.array(t); n=Path(p).stem; cloth=any(k in n for k in('晾_','染布','布幌','晾面','旗'))
    _g[p]=Image.fromarray(through(a) if cloth else backlit(np.where(a[...,3:]>200,a,0).astype(np.uint8),a.shape[0],bounce=1.2,soft=plants(a).mean()>.12*(a[...,3]>127).mean(),base=.13)); return _g[p]
@keep
def dark(p):
    """最前面的大缸和草：几乎全暗，上沿一道暗红的边。"""
    a=np.array(_pic(p)); m=a[...,3]>127; L=rgb2lab(a[...,:3])[...,0]; h,w=m.shape; o=np.zeros_like(a); Y=np.arange(h)[:,None]/h; i=clean(tone(np.clip(.40+(L-np.median(L[m]))*1.6-.16*np.clip(Y*1.6-.5,0,1)+(fbm(w,h,16,9,5)-.5)*.10,.10,.54),19),1,m); o[m,:3]=D.G[i[m]]; e=m&~shift(m,0,1,False)&~(~shift(m,0,-3,False)); o[e,:3]=D.G[9]; o[m,3]=255; return Image.fromarray(o)
_old=pic
def pic(p):
    if any(k in str(p) for k in SWAP) or '/houses/' in str(p): return _old(p)
    s=str(p); t=_pic(p)
    if t is None or '背景' in s: return t
    if K.KEY.get(id(t),('',False,p))[1] and not '最前_' in s: return t           # 主人已经换过光的，原样用
    if 'sand_huaishu' in s or '槐树下' in s:
        if Path(s).stem in('cliff','upper','lower','main'): r=ground(p); K.KEY[id(r)]=('地面',True,p); return r
        if Path(s).stem=='front' : return None
    if '最前_' in s: r=dark(p); K.KEY[id(r)]=('房子',True,p); return r
    q=K.KEY.get(id(t),('',False,p))
    if not q[1] and ('/props/' in s or '小东西' in s or '小物件' in s or '/件/' in s or '/_层/' in s): r=thing(p); K.KEY[id(r)]=(K.owner(p),True,p); return r
    return t
P.pic=pic
