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
BER7 = kr(33, .070, [.32, .40, .47, .545, .615, .675], 18); INN = kr(56, .050, [.40, .49, .58, .66, .72], 14)      # 果子；壳的里子，比外头浅
def berry(s, X, Y, e, f=1., mouth=0):
    """一整颗果子，(X, Y) 是画布坐标。它是全身最亮的一块：左上一片反光，只有底边一圈沉下去。眼睛是两颗黑亮的豆，嘴是一小道，嘴角往上挑"""
    q = lambda t: ' '.join(','.join(['%.2f' % (X+float(z.rstrip('!').split(',')[0])*f), '%.2f' % (Y+float(z.rstrip('!').split(',')[1]))])+'!'*z.endswith('!') for z in t.split())
    h = v(s, q('-8,.4 -6.8,-4.6 -2.4,-7.6 2.6,-7.4 6.8,-4.4 8,.6 6.4,5.2 2,7.6 -3,7.4 -6.8,4.8'), BER7[1:], 8, light=UP, sh=PAPER[0])
    s.cut(h, q('-7.6,3.4 -4,5.6 0,6.4 4,5.8 7.6,2.8 6,7 0,8.6 -6,7'), BER7[1]); s.cut(h, q('-6,-2 -4.4,-5.4 -1,-6.6 1.4,-6 -1.4,-4.6 -3.4,-2.6 -4.6,-.4'), BER7[5])
    a, b = parse(q('-3.4,-4.8'))[0][0]; s.px(int(round(a)), int(round(b)), '.a/a.', {'a': '#cf9a80'})
    s.cut(h, q('-5.4,1.4 -3.4,1 -2.4,2.4 -3.4,3.8 -5.4,3.4'), kr(26, .088, [.53])[0]); y = int(round(Y-2))
    for dx in (-1.4, 4.4):                                                                          # 豆眼
        x = int(round(X+dx*f-.5)); s.px(x, y, {'o': 'gd/dd/dd', 'O': 'gdd/ddd/ddd', '-': '../../dd'}[e], {'g': '#d6b48c', 'd': PUP})
        if e == '-': s.px(x-1, y+1, 'd..d', {'d': BER7[1]})
    a, b = parse(q('1.8,3'))[0][0]; a, b = int(round(a)), int(round(b)); K_ = {'a': '#5a241e', 'b': '#8a3c30', 'l': BER7[4]}
    s.px(a-1, b, {0: 'a..a/.aa./.ll.', 1: '.aaa/.lll', 2: '.aa./.ab./.ll.', 3: '.aa./aaaa/.bb.'}[mouth], K_)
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
    guo_back(s, hop); guo_stem(s, hop); x, y = s.at(39.4-b*3.4, 45.4+hop)
    berry(s, x, y, '-' if d == 2 else s.p['e'], face_f(b), mouth={1: 3, 2: 1}.get(d, 0)); guo_front(s, hop, b)
    if d: x, y = s.at(48.4, 50.6-(d == 1)*.6); bun(s, x, y, 1); sleeve7(s, 41, 54, BERRY, to=(x-1.6, y+2.4), sh=BERRY[0], k=0); return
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
HEAD1 = '27.6,25 26.6,19 28.6,13.6 33,11.4 38.6,12.6 41.6,16 41.6,23 39.6,27.6 34,29 29.6,28'
def shi(s):
    """01：立着的岩板。斜纹、裂口、头顶一撮干草；小动作是裂口里探出一只小壁虎"""
    d = s.p.get('do') or 0; I = lambda t: t; X, h = gait(s, 31, .5, 3); block(s, 31, 55, X, h, GREY[:4], 2.8); X, h = gait(s, 40.6, 0, 3); block(s, 40, 55, X, h, GREY, 3.2)
    m = s.b('25,56.6 22.6,50 24.6,42 24,36 28,30.4 34,28.6 41,29.4 46.4,33.6 47.4,40 46,46 48,52 45,57.6 36,59', GREY, 11)
    for a, c in (('20,36 30,33.6 40,36 50,33.4 50,37 40,40.2 30,37.4 20,40', SAND[3]), ('20,45 30,42 38,45 50,42.6 50,45.4 38,48.4 30,45 20,48.6', SAND[2]), ('20,53 32,50.4 40,53 50,51 50,53 40,55.6 32,53 20,56', SAND[3])): s.ct(m, a, c)
    for a, c in (('22,40 30,37.8 40,40.6 48,37.8', 0), ('22,36 30,33.8 40,36.2 47,34', 4), ('22,48.8 30,45.4 38,48.8 48,45.8', 0), ('24,44.6 30,42.4 38,45.4 47,43', 4), ('24,56 32,53.4 40,56', 0)): s.ln(m, a, GREY[c])
    s.ct(m, '27,33! 28.8,36 27.4,40.4 29,45 27.4,44.6 26,40.4 27.4,36.4', GREY[0]); d and s.ct(m, '25,37! 29,39 28.6,43 25,44!', GAP); moss(s, '24.6,50 27,48.6 29,51 27.6,54 24.6,53.6')
    if d:                                                                                                   # 小壁虎：先探头，再伸出来看一眼
        g = kr(70, .050, [.34, .44, .54, .62], 0); w = 1 if d == 1 else 0; s.lb(f'28.4,43,1.3 {24.6+w*1.6},40.6,1.3', g, 2, GAP); s.b(f'{25.6+w*2},38.4 {22+w*2},38 {19.6+w*2},40 {21.6+w*2},41.8 {25.4+w*2},41.8', g, 2); x, y = s.at(22.6+w*2, 39.4); s.px(int(x), int(y), 'd', {'d': PUP})
        d == 2 and s.ln(None, '25.4,42 23.6,44.4', g[1])
    # 肩膀上架着一块，头是另外一块，两块之间有影子
    if s.p['ph'] is not None:                                                                               # 走路：身子也是两块摞着的，上半块踩下去的时候往旁边错一格，再慢慢坐回来
        c = int(round(44+1.6*(1+np.cos((s.p['ph']-1.3)/4*2*np.pi))/2)); o = int(round(K.wav(s, 1.4)*1.5))
        for y in range(c+4 if o else 0): u = o if y < c-2 else int(round(o*(c+4-y)/6)); s.rgb[y] = np.roll(s.rgb[y], u, 0); s.a[y] = np.roll(s.a[y], u)
        x0 = np.where(s.a[c])[0]; s.line(s.a, f'{x0[0]},{c-1} {x0[0]+6},{c-.6} {x0[0]+11},{c+1} {x0[-1]-8},{c} {x0[-1]},{c-1.4}', GREY[1])
    with K.late(s, .5, K.wav(s, 2.2)*1.6):
        chip(s, '25,30.6 30,27.6 38,27.4 45.4,29.4 48,33 46,36.4 40,34.6 33,36 27,34.6', SAND, 4, sh=GREY[1], lines=('31,35 32.4,31.6',), hi=('29,29 36,28.2 43,29.6',))
    with K.late(s, 1.1, K.wav(s, 3)*2.):
        b = s.p['bk']; chip(s, HEAD1, GREY, 7, lines=('30.6,13 30,16 32,19 31,23',), hi=('30.6,14 35,12.2 38,13',)); beakface(s, I, 37.4-b*6.4, 19.6, GREY, s.p['e'], b)
        s.ct(s.a, '27.6,17 30,15.6 31,18 29.4,20.4 27.4,20', LICH[2]); s.ct(s.a, '28,17.4 29.4,16.6 29.8,18', LICH[3]); [s.ln(None, f'{33+i*1.2},12 {33+i*2.2},{6.4+abs(i)*1.2}', LEAF[4-abs(i)]) for i in (-1, 0, 1, 2)]
    with K.late(s, .5, K.wav(s, 2.2)*1.6): stonearm(s, 45, 33.6, SAND, GAP)
def rubble(s, L):
    for pts, R, ln, hi in L: chip(s, pts, R, 5, lines=ln, hi=hi)
def shi_h(s, k):
    I = lambda t: t
    if k == 0:
        rubble(s, [('23,63.4! 22,57 27,53 38,52.6 47,54 50.6,59 49,63.4!', GREY, ('26,58 36,56 46,59',), ('27,54.4 38,53.6',)), ('24.6,54 23.4,46 28,41 38,40.4 46,43 48.6,49 45.6,54.6 34,56', SAND, ('25,49.6 34,47 47,49', '40,42 41.6,47 39,54'), ('28,42.4 38,41.4',)), ('26,41 29,37 39,36.4 46,39 46,42 36,43.4', GREY, (), ('30,38 39,37.6',))]); y = 8; a = 4
    else:
        rubble(s, [('16,63.4! 15.4,59 20,55 30,54 36,57.6 36,63.4!', SAND, ('18,60 26,57.4 35,60',), ('20,56.4 29,55.2',)), ('34,63.4! 35,57 42,53.6 52,54.6 58,59 57,63.4!', GREY, ('38,59 46,57 56,60.4',), ('41,55 50,55.6',)), ('24.6,57 25,51 31,48 42,48.6 47.4,52 46,57.4 34,58.6', GREY[:5]+GREY[4:5], ('27,54 36,52 46,55',), ('30,49.4 41,49.6',)), ('54,63.4! 56,60 60,59.6 62.6,63.4!', SAND, (), ())]); moss(s, '17.6,57 21,55 24,56.6 21,59.4'); y = 21; a = 10
    W = lambda t: K._turn(t, a, 36, 20, 3 if k else 0, y); chip(s, W(HEAD1), GREY, 7, lines=(W('30.6,13 30,16 32,19 31,23'),), hi=(W('30.6,14 35,12.2 38,13'),)); beakface(s, W, 37.4, 19.6, GREY, s.p['e']); s.ct(s.a, W('27.6,17 30,15.6 31,18 29.4,20.4 27.4,20'), LICH[2])
    [s.ln(None, W(f'{33+i*1.2},12 {33+i*2.2},{6.4+abs(i)*1.2}'), LEAF[4-abs(i)]) for i in (-1, 0, 1, 2)]
def lei(s):
    """15：驼背的大圆石。背上一层青苔长着小草，头从胸口伸出来；小动作是一颗小石子从背上滚下来，它瞄一眼"""
    d = s.p.get('do') or 0; I = lambda t: t; X, h = gait(s, 30, .5, 3); block(s, 31, 55, X, h, BUFFS[:4], 3.2); X, h = gait(s, 41, 0, 3); block(s, 40, 55, X, h, BUFFS, 3.8)
    m = s.b('19.6,46 20,37 24.4,29 32,24.6 40,25.4 46,30 49.4,38 48.4,47 45,54 36,57.6 26,56 21,51.6', BUFFS, 15)
    for z, c in (('23,33 28,36.6 27,43 31,48', 1), ('28,36.6 34,35', 1), ('24.4,47 30,51 38,52.6', 0), ('22.4,36 26,29.6 32,26', 5), ('32,48.6 36,46 41,47.4', 1), ('24.4,34 28.8,37.6', 4)): s.ln(m, z, BUFFS[c])
    s.ct(m, '21,40 24,39 25.4,43 23,46 20,45', BUFFS[1]); s.ct(m, '33,28 37,27.4 38.4,30 35,31.6', BUFFS[4]); s.ct(m, '24,52 34,55 45,51 44,56 34,59 25,57', BUFFS[1])
    moss(s, '21.6,34.6 24,28.4 30,24.4 37,23.6 42,25.8 39.6,28 36,26.8 33.6,30 30,28.4 27.6,32.6 25,31.6 23.6,36', ()); [s.ln(None, z, LEAF[c]) for z, c in (('29,25 27.4,20.6', 3), ('30,24.6 30.4,18.6', 4), ('31,24.6 33.4,20.6', 2))]
    b = s.p['bk']; u = d*.4; toadface(s, 42-b*5, 36.6+u, BUFFS, 'o' if d else s.p['e'], b)
    if d: x, y = (17.6, 35) if d == 1 else (14.6, 61.6); x, y = s.at(x, y); y = y if d == 1 else 62; s.px(int(x), int(y)-1, '.ab./abbc/.bc.' if d == 1 else '.ab/abb/bbc', {'a': BUFFS[5], 'b': BUFFS[3], 'c': BUFFS[1]})
    if s.p['arm'] in (0, 4) or s.p['ph'] is not None: x, y = s.at(50, 53); x += 0 if s.p['ph'] is None else 1.5*np.sin((s.p['ph']-2)/8*2*np.pi); crate(s, x, y); a, c = s.at(45, 43); stonearm(s, 45, 43, BUFFS, GAP, to=(x-3+(s.p['arm'] == 4)*5, y-3.4-(s.p['arm'] == 4)*4))
    else: x, y = s.at(50, 57.6); crate(s, x, 56.4); stonearm(s, 45, 43, BUFFS, GAP)
def crate(s, x, y):
    """柳条篮子：一层压一层的编纹，提手，里头几根菜"""
    s.fill(s.blob(f'{x-5},{y} {x-2},{y-3.4} {x+2},{y-3} {x+5},{y}'), LEAF[2]); s.line(None, f'{x-3},{y-1} {x-3.6},{y-4}', LEAF[4]); s.line(None, f'{x+1},{y-1} {x+2.4},{y-4.4}', LEAF[3]); s.line(None, f'{x-4.6},{y} {x-3},{y-6} {x+2},{y-6.4} {x+4.8},{y}', HEMP[2])
    m = v(s, f'{x-5.6},{y}! {x+5.6},{y}! {x+4.6},{y+4} {x+3.4},{y+6.6} {x-3.4},{y+6.6} {x-4.8},{y+4}', HEMP, 4, light=UP, sh=GAP); s.line(m, f'{x-5},{y+.6} {x+5},{y+.6}', HEMP[4]); s.line(m, f'{x-5},{y+2.4} {x},{y+3} {x+5},{y+2.2}', HEMP[1]); s.line(m, f'{x-4},{y+4.6} {x},{y+5.2} {x+4},{y+4.4}', HEMP[1]); [s.line(m, f'{x+i},{y+1.4} {x+i*.9},{y+6}', HEMP[1]) for i in (-2.4, 1.6)]
def lei_h(s, k):
    I = lambda t: t
    if k == 0:
        rubble(s, [('24,63.4! 25,59 32,57.6 34,63.4!', BUFFS[:4]+BUFFS[3:5], (), ()), ('38,63.4! 39,59 46,58 49,63.4!', BUFFS, (), ())]); T = lambda t: K._turn(t, 0, 0, 0, 0, 5); q = 5
    else: T = lambda t: K._turn(t, 0, 0, 0, -2, 9); q = 9
    if k: rubble(s, [('44,63.4! 45,58.6 51,57.4 56,60 56.6,63.4!', BUFFS, ('48,61 54,61',), ('47,59.4 51,58.6',))])
    m = s.b(T('19.6,46 20,37 24.4,29 32,24.6 40,25.4 46,30 49.4,38 48.4,47 47,54.4! 22,54.4!') if k else T('19.6,46 20,37 24.4,29 32,24.6 40,25.4 46,30 49.4,38 48.4,47 45,54 36,56.6 26,55 21,51.6'), BUFFS, 15)
    for z, c in (('23,33 28,36.6 27,43 31,48', 1), ('28,36.6 34,35', 1), ('24.4,47 30,51 38,52.6', 0), ('22.4,36 26,29.6 32,26', 5)): s.ln(m, T(z), BUFFS[c])
    s.ct(m, T('21,40 24,39 25.4,43 23,46 20,45'), BUFFS[1]); s.ct(m, T('20,50 30,52 48,50 48,57 20,57'), BUFFS[1]); moss(s, T('21.6,34.6 24,28.4 30,24.4 37,23.6 42,25.8 39.6,28 36,26.8 33.6,30 30,28.4 27.6,32.6 25,31.6 23.6,36')); [s.ln(None, T(z), LEAF[c]) for z, c in (('29,25 27.4,20.6', 3), ('30,24.6 30.4,18.6', 4), ('31,24.6 33.4,20.6', 2))]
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
    s.lb(f'30,56,2.6 23,59.4,1.9 17.6,{59.6+w*.6},1.3 14.6,{56.6+w},.9', GEC[:5], 3)                                              # 尾巴从壳底下拖出来
    X, h = gait(s, 36, 0, 2.4); gleg(s, 35, 54, X, h, GEC[:4], 1); X, h = gait(s, 53, .5, 2.4); gleg(s, 48, 53, X, h, GEC[:4])
    m = s.b('28,55 34,50 44,48.4 51,47 55,49.6 53,54.4 46,57.8 34,58.8', GEC, 6); s.ct(m, '30,57 38,56.4 47,55.6 53,51.6 54,55 46,59 34,60', GEC[4]); s.ln(m, '33,56 42,55.6 50,53', GEC[1])
    # 螺塔：每一圈都不一样高，越往下越鼓，圈和圈之间压着影子；口沿翻出来一道厚边
    T = [(17, 10.4, 2, 2.6), (19.2, 15, 3.4, 3.4), (21.6, 21, 5.4, 4.6), (25, 28.4, 7.8, 5.6), (29, 37.4, 10.2, 6.8), (33.4, 47.4, 12.4, 7.8)]; c, z = np.cos(.42), np.sin(.42)
    for i, (x, y, w_, h_) in enumerate(T):
        p = lambda u, r: f'{x+w_*u*c+h_*r*z:.2f},{y-w_*u*z+h_*r*c:.2f}'; m = s.b(' '.join(p(u, r) for u, r in ((-1, .1), (-.86, -.7), (-.1, -1), (.8, -.8), (1.04, .1), (.8, .8), (0, 1), (-.8, .85))), SHEL, 6, sh=SHEL[0])
        if w_ > 5: s.ln(m, ' '.join(p(u, r) for u, r in ((-.9, .42), (-.2, .5), (.6, .4), (.96, .1))), SHEL[1]); s.ln(m, ' '.join(p(u, r) for u, r in ((-.7, -.36), (0, -.5), (.7, -.4))), SHEL[4]); [s.ct(m, f'{p(u, -.9)} {p(u+.2, -.3)} {p(u+.12, .5)} {p(u-.06, .5)} {p(u, -.3)}', SHEL[2]) for u in ((-.3+i*.07,) if i < 5 else (-.5, .22))]
    s.ct(s.a, '18,18.4! 21,17 21.6,20 19,21', SHEL[1]); m = s.b('42.4,42 45.6,43.6 47.6,48 46.6,53 43.6,55.6 44.4,49', kr(40, .050, [.40, .48, .56, .62], 10), 3, sh=SHEL[0]); s.ln(m, '43.6,43.4 45.8,48.6 44.6,54', SHEL[1])
    X, h = gait(s, 31, .5, 2.4); gleg(s, 30, 55.4, X, h, GEC, 1, SHEL[0]); s.lb(f'47,50.4,3.4 52,{48.6+d*.2},3.2 {55-b*3},46.6,3', GEC, 3, SHEL[0]); s.ln(None, '48,52.6 52.4,51', GEC[1])
    if s.p['arm'] and ph is None: s.hand(50, 51, GEC[1:], 1.6, 'hold', GEC[0])
    else: X, h = gait(s, 48, 0, 2.4); gleg(s, 48.6, 52.6, X, h, GEC, 0, GEC[0])
    x, y = s.at(57-b*3.4, 44.4); geck(s, x, y, '-' if d == 2 else s.p['e'], face_f(b), d)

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
def gai_ns():
    import inspect; g = dict(K.__dict__); g.update(ROSE=K.NUT, SKIN=K.PAW, BALD=K.CREAM, BARK=K.SHELL, rim=lambda a: a)
    def foot(s, X, y, C): v(s, f'{X-1.6},{y+.4}! {X-1.8},{y-1.2} {X},{y-2.6} {X+2.6},{y-1.6} {X+4},{y+.4}!', C, 2, light=UP); s.line(s.a, f'{X-1},{y} {X+3},{y}', C[0]); s.px(int(round(X+2)), int(y)-1, 'a', {'a': C[1]})
    def grain(s, m, y0):                                                                               # 果仁身子：竖纹、底下一圈暗、背上一道亮
        for z, c in ((f'31.4,{41+y0} 30,{49+y0} 33,{57+y0}', K.NUT[1]), (f'26.6,{45+y0} 26.4,{50+y0} 29,{54.6+y0}', K.NUT[4]), (f'35,{54.6+y0} 36.6,{58+y0}', K.NUT[1])): s.ln(m, z, c)
        s.ct(m, f'28,{55+y0} 34,{56.4+y0} 42,{55.4+y0} 42,{59+y0} 30,{60+y0}', K.NUT[1])
    def blush(s, f, y0):                                                                               # 脸：帽檐底下一道影、腮上亮、下巴暗
        s.ct(f, f'33,{45.6+y0} 40,{42.6+y0} 47,{44.6+y0} 47.4,{46+y0} 40,{44.6+y0} 34.6,{47.4+y0}', K.PAW[2]); s.ct(f, f'36,{52+y0} 41,{52.8+y0} 47,{51.6+y0} 46,{55+y0} 38,{55+y0}', K.PAW[2]); s.ct(f, f'39.6,{47+y0} 43.4,{46.6+y0} 44,{50+y0} 40.4,{50.4+y0}', K.PAW[4])
    def paw_(s, p, C): s.b(f'{p[0]-1.8},{p[1]-.2} {p[0]-.4},{p[1]-1.8} {p[0]+1.8},{p[1]-1} {p[0]+1.8},{p[1]+1} {p[0]},{p[1]+1.8}', C, 2); x, y = s.at(p[0], p[1]); s.px(int(round(x)), int(round(y)), 'a', {'a': C[1]})
    g.update(foot=foot, grain=grain, blush=blush, paw_=paw_)
    class B2(B):
        def legs(s, L, R, foot=2.6, lift=2.6, knee=1.2):
            for hx, hy, fx, w, off in L: X, Y = gait(s, fx, off, lift); a, b = s.at(hx, hy); lm(s, f'{a},{b},{w+.4} {(a+X)/2+knee},{(b+61.5-Y)/2},{w} {X},{61-Y},{w*.7}', R, 3); g['foot'](s, X, 63-Y, R)
        def eyes(s, x, y, gap=4, back=None, c=DOT):
            b = s.p['bk']; x += ((back or x)-x)*b
            if b > .9: return
            x, y = s.at(x, y); x, y = int(round(x)), int(round(y)); e = s.p['e']; w = '#fff2d8'
            for i in (0, gap): s.px(x+i, y-(e == 'O'), {'o': 'dw/dd', '-': '../dd', 'O': 'dw/dd/dd'}[e], {'d': c, 'w': w}); s.px(x+i, y-2-(e == 'O'), 'aa', {'a': K.PAW[1]})
            s.px(x-2, y+2, 'ab/.a', {'a': K.FLUSH[0], 'b': K.FLUSH[1]}); s.px(x+gap+2, y+2, 'b', {'b': K.FLUSH[1]}); s.px(x+gap-1, y+2, 'a', {'a': K.PAW[1]}); e != 'O' and s.px(x+gap-2, y+4, 'aa', {'a': K.PAW[0]})
    g['B'] = B2
    def sub(src, L):
        for a, b, n in L: assert src.count(a) == n, (src.count(a), a); src = src.replace(a, b)
        exec(src, g)
    sub(inspect.getsource(K.nut), [("R, 9)\n", "R, 9); grain(s, m, y0)\n", 1), ("s.ln(m, f'29,{42+y0}", "f is not None and blush(s, f, y0); s.ln(m, f'29,{42+y0}", 1)])
    sub(inspect.getsource(K.kid), [("v(s, f'{X-1.5},{63.4-up}! {X-1.5},{61.6-up} {X+1},{60.8-up} {X+3.2},{62-up} {X+3.2},{63.4-up}!', C, 2, light=UP)", "foot(s, X, 63-up, C)", 1), ("s.b(f'{p[0]-1.6},{p[1]-.4} {p[0]},{p[1]-1.8} {p[0]+1.8},{p[1]-.4} {p[0]},{p[1]+1.7}', C, 2)", "paw_(s, p, C)", 1), ("SKIN, DARK)", "SKIN, ROSE[0])", 2), ("R, 9)\n", "R, 9); grain(s, m, y0)\n", 1), ("SKIN[3]); s.ln(m, f'29,", "SKIN[3]); f is not None and blush(s, f, y0); s.ln(m, f'29,", 1)]); return g
def gais():
    import tou; g = gai_ns(); k, v_ = SAMPLE[13]; o = []
    for q in POSE: s = g['B'](q, {**v_, 'R': K.NUT, 'mv': K.MV_GAI}); g['nut'](s); o.append(np.array(s.tidy().im()))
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
