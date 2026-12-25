"""鼾叔（卖罐子的陆龟）的半身像 → 云/art/steal/新/jar_seller/portrait_*.png。跟街上的小人是同一位：灰绿格子壳、灰褐皮、浅黄胸甲、
头上扣一只磕了角的旧罐子盖。格数、尺寸、眼睛的位置、手的姿势照本2兔那套（cloud_steam/scripts/steal_game.gd、tools/steal_portrait_art.py）。
python3 -B face_han.py 看 → 只出预览；python3 -B face_han.py 出 → 写正式图"""
import sys; from pathlib import Path; from face_kit import *
SKN = ramp(60, .062, [.25, .33, .41, .49, .57, .65, .73, .80, .87], 20); SHL = ramp(122, .040, [.22, .29, .36, .43, .50, .57, .65, .73], -40); PLA = ramp(78, .062, [.30, .40, .50, .59, .67, .75, .82, .88], 22)
HRN = ramp(66, .056, [.28, .37, .46, .55, .64, .73, .81, .88], 20); CLA = ramp(42, .078, [.24, .31, .38, .45, .52, .59, .66, .73], 16); CHK = ramp(46, .070, [.27, .35, .43, .51, .58, .65, .72, .79, .85], 12); RIM = ['#d9a878', '#efca98', '#fbe6bd']; TNG = ramp(24, .080, [.30, .40, .50, .59, .67], 10)
INK, GAP = '#2a1812', '#1d0f0e'; EYES = ((146, 9), (176, 7)); EY = 68; TILT = (-6, -3, 0, 3, 6); EXPR = ('open', 'half', 'closed', 'left', 'sus', 'you'); LID = dict(open=2, half=5, closed=8, left=2, sus=2, you=0); JAW = ((0, 0), (3, 0), (6, 1), (11, 2), (8, 1))
SKULL = '112,58 111,74 115,88 124,98 138,104 156,107 174,104 187,97 193,87 194,76 190,64 187,52 170,45 130,45'; BEAK = '153,92 156,86 163,82 173,80.6 183,82.4 190,87 193,93 191,97 185,98 180,103! 175.6,99 167,97.4 158,97.6 153.6,96'
def beak_line(): return '125,90 133,94.6 142,96.4 152,95.6 166,96.6 174.6,99'
def head(e, deg=0.):
    dx, dy = dict(left=(-3, 0), sus=(1, -1), you=(0, -1)).get(e, (0, 0)); c = Cv(dx=dx, dy=dy, deg=deg)
    # 脖子：皮松，一圈一圈的褶往下坠
    n = c.mask('130,88 128,102 125,112 130,122 143,128.4 159,129.6 174,126.6 186,119 188,109 184,98 178,90 150,92'); z = c.puff(n, .62, 2); sc, t = c.scales(5.4, .9, 3); z += sc
    for q, w, d in (('117,101 134,111 156,114 178,110 196,100', 2.2, 3.2), ('116,108 132,118 156,121.6 178,117.6 197,107', 2.2, 3.4), ('118,116 134,124.6 156,128 176,124.6 196,115', 2, 3), ('150,104 153,112 150,120', 1.6, 1.4)): z += c.groove(q, w, d)
    c.paint(n, z, SKN, amb=.10, tone=t*.35-.5, rim=RIM, shade=(-1, 2, 2), edge=1)
    # 头：扁而宽，眉骨和颧骨鼓出来
    m = c.mask(SKULL); z = c.puff(m, .60, 2.4)
    for (x, y), a, b, h in (((146, 66), 17, 13, 7), ((178, 66), 13, 12, 6), ((131, 90), 15, 9, 4), ((171, 84), 16, 12, 5)): z += h*np.exp(-((c.U-x)/a)**2-((c.V-y)/b)**2)
    sc, t = c.scales(7.4, 2.3, 11); gp = c.gap*np.clip(.55+c.noise(16, 12, 3), 0, 1); cell = c.cell; k = np.clip(np.hypot((c.U-146)/15, (c.V-68)/11)-.8, 0, 1)*np.clip(np.hypot((c.U-176)/12, (c.V-68)/11)-.8, 0, 1); z += sc*(.25+.75*np.minimum(1, k*4)); f = c.noise(13, 9, 5)
    for q, w, d in (('118,82 126,79 134,80.6 142,84', 1.4, 1.6), ('160,60 161,68 158,76', 1.8, 2.2), ('135,58 132,63 130,69 131,75', 1.3, 1.5), ('131,60 127,66 126,72', 1.2, 1.2), ('139,86 146,89 152,88', 1.2, 1.2)): z += c.groove(q, w, d)
    hat_ao = np.clip((66-c.V-(c.U-150)*.03)/9, 0, 1)*2.6
    c.paint(m, z, SKN, amb=.15, tone=t*.7+f*.6-hat_ao-gp*1.1*k.clip(0, .4)*2.5, rim=RIM, shade=(0, 1, 2), edge=1)
    # 腮上那片橘色的斑，跟街上一样；一片片鳞各有深浅
    q = (np.hypot((cell[..., 0]-127)/11, (cell[..., 1]-86)/6.4) < 1) & m; r = c.idx.copy(); c.rid[q] = c.rix(CHK); c.idx[q] = r[q]
    # 耳朵：龟没有耳廓，只有一片圆鼓膜
    q = c.mask('115,69 119,65 124.6,66 127,71 125,77 119.6,78.4 115.6,75'); c.paint(q, c.puff(q, .5, .8)-1.2*np.exp(-(c.far('115,69 119,65 124.6,66 127,71 125,77 119.6,78.4 115.6,75', True)/1.2)**2), SKN, amb=.16, tone=-.4, shade=None); c.line('116,76 120,78.6 125.4,77', 1)
    # 眼睛
    for i, (ex, w) in enumerate(EYES):
        L = max(0, LID[e]+((3 if i == 0 else -2) if e == 'sus' else 0)); up = -5+L; R = 7 if i == 0 else 6
        o = c.mask(f'{ex-w-4},{EY+1} {ex-w-1},{EY-6} {ex-2},{EY-10} {ex+w-1},{EY-7.4} {ex+w+3.4},{EY} {ex+w},{EY+6.6} {ex},{EY+9.4} {ex-w-1},{EY+7}') & m; z = c.puff(o, 1.0, 1)                         # 一整圈眼皮，鼓着
        for r_, g in ((0, 1.3), (3, 1.1)): z += c.groove(f'{ex-w-2},{EY-1-r_*.6} {ex-w*.5},{EY-6.6-r_*.6} {ex+w*.4},{EY-6.8-r_*.6} {ex+w+1.6},{EY-2-r_*.6}', .9, g)
        z += c.groove(f'{ex-w+1},{EY+7.4} {ex+1},{EY+8.6} {ex+w-1},{EY+6.4}', 1, 1.2)
        c.paint(o, z, SKN, amb=.20, tone=.35-(1.3 if e != 'you' else .7)*np.clip((EY-4-c.V)/5, 0, 1), shade=(-1, 1, 1))
        if L >= 8: z = f'{ex-w},{EY+.6} {ex-w*.5},{EY+3} {ex+w*.4},{EY+3.2} {ex+w},{EY+.8}'; c.line(z, INK); c.line(f'{ex-w+1},{EY+5} {ex},{EY+6.4} {ex+w-1},{EY+4.6}', -1); c.line(f'{ex-w+2},{EY-1} {ex+1},{EY+.6} {ex+w-1},{EY-1}', 1); continue
        lid = lambda d=0: [(ex-w, EY+.6+d), (ex-w*.6, EY+up*.72+d), (ex, EY+up+d), (ex+w*.62, EY+up*.74+d), (ex+w, EY+d)]; hole = c.mask(lid()+[(ex+w*.62, EY+4), (ex, EY+5.4), (ex-w*.6, EY+4.2)]); ln = c.mask(lid(-1.5)+[(ex+w*.64, EY+4.8), (ex, EY+6.4), (ex-w*.62, EY+5)])
        c.flat(ln & ~hole & (c.V < EY+1), INK); c.flat(ln & ~hole & (c.V >= EY+1), SKN[1]); c.cut(hole); c.line(lid(-2.6)[1:4], 1, m)
    for q in ('133,66 129,64 126,61.6', '132.6,70 128,70.4', '133.4,73.6 130,76'): c.line(q, -2, m)
    # 鼻梁往喙上过渡的几片大鳞
    q = c.mask('155,74 160,68 167,68 172,73 176,80 172,84 163,84.6 156,81'); c.paint(q, c.puff(q, .5, .8)+c.groove('156,77 164,75 174,77', .8, 1)+c.groove('165,75 166,80 165,85', .8, .9), SKN, amb=.2, tone=.4, shade=(-1, 1, 1))
    lidhat(c, dict(you=-2, sus=-1).get(e, 0)); return c
def lidhat(c, up=0):
    """旧罐子的盖：圆顶、一圈圈拉坯的纹、顶上一个揪；右前头磕掉一块，左边淌过一道绿釉"""
    v = lambda q: [(150+(x-150)*np.cos(-.07)-(y-46)*np.sin(-.07), 46+up+(x-150)*np.sin(-.07)+(y-46)*np.cos(-.07)) for x, y in ((x, y if y > 46 else 46+(y-46)*.87) for x, y in P(q))]
    chip = '212,24 188.4,38 189.6,43 192,47.4 186,49.6 187,53 179.6,54.6 178,62 212,64'
    b = c.mask(v('99,47 103,41.6 122,37 150,35.4 178,37 197,41.6 201,47 197,52.6 178,57 150,58.6 122,57 103,52.6')); un = c.mask(v('104,50 122,54 150,55.6 178,54 196,50 194,55.4 178,60 150,61.6 122,60 106,55.6')); br = c.mask(v(chip), False)
    c.paint(un & ~br, np.zeros(un.shape), CLA, amb=.12, key=.1, fill=0, shade=(0, 1, 2))                                                                                             # 盖子底下朝我们的那一圈，全在暗里
    top = c.mask(v('110,45 112,35 121,25 136,18.4 150,16.6 164,18.4 179,25 188,35 190,45 176,50 150,52 124,50')); U, V = c.U-150, c.V-46-up; Uc, Vc = U*np.cos(.07)-V*np.sin(.07), U*np.sin(.07)+V*np.cos(.07)
    z = c.puff(b, .5, 2)+5*np.exp(-(np.hypot(Uc/47, (Vc)/9)-1)**2*60); no = c.noise(16, 5, 9)
    c.paint(b & ~br, z, CLA, amb=.22, tone=no*.9, rim=RIM, shade=None)
    for k in (.93, .84): c.line(v(' '.join(f'{150+51*k*np.cos(a)},{47+11.4*k*np.sin(a)}' for a in np.linspace(.12, np.pi-.12, 12))), -1, b)
    z = c.puff(top, .86, 1.6)
    for k in (.90, .74, .70, .52, .34): h = 50-33.4*(1-k*k)**.5; z += c.groove(v(' '.join(f'{150+40*k*np.cos(a)},{h+ (8*k)*np.sin(a)}' for a in np.linspace(-.1, np.pi+.1, 14))), 1.1, 1.1)
    c.paint(top, z, CLA, amb=.17, tone=no*.8+c.noise(5, 3, 21)*.5, rim=RIM, shade=(-1, 1, 2), edge=1)
    g = c.mask(v('127,23 134,17.6 143,15.6 145,20 141,24 140.6,33 138,37 135.4,33 134.6,26 131.6,28 130.6,40 128,44.6 125,40 124.6,31 121,35 118.4,33 121,27')) & top; i = c.idx.copy(); c.rid[g] = c.rix(ramp(108, .056, [.27, .34, .41, .48, .55, .62, .69, .76], -20)); c.idx[g] = np.clip(i[g]+1, 0, 7); c.line(v('141,18.4 133,21.6 128,26.4 127,31'), 2, g)     # 淌下来的旧釉
    kn = c.mask(v('140,20 142.6,16 140.4,12.4 142,8.6 150,6.6 158,8.6 159.6,12.4 157.4,16 160,20 150,22')); c.paint(kn, c.puff(kn, .95, 1)+c.groove(v('140,16.4 150,18.4 160,16.4'), 1.1, 2), CLA, amb=.2, tone=.2, rim=RIM, shade=(-1, 2, 2))
    if br.any():                                                                                                                                                                    # 磕掉的口子：露出里头没烧透的浅泥，边上厚度看得见
        e = nd.binary_dilation(br, iterations=2) & (b | un) & ~br; c.rid[e] = c.rix(CHK); c.idx[e] = np.where(c.V[e] < 49, 7, 5)
def jaw(f, deg=0.):
    """喙和下巴：嘴张开时下巴往下掉，喙跟着抬一点。没有牙，舌头厚"""
    d, u = JAW[f]; c = Cv(deg=deg); w = f == 4; dn = lambda q: [(x, y+d*np.clip((y-90)/12, 0, 1)*(1 if x > 136 else max(0, (x-122)/14))) for x, y in P(q)]
    x1 = 184 if not w else 180; j = c.mask(dn('124,90 132,94 142,96 154,95 172,96 186,95 188,101 183,109 172,115 156,116.6 140,113 129,104')); z = c.puff(j, .75, 1.6); sc, t = c.scales(5.2, 1.1, 17); z += sc+c.groove(dn('136,106 150,112 166,112.6'), 1.4, 1.6)
    c.paint(j, z, SKN, amb=.13, tone=t*.4-.2, rim=RIM, shade=(-1, 2, 2), edge=1)
    h = c.mask(dn('156,99 164,98 176,99 187,97 186,103 179,108 169,109.4 160,106.4')); c.paint(h, c.puff(h, .8, 1)+c.groove(dn('160,104 169,106.4 180,104.6'), 1, .8), HRN, amb=.12, tone=-.5+c.noise(7, 4, 8)*.5, rim=RIM, shade=(-1, 1, 1))              # 下喙
    if f:
        if w: o = c.mask(f'{160},{99} 163,{95-u} 171,{94-u} 179,{96-u} 182,{101+d*.3} 179,{100+d} 171,{101.6+d} 163,{99.6+d}'); c.flat(nd.binary_dilation(o) & (c.rid >= 0), HRN[1])
        else: o = c.mask([(130, 93.4), (142, 95), (156, 94-u), (184, 94-u), (184.6, 97.6+d*.5), (180, 99.6+d*.92), (168, 100.6+d), (154, 99+d*.95), (140, 97.6+d*.6)])
        c.flat(o, GAP); q = c.mask(f'{158 if not w else 163},{101+d} {160 if not w else 164},{96.6+d*.62} {168 if not w else 170},{95+d*.55} {177},{96.6+d*.6} {181},{101+d}') & nd.binary_erosion(o, border_value=1)
        if d > 3: c.paint(q, c.puff(q, .7, .8)+c.groove(f'169,{95+d*.5} 168.6,{101+d}', 1, 1.1), TNG, amb=.16, tone=-.3, shade=None)
        if not w: lp = nd.binary_dilation(o, np.ones((3, 3))) & ~o & j; lp &= nd.shift(o, (1, 0), order=0) | nd.shift(o, (1, 1), order=0) | nd.shift(o, (1, -1), order=0); c.flat(lp & (c.U > 131), HRN[3])     # 下唇的边：连着的一条
    up = lambda q: [(x, y-u*np.clip((x-136)/20, 0, 1)) for x, y in P(q)]
    l = c.mask(up('124,88.6 132,88 142,90 153,87 156,96.4 151,96.6 142,97.4 132,95.2')); z = c.puff(l, .55, 1); sc, t = c.scales(5, .8, 23); c.paint(l, z+sc, SKN, amb=.18, tone=t*.3, shade=(0, 1, 2) if not f else None)                                    # 上唇那条皮，盖住嘴角
    c.line(up('124,90 132,95 142,97.4 152,96.6'), INK if not f else SKN[1])
    b = c.mask(up(BEAK)); z = c.puff(b, .95, 1.4)+c.groove(up('154,93.6 161,89.6 171,87.6 182,88.6 192,93.6'), 1.1, 1.0)+c.groove(up('174,80 177,88 180,100'), 2.4, -1.2); no = c.noise(4.4, 9, 31)
    c.paint(b, z, HRN, amb=.20, tone=-.35+no*.9-np.clip((c.V-93)/8, 0, 1)*1.2, rim=RIM, shade=(-1, 1, 1), edge=1)
    for x, y in ((170, 85.4), (179.6, 85.8)): q = c.mask(up(f'{x-1.6},{y+.6} {x-.2},{y-1} {x+1.6},{y-.6} {x+1},{y+.8}')); c.flat(q, INK); c.line(up(f'{x-2},{y+2} {x+1},{y+2.4}'), 1, b)                                                                  # 两个鼻孔
    if not f: c.line(up('152,96.8 160,98.2 168,98.4 175.6,100 179.6,103.6'), INK, c.rid >= 0)
    return c
def eyes():
    im = Image.new('RGBA', (56, 12)); d = ImageDraw.Draw(im); A = lambda c: rgb(c)+(255,)
    for o in (0, 20): d.rectangle([o, 0, o+19, 11], fill=A('#ecd9ae')); d.rectangle([o, 0, o+19, 3], fill=A('#b58f68')); d.rectangle([o, 0, o+2, 11], fill=A('#c9a67c')); d.rectangle([o, 9, o+19, 11], fill=A('#d8bd8e'))
    for o, w in ((40, 7), (48, 6)): d.ellipse([o, 0, o+w-1, 7], fill=A('#3a1d12')); d.ellipse([o+1, 1, o+w-2, 6], fill=A('#8a4a1c')); d.line([o+2, 6, o+w-3, 6], fill=A('#c98436')); d.rectangle([o+2, 2, o+w-3, 5], fill=A('#170b0c')); d.rectangle([o+w-3, 1, o+w-2, 2], fill=A('#fff4d4'))
    return im

# ═════ 身子：壳从背后拱出来，前头是浅黄的胸甲，脖子根上堆着松皮
H2 = 160
def shell(c, s):
    m = c.mask(f'50,176 52,148 58,{126+s} 70,{107+s} 88,{94+s} 110,{87+s} 140,{84+s} 176,{86+s} 208,{94+s} 230,{108+s} 243,128 248,150 248,176'); z = c.puff(m, .62, 2.5); no = c.noise(12, 12, 4)
    def grown(q, seed):                                                                                       # 一块盾片：中间鼓，外头一圈一圈的年轮
        q = P(q); k = c.mask(q, False) & m; cx, cy = np.mean(q, 0); e = nd.distance_transform_edt(np.pad(k, 1, mode='edge'))[1:-1, 1:-1]; return k, 3.4*np.minimum(1, e/4)**.6+1.15*np.cos(e*1.5+c.noise(9, 9, seed)*1.5)*np.clip(1-e/20, .35, 1)
    tn = np.zeros(m.shape); all_ = np.zeros(m.shape, bool)
    for j, q in enumerate((f'62,{113+s} 78,{99+s} 96,{91.6+s} 104,{104+s} 96,{121+s} 76,{126+s}', f'54,{130+s} 60.6,{116+s} 74,{128.6+s} 94,{124+s} 98,144 88,158 66,157 53,147', f'52,150 65,159.6 88,161 92,180 48,180', f'100,{90.6+s} 128,{85.6+s} 160,{85+s} 164,{104+s} 134,{112+s} 108,{106+s}', f'164,{85+s} 196,{90+s} 214,{98+s} 206,{114+s} 178,{110+s} 168,{102+s}', f'217,{100+s} 232,{111+s} 242,128 236,146 218,140 210,{118+s}')): k, b = grown(q, 40+j); z = z+b*k; tn += k*(.25*((j*7) % 3-1)); all_ |= k
    c.paint(m, z, SHL, amb=.14, tone=tn*1.6+no*.8-1.4*(~all_), rim=RIM, shade=None, edge=1); return m
def collar(c, s, clip=None):
    for q, w in ((f'112,{116+s} 130,{122+s} 157,{127+s} 184,{121+s} 203,{113+s}', 5.6), (f'116,{109+s} 134,{115+s} 157,{119+s} 182,{114+s} 200,{107+s}', 6)):
        m, z = c.tube([(x, y, w*(1 if 0 < k < 4 else .7)) for k, (x, y) in enumerate(P(q))]); sc, t = c.scales(5, 1, 31); c.paint(m, z*.8+sc, SKN, amb=.14, tone=t*.4-.3, rim=RIM, shade=(-1, 2, 2), edge=1, clip=clip)
def lip(c, s, far=0, clip=None):
    """壳口那道厚边，从脖子后头绕到腋下；胳膊是从它底下伸出来的"""
    q = f'188,{100+s} 200,{105+s} 208,{114+s} 212,{128+s} 212,176' if far else f'126,{101+s} 114,{104+s} 106,{112+s} 102.6,{125+s} 104,143 111,178'; w = (4, 5, 5.4, 5.4, 6) if far else (4, 6, 7.4, 8, 8, 8)
    m, z = c.tube([(x, y, w_) for (x, y), w_ in zip(P(q), w)]); g = np.cos((c.V-s-(.55 if not far else -.55)*(c.U-(105 if not far else 208)))*.30+c.noise(20, 20, 3)*.8); c.paint(m, z*.8+1.2*np.minimum(1, (g+1)*3), SHL, amb=.16, tone=.4+c.noise(5, 12, 12)*.7-(g < -.95)*1.4, rim=RIM if far else None, shade=(-1, 1, 2), edge=1, clip=clip)
def body(i):
    s = -i; c = Cv(W, H2); shell(c, s)
    # 肩膀两边的皮
    m = c.mask(f'112,{112+s} 126,{104+s} 190,{104+s} 206,{114+s} 208,140 208,176 108,176 108,136'); sc, t = c.scales(6, 1.3, 8); c.paint(m, c.puff(m, .3, 2)+sc, SKN, amb=.12, tone=t*.4-1, shade=None)
    # 胸甲：六块，一圈圈的长纹，中缝不直
    m = c.mask(f'110,{127+s} 118,{118+s} 136,{116+s} 158,{120+s} 180,{116+s} 198,{118+s} 206,{128+s} 207,176 108,176'); z = c.puff(m, .34, 2); tn = np.zeros(m.shape); mid = f'159,{118+s} 160,130 157.6,143 159.4,176'
    g = np.minimum(c.far(mid), np.minimum(c.far(f'110,{138+s} 134,{141.6+s} 158,{140+s} 184,{142+s} 206,{137+s}'), nd.distance_transform_edt(np.pad(m, 1, mode='edge'))[1:-1, 1:-1])); z += 3.2*np.minimum(1, g/2.8)**.7+.42*np.cos(g*1.2+c.noise(11, 8, 6)*1.2)*np.clip(1-g/17, .2, 1); no = c.noise(12, 7, 2)
    c.paint(m, z, PLA, amb=.18, tone=no*.9-.5-2*(g < 1.2)-np.clip((130+s-c.V)/9, 0, 1)*1.6, rim=RIM, shade=(0, -1, 2), edge=1)
    lip(c, s); lip(c, s, 1)
    # 脖子根堆着的松皮
    collar(c, s)
    return c
# ═════ 胳膊和爪子：又短又粗的龟掌，三根指头，三个钝指甲
def limb(c, q, seed=5, tone=0., size=6.6, draw=1):
    m, z = c.tube(q); sc, t = c.scales(size, 1.25, seed, 1.15, .85); T = t*.75+tone-.5-c.gap*.7; z = z*1.15+sc
    if not draw: return m, z, T
    c.paint(m, z, SKN, amb=.10, tone=T, rim=RIM, shade=(-1, 2, 2), edge=1); return m
def paw(c, x, y, deg, fing, back=1, k=1.08, tone=0., arm=None, pl=1.):
    """掌根在 (x, y)，deg 是手指朝哪（0 朝上，顺时针）。fing 三根从左到右：(张开几度, 多长, 往里勾几度)，长 0 = 蜷着"""
    # arm = 胳膊那截的 (形状, 高低, 深浅)：跟掌背合成一整块再上色，手腕上才没有接缝
    a = np.radians(deg); d = lambda r, t, x0=x, y0=y: (x0+k*r*np.sin(a+np.radians(t)), y0-k*r*np.cos(a+np.radians(t))); sc, tt = c.scales(5*k**.5, 1.2, 77)
    B = [d(np.hypot(14*pl, o), np.degrees(np.arctan2(o, 14*pl))) for o in (-9.4, 0, 9.4)]
    def finger(j):
        sp, ln, cv = fing[j]; p0 = B[j]; p1 = d(ln*.5, sp, *p0); p2 = d(ln*.5, sp+cv, *p1); p3 = d(5.6, sp+cv*1.35, *p2); p4 = d(2.2, sp+cv*1.8, *p3); w = 6.6 if j == 1 else 6.1
        m, z = c.tube([(*p4, 1.3*k), (*p3, 2.5*k), (*d(2.4, sp+cv, *p2), 3.7*k), (*p2, 4*k)]); c.paint(m, z*1.1, HRN, amb=.32, tone=.9, rim=RIM, shade=(-1, 1, 2), edge=1)
        m, z = c.tube([(*p0, w*k), (*p1, (w-.2)*k), (*p2, (w-.5)*k)]); c.paint(m, z*1.05+sc*.28-sum(g*np.exp(-((np.hypot(c.U-p0[0], c.V-p0[1])-u*ln*k)/(.8*k))**2) for u, g in ((.52, 1.3), (.68, .8))), SKN, amb=.13, tone=tone+tt*.3-.5, rim=RIM, shade=(-1, 1, 2), edge=1)
    for j in range(3):
        if fing[j][1] and back: finger(j)
    q = [d(-6, 0), d(8, -88), d(13.6, -61), d(19.6*pl+1, -37), d(21*pl, 0), d(19.6*pl+1, 37), d(13.6, 61), d(8, 88)]; m = c.mask(q); z = c.puff(m, .8, 1.2)
    if not back: z = z-2.4*np.exp(-(np.hypot(c.U-d(9, 0)[0], c.V-d(9, 0)[1])/(5*k))**2)+c.groove([d(4, -60), d(8, -10), d(14, 34)], 1.1, 1.3)+c.groove([d(14, -36), d(11, 0), d(15, 30)], 1, 1)                                                                    # 掌心：一个窝，两道纹
    z = z+sc*(.75 if back else .2); T = tone-.3+(tt*.5 if back else .5)+np.zeros(m.shape)
    if arm: am, az, aT = arm; w = nd.gaussian_filter((m & ~nd.binary_erosion(am, iterations=1)).astype(float)+m*1., 2*k); w = np.clip(w, 0, 1)*m*np.where(am, np.clip((((c.U-x)*np.sin(a)-(c.V-y)*np.cos(a))/k-1)/9, 0, 1), 1); h = np.where(m & am, np.maximum(z*w+az*(1-w), z*.4+az*.6), np.where(m, z, az)); z = nd.gaussian_filter(h, .7); T = np.where(m, T*w+aT*(1-w), aT); m = m | am
    c.paint(m, z, SKN, amb=.13 if back else .17, tone=T, rim=RIM, shade=(-1, 1, 2), edge=1)
    for j in range(3):
        if fing[j][1] and not back: finger(j)
        if not fing[j][1]:                                                                                        # 蜷起来的指头：一个圆鼓包，指甲扣回掌上
            p0 = d(np.hypot(17, (-8.4, 0, 8.4)[j]), np.degrees(np.arctan2((-8.4, 0, 8.4)[j], 17))); p1 = d(8, 180, *p0); m, z = c.tube([(*p0, 5.2*k), (*d(5, 180, *p0), 4.8*k)]); c.paint(m, z+sc*.3, SKN, amb=.15, tone=tone-.1, rim=RIM, shade=(-1, 1, 2), edge=1); m, z = c.tube([(*d(-1, 180, *p1), 2.8*k), (*d(5, 180, *p1), 1*k)]); c.paint(m, z, HRN, amb=.34, tone=.9, shade=(-1, 1, 2))
S_ = (97, 122)
POSE = [('rest', None, None, 0, 0, ()), ('low', (57, 156), (40, 134), -14, 1, ((-14, 9, 18), (0, 10, 14), (14, 9, 6))), ('open', (58, 152), (44, 120), -30, 0, ((-28, 13, -10), (-2, 15, -4), (26, 13, 8))), ('open2', (57, 154), (43, 126), -46, 0, ((-32, 13, -14), (-4, 15, -8), (26, 13, 4))),
    ('beck', (58, 152), (48, 113), -6, 1, ((-12, 14, 4), (0, 16, 4), (12, 14, 4))), ('beck2', (58, 152), (48, 112), 0, 1, ((-8, 7, 26), (2, 8, 26), (12, 7, 24))), ('beck3', (58, 153), (49, 113), 8, 1, ((0, 0, 0),)*3), ('point', (58, 152), (47, 111), -4, 0, ((0, 0, 0), (0, 0, 0), (-2, 17, -6))), ('point2', (58, 152), (49, 112), 12, 0, ((0, 0, 0), (0, 0, 0), (2, 17, -2))),
    ('two', (58, 152), (46, 111), -8, 0, ((0, 0, 0), (-9, 16, -3), (16, 15, 2))), ('two2', (58, 150), (45, 106), -2, 0, ((0, 0, 0), (-10, 16, -4), (17, 15, 3))), ('ear', (50, 146), (82, 106), 22, 1, ((-6, 13, 20), (4, 14, 20), (12, 12, 22))), ('ear2', (51, 145), (85, 104), 26, 1, ((-6, 13, 26), (4, 14, 26), (12, 12, 26))),
    ('chin', (70, 156), (118, 140), 56, 1, ((-10, 12, -8), (0, 13, -14), (10, 11, -18))), ('chin2', (70, 158), (121, 146), 62, 1, ((-6, 10, -4), (2, 11, -10), (12, 10, -14))), ('flick', (57, 154), (46, 120), -66, 1, ((-20, 13, -26), (-4, 14, -26), (12, 13, -22)))]
def arm(i):
    n, e, w, deg, back, fg = POSE[i]; c = Cv(W, H2)
    if n == 'rest': limb(c, [(105, 119, 10), (95, 126, 13.4), (84, 141, 14.8), (76, 160, 14.6), (72, 182, 14)]); lip(c, 0, clip=c.V > 108); collar(c, 0, c.U < 121); return folds(c, [((94, 134), (84, 131), (74, 134)), ((92, 141), (82, 139), (70, 145))])
    ux, uy = np.subtract(w, e)/np.hypot(*np.subtract(w, e)); limb(c, [(105, 119, 10), (97, 124, 13), ((S_[0]+e[0])/2, (S_[1]+e[1])/2+2, 14), (e[0]+3, e[1]-1, 13)]); lip(c, 0, clip=c.V > 108); collar(c, 0, c.U < 121); a = np.radians(deg); g = (w[0]+2*np.sin(a), w[1]-2*np.cos(a))
    A = limb(c, [(e[0]+1, e[1]+2, 13), (e[0]+ux*13, e[1]+uy*13, 11.8), (w[0]-ux*4, w[1]-uy*4, 9.6), (*g, 9)], 9, .15, draw=0); m_ = np.array(e)+(np.array([(S_[0]+w[0])/2, (S_[1]+w[1])/2])-e)*.24
    p = np.array([-uy, ux]); q = lambda r, o: tuple(np.array(w)-np.array([ux, uy])*r+p*o); paw(c, *w, deg, fg, back, arm=A); folds(c, [(q(5, -9), q(2.6, 0), q(5, 9)), (q(10, -10), q(7.6, 0), q(10, 10)), (tuple(m_), tuple(m_+[-7, 5]), tuple(m_+[-15, 6]))]); return c
def folds(c, L):
    for q in L: c.line(list(q), -2, c.rid == c.rix(SKN)); c.line([(x+.4, y+1.2) for x, y in q], 1, c.rid == c.rix(SKN))
    return c
# ═════ 抱罐子的那只：罐子就是本2兔原来那只，一笔没改；上臂在后，小臂绕到前头，三根爪子扣在罐肚子上
def basket(f):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from sand_portrait_art import jar_shape; from steal_portrait_art import Cv as Old
    l = (0, 0, 0, 5, 9)[f]; r_ = {1: (1, 2), 2: (0,)}.get(f, ()); c = Cv(W, H2); limb(c, [(206, 115, 11), (232, 115, 14), (262, 124, 15.6), (281, 143, 15), (282, 162, 14)], 13, -.5)
    folds(c, [((250, 108), (257, 115), (258, 125)), ((268, 117), (272, 124), (271, 133))]); lip(c, 0, 1, c.V > 104); collar(c, 0, c.U > 192); o = Old(W, H2); o.dy = -l; jar_shape(o, 233, 134); q = np.array(o.im); m = q[..., 3] > 0; sh = nd.shift(m, (2, 3), order=0) & ~m; c.add(sh, -2); c.add(nd.shift(m, (4, 5), order=0) & ~m & ~sh, -1)
    J = [tuple(int(k) for k in u) for u in np.unique(q[m][:, :3], axis=0)]; J.sort(key=sum); ix = c.rix(J); z = {u: k for k, u in enumerate(c.R[ix])}; c.rid[m] = ix; c.idx[m] = [z[tuple(int(k) for k in u)] for u in q[m][:, :3]]
    A = limb(c, [(283, 158, 14.4), (272, 154-l*.3, 13), (250, 151-l*.7, 11), (231, 148-l*.9, 9.6)], 19, .2, draw=0); F = lambda: folds(c, [((236, 140-l*.9), (233.6, 148-l*.9), (236, 157-l*.9)), ((242, 140-l*.8), (239.6, 149-l*.8), (242, 159-l*.8)), ((268, 142-l*.4), (272, 149), (271, 158))])
    paw(c, 229, 147-l, -88, [((-14, 0, 14)[j]-(10 if j in r_ else 0)*(1 if j else -1), 12, (14 if j in r_ else (-14, -8, 2)[j])) for j in (0, 1, 2)], 1, 1.06, .1, arm=A); F(); return c
# ═════ 伸进包里的那只（160×480，手腕在 80,396）：六格的意思照原来：0 松着 1 往回抠 2 攥住 3 往左探 4 往右探 5 一根指头点一点
REACH = [(180, ((-9, 19, 2), (0, 21, 0), (10, 18, -4))), (180, ((-5, 12, 14), (0, 14, 4), (6, 12, -12))), (180, ((0, 0, 0),)*3), (194, ((-11, 18, -4), (-1, 20, -6), (8, 18, -8))), (166, ((-8, 18, 8), (1, 20, 6), (12, 18, 4))), (180, ((-5, 20, 2), (1, 11, 6), (7, 10, -12)))]
def reach(i):
    deg, fg = REACH[i]; c = Cv(160, 480); K = 1.68; sc, t = c.scales(13, 3.2, 7, 1.15, .9); fine, _ = c.scales(6, .8, 8); m, z = c.tube([(83, -40, 26.6), (80, 90, 26), (82, 180, 26.6), (79, 270, 25), (81, 330, 25.6), (80, 372, 22.4), (80, 398, 19)])
    f = [(1, 50, 30, 9), (-1, 66, 26, 8), (1, 104, 24, 11), (-1, 150, 30, 14), (1, 214, 26, 12), (-1, 292, 24, 10)]; z = z*1.05+sc+fine
    for a, up, l, dr in f: z += c.groove([(80+a*27, 396-up-dr), (80+a*(27-l*.5), 396-up-dr*.2), (80+a*(27-l), 396-up)], 1.9, 3)
    for y, w in ((374, 24), (381, 22), (388.4, 20)): z += c.groove([(80-w, y-4), (80-w*.4, y), (80+w*.4, y+.6), (80+w, y-3)], 1.7, 3)
    A = (m, z, t*.8-.6-c.gap*.7+c.noise(30, 60, 5)*.6-np.clip((372-c.V)/150, 0, 1)*1.9); paw(c, 80+(180-deg)*.12, 394, deg, fg, 1, K, arm=A, pl=.86); c.rid[476:] = -1; return c
def grid(rows): w, h = rows[0][0].w, rows[0][0].h; o = Image.new('RGBA', (w*len(rows[0]), h*len(rows))); [o.paste(c.out(), (x*w, y*h)) for y, r in enumerate(rows) for x, c in enumerate(r)]; return o
def sheets():
    return dict(portrait_body=grid([[body(i) for i in range(3)]]), portrait_basket=grid([[basket(i) for i in range(5)]]), portrait_arm=grid([[arm(i) for i in range(16)]]), portrait_head=grid([[head(e, t) for e in EXPR] for t in TILT]), portrait_jaw=grid([[jaw(i, t) for i in range(5)] for t in TILT]), portrait_eyes=eyes(), reach=grid([[reach(i) for i in range(6)]]))
if __name__ == '__main__' and sys.argv[1:] == ['出']:
    D = Path(__file__).resolve().parents[2]/'art/steal/新/jar_seller'; D.mkdir(parents=True, exist_ok=True); A = sheets(); old = D.parents[1]
    for n, im in A.items(): z = Image.open(old/f'{n}.png'); assert im.size == z.size, (n, im.size, z.size); a = np.array(im)[..., 3]; assert set(np.unique(a)) <= {0, 255}, n
    for n, im in A.items(): im.save(D/f'{n}.png'); print(n, im.size, len(im.getcolors(1 << 16)))
