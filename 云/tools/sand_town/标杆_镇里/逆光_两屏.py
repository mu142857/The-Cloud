"""把两屏拼出来看：车马店、下街，和定稿的天拼在一起，旁边放换光前的。换光的规矩都在 逆光.py，这里只管拼。
逆光_两屏.py          出图到 art/sand_town/逆光/"""
import sys, hashlib; from pathlib import Path; from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); _o = Image.open; NAME = {}
def op(p, *a, **k):                                      # 记住每张图是从哪个文件来的
    im = _o(p, *a, **k); c = im.convert('RGBA'); NAME[(c.size, hashlib.md5(c.tobytes()).digest())] = str(p); return im
Image.open = op; import 镇里库 as ZL; from 逆光 import *
import 拼 as PI_
REC = []; T_ = ZL.T; put0 = T_.put
def rec(im, a, x, y):
    a = a.convert('RGBA'); n = NAME.get((a.size, hashlib.md5(a.tobytes()).digest()), '?'); o = (T_.X0, T_.Y0) if im.size == (ZL.GW, ZL.GH) else (0, 0)
    if im.size in ((T_.W, T_.H), (ZL.GW, ZL.GH)): REC.append((n, np.array(a), int(x) + o[0] - T_.X0, int(y) + o[1] - T_.Y0))
    return put0(im, a, x, y)
def record(): T_.put = rec; PI_.put = rec; ZL.P_ = lambda im, a, x, y: rec(im, a, int(x), int(y)); ZL.strip(); T_.put = put0; PI_.put = put0; ZL.P_ = lambda im, a, x, y: put0(im, a, int(x), int(y)); return REC
def on(q,cx,cy): n,a,x,y=q; return a[max(cy-y,0):max(cy-y+270,0),max(cx-x,0):max(cx-x+480,0),3].any()
def full(a,x,y,cx,cy): l=blank(480,270); l.paste(a,x-cx,y-cy); return l.a
def screen(cx,cy,back,ox,oy,front=None):
    sx=sunx(cx); O=np.zeros((270,480),bool); L=back(sx,cx); body=np.zeros((270,480,4),np.uint8)
    for n,a,x,y in Q:
        if not on((n,a,x,y),cx,cy): continue
        q=np.where(a[...,3:]>200,a,0).astype(np.uint8) if '墙根' in n else a
        # 只算屏幕里的一块，外面留 12 像素
        x0,x1=max(cx-24-x,0),min(cx+504-x,a.shape[1]); y0,y1=max(cy-24-y,0),min(cy+294-y,a.shape[0])      # 勾边要看头顶 16 格
        q=q[y0:y1,x0:x1]; X,Y=x+x0,y+y0
        k=np.zeros(q.shape[:2],bool); yy,xx=np.mgrid[:q.shape[0],:q.shape[1]]; sx_=xx+X-cx; sy_=yy+Y-cy-3; ok=(sx_>=0)&(sx_<480)&(sy_>=0)&(sy_<270); k[ok]=~O[sy_[ok],sx_[ok]]; k[~ok&(sy_<0)&(sx_>=0)&(sx_<480)]=~O[0,sx_[~ok&(sy_<0)&(sx_>=0)&(sx_<480)]]
        if not (q[...,3]>127).any(): continue
        r=convert(n,q,X,Y,k)
        if r is None: continue
        f=full(r,X,Y,cx,cy); body=np.where(f[...,3:]>0,f,body); O|=f[...,3]>0
    if ox is not None:
        z=((D.GX-ox-2)/34)**2+((D.GY-oy-1.5)/3.4)**2<1; body[z&(D.GY>=oy-1)&O,:3]=D.G[3]
    l=blank(480,270); l.a=body; L=L+[l]
    if front is not None: L.append(front(cx,cy))
    im=flat(D.finish(L,None,1.)); 
    if ox is not None: o=D.octo_lit(1 if ox<sx else -1); f=full(o,ox-48,oy-60,0,0); m=f[...,3]>0; 
    if ox is not None:
        if front is not None: m&=~(L[-1].a[...,3]>0)
        im[m]=f[m][:,:3]
    return im
def slow(n,cx,cy,sp,args,top=None,dust=0.):
    """top：本地 y，这以下是坡，换成夹层；dust：坡脚的尘土接住太阳，越往下越亮。"""
    l=blank(480,290); air=args[0]
    for a,x,y in ZL.layer_far(n): l.paste(np.array(a),round(x-2590-(cx-2590)*sp),y-cy+20)
    raw=l.a[20:].copy(); hz=hazy(l.a,*args)[20:]; l=blank(480,270); l.a=hz.copy(); m=raw[...,3]>0
    if not m.any(): return l
    Y=D.GY
    for x in range(480):                                   # 坡脚接到地面后头，不悬空
        c=np.flatnonzero(m[:,x])
        if len(c) and 150<c[-1]<230: raw[c[-1]:232,x]=raw[c[-1]-3,x]; m[c[-1]:232,x]=True; hz[c[-1]:232,x]=hz[c[-1]-3,x]; l.a[c[-1]:232,x]=hz[c[-1]-3,x]
    z=m&(Y>(-99 if top is None else top-cy)+(noise(480,1,30,9,5)[0][None]-.5)*8)&~(box((rgb2lab(raw[...,:3])[...,2]-rgb2lab(raw[...,:3])[...,1]*1.1>.028)*1.,1)>.5); t=blank(480,270); L=rgb2lab(raw[...,:3])[...,0]; mid=np.median(L[z]); q=.44+(L-mid)*1.5+(noise(480,270,60,14,8)-.5)*.14; b=bands(blank(480,300),77+int(sp*10),(7,18),4.)[:270]; clay(t,z,q,b,air,1.,.20,2); w=rgb2lab(t.a[...,:3])*.55+rgb2lab(hz[...,:3])*.45; l.a[z,:3]=lab2rgb(w)[z]      # 条纹收一半，别抢房子
    if dust: k=np.clip((Y-40+(fbm(480,270,90,16,9)-.5)*60)/165,0,1)**1.5*dust; k=np.floor(k*9)/9; A=rgb2lab(np.array(lch(.93,.062,70))[None])[0]; w=rgb2lab(l.a[...,:3]); l.a[m,:3]=lab2rgb(w*(1-k[...,None])+A*k[...,None])[m]
    l.a[m,3]=255; return l
def base(sx,mesas,crest,seed=12,v=.50):
    l=blank(480,270); l.a=D.sky(sx).a[:,int(D.SV*480):][:,:480].copy(); f=blank(480,270); GX,GY=D.GX,D.GY
    for x0,x1,top,sd in mesas: m,v_=mesa(f,x0,x1,186,top,sd,light=1 if (x0+x1)/2<sx else -1); clay(f,m,.52+(v_-.5)*.42,bands(f,sd+40,(3,8),2.),.46)
    m=GY>=184; f.idx(m,clean(tone(np.clip(.95-np.abs(GX-sx)/900+(noise(480,270,80,2.2,6)-.5)*.14,0,.99),6)),ramp([(.80,.06,45),(.87,.055,62),(.93,.045,78),(.975,.025,90)],6)); D.shimmer(f,140,200,2.,5)
    r=blank(480,270); c=curve(GX[0],crest)+(line1(480,20,9)-.5)*8; D.hills(r,c,seed,v,.30,.22,sx,(3.5,10),24,fold=4.); return [l,f,r]
def halo(sx): l=D.halo(sx); o=blank(480,270); o.add=True; o.a=l.a[:,int(D.SV*480):][:,:480].copy(); return o
def back_che(sx,cx=-975): return base(sx,((-120,64,156,21),(330,420,146,25)),[(-10,206),(60,204),(140,210),(300,212),(360,204),(400,190),(436,170),(462,158),(500,150)])+[slow('后二',cx,195,.6,(.42,.45,.60)),slow('后一',cx,195,.82,(.18,.55,.47)),halo(sx)]
def back_xia(sx,cx=-30): return base(sx,((-30,70,132,21),(96,190,152,25)),[(-10,176),(30,184),(70,196),(130,204),(200,208),(490,214)],14)+[slow('后二',cx,197,.6,(.42,.45,.60)),slow('后一',cx,197,.82,(.18,.55,.47),216,.95),halo(sx)]
def front(cx,cy):
    q=ZL.mload('最前_树下'); l=blank(480,270); a=np.array(q[0]); l.paste(front_(a,None),round(q[1]-2590-(cx-2590)*1.35),q[2]-cy); return l
SHOTS = dict(车马店=(-975, 195, back_che, 250, 212, None), 下街=(-30, 197, back_xia, 226, 204, front))
if __name__ == '__main__':
    from PIL import ImageDraw, ImageFont
    Q = record(); NEW.mkdir(parents=True, exist_ok=True); W = Image.new('RGB', (1960, 1210), (34, 22, 24)); d = ImageDraw.Draw(W); ft = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 26)
    for i, (k, v) in enumerate(SHOTS.items()):
        a = screen(*v); D.nums(k, a); save(a, NEW / f'{k}.png'); save(a, NEW / f'{k}_4倍.png', 4); cx, cy = v[:2]; b = ZL.view(ZL.strip(octo=[(cx + v[3], cy + v[4])]), cx, cy).convert('RGB'); b.save(NEW / f'{k}_换光前.png')
        for j, (t, q) in enumerate(((f'{k}　换光前', b), (f'{k}　逆光', Image.fromarray(a)))): x, y = 10 + j * 980, i * 600 + 8; d.text((x, y + 4), t, font=ft, fill=(240, 226, 206)); W.paste(q.resize((960, 540), 0), (x, y + 44))
    W.save(NEW / '对照.png')
    if '挪镜头' in sys.argv:
        P = [screen(-1080, 195, back_che, None, 0), screen(-860, 195, back_che, None, 0), screen(-120, 197, back_xia, None, 0, front), screen(100, 197, back_xia, None, 0, front)]; o = np.concatenate([np.concatenate(P[:2], 1), np.concatenate(P[2:], 1)], 0); save(o, sys.argv[-1], 2)
