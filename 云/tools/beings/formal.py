"""借壳居民的正式图（12-24）：缸婆、蒸姨、焦叔、豆子。一帧 80×68，脚底 (36,63)，朝右，100 毫秒一帧。
四个人先分身形：缸婆矮宽、蒸姨大圆、焦叔细高、豆子小而腿长；再分肉色、脸在哪儿、手从哪儿出来。
每个人一个函数，吃一份姿势，吐一帧「素」的（没打逆光）；逆光在 lit() 里统一压。"""
from kit import *
from folk import V, LM, INK
LT = (.50, -.72)                                          # 太阳在画面右上、偏后
def v(s, pts, R, r=7, bias=0, sh=None, light=LT, clean=5):
    m = s.blob(pts) if isinstance(pts, str) else pts
    if sh: s.cast(m, sh, 0, 1)
    return s.vol(m, R, light=light, round_=r, bias=bias, clean=clean)
def lm(s, pts, R, r=4, sh=None, bias=0): return v(s, s.limb(pts), R, r, bias, sh, clean=3)
ARMS = []                                                 # 这一帧画了哪几只胳膊，check() 拿去查有没有伸直斜举
def arm(s, pts, R, r=4, sh=None, bias=0): P = [q for q, _ in parse(pts)]; ARMS.append([q[:2] for q in P]); return s.joint(P, R, sh, bias)      # 12-30：关节的画法见 kit.S.joint
def rot(pts, deg, px, py, dx=0, dy=0):
    a = np.radians(deg); o = []
    for q, c in parse(pts):
        x, y = q[0]-px, q[1]-py; o.append(','.join('%.2f' % k for k in [px+x*np.cos(a)-y*np.sin(a)+dx, py+x*np.sin(a)+y*np.cos(a)+dy]+q[2:])+'!'*c)
    return ' '.join(o)
def rp(x, y, deg, px, py):
    a = np.radians(deg); return px+(x-px)*np.cos(a)-(y-py)*np.sin(a), py+(x-px)*np.sin(a)+(y-py)*np.cos(a)
def eye(s, x, y, k='o', c=INK, w='#f3e4cf'):
    x, y = int(round(x)), int(round(y)); s.px(x, y, {'o': 'wd/dd/dd', '-': '../dd/..', 'u': 'dw/dd/..', 'O': 'ddd/dwd/ddd', '^': '.d./d.d', 's': 'dd/dd'}[k], {'d': c, 'w': w})
# 肉色：一家人像一家人（焦叔灰褐里带一点红、豆子浅一点的陶粉；在游戏的光里再冷就发灰），蒸姨是发面的奶粉色，缸婆是老陶土的赭褐
SOOT = ramp(20, .040, [.39, .48, .57, .66, .74], 24); KID = ramp(18, .050, [.45, .55, .65, .74, .81], 30)
DOUGH = ramp(74, .038, [.47, .58, .68, .76, .83], 18); OLD = ramp(30, .048, [.35, .43, .52, .61, .69], 18)
BUFF = ramp(48, .036, [.38, .45, .55, .65, .74], 16); SOOTY = ramp(35, .022, [.24, .30, .36, .43])
BROWN = ramp(38, .055, [.25, .32, .40, .48, .58], 16); GREEN = ramp(165, .038, [.40, .50, .60, .70])
STONE = ramp(50, .026, [.40, .49, .58, .67, .75], 14); LIN = ramp(76, .030, [.60, .70, .80, .87]); CLOTH = ramp(58, .034, [.38, .46, .54, .60])
CUP = ramp(74, .028, [.54, .64, .74, .83, .89]); RED = ramp(34, .080, [.40, .49, .58, .66]); IRON = ramp(50, .015, [.30, .42, .56])
def shard(s, x, y, k=0, c=RED):
    """一片碎陶，三种朝向"""
    x, y = int(round(x)), int(round(y)); s.px(x, y, ['aabb/bbbb/.bcc', '.abb/abbb/bbc.', 'abbbb/.bbbc'][k], {'a': c[3], 'b': c[2], 'c': c[0]})

BAM = ramp(84, .062, [.46, .54, .625, .695, .75, .80], 14); RIMB = ramp(84, .062, [.50, .58, .67, .745, .80, .85], 14); BAD = ramp(66, .056, [.38, .47, .56, .66, .75], 14); GAU = ramp(84, .020, [.58, .68, .76, .83])
# ═════ 蒸姨：一缸发起来的面。身子从缸口鼓出来，压出两道褶
def zhengyi(p=None):
    p = {**dict(h=(55, 36), tilt=0, nood=0, bowl=0, full=0, bx=0, eyes='o', puff=0, sway=0, mouth=0, pat=None), **(p or {})}; s = S(80, 68, dx=-5); hx, hy = p['h']; f = p['puff']; w = p['sway']
    # 远手端碗：平时搁在缸沿下头，要盛的时候托上来
    # 身子：上头小、下头大，两层褶压在缸沿上
    m = v(s, f'13,40 11,34 {15-f*.3},{30-f*.4} 24,28 44,28 {52+f*.3},{32-f*.4} 56,36 55,40', DOUGH, 8)
    hd = v(s, f'{17+w*.5},32 {16+w},{23-f} {21+w},{15-f} {32+w},{11-f} {43+w},{14-f} {49+w},{22-f} {48+w*.5},32 33,35', DOUGH, 11, sh=DOUGH[1])
    s.line(s.a, f'14,35 20,37 30,36', DOUGH[1])
    # 顶上捏一个包子褶：一圈褶子往中间拧，拧出一个小揪
    X, Y = w, -f; T = (31+X*1.3, 11.6+Y*1.2)
    Z = []
    for a, b, c in ((16.4, 24.4, 0), (20, 21, 1), (25.4, 19.6, 0), (31, 20.4, 1), (37, 18.6, 0), (42.4, 20, 1), (47, 21, 0)):          # 褶子长短不一，都往一边拧，全连到揪上
        g = (a-31)/16; Z.append((T[0]+g*3.4, T[1]+1.4, T[0]+(a+X-T[0])*.62+1, T[1]+(b+Y-T[1])*.44, a+X, b+Y, c))
    for x0, y0, x1, y1, x2, y2, c in Z: s.line(hd, f'{x0+1.2},{y0+.8} {x1+1.3},{y1+.6} {x2+1.2},{y2-1.6}', DOUGH[4])
    for x0, y0, x1, y1, x2, y2, c in Z: s.line(hd, f'{x0},{y0} {(x0+x1)/2},{(y0+y1)/2-.4} {x1},{y1} {(x1+x2)/2+.4},{(y1+y2)/2} {x2},{y2}', DOUGH[0 if c else 1])
    k = v(s, f'{T[0]-4.6},{T[1]+2} {T[0]-4},{T[1]-1} {T[0]-1.4},{T[1]-2.8} {T[0]+1.8},{T[1]-2.8} {T[0]+4.2},{T[1]-.8} {T[0]+4.6},{T[1]+2} {T[0]},{T[1]+3}', DOUGH[1:], 2, sh=DOUGH[0]); s.line(k, f'{T[0]-2},{T[1]+.6} {T[0]-.6},{T[1]-1.2} {T[0]+1.6},{T[1]-.8} {T[0]+1},{T[1]+.8}', DOUGH[0])
    # 脸是揉出来的：两个按下去的窝，底下一道坠下来的褶，从这头到那头。没有鼻子，没有嘴
    e = p['eyes']; ex, ey = int(round(35+X)), int(round(24+Y)); Q = {'d': '#5a3a2c', 'm': DOUGH[0], 'h': DOUGH[4], 'l': DOUGH[1]}; Z = {'^': '......./.mddm../md..dm.', '-': '......./mddddm./.hhhh..', 's': '......./.dddd../mddddm./.hhhh..'}.get(e, '.mddm../mddddm./mddddm./.hhhhh.')
    for dx, dy in ((0, 0), (10, 0)): s.px(ex+dx-2, ey+dy-1, Z if dx == 0 else '/'.join(q[:5] for q in Z.split('/')), Q)
    s.line(hd, f'{16+X*.7},{27.6+Y} {22+X*.7},{30.4+Y*.6} {31+X*.6},{31.4+Y*.5} {41+X*.6},{30.8+Y*.6} {48+X*.7},{28+Y}', DOUGH[0]); s.line(hd, f'{18+X*.7},{30+Y*.8} {24+X*.7},{32+Y*.6} {34+X*.6},{32.6+Y*.5}', DOUGH[2])
    if p['mouth']: g_ = p['mouth']; x_, y_ = 38+X*.6, 30+Y*.5; m_ = v(s, f'{x_-6},{y_} {x_},{y_-1} {x_+6},{y_-.4} {x_+4.6},{y_+2.4+g_} {x_},{y_+3.6+g_} {x_-4.6},{y_+2.6+g_}', DOUGH[:4], 2); s.fill(s.blob(f'{x_-4.8},{y_+.2} {x_},{y_-.4} {x_+4.8},{y_} {x_+3},{y_+1.4+g_} {x_-.4},{y_+2.2+g_} {x_-3.4},{y_+1.4+g_}'), '#5e3d2c'); s.line(s.a, f'{x_-2},{y_+1.2+g_} {x_+1.6},{y_+1.2+g_}', '#8a5f48')      # 说话：那道褶子裂开一条口，里头是热的
    # 蒸笼：三层扁竹圈摞着，圆筒子：每一圈的沿都往下弯，中间亮、两头转过去暗。没有竖缝，没有直角
    def ring(y0, y1, x0, x1, bw, hoop):
        cx = (x0+x1)/2; W_ = x1-x0; arc = lambda y, a=x0, b=x1, d=0.: ' '.join(f'{a+(b-a)*k:.2f},{y+bw*(1-((a+(b-a)*k-cx)/(W_/2))**2)+d:.2f}' for k in (0, .12, .3, .5, .7, .88, 1)); back = lambda q: ' '.join(q.split()[::-1])
        m_ = v(s, f'{x0+1.6},{y0} {arc(y0+.4, x0+4, x1-4)} {x1-1.6},{y0} {x1+.4},{(y0+y1)/2} {x1-2},{y1} {back(arc(y1, x0+4, x1-4))} {x0+2},{y1} {x0-.4},{(y0+y1)/2}', BAM[2:5], 20, sh=BAD[0], light=(.3, -.6), bias=.25)
        for k0, k1, c in ((-.1, .20, 1), (-.1, .09, 0), (.52, .80, 4), (.60, .72, 5), (.93, 1.1, 1)): s.cut(m_, f'{x0+W_*k0},{y0-2}! {x0+W_*k1},{y0-2}! {x0+W_*k1+.6},{(y0+y1)/2+1} {x0+W_*k1},{y1+4}! {x0+W_*k0},{y1+4}!', BAM[c])
        s.line(m_, arc(y0+.6, d=.6), BAD[1]); s.line(m_, arc(y0+1.4, x0+W_*.22, x0+W_*.9), BAM[5]); s.line(m_, arc((y0+y1)/2+1, x0+2, x0+W_*.5), BAM[2])
        if hoop:                                                                                             # 箍：一道深竹篾，跟着圈弯
            h_ = v(s, f'{x0+.4},{y1-1.5} {arc(y1-1.5, x0+4, x1-4)} {x1-.4},{y1-1.5} {x1-.6},{y1+.2} {back(arc(y1+.4, x0+4, x1-4))} {x0+.6},{y1+.2}', BAD[1:4], 2); s.cut(h_, f'{x0+W_*.52},{y0}! {x0+W_*.8},{y0}! {x0+W_*.8},{y1+5}! {x0+W_*.52},{y1+5}!', BAD[4])
        return m_
    ring(56, 61.4, 14.4, 54, 2.2, 0); ring(49, 56.4, 12, 56.6, 2.4, 1); ring(41.4, 49.4, 10.6, 57.8, 2.4, 1)
    for x, y, h in ((44.6, 45.4, 4.2), (22.4, 53, 3.4), (47.4, 59.4, 3)): s.line(s.a, f'{x},{y} {x+.8},{y+h/2} {x+.4},{y+h}', BAD[1]); s.line(s.a, f'{x+1.6},{y+.4} {x+2.2},{y+h/2} {x+1.8},{y+h-.4}', BAM[5])      # 每一圈的接头：竹片叠过去，压出一道边，三层错开
    g_ = v(s, f'29,50.6 39,50.8 {38.4-w*.6},54 {36.6-w*1.4},57! {34.4-w},55 {32.6-w*1.4},58! {30.6-w*.8},54.4', GAU, 3, sh=BAD[0]); s.line(g_, '34,51.4 33.4,56', GAU[0])
    rim_ = v(s, '7.6,37.4 13,37 22,38 34,38.8 46,38 55,37 60.6,37.4 62,39.4 60.6,41.6 55,42.6 46,44 34,44.8 22,44 13,42.6 7.6,41.6 6.2,39.4', RIMB[1:], 4, sh=BAD[0]); s.line(rim_, '9,38.4 13,38.2 22,39.2 34,40 46,39.2 59,38.4', RIMB[5]); s.line(rim_, '8,41 13,41.8 22,43 34,43.8 46,43 55,41.8 60.4,41', BAD[1]); [s.line(rim_, f'{x},{39.4+d} {x+1.2},{41.2+d} {x+.6},{42.8+d}', BAD[2]) for x, d in ((17.4, .2), (50, 0))]      # 口沿：一道宽竹圈，两头探出来，接口缝两针
    c_ = v(s, '12,37.4 20,36.2 34,36.8 48,36.2 56.4,37.2 57,38.6 50,39.4 44,39 38,40.6 31,39.8 25,40.4 18,39 12.4,39', GAU, 3); s.line(c_, '15,38.4 24,39 34,39.4 46,38.4', GAU[1])      # 垫底的笼布从口沿上翻出来一道
    # 近手：先画笊篱和面，再画胳膊。胳膊肘总是在手下头，不伸直
    if p['bowl'] or p['full']:
        by = 46-p['bowl']; B = p['bx']; o_ = lambda q: ' '.join(f'{x+B},{y}{"!" if c else ""}' for (x, y), c in parse(q))
        arm(s, f'17,40,3.4 {17.6+B*.1},{by+2.4},3.6 {20.6+B*.3},{by+6.4},3.7 {26+B*.6},{by+7.6},3.4 {34+B},{by+5},2.9', DOUGH, 4, sh=BAD[0])
        if p['full']: s.fill(s.blob(o_(f'33,{by+1} 36,{by-2} 41,{by-3} 45,{by-1} 46,{by+1}')), LIN[3]); s.line(s.a, o_(f'36,{by-1} 40,{by} 43,{by-2}'), LIN[1])
        b = v(s, o_(f'32,{by}! 47,{by}! 45,{by+4} 42,{by+6}! 37,{by+6}! 34,{by+4}'), CUP, 4, bias=.22); s.line(b, o_(f'33,{by+2} 39,{by+3} 46,{by+2}'), RED[1])
    elif p['pat']: x_, y_ = p['pat']; arm(s, f'15,39,3.5 {10.6+(x_-22)*.2},{35+(y_-28)*.3},3.4 {x_},{y_},2.7', DOUGH, 4, sh=DOUGH[0]); v(s, f'{x_-2},{y_-2} {x_+1.6},{y_-2.8} {x_+3.4},{y_-.4} {x_+1.6},{y_+2.4} {x_-1.8},{y_+2.2}', DOUGH, 3, sh=DOUGH[0])      # 拿手托着往下坠的脸
    else: arm(s, '16,40,3.4 13,47,3.2 18,51,3', DOUGH, 4, sh=BAD[0])
    t = p['tilt']; s.line(None, f'{hx},{hy} {hx+3},{hy+1+t*.4} {hx+5},{hy+2+t}', IRON[1])
    if p['nood']:
        n = p['nood']; q = p.get('sw', 0)
        for i in range(7):
            c = [LIN[1], LIN[3], LIN[2], LIN[3], LIN[1], LIN[3], LIN[2]][i]; L = n+[-2, 0, 1, -1, 2, 0, -2][i]
            s.line(None, f'{hx+5+i},{hy+t+3} {hx+5+i+q*.5},{hy+t+3+L*.5} {hx+5+i+q},{hy+t+3+max(1, L)}', c)
        s.fill(s.blob(f'{hx+4},{hy+t+3} {hx+6},{hy+t-1} {hx+10},{hy+t-1} {hx+12},{hy+t+3}'), LIN[3]); s.line(s.a, f'{hx+6},{hy+t+1} {hx+9},{hy+t} {hx+11},{hy+t+1}', LIN[1])
    s.px(hx+4, hy+t+2, 'aaaaaaaaa/.bbbbbbb./..bbbbb..', {'a': IRON[2], 'b': IRON[1]})
    ex, ey = 51+(hx-54)*.35, max(43, hy+9); arm(s, f'46,37,4 {ex-1},{ey},3.7 {hx-1},{hy+2.5},2.7', DOUGH, 4, sh=DOUGH[0]); v(s, f'{hx-3.4},{hy+2} {hx-2},{hy-1.6} {hx+1.4},{hy-1.4} {hx+2.4},{hy+1.4} {hx},{hy+3.6}', DOUGH, 3, sh=DOUGH[1])
    return s.tidy()

PALM = ramp(60, .046, [.38, .47, .56, .65, .73], 20)
def fan(s, x, y, deg, w=1., bend=0):
    """破蒲扇：把手攥在 (x, y)，往 deg 度那边伸（0 = 朝上，90 = 朝右）。w = 侧过来多少，bend = 扇面被风兜弯"""
    q = lambda P: rot(' '.join('%.2f,%.2f%s' % ((float(a)*w+bend*(float(b)/16)**2, float(b), c)) for a, b, c in ((*z.rstrip('!').split(','), '!'*z.endswith('!')) for z in P.split())), deg, 0, 0, x, y)
    s.line(None, q('0,3 0,-7'), PALM[0]); s.line(None, q('.9,2.4 .9,-7'), PALM[2])
    m = v(s, q('-1,-5! -5,-7 -8.6,-10.4 -9.4,-14! -7,-14.6! -7,-17.6! -4.4,-17! -3,-20! -1,-18! 1.4,-19.6! 1.6,-13! 3.6,-17.6! 5.6,-15.6! 8.4,-15.4! 8,-11 5,-7.2 1.4,-5!'), PALM, 9, light=(.4, -.6), sh=None)
    for k, c in (('-.6,-6 -4,-10 -7.6,-13.6', 1), ('-.4,-6 -2,-12 -3.4,-18', 1), ('1,-6 4,-10.4 6.6,-14.4', 1), ('-.4,-6.4 -3,-11 -5.4,-15.6', 4), ('.4,-7 .2,-12 .6,-17.6', 4)): s.line(m, q(k), PALM[c])
    s.line(None, q('-1.6,-5.4 0,-4.6 1.8,-5.4'), RED[1])                                                          # 扇柄上缠的一道布
    return m

# ═════ 焦叔：住在一截熏黑的烟囱瓦筒里，坐在小床沿上。脸从侧面的破口往外看
def jiaoshu(p=None):
    p = {**dict(nod=0, eyes='o', out=0, hand='knee', ash=0, sag=0, low=0, fan=None), **(p or {})}; s = S(80, 68, dy=p['low']); g = p['sag']; A = p['nod']; P = (33, 33+g)
    up = lambda t: rot(t, A, *P, 0, g*1.6)
    # 腿：两条细腿搭在床沿，脚朝前
    legs = lambda: (lm(s, '38,50,2.3 48,43,2.3 53,48,2 54,52,1.9', SOOT[:4], 3), v(s, '52,54.4! 52,52 55,51 59.4,53 59.4,54.4!', SOOT[:4], 3), lm(s, '38,52,2.5 45,45,2.5 49,49,2.2 49.6,52,2', SOOT, 3, sh=SOOT[0]), v(s, '47,54.4! 47,52 50,51 55.4,53 55.4,54.4!', SOOT, 3, sh=SOOT[0]))
    lo = v(s, f'24,{32+g} 41,{32+g} 41.4,{40+g} 42.6,48 43,54.4! 22,54.4! 22.4,47 23.6,{40+g}', BUFF, 9, light=(.75, -.3)); s.cut(lo, f'20,{30+g}! 46,{30+g}! 46,{36+g} 33,{37.5+g} 20,{36+g}', BUFF[0])
    s.line(lo, '27,54 28,49 26,45 27,42', BUFF[0]); s.line(lo, '28,49 31,47', BUFF[0]); s.cut(lo, '22,50 28,51 34,50 43,52 43,56 22,56', BUFF[1]); s.cut(lo, '39,48 43,46 43,53 40,52', BUFF[3])
    if p['low']: legs = lambda: (lm(s, '39,50,2.3 50,38.6,2.4 56,45,2 55,52,1.9', SOOT[:4], 3), v(s, '53.4,54.4! 53.4,52 56,51 61,53 61,54.4!', SOOT[:4], 3), lm(s, '38,52,2.5 45.4,39.4,2.6 51,46,2.2 49.8,52,2', SOOT, 3, sh=SOOT[0]), v(s, '47,54.4! 47,52 50,51 55.4,53 55.4,54.4!', SOOT, 3, sh=SOOT[0]))
    # 上半截套在下半截外头，底下有一圈宽箍；口沿豁了两块
    u = v(s, up('25.5,9! 40,9! 40.6,18 41.6,31! 23.6,31! 24.8,19'), BUFF, 9, light=(.75, -.3))
    c = v(s, up('22,30 33,29 43.4,30 43.6,33.4 33,35 21.8,33.4'), BUFF, 4, sh=BUFF[0], light=(.7, -.5))
    s.cut(u, up('22,8! 44,8! 44,13 41,18 39,14 36,21 33.5,15 31,26 28,17 26,20 24,15'), SOOTY[1]); s.cut(u, up('22,8! 44,8! 44,12 34,13.5 22,12'), SOOTY[0])
    v(s, up('22.4,10.6 22,6.6! 25,5.4! 27,7! 30,5! 36,5.4! 37.5,7.4! 40,5.6! 43,6.4! 43,10.4 33,12'), SOOTY, 4)
    # 破口
    h = s.fill(s.blob(up('32,28! 30,24! 32.5,21! 31.5,17! 35,16! 38,13.5! 44,14! 44,28!')) & u, '#3c2624')
    s.line(u, up('31,28! 29,24! 31.5,21! 30.5,17! 34.5,15!'), BUFF[4])
    o = p['out']; X, Y = rp(39.5, 22.5, A, *P); Y += g*1.6; X += o*.62; Y -= o*.45
    if o > 1: lm(s, f'{34},{26+g},3.6 {38+o*.3},{27-o*.05},3.6 {X-1},{Y+3},4', SOOT, 5)
    if p['hand'] == 'brow': arm(s, f'{X+1},{Y+6},2 {X+7},{Y+4},2 {X+8.6},{Y-3},1.8', SOOT, 3)            # 小臂藏在脸后头
    v(s, f'{X-6.5},{Y+1} {X-4.5},{Y-5} {X+.5},{Y-7} {X+6},{Y-4} {X+7.5},{Y+1} {X+4.5},{Y+5.5} {X-2},{Y+6}', SOOT, 7)
    e = p['eyes']; eye(s, X-.5, Y-2, e); eye(s, X+4.5, Y-2, e); s.px(X+.5, Y+3, 'mmmmm/.mmm.', {'m': SOOTY[1]}); s.px(X-3.5, Y-4, 'aa/a.', {'a': SOOT[1]})       # 一把短胡子，额头一道灰
    # 手
    legs(); H = p['hand']; s.fill(s.blob(f'33,{39+g} 38,{38+g} 40,{42+g} 35,{44+g}'), '#3c2624')
    if p['fan']:                                                                                                # 近手攥着蒲扇
        fx, fy, *fk = p['fan']; fan(s, fx, fy, *fk); arm(s, f'36,{41+g},2.5 {38+(fx-36)*.45},{max(fy, 41)+4.6},2.3 {fx},{fy},2.3', SOOT, 3, sh=BUFF[0])
    else: arm(s, f'36,{41+g},2.5 41,{47+g*.5},2.3 46,45,2.3', SOOT, 3, sh=BUFF[0])                                 # 近手一直搭在膝盖上
    # 另一只手：胳膊一直在壳里，只露出手。手搭在眼睛上、扒着烟囱口挠、托着下巴
    if H == 'brow': v(s, f'{X-3},{Y-3.6} {X},{Y-6.8} {X+7},{Y-6.6} {X+12},{Y-4.6} {X+9},{Y-3.2} {X+3},{Y-3}', SOOT[1:], 3, sh=SOOT[0])
    if H in ('scr0', 'scr1'):
        d = 0 if H == 'scr0' else 3; w = lambda x, y: '%.1f,%.1f' % (rp(x-d, y, A, *P)[0], rp(x-d, y, A, *P)[1]+g*1.6)
        v(s, f'{w(27,7)} {w(28,3.6)} {w(33,2.4)} {w(39,3)} {w(41.6,6)} {w(40,8)} {w(33,8.6)}', SOOT, 4)
        for i in range(3): arm(s, f'{w(30+i*4.4,4.6)},1.7 {w(31+i*4.4,8+d*.5)},1.6 {w(31.6+i*4.2,11.4+d*.7)},1.4', SOOT[1:], 3, sh=SOOTY[0])
    if H in ('wipe0', 'wipe1'):                                                                                # 手背抹眼睛
        d = 3 if H == 'wipe0' else -1; arm(s, f'{X-5},{Y+9.4},2 {X+4+d*.4},{Y+10.6},2.1 {X+4+d},{Y+4},1.9 {X+1.4+d},{Y-1.4},2.3', SOOT[1:], 3, sh=SOOT[0])
    if H == 'chin': arm(s, f'{X-6},{Y+8.4},2 {X+1},{Y+11.4},2.1 {X+4.6},{Y+6},1.9', SOOT[1:], 3, sh=SOOT[0])
    s.tidy()
    for q in range(p['ash']): s.px([45, 48, 46, 50][q], [15, 21, 27, 11][q]+p.get('fall', 0), ['aa', 'ab/ba', 'aa', 'ab'][q], {'a': '#b09c8c', 'b': '#7d6c64'})
    return s

# ═════ 豆子：杯子太大，两条细腿撑着跑。脑袋是尖尖的一滴，头顶一根卷
def kid(p=None):
    p = {**dict(dy=0, h=(48, 46), sh=(49, 42), sk=0, eyes='o', curl=0, l=(33, 42), lean=0, st=0), **(p or {})}; s = S(80, 68); d = p['dy']; a, b = p['l']; q = p['lean']; t = p['st']
    for x0, x1, R in ((40, b, KID[:4]), (34, a, KID)): lm(s, f'{x0},{54+d},1.8 {(x0+x1)/2+1},{58+d*.5},1.6 {x1},61.6,1.6', R, 3); v(s, f'{x1-2},63.4! {x1-2},61.4 {x1+1},60.6 {x1+4.4},62 {x1+4.4},63.4!', R, 2)
    lm(s, f'26,{46+d},1.4 21,{47+d},1.5 21,{52+d},1.5 27,{54+d},1.4', CUP, 2)                                                    # 杯子把，在后头，像一截尾巴
    s.fill(s.blob(f'25,{44+d} 37,{42+d} 48,{44+d} 37,{47+d}'), CUP[0])
    C = p['curl']; lm(s, f'{36+q},{31+d-t},1.6 {33+q},{26+d-t+C*.5},1.3 {29+q},{26+d-t+C},1.1 {29+q},{29+d-t+C},1', KID, 2)
    v(s, f'28,{47+d} {28+q*.6},{39+d-t*.5} {33+q},{32+d-t} {38+q},{30+d-t} {44+q},{34+d-t} {46+q*.6},{40+d-t*.4} 46,{47+d}', KID, 8)
    e = p['eyes']; eye(s, 38+q, 37+d-t, e); eye(s, 43+q, 37+d-t, e); s.px(34+q, 41+d-t*.6, '.cc/cc.', {'c': '#c27f76'}); s.px(41+q, 41+d-t*.6, 'dd', {'d': '#7a4844'})
    m = v(s, f'25,{44+d}! 29,{46+d}! 32,{45+d}! 34,{48+d}! 38,{46+d}! 49,{44.5+d}! 48,{52+d} 44,{56+d} 40,{57.4+d}! 33,{57.4+d}! 29,{56+d} 26,{52+d}', CUP, 7, sh=KID[1])
    s.cut(m, f'25,{50+d} 37,{52+d} 49,{50+d} 49,{52+d} 37,{54+d} 25,{52+d}', GREEN[1]); s.cut(m, f'40,{50+d} 49,{49+d} 49,{52+d} 40,{54+d}', GREEN[2])
    hx, hy = p['h']; arm(s, f'44,{47+d},1.8 {max(47, hx-1)},{max(50+d, hy+4)},1.7 {hx},{hy},1.8', KID, 2, sh=CUP[1])
    if p['sh']: shard(s, *p['sh'], p['sk'])
    return s.tidy()

# ═════ 缸婆：补了一辈子缸，自己住的这口补丁最多。腿走不动，缸就搁在地上；干活的手从裂缝里伸出来
def hand(s, x, y, k):
    """缸婆的手，比身子大一号：三个粗指头加一个拇指，指尖沾着白泥，腕子上一圈绿釉碎片。k：0 捏着 1 握拳 2 摊开 3 勾一勾 4 只露指尖"""
    W = LIN[2]; R = OLD; tip = lambda q, w: s.px(int(round(q)), int(round(w)), 'wv/vv', {'w': LIN[3], 'v': LIN[1]})
    if k == 0:
        v(s, f'{x-4},{y+1} {x-2},{y-3} {x+3},{y-3} {x+4.6},{y+1} {x+1},{y+4} {x-3},{y+4}', R, 4); s.line(s.a, f'{x},{y+2} {x+4},{y+1}', R[1]); tip(x+1, y-4); tip(x+4, y)
    if k == 1:
        v(s, f'{x-4},{y} {x},{y-4} {x+5},{y-3.4} {x+7},{y+.6} {x+4},{y+4} {x-3},{y+4}', R, 4); s.line(s.a, f'{x+2},{y} {x+6},{y}', R[1]); s.line(s.a, f'{x+2},{y+2} {x+5},{y+2}', R[1]); tip(x+6, y-1); tip(x+5, y+1)
    if k in (2, 3):
        T = [(x+16, y-2), (x+16.6, y+1.4), (x+13, y+4)] if k == 2 else [(x+13, y-6), (x+14.4, y-3), (x+12.6, y+1)]
        M = [(x+11, y-.4), (x+11.6, y+1.8), (x+9, y+3.8)] if k == 2 else [(x+12, y-1), (x+13.4, y+1.4), (x+10.6, y+3.6)]
        lm(s, f'{x+1},{y-1},1.9 {x+1.6},{y-4},1.6 {x+4},{y-6.4},1.4', R[1:], 3); tip(x+4, y-7)                       # 拇指
        for (p, q), (g, h), c in list(zip(T, M, (0, 1.2, 2.4))): lm(s, f'{x+5},{y+c},1.8 {g},{h},1.6 {p},{q},1.45', R[1:], 3, sh=R[0]); tip(p, q-.6)
        v(s, f'{x-4},{y+1} {x-1},{y-2.4} {x+5},{y-1.8} {x+9.4},{y+.6} {x+7},{y+4} {x},{y+5} {x-4},{y+4}', R, 4)
        s.fill(s.blob(f'{x},{y-.8} {x+4},{y-1.2} {x+7.6},{y+.8} {x+3},{y+1.8}'), R[4]); s.line(s.a, f'{x+1},{y+1} {x+4},{y+.4}', R[2])      # 掌心朝上，亮
    if k == 4:
        for i, q in enumerate((4.6, 5.6, 4.4)): lm(s, f'{x},{y+i*3-3},1.4 {x+q},{y+i*3-3.4},1.4', R[1:], 2, sh=R[0]); tip(x+q, y+i*3-4)
def counter(p=None):
    p = {**dict(h=(54, 40), k=0, sh=1, sk=0, head=0, tilt=0, eyes='u', pile=1, arm=1), **(p or {})}; s = S(80, 68); D = p['head']; T = p['tilt']
    # 缸里头：后沿高，前沿豁了一大块
    s.fill(s.blob('11,38 14,31! 22,28 30,30! 34,34! 47,45! 30,50 14,48'), '#3b2624')
    # 头：扁长，缩着脖子，从豁口探出来；白发盘一个髻，别着一片碎瓷
    v(s, f'17,48 18,{38+D} 26,{33+D} 38,{34+D} 44,{42+D} 44,49', OLD, 8)
    hx = 36+T; hy = 34+D
    v(s, f'{hx-11},{hy-2} {hx-8},{hy-8} {hx},{hy-10} {hx+8},{hy-7} {hx+12},{hy-1} {hx+11},{hy+4} {hx+4},{hy+7} {hx-7},{hy+6}', OLD, 8, sh=OLD[0])
    v(s, f'{hx-13},{hy} {hx-11},{hy-8} {hx-3},{hy-12} {hx+5},{hy-9} {hx-1},{hy-6} {hx-6},{hy-1} {hx-9},{hy+4}', LIN[:3], 5); v(s, f'{hx-14},{hy-9} {hx-12},{hy-13} {hx-7},{hy-13} {hx-6},{hy-9} {hx-10},{hy-7}', LIN[:3], 3); s.line(None, f'{hx-16},{hy-13} {hx-5},{hy-10}', GREEN[2])
    e = p['eyes']; eye(s, hx+2, hy-1, e); eye(s, hx+8, hy-1, e); s.px(hx, hy-3, 'www/w..', {'w': LIN[2]}); s.px(hx+8, hy-3, 'www/..w', {'w': LIN[2]}); s.line(s.a, f'{hx+4},{hy+4} {hx+8},{hy+4}', OLD[0]); s.px(hx-3, hy+2, 'a../.aa', {'a': OLD[1]})
    # 缸身
    j = v(s, '10,36! 12,32! 15,34! 17,39! 22,41! 26,45! 33,44! 39,47! 46,46! 50,50 49,57 44,62 40,63.4! 19,63.4! 13,61 8,54 8,44', STONE, 13, sh=OLD[0])
    for q, R in (('9,42! 17,42! 20,47! 16,52! 8,51!', RED), ('24,55! 31,52! 35,57! 32,63! 24,63!', GREEN), ('11,55! 18,54! 19,61! 13,61!', BUFF)):
        k = s.blob(q) & j; s.rgb[k] = hexc(R[1]); up_ = k & ~np.roll(np.roll(k, 2, 0), -2, 1); s.rgb[k & np.roll(k, 1, 0) & np.roll(k, -3, 1)] = hexc(R[2]); s.rgb[k & ~np.roll(k, 1, 0)] = hexc(STONE[0])
    for x, y in ((17, 45), (17, 50), (32, 53), (33, 59), (17, 58)): s.px(x, y, 'bbb/aaa', {'a': IRON[0], 'b': STONE[4]})                   # 锔钉
    s.line(j, '10,37 13,33 16,37 18,40 22,42 26,46 33,45 39,48 46,47', STONE[4])
    ck = s.fill(s.blob('41,46! 45,46! 44,49! 47,52! 45,56! 46,59! 43,57! 41,53! 42,50!') & j, '#2f1c1c'); s.line(j, '45,58! 43,60! 44,63!', STONE[0]); s.line(j, '40,47! 41,50! 40,53! 42,57!', STONE[4])
    # 碎片堆
    if p['pile']:
        v(s, '49,63.4! 50,61.6 52,61 53,58.4 56,57.4 58,59 60,58.6 61.6,61 62.6,63.4!', RED[:3], 3); shard(s, 54, 57, 0); shard(s, 58, 60, 1, BUFF); shard(s, 50, 61, 2, GREEN); shard(s, 55, 61, 2, BROWN[1:])
    # 干活的手
    x, y = p['h']; K = p['k']
    if K < 4 and p['arm']:
        if p['sh'] and K == 0: shard(s, x+3, y-4, p['sk'], [RED, GREEN, BUFF][p.get('c', 0)])
        ex, ey = (50, max(54, y+9.6)) if y < 50 else (50, 51); 
        if K in (1, 2, 3): arm(s, f'44,53,2.9 47,{(53+y)/2+1},2.8 {x-3},{y+1.6},2.6', OLD, 3, sh=STONE[0])
        else: arm(s, f'44,53,2.9 {ex},{ey},2.8 {x-2},{y+2},2.5', OLD, 3, sh=STONE[0])
        hand(s, x, y, K)
        w = np.array([x-4.5, y+(4 if K == 0 and y < 48 else 2)]).round().astype(int); s.px(w[0]-1, w[1]-2, 'hg/ge/hg/ge/ee', {'h': GREEN[3], 'g': GREEN[2], 'e': GREEN[0]})
    elif K == 4: hand(s, 42, 53, 4)
    return s.tidy()

# ═════ 逆光：整个人压暗、压暖，只留右上方朝太阳那一侧一道断开的亮边
import sys; sys.path.insert(0, HERE+'/../sand_town/定调一屏')
def lit(a, side=1):
    """和游戏里的太阳光同一套数（data/sun.json 的「人」，晌午，背阴的街面），走到没填光的块里换成这张时颜色接得上"""
    from place import SUN, to_lab, to_rgb, tone
    K = SUN['种类']['人']; T = SUN['时段']['noon']; m = a[..., 3] > 127; H, W = m.shape; z = to_lab(a[..., :3]/255.); c = to_rgb((tone(z, K['晒'])+tone(z, K['影']))/2)
    bg = np.pad(~m, 2, constant_values=True); g = lambda dx, dy: bg[2+dy:2+dy+H, 2+dx:2+dx+W]; y = np.arange(H)[:, None]
    e = m & (g(0, -1) | (g(side, 0) & (y < 56))); c[e] = (np.array(T['影边'])*.4+np.array(T['侧边'])*.6)/255
    o = a.copy(); o[..., :3] = np.round(np.clip(c, 0, 1)*255); o[~m] = 0; o[m, 3] = 255; return o

# ═════ 动作：帧号和旧图一一对应，idle 和招牌动作的 frames 照抄旧 json；只有缸婆多一段 reach
def F(b, *q): return [dict(b, **k) for k in q]
ZY = F({}, dict(h=(55, 36)), dict(h=(57, 37), sway=.5), dict(h=(56, 38), sway=.5, puff=.6), dict(h=(54, 37)),
       dict(h=(55, 38)), dict(h=(56, 41), sway=1, tilt=1), dict(h=(56, 35), nood=6, sway=.5, bowl=1), dict(h=(55, 29), nood=11, bowl=2), dict(h=(55, 25), nood=8, sw=-1, puff=1, eyes='^', bowl=2),
       dict(h=(55, 30), nood=13, sw=1, eyes='^', bowl=2), dict(h=(55, 25), nood=9, sw=1, puff=1, eyes='^', bowl=2), dict(h=(49, 28), nood=9, sw=-1, sway=-.5, bowl=4, bx=7), dict(h=(47, 34), tilt=1, full=1, bowl=4, bx=12, sway=-.5, eyes='s'), dict(h=(52, 35), full=1, bowl=-1, bx=3))
JS = F({}, dict(eyes='s'), dict(nod=5, eyes='-', sag=.5), dict(nod=11, eyes='-', sag=1), dict(nod=-4, eyes='O'),
       dict(eyes='o'), dict(out=6, eyes='o', nod=2), dict(out=13, eyes='o', nod=4, hand='brow'), dict(nod=3, eyes='-', sag=1), dict(nod=-1, eyes='s', hand='scr0', ash=2), dict(nod=1, eyes='-', hand='scr1', ash=4, fall=4), dict(eyes='s', hand='chin', ash=3, fall=14))
# 蹲着扇烟 6 格，坐着歇 4 格（图里第 11～20 格）。用在烟囱上坐着飞碟的那阵子，见 docs/砂岩星球/做法_第二只卡路口的飞碟.md
JF = [dict(low=9, nod=1, eyes='s', fan=(52, 38, 16)), dict(low=9, nod=5, eyes='s', fan=(53, 41, 52, .9, -3)), dict(low=9, nod=9, eyes='-', fan=(52, 44, 88, .8, -1)), dict(low=9, nod=5, eyes='-', fan=(53, 41, 38, .95, 2.4)),
      dict(low=9, nod=4, eyes='-', hand='wipe0', fan=(50, 45, 96, .6)), dict(low=9, nod=0, eyes='-', hand='wipe1', fan=(50, 45, 96, .6)),
      dict(eyes='s', fan=(46, 43, 82, .5)), dict(eyes='-', nod=3, sag=.5, fan=(46, 43.5, 83, .5)), dict(eyes='-', nod=6, sag=1, fan=(46, 44, 84, .5)), dict(eyes='^', nod=-3, fan=(46, 43, 80, .5))]
KD = F({}, dict(h=(48, 47), sh=(49, 43)), dict(h=(48, 48), sh=(49, 42), sk=1, curl=1, st=-.5),
       dict(dy=1, h=(49, 50), sh=(50, 46), eyes='u'), dict(dy=2, h=(48, 53), sh=(49, 49), st=-1, curl=1, eyes='u'), dict(dy=-1, h=(50, 42), sh=(51, 35), sk=1, st=1.5, curl=2, eyes='u'),
       dict(dy=-1, h=(50, 43), sh=(51, 27), sk=2, st=1.5, eyes='u'), dict(h=(49, 45), sh=(51, 21), sk=0, st=1, curl=-1, eyes='u'), dict(h=(49, 46), sh=(51, 17), sk=1, st=1, eyes='u'), dict(h=(49, 46), sh=(51, 16), sk=2, st=1, eyes='u'),
       dict(h=(49, 46), sh=(51, 18), sk=0, st=1, eyes='u'), dict(h=(49, 46), sh=(50, 23), sk=1, st=.5, eyes='u'), dict(h=(49, 46), sh=(50, 32), sk=2, eyes='o'), dict(dy=1, h=(49, 49), sh=(50, 45), eyes='^', curl=1, st=-.5))
GP = F({}, dict(h=(54, 40)), dict(h=(53, 39), tilt=1, head=.5, sk=1, eyes='s'),
       dict(h=(54, 41), eyes='s', tilt=1), dict(h=(56, 46), head=.5), dict(h=(57, 52), head=1, tilt=1), dict(h=(57, 54), sh=0, head=1, tilt=1), dict(h=(54, 52), sh=0, head=1, tilt=0), dict(h=(55, 54), sh=1, c=1, head=1, tilt=1), dict(h=(55, 47), c=1, head=.5), dict(h=(54, 41), c=1, eyes='s', tilt=1),
       # reach：手缩回缝里，指尖先探出来，伸出来，摊开，勾一勾
       dict(k=4, sh=0, h=(50, 52), eyes='o'), dict(k=1, sh=0, h=(52, 51), eyes='o', tilt=1), dict(k=2, sh=0, h=(55, 50), eyes='o', tilt=2), dict(k=3, sh=0, h=(55, 50), eyes='o', tilt=2, head=.5), dict(k=5, sh=0, h=(50, 52), eyes='o'))
CAST = {  # 名字: (函数, 每帧姿势, 太阳在图里哪一侧, 说明)。缸婆在镇上朝左站，翻过来以后亮边正好也在右边
    'sand_counter': (counter, GP, -1, '缸婆：补缸的，住在一口补满锔钉的破缸里，手从裂缝伸出来，不抓人'),
    'sand_zhengyi': (zhengyi, ZY, 1, '蒸姨：面铺窗口里捞面，一团发起来的面，坐在竹蒸笼里，不抓人'),
    'sand_jiaoshu': (jiaoshu, JS, 1, '焦叔：守窑的，住在一截熏黑的瓦筒里，坐在小床上等饭，不抓人'),
    'sand_kid': (kid, KD, 1, '豆子：住在一只大茶杯里，抛陶片，不抓人')}
def frames(n): f, P, sd, _ = CAST[n]; a = [np.array(f(p).im()) for p in P]; return a, [lit(q, sd) for q in a]
OLDJ = HERE+'/../../../云/planets/art/patrol/'; DST = OUT+'/正式'
def bg_gif(q, bed=None, sc=5):
    o = Image.new('RGBA', (80, 74), (116, 74, 60, 255)); d = ImageDraw.Draw(o); d.rectangle([0, 64, 80, 74], fill=(70, 42, 36, 255)); d.line([0, 64, 80, 64], fill=(92, 56, 46, 255))
    if bed is not None: o.alpha_composite(bed, (13, 55))
    o.alpha_composite(Image.fromarray(q)); return o.resize((80*sc, 74*sc), 0).convert('RGB')
def out():
    import json
    bed = Image.open(HERE+'/../../art/sand_town/逆光/小物件/焦叔的小床.png').convert('RGBA')
    for n, (_, P, sd, note) in CAST.items():
        raw, L = frames(n); d = f'{DST}/{n}'; os.makedirs(d, exist_ok=True); c = len(P); J = json.load(open(f'{OLDJ}{n}/{n}.json')); assert c in (J['count']+(5 if n == 'sand_counter' else 0), J['count']-(len(JF) if n == 'sand_jiaoshu' else 0)); [J['anims'].pop(k, None) for k in ('fan', 'rest')]
        for suf, A in (('', L), ('_素', raw)):
            sh = Image.new('RGBA', (240, 68*-(-c//3)))
            for i, q in enumerate(A): sh.paste(Image.fromarray(q), (i % 3*80, i//3*68))
            sh.save(f'{d}/{n}{suf}.png')
        J.update(_comment=J['_comment'].replace(J['_comment'].split(' ')[0], 'tools/beings/formal.py'), count=c, cols=3, note=note, eyes=[None]*c, look=[0]*c, tops=[int(np.where(q[..., 3].any(1))[0][0]) for q in L])
        if n == 'sand_counter': J['anims']['reach'] = dict(frames=[0, 14, 14, 10, 10, 11, 12, 12, 12, 13, 12, 13, 12, 12, 12, 12, 11, 10, 14, 14], loop=False, note='从裂缝里伸手：指尖先探出来，摊开，勾两下，再缩回去。给传送的大缸留的，作者还没定')
        json.dump(J, open(f'{d}/{n}.json', 'w'), ensure_ascii=False, indent=1)
        seq = []; [seq.extend(J['anims'][k]['frames']) for k in J['anims']]
        I = [bg_gif(q, bed if n == 'sand_jiaoshu' else None) for q in L]; w = Image.new('RGB', (400, 370*c)); [w.paste(q, (0, 370*i)) for i, q in enumerate(I)]; pal = w.quantize(255, dither=0); I = [q.quantize(palette=pal, dither=0) for q in I]
        I[seq[0]].save(f'{DST}/动图_{note.split("：")[0]}.gif', save_all=True, append_images=[I[k] for k in seq[1:]], duration=100, loop=0, disposal=1)
def jf(dst):
    """焦叔另外 10 格：接在原来 11 格后面，动作叫 fan 和 rest。别的三个人不动"""
    import json
    n = 'sand_jiaoshu'; raw, L = frames(n); e = [np.array(jiaoshu(p).im()) for p in JF]; raw += e; L += [lit(q, 1) for q in e]; c = len(L); os.makedirs(dst, exist_ok=True); J = json.load(open(f'{DST}/{n}/{n}.json'))
    for suf, A in (('', L), ('_素', raw)):
        sh = Image.new('RGBA', (240, 68*-(-c//3))); [sh.paste(Image.fromarray(q), (i % 3*80, i//3*68)) for i, q in enumerate(A)]; sh.save(f'{dst}/{n}{suf}.png')
    J.update(count=c, cols=3, eyes=[None]*c, look=[0]*c, tops=[int(np.where(q[..., 3].any(1))[0][0]) for q in L])
    J['anims']['fan'] = dict(frames=[11, 12, 13, 14]*3+[11, 15, 15, 16, 15, 16, 16], loop=True, note='烟囱给飞碟堵着：蹲在窑口拿破蒲扇扇，三下，抹一把眼睛。脚底在地上（第 63 行），不坐床')
    J['anims']['rest'] = dict(frames=[17]*5+[18]*3+[19]*7+[18]*2+[20]*6, loop=True, note='飞碟走了：坐在小床上歇着，扇子搁膝盖上。坐的高低和 idle 一样')
    json.dump(J, open(f'{dst}/{n}.json', 'w'), ensure_ascii=False, indent=1); return L, J
def scene():
    from 光 import rgb2lab, lab2rgb
    A = np.array(Image.open(HERE+'/../../art/sand_town/定调一屏/主次/面铺.png').convert('RGB')); B = A.copy(); yy, xx = np.mgrid[0:270, 0:480]
    oc = octomask(A)
    def put(n, i, fx, flip=False, fy=204, mask=None):
        f, P, sd, _ = CAST[n]; q = np.array(f(P[i]).im()); q = lit(q, sd); x = 36
        if flip: q = q[:, ::-1]; x = 79-36
        X, Y = fx-x, fy-63; m = np.zeros((270, 480), bool); m[Y:Y+68, X:X+80] = q[..., 3] > 127; c = np.zeros((270, 480, 3), np.uint8); c[Y:Y+68, X:X+80] = q[..., :3]
        if mask is not None: m &= mask
        m &= ~oc; B[m] = c[m]; return m
    def shade(x0, x1, y=205):
        z = rgb2lab(B.astype(float)); e = ((xx-(x0+x1)/2)/((x1-x0)/2))**2+((yy-y)/3.2)**2 < 1; e &= (yy >= y) & ~oc; z[e, 0] *= .72; B[e] = np.clip(np.round(lab2rgb(z[e][None]))[0], 0, 255)
    win = (yy < 180) & (xx > 114) & (xx < 212) & ~((yy >= 175) & (xx > 154) & (xx < 177))
    put('sand_zhengyi', 7, 163, True, mask=win)
    bed = Image.open(HERE+'/../../art/sand_town/逆光/小物件/焦叔的小床.png').convert('RGBA'); b = np.array(bed); shade(62, 110); r = B[196:205, 66:110]; k = b[..., 3] > 127; r[k] = b[k][:, :3]; put('sand_jiaoshu', 0, 89)
    shade(234, 258); put('sand_kid', 5, 246); shade(284, 328); put('sand_counter', 0, 301, True)
    im = Image.fromarray(B); im.save(DST+'/面铺门口_一屏.png'); im.resize((1920, 1080), 0).save(DST+'/面铺门口_一屏_4倍.png'); return im
def octomask(A):
    """底图里的章鱼是画死的：拿换光用的那张章鱼去对，对上的位置就是她，让她挡在后头的人前面"""
    from 定稿 import octo_lit
    best = None
    for sd in (1, -1):
        for fl in (0, 1):
            o = octo_lit(sd); o = o[:, ::-1] if fl else o; m = o[..., 3] > 127; ys, xs = np.where(m); C = o[ys, xs, :3].astype(int)
            for dy in range(120, 160):
                for dx in range(130, 190):
                    e = np.abs(A[ys+dy, xs+dx].astype(int)-C).sum(1).mean() if ys.max()+dy < 270 and xs.max()+dx < 480 else 999
                    if best is None or e < best[0]: best = (e, dx, dy, m)
    e, dx, dy, m = best; print('章鱼对位', round(float(e), 1), dx, dy); q = np.zeros(A.shape[:2], bool); q[dy:dy+80, dx:dx+96] = m; return q
def check():
    """查：半透明、脚底行、碰边、飘着的碎块；胳膊有没有伸直斜举（长过 10、弯得不到一成、往上斜过 15 度）"""
    for n in CAST:
        for k, p in enumerate(CAST[n][1]):
            ARMS.clear(); CAST[n][0](p)
            for a in ARMS:
                a = np.array(a); d = a[-1]-a[0]; L = np.hypot(*d); go = np.hypot(*np.diff(a, axis=0).T).sum(); up = np.degrees(np.arctan2(-d[1], abs(d[0])))
                if L > 10 and L/go > .9 and up > 15: print(n, k, '胳膊伸直斜举', a.round(1).tolist())
        for k, q in enumerate(frames(n)[1]):
            al = q[..., 3]; m = al > 0; lab, c = ndi.label(m, np.ones((3, 3))); sz = sorted(ndi.sum(m, lab, range(1, c+1)))[:-1]; ys, xs = np.where(m); w = []
            if set(np.unique(al)) - {0, 255}: w.append('半透明')
            if ys.min() < 1 or xs.min() < 1 or xs.max() > 78: w.append('碰边')
            if ys.max() != (54 if n == 'sand_jiaoshu' else 63): w.append(f'脚底 {ys.max()}')
            if sz: w.append(f'单独的块 {[int(z) for z in sz]}')
            if w: print(n, k, w)
if __name__ == '__main__' and sys.argv[1:2] == ['焦叔']: jf(sys.argv[2]); sys.exit()          # python3 -B formal.py 焦叔 输出文件夹
if __name__ == '__main__':
    check(); out(); scene()
    if len(sys.argv) > 1:
        o = Image.new('RGB', (80*6*5, 68*4*5), (112, 74, 60)); k = 0; pick = {'sand_counter': (0, 5, 10, 11, 12, 13), 'sand_zhengyi': (0, 5, 8, 11, 12, 13), 'sand_jiaoshu': (0, 2, 3, 6, 8, 9), 'sand_kid': (0, 3, 4, 7, 11, 12)}
        for n in pick:
            L = frames(n)[1]
            for i in pick[n]: q = Image.fromarray(L[i]).resize((400, 340), 0); o.paste(q, (k % 6*400, k//6*340), q); k += 1
        o.save(sys.argv[1])
        A = np.array(Image.open(HERE+'/../../art/sand_town/定调一屏/主次/面铺.png').convert('RGB')); A[octomask(A)] = (0, 255, 0); Image.fromarray(A).crop((160, 145, 240, 210)).resize((640, 520), 0).save(sys.argv[1]+'.m.png')
