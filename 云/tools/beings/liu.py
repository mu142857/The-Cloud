"""剩下的旧人形换成动物，接着 yu.py 往下画：qu 小渠。看：python3 -B liu.py 看 qu 图.png；放进画面：yu_place.py qu"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tou, yu; from tou import *
SPOT = {}; ly = lambda: S(80, 68)
def feetcut(s): s.a[64:] = False; return s
def flip(h, X): t = int(round(X*2))-1; src = np.clip(t-np.arange(80), 0, 79); ok = (t-np.arange(80) >= 0) & (t-np.arange(80) < 80); h.a = h.a[:, src] & ok; h.rgb = h.rgb[:, src]
# ═════ 小渠：爸爸是土豚，妈妈是獾。大耳朵、猪鼻子是爸爸的，脸上那道白是妈妈的；穿爸爸的旧褂子，袖子长出一截
FUR = ramp(40, .036, [.33, .42, .51, .60, .69, .78], 24); STW = ramp(80, .014, [.64, .75, .85, .92], 8); STD = ramp(24, .020, [.22, .28, .35], 18); INE = ramp(26, .062, [.44, .54, .64], 14); SHT = ramp(82, .034, [.42, .52, .62, .71, .79, .86], 14); GRB = ramp(128, .044, [.34, .43, .52, .61], -22); LMP = ('#7a3a22', '#b8683a', '#ffcf6a', '#fff2c0'); BWL = ramp(70, .020, [.42, .56, .70, .82], 10)
Q0 = dict(dy=0, lean=0, head=(37.6, 39), t=10, back=0, shut=0, wide=0, ear=0, near=(38, 57, 0), far=(44, 56, 0), hip=0, sit=0, sw=0, hold=None, cheek=0, mouth=0, drop=(), lift=0, squat=0, puff=0, tail=0)
def qu(p=None):
    """near、far = 两只袖口 (x, y, 手露出来没有)；hip 叉腰；sit 坐着，脚悬空，sw 晃；squat 蹲下去几格；lift 跳起来几格；back 回头看；cheek 腮帮子鼓多大"""
    p = {**Q0, **(p or {})}; L = []; d = p['dy']+p['squat']-p['lift']; l = p['lean']; X, Y = p['head']; Y += p['squat']-p['lift']; G = p['lift']; sit = p['sit']; b = 53.4 if sit else 61.4-G
    # 尾巴：短，粗，像爸爸
    s = ly(); k = p['tail']; lm(s, f'31,{b-4.4},3.6 26,{b-2.4+(.6 if sit else 0)},2.6 {21.6-k*.3},{b-1.2-k},1.5', FUR[:5], 4); L.append(feetcut(s))
    def sleeve(a, q, R, near):
        """袖子太长：口子耷拉下来，手缩在里头，要拿东西才露出来"""
        s = ly(); x, y, h = q; ex = (a[0]+x)/2-(3.6 if p['hip'] and near else 1.2 if near else .4); ey = max((a[1]+y)/2+1.6, a[1]+3) if not p['hip'] else (a[1]+y)/2+1.2; u = np.array([x-ex, y-ey]); u = u/max(np.hypot(*u), .1); n = np.array([-u[1], u[0]])
        if h: v(s, f'{x+u[0]*1.4-1.4},{y+u[1]*1.4-1.2} {x+u[0]*3},{y+u[1]*3-1.4} {x+u[0]*3.8},{y+u[1]*3.8+.6} {x+u[0]*1.6},{y+u[1]*1.6+1.6}', FUR[2:], 1)
        flesh(s, ((*a, 2.9), ((a[0]+ex)/2, (a[1]+ey)/2, 2.8), (ex, ey, 2.6), ((ex+x)/2, (ey+y)/2, 2.5), (x, y, 2.4)), R, 3, sh=R[0], inner=-40 if near else None, limb=0)
        c = np.array([x, y])+u*.6; droop = 2.2 if not h else 1.2; m = v(s, f'{c[0]-n[0]*2.4-u[0]},{c[1]-n[1]*2.4-u[1]} {c[0]+n[0]*2.4-u[0]},{c[1]+n[1]*2.4-u[1]} {c[0]+n[0]*1.6+u[0]},{c[1]+n[1]*1.6+u[1]+droop} {c[0]-n[0]*1.6+u[0]},{c[1]-n[1]*1.6+u[1]+droop*.6}', R, 2); s.line(m, f'{c[0]-n[0]*1.6-u[0]*.6},{c[1]-n[1]*1.6-u[1]*.6} {c[0]+n[0]*1.6-u[0]*.6},{c[1]+n[1]*1.6-u[1]*.6}', R[1]); return s
    def leg(x, R, k):
        s = ly()
        if sit: a = p['sw']*(1 if k else -1); fx = x+7.6+a; lm(s, f'{x},{b-3},2.8 {x+5.4},{b-2.2},2.5 {x+6.4+a*.5},{b+3},2 {fx-1},{b+6.6},1.7', R, 3); v(s, f'{fx-2.6},{b+6} {fx+.4},{b+5.6} {fx+3.6},{b+7.2} {fx+3.4},{b+8.6} {fx-2.4},{b+8.6}', R[1:], 1)
        else: y = 63.4-G; lm(s, f'{x},{58.4+d*.4 if not G else y-4.6},2.6 {x+.4},{y-1.6},1.9', R, 2); v(s, f'{x-2},{y-2.4} {x+1},{y-2.8} {x+4.8},{y-1.4} {x+4.8},{y} {x-2},{y}', R[1:], 1)
        return feetcut(s)
    L.append(leg(39 if not sit else 37, FUR[:4], 0)); L.append(sleeve((41+l, 47+d), p['far'], SHT[:4], 0))
    # 大褂子：上窄下宽，下摆不齐，腰里一条妈妈编的绿绳
    s = ly(); h = b-(1.6 if not sit else -.4); g = p['puff']
    m = v(s, f'{33+l},{44.6+d} {38+l},{43.6+d} {42.6+l},{45.4+d} {44+l*.6+g},{50+d*.8} {44.4+l*.2},{55+d*.3} {45},{h}! 40.6,{h-.8} 38,{h+.6} 34,{h-.6} {29.4},{h}! {29.6+l*.2},{54+d*.3} {31+l*.6-g*.4},{49+d*.7}', SHT[:5], 6)
    for q, c in ((f'{36+l*.6},{48+d*.8} {35},{52+d*.5} {33.4},{h-1.6}', 2), (f'{40.4+l*.5},{53+d*.4} {40.6},{h-2}', 1), (f'{38+l*.6},{47+d*.8} {38.6},{50+d*.6}', 4)): s.line(m, q, SHT[c])
    y = 53.4+d*.5 if not sit else 48.6+d*.5; s.cut(m, f'29,{y} 37,{y+.8} 45,{y-.4} 45,{y+1.4} 37,{y+2.6} 29,{y+1.8}', GRB[1]); s.line(m, f'31,{y+.6} 37,{y+1.4} 43,{y+.6}', GRB[2]); lm(s, f'41,{y+1.6},.8 41.8,{min(y+5.6, h)},.7', GRB[1:], 1)
    s.cut(m, f'{32},{h-5} 35.4,{h-4.6} 35,{h-1.6} 31.8,{h-2}', FUR[4]); s.line(m, f'32,{h-3.2} 34.8,{h-3}', FUR[2]); L.append(s)                          # 一块补丁
    L.append(leg(34.6 if not sit else 34, FUR, 1))
    # 头
    h = ly(); r = lambda z: rot(' '.join(','.join(['%.2f' % (X+(float(a[0])-X)*1.1), '%.2f' % (Y+(float(a[1])-Y)*1.12)]+a[2:]) for w in z.split() for a in [w.split(',')]), p['t'], X, Y); e_ = p['ear']
    def ear(dx, a, R, near): q = lambda z: rot(r(z), a, *[float(i) for i in r(f'{X+dx},{Y-4}').split(',')]); m = v(h, q(f'{X+dx-1.6},{Y-3} {X+dx-3.4},{Y-7} {X+dx-3},{Y-10.6} {X+dx-.6},{Y-13} {X+dx+1.8},{Y-11.4} {X+dx+2.8},{Y-7} {X+dx+1.4},{Y-3}'), R, 3); h.cut(m, q(f'{X+dx-.8},{Y-5} {X+dx-1.6},{Y-8.4} {X+dx-.4},{Y-11} {X+dx+1.2},{Y-8.4} {X+dx+.8},{Y-5}'), INE[1 if near else 0])
    lm(h, f'{37+l},{45.6+d},3 {X-.6},{Y+4},3.6', FUR, 2); ear(2.4, 20+e_, FUR[:4], 0)
    M = v(h, r(f'{X-6.4},{Y+1} {X-5.4},{Y-4} {X-.6},{Y-6.4} {X+4},{Y-4.8} {X+6.6},{Y-1.6} {X+9.8},{Y+1} {X+12},{Y+2.8} {X+11.6},{Y+6} {X+8.6},{Y+6.6} {X+5},{Y+5.6} {X+1},{Y+6.4} {X-4},{Y+5}'), FUR, 5, bias=.06)
    h.cut(M, r(f'{X-6},{Y+2} {X},{Y+1.4} {X+6},{Y+3} {X+9},{Y+5} {X+8},{Y+7} {X},{Y+7} {X-5},{Y+6}'), STW[1]); h.cut(M, r(f'{X-3.4},{Y+.4} {X-.4},{Y-3} {X+3.4},{Y-2.4} {X+7},{Y+.6} {X+8.6},{Y+2.6} {X+6},{Y+2.4} {X+3},{Y+1.8} {X},{Y+2}'), STD[1]); h.cut(M, r(f'{X-1.6},{Y-7} {X+2},{Y-6.4} {X+5},{Y-4} {X+8},{Y-1} {X+10.6},{Y+1.6} {X+9.6},{Y+2.6} {X+6.4},{Y-.2} {X+3},{Y-3} {X-1.4},{Y-4.4}'), STW[2]); h.cut(M, r(f'{X},{Y-6.8} {X+3},{Y-5.8} {X+6},{Y-3} {X+3},{Y-4.4} {X},{Y-5.4}'), STW[3])          # 妈妈的白纹
    if p['cheek']: c = p['cheek']; m = v(h, r(f'{X+.6},{Y+1.4} {X+3.4},{Y+.8-c*.3} {X+6+c*.3},{Y+2} {X+6.2+c*.4},{Y+4.6+c*.5} {X+3},{Y+6+c} {X},{Y+4.6+c*.4}'), STW, 2)
    h.cut(M, r(f'{X+10.6},{Y+1} {X+13},{Y+2.4} {X+12.6},{Y+6.6} {X+9},{Y+7} {X+9.6},{Y+4.4}'), INE[2]); q = [int(round(float(i))) for i in r(f'{X+11},{Y+4}').split(',')]; h.px(q[0], q[1], 'k', {'k': STD[0]})
    if p['mouth']: u = p['mouth']; v(h, r(f'{X+1},{Y+4.6} {X+8.6},{Y+6} {X+7.4},{Y+8+u} {X+4.6},{Y+9+u} {X+1.6},{Y+7.4+u*.5}'), STW[:2], 1); h.fill(h.blob(r(f'{X+3},{Y+5.4} {X+7.4},{Y+6} {X+6.4},{Y+7+u} {X+3.6},{Y+6.8+u}')), '#5a2422')
    else: h.line(M, r(f'{X+7.6},{Y+5.4} {X+5},{Y+4.6} {X+3},{Y+5}'), STD[0])
    q = [int(round(float(i))) for i in r(f'{X+2},{Y-.6}').split(',')]; h.px(q[0]-1, q[1]-2, {0: '.ww./wwkk/ywkk/.yy.', 1: '..../u..u/.uu.', 2: '.ww./wwkk/ywkk'}[p['shut']] if not p['wide'] else '.ww./wwww/wkkw/wkkw/.ww.', {'w': '#ffefc8', 'k': '#120c0c', 'y': '#d8b070', 'u': '#c9a987'})
    ear(-1.8, -14+e_*.8, FUR, 1)
    if p['back']: flip(h, X-.4)
    L.append(h); L.append(sleeve((35+l, 47.6+d), p['near'], SHT[1:], 1))
    # 手里的东西
    s = ly(); w = p['hold']; hx, hy = p['near'][0]+4, p['near'][1]
    if w == 'bowl': m = v(s, f'{hx-4},{hy-3}! {hx+5},{hy-3}! {hx+4},{hy+.6} {hx+1.8},{hy+2.4} {hx-1},{hy+2.4} {hx-3.2},{hy+.6}', ramp(24, .080, [.38, .48, .58, .68], 14), 3); s.cut(m, f'{hx-4},{hy-1.4} {hx+5},{hy-1.4} {hx+5},{hy-.2} {hx-4},{hy-.2}', STW[1]); v(s, f'{hx-3},{hy-2.6} {hx-1},{hy-4.6} {hx+2},{hy-5} {hx+4},{hy-2.6}', STW, 1)
    if w == 'lamp': m = v(s, f'{hx-3},{hy-.6} {hx+4.4},{hy-1.2} {hx+2.6},{hy+1.8} {hx-2},{hy+1.8}', ramp(30, .070, [.34, .44, .54, .64], 12), 2); s.px(int(hx)+2, int(hy)-6, '.w./.y./yyy/.y./.o.', {'w': LMP[3], 'y': LMP[2], 'o': LMP[0]})
    if w == 'candy': s.px(int(hx)-1, int(hy)-4, '.rr./rwrr/rrrd/.dd.', {'r': '#d0683a', 'w': '#ffe6b0', 'd': '#8f3c26'})
    L.append(s)
    s = ly(); [s.px(x-1, y-1, '.w./.w./www/wwb/.b.', {'w': WAT_[1], 'b': WAT_[0]}) for x, y in p['drop']]; L.append(s); return L
WAT_ = ('#7f9a86', '#d5e4cc')
_S = dict(sit=1, off=1, head=(37.4, 33), near=(46.4, 45.4, 1), far=(48, 46, 1), dy=-6.6); _B = dict(hip=1, near=(33.4, 53.6, 0), far=(45, 53, 0), head=(37, 37.4), t=-10, shut=1, puff=1, lean=-.6, dy=-.6, tail=2)
_C = dict(squat=7, lean=1.4, near=(39, 41.4, 0), far=(46, 44, 0), head=(39, 39), t=26, shut=1, ear=-46)
QU = [ # 0 1 站着　2 3 回头看黑的地方　4 耳朵动　5 叉腰说不怕　6 7 8 水滴落下来　9 10 蹦起来　11 12 抱着头　13 偷看　14 回头看　15 松口气
    {}, dict(shut=0, head=(37.6, 39.4), near=(38, 57.4, 0), ear=4), dict(back=1, head=(36.6, 39), ear=10), dict(back=1, head=(36, 39.2), ear=16, wide=1), dict(ear=-14, head=(37.6, 39.2)),
    _B, {**_B, 'mouth': 1, 'air': 1, 'drop': ((37, 6), )}, {**_B, 'mouth': 1.4, 'air': 1, 'drop': ((37, 14), )}, {**_B, 'shut': 0, 'wide': 1, 't': -4, 'air': 1, 'drop': ((31, 17), (44, 16))},
    dict(lift=6, off=1, wide=1, mouth=2, t=-12, head=(37, 38.4), near=(31, 36, 0), far=(47.6, 37, 0), ear=-24, tail=5), dict(lift=3, off=1, wide=1, mouth=1.4, head=(37, 39), near=(32, 35, 0), far=(47, 37, 0), ear=-34, tail=4),
    _C, {**_C, 'head': (39.4, 39.6), 'lean': 1}, {**_C, 'shut': 0, 'wide': 1, 't': 8, 'near': (43, 50, 0), 'far': (47, 50, 0), 'ear': -20, 'squat': 6}, dict(squat=5, back=1, head=(36, 39), near=(41, 54, 0), far=(46, 54, 0), ear=8), dict(head=(37.6, 39.8), shut=1, near=(38, 57.4, 0), mouth=.6, ear=-8),
    # 坐着吃 16 17 晃脚　18 19 扒一口　20 21 嚼
    {**_S, 'hold': 'bowl', 'sw': 1.4}, {**_S, 'hold': 'bowl', 'sw': -1.4}, {**_S, 'hold': 'bowl', 't': 30, 'head': (39, 35), 'near': (47.6, 45, 1), 'mouth': 1, 'sw': 1}, {**_S, 'hold': 'bowl', 't': 30, 'head': (39, 35.4), 'near': (47.6, 45, 1), 'mouth': .5, 'sw': -1}, {**_S, 'hold': 'bowl', 'cheek': 1, 'shut': 1, 'sw': 1.2}, {**_S, 'hold': 'bowl', 'cheek': .6, 'shut': 1, 'sw': -1, 'head': (37.4, 33.6)},
    # 捧着灯等 22 23　24 回头看
    {**_S, 'hold': 'lamp', 'near': (47.4, 47, 1), 't': 14}, {**_S, 'hold': 'lamp', 'near': (47.4, 47, 1), 't': 16, 'sw': .8, 'ear': 8, 'head': (37.4, 33.5)}, {**_S, 'hold': 'lamp', 'near': (47.4, 47, 1), 'back': 1, 'head': (36.4, 33), 'ear': 10},
    # 接糖 25 看见了，手伸出去　26 接住　27 举到眼前看　28 塞进去　29 腮帮子鼓着　30 眯着眼含着　31 换一边
    {**_S, 'near': (48.6, 44, 1), 't': -2, 'wide': 1, 'ear': 12, 'mouth': .8, 'tail': 3}, {**_S, 'near': (47.4, 45.6, 1), 'hold': 'candy', 't': 14, 'wide': 1, 'ear': 12, 'tail': 4}, {**_S, 'near': (48.4, 40, 1), 'hold': 'candy', 't': 0, 'head': (36.4, 33), 'ear': 4, 'sw': 1.2},
    {**_S, 'near': (44.4, 42.4, 1), 't': -8, 'mouth': 2.2, 'shut': 1, 'head': (38, 34)}, {**_S, 'near': (42, 46, 0), 'far': (46, 46.6, 0), 'cheek': 3, 'wide': 1, 't': 4, 'ear': 10, 'sw': 1.6}, {**_S, 'near': (42, 46, 0), 'far': (46, 46.6, 0), 'cheek': 3.4, 'shut': 1, 't': -4, 'ear': -10, 'sw': -1.6, 'tail': 4}, {**_S, 'near': (42, 46, 0), 'far': (46, 46.6, 0), 'cheek': 2.4, 'shut': 1, 't': 0, 'ear': -4, 'sw': 1.6, 'tail': 1}]
OLD = lambda w: json.load(open(f'{tou.PAT}{w}/{w}.json'))
import json
DO = {'qu': ('sand_canalkid', '小渠：淘叔和绳姨的孩子，怕黑，不抓人', {'sit_candy': dict(frames=[25, 25, 25, 26, 26, 27, 27, 27, 27, 28, 28, 29, 29, 29, 29, 30, 30, 31, 31, 30, 30, 31, 31], loop=False, hand=[15, -20], note='坐着接过糖，举到眼前看一眼，塞进腮帮子，眯着眼含着。hand = 接糖的手离脚底多远')})}
LOOK = {'qu': {'morning': (('叉着腰说不怕', 5), ('一滴水', 8), ('抱着头', 11)), 'noon': (('坐着吃', 16), ('接糖', 26), ('腮帮子', 30)), 'afternoon': (('回头看', 2), ('蹦起来', 9), ('偷看', 13)), 'evening': (('捧着灯等', 22), ('回头', 24), ('晃脚', 23))}}
SPOT['qu'] = ([('sand_qu_x2', 'morning', 70), ('sand_qu_x2', 'noon', 62), ('sand_qu_x3', 'afternoon', 70), ('sand_qu_x2', 'evening', 70)], (), ())
MINE = {'qu': (qu, QU)}; tou.WHO3.update(MINE); tou.NAME.update(DO); yu.DO.update(DO); yu.LOOK.update(LOOK); yu.MINE.update(MINE)
if __name__ == '__main__' and sys.argv[1:2] == ['看']: n = sys.argv[2]; tou.check(n); tou.look(n, sys.argv[3], cols=8)
