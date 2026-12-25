"""三处偷要的三个人（12-25）：尺叔（卖布的）、顶姐（顶罐子的）、脆哥（卖菜的）。一帧 80×68，脚底 (36,63)，朝右，100 毫秒一格。
  python3 -B tou.py 看 图.png 名字      一个人的每一格排开
  python3 -B tou.py 出                  查一遍，写到 art/characters/_新设计/正式/三处偷/
玩法怎么用这些动作：cloud_steam/scripts/pickings.gd、data/pickings.json。
尺叔举着的布是单独一层：不跟着人压暗，颜色收在灰白里，不然 pickings_cloth.gdshader 认不出布，影子映不上去。"""
from formal import *
import formal
def put(a, b):
    m = b[..., 3] > 0; o = a.copy(); o[m] = b[m]; return o
def lit(a, side=1, whole=None):
    """逆光。比第一批的 lit 轻：暗处停在深暖褐，不发黑红；亮边只在朝太阳的右上沿，断开，一段亮一段暗"""
    from place import to_lab, to_rgb
    m = a[..., 3] > 0; w_ = m if whole is None else whole; z = to_lab(a[..., :3]/255.); L = z[..., 0]; z[..., 0] = np.where(L < .85, .275+(L-.275)*.80, L*.90); w = np.clip((L-.25)/.3, 0, 1); z[..., 1] = z[..., 1]*.96+.010*w; z[..., 2] = z[..., 2]*.96+.012*w
    c = np.clip(to_rgb(z), 0, 1); bg = np.pad(~w_, 1, constant_values=True); up = m & bg[:-2, 1:-1]; rt = m & (bg[1:-1, 2:] if side > 0 else bg[1:-1, :-2]); yy, xx = np.mgrid[0:68, 0:80]; half = xx*side > 36*side
    k = (up & half | rt & (yy < 58)) & ((xx*3+yy*5) % 23 < 16); c[k] = np.array([226, 160, 104])/255; h = k & up & ((xx*3+yy*5) % 23 < 7); c[h] = np.array([250, 208, 148])/255
    o = a.copy(); o[..., :3] = np.round(c*255); o[~m] = 0; return o
def arr(s): return np.array(s.im())
# ═════ 尺叔：一条尺蠖，量布靠自己的身子一弓一伸。整个人是一根圆滚滚的管子，坐下来尾巴垂到地上，没有膝盖
WORM = ramp(72, .060, [.35, .44, .53, .63, .72, .80], 56); BELLY = ramp(66, .052, [.44, .54, .64, .74, .82], 40)
SHAWL = ramp(14, .062, [.29, .36, .44, .52, .61], 34); TRIM = ramp(74, .085, [.46, .56, .66, .74])
LINEN = ['#8e7668', '#a8907e', '#c2ab98', '#d6c2ae', '#e8d7c3', '#f7e8cf', '#fff4d8']                      # 布：暗到亮，都过得了着色器那条线
STACK = [ramp(34, .075, [.36, .46, .55]), ramp(80, .060, [.50, .62, .72]), ramp(150, .035, [.38, .47, .56]), ramp(60, .030, [.56, .68, .78])]
def spine(pts, n=60):
    c = curve(pts, False, n); d = np.gradient(c[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-6; return c, np.stack([-d[:, 1], d[:, 0]], 1)
def tube(s, pts, R, creases, r=7, bow=1.6, sh=None):
    """一整条管子，中间一道道褶：褶是横着绕过去的弧，褶后头那一节鼓起来的地方亮一点"""
    m = lm(s, pts, R, r, sh=sh); c, nn = spine(pts); N = len(c)-1
    for t in creases:
        i = int(t*N); p, q = c[i, :2], nn[i]; w = c[i, 2]; d = np.array([q[1], -q[0]])
        L = [p+q*w*k+d*bow*(1-k*k) for k in (-1, -.5, 0, .5, 1)]; s.line(m, ' '.join(f'{a:.2f},{b:.2f}' for a, b in L), R[1])
        if w < 4.6: continue
        L = [p+q*w*k+d*(bow*(1-k*k)-1.2) for k in (-.75, -.45, -.1)]; s.line(m, ' '.join(f'{a:.2f},{b:.2f}' for a, b in L), R[-2])
    return m
def worm(p, back):
    """尺叔的身子。back：先画的那层（身子、头），返回画布；胳膊和布另外叠"""
    s = S(80, 68); hx, hy = p['head']; b = p['breath']; sw = p['sway']; nx, ny = 34+(hx-40)*.45, 38+b+(hy-27)*.35
    # 披肩后摆，垂在凳子后头，比身子慢半拍
    v(s, f'{nx-4},{ny-6} {27-sw*.3},{39+b} {22-sw*.8},{47+b*.5} {19.5-sw},{56} {21.5-sw},58.6! {24.6-sw*.8},57! {27-sw*.6},58.8! {31},56 34,46', SHAWL, 6)
    for a in ((f'{nx-6},{ny} {25-sw*.5},46 {23.6-sw*.9},56', 0), (f'{nx-2},{ny+2} {29-sw*.3},48 {27.4-sw*.6},57', 0), (f'{nx-5},{ny+1} {26.4-sw*.5},47 {25-sw*.8},55', 3)): s.line(s.a, a[0], SHAWL[a[1]])
    # 身子一整条：脖子 → 肚子坐在凳上 → 从凳沿淌下去 → 尾巴在地上往前卷起一个尖
    q = p['tail']; tube(s, f'{nx},{ny},6.6 {32.4},{44.6+b*.6},8.6 35.6,47,8.2 42.4,51,6.6 45.6,57.4,5.8 51,59.4,4.2 56.4,{58.6-q*.3},3 {59.6-q*.2},{54.6-q},1.7', WORM, (.12, .26, .40, .53, .64, .74, .83, .91), 8)
    s.erase(np.arange(68)[:, None]+np.zeros((68, 80), int) > 63)
    # 肚皮浅一档，一节一小块；底下一排圆短的小脚，两只踩地，两只悬着
    for x, y, w in ((40.4, 45.4, 2.2), (45, 49.6, 2.2), (48.6, 54.4, 1.8)): s.fill(s.blob(f'{x-w},{y+b*.4} {x},{y-w+b*.4} {x+w},{y-.4+b*.4} {x+w*.4},{y+w+b*.4}') & s.a, BELLY[2])
    for x, y in ((38.4, 54.6), (41.6, 58.4)): v(s, f'{x-2},{y-1.6} {x+1.4},{y-2} {x+1.8},{y+1.4} {x},{y+2.8} {x-2},{y+1.6}', WORM[1:4], 2, sh=WORM[0])
    # 披肩前片：从脖子绕到胸前，两道往下坠的褶
    m = v(s, f'{nx-7},{ny-4} {nx+1},{ny-6} {nx+7.4},{ny-2} {nx+7},{ny+2.4} {nx+2},{ny+6.4} {nx-3},{ny+9} {nx-8},{ny+7} {nx-9.4},{ny+2}', SHAWL, 5, sh=WORM[0])
    s.line(m, f'{nx-6},{ny-1} {nx},{ny+3} {nx+6},{ny}', SHAWL[1]); s.line(m, f'{nx-8},{ny+3} {nx-3},{ny+6} {nx+3},{ny+4}', SHAWL[1]); s.line(m, f'{nx-5},{ny-2.4} {nx},{ny+1.4} {nx+5},{ny-1}', SHAWL[4])
    s.line(m, f'{nx-8.4},{ny+6} {nx-3},{ny+8} {nx+2},{ny+5.6} {nx+6.4},{ny+2}', TRIM[1]); return s
def wormhead(s, p):
    hx, hy = p['head']; e = p['eyes']; g = p['gaze']; f = p['feel']; t = p['chew']
    # 两根触角，后头的先画
    lm(s, f'{hx+1},{hy-7},1.2 {hx+2-f*.4},{hy-11},1 {hx+5-f},{hy-13.4},1 {hx+7-f*1.2},{hy-12},1.3', WORM[1:4], 2)
    lm(s, f'{hx-4},{hy-6.4},1.3 {hx-5-f*.4},{hy-11},1.1 {hx-3-f},{hy-14.6},1.1 {hx-.4-f*1.3},{hy-14},1.5', WORM[1:5], 2)
    H = v(s, f'{hx-9.4},{hy+1} {hx-8},{hy-5.4} {hx-1.6},{hy-8.6} {hx+5.6},{hy-6.6} {hx+9.4},{hy-1} {hx+9},{hy+4.4} {hx+4.6},{hy+7.8} {hx-3.4},{hy+7.6} {hx-8},{hy+5}', WORM, 9, sh=WORM[0], bias=.03)
    # 脸：腮帮子一块暖的，嘴边一块浅的，眼窝压一档，额头和鼻梁各一小块亮
    s.cut(H, f'{hx-4.4},{hy+1.6} {hx-1.4},{hy+.6} {hx+1},{hy+2.6} {hx-.4},{hy+5} {hx-3.8},{hy+4.6}', '#c98a66'); s.cut(H, f'{hx-3.4},{hy+2} {hx-1.4},{hy+1.6} {hx-.8},{hy+3} {hx-2.8},{hy+3.6}', '#d89c72')
    s.cut(H, f'{hx+2},{hy+2.4} {hx+5.4},{hy+1.4} {hx+9.6},{hy+2.2} {hx+8.4},{hy+5.4} {hx+4.4},{hy+6.4} {hx+1.6},{hy+4.8}', BELLY[3]); s.cut(H, f'{hx+2.4},{hy+5} {hx+5.4},{hy+5.2} {hx+8},{hy+4.4} {hx+6},{hy+7.6} {hx+2},{hy+7}', BELLY[1])
    s.cut(H, f'{hx-2},{hy-2.4} {hx+1},{hy-4} {hx+3.4},{hy-2.4} {hx+7},{hy-3.6} {hx+9.4},{hy-1.4} {hx+8},{hy+1.2} {hx+4},{hy+.4} {hx},{hy+1.2}', WORM[2])
    s.line(H, f'{hx-7.4},{hy-2} {hx-6},{hy+3} {hx-3},{hy+6.6}', WORM[1])
    X, Y = int(round(hx)), int(round(hy)); W, D, G = '#fff0d6', '#2a1714', '#8a5a34'
    for i, x in enumerate((X-1, X+5)):
        if e == 'o': s.px(x, Y-3, 'www/'+('dgw/ddw' if g < 0 else 'wgd/wdd'), {'w': W, 'd': D, 'g': G})
        if e == '-': s.px(x, Y-2, 'aaa/ddd', {'a': WORM[4], 'd': D})
        if e == '^': s.px(x, Y-2, '.d./d.d', {'d': D})
        if e == 's': s.px(x, Y-2, 'ddd/wdw', {'w': W, 'd': D})
        if e == 'O': s.px(x-(i == 0), Y-4, '.ww./wwww/'+('ddww/dgww' if g < 0 else 'wwdd/wwgd')+'/.ww.', {'w': W, 'd': D, 'g': G})
    # 两撮花白的眉毛
    by = Y-5-p['brow']; s.px(X-2, by, 'mmm/n.m', {'m': '#ead9bd', 'n': '#c2ab8c'}); s.px(X+5, by, 'mmm/m..', {'m': '#ead9bd'})
    if t == 0: s.line(H, f'{hx+3},{hy+4} {hx+5.4},{hy+4.8} {hx+7.6},{hy+4}', '#7a4434')
    else: s.fill(s.blob(f'{hx+3.4},{hy+3.4} {hx+7.4},{hy+3.2} {hx+6.6},{hy+5.8+t*.4} {hx+4.2},{hy+5.8+t*.4}') & H, '#5e2c26'); s.px(X+4, Y+5, 'rr', {'r': '#a85a48'})
    return H
def wormarm(s, a, b, c, w=2.9, sh=None):
    """软胳膊：肩粗、手腕细，弯的地方不收窄。袖口是披肩卷上去的一圈"""
    arm(s, f'{a[0]},{a[1]},{w+.5} {b[0]},{b[1]},{w+.1} {c[0]},{c[1]},{w-.6}', WORM, 4, sh=sh)
def fist(s, x, y, flip=1, k='grip'):
    """手：圆圆一团，三个短指头。grip 捏着布的上沿，hold 托着"""
    q = lambda pts: ' '.join(f'{x+flip*a[0][0]},{y+a[0][1]}' + '!'*a[1] for a in parse(pts))
    if k == 'grip':
        v(s, q('-3,0 -2.4,-3 1,-3.6 3.6,-1.6 3.4,2.4 1.6,3.6 -1.6,3'), WORM, 3, bias=.05); s.line(s.a, q('.4,-1 .4,3'), WORM[1]); s.line(s.a, q('2.4,-.6 2.2,2.6'), WORM[1])
    else:
        v(s, q('-3,-1 0,-2.4 4,-1.6 5.2,.4 3,2.2 -1.6,2.4'), WORM, 3, bias=.05); s.line(s.a, q('1,.6 4.6,.6'), WORM[1])
class Sheet_:
    """举着的布。样子只画一遍（宽 34、高 28 的一块，两手捏在 2 和 32），每一格换的是怎么兜风、布角慢多少"""
    def __init__(c, L, R, sag=5, lag=0, hem=0, curl=0, puff=0, tall=1.): c.__dict__.update(L=L, R=R, sag=sag, lag=lag, hem=hem, curl=curl, puff=puff, tall=tall)
    def at(c, x, y):
        u = (x-2)/30; t = y/28; k = np.clip(u, 0, 1); X = c.L[0]+(c.R[0]-c.L[0])*u; Y = c.L[1]+(c.R[1]-c.L[1])*k+y*c.tall
        Y += c.sag*4*k*(1-k)*(1-.35*t)                                                          # 中间往下坠，越往下越平
        X += c.lag*t*t*(1+.25*np.sin(u*5)); Y += c.hem*t*t*np.sin(u*5.4+.6)                       # 下摆晚到
        out = abs(u-.5)*2; e = max(0, out-.72)/.28; X += np.sign(u-.5)*e*c.curl*t; Y -= e*abs(c.curl)*t*.8       # 布角翘起来
        X += e*.9*np.sin(t*5.6+(2.4 if u > .5 else 0))*min(1, t*4)                               # 两边不是直的
        X += (u-.5)*c.puff*np.sin(np.pi*t)*2; return X, Y
    def W(c, pts): return ' '.join('%.2f,%.2f' % c.at(*q[:2])+'!'*h for q, h in parse(pts))
    def draw(c):
        s = S(80, 68); C = LINEN; b = lambda p: s.blob(c.W(p)); cut = lambda p, k: s.cut(m, c.W(p), C[k])
        m = s.fill(b('2,-1! 9,0 17,.4 25,0 32,-1! 36.6,3! 36,13 36.8,25! 31,27.4 26,26 21,28.4 15,27 9,28.6 4,26.4 -2.8,26! -2,13 -2.6,3!'), C[3])
        # 太阳从后头透过来：中间一大片亮的，两层叠在一起的边上暗
        cut('8,6 17,4.6 27,6 31,13 28,22 17,25 7,22 4,13', 4); cut('13,9 21,8 26,13 23,20 15,21 10,15', 5)
        # 从两只手往中间坠的大褶：一道暗、上沿一道亮
        cut('3,0 9,4.6 17,7.4 25,4.6 31,0 25,3 17,4.6 9,3', 2); cut('4,2 10,9 17,12.4 24,9 30,2 24.4,7 17,9.6 9.6,7', 3); cut('5,5 11,13.6 17,16.6 14,13.4 10,9', 2)
        cut('31,3 26,12 20,16.8 24,12 28,7', 2)
        # 手底下垂下去的褶：从捏住的那一点散开，左右不一样
        cut('1.8,1 5,9 8,17 8.6,27.6 5.4,27 4,16', 2); cut('1.6,2 3.6,10 5.6,18 6.2,27 4.4,26.8 3.4,16', 1); cut('1.4,2 1.4,12 -.4,26 -3,26 -2.6,12', 4); cut('.2,8 .8,16 -.4,26 -1.8,26 -1,16', 2)
        cut('32.4,1 29.6,8 27.8,15 28.6,21 30.4,14', 2); cut('32.6,2 32,11 33.4,20 33,27 35,26 34.6,13', 2); cut('32.8,4 33,12 34.2,19 34,23.4 33.4,17', 1)
        # 下摆的小褶，长短不一
        cut('10,28.6 11.2,21 13,17 13,24 12.4,28', 2); cut('13,27.6 13.6,22 14.4,20 14.6,27.6', 5); cut('20.4,28.6 21.6,22.6 23.4,19 23.4,24 23,28', 2); cut('24,27 24.2,22.4 25,20.6 25.6,26.8', 5); cut('16.4,28 17,25 18,23.6 18.2,28', 3)
        # 卷了边的下摆：比布厚，一道实的暗线，底下一线亮
        k = c.W('-3,24.6 4,25 9,27.2 15,25.6 21,27 26,24.6 31,26 37,23.6'); s.line(m, k, C[1])
        up = m & ~np.roll(m, 1, 0); g = np.zeros_like(m); xs = np.arange(80); g[:, (xs % 11 < 8)] = True; s.rgb[up & g] = hexc(C[6]); ri = m & ~np.roll(m, -1, 1) & (np.arange(68)[:, None] % 17 < 7); s.rgb[ri] = hexc(C[6])
        return s

def chi(p=None):
    """尺叔的一格 → 从后到前的几层；布单独一层"""
    p = {**dict(head=(40, 27), breath=0, sway=0, eyes='o', gaze=1, feel=0, chew=0, brow=0, tail=0, turn=0, cloth=None, near=None, far=None, bit=None), **(p or {})}
    s = worm(p, None); c = p['cloth']; sx, sy = 34+(p['head'][0]-40)*.45, 40+p['breath']; L = []
    if p['far']: a = S(80, 68); wormarm(a, (sx+3, sy), *p['far'], w=2.6); fist(a, *p['far'][1], 1, 'hold'); L.append(a)     # 远手从身子后头伸出来
    L.append(s); h = S(80, 68); wormhead(h, p); k = h.a.copy()
    if p['turn']:                                                                                     # 扭头：整个头左右翻过来
        x = int(round(p['head'][0]*2)); src = np.clip(x-np.arange(80), 0, 79); h.a = h.a[:, src]; h.rgb = h.rgb[:, src]
    s.cast(h.a, SHAWL[0], 0, 1); L.append(h)
    if c is not None:                                                        # 举着：远手只露出捏着布的指头，近手从布后头绕到左上角
        a = S(80, 68); wormarm(a, (sx-3, sy+1), (sx-11.4, (sy+c.L[1])/2+5.4), (c.L[0]-1, c.L[1]+2.4)); L.append(a); L.append(('布', c.draw()))
        f = S(80, 68); fist(f, c.L[0], c.L[1], 1); fist(f, c.R[0], c.R[1], -1); L.append(f)
    if p['bit'] is not None: b = S(80, 68); BITS[p['bit']](b); L.append(('布', b))
    if p['near']: a = S(80, 68); wormarm(a, (sx-1, sy+1.4), *p['near']); fist(a, *p['near'][1], 1, p.get('nk', 'hold')); L.append(a)
    return L
def rag(s, pts, folds, glow=None):
    """手里小块的布：folds = [(点, 第几档)]"""
    m = v(s, pts, LINEN[1:6], 5, bias=.12)
    if glow: s.cut(m, glow, LINEN[5])
    for q, k in folds: s.line(m, q, LINEN[k])
    u = m & ~np.roll(m, 1, 0); u &= (np.arange(80) % 9 < 6)[None]; s.rgb[u] = hexc(LINEN[6]); return m
BITS = {
 0: lambda s: rag(s, '46,42! 50,43.6 56,41! 58.4,44 57.6,50 58,54.4! 53,55.6 49.4,54 45.6,55! 46.4,49', [('47,43 49.6,48 49,54', 2), ('56,42 54.4,48 55,55', 2), ('49,44 52,46.4 55,43.4', 2), ('46.4,53 50,52.6 54,54 58,53', 1)], '50,46 53.6,46 53,52 50.6,51.6'),
 1: lambda s: rag(s, '48.4,39! 52,40 55.6,39! 56.4,44 55.4,50 56,53! 52,54 48,53! 48.8,46', [('50,40 51,46 50,53', 2), ('54,40 53.4,47 54.4,53', 1), ('48.4,51 52,52.4 56,51', 1)], '51.4,43 53,43 53,50 51.6,50'),
 2: lambda s: rag(s, '46,45! 51,44.4 57,45! 58.6,47.4 57.6,50! 51.6,51 46,50!', [('46,47.4 52,48 58,47.2', 1), ('47,49.4 52,50 57,49', 2)]),
 4: lambda s: rag(s, '46,30 49,26 54,25.4 57.4,29 56,34 57,39 53,41 49,39 47,35', [('49,28 51.6,31 50.4,38', 2), ('55,28 53,32 54.6,39', 1), ('47.6,33 51,35 56,33', 2)], '51,28 53,28 53,31 51,31'),
 5: lambda s: rag(s, '45,37 51,33 57,34.4 63,38 69,37.6 74,33.4 77.4,35! 77,41 72,46 65,47.4 58,44 52,42.4 46,42', [('47,39 53,36.4 58,38 64,42 70,42 76,37', 2), ('48,41 54,39.6 59,42 65,45.4 71,44 76.4,40', 1), ('51,34.6 56,35.6 61,38.6', 5)], '55,36 60,38 62,41 57,40'),
 6: lambda s: rag(s, '45,38 50,40 55,43.4 60,43 65,38 71,35.6 77,38! 77.6,44 73,44 68,47 62,52 55,51.4 49,46 45,43', [('46,41 52,44 57,47.4 63,46 69,41 76,41', 2), ('48,44 54,49 60,49.6 66,45 72,42', 1), ('62,42 67,38 72,37', 5)], '56,45 61,44 65,41 63,46 58,48'),
 7: lambda s: rag(s, '45,40 50,39 56,41 61,46 64,52 63,58! 58,57 56,59.6! 53,54 49,48 45,45', [('47,42 53,44 57,50 59.6,57', 2), ('49,45 53,50 56,58', 1), ('53,41 58,45 61.4,51', 5)], '55,44 58,48 60,53 57,50'),
 8: lambda s: rag(s, '45.6,41! 51,42.4 58,41! 59.4,46 58.4,52! 52,53 46,52!', [('52,43 52.4,48 51.6,53', 1), ('47,46 51,47.4', 2), ('46.4,50.6 52,51.6 58,50.6', 2)], '53.6,44 57,43.6 57,49 54,49.4'),
 9: lambda s: rag(s, '47,41.4! 52,42 57,41! 57.6,46 56.8,49.6! 52,50.4 47.4,49.8!', [('47.4,45.4 52,46.4 57,45', 1), ('52,43 52,46', 2)]),
 10: lambda s: rag(s, '47,44! 52,43.4 57.6,44! 58,46.4 57,48.8! 52,49.4 47,48.8!', [('47,46.6 52,47 57.6,46.4', 1)])}
def SH(y, sag, lag, hem, curl, puff, tall, x0=31, x1=61): return Sheet_((x0, y), (x1, y), sag, lag, hem, curl, puff, tall)
UP_ = dict(head=(41, 31), eyes='-', near=None); LOW = dict(head=(45, 46.4), eyes='O', chew=0, breath=1)
CHI = [dict(near=((38, 50), (47, 44)), far=((46, 47), (56, 42.6)), bit=0), dict(near=((38.6, 49.4), (49, 41)), far=((47, 46), (55, 40.6)), bit=1, chew=1, feel=.6, sway=.4, brow=1), dict(near=((38, 50), (48, 47.6)), far=((46, 49), (56, 47.4)), bit=2, head=(41, 28.4), breath=.6, eyes='s', feel=-.4),
       dict(near=((38, 50), (47, 44)), far=((46, 47), (56, 42.6)), bit=0, turn=1, chew=2, head=(38, 27), feel=.8, sway=-.4, brow=1),
       dict(near=((40, 47), (47, 33)), far=((47, 43), (56, 31)), bit=4, head=(39, 27.4), eyes='O', brow=1, sway=1, nk='grip'), dict(near=((38, 48), (46, 39)), far=((45, 45), (53, 36)), bit=5, head=(41, 27), sway=-1.6, feel=-1, eyes='s', tail=2), dict(near=((38, 48), (46, 41)), far=((45, 46), (53, 41.4)), bit=6, head=(41.4, 27.4), sway=-.6, feel=1, eyes='s', tail=2),
       dict(near=((38, 49), (46, 42)), far=((45, 47), (52, 40.4)), bit=7, sway=.8, feel=.6, tail=1), dict(near=((38, 50), (47, 43)), far=((46, 47), (57, 42)), bit=8, eyes='s', sway=.4), dict(near=((38.4, 49.4), (48, 46)), far=((46, 47), (56, 43)), bit=9, eyes='s', chew=1), dict(near=((38, 50), (48, 47)), far=((46, 48), (56, 46.4)), bit=10, eyes='^', brow=1, breath=-.4),
       # raise 11～16：往上提 → 到顶，下摆和布角还在下头 → 布角跟上来，甩过头 → 停住，风里轻轻鼓
       dict(UP_, cloth=SH(22, 3, -1.6, -1, -2, -1, .80), feel=-1, sway=1.4, breath=1), dict(UP_, cloth=SH(16, 2.4, 3.4, -1.2, -4, -1.2, 1.04), feel=-1.4, sway=1.8, breath=-.6, tail=2), dict(UP_, cloth=SH(16, 5.4, -2, 1.6, 3, 1.4, .97), feel=1.4, sway=-1.2, breath=-.4, tail=1),
       dict(UP_, cloth=SH(16, 4.4, .2, .5, .4, 0, 1.)), dict(UP_, cloth=SH(16, 4.8, 1.8, -.8, 1.4, .8, .98), feel=.6, sway=.5), dict(UP_, cloth=SH(16, 4.2, -1.4, 1., -.6, -.5, 1.), feel=-.4, sway=-.5),
       # peek 17～22：同一块布，脑袋弯到布底下来
       dict(LOW, cloth=SH(19, 3, -1.6, -1, -2, -1, .72), feel=-1, sway=1.4), dict(LOW, cloth=SH(14, 2.4, 3, -1.2, -3, -1, .92), sway=1.6, tail=1), dict(LOW, cloth=SH(14, 4.4, .2, .5, .4, 0, .9)), dict(LOW, eyes='-', cloth=SH(14, 4.8, 1.8, -.8, 1.4, .8, .88), sway=.4), dict(LOW, gaze=-1, cloth=SH(14, 4.4, .2, .5, .4, 0, .9)), dict(LOW, cloth=SH(14, 4.2, -1.4, 1., -.6, -.5, .9), sway=-.4)]
def bake(L, side=1):
    """亮边只勾整个人的外沿：胳膊压在身上的地方不勾"""
    A = [(isinstance(q, tuple), arr((q[1] if isinstance(q, tuple) else q).tidy())) for q in L]; w = np.zeros((68, 80), bool)
    for _, a in A: w |= a[..., 3] > 0
    raw = np.zeros((68, 80, 4), np.uint8); lt = raw.copy()
    for cloth, a in A: raw = put(raw, a); lt = put(lt, a if cloth else lit(a, side, w))
    return raw, lt
WHO3 = {'chi': (chi, CHI)}
def cells(n): f, P = WHO3[n]; return [bake(f(p)) for p in P]
def look(n, out, k=1, cols=6, sc=5):
    A = cells(n); o = Image.new('RGB', (cols*80*sc, -(-len(A)//cols)*68*sc), (224, 168, 140))
    for i, a in enumerate(A): q = Image.fromarray(a[k]).resize((80*sc, 68*sc), 0); o.paste(q, (i % cols*80*sc, i//cols*68*sc), q)
    o.save(out)
if __name__ == '__main__' and sys.argv[1] == '看': look(sys.argv[3], sys.argv[2])
