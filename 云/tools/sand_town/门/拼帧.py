"""拼门的一串帧，别的脚本 from 拼帧 import *。只读 云/planets，不写。town(cam,open,eve) 返回没有主角的一屏；now(h,k) = 现在游戏里门开了 k 成"""
import sys, os, json, importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent; R=HERE.parents[3]/'云/planets'; OUT=HERE.parents[2]/'art/sand_town/门'; os.chdir(R)
sys.dont_write_bytecode=True; sys.path.insert(0,str(R/'tools')); sys.path.insert(0,str(HERE))
import numpy as np
from PIL import Image
ARGV=sys.argv
a=sys.argv; sys.argv=['x']
import fresh; sys.argv=a
from PIL import Image
def houses():
    out=[]
    for f in ('sand','sand_lg'):
        for b in json.load(open(f'data/maps/{f}.json'))['blocks']:
            w=fresh.walk(b['id'],True) if f=='sand' else json.load(open(f"art/areas/{b['id']}/walk.json"))
            for h in w.get('houses',[]):
                ds=h.get('doors') or [[h['enter'],h['rooms'][0][3]]]
                out.append(dict(key=b['id']+'/'+h['id'],b=b['id'],h=h['id'],name=h['name'],o=b['at'],at=h['at'],doors=ds,rooms=h['rooms'],inner=h.get('inner',False),dir=f"art/newlook/areas/{b['id']}/houses/{h['id']}/"))
    return out
def mod(n,argv):
    sys.argv=argv; s=importlib.util.spec_from_file_location(n+'_',R/f'tools/{n}.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.argv=ARGV; return m
G=mod('sun_shot',['x']); G.context()
_tm={}
def tmod(deep):
    if deep not in _tm:
        m=mod('town_map',['town_map.py','屏','2000','-1737' if deep else '199','--newlook']); m.J['wide']=[w for w in m.J['wide'] if w['over'][0]!='最前']
        o=Image.open; cache={}
        class I:                                   # 图只读一次
            def __getattr__(s,k): return getattr(Image,k)
            def open(s,p):
                p=str(p); cache.setdefault(p,None)
                if cache[p] is None: cache[p]=o(p); cache[p].load()
                return cache[p].copy()
        m.Image=I(); _tm[deep]=m
    return _tm[deep]
_sc={}
def town(cam,open_):
    k=(tuple(cam),open_)
    if k not in _sc:
        deep=cam[1]<-700; m=tmod(deep); m.SHOT=m.CAM=[int(cam[0]),int(cam[1])]
        im=m.whole(open_)
        if deep: im=m.veil(im,m.PART)
        x,y=cam[0]-m.X0,cam[1]-m.Y0; _sc[k]=im.crop((x,y,x+480,y+270)).convert('RGB')
    return _sc[k].copy()
OJ=json.loads(Path('art/octo/octo.json').read_text()); OI=Image.open('art/octo/octo.png').convert('RGBA')
def octo(im,x,y,cam,anim='idle',i=0,flip=False,mul=1.0):
    fw,fh=OJ['frame']; ax,ay=OJ['anchor']; f=OJ['anims'][anim]['frames']; f=f[i%len(f)]; c=OJ['cols']; t=OI.crop((f%c*fw,f//c*fh,f%c*fw+fw,f//c*fh+fh))
    if flip: t=t.transpose(Image.FLIP_LEFT_RIGHT); ax=fw-1-ax
    if mul!=1: a=np.array(t); a[...,:3]=np.minimum(a[...,:3]*np.array(mul),255); t=Image.fromarray(a)
    im=im.convert('RGBA'); c=Image.new('RGBA',im.size); c.paste(t,(int(x-ax-cam[0]),int(y-ay-cam[1]))); im.alpha_composite(c); return im.convert('RGB')
sm=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
SOFT={'sand_qu_x2/tao':.55,'sand_lg_an/quan':.6,'sand_yaopo/yao':.8}
def art(h,n):
    p=Path(h['dir']+n+'.png'); return Image.open(p).convert('RGBA') if p.exists() else None
def mask(h,cam,names):
    m=np.zeros((270,480),bool); ox,oy=h['o'][0]+h['at'][0]-cam[0],h['o'][1]+h['at'][1]-cam[1]
    for n in names:
        t=art(h,n)
        if t: a=Image.new('L',(480,270)); a.paste(t.getchannel('A'),(int(ox),int(oy))); m|=np.array(a)>0
    return m
def veil(h,cam,much,me=None):
    """屋外压暗的那张片（真的着色器），返回 270×480×3 的乘数"""
    if much<=0: return np.ones((270,480,3))
    o=[float(h['o'][0]+h['at'][0]),float(h['o'][1]+h['at'][1])]; t=h['dir']+'室内.png'; b=h['dir']+'屋身.png'; b=b if Path(b).exists() else h['dir']+'前墙.png'; s=Image.open(t).size
    un=dict(dark=[.27,.2,.155],much=float(much*SOFT.get(h['key'],1)),room_a=dict(tex=t),room_b=dict(tex=t),body_a=dict(tex=b),body_b=dict(tex=b),box_a=[*o,*map(float,s)],lit_a=1.,lit_b=0.,box_b=[0.]*4,me=dict(tex='art/octo/octo.png'),me_box=[0.]*4,me_from=[0.,0.],me_flip=0.)
    if me:
        x,y,anim,i,fl=me; fw,fh=OJ['frame']; ax,ay=OJ['anchor']; f=OJ['anims'][anim]['frames']; f=f[i%len(f)]; c=OJ['cols']; un.update(me_box=[float(x-(fw-1-ax if fl else ax)),float(y-ay),float(fw),float(fh)],me_from=[float(f%c*fw),float(f//c*fh)],me_flip=float(fl))
    G.frame(dict(cam=[float(c) for c in cam],items=[dict(z=0,at=[float(c) for c in cam],size=[480,270],m=dict(shader='res://planets/scripts/indoor.gdshader',add=False,un=un))])); return G.grab()/255.
def now(h,cam,k):
    a=np.array(town(cam,False)).astype(float); 
    if k<=0: return Image.fromarray(a.astype(np.uint8))
    b=np.array(town(cam,True)).astype(float); m=mask(h,cam,('前墙','前景'))[...,None]; w=sm(k); a=np.where(m,a*(1-w)+b*w,a); return Image.fromarray(a.round().astype(np.uint8))
def mul(im,v): return Image.fromarray((np.array(im)*v).round().astype(np.uint8))
