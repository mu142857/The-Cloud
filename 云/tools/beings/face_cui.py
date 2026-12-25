"""脆哥（卖菜的树蛙）的半身像 → 云/art/steal/新/greens_seller/。跟街上那一位对得上：土黄的皮、几块红斑、圆指头肚、
头上扣一整片菜叶、旧紫坎肩敞着怀。脸的骨架、胳膊、手掌借 face_cai（菜嫂）的画法，格数、大小、眼睛的位置都不变；菜篮还是本2兔那只。
python3 -B face_cui.py 出"""
import face_cai as FC; from face_cai import *
SKN = ramp(70, .098, [.28, .36, .45, .53, .60, .67, .735, .79, .85], 26); SPT = ramp(34, .118, [.25, .32, .38, .43, .48, .53, .575, .62, .67], 16); PAL = ramp(78, .044, [.40, .49, .57, .65, .72, .79, .85, .90], 14)
VST = ramp(350, .040, [.24, .30, .36, .43, .50, .57, .64, .71], 20); LEF = ramp(128, .084, [.27, .34, .41, .48, .55, .62, .69, .77], -26); BAK = ramp(116, .070, [.44, .53, .61, .69, .77, .84], -10); LRM = ['#a9b46a', '#cdd48a', '#eef0b4']
FC.SKN, FC.PAL, FC.OCH = SKN, PAL, VST; _w = FC.warts; FC.warts = lambda c, W_: tuple(q*k for q, k in zip(_w(c, W_), (.42, .35)))                                      # 树蛙的皮滑，疙瘩压下去
FC.HW = spots(5, 13, (106, 58, 204, 92), 1.2, 2.6, avoid=((146, 68, 19, 15), (176, 68, 16, 15), (184, 80, 14, 8)))+[(112.6, 84, 4.4), (119.6, 78, 3.4)]
# 红斑：长在皮上的，跟着光一起亮暗。每块都是手点的，大小、朝向不一样
HEAD = ['109,83 113,77.6 120,76.4 124.6,80 122,86.4 115,89 110,87.6', '194,84.6 198.6,83 202,85.6 199,88 195,87.4', '190,63.6 195,63 199.6,67.4 201,73 197.6,75.6 195,71.4 191,68.6', '127,88.6 131.6,86.6 134.4,89 131,91.4', '116,68.4 120,65.4 123,67.6 120.4,71 117,71.6']
def red(c, q): q = q & (c.rid == c.rix(SKN)); c.rid[q] = c.rix(SPT)
_face = FC.face
def face(c, clip=None, sh=(0, 2, 2)):
    m = _face(c, clip, sh); q = np.zeros(m.shape, bool)
    for p in HEAD: q |= c.mask(p)
    red(c, q & (m if clip is None else clip)); return m
def patch(c, a, b, R_, t, sd): h = np.linspace(0, 2*np.pi, 8, endpoint=False); w = R_*np.random.default_rng(sd).uniform(.74, 1.18, 8); return c.mask([(a+q*np.cos(u)*np.cos(t)-q*.68*np.sin(u)*np.sin(t), b+q*np.cos(u)*np.sin(t)+q*.68*np.sin(u)*np.cos(t)) for q, u in zip(w, h)])
MARK = {5: ((.30, .45, 5), (.62, -.5, 4.2), (.84, .5, 4.6)), 9: ((.16, -.55, 5), (.45, .5, 4.4), (.74, -.35, 3.8)), 13: ((.22, -.2, 5), (.55, .5, 4.6)), 19: ((.2, .1, 4.4), (.6, -.45, 3.6)), 7: ((.40, -.5, 6), (.52, .55, 5), (.66, -.2, 5.4), (.76, .62, 6.6), (.85, -.72, 5), (.90, .25, 3.6))}      # 一条胳膊上的斑：(走到几成, 偏左还是偏右, 多大)。跟着胳膊走，换姿势不会跳
def marks(c, q, seed, m, big):
    L = curve(q, False, 14); g = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; g /= g[-1]; o = np.zeros(m.shape, bool)
    for j, (f, u, r_) in enumerate(MARK[seed]): i = min(len(L)-2, int(np.searchsorted(g, f))); d = L[i+1, :2]-L[i, :2]; d = d/(np.hypot(*d)+1e-6); p = L[i, :2]+np.array([-d[1], d[0]])*u*L[i, 2]; o |= patch(c, *p, r_*(1+(big-1)*.5), np.arctan2(d[1], d[0])+.5*(j % 3-1), seed+j)
    return o & m
_limb = FC.limb
def limb(c, q, seed=5, tone=0., draw=1, n=22, big=1., rim=RIM):
    r = _limb(c, q, seed, tone, draw, n, big, rim); o = marks(c, q, seed, r if draw else r[0], big)
    if draw: red(c, o)
    else: c.later = o
    return r
_palm = FC.palm
def palm(c, x, y, deg, fing, back=1, k=1., tone=0., arm=None, **kw):
    _palm(c, x, y, deg, fing, back, k, tone, arm, **kw)
    if arm is not None:
        a = np.radians(deg); al = (c.U-x)*np.sin(a)-(c.V-y)*np.cos(a); red(c, c.later & (al < -2*k))
        if back: red(c, c.mask([(x+k*(u*np.cos(a)+w*np.sin(a)), y+k*(u*np.sin(a)-w*np.cos(a))) for u, w in ((-6.4, 5), (-3.6, 8.6), (.6, 8), (1.6, 4.4), (-2.4, 2.4))]))
def hat(c, up=0):
    """头上扣一整片菜叶：一根粗筋从叶柄走到叶尖，叶边打着卷，左边垂下来搭在腮后头。边上被虫咬过一口"""
    up = up*.5+1; v = lambda q: [(p[0], p[1]+up, *p[2:]) for p in P(q)]
    b = c.mask(v('97,79 93,70 95,60 101,55 99,47 105,38 114,34 119,25 129,20 139,20 148,13 160,11.6 170,15 182,15 191,21 199,24 205,32 214,38 219,46 212,50.6 204,48 199,53 190,51 182,55 172,51.6 162,55 151,52.4 140,56 130,56.6 122,61 117,68 110,70 107,78 101,82'))
    vein = '99,76 103,62 113,49 128,38 146,31.6 166,30 186,33.6 203,40 216,46.6'; side = [('112,50 108,43 107,37', 1.1), ('124,40.6 122,31 125,23', 1.3), ('141,33 142,24 149,16', 1.3), ('160,30.4 165,22 173,17', 1.2), ('180,32.4 187,27 194,24.6', 1), ('117,46 124,51 127,56', 1), ('134,35.6 142,43 147,52', 1.2), ('153,31 162,40 168,51', 1.2), ('174,31.4 182,41 187,50.6', 1.1), ('193,36.4 200,43 203,47', .9), ('105,58 110,62 113,67', .9)]
    z = c.puff(b, .62, 2)+c.noise(17, 13, 3)*1.9+c.noise(7, 6, 8)*.6; t = np.zeros(b.shape)
    for q, w in side: d = c.far(v(q), n=30); z = z-2.2*w*np.exp(-(d/1.5)**2)+1.1*np.exp(-((d-4.4)/2.6)**2); t = t+.9*(d < .8)
    c.paint(b, z, LEF, amb=.17, tone=t+c.noise(24, 15, 6)*.6-np.clip((c.V-up-46)/9, 0, 1)*.9*(c.U > 122), rim=LRM, shade=(0, 2, 2), edge=1)
    m, y = c.tube([(p[0], p[1], r) for p, r in zip(v(vein), (3, 2.9, 2.7, 2.5, 2.3, 2, 1.7, 1.4, .9))]); c.paint(m & b, y*1.1, BAK, amb=.20, tone=.2, shade=(-1, 1, 1))                                       # 主筋：浅的，从粗到细
    for q in ('204,47.6,1.2 199,52,2.4 190,50.6,2.7 182,54.4,2.9 172,51.4,2.6 163,54.2,2.6 157,53,1.2', '139,55.6,1.2 130,56.2,2.6 122,60.4,3 117,67,2.8 110.6,69.8,2.4 107,77,1.5'): m, y = c.tube(v(q)); c.paint(m, y*1.1+c.noise(6, 5, 4)*.5, BAK, amb=.12, tone=-.2, rim=None, shade=(0, 1, 2), edge=1)                     # 卷起来的叶边，露出浅色的背面
    k = c.mask(v('124,17 128,20.6 127.6,26 132,27 136,23 135.6,17')); c.cut(k); c.line(v('127.6,26.6 132,27.8 136,23.6'), LRM[1], b & ~k)
    m, y = c.tube(v('100,74,3 96,80,3.2 91,85,3.5 88.6,87,3.3')); c.paint(m, y*1.1, BAK, amb=.16, rim=LRM, shade=(-1, 1, 2), edge=1); c.line(v('99,78 94,83.6 90,86.6'), -1, m)                                                                                                             # 叶柄
def wrap(c, s, clip=None):                                                                                 # 坎肩左边那一片，敞着，边上滚了一道浅边
    m = c.mask(f'56,176 58,150 66,{130+s} 80,{115+s} 96,{107+s} 112,{104+s} 120,{109+s} 124,{124+s} 126,142 122,160 124,178'); cloth(c, m, c.puff(m, .6, 2), [(f'110,{109+s} 104,{124+s} 102,142 104,164', 1.9, 2.4), (f'98,{110+s} 88,{126+s} 84,146', 2, 2.6), (f'116,{116+s} 113,134 114,156', 1.4, 1.6)], R=VST, rim=RIM, tone=.1, seed=6, clip=clip)
    m, z = c.tube([(113, 106+s, 2.2), (120, 113+s, 2.4), (124, 127+s, 2.5), (125, 144, 2.5), (123, 160, 2.4), (124, 180, 2.4)]); cloth(c, m, z*.9, [], R=VST, rim=None, tone=1.5, seed=4)
def flap(c):                                                                                              # 坎肩的肩头：窄窄一片，胳膊从底下伸出来
    m = c.mask('121,105 107,104 94,108 84,114.6 78,122 79.4,127 86,125.6 93,127.6 101,128 109,123.4 116,118 122,112'); cloth(c, m, c.puff(m, .8, 1.6), [('117,105 102,111 85,122', 2.2, 3.4), ('121,109 110,117 97,127', 2.2, 3.4), ('106,104.6 94,111 80,122', 1.6, 2.4)], R=VST, rim=RIM, tone=.2, seed=6, clip=c.U < 119)
    m, z = c.tube('79.4,124.4,1.8 86,124.6,2 93,126.4,2.1 101,126.8,2.1 109,122.2,2 116,117,1.6'); cloth(c, m, z*.9, [], R=VST, rim=None, tone=1.4, seed=4)
def body(i):
    s = -i; c = Cv(W, H2); m = c.mask(f'52,176 56,150 66,{130+s} 84,{114+s} 108,{106+s} 150,{104+s} 196,{105+s} 222,{113+s} 242,{128+s} 252,150 254,176'); w, t = FC.warts(c, spots(21, 30, (60, 108, 250, 158), 1.6, 4.2)); c.paint(m, c.puff(m, .5, 2.4)+w, SKN, amb=.13, tone=t-.4+c.noise(14, 10, 3)*.8, rim=RIM, shade=None, edge=1); red(c, np.logical_or.reduce([patch(c, x, y+s, r_, a_, k_) for k_, (x, y, r_, a_) in enumerate(((72, 134, 5, .4), (232, 126, 5.4, 1), (214, 112, 4, .2), (246, 142, 4.6, 2)))]) & m)
    b = c.mask(f'116,{116+s} 156,{126+s} 196,{116+s} 206,136 206,176 112,176 110,136'); w, t = FC.warts(c, spots(22, 26, (114, 124, 204, 158), 1, 2.2)); c.paint(b, c.puff(b, .5, 2)+w*.7+c.groove('112,146 136,152 160,153 186,151 206,144', 1.8, 2.2, n=36), PAL, amb=.13, tone=-.7+t*.4+c.noise(12, 8, 5)*.7, rim=None, shade=None); c.add(b & ~nd.binary_erosion(b, iterations=2, border_value=1), -1)
    m = c.mask(f'198,{108+s} 212,{108+s} 226,{115+s} 240,{128+s} 248,150 250,178 194,178 195,150 192,{130+s} 193,{114+s}'); cloth(c, m, c.puff(m, .6, 2), [(f'206,{112+s} 208,130 206,156', 1.8, 2.4), (f'218,{114+s} 226,132 228,156', 2, 2.4)], R=VST, rim=RIM, tone=-.1, seed=8)
    m, z = c.tube([(199, 109+s, 2.2), (194, 118+s, 2.4), (193, 131+s, 2.5), (196, 150, 2.5), (195, 180, 2.4)]); cloth(c, m, z*.9, [], R=VST, rim=None, tone=1.2, seed=4); wrap(c, s); return c
def eyes():
    im = Image.new('RGBA', (56, 12)); d = ImageDraw.Draw(im); A = lambda c: rgb(c)+(255,)
    for o in (0, 20): d.rectangle([o, 0, o+19, 11], fill=A('#f5dda2')); d.rectangle([o, 0, o+19, 3], fill=A('#a8722a')); d.rectangle([o, 0, o+2, 11], fill=A('#cf9a44')); d.rectangle([o, 8, o+19, 11], fill=A('#fcecc0'))
    for o, w in ((40, 7), (48, 6)): d.ellipse([o, 0, o+w-1, 7], fill=A('#a8501c')); d.rectangle([o, 2, o+w-1, 5], fill=A('#1c0c0c')); d.rectangle([o+1, 1, o+w-2, 6], fill=A('#1c0c0c')); d.rectangle([o+w-3, 1, o+w-2, 2], fill=A('#fff4d4'))
    return im
FC.face, FC.limb, FC.palm, FC.hat, FC.wrap, FC.flap, FC.body, FC.eyes = face, limb, palm, hat, wrap, flap, body, eyes
if __name__ == '__main__' and sys.argv[1:] == ['出']: save('greens_seller', FC.sheets())
