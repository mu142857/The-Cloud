"""阿瓢：卖水的，一只瘦高的袋鼠。背着大水袋，拿半个葫芦瓢，从脚边的水盆里一瓢一瓢舀进面前的罐子
python3 -B piaoshui.py 看 图.png | 出。格子 80×68，脚底 (36, 63)，朝右；水盆画在格子里，罐子是别人摆的，口在 MOUTH"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tou; from tou import *
ROO = ramp(56, .038, [.32, .39, .46, .53, .61, .69, .77], 24); PAL = ramp(76, .026, [.51, .61, .70, .78, .85], 10); EAR = ramp(30, .050, [.42, .52, .62, .72], 14); SKN = ramp(40, .044, [.25, .33, .42, .52, .61, .70], 22); STP = ramp(28, .078, [.30, .38, .47, .56], 14)
GRD = ramp(76, .070, [.46, .56, .66, .76, .86], 12); TUB = ramp(48, .046, [.26, .34, .42, .51, .60], 18); WAT = ('#6f8a76', '#a9bfa4', '#dfe6c8'); BRS = ('#7a4a20', '#c98d3c', '#f3cf7a')
MOUTH = (65, 43); ly = lambda: S(80, 68); K_ = {'k': '#1c100e', 'w': '#ffecc4', 'd': SKN[1]}; HOLD = []
P0 = dict(a=12, head=(46, 19), t=16, br=0, shut=0, ear=(0, 0), hand=(49, 38), el=(43, 42), lad=66, full=0, pour=0, far=(47, 40), tail=0, bag=0, ripple=0, rub=0, pan=1, hop=0, hip=0, sag=(0, 0), drop=0, fat=0, mouth=0)
def apiao(p=None):
    """a 腰弯多少度；head 头心；t 脸往下几度；ear 两只耳朵各歪几度；hand 拿瓢的手，lad 瓢往下几度，full 瓢里有水，pour 倒出来多长；bag 腰包往前荡几格"""
    p = {**P0, **(p or {})}; L = []; b = p['br']; an = np.radians(p['a']); U = np.array([np.sin(an), -np.cos(an)]); F = np.array([np.cos(an), np.sin(an)]); g_ = p['hip']; H = np.array([31., 48.+g_]); q = lambda u, f: H+U*u+F*f; w = lambda u, f: '%.2f,%.2f' % tuple(q(u, f)); X, Y = p['head']; cut = lambda s: (s.a.__setitem__(slice(64, None), False), s)[1]
    # 尾巴：粗，拖到地上当第三条腿
    s = ly(); k = p['tail']; m = lm(s, f'27,{53+g_*.8},6 20,{57.4+g_*.4},4.8 13,{60+g_*.1},3.4 {7+k*.4},{60.6-k},2.2 {3.6+k*.6},{59.6-k*1.8},1.2', ROO[:6], 5); s.line(m, '24,54 18,57 12,58.6', ROO[4]); L.append(cut(s))
    # 远的那条腿、那只手
    s = ly()
    if p['hop'] == 2: lm(s, f'33,{50+g_},5 38.4,52.8,3.8 35.4,56.6,2.6', ROO[:4], 4); lm(s, '35.4,56.6,2.4 39,59,2.2 42,61.8,1.5', ROO[:4], 3)      # 蹦起来：腿蹬直了，脚板往下耷拉
    else: lm(s, f'34,{51+g_*.7},5 41,{54.4+g_*.4},3.6 36.6,58.6,2.2 38,60.8,1.8', ROO[:4], 4); v(s, '35.6,60 41,60.4 49,61.8 49.4,63.4 36,63.4', ROO[:4], 2)
    L.append(cut(s))
    sh = q(17.6, 3.4); fx, fy = p['far']; s = ly(); lm(s, f'{sh[0]},{sh[1]},2.8 {(sh[0]+fx)/2-1.6},{(sh[1]+fy)/2+3},2.2 {fx},{fy},1.6', ROO[:4], 3); v(s, f'{fx-1.6},{fy-1.2} {fx+1.4},{fy-1.6} {fx+2.4},{fy+.4} {fx+.4},{fy+2} {fx-1.6},{fy+1.2}', SKN[2:], 1); L.append(s)
    # 背上的水袋：一整张皮子缝的，水往下坠；口扎着，朝后上翘
    s = ly(); k_ = lambda u: min(1, max(0, 1-u/20)); g = lambda u, f, d=0: '%.2f,%.2f' % (q(u, f)[0]+p['sag'][0]*k_(u), q(u, f)[1]+d+p['sag'][1]*k_(u))      # sag：蹦的时候水往后往下坠，口扎着的那头不动
    M = v(s, ' '.join((g(21, -4), g(22.4, -8.6), g(17, -14.6-b*.4), g(10, -17-b*.6, 1), g(3.4, -15.6-b*.4, 1.6), g(-.6, -10, 1.6), g(1, -5), g(12, -2))), SKN, 8); s.cut(M, ' '.join((g(19.4, -8), g(16.4, -12.4), g(11, -14.8), g(10.4, -12.4), g(14.4, -9.6))), SKN[4]); s.cut(M, ' '.join((g(17.4, -9.6), g(14.6, -12), g(13.8, -11), g(16, -9))), SKN[5])
    s.line(M, ' '.join((g(20.6, -6), g(12, -8.4), g(4, -9.6), g(.4, -9))), SKN[1]); s.line(M, ' '.join((g(5, -14), g(3, -11))), SKN[3]); s.line(M, ' '.join((g(9, -6.4), g(5, -6.8))), SKN[1])
    c = q(22.4, -7.4); lm(s, f'{c[0]},{c[1]},2 {c[0]-1.4},{c[1]-2.6},1.3 {c[0]-2.6},{c[1]-4.6},1.9', SKN[1:], 2); s.line(s.a, f'{c[0]-2.4},{c[1]-1.8} {c[0]+.8},{c[1]-2.4}', STP[2]); L.append(s)
    # 身子：肩窄，屁股大
    s = ly(); M = lm(s, f'{w(-1, 0)},{10+b*.3} {w(6, .4)},{8.8+b*.5} {w(13, .6)},{6.6+b*.3} {w(19, 1.2)},4.6', ROO, 9); s.cut(M, ' '.join((w(20, 4), w(13, 4+b*.4), w(5, 5.2+b*.6), w(-3, 6), w(-6, 11), w(4, 12), w(14, 9))), PAL[2]); s.cut(M, ' '.join((w(19, 5), w(13, 5.6), w(7, 7.2+b*.6), w(8, 9.4), w(15, 8))), PAL[3])
    for z in ((w(14, 3.6), w(12.4, 5.2), w(12, 4)), (w(7, 4.2), w(5.4, 6.4), w(5, 4.6)), (w(1, 5), w(-1, 7), w(-1.6, 5))): s.cut(M, ' '.join(z), ROO[4])          # 白肚皮的毛边，长短不一
    s.line(M, ' '.join((w(17, -3), w(12.6, -4.6), w(8, -4.4))), ROO[5]); s.line(M, ' '.join((w(20, -2.6), w(15, 2), w(10, 7.6))), STP[2]); s.line(M, ' '.join((w(19.4, -3.4), w(14.2, 1.2), w(9.2, 7))), STP[1])      # 背水袋的带子
    L.append(s)
    # 近的那条腿：大腿一整块，小腿往后折，脚板长
    s = ly(); T_ = lambda z: ' '.join(f'{float(a.split(",")[0])},{float(a.split(",")[1])+g_*min(1, (60-float(a.split(",")[1]))/10)}' for a in z.split()) if g_ else z
    m = v(s, T_('21.6,49 24,43.4 30,41.4 36.4,44 39.6,49.6 38.4,54.4 33,57.4 26,57.6 22,54.6'), ROO, 8, bias=.03); s.line(m, T_('25,45.6 29.4,43.8 34,45.4'), ROO[5]); s.line(m, T_('38.6,50 36.6,54 31.4,56'), ROO[1])
    if p['hop'] == 2: lm(s, '35,51.4,4 32.6,54.8,3.2 28.8,57,2.7', ROO, 4, sh=ROO[1]); m = lm(s, '28.8,57,2.6 32.2,59.4,2.4 35.8,61.8,1.7', ROO[1:], 3); s.line(m, '33.8,62.4 35.4,63', SKN[0])
    else: lm(s, '35.6,53.6,3.4 31,57,2.7 27.6,59.8,2', ROO, 4, sh=ROO[1]); m = v(s, '25.4,60 27.4,58.4 31,59.8 38,61 42.6,61.6 43.4,63.4 25.8,63.4', ROO[1:], 2); s.line(m, '40.6,61.6 40.4,63', SKN[0]); s.line(m, '38.4,61.4 38.4,63', SKN[1])
    L.append(cut(s))
    # 水盆
    s = ly(); m = v(s, '43,51.4! 59,51.4! 58.6,55.4 55.6,60.4 54.6,63.4! 47.4,63.4! 46.4,60.4 43.4,55.4', TUB, 6, sh=TUB[0]); s.cut(m, '42.6,51 59.4,51 59.2,53.2 42.8,53.2', TUB[4]); s.line(m, '44,54 51,54.4 58,54', TUB[1]); s.cut(m, '45,55.4 48,55.6 48.4,59 46.6,58.6', TUB[3]); s.line(m, '52,57 56,56.4', TUB[2])
    s.line(s.a, '44.6,51.4 57.4,51.4', WAT[0]); u = p['ripple']; s.line(s.a, f'{46.4+u},51.4 {50+u*1.4},51.4', WAT[2] if u else WAT[1])
    if not p['pan']: s = ly()
    elif p['rub']: lm(s, '53.4,50.6,.9 51,45,.8 49.6,41.4,1.1', GRD[1:], 1)
    L.append(cut(s))
    # 腰包：皮带勒着，口敞着，把手另一张图。弯腰的时候它往前荡
    s = ly(); c = q(5.4, 5); x, y = c[0]+p['bag'], c[1]+p['drop']; s.line(s.a, f'{w(3.6, -7)} {w(4.6, -1)} {x},{y-1}', STP[1]) if 0 else None; lm(s, f'{w(4, -7.6)},.9 {w(3.4, 0)},1 {x-1.6},{y-.6},.9', STP[:3], 1)
    m = v(s, f'{x-4},{y-.6} {x+4},{y-.8} {x+4.8},{y+4} {x+3},{y+7.6} {x-2.6},{y+7.8} {x-4.8},{y+4}', STP, 3); s.cut(m, f'{x-4},{y-1} {x+4.4},{y-1} {x+4},{y+.8} {x-3.8},{y+.8}', SKN[0]); s.line(m, f'{x-3.4},{y+2.8} {x+3.6},{y+2.6}', STP[3]); s.line(m, f'{x+2.6},{y+4} {x+1.8},{y+6.4}', STP[0]); HOLD.append((int(round(x))-1, int(round(y))-4)); L.append(s)
    # 脖子和头
    s = ly(); c = q(19, 1.4); m = lm(s, f'{c[0]},{c[1]},5.8 {(c[0]+X)/2-.8},{(c[1]+Y)/2+1},5 {X-1.4},{Y+2.4},4.4', ROO, 4, bias=.08); s.line(m, f'{c[0]+3},{c[1]-1} {(c[0]+X)/2+2.6},{(c[1]+Y)/2+2.4} {X+1},{Y+5}', PAL[2]); L.append(s)
    s = ly(); r = lambda z, t=p['t']: rot(z, t, X, Y); E = p['ear']
    def ear(dx, a, R, near): e = lambda z: rot(r(z), a, *[float(i) for i in r(f'{X+dx},{Y-3.4}').split(',')]); m = v(s, e(f'{X+dx-2},{Y-3} {X+dx-3.6},{Y-8} {X+dx-2.4},{Y-13} {X+dx-.6},{Y-15.4} {X+dx+1.8},{Y-11} {X+dx+2.2},{Y-6} {X+dx+1.4},{Y-3}'), R, 3); s.cut(m, e(f'{X+dx-1},{Y-5} {X+dx-1.8},{Y-9} {X+dx-.4},{Y-12.6} {X+dx+.8},{Y-9} {X+dx+.6},{Y-5}'), EAR[1 if near else 0]) ; near and s.line(m, e(f'{X+dx-.4},{Y-11.4} {X+dx-.8},{Y-7}'), EAR[3])
    ear(1.6, 16+E[1], ROO[:5], 0)
    m = v(s, r(f'{X-5},{Y+1.4} {X-4.2},{Y-3} {X},{Y-5} {X+4},{Y-3.8} {X+7.6},{Y-1.4} {X+11},{Y-1} {X+12.6},{Y+1.4} {X+12},{Y+5} {X+7},{Y+6.4} {X+1},{Y+6.6} {X-3.4},{Y+5}'), ROO, 5, bias=.12)
    s.cut(m, r(f'{X+3},{Y+3} {X+8},{Y+2.6} {X+13},{Y+3} {X+12},{Y+6} {X+3},{Y+7}'), PAL[2]); s.cut(m, r(f'{X+1},{Y-4.4} {X+4},{Y-3.4} {X+9},{Y-.2} {X+8.4},{Y+.6} {X+3},{Y-2}'), ROO[6]); s.cut(m, r(f'{X+9.8},{Y-1.6} {X+12},{Y-1.4} {X+13},{Y+1.4} {X+10.8},{Y+1.2}'), SKN[0]); s.line(m, r(f'{X+11.4},{Y+3.8} {X+7.4},{Y+4.4} {X+5.4},{Y+3.4}'), SKN[1]); s.line(m, r(f'{X-1.4},{Y+3} {X+1.6},{Y+4.6}'), ROO[2]); s.cut(m, r(f'{X+5},{Y+.6} {X+8.6},{Y+1.4} {X+7.4},{Y+2.4} {X+4.6},{Y+2}'), ROO[2])
    if p['mouth']: g_ = p['mouth']; v(s, r(f'{X+4},{Y+3.6} {X+11.4},{Y+3.8} {X+10.6},{Y+5.6+g_} {X+7},{Y+7+g_} {X+3},{Y+6.6}'), PAL[1:], 2); s.fill(s.blob(r(f'{X+5},{Y+3.4} {X+11.6},{Y+3.4} {X+10},{Y+4.8+g_} {X+6.6},{Y+5.2+g_}')), '#4a221e'); s.line(s.a, r(f'{X+7},{Y+4.4+g_} {X+9.4},{Y+4.2+g_}'), '#b4645a')      # 说话张嘴
    e = [int(round(float(i))) for i in r(f'{X+3.4},{Y-.8}').split(',')]; s.px(e[0]-1, e[1]-1, {0: '.kk./kwkk/.kk.', 1: '..../dkkd', 2: 'dddd/.wk.'}[p['shut']], K_); ear(-1.6, -10+E[0], ROO, 1); L.append(s)
    # 近的手和瓢
    x, y = p['hand']; ex, ey = p['el']; c = q(16.4, 1.6); s = ly(); a = np.radians(p['lad']); D = np.array([np.cos(a), np.sin(a)]); N = np.array([-D[1], D[0]]); N = N if N[1] < 0 else -N; B = np.array([x, y])+D*10.4; z = lambda i, j: '%.2f,%.2f' % tuple(B+D*i+N*j)
    if p['lad'] is not None and not p['rub']:
        lm(s, f'{x-D[0]*3},{y-D[1]*3},.8 {x+D[0]*6},{y+D[1]*6},.9', GRD[:4], 1); m = v(s, ' '.join((z(-4, 1.4), z(4, 1.4), z(3.4, -1.8), z(0, -3.6), z(-3.4, -1.8))), GRD, 3, bias=.2); s.cut(m, ' '.join((z(-4, 1.8), z(4, 1.8), z(3.2, .4), z(-3.2, .4))), WAT[1] if p['full'] else GRD[1])
        if p['pour']: u = B+D*4; s.line(None, f'{u[0]},{u[1]} {u[0]+1.2},{u[1]+2} {u[0]+1.4},{u[1]+p["pour"]}', WAT[1]); s.line(None, f'{u[0]+1},{u[1]+1} {u[0]+2.2},{u[1]+3} {u[0]+2.4},{u[1]+p["pour"]}', WAT[2])
    if B[1] > 45 and p['pan']: s.a[51:, :] = False          # 泡在水里的那截看不见
    flesh(s, ((*c, 3.6), ((c[0]+ex)/2-.6, (c[1]+ey)/2, 3.1), (ex, ey, 2.7), ((ex+x)/2-.4, (ey+y)/2+.5, 2.7), (x-.8, y, 1.7)) if p['fat'] else ((*c, 3.4), ((c[0]+ex)/2, (c[1]+ey)/2, 3), (ex, ey, 2.5), ((ex+x)/2, (ey+y)/2, 2), (x, y, 1.7)), ROO[1:], 4, sh=ROO[2], inner=-60, limb=0, bias=.12); v(s, f'{x-2},{y-1.6} {x+1},{y-2} {x+2.6},{y} {x+1.4},{y+2} {x-1.4},{y+1.8}', SKN[1:], 2); s.line(s.a, f'{x-.6},{y-1} {x+1},{y+.8}', SKN[5]); L.append(s); return L
BD = dict(a=58, head=(59, 32), t=48, bag=5, hand=(57.6, 45), el=(50, 46.4), rub=1, far=(60, 46.6), ear=(-34, -30))
APIAO = [ # 0 站着，瓢搁在盆里　1 眨眼　2 耳朵抖　3 吸口气
    dict(hand=(48, 39.6)), dict(hand=(48, 39.6), shut=1, br=.6), dict(hand=(48, 39.6), ear=(-22, 12), br=.6), dict(hand=(48, 39), br=1.2, head=(46, 18.6), tail=1.4),
    # 舀 4 往下探　5 按进水里　6 提起来　7 端过去　8 9 倒　10 抖一抖
    dict(a=20, hand=(48.6, 41), el=(43, 43), lad=72, head=(48.6, 21.6), t=26, ripple=2), dict(a=24, hand=(49, 43.6), el=(42.6, 44.6), lad=78, head=(50, 23.4), t=30, ripple=4, shut=1), dict(a=16, hand=(47.4, 35), el=(41.4, 40.6), lad=22, full=1, head=(48, 20.6), t=22, ripple=1), dict(a=20, hand=(51, 33.6), el=(44.6, 38.6), lad=8, full=1, head=(49.4, 21.4), t=26),
    dict(a=22, hand=(51.4, 33), el=(45, 38.4), lad=24, full=1, pour=7, head=(50, 22), t=28), dict(a=22, hand=(51, 32), el=(44.8, 38), lad=42, pour=5, head=(50, 22), t=30, tail=1), dict(a=20, hand=(51.6, 32), el=(45, 38), lad=30, head=(49.6, 21.6), t=26, br=.6),
    # 弯腰 11 弯到一半　12 到底，脸凑在罐口　13 眯着一只眼往里瞧　14 再低一点，耳朵滑到前头
    dict(a=36, head=(54, 25), t=34, bag=2.6, hand=(55, 43), el=(47, 45), rub=1, far=(57, 44), ear=(-18, -14)), BD, {**BD, 'shut': 1, 'head': (59.6, 32.6), 'ear': (-40, -20)}, {**BD, 'a': 61, 'head': (60, 33.4), 't': 54, 'ear': (-10, -44), 'bag': 6, 'tail': 3},
    # 敲 15 手举起来　16 敲在罐肚子上　17 竖着耳朵听　18 点头
    dict(a=26, head=(50, 22.4), t=24, hand=(53, 42), el=(45, 44), rub=1, ear=(6, -4)), dict(a=29, head=(51, 23.4), t=28, hand=(57.6, 47), el=(48, 47), rub=1, ear=(10, 0)), dict(a=28, head=(51.6, 25), t=8, hand=(55, 45), el=(46.6, 46), rub=1, shut=1, ear=(26, 14)), dict(a=26, head=(51, 24.6), t=34, hand=(55, 45), el=(46.6, 46), rub=1, shut=1, ear=(18, 6)),
    # 抬头 19 抬起来看　20 眨眼　挪 21 按着罐子　22 往前一送
    dict(a=8, head=(45.6, 17.4), t=-6, hand=(48, 39), ear=(10, 2)), dict(a=8, head=(45.6, 17.4), t=-6, hand=(48, 39), ear=(10, 2), shut=1), dict(a=32, head=(52, 24), t=30, hand=(58, 45), el=(49.4, 46), far=(58, 42), rub=1), dict(a=42, head=(57, 27.6), t=28, hand=(64, 46), el=(55, 47.6), far=(64, 42.6), rub=1, tail=3, shut=1, bag=2)]
A_ = {'idle': dict(frames=[0, 0, 0, 3, 3, 0, 1, 0, 0, 2, 2, 0], loop=True, note='低着头，瓢搁在盆里，耳朵抖一下。从来不看罐子是谁的'),
      'scoop': dict(frames=[4, 5, 5, 6, 6, 7, 7, 8, 8, 8, 9, 9, 10, 10], loop=False, note='舀一瓢，倒进面前的罐子。一只罐子放三遍'), 'push': dict(frames=[21, 21, 22, 22, 22, 21], loop=False, note='满了，往前一推。罐子从第 2 个 22 起往右走 6 格'),
      'bend': dict(frames=[11, 11, 12, 12, 13, 13, 13, 12, 12, 14, 14, 14, 14, 13, 13, 12, 12, 11, 11], loop=False, note='轮到她：整个人弯下来往罐口里瞧。第 3 到第 17 格腰包在她眼前，能拿'), 'knock': dict(frames=[15, 15, 16, 15, 16, 15, 17, 17, 17, 17, 17, 18, 18, 15], loop=False, note='敲两下罐子，竖着耳朵听。响声在两个 16'), 'look': dict(frames=[19, 19, 19, 19, 20, 19, 19, 19], loop=False, note='抬头看看，又低下去')}
DO = {'pia': ('sand_apiao', '阿瓢：卖水的，袋鼠，低着头舀水，不抓人。水盆画在格子里；罐子口对着 (65, 43)', A_)}; tou.WHO3['pia'] = (apiao, APIAO); tou.NAME.update(DO); tou.ONLY.update(DO)
def holds(): HOLD.clear(); [apiao(p) for p in APIAO]; return list(HOLD)
def handle(): s = S(5, 6); s.px(0, 0, 'aabbc/.abc./..b../..b../..a../..a..', {'a': BRS[0], 'b': BRS[1], 'c': BRS[2]}); return Image.fromarray(arr(s))
def out():
    import json; tou.out('pia'); d = f'{tou.DST3}/sand_apiao'; handle().save(f'{d}/把手.png'); f = f'{d}/sand_apiao.json'; J = json.load(open(f)); J.update(handle=holds(), mouth=list(MOUTH)); J['_handle'] = '每一格腰包里那只把手的左上角（把手.png 5×6，露着上半截）。偷走了就不画'; json.dump(J, open(f, 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__' and sys.argv[1:2] == ['看']: tou.check('pia'); tou.look('pia', sys.argv[2], cols=6)
if __name__ == '__main__' and sys.argv[1:2] == ['出']: out()
