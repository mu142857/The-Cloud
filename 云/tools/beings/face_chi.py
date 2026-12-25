"""尺叔（卖布的尺蠖）的半身像 → 云/art/steal/新/cloth_seller/。跟街上的小人是同一位：土黄的光脑壳、两根卷须、一对白眉毛、腮上一块橘红、
紫披肩、脖子上搭一条软尺。格数、尺寸、眼睛的位置、手的姿势照本2兔那套，画法在 face_kit.py。python3 -B face_chi.py 出"""
import sys; from face_kit import *; from face_han import POSE, REACH, grid, EYES, EY, TILT, EXPR, LID, JAW
REACH = REACH[:3]+[(194, ((-11, 18, -4), (-1, 20, -6), (8, 18, -8)))]+REACH[4:]          # 他指头细，往左探要多转几度才挡到原来那么宽
SKN = ramp(68, .066, [.27, .35, .43, .51, .59, .67, .75, .82, .89], 24); BRN = ramp(46, .056, [.22, .28, .35, .42, .49, .56, .63, .71], 22); PLU = ramp(352, .058, [.20, .25, .31, .37, .43, .50, .57, .65], 24); MUZ = ramp(60, .036, [.36, .45, .54, .63, .71, .78, .85, .90], 14)
CHK = ramp(46, .090, [.34, .42, .50, .57, .63, .69, .75, .81, .87], 14); WHT = ramp(78, .022, [.48, .57, .66, .75, .83, .90, .95], 14); GLD = ramp(84, .100, [.36, .45, .54, .63, .71, .79, .86], 16); LIN = ramp(70, .034, [.42, .50, .58, .66, .74, .81, .87, .92], 14); RED = ramp(30, .085, [.28, .35, .42, .49, .56, .63, .70], 14)
RIM = ['#d9a878', '#efca98', '#fbe6bd']; PRM = ['#a86a68', '#cf9484', '#eebf9c']; INK, GAP = '#2a1812', '#1d0f0e'; CLAW = ramp(40, .040, [.16, .21, .27, .34, .44, .58], 16)
def hair(c, L, R, amb=.24, tone=0.):                                                                               # 一绺一绺的毛：点是 (x, y, 粗细)
    for q in L: m, z = c.tube(q); c.paint(m, z*1.1, R, amb=amb, tone=tone, shade=(-1, 1, 1))
SKULL = '112,60 111,76 115,91 125,102 141,108 160,109.6 177,107 189,99 195,87 196,72 192,56 183,43 168,34.6 150,32 132,35.6 119,46'
def head(e, deg=0.):
    dx, dy = dict(left=(-3, 0), sus=(1, -1), you=(0, -1)).get(e, (0, 0)); c = Cv(dx=dx, dy=dy, deg=deg); up = dict(you=-3, sus=-1, half=1, closed=2).get(e, 0)
    # 脖子：身子的头两节，一圈一圈的软肉
    for q, w in (('130,124 143,129 158,130.6 173,128.6 185,123', 8.4), ('133,112 145,117 158,118.6 172,116.6 183,111', 8)):
        m, z = c.tube([(x, y, w*(.72 if k in (0, 4) else 1)) for k, (x, y) in enumerate(P(q))]); z = z+c.noise(9, 5, 3)*.8+c.groove([(x, y-2.6) for x, y in P(q)], 1, .7); c.paint(m, z, SKN, amb=.10, tone=-.7+c.noise(7, 6, 8)*.5, rim=RIM, shade=(-1, 2, 2), edge=1)
    # 卷须：从脑门上长出来，尖上一个小疙瘩
    for q in ('139,38,3.2 136.6,29,2.6 137,19.6,2.3 141.6,13.6,2.1 148,14,2 149.6,18.6,2.8', '166,37,3 167.6,28,2.5 171.6,20,2.2 178.6,15.4,2 185,17.6,1.9 185.6,22.4,2.7'):
        q = [(x+up*-.3*(36-y)/20, y, w) for x, y, w in P(q)]; m, z = c.tube(q); L = nd.distance_transform_edt(m); c.paint(m, z*1.2+.7*np.cos(c.V*1.3+c.U*.7), BRN, amb=.26, tone=.9, rim=RIM, shade=None, edge=1)
    # 脑壳：光的，硬的，顶上一道缝往下劈成两股（毛虫的脑门都这样）
    m = c.mask(SKULL); z = c.puff(m, .92, 2.4)
    for (x, y), a, b, h in (((146, 66), 17, 14, 5), ((178, 66), 13, 13, 4), ((130, 90), 15, 11, 4), ((150, 44), 30, 10, 2)): z += h*np.exp(-((c.U-x)/a)**2-((c.V-y)/b)**2)
    f = c.noise(17, 11, 5); g = c.noise(5, 4, 12); sc, t = c.scales(4.6, .55, 14); z += sc
    for q, w, d in (('155,33 157.6,42 160,51 161,58', 1.4, 2.4), ('161,58 157.6,66 156,76 153,84', 1.3, 1.7), ('161,58 165,66 167,75', 1.2, 1.4), ('114,70 121,74 126,84 125,97', 1.8, 1.8), ('134,54 141,51.6 149,53', 1.4, 1.1), ('136,49.6 143,47.4 151,49', 1.2, .8), ('170,52.6 177,51.4 184,53.6', 1.4, 1.1), ('130,80.6 138,84 146,85', 1.2, 1.3), ('135,86 141,88.6 147,89', 1.1, 1)): z += c.groove(q, w, d)
    c.paint(m, z, SKN, amb=.15, tone=f*.7+g*.35+t*.2, rim=RIM, shade=(0, 2, 2), edge=1)
    d_ = np.hypot((c.U-128)/12, (c.V-88)/7.6)+c.noise(6, 5, 6)*.16; q = (d_ < 1) & m; r = c.idx.copy(); c.rid[q] = c.rix(CHK); c.idx[q] = np.clip(r[q]+(d_[q] < .55), 0, 8)                              # 腮红：一块斑，边上不齐
    for x, y, w in ((121, 60, 1.6), (125.6, 53.6, 1.2), (133, 43.6, 1.5), (141, 41, 1), (171, 43, 1.3), (187.6, 58, 1.2), (118.6, 66.6, 1)): q = c.mask(f'{x-w},{y} {x},{y-w*.8} {x+w},{y} {x},{y+w*.9}'); c.add(q & m, -2)                                   # 几粒痣
    for i, (ex, w) in enumerate(EYES):
        L = max(0, LID[e]+((3 if i == 0 else -2) if e == 'sus' else 0)); u = -5.6+L
        o = c.mask(f'{ex-w-3.4},{EY+1} {ex-w-.6},{EY-6.4} {ex-1},{EY-10} {ex+w-1},{EY-7.6} {ex+w+3},{EY} {ex+w-.4},{EY+6.6} {ex},{EY+9.6} {ex-w-.6},{EY+7}') & m; z = c.puff(o, 1.05, 1)
        for r_, g_ in ((0, 1.2), (2.8, .9)): z += c.groove(f'{ex-w-1.6},{EY-1-r_*.6} {ex-w*.5},{EY-6.8-r_*.6} {ex+w*.4},{EY-7-r_*.6} {ex+w+1.4},{EY-2-r_*.6}', .9, g_)
        for r_ in (7.4, 9.6): z += c.groove(f'{ex-w+1},{EY+r_-1} {ex+1},{EY+r_+.6} {ex+w-1},{EY+r_-1.6}', .9, 1.1)
        c.paint(o, z, SKN, amb=.21, tone=.3-(1.2 if e != 'you' else .6)*np.clip((EY-4-c.V)/5, 0, 1), shade=(-1, 1, 1))
        if L >= 8: z = f'{ex-w},{EY+.6} {ex-w*.5},{EY+3} {ex+w*.4},{EY+3.2} {ex+w},{EY+.8}'; c.line(z, INK); c.line(f'{ex-w+1},{EY+5} {ex},{EY+6.4} {ex+w-1},{EY+4.6}', -1); c.line(f'{ex-w+2},{EY-1} {ex+1},{EY+.6} {ex+w-1},{EY-1}', 1)
        else:
            lid = lambda d=0: [(ex-w, EY+.6+d), (ex-w*.6, EY+u*.72+d), (ex, EY+u+d), (ex+w*.62, EY+u*.74+d), (ex+w, EY+d)]; hole = c.mask(lid()+[(ex+w*.62, EY+4.4), (ex, EY+5.8), (ex-w*.6, EY+4.6)]); ln = c.mask(lid(-1.5)+[(ex+w*.64, EY+5.2), (ex, EY+6.8), (ex-w*.62, EY+5.4)])
            c.flat(ln & ~hole & (c.V < EY+1), INK); c.flat(ln & ~hole & (c.V >= EY+1), SKN[1]); c.cut(hole); c.line(lid(-2.6)[1:4], 1, m)
        # 白眉毛：一绺一绺往外撇，跟着眼神抬、压
        b = up+dict(sus=(4, -3), left=(0, 0)).get(e, (0, 0))[i]; s_ = -1 if i == 0 else 1; x0 = ex+(5 if i == 0 else -4); n = 7 if i == 0 else 6; hw = 17 if i == 0 else 13
        for k in range(n):
            p = k/(n-1); x = x0+s_*hw*p*.9; y = 56.4+b-5.4*np.sin(p*2.2)+p*p*3.4; ln_ = 7+3.6*np.sin(k*2.3+i)+3*p; a_ = np.radians(28-46*p+7*np.sin(k*1.7)); hair(c, [[(x, y+1.6, 2.1), (x+s_*np.cos(a_)*ln_*.55, y-np.sin(a_)*ln_*.55, 1.9), (x+s_*np.cos(a_-.5)*ln_, y-np.sin(a_-.25)*ln_*.8, .5)]], WHT, tone=-.2+(k % 3-1)*.35)
    return c
def jaw(f, deg=0.):
    """上唇一整片软皮，中间一道豁；嘴张开时里头两瓣小硬颚，下巴两边各垂一根小须"""
    d, u = JAW[f]; w = f == 4; c = Cv(deg=deg); dn = lambda q: [(x, y+d*np.clip((y-93)/10, 0, 1), *r) for x, y, *r in P(q)]; up = lambda q: [(x, y-u*np.clip((x-146)/12, 0, 1), *r) for x, y, *r in P(q)]
    j = c.mask(dn('146,95 156,97 172,99 187,96 189,102 184,109.4 172,113.6 159,112 149.6,105')); z = c.puff(j, .85, 1.4)+c.groove(dn('157,106.6 169,109 182,105.6'), 1.2, 1.4)+c.noise(4, 3, 9)*.4; c.paint(j, z, MUZ, amb=.13, tone=-1+c.noise(8, 5, 4)*.5, rim=RIM, shade=(-1, 2, 2), edge=1)
    if f:
        o = c.mask([(163, 95-u), (172, 93-u), (181, 95.6-u), (184, 100+d*.4), (180, 99.6+d), (171, 101+d), (163.6, 99+d), (160.6, 99+d*.4)]) if w else c.mask([(147, 92.6), (158, 95-u), (172, 96-u), (188, 94-u), (189, 97.4+d*.5), (183, 98.6+d*.9), (171, 100+d), (158, 98.4+d*.95), (149, 95.6+d*.5)])
        c.flat(o, GAP); i = nd.binary_erosion(o, border_value=1)
        if d > 3:
            q = c.mask(f'{161},{102+d} {164},{97.4+d*.62} {172},{96+d*.6} {180},{97.6+d*.6} {183},{102+d}') & i; c.paint(q, c.puff(q, .7, .8), RED, amb=.16, tone=-.2, shade=None)
            for x, s_ in ((157 if not w else 163.6, 1), (186 if not w else 181, -1)): m, z = c.tube([(x, 94-u, 3.4), (x+s_*1.6, 98-u+d*.3, 2.8), (x+s_*4.4, 100-u+d*.45, 1)]); c.paint(m & i, z, GLD, amb=.12, tone=-1.4, shade=None)                       # 两瓣硬颚
        l = nd.binary_dilation(o, np.ones((3, 3))) & ~o & j; l &= nd.shift(o, (1, 0), order=0) | nd.shift(o, (1, 1), order=0) | nd.shift(o, (1, -1), order=0); c.flat(l, MUZ[3])
    for q in ('152,102,2.3 148,106,2 146,111.6,1.7 147.4,117,1.3 150.4,118.4,.7', '187,101,2.1 190.6,105,1.9 192,110,1.6 190.6,114.6,1.2 188,115.6,.7'): m, z = c.tube(dn(q)); c.paint(m, z*1.2, SKN, amb=.22, tone=-.2, rim=RIM, shade=(-1, 1, 1), edge=1)                      # 嘴边的小须
    l = c.mask(up('144,90 148,84.6 155,81.6 163,81 168,79 176,79.4 184,82 191,85.6 195,91 192,96.6 184,98.6 177,97.4 173.4,95.4 168,97.8 158,99 149,97')); z = c.puff(l, .92, 1.4)+3*np.exp(-((c.U-171)/9)**2-((c.V-83+u)/5)**2)+c.groove(up('173.4,90 173.6,93 173.4,97'), 1.2, 1.7)+c.groove(up('159,83.6 164,87 171,88.6 179,87.4 184,84.4'), 1.1, 1.3)+c.noise(4, 3, 7)*.35          # 唇上头压着一小块硬片，豁口只在底边
    c.paint(l, z, MUZ, amb=.19, tone=c.noise(8, 6, 2)*.6-np.clip((c.V-94)/7, 0, 1)*1.1, rim=RIM, shade=(-1, 1, 2) if not f else (-1, 1, 1), edge=1)
    for x, y in ((154, 89.6), (159, 92.6), (163.6, 91), (183, 90.6), (187, 92.4)): c.line(up(f'{x},{y} {x+1},{y}'), -2, l)                                                                                       # 须根
    c.line(up('139,84.6 143.6,87.6 147,92.6 152,96.8') if not f else up('139,85.6 143.6,88 147,92'), BRN[1])
    if not f: c.line('150,97.4 158,99.8 167,98.8 173.4,96.6 179,98.6 187,98.6 193,95', BRN[0], c.rid >= 0)
    return c
def eyes():
    im = Image.new('RGBA', (56, 12)); d = ImageDraw.Draw(im); A = lambda c: rgb(c)+(255,)
    for o in (0, 20): d.rectangle([o, 0, o+19, 11], fill=A('#f4ead0')); d.rectangle([o, 0, o+19, 3], fill=A('#bfa283')); d.rectangle([o, 0, o+2, 11], fill=A('#d3bd9a')); d.rectangle([o, 9, o+19, 11], fill=A('#e0cfae'))
    for o, w in ((40, 7), (48, 6)): d.ellipse([o, 0, o+w-1, 7], fill=A('#2a1512')); d.ellipse([o+1, 1, o+w-2, 6], fill=A('#4d2a1c')); d.line([o+2, 6, o+w-3, 6], fill=A('#8c5630')); d.rectangle([o+2, 2, o+w-3, 5], fill=A('#170b0c')); d.rectangle([o+w-3, 1, o+w-2, 2], fill=A('#fff4d4'))
    return im
# ═════ 身子：一节一节的肚子，外头披着紫披肩，脖子上搭一条软尺
H2 = 160
def cloth(c, m, z, folds, R=PLU, tone=0., rim=PRM, seed=3, **k):
    for q, w, d in folds: z = z+c.groove(q, w, d, n=48)
    th = .32*np.cos(c.U*2.1+c.V*.5+c.noise(9, 9, seed)*3)*np.cos(c.V*1.9-c.U*.3)                           # 织纹：粗粗细细，不成格子
    return c.paint(m, z+th, R, tone=tone+c.noise(14, 10, seed)*.6+c.noise(3, 5, seed+1)*.35, rim=rim, **{**dict(amb=.15, shade=(-1, 2, 2), edge=1), **k})
def tape(c, q, w=3.6):
    """软尺：一条扁的，搭在布上。刻度从边上长出来，长短不一"""
    m, z = c.tube([(x, y, w) for x, y in P(q)]); c.paint(m, np.minimum(z, 2.2)*.6+c.noise(9, 9, 5)*.5, GLD, amb=.24, tone=.2, rim=['#efca98', '#fbe6bd'], shade=(-1, 2, 2), edge=1); L = curve(q, False, 14); g = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    for k, a in enumerate(np.arange(5, g[-1]-3, 6.4)):
        a += 1.1*np.sin(k*2.1); i = min(len(L)-2, int(np.searchsorted(g, a))); t = L[i+1]-L[i]; t = t/np.hypot(*t); n = np.array([-t[1], t[0]]); p = L[i]-n*(w-.6); c.line([tuple(p), tuple(p+n*(w*1.5 if k % 4 == 1 else w*.75))], GLD[0], m)
def yoke(c, s, clip=None):                                                                                 # 披肩翻出来的领子，压在胳膊上头
    m = c.mask(f'104,{116+s} 112,{105+s} 124,{101+s} 134,{107+s} 146,{119+s} 150,{128+s} 142,{137+s} 126,{139+s} 108,{134+s} 100,{126+s}'); cloth(c, m, c.puff(m, .8, 1.4), [(f'128,{106+s} 122,{116+s} 112,{127+s}', 2, 2.6), (f'136,{112+s} 132,{123+s} 124,{136+s}', 1.8, 2.4), (f'118,{106+s} 110,{114+s} 104,{122+s}', 1.6, 1.8)], tone=.5, clip=clip)
    m = c.mask(f'182,{108+s} 192,{103+s} 203,{108+s} 212,{120+s} 214,{132+s} 202,{138+s} 184,{137+s} 172,{131+s} 172,{121+s}'); cloth(c, m, c.puff(m, .8, 1.4), [(f'188,{108+s} 194,{120+s} 202,{134+s}', 1.8, 2.4), (f'180,{113+s} 182,{124+s} 188,{136+s}', 1.6, 2), (f'198,{108+s} 205,{117+s} 210,{128+s}', 1.5, 1.6)], tone=.5, seed=8, clip=clip)
def body(i):
    s = -i; c = Cv(W, H2); m = c.mask(f'58,176 62,150 70,{132+s} 84,{118+s} 104,{109+s} 130,{104+s} 160,{104+s} 190,{104+s} 214,{110+s} 232,{121+s} 243,138 248,158 250,176')
    cloth(c, m, c.puff(m, .5, 2.5), [(f'100,{112+s} 86,{130+s} 78,152 74,176', 3, 4), (f'108,{118+s} 98,138 94,158 92,176', 2.6, 3.4), (f'92,{113+s} 76,{130+s} 67,150', 2.2, 2.4), (f'212,{112+s} 224,{130+s} 230,152 232,176', 3, 4), (f'204,{120+s} 212,140 214,176', 2.4, 3)], tone=-.2, shade=None)
    # 肚子露出来的那几节：一节一节的软肉，下边沿压着上边沿
    b = c.mask(f'128,{118+s} 158,{124+s} 190,{117+s} 187,140 180,176 138,176 132,140')
    for k, y in enumerate((178, 163, 148, 133+s*.5)): r_ = nd.binary_erosion(b) & c.mask(f'118,{y-9} 140,{y-5} 160,{y-3.6} 180,{y-5} 200,{y-9} 200,{y+9} 160,{y+15} 118,{y+9}'); c.paint(r_, c.puff(r_, 1.1, 1.4)+c.groove(f'128,{y+1} 158,{y+5} 190,{y+1}', 1.2, 1)+c.noise(6, 4, 4+k)*.7, SKN, amb=.15, tone=-.1+c.noise(9, 6, 20+k)*.6, rim=None, shade=(0, -1, 2))
    q = b & ~nd.binary_erosion(b, iterations=3); c.add(q, -2); yoke(c, s)
    tape(c, f'126,{101+s} 134,{112+s} 140,{124+s} 140,140 136,176'); tape(c, f'187,{102+s} 184,{113+s} 179,{125+s} 179,138 184,152 183,176'); return c
# ═════ 胳膊：细，一节一节的虫腿，小臂上套着裁缝的套袖，三根细长的指头
def bone(c, q, tone=0., R=SKN, rim=RIM, seed=5, clip=None, shade=(-1, 1, 2)): m, z = c.tube(q); c.paint(m, z*1.15+c.noise(4, 4, seed)*.5, R, amb=.15, tone=tone+c.noise(7, 7, seed+1)*.5, rim=rim, shade=shade, edge=1, clip=clip); return m
def cuff(c, a, b, r, seed=11, k=1., tone=0.):
    """套袖：a 在胳膊肘，b 在手腕。两头抽着松紧，中间鼓，褶子从两头往中间散"""
    a, b = np.array(a, float), np.array(b, float); u = (b-a)/np.hypot(*(b-a)); p = np.array([-u[1], u[0]]); L = np.hypot(*(b-a)); at = lambda t, o: tuple(a+u*L*t+p*o*r); m, z = c.tube([(*at(0, 0), r*.70), (*at(.16, 0), r*.95), (*at(.45, .05), r*1.08), (*at(.76, 0), r*.93), (*at(.93, 0), r*.68)])
    F = [([at(.95, o), at(.72+.06*np.sin(o*9), o*1.12), at(.46+.1*np.cos(o*7), o*1.1+.06)], 1.3*k, 2.0*k) for o in (-.72, -.3, .1, .52, .86)]+[([at(.0, o), at(.2, o*1.15), at(.4-.06*np.sin(o*8), o*1.05-.05)], 1.3*k, 1.8*k) for o in (-.55, -.08, .4, .8)]
    cloth(c, m, z, F, tone=tone+.3, seed=seed); e = [(*at(.95, -.62), 2.1*k), (*at(.985, 0), 2.5*k), (*at(.95, .62), 2.1*k)]; q, y = c.tube(e); c.paint(q, y, PLU, amb=.2, tone=1+tone, rim=PRM, shade=(-1, 1, 2), edge=1); return u
def hand(c, x, y, deg, fing, back=1, k=1., tone=0., ln=1.36, w=3.5, big=0):
    """掌小，指头长：一根指头三节，跟虫腿一样，每一节根上粗、往外收，关节上一道环缝；从掌往外越来越深，尖上一个黑钩"""
    a = np.radians(deg); d = lambda r, t, x0=x, y0=y: (x0+k*r*np.sin(a+np.radians(t)), y0-k*r*np.cos(a+np.radians(t))); B = [d(np.hypot(9, o), np.degrees(np.arctan2(o, 9))) for o in (-5.6, 0, 5.6)]; rm = RIM if big else None
    def finger(j):
        sp, l, cv = fing[j]; l = l*ln*(1.06 if j == 1 else 1); sp = sp*1.25; p0 = B[j]; T = [(sp-cv*.2, .44), (sp+cv*.9, .34), (sp+cv*1.6, .26)]; Q = [p0]
        for t_, s_ in T: Q.append(d(l*s_, t_, *Q[-1]))
        t3 = sp+cv*2.2; m, z = c.tube([(*d(5.2, t3, *Q[3]), .6*k), (*d(2, sp+cv*1.9, *Q[3]), 1.3*k), (*Q[3], 1.9*k)]); c.paint(m, z*1.2, CLAW, amb=.24, tone=.6, rim=rm, shade=(-1, 1, 1), edge=1)
        for n_ in (2, 1, 0):                                                                                     # 外头的先画，里头一节套在外头
            t_, s_ = T[n_]; g = l*s_; r0 = (w, w-.3, w-.8)[n_]*k; m, z = c.tube([(*Q[n_], r0*.86), (*d(g*.3, t_, *Q[n_]), r0*1.0), (*d(g*.72, t_, *Q[n_]), r0*.80), (*Q[n_+1], r0*.98)]); al = (c.U-Q[n_][0])*np.sin(a+np.radians(t_))-(c.V-Q[n_][1])*np.cos(a+np.radians(t_))
            c.paint(m, z*1.15+c.noise(2.4*k, 5*k, 7+n_)*.3*k, SKN, amb=.17, tone=tone+(0, -.9, -1.8)[n_]-np.exp(-((al-.3*k)/(1.0*k))**2)*1.8, rim=rm, shade=(-1, 1, 2), edge=1)
    if back: [finger(j) for j in range(3) if fing[j][1]]
    m, z = c.tube([(*d(-5, 0), 4.6*k), (*d(1, 0), 5.2*k), (*d(6.4, 0), 7.4*k), (*d(9.4, 0), 6.6*k)]); z = z*1.05+c.noise(4*k, 4*k, 15)*.5*k
    if back: z = z+sum(1.1*k*np.exp(-(c.far([d(1, 0), d(6, np.degrees(np.arctan2(o*.7, 6))), B[q_]], n=30)/(1.5*k))**2) for q_, o in enumerate((-4, 0, 4)))+c.groove([d(3, -75), d(1, 0), d(3, 75)], .9*k, .8*k)          # 三道筋通到三根指头
    else: z = z-1.6*k*np.exp(-(np.hypot(c.U-d(6, 0)[0], c.V-d(6, 0)[1])/(3.6*k))**2)+c.groove([d(6, -70), d(3.4, -10), d(6, 60)], .9*k, .7*k)
    al = ((c.U-x)*np.sin(a)-(c.V-y)*np.cos(a))/k; c.paint(m, z, SKN, amb=.16, tone=tone+(.1 if back else .6)-np.clip((al-6)/6, 0, 1)*.6, rim=RIM if big else None, shade=(-1, 1, 2), edge=1)
    for j in range(3):
        if fing[j][1] and not back: finger(j)
        if not fing[j][1]:                                                                                       # 蜷着的：第一节往外拱，第二节折回来，钩子扣在掌上
            o = (-5.4, 0, 5.4)[j]; p0 = d(np.hypot(9, o), np.degrees(np.arctan2(o, 9))); p1 = d(np.hypot(14.6+(j == 1), o*1.12), np.degrees(np.arctan2(o*1.12, 14.6))); p2 = d(np.hypot(6.4, o*.86), np.degrees(np.arctan2(o*.86, 6.4))); m, z = c.tube([(*p0, 3.2*k), (*p1, 3.0*k)]); c.paint(m, z, SKN, amb=.17, tone=tone-.3, rim=rm, shade=(-1, 1, 1), edge=1)
            m, z = c.tube([(*d(4, 180, *p2), .7*k), (*p2, 1.5*k)]); c.paint(m, z, CLAW, amb=.24, tone=.6, shade=(-1, 1, 1)); m, z = c.tube([(*p1, 2.9*k), (*d(4.4, 180+o, *p1), 2.4*k), (*p2, 2.2*k)]); al = (c.U-p1[0])*np.sin(a)-(c.V-p1[1])*np.cos(a); c.paint(m, z*1.2-1.2*np.exp(-((al+4.2*k)/(.8*k))**2)*(k > 1.5), SKN, amb=.17, tone=tone-1-.3*(j == 0)+np.clip((al+4.2*k)/k, -1, 0)*(k > 1.5)*.8, rim=rm, shade=(-1, 1, 2), edge=1)
def drape(c, s=0, clip=None):                                                                             # 披肩搭在肩头那一片，胳膊从底下伸出来
    m = c.mask(f'118,{106+s} 104,{109+s} 90,{116+s} 80,{126+s} 75,138 80,143 92,142 102,146 112,150 122,146 128,126'); cloth(c, m, c.puff(m, .78, 1.6), [(f'108,{112+s} 96,{122+s} 88,140', 2, 2.8), (f'118,{116+s} 108,130 103,146', 2, 2.8), (f'98,{114+s} 86,{125+s} 79,138', 1.6, 1.8)], tone=.15, clip=clip)
S_ = (97, 122)
def arm(i):
    n, e, w, deg, back, fg = POSE[i]; c = Cv(W, H2)
    if n == 'rest': bone(c, [(98, 128, 8), (86, 144, 8.6), (80, 160, 8), (78, 180, 8)]); drape(c, clip=c.U < 117); yoke(c, 0, c.U < 119); return c
    e, w = np.array(e, float), np.array(w, float); u = (w-e)/np.hypot(*(w-e)); bone(c, [(*S_, 9), (*((np.array(S_)+e)/2+[1, 3]), 8), (*(e+[2, 0]), 7.6)], -.4); drape(c, clip=c.U < 117); yoke(c, 0, c.U < 119); bone(c, [(*(e+[1, 1]), 7.8), (*(e+u*8), 6.6), (*(w-u*3), 4.8)]); cuff(c, e+u*3, w-u*4, 11.6); hand(c, *w, deg, fg, back); return c
# ═════ 抱着的布：一卷白的一卷红的，竖着夹在胳膊弯里
def roll(c, a, b, r, R, turn, seed, rim=RIM, band=None):
    a, b = np.array(a, float), np.array(b, float); u = (b-a)/np.hypot(*(b-a)); p = np.array([-u[1], u[0]]); L = np.hypot(*(b-a)); at = lambda t, o: tuple(a+u*L*t+p*r*o)
    m = c.mask([at(0, 1), at(0, 1), at(.2, .95), at(.55, 1.05), at(1, 1), at(1, 1), at(1, -1), at(1, -1), at(.6, -1.0), at(.25, -1.03), at(0, -1), at(0, -1)], False); o = ((c.U-a[0])*p[0]+(c.V-a[1])*p[1])/r; t = ((c.U-a[0])*u[0]+(c.V-a[1])*u[1])/L
    z = r*np.sqrt(np.clip(1-o*o*.96, 0, 1))+c.groove([at(.16, .95), at(.27, .4), at(.33, -.2), at(.3, -.8)], 2.2, 1.6)+c.groove([at(.62, .9), at(.52, .3), at(.55, -.3), at(.66, -.95)], 2.4, 1.6)+c.groove([at(.05, -.45), at(.3, -.52), at(.6, -.44), at(1, -.5)], 1.2, 2.4)
    c.paint(m, z, R, amb=.17, tone=c.noise(12, 9, seed)*.5+.25*np.cos(c.V*2.1+c.noise(9, 9, seed)*3), rim=rim, shade=(-1, 2, 2), edge=1)
    if band: # 布边上织的两道颜色，绕着卷走
        for t0, w in band: q = m & (np.abs((t-t0)*L-r*.40*np.sqrt(np.clip(1-o*o, 0, 1))) < w); i = c.idx.copy(); c.rid[q] = c.rix(PLU); c.idx[q] = np.clip(i[q], 1, 6)
    E = lambda k: [tuple(a+p*r*k*np.cos(h)-u*r*.42*k*np.sin(h)) for h in np.linspace(0, 2*np.pi, 14, endpoint=False)]; n = c.mask(E(1.0)); c.paint(n, c.noise(4, 4, seed)*.4, R, amb=.40, tone=.4, rim=rim, shade=None); w = nd.distance_transform_edt(n)                # 卷头：一层裹一层
    s = [(tuple(a+p*r*k*np.cos(h)-u*r*.42*k*np.sin(h)), k) for h, k in ((x, .84-.60*x/turn) for x in np.linspace(.6, turn, 60))]; c.line([q for q, _ in s], R[1], n); q_ = c.mask(E(.17)); c.flat(q_ & n, R[0])
def basket(f):
    l = (0, 0, 0, 5, 9)[f]; r_ = {1: (1, 2), 2: (0,)}.get(f, ()); c = Cv(W, H2); bone(c, [(208, 122, 9), (236, 121, 8.8), (262, 128, 8.8), (276, 146, 8.4)], -.5, seed=13)
    m = c.mask('192,106 206,107 222,111 238,119 249,130 252,141 243,146 230,143 214,147 198,142'); cloth(c, m, c.puff(m, .7, 1.6), [('204,112 218,122 226,142', 2, 2.8), ('216,112 234,122 243,142', 2, 2.6)], tone=.1, seed=8); yoke(c, 0, c.U > 191)
    roll(c, (251, 98-l), (240, 184-l), 13, RED, 11, 31); roll(c, (225, 90-l), (219, 184-l), 16, LIN, 13, 41, band=((.10, 1.3), (.16, .8)))
    bone(c, [(276, 146, 8.6), (270, 154-l*.3, 8), (256, 153-l*.6, 7)], .1, seed=19); cuff(c, (270, 154-l*.4), (232, 149-l*.95), 10.6, 23); hand(c, 231, 147-l, -84, [((-20, 0, 18)[j]-(12 if j in r_ else 0)*(1 if j else -1), 13, (18 if j in r_ else (-12, -8, 2)[j])) for j in range(3)], 1, 1., .1); return c
# ═════ 伸进包里的那只：套袖跟原来的绿袖子一样宽，占的地方一样；手是细的
def reach(i):
    deg, fg = REACH[i]; c = Cv(160, 480); K = 2.05; X = 80+(180-deg)*.12
    m, z = c.tube([(83, -40, 27), (79, 40, 26), (83, 120, 27.4), (79, 200, 26), (82, 280, 27.6), (80, 340, 26.6), (80, 376, 20)]); F = [([(80+o*19, 392), (80+o*25, 360+6*np.sin(o*9)), (80+o*24+2, 318+16*np.cos(o*7))], 2.4, 4.4) for o in (-.8, -.4, -.02, .36, .74)]
    F += [([(56, y+8), (68, y-3), (84, y-6), (98, y-15)], 2.8, 4.2) for y in (298, 196, 84)]+[([(106, y-4), (95, y+5), (80, y+9), (70, y+7)], 2.6, 3.8) for y in (252, 146, 34)]
    cloth(c, m, z, F, tone=.2-np.clip((372-c.V)/150, 0, 1)*1.7, seed=11, rim=PRM); q, y = c.tube([(60, 381, 5), (70, 386, 6), (80, 387.6, 6.2), (90, 386, 6), (100, 381, 5)]); hand(c, X, 397, deg, fg, 1, K, ln=.84, w=4.1, big=1)
    c.paint(q, np.minimum(y, 4)*1.1+sum(c.groove([(80+o*20, 376), (80+o*21, 394)], 1.3, 1.6, n=20) for o in (-.82, -.5, -.1, .3, .72)), PLU, amb=.2, tone=.8, rim=PRM, shade=(-1, 2, 2), edge=1); c.line('59,383 70,388 80,389.6 90,388 101,383', GLD[4], q); c.line('59,384 70,389 80,390.6 90,389 101,384', GLD[2], q); c.rid[476:] = -1; return c
def sheets():
    return dict(portrait_body=grid([[body(i) for i in range(3)]]), portrait_basket=grid([[basket(i) for i in range(5)]]), portrait_arm=grid([[arm(i) for i in range(16)]]), portrait_head=grid([[head(e, t) for e in EXPR] for t in TILT]), portrait_jaw=grid([[jaw(i, t) for i in range(5)] for t in TILT]), portrait_eyes=eyes(), reach=grid([[reach(i) for i in range(6)]]))
def save(who, A):
    from pathlib import Path; D = Path(__file__).resolve().parents[2]/'art/steal/新'/who; D.mkdir(parents=True, exist_ok=True); old = D.parents[1]
    for n, im in A.items(): z = Image.open(old/f'{n}.png'); assert im.size == z.size, (n, im.size, z.size); a = np.array(im)[..., 3]; assert set(np.unique(a)) <= {0, 255}, n
    for n, im in A.items(): im.save(D/f'{n}.png'); print(n, im.size, len(im.getcolors(1 << 16)))
if __name__ == '__main__' and sys.argv[1:] == ['出']: save('cloth_seller', sheets())
