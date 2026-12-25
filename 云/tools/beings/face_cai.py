"""菜嫂（卖菜的蛤蟆）的半身像 → 云/art/steal/新/caisao/（没人用，留着画法给 face_cui 借）。跟街上的小人是同一位：灰绿的疙瘩皮、半睁的黄眼睛、一张大嘴、
浅肚皮、背上搭一块土黄的布，头上倒扣一只菜篮子，插着一片菜叶。怀里那只菜篮是本2兔画的那只，一笔没改。python3 -B face_cai.py 出"""
import sys, inspect, math; from pathlib import Path; from face_kit import *; from face_han import POSE, REACH, grid, EYES, EY, TILT, EXPR, JAW
from face_chi import cloth, save
SKN = ramp(110, .046, [.23, .30, .37, .44, .51, .58, .65, .72, .80], -16); PAL = ramp(74, .034, [.36, .45, .53, .61, .69, .76, .83, .89], 16); STW = ramp(74, .058, [.25, .33, .41, .50, .59, .67, .75, .83], 24); OCH = ramp(68, .088, [.27, .34, .41, .48, .55, .62, .69, .76], 22)
LEF = ramp(134, .085, [.30, .38, .46, .54, .62, .70, .78], -24); TNG = ramp(20, .075, [.32, .41, .50, .59, .67, .74], 12); LIPC = ramp(24, .055, [.24, .31, .39, .48], 10); RIM = ['#c4b083', '#e6cf9c', '#fbe6bd']; INK, GAP = '#241a12', '#22100f'
LID = dict(open=3, half=5.4, closed=8, left=2.8, sus=3, you=.8); LIPS = '107,92.4 117,95 134,96.6 152,96 172,93.4 188,91.8 203,92.6'
def warts(c, W_):
    """疙瘩：(x, y, 半径)。鼓出来，根上一圈暗，大小不一"""
    z = np.zeros(c.U.shape); t = np.zeros(c.U.shape)
    for x, y, r in W_: d = np.hypot(c.U-x, (c.V-y)*1.1)/r; z = np.maximum(z, r*.95*np.sqrt(np.clip(1-d*d, 0, 1))); t = t+.55*(d < .7)-.8*np.exp(-((d-1.12)/.16)**2)
    return z, t
def spots(seed, n, box, lo=1.4, hi=3.4, gap=1.9, avoid=()):
    r = np.random.default_rng(seed); O = []
    for _ in range(n*30):
        x, y, w = r.uniform(box[0], box[2]), r.uniform(box[1], box[3]), lo+(hi-lo)*r.uniform()**2.2
        if all(np.hypot(x-a, y-b) > (w+c_)*gap*.8 for a, b, c_ in O) and all(np.hypot((x-a)/p, (y-b)/q) > 1 for a, b, p, q in avoid): O.append((x, y, w))
        if len(O) >= n: break
    return O
SKULL = '104,90 105,78 111,68 120,60 134,54 156,52 180,53 193,59 201,70 205,82 206,93 202,104 190,113 170,118 146,118.6 124,114 109,105'
HW = spots(5, 34, (106, 58, 204, 92), 1.2, 3.2, avoid=((146, 68, 19, 15), (176, 68, 16, 15), (184, 80, 14, 8)))+[(112.6, 84, 5.6), (119.6, 77, 4.6), (110, 76, 3.4)]
def face(c, clip=None, sh=(0, 2, 2)):
    """脸上的皮。嘴那一张也用它画上嘴唇，所以两张接得上"""
    m = c.mask(SKULL); z = c.puff(m, .66, 2.4)
    for (x, y), a, b, h in (((146, 66), 18, 12, 6), ((177, 66), 15, 11, 5), ((186, 82), 18, 9, 5), ((130, 90), 18, 7, 3), ((114, 82), 9, 9, 3)): z += h*np.exp(-((c.U-x)/a)**2-((c.V-y)/b)**2)
    w, t = warts(c, HW); sc, s = c.scales(3.6, .5, 6); z += w+sc+c.groove('128,84 142,87 156,85 166,80', 1.6, 1.5, n=30)+c.groove('161,58 162,66 159,74', 1.6, 1.8)+c.groove('106,86.6 118,89.6 134,91.4 152,91 172,88.6 188,87.4 204,87.6', 1.4, 1.2, n=40)
    c.paint(m, z, SKN, amb=.15, tone=t+s*.2+c.noise(15, 9, 5)*.8+c.noise(5, 4, 8)*.3-np.clip((62-c.V)/8, 0, 1)*2.4, rim=RIM, shade=sh, edge=1, clip=clip)
    for x, y in ((183, 78.6), (193, 78.4)): c.flat(c.mask(f'{x-2.6},{y+1.4} {x-1.4},{y-1.4} {x+1.2},{y-2} {x+2.6},{y-.4} {x+.6},{y+.2} {x-.6},{y+2}') & (clip if clip is not None else m), INK); c.line(f'{x-2},{y+3} {x+.4},{y+2.4} {x+2.6},{y+1}', 1, m if clip is None else clip)
    return m
def head(e, deg=0.):
    dx, dy = dict(left=(-3, 0), sus=(1, -1), you=(0, -1)).get(e, (0, 0)); c = Cv(dx=dx, dy=dy, deg=deg)
    # 没有脖子：嘴底下直接坠着一只浅色的气囊，一层一层的
    n = c.mask('120,100 112,108 114,122 128,131 152,135 176,132.6 192,124 197,110 190,99'); w, t = warts(c, spots(9, 22, (112, 108, 200, 132), .9, 1.7)); z = c.puff(n, .66, 2)+w*.7
    for q, a, d in (('110,112 128,120 154,123 180,120 200,110', 2, 3), ('118,123 136,128.6 156,130 176,128 192,121', 1.6, 2.4), ('112,105 132,112.6 154,114.6 180,112 201,103', 1.7, 2)): z += c.groove(q, a, d, n=36)
    c.paint(n, z, PAL, amb=.10, tone=t*.5-1+c.noise(11, 6, 3)*.7, rim=RIM, shade=(-1, 2, 2), edge=1); face(c)
    for i, (ex, w) in enumerate(EYES):
        L = max(0, LID[e]+((2.6 if i == 0 else -2) if e == 'sus' else 0)); u = -5.4+L; m = c.rid >= 0
        o = c.mask(f'{ex-w-4.6},{EY+2} {ex-w-2},{EY-7} {ex-2},{EY-11} {ex+w-1},{EY-9} {ex+w+4},{EY} {ex+w+.6},{EY+7} {ex},{EY+10} {ex-w-1.4},{EY+8}'); z = c.puff(o, 1.1, 1)
        for r_, g_ in ((0, 1.2), (3, 1)): z += c.groove(f'{ex-w-2},{EY-1-r_*.6} {ex-w*.5},{EY-6.6-r_*.6} {ex+w*.4},{EY-6.8-r_*.6} {ex+w+1.6},{EY-2-r_*.6}', .9, g_)
        for r_ in (7.2, 9.6): z += c.groove(f'{ex-w},{EY+r_-1} {ex+1},{EY+r_+.6} {ex+w},{EY+r_-1.6}', .9, 1.1)
        c.paint(o, z, SKN, amb=.19, tone=.2-(1.3 if e != 'you' else .7)*np.clip((EY-4-c.V)/5, 0, 1), shade=(-1, 1, 1))
        if L >= 8: z = f'{ex-w},{EY+.8} {ex-w*.5},{EY+3} {ex+w*.4},{EY+3.2} {ex+w},{EY+1}'; c.line(z, INK); c.line(f'{ex-w+1},{EY+5} {ex},{EY+6.4} {ex+w-1},{EY+4.6}', -1); c.line(f'{ex-w+2},{EY-1} {ex+1},{EY+.6} {ex+w-1},{EY-1}', 1)
        else:
            lid = lambda d=0: [(ex-w, EY+.4+d), (ex-w*.6, EY+u*.82+d), (ex, EY+u+d), (ex+w*.62, EY+u*.84+d), (ex+w, EY-.2+d)]; hole = c.mask(lid()+[(ex+w*.62, EY+4.4), (ex, EY+5.6), (ex-w*.6, EY+4.6)]); ln = c.mask(lid(-1.6)+[(ex+w*.64, EY+5.2), (ex, EY+6.6), (ex-w*.62, EY+5.4)])
            c.flat(ln & ~hole & (c.V < EY+1), INK); c.flat(ln & ~hole & (c.V >= EY+1), SKN[1]); c.cut(hole); c.line(lid(-2.7)[1:4], 1, m)
        b = dict(you=-2.4, sus=(3, -2)[i], closed=1.4, half=.8).get(e, 0); s_ = 1 if i == 0 else -1; q = [(ex-w-4.4, EY-6.4+b*.6-(i == 1)*1.6, 1.4), (ex-w*.3, EY-10.4+b, 2.5), (ex+w*.6, EY-10+b, 2.4), (ex+w+4, EY-6+b*.6-(i == 0)*1.6, 1.3)]; m, z = c.tube(q); c.paint(m, z*1.1, SKN, amb=.10, tone=-1.5, shade=(0, 1, 1))                                     # 眉骨：一道压下来的厚皮
    hat(c, dict(you=-2, sus=-1).get(e, 0)); return c
def hat(c, up=0):
    """倒扣的菜篮子：篾条一根压一根，粗细深浅都不一样；口沿是拧着的两股"""
    a_ = -.045; v = lambda q: [(150+(p[0]-150)*np.cos(a_)-(p[1]-50)*np.sin(a_), 50+up+(p[0]-150)*np.sin(a_)+(p[1]-50)*np.cos(a_), *p[2:]) for p in P(q)]
    X, Y = c.U-150, c.V-50-up; X, Y = X*np.cos(a_)+Y*np.sin(a_)+150, -X*np.sin(a_)+Y*np.cos(a_)+50; ro = np.random.default_rng(7)
    m, z = c.tube(v('119,38,3 107,37,2.8 100.4,30,2.6 103,22,2.6 112,19,2.7 121,22.6,3')); c.paint(m, z*1.1+.9*np.cos((X+Y*1.4)*.95), STW, amb=.16, tone=-.3, rim=RIM, shade=(-1, 1, 1), edge=1)                                                          # 提手，歪在左边
    b = c.mask(v('110,52 112.6,38 118,26 127,17.6 142,14.4 160,14 176,16.4 186,24 193,37 196,52')); cv = Y+((X-152)/42)**2*5; row = np.floor(cv/5.2).astype(int); fy = cv/5.2-row; pw = 9.4*(1-np.clip((44-Y)/90, 0, .34)); fx_ = (X-152)/pw+row*.5+c.noise(30, 20, 4)*.25; col = np.floor(fx_).astype(int); fx = fx_-col
    tn = ro.uniform(-1, 1, (64, 64))[row % 64, col % 64]; z = c.puff(b, .62, 2)+2.3*np.sin(np.pi*np.clip(fx, 0, 1))**.6*np.sin(np.pi*np.clip(fy, 0, 1))**.5+.35*np.cos(cv*2.6)
    c.paint(b, z, STW, amb=.15, tone=tn*.75-1.3*((fy < .15) | (fx < .09))+c.noise(22, 12, 9)*.5-np.clip((Y-43)/8, 0, 1)*1.3, rim=RIM, shade=(-1, 1, 2), edge=1)
    k = c.mask(v('163,27 170,25.6 172,30 167.6,33 162,31.4')) & b; c.flat(k, STW[0]); c.line(v('163,27.6 169,26.4 172,29'), STW[5], b); c.line(v('160,31 166,33.8 173,30.6'), STW[5], b)                                                                  # 破了一个洞，断篾翘着
    m, z = c.tube(v('172,29,1.4 178,25,1.2 181.6,20.6,.7')); c.paint(m, z, STW, amb=.3, tone=.6, shade=(-1, 1, 1))
    m, z = c.tube(v('102,51,4 116,54.4,5 134,56.8,5.4 152,57.4,5.5 172,56.4,5.4 190,53.4,5 203,49.4,3.8')); s = X*.62+(Y-55)*1.5; c.paint(m, z+1.5*np.abs(np.cos(s*.5+c.noise(16, 9, 2)*.5))**.7, STW, amb=.17, tone=.5+c.noise(8, 8, 13)*.6-1.2*(np.abs(np.cos(s*.5+c.noise(16, 9, 2)*.5)) < .22), rim=RIM, shade=(0, 2, 2), edge=1)      # 口沿：拧着的
    l = c.mask(v('170,25 176,19.4 186,16 197,16.4 206,21 200,25 190,26.8 180,25.8 174,28')); vein = '171,26 182,22 193,20.2 205,21'; z = c.puff(l, .6, .8)+c.groove(v(vein), 1, 1.8, n=24); q = np.minimum(*(c.far(v(p)) for p in ('180,22.6 184,18.4', '187,21 192,25.6')))
    c.paint(l, z-1*np.exp(-(q/.9)**2), LEF, amb=.24, tone=.2+(Y > 21.6+(X-171)*-.02)*-.8, rim=['#b9c078', '#dfe09c'], shade=(-1, 1, 2), edge=1); c.line(v(vein), 1, l); m, z = c.tube(v('166,28,1.6 171,26,1.5')); c.paint(m, z, LEF, amb=.2, shade=(-1, 1, 1))
def jaw(f, deg=0.):
    """一张大嘴，横到两边腮帮子。张开时整个下巴往下掉，舌头又厚又宽"""
    d = JAW[f][0]; w = f == 4; c = Cv(deg=deg); k = lambda x: np.clip(min((x-107)/26, (204-x)/16), 0, 1); dn = lambda q, a=1: [(x, y+d*k(x)*np.clip((y-91)/6, 0, 1), *r) for x, y, *r in P(q)]
    if w: k = lambda x: float(np.exp(-((x-170)/18)**2))
    lx = curve(LIPS, False, 14); ly = np.interp(c.U, lx[:, 0], lx[:, 1])
    j = c.mask(dn('106,91 118,95 134,96 152,95.6 172,93 188,91.4 204,91.4 204.6,99 199,108 186,115 168,118.6 146,119 126,115 111,106.6')); W2 = [(x, y+d*k(x), r) for x, y, r in spots(12, 16, (118, 106, 196, 116), .9, 1.6)]; wz, t = warts(c, W2); z = c.puff(j, .80, 1.6)+wz*.7+c.groove(dn('110,100 124,105.4 146,108 170,106.6 190,103 202,98'), 1.5, 2, n=30)
    c.paint(j, z, PAL, amb=.14, tone=-.5+t*.4+c.noise(12, 5, 4)*.7, rim=RIM, shade=(-1, 2, 2), edge=1)
    if f:
        up_ = [(x, y-(1.4 if w else 0)*k(x)) for x, y in lx]; lo = [(x, y+(d+.8)*k(x)*(1 if not w else 1.1)+.3) for x, y in lx[::-1]]; o = c.mask([tuple(p) for p in up_]+[tuple(p) for p in lo], False)
        if w: o = c.mask([(170+15*np.cos(h), float(np.interp(170+15*np.cos(h), lx[:, 0], lx[:, 1]))+(d*.5+.6)+(d*.5+1.6)*np.sin(h)) for h in np.linspace(0, 2*np.pi, 14, endpoint=False)])
        c.flat(o, GAP); i = nd.binary_erosion(o, border_value=1)
        if d > 3:
            if not w: q = c.mask([(126, 98+d), (136, 95.6+d*.72), (152, 94+d*.62), (170, 92+d*.62), (184, 92.6+d*.74), (194, 96+d)]) & i; c.paint(q, c.puff(q, .7, .8)+c.groove([(158, 93+d*.6), (157, 100+d)], 1.4, 1.4), TNG, amb=.16, tone=-.2+c.noise(4, 3, 5)*.4, shade=None)
            p = i & (c.V < ly+2.2); c.flat(p, LIPC[0])
        l = nd.binary_dilation(o, np.ones((3, 3))) & ~o & j & (c.V > ly+1); c.flat(l, PAL[6]); l2 = nd.shift(l, (1, 0), order=0) & j & ~l & ~o; c.add(l2, 1)
    face(c, (c.V < ly) & (c.V > 84.4), None)
    if not f: c.line(LIPS, INK); c.line([(x, y+1.2) for x, y in P(LIPS)][1:-1], LIPC[2], j)
    elif w: c.line('107,92.4 117,95 134,96.6 152,96 158,95.2', INK); c.line('183,92.4 190,91.8 203,92.6', INK)
    else: c.line(LIPS, LIPC[0])
    for q in ('107,88 105.6,92 108,97', '203.6,88.6 205,92.4 203,96'): c.line(q, -2)                                                                                                                 # 嘴角的褶
    return c
def eyes():
    im = Image.new('RGBA', (56, 12)); d = ImageDraw.Draw(im); A = lambda c: rgb(c)+(255,)
    for o in (0, 20): d.rectangle([o, 0, o+19, 11], fill=A('#e8b23e')); d.rectangle([o, 0, o+19, 3], fill=A('#a8722a')); d.rectangle([o, 0, o+2, 11], fill=A('#c88f34')); d.rectangle([o, 8, o+19, 11], fill=A('#f4cf6c'))
    for o, w in ((40, 7), (48, 6)): d.ellipse([o, 0, o+w-1, 7], fill=A('#8a4f1c')); d.rectangle([o, 2, o+w-1, 5], fill=A('#170b0c')); d.rectangle([o+1, 1, o+w-2, 6], fill=A('#170b0c')); d.rectangle([o+w-3, 1, o+w-2, 2], fill=A('#fff4d4'))
    return im
H2 = 160
def wrap(c, s, clip=None):                                                                                 # 背上搭的那块土黄的布，搭过左肩
    m = c.mask(f'52,176 54,150 62,{130+s} 76,{114+s} 94,{105+s} 112,{102+s} 122,{108+s} 118,{120+s} 108,{128+s} 98,140 88,142 80,150 74,176'); cloth(c, m, c.puff(m, .7, 2), [(f'112,{106+s} 90,{118+s} 74,{136+s} 66,164', 2.4, 3.4), (f'117,{114+s} 100,{124+s} 86,138', 2, 2.8), (f'98,{107+s} 80,{118+s} 66,{134+s}', 1.8, 2.2)], R=OCH, rim=RIM, tone=-.1, seed=6, clip=clip)
def flap(c):                                                                                              # 布搭下肩头的那一片，胳膊从底下伸出来
    m = c.mask('122,104 106,104 92,109 81,117 73,129 71,139 77,143 84,138.6 92,143 101,145 109,138 115,127 121,115'); cloth(c, m, c.puff(m, .8, 1.6), [('112,107 95,117 83,136', 2.2, 3), ('117,112 104,125 98,143', 2.2, 3), ('101,108 86,118 76,133', 1.7, 2.2), ('119,120 111,131 107,140', 1.5, 1.8)], R=OCH, rim=RIM, tone=.1, seed=6, clip=c.U < 118)
def body(i):
    s = -i; c = Cv(W, H2); m = c.mask(f'52,176 56,150 66,{130+s} 84,{114+s} 108,{106+s} 150,{104+s} 196,{105+s} 222,{113+s} 242,{128+s} 252,150 254,176'); wz, t = warts(c, spots(21, 40, (60, 108, 250, 158), 1.6, 4.2)); c.paint(m, c.puff(m, .5, 2.4)+wz, SKN, amb=.13, tone=t-.5+c.noise(14, 10, 3)*.8, rim=RIM, shade=None, edge=1)
    b = c.mask(f'118,{116+s} 156,{128+s} 196,{116+s} 206,136 206,176 112,176 110,136'); wz, t = warts(c, spots(22, 26, (114, 124, 204, 158), 1, 2.2)); c.paint(b, c.puff(b, .5, 2)+wz*.7+c.groove('112,146 136,152 160,153 186,151 206,144', 1.8, 2.2, n=36), PAL, amb=.13, tone=-.7+t*.4+c.noise(12, 8, 5)*.7, rim=None, shade=None); c.add(b & ~nd.binary_erosion(b, iterations=2, border_value=1), -1)
    m, z = c.tube([(108, 116+s, 6), (122, 128+s, 6.6), (138, 141, 6.6), (152, 160, 7), (160, 180, 7)]); cloth(c, m, z, [([(110, 114+s), (126, 129+s), (143, 144), (156, 168)], 1.2, 2), ([(106, 119+s), (120, 132+s), (135, 146), (147, 168)], 1.1, 1.5)], R=OCH, rim=RIM, tone=.3, seed=9); wrap(c, s); return c                           # 斜勒在肚子上的带子
# ═════ 胳膊和蛙掌：四根指头，头上一颗圆垫，指缝里有蹼
def limb(c, q, seed=5, tone=0., draw=1, n=22, big=1., rim=RIM):
    m, z = c.tube(q); ys, xs = np.nonzero(m); wz, t = warts(c, spots(seed, n, (xs.min(), ys.min(), xs.max(), ys.max()), 1.3*big, 3.1*big)); z = z*1.1+wz+c.noise(4*big, 4*big, seed)*.4*big; T = t+tone+c.noise(12*big, 9*big, seed+1)*.7
    if not draw: return m, z, T
    c.paint(m, z, SKN, amb=.13, tone=T, rim=rim, shade=(-1, 2, 2), edge=1); return m
def four(f):
    f = list(f)
    if all(x[1] for x in f): g = lambda t: tuple(np.interp(t, (0, 1, 2), [x[k] for x in f]) for k in range(3)); return [g(t) for t in (0, .67, 1.33, 2)]
    return [(0, 0, 0), f[0], f[1], f[2]]
def palm(c, x, y, deg, fing, back=1, k=1., tone=0., arm=None, pl=1., ln=.92, w0=4.7, pad=1., fan=1.15, gap=1.):
    a = np.radians(deg); d = lambda r, t, x0=x, y0=y: (x0+k*r*np.sin(a+np.radians(t)), y0-k*r*np.cos(a+np.radians(t))); O = [o*gap for o in (-9.6, -3.4, 3.4, 9.6)]; br = (11.6 if back else 13)*pl; B = [d(np.hypot(br-abs(o)*.18, o), np.degrees(np.arctan2(o, br-abs(o)*.18))) for o in O]; F = four(fing); G = {}
    for j, (sp, l, cv) in enumerate(F):
        if l: l = l*ln*(1.12 if j in (1, 2) else .96); sp = sp*fan; p1 = d(l*.5, sp, *B[j]); p2 = d(l*.5, sp+cv, *p1); G[j] = (sp, l, cv, p1, p2, d(3.4, sp+cv*1.3, *p2))
    def mix(m, z, T):                                                                                         # 掌背、蹼、指头合成一整块：谁高露谁，挨着的地方自己成一道沟
        o = m & ((z > U_[1]) | ~U_[0]); U_[1][o] = z[o]; U_[2][o] = (T+tone+np.zeros(m.shape))[o]; U_[0] |= m
    def web():
        for j in range(3):
            if j in G and j+1 in G: a_, b_ = np.array(G[j][4]), np.array(G[j+1][4]); q = c.mask([B[j], tuple(np.array(G[j][3])*.4+a_*.6), tuple((np.array(G[j][3])+G[j+1][3])*.5), tuple(np.array(G[j+1][3])*.4+b_*.6), B[j+1]]); mix(q, c.puff(q, .40, 1), -.55) if back else c.paint(q, c.puff(q, .5, 1), SKN, amb=.10, tone=tone-1.1, shade=None)
    def finger(j):
        sp, l, cv, p1, p2, p3 = G[j]; w = w0; t = a+np.radians(sp+cv*1.4); al = (c.U-p2[0])*np.sin(t)-(c.V-p2[1])*np.cos(t)
        m, z = c.tube([(*B[j], w*k), (*p1, (w-.8)*k), (*p2, (w-1.2)*k), (*d(1.6, sp+cv*1.2, *p2), (w-.8)*k)]); q = c.mask([(p3[0]+k*(pad*5*np.cos(h)*np.cos(t)+pad*4.1*np.sin(h)*np.sin(t)), p3[1]+k*(pad*5*np.cos(h)*np.sin(t)-pad*4.1*np.sin(h)*np.cos(t))) for h in np.linspace(0, 2*np.pi, 12, endpoint=False)]); z = np.maximum(z*1.05, c.puff(q, .72, .8)) if back else np.where(q, c.puff(q, .62, .8)+1, z*1.05)
        z = nd.gaussian_filter(z, .5)+c.noise(3*k, 3*k, 4+j)*.35*k-1.0*k*np.exp(-((np.hypot(c.U-B[j][0], c.V-B[j][1])-l*.62*k)/(.8*k))**2); T = -.2+np.clip(al/(3*k), 0, 1)*(.7 if back else 1.2); mix(m | q, z, T) if back else c.paint(m | q, z, SKN, amb=.15, tone=tone+T, rim=RIM, shade=(-1, 1, 2), edge=1)                       # 圆垫：从指头上慢慢张开，扁的
        if not back: c.paint(nd.binary_erosion(q), c.puff(q, .6, .8), PAL, amb=.16, tone=-.6, shade=None)
    m = c.mask([d(-6, 0), d(8, -86), d(14, -58), d(19*pl+1, -36), d(19*pl+.6, 0), d(19*pl+1, 36), d(14, 58), d(8, 86)]); z = c.puff(m, .8, 1.2)
    if back: wz, tt = warts(c, [(*d(9*pl, -34), 2.4*k), (*d(13*pl, 16), 1.9*k), (*d(4, 24), 1.6*k)]); z = z+wz+c.noise(4*k, 4*k, 3)*.5*k; T = tone+tt-.1
    else: z = z-2*k*np.exp(-(np.hypot(c.U-d(9*pl, 0)[0], c.V-d(9*pl, 0)[1])/(5*k))**2); T = tone+.2+np.zeros(m.shape)
    if arm is not None: am, az, aT = arm; w = np.clip(nd.gaussian_filter((m & ~nd.binary_erosion(am, iterations=1)).astype(float)+m*1., 2*k), 0, 1)*m*np.where(am, np.clip((((c.U-x)*np.sin(a)-(c.V-y)*np.cos(a))/k-1)/9, 0, 1), 1); h = np.where(m & am, np.maximum(z*w+az*(1-w), z*.4+az*.6), np.where(m, z, az)); z = nd.gaussian_filter(h, .7); T = np.where(m, T*w+aT*(1-w), aT); mm = m | am
    else: mm = m
    if back:
        U_ = [mm.copy(), np.where(mm, z, 0), T+np.zeros(mm.shape)]; web(); [finger(j) for j in G]; mm, z, T = U_; z = nd.gaussian_filter(z, .35*k)
        for j in G: z = z+.9*k*np.exp(-(c.far([d(3, O[j]*2), B[j], G[j][3]], n=30)/(1.5*k))**2)*np.clip((((c.U-x)*np.sin(a)-(c.V-y)*np.cos(a))/k-1)/5, 0, 1)                  # 掌背上通到指头的筋
    c.paint(mm, z, SKN, amb=.14, tone=T, rim=RIM, shade=(-1, 1, 2), edge=1)
    if not back: q = c.mask([d(3, -60), d(12*pl, -46), d(18*pl, -32), d(18*pl, 0), d(18*pl, 32), d(12*pl, 46), d(3, 60)]); c.paint(q, z, PAL, amb=.14, tone=tone-.1, shade=None); web(); [finger(j) for j in G]                                                                                                                                     # 掌心是浅的
    for j in range(4):
        if j not in G: p0 = d(np.hypot(17*pl, O[j]*.92), np.degrees(np.arctan2(O[j]*.92, 17*pl))); p1 = d(8, 180, *p0); m, z = c.tube([(*p0, 4.3*k), (*d(4, 180, *p0), 3.7*k)]); c.paint(m, z, SKN, amb=.15, tone=tone-.2-.3*(j == 0), rim=RIM, shade=(-1, 1, 2), edge=1); m, z = c.tube([(*p1, 3.7*k), (*d(1, 180, *p1), 3.5*k)]); c.paint(m, z, SKN, amb=.18, tone=tone+(.3 if back else .1), shade=(-1, 1, 2), edge=1)
S_ = (99, 122)
def arm(i):
    n, e, w, deg, back, fg = POSE[i]; c = Cv(W, H2)
    if n == 'rest': limb(c, [(100, 122, 11), (90, 132, 14), (80, 148, 15), (74, 166, 14.6), (72, 184, 14)], rim=None); flap(c); return c
    u = np.subtract(w, e)/np.hypot(*np.subtract(w, e)); a = np.radians(deg); limb(c, [(100, 122, 11), ((S_[0]+e[0])/2, (S_[1]+e[1])/2+2, 14), (e[0]+3, e[1]-1, 13.4)], tone=-.3, rim=None); flap(c)
    A = limb(c, [(e[0]+1, e[1]+2, 13.4), (e[0]+u[0]*13, e[1]+u[1]*13, 12), (w[0]-u[0]*4, w[1]-u[1]*4, 9), (w[0]+2*np.sin(a), w[1]-2*np.cos(a), 8.6)], 9, .1, draw=0, n=16); palm(c, *w, deg, fg, back, .92, arm=A); return c
def veg(o):
    """本2兔那只菜篮子：把他函数里画菜、画篮子的那一段原样拿来跑，袖子和人手不画"""
    import steal_portrait_art as T; q = inspect.getsource(T.arm_basket); q = q[q.index('    # 菜\n'):q.index('    # 小臂')]; exec('if 1:\n'+q, {**vars(T), 'c': o, 'math': math})
def basket(f):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from steal_portrait_art import Cv as Old
    l = (0, 0, 0, 5, 9)[f]; r_ = {1: (1, 2), 2: (0,)}.get(f, ()); c = Cv(W, H2); limb(c, [(204, 118, 12), (232, 116, 14.6), (262, 125, 16), (281, 143, 15.4), (282, 162, 14.4)], 13, -.4, n=26); o = Old(W, H2); o.dy = -l; veg(o); q = np.array(o.im); m = q[..., 3] > 0; sh = nd.shift(m, (2, 3), order=0) & ~m; c.add(sh, -2); c.add(nd.shift(m, (4, 5), order=0) & ~m & ~sh, -1)
    J = [tuple(int(k) for k in u) for u in np.unique(q[m][:, :3], axis=0)]; J.sort(key=sum); ix = c.rix(J); z = {u: k for k, u in enumerate(c.R[ix])}; c.rid[m] = ix; c.idx[m] = [z[tuple(int(k) for k in u)] for u in q[m][:, :3]]
    A = limb(c, [(283, 159, 14.4), (272, 155-l*.3, 13), (250, 153-l*.7, 11), (232, 150-l*.9, 9.4)], 19, .1, draw=0, n=16); palm(c, 230, 149-l, -88, [((-15, 0, 15)[j]-(9 if j in r_ else 0)*(1 if j else -1), 12, (14 if j in r_ else (-12, -6, 2)[j])) for j in range(3)], 1, 1., .1, arm=A); return c
def reach(i):
    deg, fg = REACH[i]; c = Cv(160, 480); K = 1.62; A = limb(c, [(83, -40, 26.6), (80, 90, 26), (82, 180, 26.6), (79, 270, 25), (81, 330, 25.4), (80, 372, 21.6), (80, 398, 18)], 7, -.3, draw=0, n=44, big=2.1); m, z, T = A
    for a, up, l, dr in [(1, 50, 30, 9), (-1, 66, 26, 8)]: z = z+c.groove([(80+a*27, 396-up-dr), (80+a*(27-l*.5), 396-up-dr*.2), (80+a*(27-l), 396-up)], 1.9, 3, n=24)
    for y, w in ((376, 23), (384, 21)): z = z+c.groove([(80-w, y-4), (80-w*.4, y), (80+w*.4, y+.6), (80+w, y-3)], 1.7, 3, n=30)
    palm(c, 80+(180-deg)*.12, 394, deg, fg, 1, K, arm=(m, z, T-np.clip((372-c.V)/150, 0, 1)*1.2), pl=.80 if i != 2 else 1.12, ln=1.26, w0=4.1, pad=1.02, fan=1.0, gap=1.); c.rid[476:] = -1; return c
def sheets():
    return dict(portrait_body=grid([[body(i) for i in range(3)]]), portrait_basket=grid([[basket(i) for i in range(5)]]), portrait_arm=grid([[arm(i) for i in range(16)]]), portrait_head=grid([[head(e, t) for e in EXPR] for t in TILT]), portrait_jaw=grid([[jaw(i, t) for i in range(5)] for t in TILT]), portrait_eyes=eyes(), reach=grid([[reach(i) for i in range(6)]]))
if __name__ == '__main__' and sys.argv[1:] == ['出']: save('caisao', sheets())                    # 12-25 起 greens_seller 归 face_cui（脆哥）
