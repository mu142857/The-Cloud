"""砂岩星球新角色的画图小工具（12-24）。
轮廓全部由手放的点连成弯的线，再落到 1 倍像素上；不用圆、矩形、梯形拼身体。
明暗两步：vol() 先按左上来的光分出几档大面，再用 cut() 手放一块块亮面暗面压上去。不描边，不半透明。
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
SS = 8

def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def parse(s):
    out = []
    for t in s.split():
        corner = t.endswith('!'); t = t.rstrip('!')
        v = [float(a) for a in t.split(',')]
        out.append((v, corner))
    return out

def curve(s, closed=True, n=10):
    """经过每个点的弯线；点后面加 ! 就是一个硬角。"""
    P = parse(s) if isinstance(s, str) else s
    pts = [np.array(p) for p, _ in P]; cor = [c for _, c in P]; N = len(pts); out = []
    segs = N if closed else N - 1
    for i in range(segs):
        p1, p2 = pts[i], pts[(i+1) % N]
        p0 = pts[i-1] if (closed or i > 0) else p1
        p3 = pts[(i+2) % N] if (closed or i+2 < N) else p2
        m1 = (p2-p0)*.5; m2 = (p3-p1)*.5
        if cor[i]: m1 = (p2-p1)*.6
        if cor[(i+1) % N]: m2 = (p2-p1)*.6
        L = np.linalg.norm((p2-p1)[:2])
        for m in (m1, m2):
            k = np.linalg.norm(m[:2])
            if k > 1.4*L and k > 0: m *= 1.4*L/k
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b = t*t, t*t*t
            out.append((2*b-3*a+1)*p1+(b-2*a+t)*m1+(-2*b+3*a)*p2+(b-a)*m2)
    if not closed: out.append(pts[-1])
    return np.array(out)

def _down(im, w, h):
    a = np.asarray(im, float).reshape(h, SS, w, SS).mean((1, 3)); return a >= 127

class S:
    def __init__(s, w=96, h=80, dx=0, dy=0):
        s.w, s.h = w, h; s.rgb = np.zeros((h, w, 3), np.uint8); s.a = np.zeros((h, w), bool); s.dx, s.dy = dx, dy
    # ---- 形
    def blob(s, pts, dx=0, dy=0):
        c = curve(pts); im = Image.new('L', (s.w*SS, s.h*SS), 0)
        ImageDraw.Draw(im).polygon([((x+dx+s.dx+.5)*SS, (y+dy+s.dy+.5)*SS) for x, y in c[:, :2]], fill=255)
        return _down(im, s.w, s.h)
    def limb(s, pts, dx=0, dy=0):
        """一条会变粗细的弯线：每个点 x,y,半宽"""
        c = curve(pts, False, 16); im = Image.new('L', (s.w*SS, s.h*SS), 0); d = ImageDraw.Draw(im)
        for x, y, r in c:
            x = (x+dx+s.dx+.5)*SS; y = (y+dy+s.dy+.5)*SS; r = max(r-.12, .5)*SS
            d.ellipse([x-r, y-r, x+r, y+r], fill=255)
        return _down(im, s.w, s.h)
    # ---- 色
    def fill(s, m, col):
        s.rgb[m] = hexc(col); s.a |= m; return m
    def cut(s, m, pts, col, dx=0, dy=0):
        """只在 m 里面压一块颜色"""
        k = (s.blob(pts, dx, dy) if isinstance(pts, str) else pts) & m
        s.rgb[k] = hexc(col); s.a |= k; return k
    def line(s, m, pts, col, dx=0, dy=0):
        """1 格宽的实线，每一格都挨着，只画在 m 里；m=None 就随便画"""
        c = curve(pts, False, 120); k = np.zeros((s.h, s.w), bool)
        for x, y in c[:, :2]:
            X, Y = int(round(x+dx+s.dx)), int(round(y+dy+s.dy))
            if 0 <= X < s.w and 0 <= Y < s.h: k[Y, X] = True
        if m is not None: k &= m
        s.rgb[k] = hexc(col); s.a |= k; return k
    def vol(s, m, ramp, light=(-.55, -.75), round_=6., lift=0., bias=0., bounce=None, clean=5):
        """按左上的光分大面。ramp 暗到亮。round_ 越大越鼓。"""
        d = ndi.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
        h = np.sqrt(np.clip(1-(1-np.clip(d/round_, 0, 1))**2, 0, 1))*round_
        h = ndi.gaussian_filter(h, 1.1)
        gy, gx = np.gradient(h); nz = 1/np.sqrt(gx**2+gy**2+1); nx = -gx*nz; ny = -gy*nz
        L = np.array([light[0], light[1], .62]); L /= np.linalg.norm(L)
        v = nx*L[0]+ny*L[1]+nz*L[2]+bias
        if lift:
            ys = np.where(m.any(1))[0]; t = (np.arange(s.h)-ys[0])/max(1, ys[-1]-ys[0]); v = v+lift*(.5-t)[:, None]
        n = len(ramp); q = np.clip(((v+.05)/1.05*n).astype(int), 0, n-1)
        # 把零碎的小块并到旁边去
        for _ in range(2):
            for lv in range(n):
                lab, k = ndi.label((q == lv) & m)
                if not k: continue
                sz = ndi.sum(np.ones_like(lab), lab, range(1, k+1))
                for i, z in enumerate(sz, 1):
                    if z < clean:
                        r = lab == i; e = ndi.binary_dilation(r) & m & ~r
                        if e.any(): q[r] = np.bincount(q[e]).argmax()
        for lv in range(n): s.rgb[m & (q == lv)] = hexc(ramp[lv])
        if bounce: s.rgb[m & (ny > .42) & (d < 3.2) & (q <= n//2)] = hexc(bounce)
        s.a |= m; return m
    def joint(s, P, R, sh=None, bias=0., k=None, cap=1, bone=1., fold=1, R2=None, upto=.9):
        """一条有关节的胳膊或腿（12-30 起代替 limb+vol 画胳膊）。P = [(x, y, 半宽), …]，k = 肘或膝是第几个点（不给就挑弯得最厉害的）。
        肩：不留圆头，贴着身子的那一头压扁、不镶深边，看着是从身子里长出来的；上臂先鼓后收。
        肘：外侧顶出一个骨点，亮一格；里侧挤一两道褶，越往外越浅。小臂靠肘三分之一处最粗，腕子最细。
        明暗：顺着圆柱走，朝光那边亮、背光那边只在下沿压一道最深的，不再一半亮一半黑。"""
        P = [np.array(q, float)+(s.dx, s.dy, 0) for q in P]; U = lambda a: a/max(np.hypot(*a), .1); N = len(P); n = len(R)
        turn = lambda i: np.degrees(np.arccos(np.clip(U(P[i][:2]-P[i-1][:2])@U(P[i+1][:2]-P[i][:2]), -1, 1)))
        if k is None: k = max(range(1, N-1), key=turn)
        A, E, H = P[0], P[k], P[-1]; w, u = U(E[:2]-A[:2]), U(H[:2]-E[:2]); bend = np.degrees(np.arccos(np.clip(w@u, -1, 1)))
        o = U(w-u) if bend > 12 else np.array([w[1], -w[0]])*(1 if w[1] > 0 else -1)*-1.     # 肘朝哪边顶
        c = curve([(q, False) for q in P], False, max(14, int(2.5*max(np.hypot(*(b[:2]-a[:2])) for a, b in zip(P, P[1:]))))); d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]; ie = np.hypot(c[:, 0]-E[0], c[:, 1]-E[1]).argmin()
        T = np.where(np.arange(len(c)) <= ie, d_/max(d_[ie], .1), 1+(d_-d_[ie])/max(d_[-1]-d_[ie], .1)); r = c[:, 2]-.1
        g = lambda m, z: np.exp(-((T-m)/z)**2); r = r*(1+.07*g(.35, .25)-.10*g(.86, .12)+.08*g(1.3, .2)-.12*g(1.9, .16)); r = np.maximum(r, .55)
        Y, X = np.mgrid[0:s.h, 0:s.w]; D = np.hypot(X[..., None]-c[:, 0], Y[..., None]-c[:, 1])-r; i = D.argmin(-1); D = np.take_along_axis(D, i[..., None], -1)[..., 0]
        m = D <= 0; back = -((X-A[0])*w[0]+(Y-A[1])*w[1])                                     # 肩头往身子里那一侧：按压扁一半的椭圆收
        if cap: side = (X-A[0])*-w[1]+(Y-A[1])*w[0]; m &= ~((back > 0) & (T[i] < .3) & ((back/.62)**2+side**2 > r[0]**2))
        dx, dy = (X-c[i, 0])/r[i], (Y-c[i, 1])/r[i]; nz = np.sqrt(np.clip(1-dx*dx-dy*dy, 0, 1)); q = dx*.57-dy*.82
        if bone and bend > 25:
            z = np.clip((bend-25)/50, .35, 1)*bone; b = E[:2]+o*(E[2]*.42+.55*z); rb = max(E[2]*.66, .9); mb = np.hypot(X-b[0], Y-b[1]) <= rb; q = np.where(mb & ~m, (X-b[0])/rb*.57-(Y-b[1])/rb*.82, q); nz = np.where(mb & ~m, .5, nz); m = m | mb
        t = T[i]; v = .27+.47*q+.32*nz+bias+.05*np.exp(-((t-.4)/.3)**2)+.05*np.exp(-((t-1.3)/.3)**2)-.07*np.exp(-((t-1.95)/.12)**2)
        inn = -((X-E[0])*o[0]+(Y-E[1])*o[1])/max(E[2], .5); v = v-.10*np.clip(inn, 0, 1)*np.exp(-((t-1)/.22)**2)
        if cap: f = np.clip((.34-t)/.34, 0, 1); v = v*(1-f*.6)+(.52+bias)*f*.6                    # 肩头那段往身子的中间色靠
        lv = np.clip((v*n).astype(int), 1 if n > 2 else 0, n-1); low = m & (nz < .62) & (q < -.38) & (t > .3); lv[low] = 0
        if sh: K = (np.roll(m, 1, 0) | np.roll(np.roll(m, 1, 0), -1, 1)) & s.a & ~m & (T[i] > .35); s.rgb[K] = hexc(sh)
        for j in range(n): s.rgb[m & (lv == j)] = hexc(R[j])
        if R2 is not None:                                                                     # 上臂另一种料子（袖子、毛）：到肘上头为止，口上压一圈深的
            e = upto+.05*np.sin(X*2.1+Y*1.3); up = m & (t < e); l2 = np.clip((v*len(R2)).astype(int), 0, len(R2)-1)
            for j in range(len(R2)): s.rgb[up & (l2 == j)] = hexc(R2[j])
            s.rgb[m & (t >= e) & (t < e+1.1/max(d_[ie], 1))] = hexc(R[0])
        s.a |= m; s.jn = m if getattr(s, 'jn', None) is None else s.jn | m; at = lambda a, e: f'{E[0]-s.dx+o[0]*a+e[0]:.2f},{E[1]-s.dy+o[1]*a+e[1]:.2f}'; rr = E[2]
        if bone and bend > 25:
            x, y = np.round(E[:2]+o*(rr*.62+.3*z)+(.25, -.35)).astype(int)
            if 0 <= x < s.w and 0 <= y < s.h and m[y, x]: s.rgb[y, x] = hexc(R[min(lv[y, x]+1, n-1)])
        if fold and bend > 30:
            a_ = U(u-w); s.line(m, f'{at(-rr*1.05, (0, 0))} {at(-rr*.1, a_*0)}', R[0] if n < 5 else R[1])
            if rr > 2.2 and bend > 55: h_ = u*rr*.75; s.line(m, f'{at(-rr*.95, h_)} {at(-rr*.35, h_*1.1)}', R[1] if n < 5 else R[2])
        return m
    def px(s, x, y, rows, pal, dx=0, dy=0):
        """一格一格写：空格和 . 不动，- 擦掉"""
        for j, r in enumerate(rows.strip('\n').split('/')):
            for i, ch in enumerate(r):
                X, Y = int(x+i+dx+s.dx), int(y+j+dy+s.dy)
                if ch in ' .' or not (0 <= X < s.w and 0 <= Y < s.h): continue
                if ch == '-': s.a[Y, X] = False
                else: s.rgb[Y, X] = hexc(pal[ch]); s.a[Y, X] = True
    def cast(s, m, col, dx=0, dy=1):
        """m 压在别的东西上，先在底下留一道影子"""
        k = np.roll(np.roll(m, dy, 0), dx, 1) & s.a & ~m; s.rgb[k] = hexc(col)
    def erase(s, m): s.a &= ~m
    def under(s, o):
        """把 o 垫在自己后面"""
        k = o.a & ~s.a; s.rgb[k] = o.rgb[k]; s.a |= k
    def over(s, o): s.rgb[o.a] = o.rgb[o.a]; s.a |= o.a
    def tidy(s):
        """擦掉单独飘着的一格，补上被四面围住的一格洞"""
        nb = ndi.convolve(s.a.astype(int), np.ones((3, 3), int), mode='constant')-s.a
        s.a &= ~(s.a & (nb <= 1))
        n4 = ndi.convolve(s.a.astype(int), np.array([[0,1,0],[1,0,1],[0,1,0]]), mode='constant')
        for y, x in zip(*np.where(~s.a & (n4 == 4))): s.rgb[y, x] = s.rgb[y, x-1]; s.a[y, x] = True
        return s
    def im(s): return Image.fromarray(np.dstack([np.where(s.a[..., None], s.rgb, 0), s.a*255]).astype(np.uint8))

def ramp(h, C, Ls, dh=0):
    """OKLCH 色阶：h 色相，C 彩度（可以是一串），Ls 从暗到亮；dh = 从暗到亮色相转多少"""
    out = []; n = len(Ls)
    for i, L in enumerate(Ls):
        c = C[i] if isinstance(C, (list, tuple)) else C
        H = np.radians(h+dh*(i/(n-1)-.5) if n > 1 else h); a, b = c*np.cos(H), c*np.sin(H)
        l = (L+.3963377774*a+.2158037573*b)**3; m = (L-.1055613458*a-.0638541728*b)**3; s = (L-.0894841775*a-1.291485548*b)**3
        r = [4.0767416621*l-3.3077115913*m+.2309699292*s, -1.2684380046*l+2.6097574011*m-.3413193965*s, -.0041960863*l-.7034186147*m+1.707614701*s]
        r = [12.92*x if x <= .0031308 else 1.055*max(x, 0)**(1/2.4)-.055 for x in r]
        out.append('#%02x%02x%02x' % tuple(int(round(min(max(x, 0), 1)*255)) for x in r))
    return out

import os
HERE = os.path.dirname(os.path.abspath(__file__)); CH = os.path.normpath(HERE+'/../../art/characters')
OUT = CH+'/_新设计'
def font(sz):
    from PIL import ImageFont
    for p in ('/System/Library/Fonts/Hiragino Sans GB.ttc', '/System/Library/Fonts/STHeiti Medium.ttc'):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
def ref(n):
    R = {'deer': ('deer/deer_idle.png', 0, 0, 53, 58), 'rat_chef': ('rat_chef/rat_chef.png', 0, 0, 31, 40), 'snake': ('snake/snake.png', 0, 0, 31, 50),
         'octo': ('octo/octo.png', 0, 0, 96, 80), 'rabbit': ('rabbit/rabbit.png', 0, 0, 44, 52), 'toucan': ('toucan/toucan.png', 0, 0, 27, 29)}[n]
    i = Image.open(CH+'/'+R[0]).convert('RGBA').crop((R[1], R[2], R[1]+R[3], R[2]+R[4])); return i.crop(i.getbbox())
def lineup(ims, scale=4, bg=(205, 165, 140), gap=8, ground=(150, 92, 84), pad=8, labels=None):
    ims = [i.crop(i.getbbox()) for i in ims]; H = max(i.height for i in ims)+pad*2+4; W = sum(i.width+gap for i in ims)+gap
    im = Image.new('RGBA', (W, H), bg+(255,)); ImageDraw.Draw(im).rectangle([0, H-pad, W, H], fill=ground); x = gap; xs = []
    for i in ims: im.alpha_composite(i, (x, H-pad-i.height)); xs.append((x+i.width/2)*scale); x += i.width+gap
    im = im.resize((W*scale, H*scale), 0)
    if labels:
        o = Image.new('RGBA', (im.width, im.height+34), (244, 236, 226, 255)); o.paste(im, (0, 0)); d = ImageDraw.Draw(o); f = font(20)
        for x, t in zip(xs, labels): d.text((x, im.height+17), t, fill=(70, 50, 50), font=f, anchor='mm')
        im = o
    return im
