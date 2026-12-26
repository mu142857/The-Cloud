"""全体再排一遍第 7～12 位，整个重画（12-25）：路人 07、15、01、17、没人要的鹅、盖盖。画法和工具接着 pai.py，格数、动作名、脚底照旧。
  python3 -B pai3.py 看 图.png 名字 [放几倍] [一行几格] [1 带光 0 素]     名字：guo lei shi hu e gai
  python3 -B pai3.py 查 / 出                                            写到 art/characters/_新设计/正式/全体再排一遍/<谁>/
07 是灯笼果（纸一样的外壳敞着口，里头一颗果子脸），15 是驼背的大圆石头，01 是一整条立着的岩板，17 是住在尖螺里的壁虎。路人 07、15、01、17 各带两格小动作。"""
import sys; _A = sys.argv; sys.argv = ['x', 'no']; sys.dont_write_bytecode = True
import pai as P, inspect
globals().update({k: v_ for k, v_ in P.__dict__.items() if not k.startswith('__')}); sys.argv = _A
LEAF, HEMP, DARK, DOT = K.LEAF, K.HEMP, K.DARK, K.DOT
def toes(s, X, y, R, n=3, w=5.4):
    """一只脚：脚背鼓一点，前头分出趾头，后跟收进去"""
    v(s, f'{X-1.8},{y+.4}! {X-1.6},{y-1.4} {X+.6},{y-2.4} {X+w*.62},{y-1.2} {X+w*.8},{y+.4}!', R, 2, light=UP); s.line(s.a, f'{X-1},{y} {X+w*.7},{y}', R[0])
    for i in range(n-1): s.px(int(round(X+w*.7-i*2)), int(y)-1, 'a', {'a': R[1]})

# ═════ 路人 07：灯笼果
PAPER = kr(46, .054, [.29, .36, .43, .50, .57, .63], 18); BERRY = kr(37, .063, [.35, .43, .51, .58, .64], 16); BUN = kr(64, .066, [.36, .44, .53, .60, .66], 8); VEIN = kr(30, .050, [.33])[0]
def leaf(s, pts, mid, dark=0): m = s.b(pts, LEAF if not dark else LEAF[:4], 3); s.ln(m, mid, LEAF[0] if dark else LEAF[1]); return m
BER7 = kr(36, .068, [.33, .42, .51, .60, .67, .73], 20); INN = kr(56, .050, [.40, .49, .58, .66, .72], 14)      # 果子；壳的里子，比外头浅
def berry(s, X, Y, e, f=1., mouth=0):
    """一整颗果子，(X, Y) 是画布坐标。它是全身最亮的一块：左上一片反光，只有底边一圈沉下去。眼睛是两颗黑亮的豆，嘴是一小道，嘴角往上挑"""
    q = lambda t: ' '.join(','.join(['%.2f' % (X+float(z.rstrip('!').split(',')[0])*f), '%.2f' % (Y+float(z.rstrip('!').split(',')[1]))])+'!'*z.endswith('!') for z in t.split())
    h = v(s, q('-8,.4 -6.8,-4.6 -2.4,-7.6 2.6,-7.4 6.8,-4.4 8,.6 6.4,5.2 2,7.6 -3,7.4 -6.8,4.8'), BER7[1:], 8, light=UP, sh=PAPER[0])
    s.cut(h, q('-7.6,3.4 -4,5.6 0,6.4 4,5.8 7.6,2.8 6,7 0,8.6 -6,7'), BER7[1]); s.cut(h, q('-6,-2 -4.4,-5.4 -1,-6.6 1.4,-6 -1.4,-4.6 -3.4,-2.6 -4.6,-.4'), BER7[5])
    a, b = parse(q('-3.4,-4.8'))[0][0]; s.px(int(round(a)), int(round(b)), '.a/a.', {'a': '#eebf9c'})
    s.cut(h, q('-5.4,1.4 -3.4,1 -2.4,2.4 -3.4,3.8 -5.4,3.4'), kr(26, .088, [.53])[0]); y = int(round(Y-2))
    s.cut(h, q('-6.6,3 -3,4.6 .4,5.2 4.4,4.6 7,2.8 5.6,6 0,7 -5.6,5.8'), BER7[2])                                    # 下巴沉一档，跟腮分开
    for dx in (-1.4, 4.4):                                                                          # 豆眼
        x = int(round(X+dx*f-.5)); s.px(x, y-1, {'o': 'kk/gd/dd/dd', 'O': 'kkk/gdd/ddd/ddd', '-': '../../../dd'}[e], {'g': '#ecd0a4', 'd': PUP, 'k': BER7[1]})
        if e == '-': s.px(x-1, y+1, 'd..d', {'d': BER7[1]})
    a, b = parse(q('1.8,3'))[0][0]; a, b = int(round(a)), int(round(b)); K_ = {'a': '#451a18', 'b': '#8a3c30', 'l': BER7[4]}
    s.px(a-1, b, {0: 'a...a/.aaa./.lll.', 1: '.aaa/.lll', 2: '.aa./.ab./.ll.', 3: '.aa./aaaa/.bb.'}[mouth], K_)
def petal(s, pts, vein, R, sh=None):
    """翻下来的一瓣壳：里子朝外，中间一道筋，尖儿往外翘，背光那半边沉"""
    m = s.b(pts, R, 3, sh=sh); s.ln(m, vein, R[1]); return m
def guo_back(s, y):
    """壳的后半边：罩在果子背后，鼓着，几道棱从蒂那儿下来，每一瓣中间亮、两边沉"""
    m = s.b(f'25,{54+y} 23.4,{48+y} 25,{40.6+y} 29.4,{35+y} 35,{32.4+y} 41,{33.6+y} 46.4,{37.6+y} 49,{43.6+y} 48,{52+y} 40,{56+y} 31,{56.4+y}', PAPER[:5], 9)
    s.ct(m, f'35,{33+y} 31,{37+y} 28.6,{43+y} 28.4,{52+y} 26.4,{52+y} 26.6,{43+y} 29.6,{37+y}', PAPER[1]); s.ln(m, f'34.4,{33.4+y} 29.2,{37.6+y} 26.2,{43+y} 26,{51+y}', PAPER[5]); s.ct(m, f'36,{33+y} 41,{34.6+y} 45,{38+y} 41,{36.4+y} 36.4,{35+y}', PAPER[4]); s.ln(m, f'36,{34+y} 34,{37+y} 32.6,{40+y}', PAPER[1]); return m
def guo_front(s, y, b=0):
    """敞开的三瓣搭在果子底下，像一圈翻领，瓣尖有长有短"""
    petal(s, f'25.4,{46+y} 28.4,{49.6+y} 31.4,{53+y} 29.4,{56.4+y} 24.4,{58+y} 20.6,{57.4+y}! 23.4,{54+y} 23.6,{49.6+y}', f'26,{48+y} 27,{53+y} 22.6,{56.8+y}', INN[:4], PAPER[0])
    petal(s, f'41.6,{53.6+y} 45.6,{51.4+y} 49,{47.4+y} 50,{51.4+y} 51.4,{55+y} 54,{57+y}! 48.6,{58+y} 43.6,{57+y}', f'48.4,{49.4+y} 48,{54+y} 52,{56.6+y}', INN[:4], PAPER[0])
    petal(s, f'29.4,{51.4+y} 35,{54+y} 41,{54+y} 44.4,{52.4+y} 43,{56.6+y} 39,{58.4+y} 36.4,{61+y}! 33.6,{58.6+y} 30,{56.4+y}', f'36.6,{54.6+y} 36.4,{59+y}', INN, PAPER[0])
def guo_stem(s, y, up=0):
    s.lb(f'35,{34+y},1.5 34.6,{31+y},1.2 35.2,{28.4+y},1', LEAF, 2)
    if up == 2: leaf(s, f'34.8,{30+y} 30.8,{27+y} 29.4,{21+y} 31.2,{16.6+y}! 34.2,{21+y} 35.6,{26.4+y}', f'34.6,{29+y} 31.6,{19+y}', 1); leaf(s, f'35.4,{30+y} 36.8,{24+y} 40,{19+y} 43,{16.6+y}! 42.6,{22+y} 39.4,{27+y}', f'36,{29+y} 42,{18.4+y}')
    elif up == 1: leaf(s, f'34,{30+y} 27.6,{27.6+y} 25,{22+y} 31,{23+y}', f'34,{29.6+y} 27,{24+y}', 1); leaf(s, f'35,{30+y} 38.4,{24+y} 44,{21.6+y} 42,{27+y}', f'36,{29.4+y} 43,{22.6+y}')
    else: leaf(s, f'34.6,{30+y} 30,{31+y} 24.6,{30+y} 21.6,{26.6+y}! 27,{25.6+y} 31.6,{27+y}', f'34,{29.4+y} 28,{28+y} 23,{27+y}', 1); leaf(s, f'35,{30+y} 37,{26.4+y} 41.6,{25+y} 46.6,{27+y}! 42.6,{29.6+y} 38.6,{30.4+y}', f'36,{29.6+y} 40.6,{27.4+y} 45,{27.4+y}')
def bun(s, x, y, bit=0):
    m = v(s, f'{x-3.6},{y+1.4} {x-3.4},{y-1.6} {x-.4},{y-3.4} {x+3},{y-2.2} {x+4},{y+1} {x+1.4},{y+2.8} {x-2},{y+2.8}', BUN, 3, light=UP, sh=PAPER[0]); s.line(m, f'{x-1.6},{y-1.6} {x+1},{y-2}', BUN[4]); s.line(m, f'{x-3},{y+1.8} {x+2},{y+2}', BUN[1])
    if bit: s.cut(m, f'{x-5},{y-4} {x-1.4},{y-4} {x-2},{y-1.6} {x-.6},{y-.4} {x-2.4},{y+.8} {x-5},{y+.6}', BUN[4])
def shin(s, hx, hy, X, Y, R, sh=None, w=2.):
    a, b = s.at(hx, hy); y = 63-Y; kx, ky = (a+X)/2+1.4, (b+y)/2-.4; lm(s, f'{a},{b},{w+.4} {kx},{ky},{w-.2} {X},{y-1.6},{w-.7}', R, 3, sh=sh); toes(s, X, y, R)
def sleeve(s, x, y, R, to=None, w=1.9, sh=None, k=None):
    """短胳膊：上臂圆、过了肘收细、手有拇指。to = 手的位置，不给就照 arm 几号姿势"""
    a, b = s.at(x, y); d = 0 if s.p['ph'] is None else np.sin(s.p['ph']/8*2*np.pi)*1.4; k = s.p['arm'] if k is None else k
    H = to or {0: (a+4.6+d, b+4.4), 1: (a+9.6, b+2.6), 2: (a+11.4, b+3), 3: (a+5.4, b-5), 4: (a+7.4, b+.6)}[k]; e = ((a+H[0])/2+(1.8 if k == 3 else -.6), max(b, H[1])+2.6-(k == 3)*1.4)
    ARMS.append([(a, b), e, H]); lm(s, f'{a},{b},{w+.3} {(a+e[0])/2},{(b+e[1])/2},{w} {e[0]},{e[1]},{w-.4}', R, 3, sh=sh); lm(s, f'{e[0]},{e[1]},{w-.3} {H[0]},{H[1]},{w-.8}', R[1:], 2, sh=sh)
    v(s, f'{H[0]-1.2},{H[1]-1} {H[0]+1},{H[1]-1.8} {H[0]+2.6},{H[1]-.2} {H[0]+1.6},{H[1]+1.6} {H[0]-.8},{H[1]+1.4}', R[1:], 2, light=UP); s.px(int(round(H[0]+.6)), int(round(H[1]-2)), 'a', {'a': R[-1]}); return H
def shin7(s, hx, hy, X, Y, R, sh=None):
    """短腿：大腿圆，膝盖往前顶一点，小腿收细，脚腕子最细，脚背鼓着"""
    a, b = s.at(hx, hy); y = 63-Y; kx, ky = (a+X)/2+1.6, (b+y)/2-.2; lm(s, f'{a},{b},2.7 {kx},{ky},2.2', R, 3, sh=sh); lm(s, f'{kx},{ky},2.1 {(kx+X)/2-.2},{(ky+y)/2-.4},1.7 {X-.2},{y-2},1.1', R, 2); s.line(s.a, f'{kx-.4},{ky-1.4} {kx+1.2},{ky-.8}', R[-1])
    v(s, f'{X-1.7},{y+.4}! {X-1.6},{y-1.6} {X+.4},{y-2.6} {X+2.8},{y-1.6} {X+3.8},{y+.4}!', R[1:], 2, light=UP, sh=R[0]); s.line(s.a, f'{X-1.4},{y} {X+3.6},{y}', R[1]); s.px(int(round(X+2.4)), int(y)-1, 'a.a', {'a': R[1]})
def sleeve7(s, x, y, R, to=None, sh=None, k=None):
    """手和肘的位置跟 sleeve 一样，画的是有腕子有掌的一条"""
    a, b = s.at(x, y); d = 0 if s.p['ph'] is None else np.sin(s.p['ph']/8*2*np.pi)*1.4; k = s.p['arm'] if k is None else k
    H = to or {0: (a+4.6+d, b+4.4), 1: (a+9.6, b+2.6), 2: (a+11.4, b+3), 3: (a+5.4, b-5), 4: (a+7.4, b+.6)}[k]; e = ((a+H[0])/2+(1.8 if k == 3 else -.6), max(b, H[1])+2.6-(k == 3)*1.4); limb7(s, (a, b), e, H, R, 1.7, sh, fingers=2); return H
def guo(s):
    d = s.p.get('do'); ph = s.p['ph']; hop = 0 if ph is None else -1.2*abs(np.sin(ph/8*2*np.pi)); b = s.p['bk']
    X, h = gait(s, 32, .5); shin7(s, 33, 55+hop, X, h, BERRY[:4], PAPER[0]); X, h = gait(s, 39, 0); shin7(s, 39, 55+hop, X, h, BERRY, PAPER[0])
    J_ = K.warp(s, K.jelly(K.sk(s, .2, 2.6)-1.3 if ph is not None else K.sk(s, i=.8), 36, 57)); fl = K.sk(s, 1.9, 4.6)-2.3 if ph is not None else K.sk(s, i=1.6)      # 灯笼壳是纸的，落脚压扁一下；果子在里头晚一格才坐下去；两片叶子晚两格扇一下
    hg = s.p.get('hg'); pf = hg.get('p', 0) if hg else 0      # hg = 讨价还价：p 灯笼壳鼓多圆（负的是瘪），lf 叶子竖几档，fl 叶尖耷拉，b 果子挪多少，m 嘴，bun 手里有没有包子，h 手
    if hg: J_ = K.warp(s, lambda x, y: (36+(x-36)*(1+.05*pf*np.clip(1-((y-46)/17)**2, .1, 1)), 57+(y-57)*(1+.03*pf))); fl = hg.get('fl', 0)
    with J_: guo_back(s, hop)
    with K.late(s, .5, K.sg(s, 2, .8)), K.warp(s, None if not fl else lambda x, y: (x, y+fl*np.clip(abs(x-35)/12, 0, 1)**1.3)): guo_stem(s, hop-pf*.75, hg.get('lf', 0) if hg else 0)
    x, y = s.at(39.4-b*3.4, 45.4+hop); y += K.sk(s, .9, 1.8, .6)-(ph is not None)*.7; x += K.sg(s, 2.2, .8, .3)
    if hg: x += hg.get('b', (0, 0))[0]; y += hg.get('b', (0, 0))[1]
    berry(s, x, y, '-' if d == 2 else s.p['e'], face_f(b), mouth=hg.get('m', 0) if hg else {1: 3, 2: 1}.get(d, 0))
    with J_, K.late(s, .6): guo_front(s, hop, b)
    if d: x, y = s.at(48.4, 50.6-(d == 1)*.6); bun(s, x, y, 1); sleeve7(s, 41, 54, BERRY, to=(x-1.6, y+2.4), sh=BERRY[0], k=0); return
    if hg: a_, c_ = s.at(43, 53); H = sleeve7(s, 43, 53, BERRY, to=(a_+hg['h'][0], c_+hg['h'][1]), sh=PAPER[0], k=0); bun(s, H[0]+3, H[1]-1.6); s.px(int(round(H[0])), int(round(H[1])), 'aa', {'a': BERRY[3]}); return
    H = sleeve7(s, 43, 53+hop, BERRY, sh=PAPER[0])
    if s.p['arm'] in (0, 4): bun(s, H[0]+3, H[1]-1.6); s.px(int(round(H[0])), int(round(H[1])), 'aa', {'a': BERRY[3]})
def guo_h(s, k):
    shin7(s, 33, 56, 32, 0, BERRY[:4], PAPER[0]); shin7(s, 39, 56, 39, 0, BERRY, PAPER[0]); y = 0 if k else -1; guo_back(s, y); guo_stem(s, y, k+1); x, q = s.at(39.4, 45.4+y)
    berry(s, x, q, 'O', mouth=3 if k else 2); guo_front(s, y); x, y = s.at(50.4, 52); bun(s, x, y, 1); sleeve7(s, 42, 54, BERRY, to=(x-2.6, y+2), sh=BERRY[0], k=0)

# ═════ 石头：同一种岩，两个人。01 是立着的岩板，一层一层的纹斜着走；15 是驼背的大圆石，头长在胸前
SAND = kr(50, .038, [.27, .33, .39, .45, .51, .57], 14); GREY = kr(38, .026, [.27, .33, .39, .45, .51, .56], 14); BUFFS = kr(52, .054, [.29, .35, .42, .48, .54, .60], 16); LICH = kr(92, .040, [.36, .43, .50, .56], 0); GAP = kr(30, .03, [.21])[0]
def chip(s, pts, R, r=5, sh=GAP, lines=(), hi=()):
    m = s.b(pts, R, r, sh=sh); [s.ln(m, z, R[0]) for z in lines]; [s.ln(m, z, R[-1]) for z in hi]; return m
def moss(s, pts, tip=()):
    m = s.b(pts, LICH, 2); [s.lb(z, LICH[1:], 1) for z in tip]; return m
def beakface(s, T, X, Y, R, e, back=0):
    """01 的头，侧着看：眉檐压着一个凿进去的眼窝，前头伸出一截带钩的石喙，下喙是另外一块"""
    f = face_f(back); q = lambda t: T(' '.join(','.join(['%.2f' % (X+float(z.rstrip('!').split(',')[0])*f), '%.2f' % (Y+float(z.rstrip('!').split(',')[1]))])+'!'*z.endswith('!') for z in t.split()))
    m = s.b(q('1,3.4! 6,2.6 11.6,4.4! 9.6,7 4,7.6 .4,6.4'), R[:4], 3, sh=GAP); k = s.b(q('1.4,-4 6,-3.6 11,-1 14,3 13.4,7.4! 11,4.4 6,3.6 1,4'), R, 4, sh=GAP); s.ln(k, q('3,-3 8,-1.6 12,1.8'), R[5]); s.ln(k, q('4,.4 7,1.2 10,3'), R[1]); s.ln(k, q('8.6,-.4 9.6,.2'), R[0])
    s.ct(s.a, q('-4,-2 0,-3 3,-2 3.4,1 1,2.6 -3,2'), R[1]); s.ct(s.a, q('-5.6,-4.4! 0,-5! 4.6,-3.6! 4,-1.8! -1,-2.4 -5.4,-1.8!'), R[4]); s.ln(s.a, q('-5,-4 0,-4.6 4,-3.4'), R[5]); s.ln(s.a, q('-4.6,-1.4 -1,-2 3.6,-1.4'), R[0]); s.ln(s.a, q('-3,3 -1,3.6 1,3'), R[3])
    a, b = parse(s.W(q('.4,.2')))[0][0]; a, b = int(round(a-.5)), int(round(b)); s.px(a-1, b-1, {'o': '.wd/.dd', 'O': '.wd/.dd/.dd', '-': '.../ddd'}[e], {'w': WHITE, 'd': PUP})
def toadface(s, X, Y, R, e, back=0):
    """15 的头：又宽又扁的石蟾。两只眼鼓在头顶上，嘴是一道横裂到腮的缝，下巴垂着"""
    f = face_f(back); q = lambda t: ' '.join(','.join(['%.2f' % (X+float(z.rstrip('!').split(',')[0])*f), '%.2f' % (Y+float(z.rstrip('!').split(',')[1]))])+'!'*z.endswith('!') for z in t.split())
    for x0 in (6.4, -3): s.b(q(f'{x0-3.4},-3 {x0-2.8},-7 {x0},-8.6 {x0+3},-6.8 {x0+3.4},-3'), R, 3, sh=R[0])
    h = s.b(q('-9,1 -7.4,-3.4 -2,-5 5,-4.8 10,-2.4 11.6,1.6 10.4,5.6 5,8.6 -3,8.4 -8,5.6'), R, 7, sh=R[0])
    s.ct(h, q('-8,3 0,3.8 6,3.4 12,2 11,6 5,9 -3,9 -8.4,6'), R[4]); s.ct(h, q('-6,6.6 2,7.6 9,6 5,9 -3,9'), R[2]); s.ln(h, q('-7.6,1.2 -4,2.8 2,3.2 7,2.6 11,1'), R[0]); s.ln(h, q('-8,.4 -7.2,2.6'), R[0]); s.ln(h, q('-6,.6 -2,1.8 3,2.2 7,1.6'), R[4]); s.ln(h, q('6.4,-1.4 7,-.6'), R[0]); s.ln(h, q('9.4,-.8 9.8,0'), R[0]); s.ct(h, q('-5,-2.6 -2,-3 -1,-1 -4,-.4'), R[2])
    for x0 in (-3, 6.4): a, b = parse(s.W(q(f'{x0+.4},-5.6')))[0][0]; a, b = int(round(a-.5)), int(round(b)); s.px(a-1, b-1, {'o': 'ddd/wdd', 'O': 'ddd/wdd/ddd', '-': '.../ddd'}[e], {'w': WHITE, 'd': PUP}); s.px(a-1, b-2, 'aaa', {'a': R[5]})
def stonearm(s, x, y, R, sh, to=None):
    """上臂一块小石头，小臂一块长的，手是一把碎石子"""
    a, b = s.at(x, y); d = 0 if s.p['ph'] is None else np.sin(s.p['ph']/8*2*np.pi)*1.6; k = s.p['arm']; H = to or {0: (a+3+d, b+12.4), 1: (a+10, b+5), 2: (a+11.4, b+5.6), 3: (a+8, b-2), 4: (a+8, b+3.4)}[k]
    e = (a+2.4+d*.5, b+6.4) if k == 0 and not to else ((a+H[0])/2+(2 if H[1] < b else -.6), max(b+5, H[1]+2.6)); ARMS.append([(a, b), e, H])
    lm(s, f'{a},{b},2.7 {(a+e[0])/2},{(b+e[1])/2},3 {e[0]},{e[1]},2', R, 3, sh=sh); lm(s, f'{e[0]},{e[1]},2 {(e[0]+H[0])/2},{(e[1]+H[1])/2},2.6 {H[0]},{H[1]},1.8', R[1:], 3, sh=sh); s.line(None, f'{e[0]-1.6},{e[1]-.6} {e[0]+1.4},{e[1]+.8}', R[0])
    g = np.array(H)+(np.array(H)-np.array(e))*.18; s.px(int(round(g[0]))-1, int(round(g[1]))-1, '.ba/bba/ab.', {'a': R[4], 'b': R[2]}); return H
def block(s, hx, hy, X, Y, R, w=3., sh=GAP):
    a, b = s.at(hx, hy); y = 63.4-Y; m = v(s, f'{a-w},{b} {a+w},{b} {X+w*1.1},{(b+y)/2} {X+w*1.5},{y-1.4} {X+w*1.3},{y}! {X-w*1.1},{y}! {X-w*1.2},{y-2.4}', R, 4, light=UP, sh=sh); s.line(m, f'{X-w*.6},{y-3} {X+w*.6},{y-3.4}', R[0]); s.line(m, f'{X+w*.2},{y-2.6} {X+w*.8},{y-2.8}', R[-1])
# 路人 01 重画（12-25，全员一排第 2 轮）：三块真的摞着的石头，石头之间垫着一块旧毯子，压出来的边往下坠；头是最亮的一块
ST7 = kr(44, .024, [.32, .40, .48, .56, .64, .71], 22); HD7 = kr(58, .030, [.36, .46, .56, .66, .75, .82], 18); RD7 = kr(38, .046, [.33, .41, .50, .58, .66, .73], 20); BLK = kr(30, .056, [.29, .36, .43, .51, .58], 16); AR7 = kr(50, .026, [.27, .34, .42, .50, .58, .65], 20); DRY = kr(78, .060, [.44, .54, .64, .72], 12)
BELLY = '22.4,49.4 23.6,43.4 28.6,39.6 36,38.6 44,40 48.8,44.6 49.6,50.4 46.4,56.4 39,58.8 29,58.2 23.6,55'
def belly7(s, W, R):
    m = chip(s, W(BELLY), R, 11, lines=(W('38,41 36.4,45.4 39,49 37.4,54'),), sh=GAP); s.ct(m, W('26,45 29.4,41.6 34,41 32,44.4 27.6,48.4'), R[5]); s.ct(m, W('38.6,43 44,43 47,47 45.6,51.6 41,49.6'), R[2]); s.ct(m, W('24,53 31,55.4 40,55.6 48,51.6 47,58 38,60 27,59'), R[1]); s.ct(m, W('31,49 34,48.4 35,51 32,52.4'), R[2]); return m
def slab7(s, W, R):
    m = chip(s, W('24.4,36.8 25.4,31.6 30.6,29 40,28.6 46.6,31.4 48.6,35.8 45,39.6 34,40.4 27,40'), R, 6, sh=GAP); s.ct(m, W('27.4,32.6 31,30.4 39,30 35,33 29.6,34.6'), R[5]); s.ct(m, W('26,37.4 34,38 47,36 45,41 27,41'), R[1]); s.ln(m, W('41,30 42.4,33 41.4,36.6'), R[1]); return m
def rug7(s, W, w=0):
    """毯子：夹在两块石头中间，压住的地方是一条缝，露出来的地方鼓着、往下坠"""
    m = v(s, W(f'24,40.4 30,39 40,39 48.6,39.6 50.4,42 {48.6+w*.4:.2f},44.4 {45.6+w*.5:.2f},43.8 {44.6+w:.2f},49.4! {40.6+w:.2f},48.4 {36.6+w:.2f},50.6! {35+w*.5:.2f},45 {30:.2f},43.8 {27+w*.3:.2f},46.6 {23.4+w*.3:.2f},45.4 22.6,42.6'), BLK, 3, light=UP, sh=ST7[0])
    s.line(m, W('24,41 34,41 49,41'), BLK[0]); s.line(m, W(f'39,42 {39.6+w*.6:.2f},48'), BLK[1]); s.line(m, W(f'42.4,42 {43+w*.6:.2f},48.4'), BLK[4]); s.line(m, W(f'{36.6+w*.8:.2f},47.6 {44.6+w*.8:.2f},46.6'), SAND[5]); s.line(m, W('27.6,42 26.6,45.4'), BLK[1])
def head7(s, T, e, f=1., tuft=0):
    """石头脑袋：眉檐往前挑，底下一个凿进去的眼窝，腮是一整块亮面，石喙两片，上片压着下片。T 把 (0,0) 起的点放到画布上"""
    m = v(s, T('-8.4,5 -9,-1 -6.6,-6.4 -1.4,-8.6 4,-7.6 7,-4 7,2 4.6,6.6 -1.4,8.4 -6,7.4'), HD7, 8, light=UP, sh=GAP)
    k = v(s, T('3.4,4 8,3.6 12.6,5.2! 10,7.6 5,8 2.4,7'), HD7[:4], 2, light=UP, sh=GAP); k = v(s, T('3.6,-3 8,-2.4 13,.4 15.6,4 14.8,8! 12,5.2 8,4 3.4,4.4'), HD7[1:], 4, light=UP, sh=HD7[0]); s.line(k, T('4.6,3.4 8.6,3.2 12.4,4.6'), HD7[1]); s.line(k, T('5,-2 9,-1 13,2'), HD7[5]); s.line(k, T('10,.4 11,1'), HD7[1])
    s.cut(m, T('-7.4,-3 -4.6,-6.4 -.6,-7.4 -2,-4 -5.6,-1'), HD7[5]); s.cut(m, T('-8.6,3 -4,5 1,5.4 4,4.4 3.4,8 -2,9 -8,7.6'), HD7[2]); s.cut(m, T('-.6,-3.4 4.8,-3 4.6,0 2,1.4 0,.4'), HD7[2]); s.cut(m, T('-3,-4.6 1,-5.4 5.8,-4 5.4,-2.6 0,-3 -3,-3'), HD7[5]); s.line(m, T('-5.4,-1.6 -4.6,2 -6,5'), HD7[2])
    s.cut(m, T('-9,-3 -6.4,-3.4 -5.6,0 -7,2.6 -9.4,2'), LICH[2]); s.cut(m, T('-8.4,-2.4 -6.8,-2.4 -6.8,-.4 -8.4,0'), LICH[3]); a, b = parse(T('2.2,-2.4'))[0][0]; x, y = int(round(a-1.4)), int(round(b)); s.px(x, y, {'o': 'ddw/ddw/.gg'[::1] if f < 0 else 'wdd/wdd/gg.', 'O': 'wdd/wdd/wdd/.gg', '-': '.../ddd/gg.'}[e], {'w': '#efd8b4', 'd': PUP, 'g': HD7[4]})
    t = tuft; k = v(s, T(f'1.4,-7 {.6+t*.2},-10.6 {-3+t*.6},-13.4 {-7.6+t},-14.6! {-6.2+t*.6},-11.8 {-11.4+t},-11.8! {-8.8+t*.5},-9 {-12+t*.7},-6.8! -7.6,-4.6 -4,-6.4'), DRY[:3], 3, light=UP, sh=HD7[0]); [s.line(k, T(z), DRY[0]) for z in (f'-2,-7.6 {-6+t*.6},-11.4', f'-4.6,-6.4 {-8.6+t*.5},-8.6')]      # 12-25：细毛抱成一撮，中间留住暗里子。游戏的边光会把一两像素粗的东西整根刷白
def rock7(s, x, y, to=None):
    """胳膊：三块石头，肩窝里一块圆的，肘上一颗小石子卡着，小臂一头大一头小，手是三块碎的"""
    a, b = s.at(x, y); d = 0 if s.p['ph'] is None else np.sin(s.p['ph']/8*2*np.pi)*2; k = s.p['arm']; h_ = K.sg(s, 1.3, 3., 1.); H = to or {0: (a+3+h_, b+13-max(0, h_)*.7), 1: (a+10, b+5), 2: (a+11.4, b+5.6), 3: (a+8, b-2), 4: (a+8, b+3.4)}[k]; e = (a+3.4+d, b+7) if k == 0 and not to else ((a+H[0])/2+(2 if H[1] < b else -.6), max(b+5.6, H[1]+3)); ARMS.append([(a, b), e, H]); A, E, Q = (np.array(q, float) for q in ((a, b), e, H)); u = (Q-E)/max(np.hypot(*(Q-E)), .1); g = lambda q, r: f'{q[0]:.2f},{q[1]:.2f},{r}'
    lm(s, g(A, 3.2)+' '+g(A+(E-A)*.62, 2.6), AR7, 4, sh=GAP); lm(s, g(E-u*.2, 1.9)+' '+g(E+u*.6, 1.8), HD7[:5], 2, sh=GAP); lm(s, g(E+(Q-E)*.34, 2.3)+' '+g(Q-u*.8, 1.7), AR7[1:], 3, sh=GAP); s.line(None, f'{A[0]-1.6:.2f},{A[1]-1.8:.2f} {A[0]+1:.2f},{A[1]-2.2:.2f}', AR7[5])
    q = Q+u*1.4; n = np.array([-u[1], u[0]]); lm(s, g(q, 1.8)+' '+g(q+u*.8, 1.5), HD7[1:5], 2, sh=RD7[0]); [s.line(None, f'{p[0]:.2f},{p[1]:.2f} {r[0]:.2f},{r[1]:.2f}', HD7[c]) for p, r, c in ((q+u*1.4+n*1.4, q+u*2.8+n*1.6, 3), (q+u*1.6-n*.2, q+u*3.4-n*.2, 4))]; return H
def foot7(s, hx, hy, X, Y, R):
    """腿：上头一块圆石，底下一块扁的，中间一道缝"""
    a, b = s.at(hx, hy); y = 63.4-Y; lm(s, f'{a},{b},3.4 {(a*.4+X*.6)+.4},{y-4.4},2.8', R[:-1], 3, sh=GAP); m = v(s, f'{X-3.2},{y}! {X-3.4},{y-2.4} {X-1.4},{y-4} {X+2.4},{y-3.8} {X+4.4},{y-1.8} {X+4.2},{y}!', R, 3, light=UP, sh=GAP); s.line(m, f'{X-1.6},{y-3} {X+2},{y-3}', R[-1])
def gecko7(s, w):
    g = kr(70, .056, [.36, .47, .58, .68], 0); s.lb(f'28.4,44,1.5 {24.6+w*1.6},41.6,1.4', g, 2, GAP); s.b(f'{25.6+w*2},39.2 {22+w*2},38.6 {19.4+w*2},40.8 {21.6+w*2},42.8 {25.4+w*2},42.8', g, 2, sh=GAP); x, y = s.at(22.6+w*2, 40.4); s.px(int(x), int(y), 'd', {'d': PUP}); w or s.ln(None, '25.4,43 23.4,45', g[1])
def shi(s):
    """01：石摞。胖肚子一块、肩膀一块、脑袋一块；小动作是毯子底下探出一只小壁虎"""
    d = s.p.get('do') or 0; I = lambda t: t; X, h = gait(s, 31, .5, 3); foot7(s, 31, 55, X, h, ST7[:5]); X, h = gait(s, 40.6, 0, 3); foot7(s, 40, 55, X, h, ST7)
    q = K.wav(s, 1.2)*.9
    with K.late(s, .3, q): belly7(s, I, ST7); moss(s, '24,52 27,50 29.4,52.6 28,56 24.6,55')
    if d: gecko7(s, 1 if d == 1 else 0)
    with K.late(s, .9, K.sg(s, 2.2, 1.5), K.sk(s, 1.3, 1.)):                                             # 三块石头摞着走：肚子先沉，肩膀那块晚一格砸下来，脑袋再晚一格；石头不压扁，是缝一开一合
        rug7(s, s.W, -K.sg(s, 3.2, 2.6, .9))
        with K.warp(s, K.rock(K.sg(s, 2.2, 3.6, .9), 36, 40)): slab7(s, I, RD7)
    with K.late(s, 1.7, K.sg(s, 3., 2.), K.sk(s, 2.5, 1.7)):
        b = s.p['bk']; f = face_f(b); lm(s, s.W('32,29.4,3 39,29.2,3'), ST7[:3], 2, sh=GAP); x, y = s.at(34-b*2.4, 20.2)
        head7(s, lambda t: ' '.join(','.join(['%.2f' % (x+float(z.rstrip('!').split(',')[0])*f), '%.2f' % (y+float(z.rstrip('!').split(',')[1]))])+'!'*z.endswith('!') for z in t.split()), s.p['e'], f)
    with K.late(s, .9, K.sg(s, 2.2, 1.5), K.sk(s, 1.3, 1.)): rock7(s, 44, 34.4)
def rubble(s, L):
    for pts, R, ln, hi in L: chip(s, pts, R, 5, lines=ln, hi=hi)
def shi_h(s, k):
    I = lambda t: t
    if k == 0:
        chip(s, '23,63.4! 22,58 26,54 36,53 47,54.4 50.6,59 49,63.4!', ST7[:5], 5, hi=('26,56 36,54.6',)); W = lambda t: K._turn(t, -3, 36, 48, .4, 1.6); belly7(s, W, ST7); rug7(s, lambda t: K._turn(t, 0, 36, 48, 0, 3.4)); slab7(s, lambda t: K._turn(t, 5, 36, 36, 0, 4.6), RD7); y, a, x = 27.6, 5, 35
    else:
        chip(s, '15,63.4! 15.4,58.6 20,54.4 30,54 36,57.6 36,63.4!', RD7, 5, hi=('19,56.6 28,55.6',)); chip(s, '34,63.4! 35,57 42,53.6 52,54.6 58,59 57,63.4!', ST7, 5, lines=('46,55 45,59 47,62',), hi=('39,56 48,55.4',)); chip(s, '54,63.4! 56,60 60,59.6 62.6,63.4!', HD7[:5], 2); rug7(s, lambda t: K._turn(t, 6, 36, 42, 1, 10.6)); slab7(s, lambda t: K._turn(t, -4, 36, 36, -1, 16), RD7); moss(s, '17.6,58 21,56 24,57.6 21,60.4'); y, a, x = 41, 14, 37
    q = QT(x, y, a); head7(s, q, s.p['e'], tuft=k)
def QT(X, Y, g):
    c, z = np.cos(np.radians(g)), np.sin(np.radians(g))
    def q(t):
        o = []
        for p in t.split(): a, b = (float(n) for n in p.rstrip('!').split(',')); o.append(f'{X+a*c-b*z:.2f},{Y+a*z+b*c:.2f}'+'!'*p.endswith('!'))
        return ' '.join(o)
    return q
def lei(s):
    """15：驼背的大圆石。背上一层青苔长着小草，头从胸口伸出来；小动作是一颗小石子从背上滚下来，它瞄一眼"""
    d = s.p.get('do') or 0; I = lambda t: t; X, h = gait(s, 30, .5, 3); block(s, 31, 55, X, h, BUFFS[:4], 3.2); X, h = gait(s, 41, 0, 3); block(s, 40, 55, X, h, BUFFS, 3.8)
    sq = K.sk(s, .9, 2.)-1 if s.p['ph'] is not None else K.sk(s, i=.9); J_ = K.warp(s, K.jelly(sq, 34, 58)); J_.__enter__()      # 一大坨石头肚皮：落脚后一格多才摊到底，往两边鼓
    m = s.b('19.6,46 20,37 24.4,29 32,24.6 40,25.4 46,30 49.4,38 48.4,47 45,54 36,57.6 26,56 21,51.6', BUFFS, 15)
    for z, c in (('23,33 28,36.6 27,43 31,48', 1), ('28,36.6 34,35', 1), ('24.4,47 30,51 38,52.6', 0), ('22.4,36 26,29.6 32,26', 5), ('32,48.6 36,46 41,47.4', 1), ('24.4,34 28.8,37.6', 4)): s.ln(m, z, BUFFS[c])
    s.ct(m, '21,40 24,39 25.4,43 23,46 20,45', BUFFS[1]); s.ct(m, '33,28 37,27.4 38.4,30 35,31.6', BUFFS[4]); s.ct(m, '24,52 34,55 45,51 44,56 34,59 25,57', BUFFS[1])
    with K.late(s, .8, K.sg(s, 2.6, .8), K.sk(s, 2.2, .8)): moss(s, '21.6,34.6 24,28.4 30,24.4 37,23.6 42,25.8 39.6,28 36,26.8 33.6,30 30,28.4 27.6,32.6 25,31.6 23.6,36', ()); g_ = K.sg(s, 3.2, 2.2, 1.); f_ = K.sk(s, 2.4, 1.6); t_ = s.b(f'23.6,29.4 {24+g_*.3:.2f},{25.8+f_*.4:.2f} {24.6+g_*.7:.2f},{23+f_*.7:.2f}! {27.4+g_*.4:.2f},{23.8+f_*.5:.2f} {29.6+g_:.2f},{19.8+f_:.2f}! {31.4+g_*.6:.2f},{22.4+f_*.6:.2f} {34.8+g_:.2f},{20.8+f_:.2f}! {35+g_*.5:.2f},{23+f_*.5:.2f} {39.4+g_*.8:.2f},{22.8+f_*.7:.2f}! 38.6,26.6 34,26 28.6,27.4', LEAF[1:5], 3); [s.ln(t_, z, LEAF[1]) for z in (f'27.4,27 {27.6+g_*.4:.2f},{24+f_*.5:.2f}', f'32,25.6 {32+g_*.6:.2f},{22.8+f_*.6:.2f}', f'35.4,25.6 {36+g_*.5:.2f},{23.6+f_*.5:.2f}')]      # 12-25：细毛抱成一撮，中间留住暗里子。游戏的边光会把一两像素粗的东西整根刷白
    J_.__exit__()
    b = s.p['bk']; u = d*.4+K.sk(s, 1.6, 1.8, .8); toadface(s, 42-b*5, 36.6+u, BUFFS, 'o' if d else s.p['e'], b)
    if d: x, y = (17.6, 35) if d == 1 else (14.6, 61.6); x, y = s.at(x, y); y = y if d == 1 else 62; s.px(int(x), int(y)-1, '.ab./abbc/.bc.' if d == 1 else '.ab/abb/bbc', {'a': BUFFS[5], 'b': BUFFS[3], 'c': BUFFS[1]})
    if s.p['arm'] in (0, 4) or s.p['ph'] is not None: x, y = s.at(50, 53); x += K.sg(s, 1.2, 2., .3); y -= abs(K.sg(s, 1.2, 1.)); crate(s, x, y, K.sg(s, 2.7, 4., 1.3)); a, c = s.at(45, 43); stonearm(s, 45, 43, BUFFS, GAP, to=(x-3+(s.p['arm'] == 4)*5, y-3.4-(s.p['arm'] == 4)*4))
    else: x, y = s.at(50, 57.6); crate(s, x, 56.4); stonearm(s, 45, 43, BUFFS, GAP)
def crate(s, x, y, tw=0):
    """tw = 篮子底往一边荡几像素，提手那头不动。柳条篮子：一层压一层的编纹，提手，里头几根菜"""
    Q = lambda t: t if not tw else ' '.join(','.join(['%.2f' % (float(p[0])+tw*(float(p[1])-y+6.4)/13), '%.2f' % (float(p[1])-abs(tw)*.12)])+'!'*z.endswith('!') for z in t.split() for p in [z.rstrip('!').split(',')])
    s.fill(s.blob(Q(f'{x-5},{y} {x-2},{y-3.4} {x+2},{y-3} {x+5},{y}')), LEAF[2]); s.line(None, Q(f'{x-3},{y-1} {x-3.6},{y-4}'), LEAF[4]); s.line(None, Q(f'{x+1},{y-1} {x+2.4},{y-4.4}'), LEAF[3]); s.line(None, Q(f'{x-4.6},{y} {x-3},{y-6} {x+2},{y-6.4} {x+4.8},{y}'), HEMP[2])
    m = v(s, Q(f'{x-5.6},{y}! {x+5.6},{y}! {x+4.6},{y+4} {x+3.4},{y+6.6} {x-3.4},{y+6.6} {x-4.8},{y+4}'), HEMP, 4, light=UP, sh=GAP); s.line(m, Q(f'{x-5},{y+.6} {x+5},{y+.6}'), HEMP[4]); s.line(m, Q(f'{x-5},{y+2.4} {x},{y+3} {x+5},{y+2.2}'), HEMP[1]); s.line(m, Q(f'{x-4},{y+4.6} {x},{y+5.2} {x+4},{y+4.4}'), HEMP[1]); [s.line(m, Q(f'{x+i},{y+1.4} {x+i*.9},{y+6}'), HEMP[1]) for i in (-2.4, 1.6)]
def lei_h(s, k):
    I = lambda t: t
    if k == 0:
        rubble(s, [('24,63.4! 25,59 32,57.6 34,63.4!', BUFFS[:4]+BUFFS[3:5], (), ()), ('38,63.4! 39,59 46,58 49,63.4!', BUFFS, (), ())]); T = lambda t: K._turn(t, 0, 0, 0, 0, 5); q = 5
    else: T = lambda t: K._turn(t, 0, 0, 0, -2, 9); q = 9
    if k: rubble(s, [('44,63.4! 45,58.6 51,57.4 56,60 56.6,63.4!', BUFFS, ('48,61 54,61',), ('47,59.4 51,58.6',))])
    m = s.b(T('19.6,46 20,37 24.4,29 32,24.6 40,25.4 46,30 49.4,38 48.4,47 47,54.4! 22,54.4!') if k else T('19.6,46 20,37 24.4,29 32,24.6 40,25.4 46,30 49.4,38 48.4,47 45,54 36,56.6 26,55 21,51.6'), BUFFS, 15)
    for z, c in (('23,33 28,36.6 27,43 31,48', 1), ('28,36.6 34,35', 1), ('24.4,47 30,51 38,52.6', 0), ('22.4,36 26,29.6 32,26', 5)): s.ln(m, T(z), BUFFS[c])
    s.ct(m, T('21,40 24,39 25.4,43 23,46 20,45'), BUFFS[1]); s.ct(m, T('20,50 30,52 48,50 48,57 20,57'), BUFFS[1]); moss(s, T('21.6,34.6 24,28.4 30,24.4 37,23.6 42,25.8 39.6,28 36,26.8 33.6,30 30,28.4 27.6,32.6 25,31.6 23.6,36')); t_ = s.b(T('23.6,29.4 24,25.8 24.6,23! 27.4,23.8 29.6,19.8! 31.4,22.4 34.8,20.8! 35,23 39.4,22.8! 38.6,26.6 34,26 28.6,27.4'), LEAF[1:5], 3); [s.ln(t_, T(z), LEAF[1]) for z in ('27.4,27 27.6,24', '32,25.6 32,22.8', '35.4,25.6 36,23.6')]
    toadface(s, 42.6, 36.6+q+k*4.4, BUFFS, s.p['e'])
    crate(s, s.at(60-(k == 0)*7, 57)[0], 56.4)

# ═════ 路人 17：壁虎，住在一根尖螺里
GEC = kr(56, .050, [.29, .36, .44, .52, .59, .65], 12); SHEL = kr(26, .046, [.28, .34, .41, .47, .53, .59], 18)
def paw(s, X, y, R):
    """壁虎的脚：四根趾头张开，趾尖是圆垫子"""
    for dx in (-2, .6, 3.4): s.line(None, f'{X},{y-2} {X+dx},{y}', R[2]); s.px(int(round(X+dx)), int(y), 'aa' if dx > 0 else 'a', {'a': R[4] if len(R) > 4 else R[-1]})
def gleg(s, hx, hy, X, Y, R, back=0, sh=None):
    a, b = s.at(hx, hy); y = 63-Y; ex = (a+X)/2+(-3 if back else 2.6); ey = (b+y)/2-.8; lm(s, f'{a},{b},2.5 {ex},{ey},1.6', R, 3, sh=sh); lm(s, f'{ex},{ey},1.7 {X},{y-1.8},1.1', R[1:], 2, sh=sh); paw(s, X, y, R)
def geck(s, X, Y, e, f=1., tongue=0):
    q = lambda t: ' '.join(','.join(['%.2f' % (X+float(z.rstrip('!').split(',')[0])*f), '%.2f' % (Y+float(z.rstrip('!').split(',')[1]))])+'!'*z.endswith('!') for z in t.split())
    h = v(s, q('-6.4,2 -5.8,-2.4 -2.4,-5.8 1.6,-5.8 4,-3 7.6,-1.4 9.2,1 7.4,3.4 2,4.8 -4,4.8'), GEC, 6, light=UP, sh=SHEL[0])
    s.cut(h, q('-3,2.6 3,3.2 8.6,1.8 7.4,3.8 2,5.2 -4,5'), GEC[4]); s.line(h, q('-3.4,2.4 1,2.8 5,2.4 8.8,1.2'), GEC[0]); s.line(h, q('-5.4,-1.6 -2.6,-4.8 1.2,-5'), GEC[5]); [s.line(h, q(z), GEC[2]) for z in ('-5,.6 -3.6,.2', '4.4,-1 5.4,-.4')]; a, b = parse(q('7.4,-.4'))[0][0]; s.px(int(round(a)), int(round(b)), 'a', {'a': GEC[0]})
    k = s.cut(h, q('-2.6,-3.4 .6,-4.6 2.8,-2.4 1.6,.4 -1.4,.4'), GEC[1]); a, b = parse(q('0,-2'))[0][0]; a, b = int(round(a)), int(round(b)); s.px(a-1, b-1, {'o': 'ybw/ybb/yyy', 'O': 'bbw/bbb/ybb', '-': '.../gbb/bg.'}[e], {'y': BILL[3], 'b': PUP, 'w': WHITE, 'g': GEC[3]})
    if tongue: P_ = kr(16, .085, [.38, .48, .56]); lm(s, (q('8,2.2')+',1 '+q('10.6,.6')+',1 '+q('9.4,-1.6')+',1.2') if tongue == 1 else (q('6.6,2')+',1 '+q('7,-2.6')+',1.1 '+q('2.4,-3.6')+',1.4'), P_, 2)
def hu(s):
    b = s.p['bk']; d = s.p.get('do') or 0; ph = s.p['ph']; w = 0 if ph is None else np.sin(ph/8*2*np.pi)
    t1, t2 = K.sg(s, 1.4, 1., .4), K.sg(s, 2.8, 2.6, 1.2); s.lb(f'30,56,2.6 23,59.4,1.9 {17.6-abs(t1)*.3},{59.6+t1},1.3 {14.6-t2*.4},{min(56.6+t2, 60.6)},.9', GEC[:5], 3)                                              # 尾巴从壳底下拖出来
    X, h = gait(s, 36, 0, 2.4); gleg(s, 35, 54, X, h, GEC[:4], 1); X, h = gait(s, 53, .5, 2.4); gleg(s, 48, 53, X, h, GEC[:4])
    m = s.b('28,55 34,50 44,48.4 51,47 55,49.6 53,54.4 46,57.8 34,58.8', GEC, 6); s.ct(m, '30,57 38,56.4 47,55.6 53,51.6 54,55 46,59 34,60', GEC[4]); s.ln(m, '33,56 42,55.6 50,53', GEC[1])
    # 螺塔：每一圈都不一样高，越往下越鼓，圈和圈之间压着影子；口沿翻出来一道厚边
    hg = s.p.get('hg')                                                                              # hg = 讨价还价：g 整座壳往前压几度，hd 头挪多少，h 手
    R_ = K.warp(s, K.rock(*hg['g']) if hg else K.rock(K.sg(s, 2.6, 3.4, 1.5), 36, 54, 0, K.sk(s, 1.2, 1.6)-(s.p['ph'] is not None)*.6)); R_.__enter__()      # 壳是硬的一整座，不弯：身子往前走，它晚两格才跟着往前点，尖上走得最远
    T = [(17, 10.4, 2, 2.6), (19.2, 15, 3.4, 3.4), (21.6, 21, 5.4, 4.6), (25, 28.4, 7.8, 5.6), (29, 37.4, 10.2, 6.8), (33.4, 47.4, 12.4, 7.8)]; c, z = np.cos(.42), np.sin(.42)
    for i, (x, y, w_, h_) in enumerate(T):
        p = lambda u, r: f'{x+w_*u*c+h_*r*z:.2f},{y-w_*u*z+h_*r*c:.2f}'; m = s.b(' '.join(p(u, r) for u, r in ((-1, .1), (-.86, -.7), (-.1, -1), (.8, -.8), (1.04, .1), (.8, .8), (0, 1), (-.8, .85))), SHEL, 6, sh=SHEL[0])
        if w_ > 5: s.ln(m, ' '.join(p(u, r) for u, r in ((-.9, .42), (-.2, .5), (.6, .4), (.96, .1))), SHEL[1]); s.ln(m, ' '.join(p(u, r) for u, r in ((-.7, -.36), (0, -.5), (.7, -.4))), SHEL[4]); [s.ct(m, f'{p(u, -.9)} {p(u+.2, -.3)} {p(u+.12, .5)} {p(u-.06, .5)} {p(u, -.3)}', SHEL[2]) for u in ((-.3+i*.07,) if i < 5 else (-.5, .22))]
    s.ct(s.a, '18,18.4! 21,17 21.6,20 19,21', SHEL[1]); m = s.b('42.4,42 45.6,43.6 47.6,48 46.6,53 43.6,55.6 44.4,49', kr(40, .050, [.40, .48, .56, .62], 10), 3, sh=SHEL[0]); s.ln(m, '43.6,43.4 45.8,48.6 44.6,54', SHEL[1]); R_.__exit__()
    X, h = gait(s, 31, .5, 2.4); gleg(s, 30, 55.4, X, h, GEC, 1, SHEL[0]); s.lb(f'47,50.4,3.4 52,{48.6+d*.2},3.2 {55-b*3+(hg['hd'][0] if hg else 0)},{46.6+(hg['hd'][1] if hg else 0)},3', GEC, 3, SHEL[0]); s.ln(None, '48,52.6 52.4,51', GEC[1])
    if hg and 'h' in hg: a_, c_ = s.at(50, 51); sleeve(s, 50, 51, GEC[1:], to=(a_+hg['h'][0], c_+hg['h'][1]), sh=GEC[0], w=2, k=0)
    elif s.p['arm'] and ph is None: s.hand(50, 51, GEC[1:], 1.6, 'hold', GEC[0])
    else: X, h = gait(s, 48, 0, 2.4); gleg(s, 48.6, 52.6, X, h, GEC, 0, GEC[0])
    x, y = s.at(57-b*3.4, 44.4); y += K.sk(s, .4, -1.2, .5); x += K.sk(s, 2.4, 1.6); x += hg['hd'][0] if hg else 0; y += hg['hd'][1] if hg else 0; geck(s, x, y, '-' if d == 2 else s.p['e'], face_f(b), d)

# ═════ 没人要的鹅：颈圈的位置、喇叭嘴、每一格的姿势都照旧
NK = kr(52, .046, [.36, .46, .56, .65, .73, .80], 14); TIP = kr(76, .046, [.52, .64, .74]); GG = kr(40, .050, [.31, .39, .47, .54, .61, .67], 14); WG = kr(58, .046, [.35, .42, .49, .56, .62], -4); LEG = kr(34, .070, [.33, .42, .51, .59], 12); HORN = kr(66, .078, [.38, .47, .56, .65, .73], 6)
def goose(p=None):
    p = {**dict(n='42,50 44.4,45 44,39', head=(45, 37), wing=0, l=(34, 38), up=(0, 0), dy=0, e='o', open=0, flip=0, thin=0), **(p or {})}; s = S(80, 68); d = p['dy']; t = p['thin']
    for i, (x, u, R) in enumerate(((p['l'][0], p['up'][0], LEG[:3]), (p['l'][1], p['up'][1], LEG))):                       # 毛裤腿、关节、带蹼的脚
        hx = 36+(x-36)*.5; lm(s, f'{hx},{56+d},2.6 {hx+.2},{58.6+d},1.5', GG[1:4] if i else GG[:3], 2); lm(s, f'{hx+.2},{59+d},1.1 {x},{61.8-u},1', R, 2); s.px(int(round((hx+x)/2)), int(round((60.6+d+61.6-u)/2)), 'a', {'a': R[-1]})
        v(s, f'{x-1.6},{63.4-u}! {x-.8},{61.8-u} {x+1.4},{61.4-u} {x+4.4},{62.6-u} {x+4.4},{63.4-u}!', R, 2, light=UP); s.px(int(round(x+1.6)), int(round(62.6-u)), 'a', {'a': R[0]})
    a, b = 26+t*5, 46-t*5; W = p['wing']
    if W == 2: g = v(s, f'30,{50+d} 26,{42+d} 28.6,{34+d}! 31,{37+d} 33,{35.6+d}! 36,{41+d} 38,{49+d}', WG[:4], 4, light=UP); s.line(g, f'30.6,{38+d} 33,{48+d}', WG[0])
    t < 1 and [v(s, z, GG[:5], 2, light=UP) for z in (f'{a+4},{52+d} {a-1},{50+d} {a-4.4},{46.4+d}! {a+1},{47.4+d}', f'{a+4},{53+d} {a-2},{52+d} {a-4.6},{49.6+d}! {a+1},{49+d}')[(parse(p['n'])[-1][0][1] > 43 and p['wing'] == 0)*2:]]                                                       # 尾巴两撮翘着
    q = [q_ for q_, _ in parse(p['n'])]; n = lm(s, ' '.join(f'{x},{y+d},{w}' for (x, y), w in zip(q, (4, 2.7, 2, 1.8))), NK, 5)
    m = v(s, f'{a},{48+d} {a+4},{48.4+d} 32,{46+d} 40,{45+d} {b-.4},{47+d} {b+1.4},{51+d} {b-.6},{55+d} 40,{58.6+d} 32,{58.4+d} {a+2.4},{54.4+d}', GG, 9, light=UP)
    s.cut(m, f'{b-6},{47+d} {b-1},{47+d} {b+.8},{51+d} {b-2},{55+d} {b-6},{54+d}', GG[4]); s.line(m, f'{b-5},{49.6+d} {b-3},{51.4+d} {b-1},{50.6+d}', GG[3]); s.line(m, f'{b-5},{53+d} {b-3},{54.4+d}', GG[3]); s.cut(m, f'{a+3},{55.4+d} 34,{57+d} 42,{56.4+d} 40,{60+d} 31,{60+d}', GG[1])
    X, Y = np.array([k[0] for k in q]), np.array([k[1]+d for k in q]); [s.line(n, ' '.join(f'{x+o},{y}' for x, y in zip(X, Y)), NK[c]) for o, c in ((1., 5),)]
    x, y = p['head']; y += d; hd = v(s, f'{x-3.4},{y+.2} {x-2},{y-2.8} {x+1.4},{y-3.4} {x+3.4},{y-1} {x+2.4},{y+2.2} {x-1.6},{y+2.6}', NK, 4, light=UP); s.cut(hd, f'{x-2},{y+.8} {x+.6},{y+.6} {x+1.4},{y+2.4} {x-1.6},{y+2.8}', NK[5]); s.line(hd, f'{x-3},{y+1.4} {x-1},{y+2.4}', NK[1])
    k = 1.6 if p['open'] else 0; o = v(s, f'{x+2},{y-1.6} {x+4.2},{y-1.2} {x+6},{y-2.8-k} {x+7.6},{y-3.2-k} {x+8},{y+.2} {x+7.4},{y+3.4+k} {x+5.8},{y+3+k} {x+4.2},{y+1.6} {x+2},{y+1.6}', HORN, 3, light=UP); s.line(o, f'{x+3},{y+1} {x+5},{y+1.6}', HORN[0]); s.line(o, f'{x+4},{y-.8} {x+6.2},{y-1.8-k}', HORN[4]); s.line(s.a, f'{x+7.4},{y-1.8-k} {x+7.4},{y+2+k}', DARK); s.line(s.a, f'{x+2.4},{y-1.4} {x+2.4},{y+1.4}', HORN[1])
    s.px(int(round(x)), int(round(y-1.4)), {'o': '.a/wd', '-': '../dd'}[p['e']], {'a': NK[1], 'd': DOT, 'w': '#e2c6a0'})
    if t < 1:                                                                                              # 翅膀：肩上一片软羽，底下一根压一根的长羽
        U, L = [(f'28.6,{49.4+d} 34,{47+d} 41.6,{48.6+d} 40,{53+d} 32,{53.4+d}', [(39, 50.6, 27, 56), (38, 50, 24.4, 54.4), (36, 49.6, 22.4, 52.4)]), (f'41,{52+d} 37,{46.4+d} 30,{44+d} 27,{47+d} 32,{53+d} 37,{55+d}', [(37, 53, 27.6, 55), (36, 51.4, 24.4, 52), (34, 49.4, 22.4, 48.4), (32, 47.4, 22.6, 44.4)]), (f'41,{52+d} 37,{45+d} 32,{39+d} 28.6,{42+d} 32,{49+d} 37,{55+d}', [(37, 53, 27, 52.6), (35.6, 50, 23.6, 48.6), (34, 47, 21.6, 43.4), (33, 44, 21.6, 38.4), (32, 41, 24, 34)])][W]
        for i, (x0, y0, x1, y1) in enumerate(L): lm(s, f'{x0},{y0+d},2.2 {(x0+x1)/2},{(y0+y1)/2+d+.4},2 {x1},{y1+d},.9', WG[:4] if i % 2 else WG[1:], 2, sh=GG[1] if i == 0 else WG[0]); lm(s, f'{x0+(x1-x0)*.66},{y0+(y1-y0)*.66+d},1.3 {x1},{y1+d},.9', TIP, 1)      # 羽尖是浅的
        g = v(s, U, WG, 4, light=UP, sh=WG[0]); c = np.array([k for k, _ in parse(U)]).mean(0); s.line(g, f'{c[0]-3},{c[1]+.6} {c[0]-1},{c[1]+1.6} {c[0]+1},{c[1]+.6}', WG[1]); s.line(g, f'{c[0]},{c[1]-1} {c[0]+2},{c[1]} {c[0]+4},{c[1]-.8}', WG[1])
    a = np.array(s.tidy().im()); a = rim(a) if p.get('rim', 1) else a
    if p['flip']: o = np.zeros_like(a); o[:, :73] = a[:, 72::-1]; a = o
    return a
def geese():
    was = K.goose; K.goose = goose
    try: return [K.goose_cell(i) for i in range(21)]
    finally: K.goose = was

# ═════ 盖盖：姿势照 crowd.py 的 kid，换掉脚、手、脸和身上的纹
N5 = kr(76, .034, [.45, .54, .64, .73, .82, .89], 24)
GNU = kr(66, .050, [.44, .54, .64, .73, .82], 22); GPA = kr(78, .036, [.62, .74, .87, .95, .985], 14); GCR = kr(84, .030, [.70, .82, .92, .97], 12); GCL = kr(18, .092, [.34, .43, .52, .61, .70], 18)      # 果仁身子收深一档，脸和手提亮，中间压一条红布裤
def gai_ns():
    import inspect; g = dict(K.__dict__); g.update(ROSE=GNU, SKIN=GPA, BALD=GCR, BARK=K.SHELL, rim=lambda a: a)
    def foot(s, X, y, C): m = v(s, f'{X-1.8},{y+.4}! {X-1.8},{y-1.8} {X},{y-3.2} {X+2.4},{y-2} {X+3.8},{y+.4}!', K.SHELL[1:], 2, light=UP); s.line(m, f'{X-1},{y} {X+3},{y}', K.SHELL[0])
    def grain(s, m, y0):                                                                               # 果仁身子：背上一道亮；底下兜一条红布裤，肚子把布撑圆，褶子往带子那头收
        for z, c in ((f'31.4,{41+y0} 30,{46+y0}', GNU[1]), (f'26.8,{44+y0} 26.4,{49+y0}', GNU[4])): s.ln(m, z, c)
        c_ = s.ct(m, f'23,{49.6+y0} 28,{51.4+y0} 36,{53.6+y0} 42,{53.6+y0} 48,{51+y0} 48,{61+y0} 23,{61+y0}', GCL[2])
        s.ct(m, f'23,{54+y0} 28,{56+y0} 36,{57+y0} 44,{55.6+y0} 47,{54+y0} 46,{61+y0} 24,{61+y0}', GCL[1]); s.ct(m, f'27,{52+y0} 32,{53+y0} 34,{55+y0} 29,{55.4+y0}', GCL[3]); s.ct(m, f'41,{54.4+y0} 45,{52.6+y0} 45.6,{54+y0} 42,{55.6+y0}', GCL[3])
        s.ln(m, f'24.6,{50.4+y0} 30,{52+y0} 37,{53.6+y0} 43,{53.2+y0} 46.4,{51.6+y0}', GCL[4]); s.ln(m, f'36.6,{54.6+y0} 36,{58+y0}', GCL[0]); s.ln(m, f'29,{54+y0} 31,{57.4+y0}', GCL[0]); s.ln(m, f'28.6,{51+y0} 30.4,{46+y0} 33.4,{41+y0}', GCL[2]); s.ln(m, f'29.6,{51+y0} 31.4,{46+y0} 34.4,{41+y0}', GCL[3])
    def blush(s, f, y0):                                                                               # 脸：帽檐底下一道影、腮上亮、下巴暗
        s.ct(f, f'33,{45.6+y0} 40,{42.6+y0} 47,{44.6+y0} 47.4,{46+y0} 40,{44.6+y0} 34.6,{47.4+y0}', GPA[2]); s.ct(f, f'36,{52+y0} 41,{52.8+y0} 47,{51.6+y0} 46,{53.6+y0} 38,{53.6+y0}', GPA[2]); s.ct(f, f'39.6,{47+y0} 43.4,{46.6+y0} 45,{50+y0} 40.4,{51+y0} 37.6,{49.6+y0}', GPA[4])
    def paw_(s, p, C): s.b(f'{p[0]-2.1},{p[1]} {p[0]-.6},{p[1]-2} {p[0]+2},{p[1]-1.4} {p[0]+2.2},{p[1]+1} {p[0]},{p[1]+2.1}', C, 2); x, y = s.at(p[0], p[1]); s.px(int(round(x)), int(round(y)), 'a', {'a': C[1]})
    def sleeve_(s, x, y, ex, ey, C, sh=None):                                                          # 短袖口：盖住肩和上臂一半，口上翻一道
        d = np.hypot(ex-x, ey-y) or 1; t = min(.5, 2.4/d); X, Y = x+(ex-x)*t, y+(ey-y)*t; lm(s, f'{x},{y},2.3 {X},{Y},2.1', C, 2, sh=sh); nx, ny = -(ey-y)/d*2, (ex-x)/d*2; s.line(None, f'{X+nx:.1f},{Y+ny:.1f} {X-nx:.1f},{Y-ny:.1f}', C[-1])
    def arm_(s, x, y, ex, ey, hx, hy, C, sh=None):
        arm(s, f'{x},{y},2 {(x+ex)/2},{(y+ey)/2},1.8 {ex},{ey},1.9 {(ex+hx)/2},{(ey+hy)/2},1.5 {hx},{hy},1.1', C, 3, sh=sh); sleeve_(s, x, y, ex, ey, GCL[1:] if C is g['SKIN'] else GCL[:4], sh)
    class HAT:
        def __init__(q, s): q.a = K.late(s, .9 if s.p['ph'] is None else 1.2), K.warp(s, K.rock(K.sg(s, 2.6, 4.5), 34, 44, 0, K.sk(s, 1.6, 1.4)-(s.p['ph'] is not None)*.5))
        def __enter__(q): [z.__enter__() for z in q.a]
        def __exit__(q, *a): [z.__exit__() for z in q.a[::-1]]
    g['HAT_'] = HAT      # 果壳帽是扣上去的，不长在头上：身子起来它晚一格才起来，落下时压一下
    g.update(foot=foot, grain=grain, blush=blush, paw_=paw_, arm_=arm_)
    class B2(B):
        def hand(s, x, y, R, w=1.7, rest='hang', sh=None):
            k = s.p['arm']; x, y = s.at(x, y); d = 0 if s.p['ph'] is None else np.sin(s.p['ph']/8*2*np.pi)*1.6
            E, H = {0: ((2.4, 5), (8, 4.6)), 1: ((4.5, 6.5), (10.5, 3.6)), 2: ((4.4, 6), (12, 4.2)), 3: ((6, 6), (6.5, -2)), 4: ((4, 6), (8, 3))}[k]; ex, ey, hx, hy = x+E[0]+d*.5, y+E[1], x+H[0]+K.sg(s, 1.1, 1.4), y+H[1]+K.sk(s, 1.2, 1.5)-(s.p['ph'] is not None)*.6
            arm_(s, x-5, y+1.6, ex-2.4, ey+.6, hx, hy, g['SKIN'], GCL[0]); v(s, f'{hx-1.8},{hy} {hx-.4},{hy-1.9} {hx+2},{hy-1.4} {hx+2.4},{hy+.8} {hx},{hy+1.9}', g['SKIN'][1:], 2)
            if k: X, Y = int(round(hx)), int(round(hy)); s.px(X+2, Y-3, {1: '.a/aa', 2: 'aa/a.', 3: 'a/a', 4: 'a/a'}[k], {'a': g['SKIN'][3]})
            return hx, hy
        def legs(s, L, R, foot=2.6, lift=2.6, knee=1.2):
            for hx, hy, fx, w, off in L: X, Y = gait(s, fx, off, lift); a, b = s.at(hx, hy); lm(s, f'{a},{b},{w+.4} {(a+X)/2+knee},{(b+61.5-Y)/2},{w} {X},{61-Y},{w*.7}', R, 3); g['foot'](s, X, 63-Y, R)
        def eyes(s, x, y, gap=4, back=None, c=DOT):
            b = s.p['bk']; x += ((back or x)-x)*b
            if b > .9: return
            x, y = s.at(x, y); x, y = int(round(x)), int(round(y)); e = s.p['e']; w = '#fff2d8'
            for i in (0, gap): s.px(x+i, y-(e == 'O'), {'o': 'dw/dd', '-': '../dd', 'O': 'dw/dd/dd'}[e], {'d': c, 'w': w}); s.px(x+i, y-2-(e == 'O'), 'aa', {'a': GPA[1]})
            s.px(x-2, y+2, 'ab/.a', {'a': K.FLUSH[0], 'b': K.FLUSH[1]}); s.px(x+gap+2, y+2, 'b', {'b': K.FLUSH[1]}); s.px(x+gap-1, y+2, 'a', {'a': GPA[1]}); e != 'O' and s.px(x+gap-2, y+4, 'aa', {'a': GPA[0]})
    g['B'] = B2
    def sub(src, L):
        for a, b, n in L: assert src.count(a) == n, (src.count(a), a); src = src.replace(a, b)
        exec(src, g)
    cap0 = "    if o.get('cap'):\n        q = s.b("; cap1 = "BARK[1])\n    else: s.lb("
    sub(inspect.getsource(K.nut), [(cap0, "    y1 = y0; H_ = HAT_(s)\n    if o.get('cap'):\n        H_.__enter__(); y0 = 0 if s.p['ph'] is None else -1.7*abs(np.sin(s.p['ph']/8*2*np.pi)); q = s.b(", 1), (cap1, "BARK[1]); H_.__exit__(); y0 = y1\n    else: s.lb(", 1), ("R, 9)\n", "R, 9); grain(s, m, y0)\n", 1), ("s.ln(m, f'29,{42+y0}", "f is not None and blush(s, f, y0); s.ln(m, f'29,{42+y0}", 1)])
    nut_ = g['nut']
    def nut(s):                                                                                      # 一颗软果仁：落地压扁一下，跳起来拉长
        with K.warp(s, K.jelly(K.sk(s, .2, 2.)-1 if s.p['ph'] is not None else 0, 36, 58)): nut_(s)
    g['nut'] = nut
    sub(inspect.getsource(K.kid), [("arm(s, f'{x},{y},1.4 {ex},{ey},1.4 {hx},{hy},1.3', C, 3, sh=sh)", "arm_(s, x, y, ex, ey, hx, hy, C, sh)", 1), ("46.4,{43.4+y0} 40,{43.6+y0} 33,{43.8+y0}', R[0])", "46.4,{43.4+y0} 40,{43.6+y0} 33,{43.8+y0}', R[2])", 1), ("v(s, f'{X-1.5},{63.4-up}! {X-1.5},{61.6-up} {X+1},{60.8-up} {X+3.2},{62-up} {X+3.2},{63.4-up}!', C, 2, light=UP)", "foot(s, X, 63-up, C)", 1), ("s.b(f'{p[0]-1.6},{p[1]-.4} {p[0]},{p[1]-1.8} {p[0]+1.8},{p[1]-.4} {p[0]},{p[1]+1.7}', C, 2)", "paw_(s, p, C)", 1), ("SKIN, DARK)", "SKIN, ROSE[0])", 2), ("R, 9)\n", "R, 9); grain(s, m, y0)\n", 1), ("SKIN[3]); s.ln(m, f'29,", "SKIN[3]); f is not None and blush(s, f, y0); s.ln(m, f'29,", 1)]); return g
def gais():
    import tou; g = gai_ns(); k, v_ = SAMPLE[13]; o = []
    for q in POSE: s = g['B'](q, {**v_, 'R': GNU, 'mv': K.MV_GAI}); g['nut'](s); o.append(np.array(s.tidy().im()))
    o += [g['kid'](q) for q in K.KID]; return o, [tou.lit(q, 1, q[..., 3] > 0) for q in o]

ST3 = {'guo': ('sand_crowd_07', guo, guo_h, 6), 'lei': ('sand_crowd_15', lei, lei_h, 14), 'shi': ('sand_crowd_01', shi, shi_h, 0), 'hu': ('sand_crowd_17', hu, None, 16)}
P.ALLN.clear(); P.ALLN.update({k: q[0] for k, q in ST3.items()}, e='sand_goose', gai='sand_gaigai'); P.STREET.clear(); P.STREET.update(ST3, e=0)
P.NM.clear(); P.NM.update(guo='路人07', lei='路人15', shi='路人01', hu='路人17', e='鹅', gai='盖盖'); P.MORE.clear(); P.MORE.update(guo=2, lei=2, shi=2, hu=2); P.OKAY.clear(); P.OKAY.add(('lei', 22))
P.DO.clear(); P.DO.update(guo=([0, 21, 21, 22, 22, 21, 22, 22, 21, 22, 22, 0, 0], '，低头啃一口饼，嚼一嚼'), lei=([0, 21, 21, 22, 22, 22, 22, 22, 22, 22, 0, 0], '，背上滚下来一颗小石子，它瞄一眼'), shi=([0, 21, 21, 21, 22, 22, 22, 22, 22, 22, 21, 0, 0], '，石头缝里探出一只小壁虎，看一眼又缩回去'), hu=([0, 19, 20, 20, 20, 19, 0, 0], '，伸舌头舔一下自己的眼睛'))
def bake3(n):
    if n == 'e': A = geese(); return A, A
    if n == 'gai': return gais()
    w, f, h, i = ST3[n]; V_ = SAMPLE[i][1]; o = []
    for q in POSE+([dict(e='O', hush=0), dict(e='-' if n in ('shi', 'lei') else 'O', hush=1)] if h else [])+[dict(do=1), dict(do=2)]:
        q = dict(q); k = q.pop('hush', None); s = B(q, V_); f(s) if k is None else h(s, k); s.a[64:] = False; o.append(rim(np.array(s.tidy().im())))
    return o, o
P.bake6 = bake3
if __name__ == '__main__':
    if _A[1] == '看': P.look6(_A[3], _A[2], *(int(q) for q in _A[4:]))
    if _A[1] == '查': [P.check6(n) for n in _A[2:] or P.NM]
    if _A[1] == '出': W_ = _A[2:] or list(P.NM); assert not sum(P.check6(n) for n in W_); [P.out6(n) for n in W_]
