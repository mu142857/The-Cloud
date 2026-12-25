"""sand-lift 要的人（12-25）：菜嫂加「往下看一眼」「接筐」两个动作和一袋粮；姥姥（老水豚）坐在凉沟木楼梯上歇、择菜。
  python3 -B ke.py 看 图.png sao|lao [放几倍] [一行几格]
  python3 -B ke.py 查 / 出      写到 art/characters/_新设计/正式/客/<谁>/。菜嫂原来 14 格照抄装着的那张，新的往后加"""
import sys; _A = sys.argv; sys.argv = ['x', 'no']; sys.dont_write_bytecode = True
import tou as T, inspect
globals().update({k: v_ for k, v_ in T.__dict__.items() if not k.startswith('__')}); sys.argv = _A
from PIL import Image
# ═════ 粮袋：粗麻袋，扎着口，底下坠着，一边塌一点
JUTE = ramp(66, .050, [.40, .49, .58, .67, .75, .82], 14); CORD = ramp(30, .060, [.34, .46, .58])
def sack(s, x, y, a=0., squat=0.):
    """(x, y) 是袋底正中。a 歪几度；squat 搁在地上往下坐一点"""
    q = lambda t: rot(' '.join(','.join(['%.2f' % (x+float(z.rstrip('!').split(',')[0])*(1+squat*.05)), '%.2f' % (y+float(z.rstrip('!').split(',')[1])*(1-squat*.05))]+z.rstrip('!').split(',')[2:])+'!'*z.endswith('!') for z in t.split()), a, x, y-8)
    v(s, q('-3.4,-14 -4.6,-18.4! -1.6,-17! .4,-19! 2.4,-17! 4.8,-18! 3.2,-14'), JUTE[:5], 2)
    m = v(s, q('-7.6,-1.4 -8,-6 -6.4,-11 -3.4,-14.6 3.2,-14.6 6,-11.4 7.6,-6 8,-1.8 5.6,.4! -5.4,.4!'), JUTE, 7); s.line(m, q('-2.4,-13.6 -4.6,-9 -4.8,-4'), JUTE[1]); s.line(m, q('1.6,-13.6 2.6,-10 1.8,-6.6'), JUTE[1]); s.line(m, q('-1,-13 -2,-9.4'), JUTE[5]); s.cut(m, q('-7,-2.6 0,-1.4 7.4,-2.6 6,1 -6,1'), JUTE[1])
    s.line(m, q('3.4,-9 6,-7.6 6.6,-4.6'), JUTE[4]); s.cut(m, q('-1.6,-8! 2,-8.4! 2.4,-4.8! -1.2,-4.4!'), JUTE[2]); s.line(m, q('-1.2,-7.4 1.8,-7.8'), CORD[1]); s.line(m, q('-.8,-4.8 2,-5.2'), CORD[1])
    lm(s, q('-3.4,-14.4,.9 0,-13.8,1 3.4,-14.6,.9'), CORD, 1); s.line(None, q('3,-14 5,-12.4 4.8,-10.4'), CORD[1])
REST = (14, 63.4)                                         # 搁在她身后脚边：图里 x 6～22，跟 lift_guest.gd 摆 粮袋.png 的地方对得上
def _patch():
    t = inspect.getsource(T.sao)
    for a, b in (("breath=0), **(p or {})}", "breath=0, fh=None, nh=None, hd=(0, 0)), **(p or {})}"), ("X, Y = 41+x, 42+d", "X, Y = 41+x+p['hd'][0], 42+d+p['hd'][1]"),
                 ("    if not p['push']: h_ = (", "    if p['fh']: q = p['fh']; arm(s, f\"{48+x},{46+d},3 {(48+x+q[0])/2},{max(46+d, q[1])+3.4},2.6 {q[0]},{q[1]},2\", SAOK[:4], 4); paw(s, *q, SAOK[:4])\n    elif not p['push']: h_ = ("),
                 ("mx, my = (32.6+x+p['swing']*.3, 51+d)\n", "mx, my = (32.6+x+p['swing']*.3, 51+d)\n    if p['nh']: hx, hy = p['nh']; mx, my = ((41+x, 57.4) if hx > 45 else ((33+x+hx)/2+(-3 if hx < 30 else 0), max(43+d, hy)+4))\n"),
                 ("'o': 'lllll/wwddw/wwddw'}", "'o': 'lllll/wwddw/wwddw', 'd': 'llllk/llllk/kkkkk/wwwdd'}")): assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    g = dict(T.__dict__); exec(t, g); return g['sao']
_sao2 = _patch()
def sao(p=None):
    p = dict(p or {}); k = p.pop('sack', None); L = _sao2(p)
    if k: s = S(80, 68); sack(s, *k[:3], squat=k[3] if len(k) > 3 else 0); L.insert(0 if k[0] < 24 else len(L)-1, s)
    return L
SAO2 = [ # 14 身子往前探 15 低头往下瞅 16 一只手扶住要滑下来的筐帽　17 两手伸进吊篮 18 憋一口气 19 拎起来 20 抱在肚子前 21 往身后挪 22 放下 23 拍一拍 24 直起来
    dict(sx=2, dy=.6, hd=(2, 1), hat=5, eyes='s'), dict(sx=3.4, dy=1.6, hd=(3.6, 3.4), hat=9, eyes='d', breath=.4), dict(sx=3.4, dy=1.8, hd=(4, 4), push=.1, hat=7, eyes='d', gaze=1),
    dict(sx=4, dy=1.4, hd=(1, 1), nh=(63, 49), fh=(66, 47), hat=6, eyes='d'), dict(sx=2.6, dy=1.8, hd=(0, 1.4), nh=(62, 48.6), fh=(65, 46.6), hat=3, eyes='-', puff=2), dict(sx=.6, dy=-.4, hd=(-1, 0), nh=(55.6, 51), fh=(64, 50), sack=(60, 57, 8), hat=-3, eyes='-', puff=2.2, breath=1),
    dict(sx=-.6, dy=.2, nh=(41, 55), fh=(52, 54), sack=(46, 61.6, -4), hat=-4, eyes='s', gaze=0, puff=1.4, breath=.8), dict(sx=-1.6, dy=.8, hd=(-1.4, 0), nh=(25.6, 53), sack=(18.6, 61, -10), hat=-6, eyes='s', gaze=0, puff=1), dict(sx=-2, dy=1.6, hd=(-2, 1.4), nh=(20, 50), sack=(*REST, 0, 1), hat=-7, eyes='d', gaze=0),
    dict(sx=-1.4, dy=.8, hd=(-1, .4), nh=(19.6, 47), sack=(*REST, 0), hat=-5, eyes='-'), dict(sack=(*REST, 0))]
SAO_A = {'look_down': dict(frames=[14, 15, 15, 16, 16, 16, 16, 15, 14, 0], loop=False, note='站在崖沿上低头往下看一眼，筐帽往前滑，伸手扶住'),
         'take_sack': dict(frames=[14, 17, 17, 18, 18, 18, 19, 19, 20, 21, 22, 22, 23, 24], loop=False, note='接筐：把粮袋从吊篮里拎出来，搁到身后脚边。第 6 拍（pluck）起粮袋在她手里；放完以后地上那只是 粮袋.png')}

# ═════ 姥姥：老水豚。坐在木楼梯上，屁股那一级比脚高 9 格
CAPY = ramp(48, .050, [.35, .43, .51, .60, .69, .77], 22); GRAY = ramp(66, .024, [.52, .62, .72, .80], 12); SCARF = ramp(34, .078, [.36, .44, .53, .62, .70], 20); SHWL = ramp(96, .036, [.34, .42, .50, .58, .66], -20); SKRT = ramp(20, .040, [.31, .38, .46, .54, .61], 26); GRN = ramp(116, .072, [.37, .46, .55, .65, .74], -22); STM = ramp(104, .050, [.60, .70, .80]); BSK = ramp(68, .054, [.40, .50, .60, .70, .79], 14)
def veg(s, x, y, deg=0., half=0):
    """一根空心菜：梗浅、叶子深，梢上三片叶。(x, y) 是手捏着的地方；half = 1 梢头掐掉了"""
    q = lambda t: rot(' '.join(','.join(['%.2f' % (x+float(z.split(',')[0])), '%.2f' % (y+float(z.split(',')[1]))]+z.split(',')[2:]) for z in t.split()), deg, x, y); lm(s, q('-9,1.4,.9 -3,.4,1 2,0,1'), STM, 1)
    v(s, q('-4,.4 -7,-2.6 -10.4,-2.8 -8.4,.2'), GRN[:4], 2)
    if not half: lm(s, q('1,0,1 7,-.8,.9'), STM, 1); v(s, q('3,-.4 4.6,-4 8.4,-5 7,-1.4'), GRN[1:], 2); v(s, q('6,-.8 10,-2.4 13.4,-.6 10,1'), GRN[1:], 2); v(s, q('3.4,.2 6,2.6 9.6,2.6 7,-.2'), GRN[:4], 2)
def tip(s, x, y, a=0): q = lambda t: rot(' '.join('%.2f,%.2f' % (x+float(z.split(',')[0]), y+float(z.split(',')[1])) for z in t.split()), a, x, y); v(s, q('-1,.4 1,-3 4.6,-3.6 3.4,-.4'), GRN[1:], 2); v(s, q('0,.6 4,.2 6.4,1.8 3,2.8'), GRN[:4], 2); s.line(None, q('-3,1 0,.6'), STM[1])
def lao(p=None):
    p = {**dict(b=0, nod=0, hx=0, hy=0, eyes='s', near=(45, 46), far=(50, 47), veg=None, tip=None, chew=0, ear=0, full=1, air=0, so=0), **(p or {})}; s = S(80, 68); b = p['b']; g = p['chew']
    # 远的腿、远的手
    lm(s, '40,50,4.4 52,49.6,3.6 53.6,55,2.5 53,60.4,2', CAPY[:4], 4); v(s, '50.4,63.4! 50.6,60.8 54,60 58.4,61.6 59.4,63.4!', CAPY[:4], 3)
    q = p['far']; arm(s, f'{40+p["hx"]*.4},{37+b},3 {(42+q[0])/2+1},{max(q[1], 43)+3.6},2.4 {q[0]},{q[1]},1.8', SHWL[:3], 3)
    v(s, f'{q[0]-1.8},{q[1]-1.8} {q[0]+1.6},{q[1]-1.8} {q[0]+2.6},{q[1]+.8} {q[0]},{q[1]+2} {q[0]-1.8},{q[1]+1.4}', CAPY[:4], 2)
    # 身子：一只桶，肚子搁在大腿上
    B = v(s, f'{19-b*.4},54.4! {17-b*.6},48 {18-b*.4},{40+b*.6} {23},{32.6+b} {31},{29.6+b} {38.6},{32+b} {43},{39+b} {44.6+b*.4},47 43,54.4!', CAPY, 12)
    # 裙子：盖住大腿，从膝盖上垂下来，褶从膝盖往下散
    s.cut(B, '16,50 44,47 46,56 16,56', SKRT[1]); lm(s, '34,50.6,5.4 47,49.8,4.4 48,55,3 47.4,60.4,2.3', CAPY, 5, sh=SKRT[0]); F = v(s, '44.6,63.4! 44.8,60.6 48.6,59.8 53,61.4 54.2,63.4!', CAPY, 3); s.line(F, '49.4,60.8 51,63', CAPY[1]); s.line(F, '47.4,60.6 48,63', CAPY[1])
    K = v(s, '18.4,54.4! 18.4,49.6 24,46.6 33,45.4 43,44.6 50,45.4 52.6,49 52.8,55! 50.4,57.6 48,56! 45.6,58! 43.4,55.4 40,56.4 34,54.6! 26,54.4!', SKRT, 7, sh=CAPY[0])
    for z, c in (('49.6,46.6 46,50 45.4,56.6', 0), ('50.6,47.4 49.4,51 50.4,56.6', 1), ('45,46 38,49.6 33,54', 0), ('38,46.4 30,49 24,53.6', 1), ('47.6,46.4 43.6,50.6 42.6,55', 4), ('42,46 34.6,49.4 30,53.4', 3)): s.line(K, z, SKRT[c])
    s.line(K, '19,53 26,53 34,53.4', SKRT[0])
    if p['full'] == 2: v(s, '38,46.8 40.4,44.8 43.4,44.8 44,46.8 41,47.6', GRN[:4], 2, sh=SKRT[0]); s.line(None, '36,47 40,46.2', STM[1]); s.line(None, '41.6,45.4 43,46', GRN[4])
    elif p['full'] == 3: s.line(None, '38,47 42,46.2', STM[1]); v(s, '41,46.4 43,44.8 45,45.8 43.4,47', GRN[:4], 2)
    elif p['full']: v(s, '36,46.6 38.6,43.6 42,43 44.4,44.6 44,47 39,47.8', GRN[:4], 3, sh=SKRT[0]); s.line(None, '34,46.4 39,45.6', STM[1]); s.line(None, '35,47.6 40,46.8', STM[0]); s.line(None, '40.6,44 43,45.6', GRN[4])
    # 旧披肩：从脖子搭到胳膊肘，下边一圈穗子有长有短
    W = v(s, f'{18.6-b*.5},{47.6} {18.4-b*.5},{40+b*.6} {23},{32+b} {31},{28.6+b} {38},{30.6+b} {40},{36+b} {37.4},{42+b*.6} {33},{47+b*.4}! {30},{45.4}! {27},{48.6}! {24},{46.4}! {21},{49}!', SHWL, 9, sh=CAPY[0])
    for z, c in ((f'34,{30+b} 27,{37+b} 24.6,46', 0), (f'36.6,{31+b} 31,{38+b} 30.4,45', 0), (f'30,{29.6+b} 23,{35+b} 20.6,43', 1), (f'35.4,{30.4+b} 29,{37+b} 27.6,46.6', 4)): s.line(W, z, SHWL[c])
    s.line(W, f'19.4,{44.4+b*.4} 27,{44.4+b*.4} 34,{42.4+b*.4}', SCARF[2]); s.line(W, f'19.4,{43.4+b*.4} 27,{43.4+b*.4} 34,{41.4+b*.4}', SHWL[1])
    # 头：水豚的方嘴筒子，眼睛高高地长在后头
    A = p['nod']; X, Y = 41+p['hx'], 24+b+p['hy']; q = lambda t: rot(' '.join(','.join(['%.2f' % (X+float(z.rstrip('!').split(',')[0])), '%.2f' % (Y+float(z.rstrip('!').split(',')[1]))]+z.rstrip('!').split(',')[2:])+'!'*z.endswith('!') for z in t.split()), A, X-4, Y+4); at = lambda x, y: rp(x+X, y+Y, A, X-4, Y+4)
    lm(s, f'33,{36+b},6.4 {X-5},{Y+5},6.6', CAPY[:5], 5)
    h = v(s, q(f'-9.4,2 -8.6,-4 -4,-7.6 3,-7.8 9.4,-6.4 13.4,-3.4 14.4,1 13.6,{5+g*.6} 9,{7.6+g} 1,8 -6,7'), CAPY, 7, sh=SHWL[0])
    s.cut(h, q(f'9.6,-6 14,-3 15,1.4 13.6,{5.4+g*.6} 9.6,{7.8+g} 6.6,4 7.4,-1.6'), CAPY[2]); s.cut(h, q('10.4,-5.4 13.4,-3 13.6,-.4 10.6,0 9,-2.4'), CAPY[4]); s.line(h, q('11.8,-2.6 12.6,-1.4'), INK); s.line(h, q('13.4,.4 12.6,3 9,4.4 4.6,4.6'), CAPY[0]); s.line(h, q(f'12.4,{4.6+g} 8.4,{6.2+g} 5,{6+g}'), GRAY[1])
    s.cut(h, q('-1,1 3,.4 5,3 2,5.4 -1.6,4.4'), CAPY[4]); s.line(h, q('3,-7 8,-6'), CAPY[5]); [s.line(h, q(z), GRAY[2]) for z in ('6.4,1.4 8,1.8', '7,3 8.6,3')]; s.cut(h, q('-.6,-5.6 3.6,-5.8 4.6,-3 2,-1.4 -1,-2.4'), CAPY[1]); s.line(h, q('-1,-5.4 1.4,-6.2 4.4,-5.2'), GRAY[3])
    x, y = at(1.8, -3.4); s.px(int(round(x))-1, int(round(y))-(p['eyes'] == 'o'), {'s': 'lll/dwd', 'o': 'lll/dwd/ddd', '-': '.../ddd', 'd': 'lll/lll/ddw'}[p['eyes']], {'l': CAPY[3], 'd': INK, 'w': '#f3e4cf'}); s.line(h, q('.4,-1 3,-.8'), CAPY[0]); s.line(h, q('0,.2 2.4,.4'), CAPY[3])
    # 头巾：裹住后脑勺，下巴底下打结；额前露一撮灰毛，耳朵从巾边上支出来
    m = v(s, q('-10.6,4 -11,-3 -6.6,-8.6 -.6,-9.6 1.6,-8 -2.2,-5 -4,0 -2.6,6.4 -5,9.4 -9,8'), SCARF, 5, sh=CAPY[0]); s.line(m, q('.4,-8.4 -3.4,-5 -5.2,0 -4,6.6'), SCARF[4]); s.line(m, q('-3,-8.4 -7.6,-4 -8.6,2'), SCARF[1]); s.line(m, q('-6.4,2 -8.4,6'), SCARF[0])
    v(s, q('-4.4,6.4 -1.6,6.2 0,8.4 -2.6,9.6'), SCARF[1:], 2, sh=CAPY[0]); v(s, q('-2.4,8.4 1.4,9.6 2.4,13.4! -1,12.6! -3.4,10'), SCARF[:4], 2, sh=SHWL[0]); lm(s, q('.4,-8.6,1.2 3.4,-9.4,1 6,-7.6,.8'), GRAY, 1); e = p['ear']; v(s, q(f'-5.6,-7 -7,{-11-e} -4,{-12.4-e} -1.6,-10 -2.4,-7.4'), CAPY, 2, sh=SCARF[0]); s.line(None, q(f'-4.6,-8.4 -4.8,{-10.6-e}'), CAPY[1])
    # 篮子在脚边：里头择好的
    s.a[55:, :41] = False                                                                             # 屁股底下是楼梯那一级，一格都不许漏下去
    s.line(None, '59.6,54 61.4,48.6 66,46.8 70.6,48.6 72.4,54', BSK[1]); s.line(None, '60.4,53.6 62,49.4 66,47.8 70,49.4', BSK[3])
    v(s, '59.6,55 60.4,51.6 62.4,49.8 65.4,51.6 64.6,55.4', GRN[:4], 2); v(s, '64,55 65.6,50.4 68.4,49.6 69.6,51.6 72,52 72,55', GRN[:3], 2); s.line(None, '64.4,53.6 67,50', STM[1]); s.line(None, '61.6,53.6 63.6,52.4', GRN[4])
    if p['full'] > 1: v(s, '60.6,54 63,48.8 66.4,48.4 66,53.6', GRN[1:], 2); v(s, '65,53.6 67.6,48.6 70.6,50.4 71.4,54', GRN[:4], 2); s.line(None, '64.6,52.6 66.4,49', STM[1])
    if p['full'] > 2: v(s, '62,52 64.6,46.6 68.4,47.4 69.4,51.6 66,53', GRN[1:], 2); s.line(None, '66,51.6 67,47.6', STM[1]); v(s, '58,55 57,51.4 60.4,50.6 61.6,54.6', GRN[:4], 2)
    k = v(s, '58.6,54! 73.4,54! 72.8,58 70.8,63.4! 61.2,63.4! 59.2,58', BSK[1:4]+BSK[3:], 3, clean=1); s.line(k, '59,55 73,55', BSK[4]); s.line(k, '59,56 73,56', BSK[0])
    for yy, xx in zip(*np.where(k)):                                                                  # 编的：压在上头的亮，钻到底下的暗
        if yy > 56 and (xx//3+yy//2) % 2: s.rgb[yy, xx] = hexc(BSK[2 if xx > 62 else 1])
    if p['veg']: veg(s, *p['veg'])
    if p['tip']: tip(s, *p['tip'])
    q = p['near']; ex, ey = (31+q[0])/2+1, max(q[1], 44)+4.4; O = p['so']; arm(s, f'{30.6+O},{37+b},4 {(30.6+O+ex)/2-1},{(37+b+ey)/2+.6},3.4 {ex},{ey},2.6 {(ex+q[0])/2+.4},{(ey+q[1])/2+.4},2.3', SHWL, 4, sh=SHWL[0]); lm(s, f'{(ex+q[0])/2},{(ey+q[1])/2},2 {q[0]},{q[1]},1.7', CAPY, 2, sh=SHWL[0])
    v(s, f'{q[0]-1.8},{q[1]-1.6} {q[0]+1.4},{q[1]-2.2} {q[0]+2.8},{q[1]+.2} {q[0]+1},{q[1]+2} {q[0]-1.6},{q[1]+1.6}', CAPY[1:], 2); s.line(None, f'{q[0]+.4},{q[1]+.4} {q[0]+2.4},{q[1]+.8}', CAPY[0]); return [s]
LAO = [ # 0 1 歇着喘气 2 闭眼 3 4 嚼一嚼、抬眼看人　5 捏着一根菜 6 掐 7 掐断了 8 手伸到篮子上头 9 松手 10 收回来 11 凑近看一眼有没有虫
    dict(), dict(b=.8, nod=1), dict(eyes='-', nod=3, b=.6), dict(eyes='o', nod=-4, chew=.8, ear=1), dict(eyes='s', nod=-3, ear=0),
    dict(nod=9, hy=1, eyes='d', near=(44.6, 44), far=(52.6, 41), veg=(45.6, 42.6, -10)), dict(b=1.6, nod=14, hy=1.6, hx=1, so=1.6, eyes='d', near=(48.4, 43.6), far=(51, 42), veg=(47, 42, -4)), dict(b=-.6, nod=4, hy=-.6, hx=-1, so=-2, eyes='-', near=(42.4, 45.6), far=(56.6, 36.4), veg=(43, 44.2, 14, 1), tip=(57.2, 34.8, -30)),
    dict(b=1, nod=11, hy=1.4, hx=2.4, so=1.4, eyes='s', near=(44, 45), far=(62.6, 45.6), veg=(44.6, 43.8, 12, 1), tip=(63.2, 44.6, 30)), dict(b=.6, nod=10, hy=1.2, hx=2, so=1, eyes='s', near=(43.6, 45), far=(61.4, 43.4), veg=(44.2, 43.8, 12, 1), tip=(64, 50.4, 40)), dict(b=.2, nod=7, hy=.6, eyes='s', near=(44, 44.4), far=(55, 45.6), veg=(44.6, 43.2, 10, 1)),
    dict(b=-.4, nod=1, hx=-1.4, hy=-.4, so=-1, eyes='o', near=(50.6, 36), far=(53, 42), veg=(51.4, 34.8, -24))]
LAO += [dict(q, full=2) for q in LAO[5:12]]+[dict(q, full=3) for q in LAO[5:12]]      # 12～18 菜剩一半 19～25 只剩最后一两根，筐里堆起来
for q in LAO: q['air'] = 1                                # 脚边的筐本来就跟人不挨着
LAO_A = {'idle': dict(frames=[0, 0, 0, 1, 1, 1, 0, 0, 2, 2, 0, 3, 4, 3, 4, 0], loop=True, note='坐着歇：喘气，闭一会儿眼，嚼两下，抬眼看看人'), 'pick': dict(frames=[5, 6, 6, 6, 7, 7, 8, 9, 9, 10, 11, 11, 11, 5, 6, 6, 7, 8, 9, 10], loop=True, note='择菜：掐一截，扔进脚边的筐里；下一根先凑近看看有没有虫')}
for i_, n_, t_ in ((7, 'pick_half', '同 pick，怀里的菜少了一半，筐里多了'), (14, 'pick_last', '同 pick，怀里只剩一两根，筐里堆尖了')): LAO_A[n_] = dict(frames=[k+i_ for k in LAO_A['pick']['frames']], loop=True, note=t_)
# ═════ 飞碟走了，探头看一眼：写信的墨哥胆小，先缩进刺里，从刺底下慢慢探出来；店嫂爱管闲事，踮着脚伸长了脖子看，看完还咂嘴
import mian as M
def _mo():
    t = inspect.getsource(M.mo); a = "    L.append(h); s = ly()\n    if p['pen']"; assert t.count(a) == 1
    t = t.replace(a, "    if p.get('back'): i_ = np.clip(int(round(X*2))-1-np.arange(80), 0, 79); h.a = h.a[:, i_]; h.rgb = h.rgb[:, i_]\n"+a)
    a = "quill(h, *q, a+p['tilt']*.6+u*7, l+u*.6, 1.2,"; assert t.count(a) == 1                                       # 回头的时候后脑勺那撮刺贴着脖子倒下去，只有一半长
    t = t.replace(a, "quill(h, *q, a+p['tilt']*.6+u*7-(34 if p.get('back') else 0), (l+u*.6)*(.5 if p.get('back') else 1), 1.2,"); g = dict(M.__dict__); exec(t, g); return g['mo']
mo = _mo(); _h = lambda x, y, tl, **k: dict(head=(x, y), tilt=tl, near=((32, 38), (36, 47), (46, 43.4)), pen=(47, 43, -40, 10), **k)
MO2 = [ # 18 整个缩进刺里，刺全炸开 19 刺底下露出一只眼 20 伸长脖子往前看 21 眨眼 22 松口气，刺塌下来　23 24 25 往身后看的那三格
    _h(37, 33, 26, puff=2.6, shut=1), _h(39.4, 31, 16, puff=1.8, shut=0), _h(46, 27, -4, puff=1, shut=2), _h(46, 27.4, -2, puff=.8, shut=1), _h(40, 29.4, 14, puff=0, shut=1),
    _h(37, 30, 6, puff=1.8, shut=0, back=1), _h(33.6, 25.6, -4, puff=.6, shut=2, back=1), _h(33.6, 26, -2, puff=.5, shut=1, back=1)]
MO_A = {'peek': dict(frames=[18, 18, 18, 19, 19, 20, 20, 21, 20, 20, 19, 22, 22, 0], loop=False, note='飞碟走了，往前探头看：先缩在刺里，慢慢伸出来，看见没事，松一口气'), 'peek_back': dict(frames=[18, 18, 18, 23, 23, 24, 24, 25, 24, 24, 23, 22, 22, 0], loop=False, note='同 peek，往身后看')}
DIAN2 = [ # 15 踮脚往前探 16 伸到最长，嘴张着 17 眯眼咂嘴 18 缩回来嚼两下　19 20 21 往身后看的那三格
    dict(near=(45, 50), far=(50, 46), head=(41, 25.4), tilt=-3, lean=3, dy=-1), dict(near=(46, 50), far=(52, 45), head=(46.4, 22.6), tilt=-7, lean=5.4, dy=-2, mouth=1.4, sway=1), dict(near=(46, 50), far=(52, 45.6), head=(45.6, 23.6), tilt=-3, lean=5, dy=-1.4, shut=1, chew=1.2, sway=.4), dict(far=(47, 48), head=(38, 26.6), chew=1.4, dy=.2),
    dict(far=(47, 48), back=1, head=(33.6, 25.6), tilt=3, lean=-1.6, dy=-1), dict(far=(46, 47.4), back=1, head=(29.6, 23), tilt=7, lean=-3.4, dy=-2, mouth=1.4, sway=-1), dict(far=(46, 47.8), back=1, head=(30.4, 24), tilt=3, lean=-3, dy=-1.4, shut=1, chew=1.2, sway=-.4)]
DIAN_A = {'peek': dict(frames=[15, 16, 16, 16, 16, 17, 17, 16, 16, 16, 15, 18, 1, 18, 0], loop=False, note='飞碟走了，踮着脚往前伸长脖子看，咂咂嘴，再接着嚼'), 'peek_back': dict(frames=[3, 19, 20, 20, 20, 20, 21, 21, 20, 20, 19, 3, 18, 1, 0], loop=False, note='同 peek，往身后看')}
WHO = {'mo': ('sand_scribe', mo, MO2, MO_A, 18), 'dian': ('sand_diansao', T.dian, DIAN2, DIAN_A, 15), 'sao': ('sand_caisao', sao, SAO2, SAO_A, 14), 'lao': ('sand_laolao', lao, LAO, LAO_A, 0)}
def cells2(n):
    w, f, P_, _, base = WHO[n]; o = []
    if base:
        j = json.load(open(f'{PAT}{w}/{w}.json')); c = j['cols']; A = [np.array(Image.open(f'{PAT}{w}/{w}{x}.png').convert('RGBA')) for x in ('_素', '')]; o = [tuple(a[i//c*68:i//c*68+68, i % c*80:i % c*80+80] for a in A) for i in range(base)]
    T.WHO3[n] = (f, P_)
    return o+list(T.cells(n))
import json
def bag():
    s = S(80, 68); sack(s, *REST, 0); a = arr(s); q = lit(a, 1, a[..., 3] > 0); return a[:, 6:23], q[:, 6:23]
def out2():
    for n, (w, f, P_, A, base) in WHO.items():
        C = cells2(n); d = f'{OUT}/正式/客/{w}'; os.makedirs(d, exist_ok=True); J = json.load(open(f'{PAT}{w}/{w}.json')) if base else dict(_comment='tools/beings/ke.py 画的', frame=[80, 68], sheet=f'{w}.png', count=0, cols=4, anchor=[36, 63], faces='right', ms=100, note='姥姥：老水豚，坐在凉沟的木楼梯上择菜。屁股那一级比脚高 9 格，菜筐画在图里。不抓人', anims={}); c = J['cols']
        for k, x in ((1, ''), (0, '_素')): o = Image.new('RGBA', (c*80, 68*-(-len(C)//c))); [o.paste(Image.fromarray(q[k]), (i % c*80, i//c*68)) for i, q in enumerate(C)]; o.save(f'{d}/{w}{x}.png')
        J.update(count=len(C)); [J.__setitem__(k, (J.get(k) or [])[:base]+[z]*(len(C)-len((J.get(k) or [])[:base]))) for k, z in (('eyes', None), ('look', 0)) if k in J or not base]; J['anims'].update(A)
        if n == 'sao': J['pluck'] = 6; J['walk'] = 16; r, l = bag(); ys = np.where(l[..., 3].any(1))[0]; Image.fromarray(l[ys[0]:64]).save(f'{d}/粮袋.png')
        J['tops'] = [int(np.where(q[1][..., 3].any(1))[0][0]) for q in C]                      # 每一格头顶在第几行，格数得对上
        assert max(k for a in J['anims'].values() for k in a['frames']) < len(C); json.dump(J, open(f'{d}/{w}.json', 'w'), ensure_ascii=False, indent=1); print(w, len(C), {k: len(a['frames']) for k, a in J['anims'].items()})
        I = [bg_gif(q[1]) for q in C]; seq = [k for a in A for k in (A[a]['frames'] if a != 'idle' else A[a]['frames'])*2+[0]*4]; I[seq[0]].save(f'{OUT}/正式/客/动图_{w}.gif', save_all=True, append_images=[I[k] for k in seq[1:]], duration=100, loop=0, disposal=1)
def see(n, out, sc=5, cols=6, k=1):
    A = cells2(n)[WHO[n][4]:]; o = Image.new('RGB', (cols*80*sc, -(-len(A)//cols)*68*sc), (185, 143, 115))
    for i, a in enumerate(A): q = Image.fromarray(a[int(k)]).resize((80*sc, 68*sc), 0); o.paste(q, (i % cols*80*sc, i//cols*68*sc), q)
    o.save(out)
if __name__ == '__main__':
    if _A[1] == '看': see(_A[3], _A[2], *(int(q) for q in _A[4:]))
    for n in WHO: T.WHO3[n] = (WHO[n][1], WHO[n][2])
    if _A[1] == '查': [T.check(n) for n in WHO]
    if _A[1] == '出': assert not sum(T.check(n) for n in WHO); out2()
