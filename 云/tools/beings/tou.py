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
    c = np.clip(to_rgb(z), 0, 1); edge = w_ & ~ndi.binary_erosion(np.pad(w_, 1), np.ones((3, 3)))[1:-1, 1:-1]
    f = ndi.gaussian_filter(np.pad(w_, 4).astype(float), 1.7)[4:-4, 4:-4]; gy, gx = np.gradient(f); n = np.hypot(gx, gy)+1e-6; face = (-gx*side*.62+gy*.78)/n; yy = np.arange(68)[:, None]
    def runs(k, least):                                                                                 # 只留连成一段的，零碎的点不要
        lab, q = ndi.label(k, np.ones((3, 3))); z = ndi.sum(k, lab, range(1, q+1)) if q else []; return np.isin(lab, [i+1 for i, v_ in enumerate(z) if v_ >= least])
    fat = ndi.binary_opening(np.pad(w_, 2), np.ones((3, 3)))[2:-2, 2:-2]; q = a[..., :3].astype(int).sum(-1); edge &= fat & (q < 640) & (q > 150)                                       # 细的（触角、指头尖）不勾；眼白眼珠不许盖掉
    k = m & runs(edge & (face > .62) & (yy < 61), 5); c[k] = np.array([208, 146, 102])/255; h = m & runs(edge & (face > .93) & (yy < 50), 3); c[h] = np.array([236, 190, 136])/255
    o = a.copy(); o[..., :3] = np.round(c*255); o[~m] = 0; return o
def arr(s): return np.array(s.im())
# ═════ 尺叔：一条尺蠖，量布靠自己的身子一弓一伸。整个人是一根圆滚滚的管子，坐下来尾巴垂到地上，没有膝盖
WORM = ramp(58, .066, [.35, .44, .53, .63, .72, .80], 48); BELLY = ramp(58, .056, [.44, .54, .64, .74, .82], 34); LIPW = ['#5c4a48', '#94867e', '#c6b9ac', '#e0d5c6']      # 嘴唇灰白，跟头像
SHAWL = ramp(14, .062, [.29, .36, .44, .52, .61], 34); TRIM = ramp(74, .085, [.46, .56, .66, .74])
LINEN = ['#96826f', '#a38e7c', '#b9a491', '#cbb7a3', '#dccab5', '#ecdac0', '#f8e7ce']                      # 布：暗到亮，都过得了着色器那条线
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
    s = S(80, 68); hx, hy = p['head']; b = p['breath']; sw = p['sway']; nx, ny = p.get('neck') or (34+(hx-40)*.45, 38+b+(hy-27)*.35); sl = p.get('slim', 0)
    # 披肩后摆，垂在凳子后头，比身子慢半拍
    v(s, f'{nx-4},{ny-6} {27-sw*.3},{39+b} {22-sw*.8},{47+b*.5} {19.5-sw},{56} {21.5-sw},58.6! {24.6-sw*.8},57! {27-sw*.6},58.8! {31},56 34,46', SHAWL, 6)
    for a in ((f'{nx-6},{ny} {25-sw*.5},46 {23.6-sw*.9},56', 0), (f'{nx-2},{ny+2} {29-sw*.3},48 {27.4-sw*.6},57', 0), (f'{nx-5},{ny+1} {26.4-sw*.5},47 {25-sw*.8},55', 3)): s.line(s.a, a[0], SHAWL[a[1]])
    # 身子一整条：脖子 → 肚子坐在凳上 → 从凳沿淌下去 → 尾巴在地上往前卷起一个尖
    q = p['tail']; tube(s, f'{nx},{ny},{6.6-sl*1.2} {32.4+sl*2},{44.6+b*.6},{8.6-sl*1.6} 35.6,47,8.2 42.4,51,6.6 45.6,57.4,5.8 51,59.4,4.2 56.4,{58.6-q*.3},3 {59.6-q*.2},{54.6-q},1.7', WORM, (.12, .26, .40, .53, .64, .74, .83, .91), 8)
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
    if p.get('ant'): k = p['ant']; lm(s, f'{hx+1},{hy-7},1.3 {hx+2.4},{hy-10},1.1 {hx+4.6+k},{hy-13},.9', WORM[1:4], 2); lm(s, f'{hx-3},{hy-7},1.5 {hx-3.4},{hy-11},1.3 {hx-4.6-k},{hy-15.4},1', WORM[1:5], 2)
    else: lm(s, f'{hx+1},{hy-7},1.2 {hx+2-f*.4},{hy-11},1 {hx+5-f},{hy-13.4},1 {hx+7-f*1.2},{hy-12},1.3', WORM[1:4], 2)
    0 if p.get('ant') else lm(s, f'{hx-4},{hy-6.4},1.3 {hx-5-f*.4},{hy-11},1.1 {hx-3-f},{hy-14.6},1.1 {hx-.4-f*1.3},{hy-14},1.5', WORM[1:5], 2)
    H = v(s, f'{hx-9.4},{hy+1} {hx-8},{hy-5.4} {hx-1.6},{hy-8.6} {hx+5.6},{hy-6.6} {hx+9.4},{hy-1} {hx+9},{hy+4.4} {hx+4.6},{hy+7.8} {hx-3.4},{hy+7.6} {hx-8},{hy+5}', WORM, 9, sh=WORM[0], bias=.03)
    # 脸：腮帮子一块暖的，嘴边一块浅的，眼窝压一档，额头和鼻梁各一小块亮
    s.cut(H, f'{hx-4.4},{hy+1.6} {hx-1.4},{hy+.6} {hx+1},{hy+2.6} {hx-.4},{hy+5} {hx-3.8},{hy+4.6}', '#c98a66'); s.cut(H, f'{hx-3.4},{hy+2} {hx-1.4},{hy+1.6} {hx-.8},{hy+3} {hx-2.8},{hy+3.6}', '#d89c72')
    s.cut(H, f'{hx+2},{hy+2.4} {hx+5.4},{hy+1.4} {hx+9.6},{hy+2.2} {hx+8.4},{hy+5.4} {hx+4.4},{hy+6.4} {hx+1.6},{hy+4.8}', LIPW[2]); s.cut(H, f'{hx+2.4},{hy+5} {hx+5.4},{hy+5.2} {hx+8},{hy+4.4} {hx+6},{hy+7.6} {hx+2},{hy+7}', LIPW[1]); s.line(H, f'{hx+4},{hy+2.2} {hx+7},{hy+2}', LIPW[3])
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
    if t == 0: s.line(H, f'{hx+3},{hy+4} {hx+5.4},{hy+4.8} {hx+7.6},{hy+4}', LIPW[0])
    else: s.fill(s.blob(f'{hx+3.4},{hy+3.4} {hx+7.4},{hy+3.2} {hx+6.6},{hy+5.8+t*.4} {hx+4.2},{hy+5.8+t*.4}') & H, '#4a2c2a'); s.px(X+4, Y+5, 'rr', {'r': '#8c5a50'})
    return H
def wormarm(s, a, b, c, w=2.9, sh=None):
    """软胳膊：肩粗、手腕细，弯的地方不收窄。袖口是披肩卷上去的一圈"""
    arm(s, f'{a[0]},{a[1]},{w+.5} {b[0]},{b[1]},{w+.1} {c[0]},{c[1]},{w-.6}', WORM, 4, sh=sh)
def fist(s, x, y, flip=1, k='grip'):
    """手：圆圆一团，三个短指头。grip 捏着布的上沿，hold 托着"""
    q = lambda pts: ' '.join(f'{x+flip*a[0][0]},{y+a[0][1]}' + '!'*a[1] for a in parse(pts))
    if k == 'pin':                                                                                      # 捏着布角：掌心在布外头，拇指和食指一前一后夹住那个角
        v(s, q('-4,.4 -3.2,-2 -.6,-2.8 2.4,-1.8 3.4,-.2 2.6,1.2 .8,1.4 .4,3 -1.4,3.2 -3.4,2.2'), WORM, 3, bias=.06); s.line(s.a, q('-.4,-.2 2.6,.2'), WORM[1])
    elif k == 'grip':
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
        up = m & ~np.roll(m, 1, 0); s.rgb[up & (np.arange(68)[:, None] < c.L[1]+c.sag+4)] = hexc(C[6]); y0 = c.R[1]; Y = np.arange(68)[:, None]; ri = m & ~np.roll(m, -1, 1) & (np.arange(80) > c.R[0]-4) & (Y > y0+3) & (Y < y0+15); s.rgb[ri] = hexc(C[6])
        return s

def chi(p=None):
    """尺叔的一格 → 从后到前的几层；布单独一层"""
    p = {**dict(head=(40, 27), breath=0, sway=0, eyes='o', gaze=1, feel=0, chew=0, brow=0, tail=0, turn=0, cloth=None, near=None, far=None, bit=None, pin=0), **(p or {})}
    s = worm(p, None); c = p['cloth']; sx, sy = 34+(p['head'][0]-40)*.45, 40+p['breath']; L = []
    if p['far']: a = S(80, 68); wormarm(a, (sx+3, sy), *p['far'], w=2.6); 0 if p['pin'] else fist(a, *p['far'][1], 1, 'hold'); L.append(a)     # 远手从身子后头伸出来
    L.append(s); h = S(80, 68); wormhead(h, p); k = h.a.copy()
    if p['turn']:                                                                                     # 扭头：整个头左右翻过来
        x = int(round(p['head'][0]*2)); src = np.clip(x-np.arange(80), 0, 79); h.a = h.a[:, src]; h.rgb = h.rgb[:, src]
    s.cast(h.a, SHAWL[0], 0, 1); L.append(h)
    if c is not None:                                                        # 举着：远手只露出捏着布的指头，近手从布后头绕到左上角
        a = S(80, 68); wormarm(a, (sx-3, sy+1), (sx-11.4, (sy+c.L[1])/2+5.4), (c.L[0]-1, c.L[1]+2.4)); L.append(a); L.append(('布', c.draw()))
        f = S(80, 68); fist(f, c.L[0], c.L[1], 1); fist(f, c.R[0], c.R[1], -1); L.append(f)
    if p['bit'] is not None: b = S(80, 68); BITS[p['bit']](b); L.append(('布', b))
    if p['near']: a = S(80, 68); wormarm(a, (sx-1, sy+1.4), *p['near']); fist(a, *p['near'][1], 1, 'pin' if p['pin'] else p.get('nk', 'hold')); p['pin'] and fist(a, *p['far'][1], -1, 'pin'); L.append(a)
    return L
def rag(s, pts, folds, glow=None):
    """手里小块的布：folds = [(点, 第几档)]"""
    m = v(s, pts, LINEN[1:6], 5, bias=.12)
    if glow: s.cut(m, glow, LINEN[5])
    for q, k in folds: s.line(m, q, LINEN[k])
    u = m & ~np.roll(m, 1, 0); s.rgb[u] = hexc(LINEN[6]); return m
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
 10: lambda s: rag(s, '47,44! 52,43.4 57.6,44! 58,46.4 57,48.8! 52,49.4 47,48.8!', [('47,46.6 52,47 57.6,46.4', 1)]),
        # 11 团起来搂在胸口，底下漏出一角
        11: lambda s: rag(s, '38,40 41,36.4 46,35.4 50,37.6 51.4,42 50,46.6 51.6,51 50.4,55.4! 47,52.6 44.6,54! 42,50 38.6,46.6', [('40,41 44,43 50,40', 2), ('42,37.6 45.4,40.4 49,38.4', 1), ('46,45 47,49 49.6,54', 2), ('42.6,46 44.4,49 45,53', 1), ('44,37 47,37 49,39.4', 5)], '43,40 47,41 48.6,44 44.6,44.6')}
def SH(y, sag, lag, hem, curl, puff, tall, x0=31, x1=61): return Sheet_((x0, y), (x1, y), sag, lag, hem, curl, puff, tall)
UP_ = dict(head=(41, 31), eyes='-', near=None); LOW = dict(head=(45, 46.4), eyes='O', chew=0, breath=1)
CHI = [dict(near=((38, 50), (45.4, 43)), far=((47, 47.6), (57.4, 42)), pin=1, bit=0), dict(near=((38.6, 49.4), (47.2, 40.4)), far=((47, 46), (57, 40)), pin=1, bit=1, chew=1, feel=.6, sway=.4, brow=1), dict(near=((38, 50), (45.4, 46.8)), far=((48, 47.8), (58.4, 46.4)), pin=1, bit=2, head=(41, 28.4), breath=.6, eyes='s', feel=-.4),
       dict(near=((38, 50), (45.4, 43)), far=((47, 47.6), (57.4, 42)), pin=1, bit=0, turn=1, chew=2, head=(38, 27), feel=.8, sway=-.4, brow=1),
       dict(near=((40, 47), (47, 33)), far=((47, 43), (56, 31)), bit=4, head=(39, 27.4), eyes='O', brow=1, sway=1, nk='grip'), dict(near=((38, 48), (46, 39)), far=((45, 45), (53, 36)), bit=5, head=(41, 27), sway=-1.6, feel=-1, eyes='s', tail=2), dict(near=((38, 48), (46, 41)), far=((45, 46), (53, 41.4)), bit=6, head=(41.4, 27.4), sway=-.6, feel=1, eyes='s', tail=2),
       dict(near=((38, 49), (46, 42)), far=((45, 47), (52, 40.4)), bit=7, sway=.8, feel=.6, tail=1), dict(near=((38, 50), (45, 42.4)), far=((47, 47), (59, 42)), pin=1, bit=8, eyes='s', sway=.4), dict(near=((38.4, 49.4), (46.2, 42.8)), far=((47, 47), (58, 42.4)), pin=1, bit=9, eyes='s', chew=1), dict(near=((38, 50), (46, 45.4)), far=((48, 46.6), (58.4, 45.2)), pin=1, bit=10, eyes='^', brow=1, breath=-.4),
       # raise 11～16：往上提 → 到顶，下摆和布角还在下头 → 布角跟上来，甩过头 → 停住，风里轻轻鼓
       dict(UP_, cloth=SH(22, 3, -1.6, -1, -2, -1, .80), feel=-1, sway=1.4, breath=1), dict(UP_, cloth=SH(16, 2.4, 3.4, -1.2, -4, -1.2, 1.04), feel=-1.4, sway=1.8, breath=-.6, tail=2), dict(UP_, cloth=SH(16, 5.4, -2, 1.6, 3, 1.4, .97), feel=1.4, sway=-1.2, breath=-.4, tail=1),
       dict(UP_, cloth=SH(16, 4.4, .2, .5, .4, 0, 1.)), dict(UP_, cloth=SH(16, 4.8, 1.8, -.8, 1.4, .8, .98), feel=.6, sway=.5), dict(UP_, cloth=SH(16, 4.2, -1.4, 1., -.6, -.5, 1.), feel=-.4, sway=-.5),
       # peek 17～22：同一块布，脑袋弯到布底下来
       dict(LOW, cloth=SH(19, 3, -1.6, -1, -2, -1, .72), feel=-1, sway=1.4), dict(LOW, cloth=SH(14, 2.4, 3, -1.2, -3, -1, .92), sway=1.6, tail=1), dict(LOW, cloth=SH(14, 4.4, .2, .5, .4, 0, .9)), dict(LOW, eyes='-', cloth=SH(14, 4.8, 1.8, -.8, 1.4, .8, .88), sway=.4), dict(LOW, gaze=-1, cloth=SH(14, 4.4, .2, .5, .4, 0, .9)), dict(LOW, cloth=SH(14, 4.2, -1.4, 1., -.6, -.5, .9), sway=-.4)]
def bake(L, side=1):
    """亮边只勾整个人的外沿：胳膊压在身上的地方不勾"""
    A = []
    for q in L:
        if isinstance(q, tuple) and q[0] == '贴':                                                         # 现成的一张贴上去（罐子）：打没打光各一张
            z = [np.zeros((68, 80, 4), np.uint8) for _ in (0, 1)]; (x, y), t = q[1], q[2]
            for o, k in zip(z, t): h_, w_ = k.shape[:2]; o[max(0, y):y+h_, x:x+w_] = k[max(0, -y):]
            A.append((z[1], z[0]))
        else: A.append((isinstance(q, tuple), arr((q[1] if isinstance(q, tuple) else q).tidy())))
    w = np.zeros((68, 80), bool)
    for _, a in A: w |= a[..., 3] > 0
    w = ndi.binary_fill_holes(ndi.binary_closing(np.pad(w, 3), np.ones((3, 3)), 1))[3:-3, 3:-3] | w; raw = np.zeros((68, 80, 4), np.uint8); lt = raw.copy()
    for cloth, a in A:
        if isinstance(cloth, np.ndarray): raw = put(raw, cloth); lt = put(lt, a); continue
        if cloth:                                                                                       # 布底下的身子落一道影子
            c = a[..., 3] > 0; sh = (np.roll(c, 1, 0) | np.roll(c, 2, 0)) & ~c
            for o in (raw, lt): o[sh, :3] = np.round(o[sh, :3]*np.array([.74, .70, .72]))
        raw = put(raw, a); lt = put(lt, a if cloth else lit(a, side, w))
    return raw, lt
def stack(n):
    """脚边那叠布，n 块。每块都是对折过的：左边是圆的折口，右边露着一层层布边，上头的压得下头的往下陷"""
    s = S(80, 68); G = [ramp(12, .060, [.38, .47, .56, .64, .71], 24), ramp(66, .066, [.45, .54, .63, .71, .78], 14), ramp(110, .028, [.43, .51, .60, .68, .75], -20)]
    for i in range(n):
        y = 63.4-i*4.4; d = [0, 1.4, -1][i]; w = [11.5, 10.2, 9][i]; a, b = 36-w+d, 36+w+d; R = G[i]; t = i == n-1
        # 软的：中间塌下去，左头是圆鼓鼓的折口，右头几层布边参差着垂下来
        m = v(s, f'{a+1.6},{y-4.8} {36+d-4},{y-4.6+(0 if t else .6)} {36+d+3},{y-4.2} {b-2},{y-5} {b+.6},{y-3.8} {b-.2},{y-2} {b+1},{y-.4} {b-3},{y+.2} {36+d},{y-.2} {a+2},{y+.2} {a-.8},{y-1} {a-.8},{y-3.4}', R, 3, sh=G[0][0], light=(.35, -.8), clean=4)
        s.line(m, f'{a+3.4},{y-3.4} {a+1.2},{y-2.4} {a+3.4},{y-1.2}', R[1]); s.line(m, f'{a+3.4},{y-2.3} {36+d-1},{y-1.8} {b-5},{y-2.4}', R[1]); s.line(m, f'{b-5},{y-2.8} {b-2},{y-2.2} {b-.6},{y-2.4}', R[0]); s.line(m, f'{36+d-3},{y-4} {36+d+1},{y-3.2} {36+d+2},{y-2.6}', R[1])
        if i == 0: s.cut(m, f'{b-4},{y-1.8} {b+1},{y-2} {b+1},{y} {b-3},{y}', R[1])
        if i == 1: s.cut(m, f'{a+7},{y-4.8} {a+11},{y-4.6} {a+9},{y-2.8}', R[4])
    a = arr(s.tidy()); return lit(a, 1, ndi.binary_fill_holes(a[..., 3] > 0))
def tinted(a, dx=46, low=0):
    """照 pickings_cloth.gdshader 把她的影子染上去，用来看布够不够大、颜色认不认得出"""
    yy, xx = np.mgrid[0:68, 0:80]; px, py = xx+.5-36, yy+.5-64; c = a[..., :3]/255.; lo, hi = c.min(-1), c.max(-1); k = (a[..., 3] > 0) & (px > 6) & (py < -17) & (lo > .43) & (hi-lo < .17); hx, hy = np.clip(dx-24, 14, 34), -31+22*low
    d = k & (((px-hx)**2+(py-hy)**2 < 56) | (py > hy) & (abs(px-hx) < 7+.35*(py-hy))); o = a.copy(); o[d, :3] = np.round((c[d]*.42+np.array([.30, .18, .17])*.58)*255); return o, k
# ═════ 顶姐：一截在河里泡过、晒白了的浮木。身子和脸是一整根，没有脖子没有肩膀；底下几条树根走路，两边伸出来的细枝当胳膊
# 头顶是锯平的一圈年轮，垫一圈草，正好搁罐子；罐子拿开，压扁的两片芽就弹起来
WOOD = ramp(56, .036, [.40, .51, .62, .72, .80, .86], 18); TWIG = ramp(44, .042, [.35, .46, .56, .66, .74], 16); LICH = ramp(40, .074, [.52, .60, .67]); MOSSY = ramp(112, .050, [.40, .49, .58]); SCARF = ramp(66, .095, [.42, .52, .62, .71, .78], 14); JARC = ramp(36, .062, [.29, .36, .44, .52, .60, .68], 26); STRAW = ramp(74, .058, [.40, .49, .58, .67]); BUD = ramp(76, .056, [.50, .58, .65, .72, .78, .83], 16); BLUSH = '#c47a62'; SPROUT = ramp(100, .058, [.38, .47, .56, .65])
_JAR = None
def jar():
    """她头上那只，20×17。所有格子贴的都是同一张，放到地上的那只也是它，接得上"""
    global _JAR
    if _JAR is None:
        s = S(80, 68); o = lambda q: ' '.join(f'{a[0][0]+20},{a[0][1]+20}'+'!'*a[1] for a in parse(q))
        s.fill(s.blob(o('5.4,.6 9.6,-.2 14,.6 9.6,1.8')), JARC[0])
        m = v(s, o('6.4,1.6! 13,1.6! 12.6,3.6 15.6,5 19,8.4 18.6,12.4 15,16.4! 4.8,16.4! 1,12.4 .4,8.4 3.8,5 6.8,3.6'), JARC, 8, light=(.42, -.72), clean=4); v(s, o('4.6,.4 9.6,1.2 14.8,.4 14.6,2.2 9.6,3 4.8,2.2'), JARC[1:], 3, light=(.42, -.8))
        s.cut(m, o('1.4,8 6,9.6 12,9.8 18.6,8 18.6,9.8 12,11.6 6,11.4 1.2,9.8'), STRAW[1]); s.cut(m, o('11,9.8 18.6,8 18.4,9.6 12,11.4'), STRAW[2]); s.line(m, o('1.4,9.8 6,11.6 12,11.8 18.4,10'), JARC[0])          # 肩上一道没上匀的釉
        s.cut(m, o('4,12.4 5.4,10.8 6.2,13 5.6,15.4 4.4,15'), STRAW[1]); s.line(m, o('14,12.4 14.6,14 13.8,15.6'), JARC[1]); s.line(m, o('13.6,4.8 16.4,6.8 17.4,8'), JARC[5]); s.line(m, o('3.4,6.6 5.4,5.2'), JARC[3])
        a = lit(arr(s.tidy())); ys, xs = np.where(a[..., 3] > 0); y, x = ys.min(), xs.min(); assert ys.max()-y == 16 and xs.max()-x <= 19; _JAR = a[y:y+17, x:x+20], arr(s)[y:y+17, x:x+20]
    return _JAR
def bend(a, b, L, side, least=1.5):
    """两头定了，中间往哪边拱：绳子一样软，长度不变"""
    a, b = np.array(a, float), np.array(b, float); d = np.linalg.norm(b-a); h = max(least, np.sqrt(max(0, L*L-d*d))*.5); n = np.array([-(b-a)[1], (b-a)[0]])/(d+1e-6); m = (a+b)/2+n*h*side; return m
BRK = ramp(40, .042, [.30, .37, .45, .53, .62], 16)      # 没剥的树皮
DSHA = ramp(64, .066, [.38, .47, .56, .65, .73], 14)      # 披巾：比原来那条围巾灰一点，面积大了
WRAP = ramp(48, .046, [.34, .42, .50, .58, .66, .73], 16)      # 旧麻布
DRIFT = ramp(58, .044, [.32, .41, .51, .61, .71, .80, .87], 14)      # 晒白的浮木，暗的地方也是暖的
def ding(p=None):
    p = {**dict(hip=(34.4, 50), neck=(35.6, 38.4), nod=(0, 0), feet=((32, 0), (39.6, 0)), jar=None, near='hang', far='hang', skirt=0, eyes='o', gaze=1, leaf=0, turn=0, bow=1.6, mouth=0, jy=0), **(p or {})}
    hx, hy = p['hip']; nx, ny = p['neck']; X, Y = nx+1.6+p['nod'][0], ny-6+p['nod'][1]; L = []; ly = lambda: S(80, 68); w = p['skirt']
    J = p['jar']; J = (X-10, Y-9-17+p['jy']) if J == 'head' else J; J = J and (int(round(J[0])), int(round(J[1])))
    B = bend((hx, min(hy+2, 54.4)), (nx, ny+2), 11.4, -1 if nx > hx+4 else 1, p['bow']); wx, wy = B[0]*.5+(hx+nx)/2*.5+2, B[1]+1.4; T = f'{hx-1},{min(hy+2.6, 54.8)},7.4 {wx:.2f},{wy:.2f},4.3 {nx+.2},{ny+4},6.2 {nx+.6},{ny},5.2 {X-.2},{Y-.4},7.4 {X-.4},{Y-4.8},6'      # 胯往后、腰往前塌、肩宽、脖子被罐子压短；眉骨最宽
    def hand(which):
        q = p[which]; s0 = (nx+(5.6 if which == 'far' else -6.2), ny+3)
        g = p.get('gait', (-w*.6, -w*.6))[which == 'far']
        if q == 'hang': q = (s0[0]+(4.6 if which == 'far' else -7)+g, min(s0[1]+(9.6 if which == 'far' else 10.4)-('gait' in p)*max(0, g if which == 'far' else -g)*.7, 57))      # 垂着的手离开身子，腰和胳膊之间露一条背景
        if q == 'jar': q = (J[0]+(18.6 if which == 'far' else .8), J[1]+13.6) if J[1] < 16 else (J[0]+(15 if which == 'far' else 2.4), J[1]+(15.4 if which == 'far' else 12))      # 顶着时托两边，端在身前时一手抄底一手扶腰
        if q == '罐底': q = (J[0]+3.4, J[1]+16.4)                                                             # 飞碟来了：一只手从底下托着，一只手够上去扶住罐口
        if q == '罐口': q = (J[0]+15, J[1]+4.6)
        return s0, (q[0], min(q[1], 60.4))
    def armof(which):
        s = ly(); a, q = hand(which); d = np.hypot(q[0]-a[0], q[1]-a[1]); up = q[1] < a[1]-10; hang = p[which] == 'hang'; m = bend(a, q, 13 if hang else max(17, d*(1.16 if p[which] == '罐口' else 1.3)), (-1 if which == 'near' else 1) if up else (1 if which == 'near' else -1) if hang else 1); R = TWIG if which == 'near' else TWIG[:4]
        if not up and not hang and m[1] < min(a[1], q[1])+1.5: m[1] = min(a[1], q[1])+1.5
        A, M, Q = (np.array(z, float) for z in (a, m, q)); u = (Q-M)/max(np.hypot(*(Q-M)), .1); g_ = lambda z, r: f'{z[0]:.2f},{z[1]:.2f},{r}'; R = DRIFT[:5] if which == 'near' else DRIFT[:4]
        lm(s, ' '.join((g_(A, 3), g_((A+M)/2, 2.5), g_(M, 1.9))), R, 4, sh=WOOD[1]); lm(s, ' '.join((g_(M, 2.3), g_(M+(Q-M)*.36, 2.2), g_(M+(Q-M)*.84, 1.2), g_(Q, 1.3))), R, 3, sh=R[0])                                                    # 浮木胳膊：肩头圆，肘是个树节，小臂先鼓再收，腕子最细
        s.line(s.a, f'{M[0]-1.4},{M[1]-1} {M[0]},{M[1]-1.8} {M[0]+1.4},{M[1]-1}', R[-1]); s.px(int(round(M[0])), int(round(M[1])), 'a', {'a': R[0]}); x, y = q; f = 1 if q[0] >= a[0] else -1; v(s, f'{x-1.6},{y+.2} {x-.4},{y-1.8} {x+1.6},{y-1} {x+1.8},{y+1.2} {x},{y+2} {x-1.4},{y+1.6}', R[1:], 2, sh=R[0])      # 巴掌
        for ex, ey in (((-1.6, 3), (.4, 3.8), (2.2, 2.8)) if hang else ((3.4*f, -1.4), (3.8*f, .6), (2*f, 2.4))): lm(s, f'{x+ex*.3},{y+ey*.3},1.1 {x+ex*.7},{y+ey*.65},.9 {x+ex},{y+ey},.6', R[1:] if abs(ey) < 1 or ex == .4 else R[:-1], 2)      # 三根枝梢当手指，中间那根亮
        if which == 'far': lm(s, f'{m[0]},{m[1]},.8 {m[0]+2.4},{m[1]-2.6},1.4 {m[0]+4.4+p["leaf"]*.6},{m[1]-3.2},.6', MOSSY, 2)                                                               # 胳膊弯上冒的一片小叶
        return s
    L.append(armof('far')); s = ly(); f0, f1 = p['feet']
    for i, (fx, up) in enumerate((p.get('rear') or (((f0[0]+f1[0])/2-7+(f1[0]-f0[0])*.2), 0), f0, f1)):                      # 三条根：后头那条拖着，前头两条轮着迈
        R = DRIFT[:4] if i < 2 else DRIFT[:5]; a = (hx+(-4.6, -1.6, 3.4)[i], min(hy+6, 58)); q = (fx, 62-up); e = (-1, 1, 1)[i]; k = ((a[0]+q[0])/2+(-1.4, 1.2, 2)[i], (a[1]+q[1])/2-.2)
        lm(s, f'{a[0]},{a[1]},3.6 {k[0]},{k[1]},2.7', R, 4, sh=WOOD[1]); lm(s, f'{k[0]},{k[1]},2.5 {(k[0]+q[0])/2-.2},{(k[1]+q[1])/2},1.9 {q[0]},{q[1]},1.5', R, 3); s.line(s.a, f'{k[0]-1},{k[1]-1.4} {k[0]+1.2},{k[1]-1}', R[-1])                       # 膝上一个节，过了节收细
        v(s, f'{fx-1.6},{63.4-up}! {fx-1.2*e},{61.4-up} {fx+2*e},{61-up} {fx+5.4*e},{62.6-up} {fx+5.6*e},{63.4-up}!', R[1:], 2, sh=R[0])
    H = lm(s, T, WOOD, 9); c, nn = spine(T); N = len(c)-1; at = lambda t, o: (c[int(t*N), 0]+nn[int(t*N), 0]*c[int(t*N), 2]*o, c[int(t*N), 1]+nn[int(t*N), 1]*c[int(t*N), 2]*o)
    P_ = lambda t, o: '%.2f,%.2f' % at(t, o)
    for o, k, a, b, z in ((-.5, 1, .02, .4, .12), (.1, 2, .0, .4, .14), (.6, 4, .06, .4, .06)): s.line(H, ' '.join(P_(t, o+z*np.sin(t*9)) for t in np.linspace(a, b, 7)), WOOD[k])                                                                    # 拧着的木纹，顺着腰收
    ck = p.get('crack', 0)*.9
    if ck > .1: s.cut(H, ' '.join(P_(t, o) for t, o in ((.2-ck*.02, .34), (.31, -.2-ck*.2), (.41+ck*.03, .3), (.31, .78+ck*.06))), WOOD[4])      # 缝撑开的时候，里头的白茬露一圈
    s.cut(H, ' '.join(P_(t, o) for t, o in ((.25-ck*.05, .3), (.31, .05-ck*.18), (.35+ck*.06, .35), (.3, .62+ck*.08))), TWIG[0]); s.cut(H, ' '.join(P_(t, o) for t, o in ((.16, -1.05), (.24, -.6), (.34, -.7), (.36, -1.05))), MOSSY[1])                                          # 肚子上一个树疤，背阴一面长着苔
    # 围在胯上的旧布：腰上勒着一道绳，布从绳子底下鼓出来，往下坠，褶子上窄下宽，下摆一高一低，慢半拍
    lie = float(np.clip((nx-hx-3)/6, 0, 1)); a, b = at(.2, -1.08), at(.2, 1.08); b = (b[0], b[1]*(1-lie*.6)+(a[1]+3)*lie*.6); mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2; g0 = min(hy+8.4, 61.4); g1 = min(hy+5.6, 60.6)
    K = v(s, f'{a[0]},{a[1]} {mx},{my+.6} {b[0]},{b[1]} {b[0]+1.8-w*.2},{(b[1]*2+g1)/3} {hx+8.4-w*.7},{g1-2} {hx+8-w*.9},{g1} {hx+4.6-w},{g1+1.4} {hx+2-w},{g1+.6} {hx-1.6-w},{g0} {hx-5-w},{g0-.6} {hx-9-w*1.1},{g0-2.4} {hx-8.8-w*.7},{(a[1]+g0*2)/3-.6} {hx-7-w*.3},{(a[1]*2+g0)/3}', WRAP[1:], 7, sh=WOOD[0])
    for z in (-4.2, 2.4): t0 = mx+z*.45; s.cut(K, f'{t0-.3},{my+1.4} {t0+.5},{my+1.4} {hx+z*1.2+.6-w*.6},{hy+4} {hx+z*1.3+1.4-w},{g0+1} {hx+z*1.3-1.6-w},{g0+1} {hx+z*1.2-.8-w*.6},{hy+4}', WRAP[1]); s.cut(K, f'{t0+.8},{my+1.4} {t0+1.8},{my+1.4} {hx+z*1.2+3-w*.6},{hy+3} {hx+z*1.3+4-w},{g0-2.4} {hx+z*1.3+1.8-w},{g0-2} {hx+z*1.2+1.2-w*.6},{hy+3}', WRAP[4])      # 两道褶，从绳子底下散开
    s.line(K, f'{hx-9-w*1.1},{g0-2.8} {hx-5-w},{g0-1} {hx-1.6-w},{g0-.6} {hx+2-w},{g1+.2} {hx+4.6-w},{g1+.8} {hx+8-w*.9},{g1-.6}', WRAP[1]); v(s, f'{a[0]-.6},{a[1]-1} {mx},{my-.2} {b[0]+.6},{b[1]-1} {b[0]+.6},{b[1]+1} {mx},{my+1.6} {a[0]-.6},{a[1]+1}', STRAW, 2, sh=WRAP[0])
    # 披巾：厚布压在两边肩膀上，领口卷一圈，胸前打一个结，褶子从结那儿散开；背后拖一条，慢半拍
    tx, ty = nx-6.4, ny+3; K = v(s, f'{tx-2},{ty} {tx+2},{ty+.4} {tx+1-w*.5},{ty+4.4} {tx+.8-w*1.2},{ty+7}! {tx-1-w*1.3},{ty+6.4} {tx-2.8-w*1.2},{ty+7.6}! {tx-2.6-w*.5},{ty+4}', DSHA[:4], 3, sh=WOOD[0]); s.line(K, f'{tx-.4},{ty+1} {tx-.8-w*1.1},{ty+6.6}', DSHA[0])
    K = v(s, f'{nx-5.4},{ny-1.6} {nx},{ny+1} {nx+5.8},{ny-1.4} {nx+8.4},{ny+1.6} {nx+8.8},{ny+4} {nx+5},{ny+4.6} {nx+2.4},{ny+6.4} {nx-1.6},{ny+4.8} {nx-8.4},{ny+5.6} {nx-9},{ny+2.4} {nx-7.6},{ny-.4}', DSHA, 5, sh=WOOD[0])
    for z in (f'{nx+1.6},{ny+2.4} {nx-3.4},{ny+3} {nx-6.6},{ny+5}', f'{nx+3.4},{ny+2.4} {nx+6},{ny+2.8} {nx+7.4},{ny+4}'): s.line(K, z, DSHA[1])
    s.line(K, f'{nx-8.4},{ny+4.8} {nx-1.6},{ny+4} {nx+2.4},{ny+5.6} {nx+5},{ny+3.8} {nx+8.6},{ny+3.2}', DSHA[0])
    C_ = v(s, f'{nx-6},{ny-1.4} {nx-3},{ny-2.6} {nx+3},{ny-2.4} {nx+6.4},{ny-1.4} {nx+5.4},{ny+1.4} {nx+.6},{ny+3} {nx-5},{ny+1.6}', DSHA[1:], 3, sh=DSHA[0]); s.line(C_, f'{nx-4.6},{ny+.8} {nx},{ny+1.8} {nx+4.8},{ny+.6}', DSHA[1])
    v(s, f'{nx+.8},{ny+2} {nx+3},{ny+1.4} {nx+4},{ny+3.4} {nx+2.4},{ny+5} {nx+.6},{ny+4}', DSHA[2:], 2, sh=DSHA[0]); L.append(s)
    # 脸：木头上长出来的。眉棱是一道翻起来的树皮，眼窝陷进去，腮上两块橙色的地衣，嘴是一道裂
    h = ly(); h.a |= s.a & (np.mgrid[0:68, 0:80][0] < Y+7) & H; h.rgb[h.a] = s.rgb[h.a]; F = h.a.copy()
    C = lambda z, c: h.cut(F, ' '.join('%.2f,%.2f' % (X+float(a), Y+float(b)) for a, b in (t.split(',') for t in z.split())), c); N_ = lambda z, c: h.line(F, ' '.join('%.2f,%.2f' % (X+float(a), Y+float(b)) for a, b in (t.split(',') for t in z.split())), c)
    h.vol(F, BRK, round_=6); C('-4.4,-7.4 -1,-8.6 3,-8.4 6.8,-7 8.4,-3 8.2,2 6.6,5.6 2,7.4 -2.6,6.4 -4.6,3.4 -4,.4 -5,-3', WOOD[3]); C('-3.4,-6.8 0,-8 4,-7.6 6,-5 3,-4.4 -2.4,-4', WOOD[4]); N_('-4.8,-7 -5.2,-3 -4.4,.4 -5,3.4 -3,6.4', BRK[4])      # 剥开的边翻起来一道
    if ck > .15:                                                                                 # 落脚那一震，脸旁边那条没剥干净的树皮张开一道缝，底下那头翘得多；抬脚又贴回去
        o_ = ck*2.1; C(f'-5.4,-5.6 -4.8,-5 -4.4,0 -4.8,5.6 {-6.6-o_*.6:.2f},6 {-6.4-o_*.4:.2f},0', BRK[0])
        lm(h, f'{X-6.8:.2f},{Y-6:.2f},.9 {X-7.2-o_*.45:.2f},{Y-.4:.2f},1.2 {X-6.8-o_:.2f},{Y+5.4:.2f},1', BRK[1:], 1); h.line(h.a, f'{X-7.6-o_*.45:.2f},{Y-2:.2f} {X-7.6-o_:.2f},{Y+4.6:.2f}', BRK[-1])
    C('-1.4,-8 1.4,-8.4 2,-5.4 1.4,-3.6 -.6,-3.6 -1.8,-5.4', WOOD[4]); N_('3.4,-8 3,-5.8 4,-4.2', WOOD[3]); N_('-7,-6 -6.4,-1 -7,4', BRK[0])                  # 顺着额头往下的木纹，到眉棱那儿分开
    C('-3.6,-2.6 1,-2.4 7,-2.6 7,1.2 2.6,.8 -3.4,1.2', WOOD[2]); C('-4.4,-2.6 -2.6,-4 .4,-3.6 1.2,-2.6 3.4,-3.8 7,-3.4 7,-2.6 1.4,-2.2 -3.6,-2.2', WOOD[5])                                               # 浅眼窝，上头翻起来的一道树皮接着光
    C('-5,1.4 -2.4,1 -1,2.6 -1.8,5 -4.6,4.8', WOOD[4]); C('-4.6,1.4 -2.2,1.4 -2,3.6 -4.4,3.8', LICH[1]); C('-4.4,1.4 -3,1.4 -3,2.4 -4.4,2.4', LICH[2]); C('5.4,1.6 7,1.4 7,3.4 5.6,3.2', LICH[1])        # 近的那边腮鼓着，两块橙色地衣
    N_('-.6,6.4 2.4,7 5,6.2', WOOD[2])
    x, y = int(round(X)), int(round(Y)); W, D = '#f0e2c6', '#2a1a18'; e = p['eyes']; K_ = {'w': W, 'd': D, 'k': WOOD[1], 'm': '#5a3f38', 'l': WOOD[4]}
    h.px(x+1, y-1, '.a./aab/aab/cdb', {'a': '#f2dfc4', 'b': WOOD[3], 'c': WOOD[2], 'd': WOOD[1]})      # 一个圆树节当鼻子：左边接着光，右边和底下沉下去
    for i in (x-2, x+4):                                                                          # 上眼皮压一道，比原来多一格厚
        g = p['gaze'] > 0; r = {'o': 'kk/ww/wd/wd' if g else 'kk/ww/dw/dw', '-': '../../mm/ll', 'u': 'kk/wd/ww/ll', 's': '../kk/wd/ll', '>': None, '^': None}[e]
        if r: h.px(i, y-3, r, K_)
        if e == '>': h.px(i, y-2, 'd./.d/d.' if i < x else '.d/d./.d', {'d': D})
        if e == '^': h.px(i, y-2, '.d./d.d', {'d': D})
    if p['mouth'] == 1: h.px(x+1, y+4, 'ddd/.d.', {'d': '#5a2c26'})
    elif p['mouth'] == 2: h.px(x, y+4, '.dd./d..d', {'d': '#5a3a30'})
    elif p['mouth'] == 3: h.px(x, y+5, 'ddddd', {'d': '#5a3a30'})
    else: h.px(x, y+4, 'd...d/.ddd.', {'d': '#5a3a30'})
    f = p['leaf']; top = Y-9.4
    if J is None or f:
        for q in ((-1, .9, 3.4), (1, 1., 4.2)):
            a, r_, l = q; b = l*(1.5+.35*f); lm(h, f'{X-1+a},{top+1},1 {X-1+a*2.6},{top-b*.7},1.9 {X-1+a*(5.2-f*.8)+f},{top-b*.95+abs(f)*.4},.8', SPROUT, 2); h.line(h.a, f'{X-1+a},{top} {X-1+a*3.6+f*.6},{top-b*.8}', SPROUT[0])
    if p['turn']: t = int(round(X*2)); src = np.clip(t-np.arange(80), 0, 79); h.a = h.a[:, src]; h.rgb = h.rgb[:, src]
    v(h, f'{X-7},{top+2.6} {X-6},{top} {X-.4},{top-.8} {X+5.4},{top} {X+6.4},{top+2.6} {X-.4},{top+4}', STRAW, 2, sh=WOOD[1]); h.line(h.a, f'{X-5.4},{top+2.4} {X-.4},{top+3} {X+5},{top+2.2}', STRAW[0]); L.append(h)
    if J: L.append(('贴', J, jar()))
    if p['near'] != 'no': L.append(armof('near'))
    s = ly(); m = v(s, f'{nx-9.4},{ny+3.8} {nx-8.4},{ny+.2} {nx-5.4},{ny-1} {nx-2.8},{ny+.8} {nx-3},{ny+3.6} {nx-5.8},{ny+5.4} {nx-8.8},{ny+5.4}', DSHA, 3, sh=WOOD[0]); s.line(m, f'{nx-8.4},{ny+4.6} {nx-5.8},{ny+4.6} {nx-3.4},{ny+3}', DSHA[1]); L.append(s)          # 披巾搭在胳膊根上
    return L
def W8(i):
    """走：踩着地的脚每格往后退 1.6，后头那条根也自己迈，不在地上拖。落脚后一格沉到底，腰和肩是一根整木头，一起沉、一起歪，中间不弯；头晚半格才坐下去，罐子和围巾再晚。踩实那一下，肚子上那道树皮缝撑开，抬脚又合上"""
    st = 6.4; o = []
    for fx, off, up in ((33.4, .5, 2.8), (37, 0, 2.8), (27.6, .7, 1.8)):
        t = (i/8+off) % 1
        if t < .5: o.append((fx+st/2-st*t*2, 0))
        else: u = t*2-1; o.append((fx-st/2+st*(u*u*(3-2*u)), up*np.sin(np.pi*u)))
    d = lambda k: (1+np.cos((i-1-k)/4*2*np.pi))/2; r = np.sin((i-1)/8*2*np.pi)
    return dict(feet=tuple(o[:2]), rear=o[2], hip=(34.4+r*1.1, 49.2+2.7*d(0)), neck=(35.8+r*2.2, 37.6+2.7*d(0)), nod=(2.2*(np.sin((i-1.9)/8*2*np.pi)-r)*.8, 2.7*(d(.6)-d(0))), crack=d(.3), skirt=3.2*np.sin((i-2.2)/8*2*np.pi)+.8*d(1.6), gait=(-3.2*np.sin((i+1.6)/8*2*np.pi)+.8, 3.*np.sin((i+1.6)/8*2*np.pi)), jy=1.8*(d(1.5)-d(.6)))
HEAD = dict(jar='head')
DING = [dict(HEAD), dict(HEAD, hip=(34.4, 50.6), neck=(35.6, 39.2)), dict(HEAD, neck=(37.6, 39), eyes='s'), dict(HEAD, neck=(38, 39.6), eyes='-', skirt=.6), dict(HEAD, turn=1, neck=(34.8, 38.4), skirt=-.6),
        dict(HEAD, near=(45, 47.6), neck=(36.4, 38.6), mouth=1), dict(HEAD, near=(48.6, 46), neck=(37.2, 39), mouth=2), dict(HEAD, near=(42.6, 42.6), eyes='s', mouth=1), dict(HEAD, near=(44.4, 46), neck=(34.8, 38.6), eyes='-', mouth=2), dict(HEAD, near=(44, 47), turn=1, neck=(34.6, 38.6), eyes='-'), dict(HEAD, near=(48, 47.6), neck=(38.6, 39.6), mouth=1)]+[dict(W8(i), **HEAD) for i in range(8)]
G = 47                                                                       # 罐子搁在地上时最上一行：64-17
DING += [ # put 19～28。0.6 秒起罐子归代码画（pickings.gd 的 _down），所以从 25 起这张图里没有罐子
    # 扶住 → 端离头顶，腿先弯 → 过脸，重量在身前，人往后仰着顶 → 端到肚子，腰弯下去 → 快挨地，咬着牙 → 差一格
    dict(HEAD, near='jar', far='jar', hip=(34, 51), neck=(35.4, 39.6), eyes='u'), dict(jar=(31, 13), near='jar', far='jar', hip=(33, 53), neck=(34.4, 42.6), eyes='u', leaf=-1, mouth=2), dict(jar=(41, 25), near='jar', far='jar', hip=(32.4, 54.6), neck=(31.4, 43.4), nod=(-1, 0), eyes='o', leaf=2, mouth=2, skirt=1), dict(jar=(42, 36), near='jar', far='jar', hip=(29.6, 55.4), neck=(33.6, 44), eyes='s', leaf=1, mouth=2, skirt=1.4),
    dict(jar=(41, 43), near='jar', far='jar', hip=(28.4, 55.4), neck=(37, 45), nod=(1, .6), eyes='>', leaf=-1, mouth=2, skirt=1.6), dict(jar=(40, G-1), near='jar', far='jar', hip=(28, 55.4), neck=(38.4, 45.6), nod=(1.4, .8), eyes='>', leaf=-1, mouth=2, skirt=1.2),
    # 25 着地，身子跟着一沉，手还没松 → 26 松手，喘一口 → 27 撑着膝盖起来 → 28 直起来捶腰
    dict(near=(42.6, 59), far=(56, 57), hip=(28, 56), neck=(38.4, 46.8), nod=(1.4, 1.2), eyes='-', leaf=1.6, mouth=2, skirt=-.6), dict(near=(38, 55), far=(45, 53.6), hip=(28.4, 55.4), neck=(37.6, 45), nod=(1, .4), eyes='s', mouth=1, leaf=.4), dict(near=(38.4, 54), far=(42.6, 52.6), hip=(30.6, 53.4), neck=(36.8, 41.8), eyes='-', mouth=1, leaf=1, skirt=.8), dict(near=(29.4, 48.6), hip=(36.4, 50), neck=(33.6, 38.6), nod=(-1, -.4), eyes='^', mouth=1, leaf=-.8, skirt=-.8, bow=2.4),
    # 29：抱住了，往上一挣，还没起来（pick 用）
    dict(near=(42.6, 59), far=(56, 57), hip=(29, 54.6), neck=(37.6, 46), nod=(1, .6), eyes='>', leaf=-1.4, mouth=2, skirt=.8),
    # idle_bare 30～33，walk_bare 34～41
    dict(mouth=3), dict(hip=(34.4, 50.6), neck=(35.6, 39.2), mouth=3, eyes='s', leaf=.6), dict(neck=(36, 38.8), eyes='-', leaf=-.4), dict(near=(38.6, 34.4), neck=(35, 38.6), turn=1, eyes='s', leaf=-1)]+[dict(W8(i), eyes='s', mouth=3, leaf=(1, .4, -.8, -.4, 1, .4, -.8, -.4)[i]) for i in range(8)]+[
    # 42 43 累了：眼皮耷下来，嘴平着，身子往下塌一截
    dict(hip=(34.4, 51), neck=(35.2, 40), eyes='s', mouth=3, leaf=1.2), dict(hip=(34.2, 51.4), neck=(35.6, 41.2), nod=(.6, .4), eyes='-', mouth=3, leaf=1.6, skirt=.3)]
# ═════ 脆哥：一只蹲在凳子上的蛤蟆，头和身子是一大团，没有脖子。鼓起腮帮子往菜上喷水是他的绝活。头上搭一片大菜叶遮太阳，叶边慢半拍才跟着晃
TOAD = ramp(68, .074, [.38, .47, .56, .65, .74, .82], 22); SPOT = ramp(32, .110, [.38, .46, .54, .61], 14); PALE = ramp(78, .046, [.52, .61, .70, .78, .85], 14); LEAF = ramp(126, .078, [.36, .45, .54, .63, .72], -22); VEST = ramp(350, .040, [.34, .42, .50, .58, .66], 18); BOWL = ramp(44, .050, [.36, .46, .56, .66]); WET = ['#e8dcc8', '#fbf0dc']
def cui(p=None):
    p = {**dict(head=(39, 35), lean=0, puff=0, eyes='o', gaze=1, mouth=0, leaf=0, near=((36, 50.4), (45, 45)), far=((45, 50), (51, 44.6)), item='leaf', bite=0, spray=0, turn=0, blink=0), **(p or {})}
    X, Y = p['head']; f = p['leaf']; u = p['puff']; L = []; ly = lambda: S(80, 68); tr = p['turn']; flip = tr == 2; tr = tr % 2; face = (1, .1, -.8)[tr]
    def hand(s, x, y, R):                                                                              # 四个圆指头肚
        v(s, f'{x-2.2},{y-1.6} {x+1},{y-2.4} {x+2.8},{y-.4} {x+1.6},{y+2} {x-1.8},{y+1.8}', R, 3)
        for ex, ey in ((2, -3), (4, -.8), (3.2, 2)): lm(s, f'{x},{y},.9 {x+ex*.7},{y+ey*.7},.8 {x+ex},{y+ey},1.6', R[1:], 2)
    def item():
        s = ly(); x, y = p['far'][1] if p['item'] == 'bowl2' else p['near'][1]
        if p['item'] == 'leaf':
            b = p['bite']; m = v(s, f'{x},{y+1} {x+1.6},{y-3} {x+5.4-b},{y-6+b} {x+9-b*2},{y-5+b} {x+9.4-b*2},{y-1.6} {x+6-b},{y+1.6} {x+2},{y+2}', LEAF, 4); s.line(m, f'{x},{y+.6} {x+4},{y-2} {x+8-b*2},{y-3.4+b*.5}', LEAF[4]); s.line(m, f'{x+4},{y-2} {x+5},{y-5}', LEAF[1])
        else: y -= 1.6; x += 1; m = v(s, f'{x-3.8},{y-6.2}! {x+7.2},{y-6.2}! {x+6.8},{y-3.4} {x+4.6},{y-.4} {x+3.2},{y+1.8}! {x+.2},{y+1.8}! {x-1.4},{y-.4} {x-3.4},{y-3.4}', BOWL, 4); s.line(m, f'{x-3},{y-5.6} {x+6.6},{y-5.6}', WET[0]); s.line(m, f'{x-2.8},{y-4.4} {x+6.4},{y-4.4}', BOWL[3]); s.line(m, f'{x-1.6},{y-1.6} {x+4.8},{y-1.6}', BOWL[0])
        return s
    s = ly()                                                                                            # 远手、远腿在后头
    arm(s, f'41,{Y+10.6},3 {p["far"][0][0]},{p["far"][0][1]},2.5 {p["far"][1][0]},{p["far"][1][1]},1.9', TOAD[:4], 4); hand(s, *p['far'][1], TOAD[:4])
    lm(s, '36,52,4.6 47.6,45.4,3.2 45.4,53,2.6 42,60.4,2.2', TOAD[:4], 4); v(s, '41,63.4! 40.6,61 43,59.6 48,61 54,62 55,63.4!', TOAD[:4], 3); L.append(s)
    s = ly(); b = p['lean']
    M = v(s, f'25.4,53 {25.6+b*.4},47 {27.4+b*.8},40 {31+b},{Y+1} {40+b},{Y+1} {44.6+b},{Y+7} {44.4+b*.6},45 44.6,51 40,54.6 31,55 27,54.8', TOAD, 11, bias=.02)
    s.cut(M, f'{41+b},{Y+7} {46+b},{Y+9} 48,46 46.6,52 41.4,54 39.6,48', PALE[1]); s.cut(M, f'{43+b},{Y+8} {46.4+b},{Y+10} 47.6,46 45.6,50 43,48', PALE[2])
    for a_ in ((27.6, 44.4), (30, 40.4), (26.8, 49)): s.cut(M, ' '.join(f'{a_[0]+b*.6+x},{a_[1]+y}' for x, y in ((-1.8, .2), (0, -1.7), (1.9, -.2), (.3, 1.8))), SPOT[1])     # 背上几块红斑
    K = v(s, f'{25+b*.4},45 {28+b},38.6 {33+b},{Y+3} {38+b},{Y+7} {40.6+b*.8},43 40,49 41.4,53.6! 36,54 31,52.6 26,54! 24.4,50', VEST, 8, sh=TOAD[0])                                                # 洗旧的小坎肩，敞着怀
    s.line(K, f'{30+b},41 28.6,47 27.6,53', VEST[0]); s.line(K, f'{34+b},42 33.6,48 35,53', VEST[1]); s.line(K, f'{31.6+b},41 30.4,47 30,52', VEST[4]); s.line(K, f'{38+b},{Y+7.4} {40+b*.8},43 39.4,49 40.6,53', VEST[4]); s.cut(K, '35.4,46.4 38.6,46 39,49.6 35.8,50', LEAF[1]); s.line(K, '35.4,46.4 38.6,46', VEST[4])                         # 口袋里塞着一截菜
    lm(s, '30.6,51,5.6 42.6,45.6,3.8 40.6,53,3 36.4,60,2.4', TOAD, 6, sh=TOAD[0]); s.line(s.a, '34,46.6 39,43.6 42.4,42.8', TOAD[4]); s.cut(s.a, '33,50 35,47.8 37.4,48.6 36.6,51 34.4,51.8', SPOT[2]); s.cut(s.a, '38.8,47.4 40.4,45.8 42,46.4 41.2,48.4', SPOT[3]); s.cut(s.a, '38,55 39.8,53.6 40.2,55.4 38.8,56.8', SPOT[1]); s.line(s.a, '37.4,51.4 39,53 37.6,56.4', TOAD[0])      # 近腿：蛙腿，大腿往上折，膝盖顶到胳膊肘边上，小腿折回来
    F = v(s, '34.4,63.4! 34,60.8 37,59 41,60.6 44,61.6 45,63.4!', TOAD, 3); [lm(s, f'{x0},61.6,1.1 {x1-2},62.2,.9 {x1},62,1.6', TOAD[1:], 2, sh=TOAD[0]) for x0, x1 in ((41, 51.4), (39, 46.4))]; L.append(s)
    # 头：宽嘴，喉咙是浅的，两只眼睛鼓在头顶上
    h = ly(); w = 10.4; g = u*3.4; k = face
    for ex in ((-2.4 if tr else -1.4), (6 if tr else 6.6)): v(h, f'{X+ex-3.8},{Y-5} {X+ex-3.4},{Y-9.4} {X+ex+.4},{Y-11} {X+ex+4},{Y-9} {X+ex+4},{Y-4.6}', TOAD[1:], 5, sh=TOAD[0])
    H = v(h, f'{X-10-g*.4},{Y+1} {X-8},{Y-4.6} {X-2},{Y-7} {X+5},{Y-6.8} {X+10},{Y-3.6} {X+11.4},{Y+.6} {X+9+g*.3},{Y+5+g*.5} {X+3},{Y+8+g*.8} {X-5},{Y+7.6+g*.8} {X-9.4-g*.5},{Y+5}', TOAD, 9, bias=.03)
    T_ = v(h, f'{X-7+k*2},{Y+3.4} {X},{Y+2.6} {X+7+k*2},{Y+1.8} {X+9+g*.4},{Y+4+g*.4} {X+5},{Y+7.4+g} {X-1},{Y+8+g} {X-6-g*.2},{Y+6.4+g*.5}', PALE, 5, bias=-.03); s.cast(h.a, VEST[0], 0, 1)
    if u:                                                                                             # 腮帮子：一只大球，绷得发亮
        cx, cy, R_ = X+.4+k*1.4, Y+3.6, 4+u*3; m = v(h, f'{cx-R_},{cy} {cx-R_*.7},{cy-R_*.72} {cx},{cy-R_*.95} {cx+R_*.75},{cy-R_*.7} {cx+R_},{cy} {cx+R_*.7},{cy+R_*.75} {cx},{cy+R_} {cx-R_*.7},{cy+R_*.72}', PALE, 6, bias=.02, sh=TOAD[1]); h.cut(m, f'{cx+R_*.2},{cy-R_*.62} {cx+R_*.6},{cy-R_*.4} {cx+R_*.5},{cy-R_*.05} {cx+R_*.16},{cy-R_*.3}', '#fbeacb')
    q = p['mouth']; mx = X+k*2.4; D = '#4a2620'
    if tr == 2: mx = X-2.4
    if q == 0: h.line(H, f'{mx-7.6},{Y+1.6} {mx-5.6},{Y+3.2} {mx},{Y+3.4} {mx+5.4},{Y+2.4} {mx+7.4},{Y+.4}', D)
    elif q == 1: h.cut(H, f'{mx-3},{Y+2} {mx+7.6},{Y-.4} {mx+8.4},{Y+2.6} {mx+3},{Y+5.8} {mx-2},{Y+4.6}', D); h.cut(H, f'{mx+1},{Y+3.6} {mx+6},{Y+2.4} {mx+4},{Y+5}', '#b0605a')
    elif q == 2: h.line(H, f'{mx+6.6},{Y-.6} {mx+8.6},{Y}', D); h.line(H, f'{mx+7},{Y+1.4} {mx+8.6},{Y+1}', D)                                                                                      # 嘴噘着
    elif q == 3: h.line(H, f'{mx-6.6},{Y+3} {mx-2},{Y+2.4} {mx+2},{Y+3.4} {mx+7},{Y+1.6}', D)                                                                                                        # 嚼
    h.px(round(X+7.4*k+(0 if tr < 2 else 1)), round(Y-3), 'd', {'d': TOAD[0]})
    for a_, z_ in (((-7.4, -.6), 1.2), ((2, -4.2), 1), ((8.6, -1.4), .7)): h.cut(H, ' '.join(f'{X+a_[0]+x*z_},{Y+a_[1]+y*z_}' for x, y in ((-1.7, .2), (-.2, -1.5), (1.8, -.2), (.4, 1.5))), SPOT[2])
    W, e = '#f8e6b4', p['eyes']
    for i, ex in enumerate(((-2.4 if tr else -1.4), (6 if tr else 6.6))):
        x, y = int(round(X+ex-1)), int(round(Y-8)); z = {'w': W, 'd': '#241412', 'g': '#d08a34', 't': TOAD[1]}; a_ = p['gaze'] if not tr else (0 if tr == 1 else -1)
        if e == 'o': h.px(x-1, y, {1: 'tttt/wgdd/wgdd', 0: 'tttt/gddg/gddg', -1: 'tttt/ddgw/ddgw'}[a_], z)
        elif e == 's': h.px(x-1, y, {1: 'tttt/tttt/wgdd', 0: 'tttt/tttt/gddg', -1: 'tttt/tttt/ddgw'}[a_], z)
        elif e == '-': h.px(x-1, y+1, 'dddd', z)
        elif e == '>': h.px(x-1, y, 'dd../..dd/dd..' if i == 0 else '..dd/dd../..dd', z)
        elif e == '^': h.px(x-1, y, '.dd./d..d', z)
        elif e == 'O': h.px(x-1, y-1, 'wwww/wddw/wddw/wwww', z)
    L.append(h)
    # 菜叶帽子：一整片，中间一根粗筋，叶边打着卷，盖在两只眼睛后头
    if tr: X -= 2.6; Y -= 1.4
    c = ly(); g_ = p.get('hood', 0); k_ = p.get('peep', 0)
    if g_:                                                                                            # 两手拽着叶边往下拉：叶子兜住整个头，边上垂下来几个尖
        U = Y+g_*4-4; lf = v(c, f'{X-13.6},{U+3} {X-13},{U-4} {X-8},{U-10} {X-1},{U-13} {X+6},{U-12.4} {X+12},{U-8-k_*1.5} {X+15.4},{U-1-k_*2.2} {X+14.6+k_*.6},{U+4-k_*2.8} {X+11},{U+7.4-k_*4} {X+7.4},{U+4.6-k_*3} {X+3},{U+8.6-k_*3} {X-2},{U+5.4-k_} {X-6},{U+9} {X-9.6},{U+5} {X-13},{U+8.4}', LEAF, 7, bias=.02)
        c.line(lf, f'{X-9},{U+4} {X-6},{U-5} {X},{U-10} {X+7},{U-8.4-k_*.6} {X+12},{U-1-k_}', LEAF[4])
        for a_ in ((-7.6, -2, -12, -1.4), (-6, -5, -9, -9), (-2.6, -8.6, -3.4, 1.4), (4, -9.2, 6.4, -1), (9.4, -5, 8.6, 3), (3, -10, 5.4, -11.8)): c.line(lf, f'{X+a_[0]},{U+a_[1]-k_*(a_[0] > 0)} {X+(a_[0]+a_[2])/2+.8},{U+(a_[1]+a_[3])/2-k_*(a_[0] > 0)} {X+a_[2]},{U+a_[3]-k_*3*(a_[0] > 0)}', LEAF[1])
    else: lf = v(c, f'{X-13-f*1.2},{Y-3+f*1.8} {X-11.4-f*.4},{Y-8+f*.6} {X-6},{Y-12.6} {X},{Y-14.4-abs(f)*.3} {X+6},{Y-13.4} {X+10+f*.5},{Y-11.4+f*.7} {X+13+f},{Y-8.4+f*1.8} {X+11},{Y-7.8+f*1.4} {X+8.4},{Y-9.4+f*.4} {X+5},{Y-10} {X},{Y-9.4} {X-5},{Y-7.4} {X-8.4},{Y-4.6+f*.6} {X-10.4-f*.6},{Y-1.8+f*1.6}', LEAF, 6, bias=.02)
    g_ or c.line(lf, f'{X-11.6-f*.6},{Y-4.4+f} {X-6},{Y-9.8} {X},{Y-12} {X+6},{Y-11.8} {X+11.4+f*.6},{Y-9.4+f}', LEAF[4])
    for a_ in () if g_ else ((-6, -10, -8.4, -11), (0, -12, -1.6, -14), (0, -12, 2, -10), (5, -11.8, 5.4, -13.4), (-6, -9.8, -5, -7.6)): c.line(lf, f'{X+a_[0]},{Y+a_[1]} {X+a_[2]},{Y+a_[3]}', LEAF[1])
    if tr: X += 2.6; Y += 1.4
    h.cast(c.a, TOAD[1], 0, 1); L.append(c)
    if flip:
        for z in (h, c): t = int(round(X*2)); src = np.clip(t-np.arange(80), 0, 79); z.a = z.a[:, src]; z.rgb = z.rgb[:, src]
    if p['item']: I_ = item()
    if p['item'] and p['item'] != 'bowl2': L.append(I_)
    if g_: s = ly(); arm(s, f'42,{Y+10.6},2.8 {p["far"][0][0]},{p["far"][0][1]},2.4 {p["far"][1][0]},{p["far"][1][1]},1.9', TOAD[:5], 4, sh=TOAD[0]); hand(s, *p['far'][1], TOAD[:5]); L.append(s)
    s = ly(); arm(s, f'34,{Y+11.4},3 {p["near"][0][0]},{p["near"][0][1]},2.6 {p["near"][1][0]},{p["near"][1][1]},2', TOAD, 5, sh=VEST[0]); hand(s, *p['near'][1], TOAD); L.append(s)
    if p['spray']:                                                                                    # 一口水：近嘴是一股，出去散成一团，边上毛的
        z = ly(); r_ = np.random.default_rng(int(p['spray']*10)); x0, y0 = X+11.4, Y+.4; n = p['spray']; k_ = 7+n*6; v(z, f'{x0},{y0-1} {x0+k_*.5},{y0-2.4-n} {x0+k_},{y0-3-n*1.4} {x0+k_+2.4},{y0+1} {x0+k_*.9},{y0+5+n*2} {x0+k_*.45},{y0+3+n} {x0},{y0+1.4}', ['#d9c8b0', '#e8dcc8', '#f3e8d4', '#fdf4e2'], 4); g_ = np.mgrid[0:68, 0:80][1]; z.a &= (r_.random((68, 80)) > (g_-x0)/(k_+6)*.85); L.append(('布', z))
    return L
CUI = [ # 0～3 啃叶子　4～11 喝水、鼓、喷、抹嘴　12 13 转过头来
    dict(eyes='o', mouth=3), dict(near=((37, 50), (45.4, 39.4)), head=(39.6, 35.6), mouth=1, eyes='s', leaf=.6), dict(near=((36, 50.4), (45, 44.8)), bite=1.4, puff=.45, mouth=3, eyes='s', leaf=-.5), dict(near=((36, 50.4), (45, 45.4)), bite=1.4, puff=.2, mouth=0, eyes='-', leaf=.4, head=(39, 35.6)),
    dict(near=((37, 50.6), (45.6, 46.4)), item='bowl', mouth=0, eyes='s'), dict(near=((39, 50), (47.4, 43)), item='bowl', mouth=1, eyes='o', leaf=.4, head=(38.6, 34.8)), dict(near=((39.6, 49), (47.6, 41.4)), item='bowl', head=(37.4, 34), lean=-1, mouth=0, eyes='-', leaf=-1),
    dict(near=((37, 50.6), (45.6, 46.4)), item='bowl', head=(37, 34), lean=-1, puff=1.1, mouth=2, eyes='O', leaf=-.6), dict(near=((37, 50.6), (45.6, 46.4)), item='bowl', head=(39.4, 34.4), lean=.6, puff=.9, mouth=2, eyes='>', spray=.6, leaf=1.2), dict(near=((37, 50.6), (45.6, 46.4)), item='bowl', head=(40.6, 35), lean=1, puff=.5, mouth=2, eyes='>', spray=1.4, leaf=1.6),
    dict(near=((37, 50.6), (45.6, 46.4)), item='bowl', head=(40.6, 35.4), lean=1, puff=.1, mouth=2, eyes='-', spray=2.2, leaf=-.8), dict(near=((38.4, 50), (46.4, 39)), item=None, head=(39, 35.4), mouth=0, eyes='^', leaf=.4),
    dict(turn=1, gaze=0, near=((37, 50.6), (45.6, 46.4)), item='bowl', head=(37.6, 34.8), mouth=3, eyes='O', leaf=.8, lean=-.4), dict(turn=2, near=((37, 50.6), (45.6, 46.4)), item='bowl', head=(36, 34.8), mouth=0, eyes='s', leaf=-1.2, lean=-1)]
# ═════ 鼾叔：一只坐着就睡着的陆龟。打盹的时候头一点点缩回壳里，帽子就搁在壳沿上；惊醒了脖子一下子伸得老长
SHEL = ramp(134, .036, [.33, .41, .49, .58, .67, .75], -34); SKIN = ramp(60, .046, [.42, .51, .60, .69, .77, .84], 10); PLAS = ramp(72, .054, [.48, .57, .66, .75, .82], 8); SASH = ramp(132, .040, [.34, .43, .52, .60], -16)
HOLD = (49, 46)                                                              # 线拴在这根手指上：pickings.json 的 hand [13, -17]，这只手哪一格都不许离开
def han(p=None):
    p = {**dict(head=(44, 37), tilt=0, eyes='-', gaze=1, mouth=0, hat=0, turn=0, breath=0, far=((45, 51), (51, 47.4)), point=0, hop=0, slump=0), **(p or {})}      # slump 整个人往前塌几度（睡沉，shui.py）
    X, Y = p['head']; b = p['breath']; L = []; ly = lambda: S(80, 68); th = p['tilt']; r3 = lambda q: rot(q, th, X, Y); sl = p['slump']; R_ = (lambda q: rot(q, sl, 31, 56, 0, 0)) if sl else (lambda q: q); RP = lambda x, y: tuple(float(k_) for k_ in R_(f'{x},{y}').split(',')[:2]) if sl else (x, y)
    def paw(s, x, y, R, point=0):                                                                       # 龟的手：一只圆墩子，三个钝指甲
        m = v(s, f'{x-2.6},{y-1.4} {x+.4},{y-2.6} {x+3},{y-1} {x+3},{y+1.6} {x+.4},{y+2.6} {x-2.4},{y+1.8}', R, 3)
        if point: lm(s, f'{x+1.4},{y-.8},1.5 {x+4.4},{y-1.6},1.3 {x+6.6},{y-1.4},1.1', R[1:], 2); s.line(s.a, f'{x+6.6},{y-1.6} {x+7.4},{y-1.4}', PLAS[4])
        else: [s.line(s.a, f'{x+a},{y+c} {x+a+.9},{y+c+.3}', PLAS[4]) for a, c in ((2.4, -1), (2.8, .6), (2, 2))]
    fa = RP(41, 42.6); s = ly(); arm(s, f'{fa[0]},{fa[1]},3 {p["far"][0][0]},{p["far"][0][1]},2.6 {p["far"][1][0]},{p["far"][1][1]},2.1', SKIN[:4], 4); paw(s, *p['far'][1], SKIN[:4], p['point']); fx = sl*.3; lm(s, f'38,52,4.6 {46.6+fx},{52.6+sl*.04},{4-sl*.03} {46.6+fx*1.1},57,{3.4-sl*.03} {46.4+fx},60.4,{2.8-sl*.01}', SKIN[:4], 4)
    if sl: F = v(s, f'{40.4+fx},63! {41.4+fx},60 {45+fx},59.2 {48.4+fx},60.4 {49.6+fx},63!', SKIN[:4], 3); [s.line(F, f'{x+fx},62.4 {x+fx+.4},62.4', PLAS[2]) for x in (45, 48)]; arm(s, f'{fa[0]},{fa[1]},3 {p["far"][0][0]},{p["far"][0][1]},2.6 {p["far"][1][0]},{p["far"][1][1]},2.1', SKIN[:4], 4); paw(s, *p['far'][1], SKIN[1:5])      # 睡沉：远手搭在松开的膝盖上，垫着下巴
    L.append(s)
    # 脖子：从壳口出来，能伸能缩，皮上几道褶
    s = ly(); ax, ay = RP(38.4, 40); m_ = ((ax+X)/2+1.6, max((ay+Y)/2+1.4, Y)); N = lm(s, f'{ax-1},{ay+2},5 {m_[0]},{m_[1]},4 {X-2},{Y+1.4},3.8', SKIN, 5); c, nn = spine(f'{ax},{ay+2},5 {m_[0]},{m_[1]},4 {X-2},{Y+1.4},3.8'); ln_ = np.hypot(X-ax, Y-ay)
    for t in ([.3, .5, .7] if ln_ > 13 else [.45]): k = int(t*(len(c)-1)); o = c[k, 2]*.8; s.line(N, f'{c[k,0]-nn[k,0]*o},{c[k,1]-nn[k,1]*o} {c[k,0]+nn[k,0]*o*.7},{c[k,1]+nn[k,1]*o*.7+.8}', SKIN[1])
    neck = s
    s = ly(); P = v(s, R_(f'33,{38+b} 39,{37.4+b} 44,40.6 46.4,46 45.4,{52-sl*.16} 40,{54.8-sl*.2} 33,{54-sl*.2}'), PLAS, 7, bias=-.02)                                                                                               # 肚子上的底板
    s.line(P, R_(f'39.6,{39+b} 42.4,44.6 42,50 39.6,54'), PLAS[1]); s.line(P, R_('40.6,45.6 43.4,45 46,45.6'), PLAS[1]); s.line(P, '41,50.2 43.6,49.8 45.4,50.4', PLAS[1])
    K = v(s, R_(f'30,48.4 38,47.4 {46.2-sl*.24},{48.8-sl*.1} {46-sl*.24},{52-sl*.16} 39,{53.2-sl*.16} 30,{53-sl*.16}'), SASH, 3, sh=PLAS[1]); s.line(K, R_('31,50.6 38,49.8 45.6,51'), SASH[0]); s.line(K, R_('39,48.4 45,49.4'), SASH[3]) if sl < 10 else None
    H = v(s, R_(f'36.4,{35.6+b} 39.4,{39+b} 38,44 38.4,50 36.4,55 29,55.6 23.4,52.4 21.4,{45.4+b*.6} 23,{38.4+b} 28,{33.6+b} 33,{33+b}'), SHEL, 9, bias=.03, sh=PLAS[0])                                          # 壳：像一只扣着的大罐子
    for q, k in ((((25.4, 35.6), (30, 33.4), (33.4, 35.4), (33, 40), (28.8, 41.4), (25, 39.6)), 4), (((22, 42), (24.4, 40.4), (28.4, 42.4), (28.6, 47), (25, 49), (21.8, 46.6)), 3), (((29.8, 42.4), (33.8, 41), (36.4, 43.6), (36, 48), (32, 49.2), (29.8, 47)), 3), (((25.2, 50), (28.8, 48.2), (31.6, 50.2), (31.4, 54), (28, 55), (25, 52.6)), 2)):   # 甲片：四块，一块一圈一圈往里收，中间鼓起来
        cx, cy = np.mean(q, 0); g_ = lambda t: ' '.join(f'{cx+(x-cx)*t},{cy+(y-cy)*t+b*(1 if cy < 44 else .3)}' for x, y in q); s.cut(H, R_(g_(1)), SHEL[k-1]); s.cut(H, R_(g_(.82)), SHEL[k]); s.cut(H, R_(' '.join(f'{cx+.7+(x-cx)*.4},{cy-.8+(y-cy)*.4+b*(1 if cy < 44 else .3)}' for x, y in q)), SHEL[k+1])
    s.line(s.a, R_(f'36.6,{36+b} 39.2,{39+b} 38.2,44 38.6,50 36.8,54.6'), SHEL[5]); s.line(s.a, R_(f'35.8,{36.6+b} 38,{39.4+b} 37,44 37.4,50'), SHEL[0])                                                                    # 壳口一道厚边
    L += [neck, s] if Y > 39 else [neck, s]
    s = ly(); lm(s, '34.6,52.4,5 43,52.4,4.4 43.4,57,3.8 43,60,3.2', SKIN, 5, sh=SASH[0]); s.line(s.a, '39,55 41.6,56 43,58.4', SKIN[1]); s.line(s.a, '37,49.6 42,49.6', SKIN[4]); F = v(s, '39.4,63! 39.4,60.4 43,59.4 47,60.6 48,63!', SKIN, 3); [s.line(F, f'{x},62.4 {x+.4},62.4', PLAS[4]) for x in (43, 46)]; L.append(s)      # 腿：短粗一根柱子，三个脚指甲
    # 头：钩嘴，眼皮厚，下巴底下松着皮
    h = ly(); Q = v(h, r3(f'{X-6.4},{Y+.6} {X-5},{Y-4} {X-.4},{Y-5.8} {X+4},{Y-4.6} {X+6.8},{Y-1} {X+7.4},{Y+2.6}! {X+5},{Y+2.8} {X+2.6},{Y+4.6} {X-3},{Y+5} {X-6},{Y+3.4}'), SKIN, 7, bias=.03)
    h.cut(Q, r3(f'{X+3.4},{Y-1.6} {X+7},{Y-1.4} {X+7.6},{Y+3} {X+5},{Y+2} {X+3},{Y+1.2}'), PLAS[3]); h.cut(Q, r3(f'{X-3.6},{Y+1} {X-1.4},{Y+.4} {X-.4},{Y+1.8} {X-1.6},{Y+3.2} {X-3.6},{Y+2.8}'), '#c08468'); h.cut(Q, r3(f'{X-2},{Y-3.4} {X+3.6},{Y-3.8} {X+4.4},{Y-1} {X+1},{Y+.2} {X-2},{Y-.8}'), SKIN[2]); h.line(Q, r3(f'{X-2.6},{Y-3.6} {X+.6},{Y-4.4} {X+3.8},{Y-4}'), SKIN[5])
    q = p['mouth']
    if q == 0: h.line(Q, r3(f'{X+7.2},{Y+2} {X+4},{Y+1.8} {X+1.4},{Y+2.8} {X-1},{Y+2.4}'), '#5a3a30')
    elif q == 1: h.cut(Q, r3(f'{X+6.8},{Y+1.6} {X+2.6},{Y+1.4} {X+.4},{Y+2.6} {X+2.6},{Y+4.2} {X+5.8},{Y+3.4}'), '#4a2620'); h.cut(Q, r3(f'{X+2.4},{Y+2.8} {X+4.6},{Y+2.6} {X+3.4},{Y+3.8}'), '#b0605a')
    h.px(*(int(k_) for k_ in map(float, r3(f'{X+5.6},{Y-.6}').split(','))), 'd', {'d': SKIN[0]})
    u, w = (int(float(k_)) for k_ in r3(f'{X+1},{Y-2}').split(',')); z = {'w': '#f6e8c8', 'd': '#241614', 'l': SKIN[4]}; e = p['eyes']
    if e == '-': h.px(u-1, w+1, 'dddd', z)
    elif e == 'O': h.px(u-1, w-2, {1: 'wwww/wwdd/wwdd/wwww', 0: 'wwww/wddw/wddw/wwww'}[p['gaze']], z)
    elif e == 'o': h.px(u-1, w-1, 'llll/wwdd/wwdd', z)
    elif e == 's': h.px(u-1, w, 'llll/wwdd', z)
    # 帽子：一只旧罐子的盖，磕掉一个角，正好扣在头上。睡着了往前滑，盖住眼睛
    k = p['hat']; c = ly(); V_ = lambda q: rot(q, th*.9+k*7, X-1, Y-3, 0, -p['hop']); m = v(c, V_(f'{X-8.4},{Y-4.4} {X-7},{Y-7} {X-3},{Y-9.2} {X+2},{Y-9} {X+5.6},{Y-6.8} {X+7.2},{Y-4}! {X+4.6},{Y-3.6} {X+3.4},{Y-4.6}! {X+2},{Y-3.4} {X-3},{Y-3.2}'), JARC, 4, light=(.42, -.8)); u_ = v(c, V_(f'{X-2.4},{Y-8.2} {X-2.4},{Y-10.4} {X-.6},{Y-11} {X+1.2},{Y-10.2} {X+1.2},{Y-8.2}'), JARC[1:], 2, light=(.42, -.8))
    c.line(m, V_(f'{X-7.4},{Y-5.4} {X-1},{Y-5} {X+6},{Y-5}'), JARC[1]); c.cut(m, V_(f'{X-5.4},{Y-6} {X-3},{Y-8} {X-1.6},{Y-7.4} {X-3.4},{Y-5.8}'), STRAW[1]); h.cast(c.a, SKIN[1], 0, 1)
    if p.get('tuck'): L.insert(1 if p['tuck'] == 1 else 0, h); L.append(c); h = c = None
    if p['turn']:
        for z_ in (h, c): t = int(round(X*2)); src = np.clip(t-np.arange(80), 0, 79); z_.a = z_.a[:, src]; z_.rgb = z_.rgb[:, src]
    if h: L += [h, c]
    s = ly(); na = RP(38.6, 43+b*.5); arm(s, f'{na[0]},{na[1]},3.4 {42.4+sl*.06},{51+sl*.05},3 {HOLD[0]-1.6},{HOLD[1]+1.4},2.3', SKIN, 5, sh=PLAS[0] if sl < 10 else SKIN[1]); paw(s, HOLD[0]-.6, HOLD[1]+1, SKIN); L.append(s); return L
HAN = [ # 0～3 打盹，头一点一点　4 5 一沉　6 惊醒　7 回头　8 看前面　9～11 数罐子　12 又睡着
    dict(head=(44, 37), hat=1, tilt=8), dict(head=(44.4, 38.6), hat=1.4, tilt=12, breath=.4), dict(head=(44.4, 40.2), hat=1.8, tilt=18, breath=.8, mouth=1), dict(head=(44, 38), hat=1.2, tilt=10, breath=.2),
    dict(head=(44.8, 41), hat=2, tilt=22, breath=.8), dict(head=(45, 42.4), hat=2.4, tilt=28, breath=1), dict(head=(43.6, 25), hat=-1.4, hop=3.4, tilt=-8, eyes='O', mouth=1, breath=-1, far=((47.6, 45), (54, 40))),
    dict(head=(41, 29.6), hat=-.6, eyes='o', turn=1, breath=-.4), dict(head=(43.6, 30), hat=-.4, eyes='o', breath=-.2), dict(head=(44.4, 31), hat=0, eyes='o', tilt=4, far=((46, 48.6), (53, 43)), point=1), dict(head=(45, 31.6), hat=0, eyes='o', tilt=6, far=((47, 48), (55.4, 42)), point=1, mouth=1),
    dict(head=(45, 33), hat=.4, eyes='s', tilt=8, far=((47.4, 48.6), (57, 43.6)), point=1), dict(head=(44.6, 35), hat=.8, tilt=8, far=((47, 50.6), (54, 46.6)), breath=.3)]
# ═════ 淘叔：淘渠的土豚。长耳朵里一边塞一团布，爪子天生会挖，一辈子弯着腰。头上一盏小泥灯
HIDE = ramp(44, .034, [.37, .46, .55, .64, .73, .81], 26); PINK = ramp(30, .060, [.46, .56, .66], 14); APRON = ramp(128, .038, [.30, .37, .45, .53, .61], -30); MUD = ramp(42, .042, [.30, .37, .45, .53], 14); CLAW = ramp(80, .040, [.62, .74, .85])
PLUGS = True                                                                 # 关掉就是没塞布的那一套：上头不吼了以后换
def tao(p=None):
    p = {**dict(head=(42, 31), tilt=24, lean=0, dip=0, ears=(-8, 6), eyes='o', gaze=1, lamp=1, mouth=0, pole=(59, 38, 90), hands=(7, 0), load=0, back=0, near=None, far=None, mud=0, pile=0, air=(), sit=0, pull=0, cup=None, tongue=0, tail=0, turn=0), **(p or {})}
    X, Y = p['head']; b, d = p['lean'], p['dip']; th = p['tilt']; L = []; ly = lambda: S(80, 68); r3 = lambda q: rot(q, th, X, Y); sit = p['sit']
    def on(t): c = p['pole']; a = np.radians(c[2]); return c[0]+np.cos(a)*t, c[1]+np.sin(a)*t
    def hand(s, x, y, R, dn=1):                                                                          # 掌厚，三根大爪子扣下来
        m = v(s, f'{x-2.4},{y-1.8} {x+.6},{y-2.4} {x+2.6},{y-.6} {x+1.6},{y+2} {x-1.8},{y+1.8}', R, 3)
        for ex, ey in ((3.8, -.6), (3.4, 1.2), (1.8, 2.8)): s.line(s.a, f'{x+ex*.5},{y+ey*.5*dn} {x+ex},{y+ey*dn}', CLAW[2 if ey < 1 else 1])
    def poleof():
        s = ly(); (x0, y0), (x1, y1) = on(-10), on(23); n = int(max(abs(x1-x0), abs(y1-y0)))+1; q = [(int(round(x0+(x1-x0)*k/n)), int(round(y0+(y1-y0)*k/n))) for k in range(n+1)]
        for k, (x, y) in enumerate(q):                                                                   # 杆子一格粗，拐弯的地方补一格，边挨着边；磨亮的一段颜色慢慢变
            z = {'d': WOOD[1 if k < n*.2 else 2 if k < n*.7 else 1]}; s.px(x, y, 'd', z)
            if k and x != q[k-1][0] and y != q[k-1][1]: s.px(x, q[k-1][1], 'd', {'d': WOOD[1]})
        a = p['pole'][2]; t = lambda q: rot(q, a-90, x1, y1)
        m = v(s, t(f'{x1-1.4},{y1-3.4} {x1+1.8},{y1-3.2} {x1+4.2},{y1-.6} {x1+3.6},{y1+1.8} {x1},{y1+2.4} {x1-3.4},{y1+1.6} {x1-3.8},{y1-.8}'), ramp(70, .040, [.38, .48, .58, .68]), 3); s.line(m, t(f'{x1-3},{y1-.6} {x1+3.4},{y1-.6}'), WOOD[4])
        if p['load']: v(s, f'{x1-3.8},{y1-.4} {x1-3},{y1-3.6} {x1+.4},{y1-4.8} {x1+3.4},{y1-3.2} {x1+4},{y1-.2} {x1},{y1+1}', MUD, 3)
        return s
    def armof(which):
        a = (40+b, 41+d) if which == 'near' else (43+b, 40.6+d); q = p[which] or on(p['hands'][which == 'far']); R = HIDE if which == 'near' else HIDE[:4]; dist = np.hypot(q[0]-a[0], q[1]-a[1]); up = q[1] < a[1]-7
        m = bend(a, q, max(19, dist*1.16), -1 if up and q[0] < a[0]+9 else 1); s = ly(); arm(s, f'{a[0]},{a[1]},3.6 {m[0]:.2f},{m[1]:.2f},2.8 {q[0]},{q[1]},2.3', R, 4, sh=APRON[0] if which == 'near' else None); w = (m+np.array(q))/2
        s.cut(s.a, f'{w[0]-2.6},{w[1]-2.6} {q[0]+.6},{q[1]-3} {q[0]+1},{q[1]+3} {w[0]-1.6},{w[1]+3}', R[1]) if which == 'near' else None; hand(s, *q, R, -1 if up else 1); return s                             # 小臂上糊着干泥
    if p['pile']: s = ly(); k = p['pile']; v(s, f'{9-6*k},63.4! {9-4*k},{62-k} {9-k},{61.4-2*k} {9+2.6*k},{61.8-1.4*k} {9+6*k},63.4!', MUD, 3); L.append(s)
    for x, y, r in p['air']: s = ly(); v(s, f'{x-r},{y} {x-r*.3},{y-r} {x+r*.8},{y-r*.6} {x+r},{y+r*.4} {x},{y+r}', MUD, 2); L.append(s)
    if p['pole'] and p['back']: L.append(poleof())
    if p['pole'] or p['far']: L.append(armof('far'))
    # 尾巴：又粗又沉，拖到地上，撑着身子
    s = ly(); u = p['tail']
    lm(s, f'30,51,4.6 22,53.4,3.6 {17+u*.4},58.6,2.4 {11+u},62,1.2' if sit else f'29,{47+d*.6},5.4 21.6,51.4,4 {17+u*.4},57.4,2.7 {10.6+u},62,1.2', HIDE[:5], 4); L.append(s)
    s = ly()
    if sit: lm(s, '37,52,4.6 46.4,52.4,3.8 46.8,57,3 46,60.4,2.4', HIDE[:4], 4); v(s, '43.8,63! 44,60.6 47.4,60 51,61.4 52,63!', HIDE[:4], 3)
    else: lm(s, f'34,{50+d*.5},5 38.6,55.2,3.6 36.6,59.6,2.6', HIDE[:4], 4); v(s, '35,63! 35,60.4 38.6,59.8 42.4,61.4 43.4,63!', HIDE[:4], 3)
    L.append(s)
    # 身子：背拱得高，肚子上一条旧皮围裙
    s = ly(); B = v(s, f'23.6,{50+d*.4} {23.4+b*.3},{42+d} {27+b*.6},{35+d} {33+b},{31.6+d} {39+b},{33+d} {44+b},{38+d} {45+b*.7},{45+d*.8} 42,{52+d*.3} 36,55.4 28,55', HIDE, 10, bias=.02)
    for q in (f'{27+b*.6},{38+d} {30+b*.7},{35.4+d}', f'{25.6+b*.4},{44+d} {28+b*.5},{40.4+d}'): s.line(B, q, HIDE[4])                                                                         # 背上几道毛
    K = v(s, f'{35+b},{37.6+d} {39.6+b},{36.6+d} {44+b},{39+d} {45.4+b*.7},{45+d*.8} 43.6,{51+d*.3} 42.6,56.6! 38.4,55.8 34.6,57! 33.6,50 {33.8+b*.6},{43+d}', APRON, 6, sh=HIDE[1])
    s.line(K, f'{38+b},{40+d} 37,48 37.6,55', APRON[0]); s.line(K, f'{39.4+b},{40+d} 38.6,48 39,54.6', APRON[3]); s.cut(K, '34.4,52 38,51 42.8,52.6 42.4,57 38.4,56 34.4,57.4', MUD[2]); s.cut(K, '35,54.6 38.4,53.4 41.4,55 38,56', MUD[1]); s.line(s.a, f'{35+b},{38+d} {36.6+b},{33+d}', APRON[1]); s.line(s.a, f'33.8,{47.6+d*.5} 29,{48.4+d*.5} 24.6,{47+d*.5}', APRON[1])       # 围裙下半截全是泥；后腰系着带子
    if sit: lm(s, '33,51.4,5.4 43,51.8,4.4 43.2,56.8,3.4 42.4,60.4,2.6', HIDE, 5, sh=APRON[0]); s.line(s.a, '37,48.8 42,48.6', HIDE[4]); s.cut(s.a, '40.4,58 45.6,57.4 45.4,62 40.4,62', HIDE[1]); F = v(s, '39.8,63! 40,60.6 43.4,60 47,61.4 48.4,63!', HIDE[:5], 3)
    else: lm(s, f'31,{48.6+d*.5},6 35,54.4,4.2 31.6,59.4,2.8', HIDE, 5, sh=HIDE[0]); s.cut(s.a, '28,58 35.6,57 35,62 28.6,62', HIDE[1]); F = v(s, '29.6,63! 29.8,60.4 33.4,59.6 37.4,61.2 39,63!', HIDE[:5], 3)
    x_ = 45 if sit else 35.6; [s.line(F, f'{x_+k},62.4 {x_+k+.6},62.4', CLAW[1]) for k in (0, 2)]; L.append(s)
    # 脖子、耳朵、头
    n = ly(); lm(n, f'{38+b},{38+d},5.4 {(38+b+X)/2+.6},{(38+d+Y)/2},4.8 {X-.6},{Y+1},4.4', HIDE, 5); L.append(n); plug = None
    def ear(s, x0, y0, a, R, far=0):                                                                     # 一根长筒，口朝前，里头粉的；布团塞在口上，拖着一小截
        t = lambda q: rot(q, a+th*.35, x0, y0); m = v(s, t(f'{x0-1.6},{y0+1} {x0-3},{y0-6} {x0-2.6},{y0-12} {x0-.4},{y0-15.6} {x0+2},{y0-12} {x0+2.8},{y0-6} {x0+1.6},{y0+1}'), R, 3)
        s.cut(m, t(f'{x0-.6},{y0-2} {x0-1.4},{y0-6} {x0-.6},{y0-13} {x0+1.2},{y0-11} {x0+2},{y0-6} {x0+1.2},{y0-2}'), PINK[0 if far else 1]); s.line(m, t(f'{x0-2.2},{y0-4} {x0-1.6},{y0-9.6}'), R[-1])
        c = [float(k) for k in t(f'{x0+.6},{y0-5}').split(',')]; return c
    def wad(s, x, y, far=0):
        if not PLUGS: return
                                                                                   # 一团旧布，露出来的半截，下头拖一条布头
        R = LINEN[2:5] if far else LINEN[4:]; m = v(s, f'{x-2.8},{y-.2} {x-1.4},{y-2.8} {x+1.4},{y-2.8} {x+3},{y} {x+1.6},{y+2.6} {x-1.6},{y+2.4}', R, 2, sh=HIDE[0]); s.line(m, f'{x-1.6},{y+.2} {x+.2},{y-.6} {x+1.6},{y+.8}', LINEN[1])
        if not far: lm(s, f'{x-.6},{y+2},1.2 {x-1.4},{y+4.6},1.1 {x-.6},{y+6.6},.8', LINEN[2:6], 2, sh=HIDE[0])
    e = ly(); q = [float(k) for k in r3(f'{X+.2},{Y-4.2}').split(',')]; c = ear(e, *q, p['ears'][1]-6, HIDE[:4], 1); wad(e, *c, 1); L.append(e)
    h = ly(); H = v(h, r3(f'{X-6},{Y+1} {X-5},{Y-3.6} {X-1},{Y-5.6} {X+3.4},{Y-4.4} {X+7},{Y-1.4} {X+12},{Y+.4} {X+14.6},{Y+1.4} {X+15},{Y+4} {X+12.6},{Y+5.2} {X+7},{Y+5} {X+2.4},{Y+6} {X-3},{Y+5.4}'), HIDE, 6, bias=.03)
    h.cut(H, r3(f'{X+13},{Y+.6} {X+15.4},{Y+1.2} {X+15.4},{Y+4.2} {X+13.4},{Y+4}'), PINK[1]); h.cut(H, r3(f'{X-1},{Y+2.6} {X+3},{Y+1.8} {X+8},{Y+3} {X+4},{Y+4.8} {X},{Y+5}'), HIDE[2]); h.line(H, r3(f'{X+4},{Y-3.4} {X+8},{Y-.4} {X+12},{Y+1.2}'), HIDE[5]); h.line(H, r3(f'{X+14.4},{Y+2.4} {X+15},{Y+2.6}'), '#5a2c2a')
    if p['mouth']: h.cut(H, r3(f'{X+13.6},{Y+4} {X+9},{Y+3.4} {X+7},{Y+4} {X+9.6},{Y+5.4} {X+13},{Y+5.4}'), '#4a2620')
    else: h.line(H, r3(f'{X+13},{Y+4.2} {X+8},{Y+4} {X+5},{Y+3.4}'), '#6a4038')
    if p['mouth'] > 1: g_ = p['mouth']; v(h, r3(f'{X+3},{Y+4.6} {X+12.6},{Y+4.6} {X+12.4},{Y+5.8+g_} {X+8},{Y+6.8+g_} {X+2.6},{Y+6.6}'), HIDE[:4], 2); h.fill(h.blob(r3(f'{X+5},{Y+4} {X+13.6},{Y+4} {X+11.6},{Y+4.6+g_} {X+7.4},{Y+5.4+g_}')), '#4a2620'); h.line(h.a, r3(f'{X+7.6},{Y+4.6+g_} {X+10.6},{Y+4.4+g_}'), '#b4645a')      # 说话：长嘴张开
    if p['tongue']: h.line(h.a, r3(f'{X+13},{Y+4.6} {X+15},{Y+6.6} {X+15.4},{Y+6.6+p["tongue"]}'), '#c0706a')
    u_, w_ = (int(float(k)) for k in r3(f'{X+4},{Y-.6}').split(',')); z = {'w': '#f6e8c8', 'd': '#241614', 'l': HIDE[4]}
    h.px(u_-1, w_-1, {'-': 'lll/ddd', 'o': 'lll/wdd/wdd', 'u': 'wdd/www/lll', 'O': 'wdd/wdd/www'}[p['eyes']] if p['gaze'] == 1 else {'-': 'lll/ddd', 'o': 'lll/ddw/ddw', 'u': 'ddw/www/lll', 'O': 'ddw/ddw/www'}[p['eyes']], z)
    h.line(H, r3(f'{X+2.6},{Y-5} {X},{Y} {X-.4},{Y+5.4}'), APRON[1]); L.append(h)                       # 绑灯的带子绕过下巴
    g = ly(); lx, ly_ = (float(k) for k in r3(f'{X+4.4},{Y-5.2}').split(',')); v(g, f'{lx-2.4},{ly_-1} {lx+2.8},{ly_-1} {lx+2},{ly_+1.4} {lx-1.6},{ly_+1.4}', JARC, 2); fl = p['lamp']
    if fl: v(g, f'{lx-1},{ly_-1} {lx-.9},{ly_-3.2} {lx+(.6 if fl == 2 else 0)},{ly_-(5 if fl == 1 else 4.2)} {lx+1.4},{ly_-2.8} {lx+1.2},{ly_-1}', ['#e08a3c', '#f6b64e', '#ffe08a', '#fff4c8'], 2)
    L.append(g); e = ly(); q = [float(k) for k in r3(f'{X-3.4},{Y-2.8}').split(',')]; c = ear(e, *q, p['ears'][0]-30, HIDE)
    if not p['pull']: wad(e, *c)
    h.cast(e.a, HIDE[1], 0, 1); L.append(e)
    if p['turn']:                                                                                     # 扭头朝身后看：头、灯、两只耳朵一起左右翻过来，脖子不动
        for z in L[-4:]: t = int(round(X*2))-3; src = np.clip(t-np.arange(80), 0, 79); z.a = z.a[:, src]; z.rgb = z.rgb[:, src]
    if p['mud']:                                                                                      # 一坨泥糊在头顶，灯也埋了，顺着脸往下淌
        s = ly(); k = p['mud']; M = v(s, r3(f'{X-6.4},{Y-1} {X-6},{Y-6} {X-2},{Y-9.6*k} {X+3},{Y-9*k} {X+7},{Y-5} {X+7.6},{Y-1.4} {X+6.4},{Y-1} {X+5},{Y-2.6} {X+1},{Y-3} {X-1.6},{Y+2.6*k} {X-3},{Y-1.6} {X-5},{Y+1}'), MUD, 5); s.cut(M, r3(f'{X-1},{Y-8*k} {X+3},{Y-7.4*k} {X+2},{Y-5.6} {X-1},{Y-6}'), MUD[3]); L.append(s)
    if p['cup']: s = ly(); x, y = p['cup']; m = v(s, f'{x-3.4},{y-5.4}! {x+3.6},{y-5.4}! {x+4.4},{y-2} {x+2.6},{y+1.6}! {x-1.8},{y+1.6}! {x-4},{y-2}', JARC, 4, light=(.42, -.72)); s.line(m, f'{x-2.6},{y-4.8} {x+3},{y-4.8}', '#4a2620'); L.append(s)
    if p['pole'] and not p['back']: L.append(poleof())
    if p['pole'] or p['near']: s = armof('near'); L.append(s); (wad(s, p['near'][0]+3, p['near'][1]-1.6) if p['pull'] else None)
    return L
SAT = dict(sit=1, pole=None, head=(42, 33), tilt=20)
TAO = [ # 0～3 拄着歇　4～10 淘一勺甩到身后，自己头上落一坨　11 12 愣着　13 抹　14 甩手　15 接着干　16～20 坐着吃　21～23 停下来听　24 25 抬头
    dict(), dict(head=(42, 32), dip=.8, lamp=2, tail=1), dict(ears=(-14, 6), lamp=2), dict(head=(42, 32), dip=.8, eyes='-', ears=(-8, 12), tail=1),
    dict(head=(47, 36), tilt=30, lean=4, dip=3, pole=(50, 46, 32), hands=(0, 9), ears=(-16, -4)), dict(head=(48.4, 39), tilt=34, lean=5.4, dip=5.4, pole=(52.4, 48, 28), hands=(0, 9), eyes='-', ears=(-24, -10), lamp=2), dict(head=(43, 33), tilt=14, lean=2, dip=1.6, pole=(50, 44.6, -8), hands=(0, 9), load=1, eyes='-', ears=(-20, -6)),
    dict(head=(39.6, 31.4), tilt=0, lean=-1, pole=(50, 34, -64), hands=(-6, 3), load=1, ears=(-26, -14), lamp=2), dict(head=(41, 32), tilt=6, lean=0, pole=(40, 42.6, 194), hands=(-9, 0), back=1, eyes='u', air=((47, 11, 2.2), (8, 28, 3.2)), ears=(-20, 0)),
    dict(head=(41.4, 34), tilt=18, dip=1.6, pole=(40, 45, 178), hands=(-9, 0), back=1, eyes='-', mud=1, lamp=0, air=((9, 54, 2.6),), ears=(-46, 26)), dict(head=(41.4, 33.4), tilt=18, dip=1.2, pole=(40, 45, 175), hands=(-9, 0), back=1, eyes='-', mud=1, lamp=0, pile=1, ears=(-40, 22)),
    dict(mud=1, lamp=0, pile=1, ears=(-34, 18), tilt=16), dict(mud=1, lamp=0, pile=1, ears=(-34, 18), tilt=16, eyes='-'), dict(mud=.8, lamp=0, pile=1, ears=(-40, 20), tilt=20, eyes='-', near=(47, 31)), dict(lamp=2, pile=1, ears=(-18, 14), tilt=20, near=(51, 52), air=((55, 57, 1.4),)), dict(pile=.8),
    dict(SAT, near=(51, 48.6), cup=(54, 47)), dict(SAT, near=(51, 48.6), cup=(54, 47), eyes='-', ears=(-14, 10), lamp=2), dict(SAT, near=(50.4, 50), cup=(53.6, 48.4), tilt=34, tongue=2, eyes='-'), dict(SAT, near=(50.4, 50), cup=(53.6, 48.4), tilt=36, tongue=1, lamp=2, ears=(-4, 2)), dict(SAT, near=(51, 48.6), cup=(54, 47), tilt=8, eyes='-', mouth=1, ears=(-12, 12)),
    dict(head=(41.6, 29.6), tilt=12, ears=(6, 20), eyes='O'), dict(head=(41.6, 30), tilt=10, ears=(10, 22), eyes='o', gaze=-1, pull=1, near=(50.6, 25.6)), dict(head=(41.6, 31.6), tilt=20, dip=.8, ears=(-16, 0), eyes='-', near=(43, 27)),
    dict(head=(40, 30.4), tilt=-20, ears=(-16, -2), eyes='u'), dict(head=(40, 30.4), tilt=-22, ears=(-26, 8), eyes='u', lamp=2, mouth=1)]
# ═════ 菜嫂：脆哥的姐姐。也是蛤蟆，趴得更矮、横着更宽，头上倒扣一只菜筐，眼睛总是半睁
SAOK = ramp(100, .048, [.35, .43, .51, .59, .67, .75], -14); VST2 = ramp(74, .092, [.42, .51, .60, .69, .77], 8); WICK = ramp(70, .056, [.44, .55, .66, .76, .85], 14)
WICK_IN = ramp(50, .040, [.24, .29, .34], 10)
def sao(p=None):
    p = {**dict(dy=0, sx=0, near=(0, 0), far=(0, 0), swing=0, eyes='s', gaze=1, puff=0, hat=0, push=0, chew=0, breath=0), **(p or {})}
    L = []; ly = lambda: S(80, 68); d, x = p['dy'], p['sx']; b = p['breath']; X, Y = 41+x, 42+d
    def foot(s, fx, up, R): F = v(s, f'{fx-4},{63.4-up}! {fx-3.6},{60.8-up} {fx},{59.6-up} {fx+5},{61-up} {fx+9.4},{62-up} {fx+10},{63.4-up}!', R, 3); s.line(F, f'{fx+2.4},{60.6-up} {fx+5},{63-up}', R[1]); s.line(F, f'{fx+5.4},{61.2-up} {fx+8},{63-up}', R[1])
    def paw(s, hx, hy, R): v(s, f'{hx-2.2},{hy-1.8} {hx+1.4},{hy-2} {hx+2.4},{hy+.4} {hx+1},{hy+2.4} {hx-2},{hy+2}', R, 3); [lm(s, f'{hx},{hy},1 {hx+ex},{hy+ey},1.1', R[1:], 2) for ex, ey in ((2.6, 1), (1.6, 3), (-.8, 3.4))]
    s = ly(); fx, up = 44+p['far'][0], p['far'][1]; lm(s, f'{42+x},{50+d},5.4 {fx+5},{53-up*.6},3.6 {fx},{60.4-up},2.5', SAOK[:4], 4); foot(s, fx, up, SAOK[:4])
    if not p['push']: h_ = (54+x-p['swing']*.8, 54.6+d); arm(s, f'{48+x},{46+d},3 {53+x},{49+d},2.5 {h_[0]},{h_[1]},2', SAOK[:4], 4); paw(s, *h_, SAOK[:4])
    else: arm(s, f'{49+x},{46+d},3.2 {60+x},{44+d},2.8 {X+11.6},{Y-10-p["push"]*2},2.2', SAOK[:5], 4)
    L.append(s)
    # 身子：一大坨，肚皮快贴着地
    s = ly(); B = v(s, f'{17+x-b},{53+d*.6} {18.4+x-b*.5},{45+d-b*.6} {24+x},{38+d-b} {33+x},{35.6+d-b} {43+x},{37+d} {50+x},{42+d} {52+x+b*.6},{49+d*.8} {49+x},{55.6+d*.5} {40+x},{58.6+d*.4} {27+x},{58.4+d*.4} {19.6+x},{57+d*.5}', SAOK, 12, bias=.02)
    s.cut(B, f'{44+x},{45+d} {50+x},{44+d} {52+x},{50+d*.8} {48+x},{56+d*.5} {40+x},{58+d*.4} {41+x},{50+d}', PALE[1]); s.cut(B, f'{46+x},{46+d} {50+x},{46+d} {51+x},{50+d} {47+x},{55+d*.5} {44+x},{51+d}', PALE[2])
    for q in ((20.4, 48.6), (22.4, 53.6), (25, 56)): s.cut(B, ' '.join(f'{q[0]+x+a},{q[1]+d*.7+c}' for a, c in ((-1.4, 0), (0, -1.3), (1.6, 0), (0, 1.2))), SAOK[4]); s.line(B, f'{q[0]+x-1},{q[1]+d*.7+1.8} {q[0]+x+1.4},{q[1]+d*.7+1.8}', SAOK[1])
    K = v(s, f'{20+x-b*.6},{46+d-b*.6} {24.4+x},{38.6+d-b} {33+x},{36+d-b} {41+x},{38+d} {44+x},{45+d} {42+x},{51+d} {43+x},{57.4+d*.5}! {37+x},{56.2+d*.5} {31+x},{57.6+d*.5}! {26+x},{55+d*.5} {21.6+x},{55.4+d*.6}! {20.4+x},{51+d*.7}', VST2, 9, sh=SAOK[0])       # 姜黄坎肩，绷在背上，下摆翘着
    for a, c, k in ((27, 25, 1), (31.6, 31, 0), (36.6, 37, 1)): s.line(K, f'{a+x},{42+d-b*.5} {(a+c)/2-1+x},{48+d*.7} {c+x},{55+d*.5}', VST2[k])
    s.line(K, f'{29.4+x},{41+d} {28+x},{47+d} {28.6+x},{53+d*.5}', VST2[4]); s.line(K, f'{42.6+x},{45.6+d} {40.8+x},{51+d} {41.8+x},{56+d*.5}', VST2[4]); s.cut(K, f'{23+x},{48+d*.8} {27+x},{47.4+d*.8} {27.4+x},{51.6+d*.7} {23.6+x},{52+d*.7}', SASH[2]); s.line(K, f'{23+x},{49+d*.8} {27+x},{48.2+d*.8}', VST2[0])      # 一块绿补丁
    L.append(s)
    k_ = ly(); L.append(k_)                                                                             # 筐里头是黑的，垫在头后面，筐抬起来也不漏天
    # 头：没脖子，嘴一直咧到肩膀
    h = ly(); g = p['puff']
    for ex in (-5.4, 4.6): v(h, f'{X+ex-3.8},{Y-4} {X+ex-3},{Y-8} {X+ex+.4},{Y-9.2} {X+ex+3.6},{Y-7.6} {X+ex+4},{Y-3.6}', SAOK[1:], 5)
    H = v(h, f'{X-13.4},{Y+2} {X-11},{Y-3.6} {X-4},{Y-6} {X+4},{Y-6} {X+10},{Y-3.4} {X+13},{Y+1.6} {X+11.4},{Y+6.4+g*.4} {X+4},{Y+9.4+g} {X-6},{Y+9+g*.6} {X-12},{Y+6.6}', SAOK, 9, bias=.03); h.cast(h.a, VST2[0], 0, 1)
    v(h, f'{X-11},{Y+4.8} {X-2},{Y+4.4} {X+6},{Y+4} {X+12},{Y+2.6} {X+11.4},{Y+6.6+g*.5} {X+4},{Y+9.4+g} {X-6},{Y+9+g*.6}', PALE, 5, bias=-.03); q = p['chew']
    h.line(H, f'{X-11},{Y+2.4} {X-8.6},{Y+4.4+q*.6} {X},{Y+4.6+q} {X+7},{Y+3.6+q*.6} {X+11.8},{Y+1}', '#4a2620'); h.cut(H, f'{X-10.6},{Y-1} {X-7.4},{Y-1.6} {X-6.4},{Y+.8} {X-9},{Y+2}', '#b8724e'); h.line(H, f'{X+7.4},{Y-1} {X+8.2},{Y-1}', SAOK[0]); h.line(H, f'{X+10},{Y-.6} {X+10.8},{Y-.4}', SAOK[0])
    z = {'l': SAOK[4], 'k': SAOK[1], 'w': '#f0c860', 'd': '#241614'}; e = {'s': 'llllk/kkkkk/wwddw' if p['gaze'] else 'llllk/kkkkk/wddww', '-': 'lllll/lllll/ddddd', 'o': 'lllll/wwddw/wwddw'}[p['eyes']]
    for ex in (-5.4, 4.6): h.px(int(X+ex-2), int(Y-6), e+('/'+e.split('/')[-1] if p['eyes'] == 's' else ''), z)
    L.append(h)
    # 菜筐：倒扣着当帽子，编的，口沿一圈粗的压在眉毛上，缝里钻出两片菜
    c = ly(); t = lambda q: rot(q, p['hat'], X-1, Y-6, -p['sx']*.5, -3.8-p['push']*2.4); v(k_, t(f'{X-10},{Y-5} {X-1},{Y-6} {X+8},{Y-5} {X+7},{Y+2} {X-1},{Y+3} {X-9},{Y+2}'), WICK_IN, 3)
    lm(c, t(f'{X-9.6},{Y-9},1 {X-13},{Y-11.4},1 {X-13},{Y-14.6},1 {X-9},{Y-15.4},1'), WICK[:3], 2)                     # 筐耳朵
    m = v(c, t(f'{X-11},{Y-6.4} {X-10.2},{Y-12} {X-8.6},{Y-18.6}! {X-1},{Y-19.6} {X+6.6},{Y-18.6}! {X+8.2},{Y-12} {X+9},{Y-6.4} {X-1},{Y-5.2}'), WICK, 7, light=(.42, -.8))
    ox, oy = int(round(X-1-p['sx']*.5)), int(round(Y-24-p['push']*2.4)); lut = [tuple(int(q[a:a+2], 16) for a in (1, 3, 5)) for q in WICK]     # 一股压一股：4 格宽 3 格高，压在上头的照原样、底下一道暗，钻到底下的暗一档
    for yy, xx in zip(*np.where(m)):
        u, w = xx-ox+40+(p['hat']*(yy-oy-8)/-57), yy-oy+30+(p['hat']*(xx-ox)/57*-1); a = tuple(int(q) for q in c.rgb[yy, xx][:3])
        if a in lut and (int(u//4)+int(w//3)) % 2: c.rgb[yy, xx] = lut[max(0, lut.index(a)-1)]
    r_ = v(c, t(f'{X-12.2},{Y-6.8} {X-11},{Y-8.2} {X-1},{Y-7} {X+9},{Y-8.2} {X+10.2},{Y-6.8} {X+9},{Y-4.8} {X-1},{Y-3.6} {X-11},{Y-4.8}'), WICK[1:], 2, light=(.42, -.8)); c.line(r_, t(f'{X-10.4},{Y-5.6} {X-1},{Y-4.4} {X+8.6},{Y-5.6}'), WICK[1]); lm(c, t(f'{X+2.6},{Y-16.4},.9 {X+5.8},{Y-20},1.8 {X+10},{Y-19.4-p["swing"]*.3},.8'), LEAF, 2, sh=WICK[1])
    h.cast(c.a, SAOK[0], 0, 1); L.append(c)
    # 近腿：大腿一大块，膝盖朝外；近手撑在膝盖上
    s = ly(); fx, up = 27+p['near'][0], p['near'][1]; lm(s, f'{24.6+x},{54+d*.6},4.6 {fx+5.4},{54.6-up*.6},3.6 {fx},{60.2-up},2.6', SAOK, 6, sh=VST2[0]); s.line(s.a, f'{24+x},{50.4+d*.6} {fx+3},{51.6-up*.6} {fx+6},{52.4-up*.6}', SAOK[4]); s.line(s.a, f'{fx+2},{56.6-up*.7} {fx+5},{57-up*.7}', SAOK[0]); foot(s, fx, up, SAOK); L.append(s)
    s = ly(); hx, hy = (37+x+p['swing'], 53.6+d*.7); mx, my = (32.6+x+p['swing']*.3, 51+d)
    arm(s, f'{33+x},{43+d},3.8 {mx},{my},3 {hx},{hy},2.2', SAOK, 5, sh=VST2[0]); paw(s, hx, hy, SAOK); L.append(s)
    if p['push']: s = ly(); hx, hy = X+10, Y-10.4-p['push']*2; v(s, f'{hx-2.6},{hy-1.6} {hx+1},{hy-2} {hx+3},{hy+.4} {hx+1.6},{hy+2.4} {hx-2},{hy+1.8}', SAOK[:5], 3); [lm(s, f'{hx},{hy+a*.5},1 {hx-3.6},{hy+a},1', SAOK[1:], 2) for a in (-1.8, .2, 2)]; L.append(s)
    return L
def _sao(k):
    P = lambda k: (4-1.6*k, 0) if k < 5 else ((-3, 1.4), (.2, 2.4), (3.2, 1.2))[k-5]
    return dict(near=P(k % 8), far=P((k+4) % 8), dy=(.9, .4, -.3, .1)[k % 4], sx=round(1.2*np.sin(k/8*2*np.pi), 2), swing=round(-2.6*np.cos(k/8*2*np.pi), 2), hat=round(3*np.sin((k-1.4)/8*2*np.pi), 2))
SAO = [dict(), dict(breath=.8, dy=-.4), dict(eyes='-', puff=1.4, breath=.4), dict(puff=2, eyes='s', gaze=0), dict(push=1, hat=-5, eyes='o', gaze=1, dy=-.3), dict(push=.4, hat=2, eyes='-', chew=1)]+[_sao(k) for k in range(8)]
# ═════ 漂姐：漂布的，一只长脖子的水鸟，没有手。嘴叼住绳子往下拽，脚踩住，脖子再伸上去叼。腿在染缸里泡久了，下半截是茜草红
PLUM = ramp(48, .032, [.48, .58, .68, .77, .85, .91], 22); QUIL = ramp(8, .034, [.32, .40, .49, .58, .67], 26); WASH = ramp(338, .044, [.38, .46, .55, .64, .73], 30); DYE = ramp(24, .080, [.34, .42, .50, .58], 10); BILL = ramp(68, .078, [.44, .55, .66, .77], 12)
PROPE = ((103, 78, 59), (103, 78, 59))                                         # 旧图里的绳子就是这个颜色，场景里接着往上画的也是
def rope(pts, x0=48):
    """两格粗：左边亮右边暗，跟场景里接着往上画的那截一个颜色"""
    a = np.zeros((68, 80, 4), np.uint8); p = np.array(pts, float); t = np.linspace(0, 1, 400); k = np.linspace(0, 1, len(p)); q = ndi.gaussian_filter1d(np.stack([np.interp(t, k, p[:, 0]), np.interp(t, k, p[:, 1])], 1), 14, axis=0, mode='nearest') if len(p) > 2 else np.stack([np.interp(t, k, p[:, 0]), np.interp(t, k, p[:, 1])], 1)
    for x, y in q:
        x, y = int(round(x)), int(round(y))
        if 0 <= y < 64: a[y, x+1] = (*PROPE[1], 255)
    for x, y in q:
        x, y = int(round(x)), int(round(y))
        if 0 <= y < 64: a[y, x] = (*PROPE[0], 255)
    return ('贴', (0, 0), (a, a))
NECK = [((37, 36), (41.4, 31), (41, 25), (37.6, 19), (40.6, 13.6)), ((37, 36), (38.4, 29), (34.4, 23), (37, 17.4), (42, 22)), ((36, 36), (32.6, 29), (35, 21.4), (42, 22.6), (42.6, 33))]
def piao(p=None):
    p = {**dict(t=.4, hold=1, foot=0, lean=0, eyes='o', open=0, back=0, wag=0, tail=0, head=None), **(p or {})}
    L = []; ly = lambda: S(80, 68); t = p['t']*2; k = min(1, int(t)); f = t-k; P = [tuple(a+(b-a)*f for a, b in zip(u, w)) for u, w in zip(NECK[k], NECK[k+1])]; th = p['lean']; B = lambda q: rot(q, th, 32, 49, 0, -4); Bn = lambda q: rot(q, th, 32, 45); X, Y = P[-1]; hy = 17+25*p['t']; n0 = [float(q) for q in Bn(f'{P[0][0]},{P[0][1]}').split(',')]
    # 绳子：叼着的时候嘴上头绷直、嘴底下松着；松了嘴就由脚踩着，整根绷直
    up = p['foot']; w = 48
    if p['hold']: L.append(rope([(w, 0), (w, hy)])); g = 3+7*p['t']; L.append(rope([(w, hy), (w+1.4, hy+3), (w+g*.7, hy+(62-hy)*.45), (w+g*.35, 58), (w+.4, 62)]))
    else: L.append(rope([(w, 0), (w, 62)]))
    L.append(rope([(w, 62.6), (w+3, 61), (w+7, 60.4), (w+10, 61.6), (w+8, 62.8), (w+3, 62.8), (w+1, 62.8)]))
    def leg(s, a, b, c, R, C):                                                                      # 细腿：上半截羽毛裤子，膝盖一个小疙瘩，下半截染红了
        at = lambda q, z, t: (q[0]*(1-t)+z[0]*t, q[1]*(1-t)+z[1]*t); m1, m2, n1, n2 = at(a, b, .45), at(a, b, .78), at(b, c, .28), at(b, c, .72)
        lm(s, f'{a[0]},{a[1]},4 {m1[0]},{m1[1]},3.2 {m2[0]},{m2[1]},1.5', R, 3); lm(s, f'{m2[0]},{m2[1]},1.1 {b[0]},{b[1]},2.3 {n1[0]},{n1[1]},1.25 {n2[0]},{n2[1]},.95 {c[0]},{c[1]-.6},1.7', C, 2)      # 裤子蓬、膝盖一个疙瘩、小腿细、脚腕又鼓一下
        s.line(s.a, f'{b[0]-.8},{b[1]-1.2} {b[0]+.8},{b[1]-1}', C[-1]); s.line(s.a, f'{b[0]-1.2},{b[1]+1.4} {b[0]+.8},{b[1]+1.6}', C[0])
        for ex, ey, w_ in ((6, .5, .75), (4, .9, .8), (-3, .6, .7)): lm(s, f'{c[0]},{c[1]},1.2 {c[0]+ex*.55},{c[1]+ey*.4-.5},.95 {c[0]+ex},{min(62.6, c[1]+ey)},{w_}', C[1:], 2)
    a = [float(q) for q in B('35.4,48').split(',')]; s = ly(); leg(s, a, (42, 51-up*.8), (46.6, 62-up), PLUM[:3], DYE[:3]); L.append(s)
    a = [float(q) for q in B('30.6,49.4').split(',')]; s = ly(); leg(s, a, (28, 54.6), (31, 62), PLUM[1:4], DYE); L.append(s)
    # 身子：一只斜着的梭子，前胸圆，尾巴短
    s = ly(); u = p['tail']; v(s, B(f'22,46 17,{48.6+u} 13.6,{53+u*1.6} 16.6,{53.6+u} 22,52 26,50'), QUIL, 3)
    M = v(s, B('41.6,40 40.4,45.6 35.6,50.4 28,52 21,50 19.6,46.6 23.6,41.4 29,37 35,35.2 40,36.4'), PLUM, 9, bias=.03); s.line(M, B('39.4,42 37.4,46.4 33.6,49'), PLUM[1]); s.line(M, B('41,42 39.4,46.4 36,49.6'), PLUM[2]); L.append(s)
    # 翅膀收着：三层羽毛，一层压一层，越往后越长越深
    s = ly(); W = v(s, B(f'35.6,38.6 36.4,43 32,47.4 24,51.6 {15.6-p["wag"]*.4},{55+u} 17.6,50 21,44.6 27,39.4 32,37.2'), QUIL, 6, bias=.02, sh=PLUM[1])
    s.cut(W, B('35.4,38.8 36,42.6 32.6,45.6 27,46.6 24.4,44.4 28,39.6 32,37.4'), QUIL[4]); s.cut(W, B('27,46.4 32.4,45.6 30,48.4 24,51 20.4,50.6 22,47 24.4,44.6'), QUIL[2])
    for q, c in (('24.6,44.6 26.8,46.8 30,46.6 32.6,45.4', 1), ('21,48.4 22.6,50.4 25.6,49.8', 1), ('29,41 30.4,43 33,42.8 34.8,41.4', 2), ('26.4,42.8 28,44.8 30.6,44.4', 2), ('19,52.6 23,50.6 27,49', 0)): s.line(W, B(q), QUIL[c])
    L.append(s)
    # 肩上搭着一条刚漂过的布，湿的，往下坠
    s = ly(); g = p['wag']; K = v(s, B('27.6,38 31,35 35.6,34.8 37.6,38 37.4,43')+f' {37+g*.5},46 {38.2+g},52.4! {35+g},51.6 {32+g},53! {29.4+g},51.8 {28+g*.5},45 '+B('27,43'), WASH, 7, sh=QUIL[0])
    s.line(K, B('29.4,38 31.4,42')+f' {29.6+g*.5},46.4 {31.4+g},52', WASH[1]); s.line(K, B('35.4,36 32.6,40.4')+f' {35+g*.5},45 {34+g},51', WASH[1]); s.line(K, B('32.4,35.8 33.4,39'), WASH[4]); s.line(K, f'{31.4+g*.5},44 {33.6+g*.6},47 {32.6+g},51.4', WASH[4]); s.line(K, B('36.6,38.4 35.4,42')+f' {37+g*.5},45.6 {36+g},50.6', WASH[4]); s.line(K, B('28,42.4 30.6,43.6'), WASH[0])      # 褶是歪的，从肩头往下岔开
    s.cut(K, f'{27+g*.7},47.4 {32+g*.7},46.4 {38+g*.7},47.2 {38+g*.8},49 {32+g*.8},48.4 {27+g*.8},49.4', DYE[3]); s.px(int(31+g), 53, 'w', {'w': '#f3e4cf'}) if g > .5 else None; L.append(s)                                             # 布边一道染红的宽条
    # 脖子和头
    P[0] = tuple(n0)
    if p['head']: P = [tuple(n0)]+list(p['head']); X, Y = P[-1]
    s = ly(); N = lm(s, ' '.join(f'{x:.2f},{y:.2f},{r}' for (x, y), r in zip(P, (4, 3, 2.3, 2.1, 2.2))), PLUM[1:], 4, sh=PLUM[1], bias=.05); c, nn = spine(' '.join(f'{x:.2f},{y:.2f},{r}' for (x, y), r in zip(P, (4, 3, 2.3, 2.1, 2.2)))); q = ' '.join(f'{c[a,0]+nn[a,0]*c[a,2]*.45:.2f},{c[a,1]+nn[a,1]*c[a,2]*.45:.2f}' for a in range(6, len(c)-4, 8)); q = lambda o: ' '.join(f'{c[a,0]-nn[a,0]*c[a,2]*o*sg:.2f},{c[a,1]-nn[a,1]*c[a,2]*o*sg:.2f}' for a in range(8, len(c)-3, 6)); sg = -1 if (nn[len(c)//2, 0] < 0) else 1; s.line(N, q(-.55), PLUM[5]); s.line(N, q(-.9), PLUM[5]); L.append(s)                      # 朝太阳那边一道两格宽的亮边
    s = ly(); d = -1 if p['back'] else 1; tx, ty = (w+1.6, hy) if p['hold'] else ((X+9*d, Y+3.4) if p['back'] or p['head'] else (w, hy)); a = np.degrees(np.arctan2(ty-Y, (tx-X)*d)); r_ = lambda q: ' '.join(f'{X+(float(z.split(",")[0])-X)*d},{z.split(",")[1]}' for z in rot(q, a, X, Y).replace('!', '').split(' ')); ln = np.hypot(tx-X, ty-Y)
    for y0, y1, z in ((-2.6, -5, 9.6), (-1.4, -2, 8)): lm(s, r_(f'{X-1.4},{Y+y0+.6}').replace(' ', '')+',1 '+r_(f'{X-5},{Y+(y0+y1)/2}')+',.9 '+r_(f'{X-z},{Y+y1+p["wag"]*.5}')+',.5', QUIL[:3], 2)                                              # 脑后两根翎子
    H = v(s, r_(f'{X-3.6},{Y+.4} {X-2.8},{Y-2.6} {X+.4},{Y-3.4} {X+3},{Y-2} {X+3.8},{Y+.4} {X+2.4},{Y+2.4} {X-1},{Y+2.8}'), PLUM, 4, bias=.03); s.cut(H, r_(f'{X-3},{Y-1.8} {X+.4},{Y-3.4} {X+3.2},{Y-2} {X+1},{Y-1.4} {X-2.6},{Y-.6}'), QUIL[1]); o = p['open']
    v(s, r_(f'{X+2.4},{Y-1.4} {X+ln*.6},{Y-1-o*.5} {X+ln},{Y-.2-o} {X+ln*.6},{Y+.4-o*.3} {X+2.6},{Y+.6}'), BILL, 2); v(s, r_(f'{X+2.4},{Y+.4} {X+ln*.6},{Y+.6+o*.6} {X+ln-.6},{Y+.8+o} {X+ln*.6},{Y+1.5+o*.7} {X+2.4},{Y+1.8}'), BILL[:2], 2)
    x, y = (int(float(z)) for z in r_(f'{X+.8},{Y-.6}').split(',')); z = {'w': '#f8d27a', 'd': '#241614', 'l': PLUM[5]}; s.px(x-(d < 0), y-1, {'o': 'wd/wd', 'u': 'dw/ww', '-': 'll/dd'}[p['eyes']] if d > 0 else {'o': 'dw/dw', 'u': 'wd/ww', '-': 'll/dd'}[p['eyes']], z); L.append(s); return L
LOOKB = ((39, 30), (40, 24), (37, 17.4), (35.4, 14.4))
PIAO = [ # 0 1 叼着绳子歇口气　2～9 拽一把：叼住 拽 拽 拽到底 踩住 松嘴 伸上去　10 11 踩着绳子扭头往下看
    dict(t=.36), dict(t=.4, tail=.6, lean=-1, eyes='-'), dict(t=0, lean=5, wag=.6), dict(t=.28, foot=2.4, lean=2, wag=1.2, tail=.4), dict(t=.62, foot=3.4, lean=-3, wag=1.6, eyes='-', tail=1), dict(t=.92, foot=2, lean=-7, wag=.4, eyes='-', tail=1.6),
    dict(t=1, lean=-6, wag=-1.2, tail=1.2), dict(t=.8, hold=0, open=1.4, lean=-3, wag=-1), dict(t=.45, hold=0, open=1, lean=1, wag=-.4), dict(t=.1, hold=0, open=1.6, lean=4, wag=.2), dict(hold=0, back=1, head=LOOKB, eyes='o'), dict(hold=0, back=1, head=LOOKB, eyes='-', open=1.2, wag=.6)]
# ═════ 糖嫂：主街上嗓门最大的，一只壁虎。手指肚本来就粘，拉糖正好；尾巴卷着糖把子；没有眼皮，拿舌头舔眼睛
GEK = ramp(72, .050, [.46, .56, .66, .75, .83, .90], 10); BAND = ramp(14, .046, [.33, .40, .48], 20); SYR = ['#a8602c', '#d08a3a', '#eab254', '#ffdc8c']; FRUIT = [ramp(24, .120, [.40, .50, .60, .70], 16), ramp(58, .105, [.52, .62, .72, .82], 10)]
ROSE = ramp(6, .056, [.42, .51, .60, .69, .77], 26)
WIDE = '.kkkkkk./kdwyyyyk/kddyyyyk/kddyyyyk/kddgyygk/.kkgggk./..kkkk..'; WIDER = '/'.join(q[::-1] for q in WIDE.split('/')).replace('ydwdk', 'ywddk')      # 眼珠子瞟到边上：眼睛瞪大一圈，一大片黄底，黑的全挤在一头
def gek(p=None):
    p = {**dict(head=(41, 28), tilt=4, lean=0, mouth=0, puff=0, gaze=1, turn=0, near=(46, 47), far=(52, 45), pull=1, tail=0, sway=0, lick=0, shut=0, dy=0, yaw=0, side=0, pole=1, wide=0, point=None, snout=0), **(p or {})}
    X, Y = p['head']; L = []; ly = lambda: S(80, 68); d = p['dy']; b = p['lean']; th = p['tilt']; sn = lambda q: ' '.join(','.join(['%.2f' % (float(a[0])+max(0, float(a[0])-X-4)/6*p['snout'])]+a[1:]) for z in q.split() for a in [z.split(',')]); r3 = lambda q: rot(sn(q) if p['snout'] else q, th, X, Y); w = p['sway']; u = p['tail']
    def hand(s, x, y, R, a=0):                                                                          # 手掌小，四根指头，指头肚是圆的
        for ang in (-58, -20, 18, 56): c, z = np.cos(np.radians(ang+a)), np.sin(np.radians(ang+a)); lm(s, f'{x},{y},1 {x+c*2.4},{y+z*2.4},.8 {x+c*3.8},{y+z*3.8},1.25', R[1:], 2)
        v(s, f'{x-2},{y-1.4} {x+.6},{y-1.8} {x+1.8},{y} {x+.4},{y+1.8} {x-1.8},{y+1.4}', R, 2)
    def foot(s, x, R): [lm(s, f'{x},{61.4},1.2 {x+a},{62.2},1 {x+c},{62.1},1.2', R[1:], 2) for a, c in ((-2, -3.6), (2.6, 4), (4.6, 7.2))]
    # 糖把子：一捆草扎在杆上，插满蘸了糖的果子；尾巴绕它两道
    if p['pole'] != 1:                                                                                 # 糖把子甩出去了，另画一张（糖把子_横.png）：尾巴还勾着杆子屁股，或者甩空了翘在后头
        s = ly(); T = {0: '29,53,4.2 21,57,3.4 13,53.6,2.6 9.6,46,2.1 11.4,38.6,1.6 15.4,36,1.3 17.4,38.6,1', 2: '29,53,4.2 22,57.6,3.4 15.4,57,2.7 13.6,52.6,2.1 17.6,49.6,1.7 23.6,50.6,1.5 27,48,1.1'}[p['pole']]; lm(s, ' '.join(f'{float(a)+(u*.6 if k > 2 else 0)},{b_},{c}' for k, (a, b_, c) in enumerate(z.split(',') for z in T.split())), GEK, 4)
        for z in ((('11,48.4 8.4,50 11.4,53 14,51.4', '13.6,56 16,54.6 19.6,56.6 17.6,59') if p['pole'] == 0 else ('14,54 16.6,55 15.4,58.4 13,57', '19,49 21,48.6 21.4,52 19.4,52'))): s.cut(s.a, z, BAND[1])
        L.append(s)
    s = ly(); p['pole'] == 1 and (lm(s, f'29,{53+d*.5},4.2 22.6,57.6,3.2 15.6,56,2.4 13.4,52,1.9', GEK[:4], 4), lm(s, f'20.6,48,1.6 21.4,45,1.4 19,43.4,1.2', GEK[:4], 2)); L.append(s)
    s = ly(); [s.px(16, y_, 'ab', {'a': WOOD[2 if y_ % 23 < 17 else 1], 'b': WOOD[1 if y_ % 31 < 24 else 0]}) for y_ in range(22, 64)]; px, py = 17+w*1.3, 15
    for x, y, r, k in ((-6.4, -4.6, 2.7, 0), (6, -6, 2.5, 1), (-7, 3, 2.4, 1), (6.8, 1.6, 2.9, 0), (-1.4, -9.6, 2.8, 0), (5.4, 8, 2.3, 1), (-5.4, 9, 2.6, 0)):
        lm(s, f'{px+x*.3},{py+y*.5},.8 {px+x},{py+y},.8', WOOD[:3], 1)
    v(s, f'{px-3.4},{py-7} {px},{py-8} {px+3.4},{py-7} {px+4},{py-1} {px+3.2},{py+4} {px+4},{py+10.4} {px},{py+11.6} {px-4},{py+10.4} {px-3.2},{py+4} {px-4},{py-1}', WICK, 4, light=(.42, -.72)); s.line(s.a, f'{px-3.4},{py+4} {px},{py+4.8} {px+3.4},{py+4}', WICK[0]); s.line(s.a, f'{px-1},{py-6} {px-1.4},{py+2}', WICK[1]); s.line(s.a, f'{px+1.6},{py+6} {px+1.8},{py+10}', WICK[1])
    for x, y, r, k in ((-6.4, -4.6, 2.7, 0), (6, -6, 2.5, 1), (-7, 3, 2.4, 1), (6.8, 1.6, 2.9, 0), (-1.4, -9.6, 2.8, 0), (5.4, 8, 2.3, 1), (-5.4, 9, 2.6, 0), (1, 1.4, 2.4, 0)):
        x += px; y += py; v(s, f'{x-r},{y} {x-r*.6},{y-r*.8} {x+r*.3},{y-r} {x+r},{y-r*.2} {x+r*.6},{y+r*.8} {x-r*.4},{y+r}', FRUIT[k], 2, light=(.42, -.8)); s.px(int(x+r*.1), int(y-r*.6), 'w', {'w': '#fff0c8'})
    p['pole'] == 1 and L.append(s); s = ly()
    lm(s, f'13.4,52.6,1.9 16,50.2,1.9 20,49.2,1.7 21,47.4,1.6', GEK, 3); lm(s, f'19.4,43.6,1.2 15.4,42.6,1 {12.6+u},{39.6-abs(u)*.3},.7', GEK, 2); s.cut(s.a, '15.4,48.4 17,48 17.8,52 16,52.4', BAND[1]); p['pole'] == 1 and L.append(s)
    # 远的那条腿、那只手
    s = ly(); lm(s, f'37,{52+d},4 43.4,54.6,3 41.6,60.6,2', GEK[:4], 4); foot(s, 42, GEK[:4]); L.append(s)
    def armof(a, q, R, sd, sh=None): s = ly(); dist = np.hypot(q[0]-a[0], q[1]-a[1]); m = bend(a, q, max(14, dist*1.2), sd); arm(s, f'{a[0]},{a[1]},2.8 {m[0]:.2f},{m[1]:.2f},2.1 {q[0]},{q[1]},1.6', R, 4, sh=sh); hand(s, *q, R, -14 if q[1] < a[1]+6 else 12); return s
    if p['point'] is None and not p.get('mum'): L.append(armof((42+b, 41+d), p['far'], GEK[:4], 1))
    # 身子：细长的梨形，背上一道道深斑
    s = ly(); M = v(s, f'{26+b*.1},{52+d} {27.4+b*.4},{45+d} {31+b*.8},{38+d} {36+b},{35.4+d} {42+b},{36.6+d} {44.4+b*.9},{42+d} {44.6+b*.4},{49+d} 42,{55+d*.4} 35,57 28.6,56', GEK, 8, bias=.02)
    for q in (f'{29+b*.7},{40+d} {33+b*.8},{41+d} {34+b*.8},{43.4+d} {28+b*.5},{43+d}', f'{26.6+b*.3},{47+d} {31+b*.5},{47.6+d} {31.6+b*.4},{50.6+d} {26+b*.2},{50.2+d}', f'27,{53.6+d*.6} 31,53.4 32,55.4 28.6,56'): s.cut(M, q, BAND[1])
    K = v(s, f'{37+b},{39.6+d} {41+b},{38.8+d} {44.6+b},{40.6+d} {45.6+b*.7},{47+d} 45.6,{53+d*.5} 45,57.6! 40.4,56.6 36,58! 34.4,{51+d*.6} {35.6+b*.6},{45+d}', ROSE, 6, sh=GEK[0]); s.line(K, f'{38.6+b*.9},{42+d} 37.4,49 38,56', ROSE[1]); s.line(K, f'{42+b*.8},{42+d} 41.6,49 42.4,55.6', ROSE[1])
    s.cut(K, '37.6,49 41,48.4 41.6,51 40.6,51.4 40.4,54 39.4,54 39,51.6 37.6,51.6', SYR[1]); s.cut(K, f'{41.6+b*.7},{43.6+d} {43.8+b*.7},{43.4+d} {43.6+b*.7},{45.4+d} {42+b*.7},{45.4+d}', SYR[2]); s.line(s.a, f'{36.4+b},{40+d} {33.6+b},{37+d}', ROSE[2]); s.line(s.a, f'35,{49.6+d*.6} 30.6,{50.4+d*.6} 26,{49.4+d*.6}', ROSE[1]); L.append(s)   # 围裙前头糊着糖
    s = ly(); lm(s, f'32.4,{52+d},4.8 38.6,55.2,3.4 35,60.6,2.2', GEK, 5, sh=GEK[0]); s.cut(s.a, '33,49.6 36.4,50.4 35.6,53 32.4,52.4', BAND[2]); foot(s, 35.4, GEK); L.append(s)
    # 头：大嘴咧到耳朵根，喉咙底下鼓得起来
    s = ly(); lm(s, f'{37.4+b},{39+d},4.6 {(38+b+X)/2-.6},{(39+d+Y)/2+1},4 {X-1},{Y+2},4', GEK, 5); L.append(s); h = ly(); m = p['mouth']; g = p['puff']; jw = lambda q: rot(sn(q) if p['snout'] else q, th+m*13, X-3, Y+2)
    if g: v(h, f'{X-3},{Y+3} {X+4},{Y+4} {X+6+g*2},{Y+7+g*2} {X+4+g*2},{Y+9+g*4.4} {X-1},{Y+9+g*4} {X-4},{Y+7}', PALE, 5)
    J_ = v(h, jw(f'{X-6},{Y+1} {X+3},{Y+1.8} {X+8},{Y+1.6} {X+9.2},{Y+3} {X+6.6},{Y+6} {X},{Y+7.4} {X-6},{Y+5.4}'), PALE, 4, bias=-.02)
    if m: h.fill(h.blob(r3(f'{X-4},{Y+1} {X+8.6},{Y+1.2}')+' '+jw(f'{X+7.8},{Y+2} {X+3},{Y+3.6} {X-4},{Y+2.6}')), '#5a2422'); t_ = h.blob(jw(f'{X-2},{Y+1.8} {X+3},{Y+.4} {X+6.4},{Y+1.8} {X+3},{Y+3.6} {X-2},{Y+3.2}')); h.fill(t_, '#c4685e')
    H = v(h, r3(f'{X-8.4},{Y+1.4} {X-8},{Y-3.4} {X-4},{Y-6.6} {X+2},{Y-7} {X+6},{Y-4.6} {X+9.4},{Y-2} {X+10},{Y+.8} {X+8.4},{Y+2.2} {X+3},{Y+2.2} {X-3},{Y+3.2} {X-7},{Y+3.8}'), GEK, 6, bias=.03); h.cast(h.a, GEK[0], 0, 0)
    h.cut(H, r3(f'{X-8},{Y-2.6} {X-5.6},{Y-5.6} {X-4.4},{Y-4.6} {X-6},{Y-.6} {X-8.4},{Y+.4}'), BAND[1]); h.cut(H, r3(f'{X-6.6},{Y+1.6} {X-4},{Y+.4} {X-3},{Y+1.6} {X-5.4},{Y+3.2}'), BAND[2]); h.cut(H, r3(f'{X-.6},{Y-7} {X+2.4},{Y-7} {X+1.6},{Y-5.6} {X-.2},{Y-5.8}'), BAND[1]); h.cut(H, r3(f'{X+6.4},{Y-3} {X+7.8},{Y-2.2} {X+7},{Y-.4} {X+6},{Y-.8}'), BAND[2]); h.line(H, r3(f'{X+8.6},{Y-.4} {X+9},{Y-.2}'), BAND[0])
    if not m: h.line(h.a, r3(f'{X+9.6},{Y+1.8} {X+4},{Y+2.6} {X-2},{Y+3.2} {X-5},{Y+1.2}'), '#5a2c26')
    ex, ey = (int(round(float(q))) for q in r3(f'{X+1},{Y-3}').split(',')); z = z0 = {'k': BAND[0], 'g': '#d88a34', 'y': '#f6c458', 'w': '#fff0c8', 'd': '#241614'}
    E_ = {2: '.kkkkk./kywddyk/kyyddyk/kggyggk/kkgggkk/.kkkkk.', 1: '.kkkkk./kyyywdk/kgggddk/kgggddk/kkgggkk/.kkkkk.', 0: '.kkkkk./kyywdyk/kggddgk/kggddgk/kkgggkk/.kkkkk.', -1: '.kkkkk./kdwyyyk/kddgggk/kddgggk/kkgggkk/.kkkkk.'}[p['gaze']] if not p['shut'] else '......./.kkkkk./kkkkkkk/kgddggk/kkgggkk/.kkkkk.'
    h.px(ex-3, ey-3-p['wide'], WIDE if p['wide'] else E_, z)
    if p['lick']: q = p['lick']; lm(h, r3(f'{X+8.4},{Y+1.8},1.3 {X+11.4},{Y-1.6},1.4 {X+8.6},{Y-6-q*.6},1.5 {X+3+(1-q)*3},{Y-3.8},1.8'), ['#a04a48', '#c4685e', '#dc8a7a'], 2)
    if p['yaw']:                                                                                       # 1 偏过来一点 2 脸正对着我们 3 偏到那边（1 翻过去）；side：眼珠子往哪边，1 右 -1 左 0 正中
        h = ly(); f = p['yaw']; e = p['side']*(-1 if f == 3 else 1); ex_ = lambda x: x+max(0, x-3)/6*p['snout']; o = lambda z: rot(' '.join(f'{X-.5+ex_(float(a.split(",")[0]))},{Y+float(a.split(",")[1])}' for a in z.split()), th*.4, X, Y); f = 2 if f == 2 else 1
        H = v(h, o('-9.6,1 -9,-3.6 -4.6,-6 0,-6.6 4.6,-6 9,-3.6 9.6,1 7,4.8 0,6.6 -7,4.8' if f == 2 else '-8.8,1.4 -8.4,-3.6 -4.4,-6.4 1.6,-7 6.4,-5.4 9.6,-1.8 10,1.4 7.8,4.4 1.6,6 -5.6,4.8'), GEK, 6, bias=.03, sh=GEK[0])
        h.cut(H, o('-8,2.6 -3.6,4 0,4.4 3.6,4 8,2.6 6.6,5.4 0,7 -6.6,5.4' if f == 2 else '9.4,2.6 5,4 -1,4.2 -5.6,3 -5,5.4 1.6,6.4 7.6,4.8'), PALE[2]); h.line(H, o('-8.2,1.8 -4,3.4 0,3.8 4,3.4 8.2,1.8' if f == 2 else '9.8,1.8 5.4,3.4 0,3.6 -4.6,2.6 -6.4,1'), '#5a2c26')
        for z in (('-2,-6.8 2,-6.8 1.2,-4.6 -1.2,-4.6', '-9,1 -7.6,.4 -6.6,2 -8,3', '9,1 7.6,.4 6.6,2 8,3') if f == 2 else ('-8.6,-2.6 -6.2,-5.6 -5.6,-3.6 -7,-.6 -8.8,.4', '2.6,-6.8 5,-6 4.4,-4.6 2.6,-5', '-7,1.4 -4.8,.6 -4,1.8 -6,3')): h.cut(H, o(z), BAND[1])
        for z in (('-1.6,-.4 -1.4,0', '1.6,-.4 1.4,0') if f == 2 else ('5.6,-.2 5.8,.1', '8.4,-.4 8.4,0')): h.line(H, o(z), BAND[0])
        h.cut(H, o('-1.4,-3.6 1.4,-3.6 1.8,-1.4 0,-.8 -1.8,-1.4' if f == 2 else '4,-3.6 6.4,-3.4 7.4,-1.4 5.4,-1.4'), GEK[5])
        big = {2: '.kkkkk./kyddwyk/kyddyyk/kggyggk/kkgggkk/.kkkkk.', 1: '.kkkkk./kyyywdk/kgggddk/kgggddk/kkgggkk/.kkkkk.', 0: '.kkkkk./kyywdyk/kggddgk/kggddgk/kkgggkk/.kkkkk.', -1: '.kkkkk./kdwyyyk/kddgggk/kddgggk/kkgggkk/.kkkkk.'}[e]; small = {2: '.kkk/kddw/kddy/kggg/.kkk', 1: '.kkk/kywd/kgdd/kgdd/.kkk', 0: '.kkk/kwdy/kddg/kddg/.kkk', -1: '.kkk/wdyy/ddgg/ddgg/.kkk'}[e]
        for (x, y), M_ in ((((-6, -3.6), big), ((6, -3.6), big)) if f == 2 else (((8, -3.8), small), ((-.6, -3.4), big))): x, y = (int(round(float(c))) for c in o(f'{x},{y}').split(',')); M_ = {small: M_, big: WIDE if e < 0 else WIDER}[M_] if p['wide'] else M_; h.px(x-len(M_.split('/')[0])//2, y-3-p['wide'], M_, z0)
        if p['yaw'] == 3: t = int(round(X*2))-1; src = np.clip(t-np.arange(80), 0, 79); h.a = h.a[:, src]; h.rgb = h.rgb[:, src]
    if p['turn']: t = int(round(X*2))-1; src = np.clip(t-np.arange(80), 0, 79); h.a = h.a[:, src]; h.rgb = h.rgb[:, src]
    L.append(h)
    if p.get('mum'): z = armof((42+b, 41+d), p['far'], GEK[:4], 1, GEK[0]); h.cast(z.a, GEK[0], 0, 1); L.append(z)
    if p.get('thread'): s = ly(); (a_, c_), (e_, g_) = p['thread'], p['near']; lm(s, f'{a_},{c_},1.2 {(a_+e_)/2-.6},{(c_+g_)/2+1.6},.95 {e_+1},{g_},1.4', SYR, 2); L.append(s)
    if p['pull']:                                                                                      # 两手之间拉着的糖：中间细，坠下去，两头挂着
        (x0, y0), (x1, y1) = (p['near'][0]+2, p['near'][1]), (p['far'][0]+1, p['far'][1]); s = ly(); q = p['pull']; n = [(x0+(x1-x0)*k, y0+(y1-y0)*k+4*q*k*(1-k)*2.4, 1.7-1.0*np.sin(np.pi*k)*min(1, q)) for k in np.linspace(0, 1, 6)]; lm(s, ' '.join(f'{a:.2f},{c:.2f},{max(.95, e):.2f}' for a, c, e in n), SYR, 2); L.append(s)
    if p['point'] is not None:                                                                         # 数糖：胳膊肘坠着，小臂抬平，只伸一根指头，朝缸那边一下一下点
        s = ly(); (x0, y0), (x, y), a = (42+b, 42+d), p['far'], np.radians(p['point']); mx, my = (x0+x)/2-1.4, max(y0, y)+4.4; arm(s, f'{x0},{y0},2.8 {mx},{my},2.2 {x},{y},1.7', GEK, 4, sh=ROSE[0]); v(s, f'{x-2},{y-1.4} {x+.8},{y-1.8} {x+2},{y+.4} {x+.4},{y+2.2} {x-1.8},{y+1.6}', GEK[1:], 2)
        lm(s, f'{x+.6},{y+.8},1.1 {x+3*np.cos(a)},{y+3*np.sin(a)},.9 {x+6*np.cos(a)},{y+6*np.sin(a)},1.35', GEK[1:], 2); lm(s, f'{x+.6},{y+2},1 {x+2.4},{y+3},1', GEK[:4], 1); lm(s, f'{x-.6},{y-1.4},1 {x+.8},{y-3.2},.9', GEK[1:], 1); L.append(s)
    z = armof((36.6+b, 41.4+d), p['near'], GEK, -1 if p.get('mum') == 2 else 1, ROSE[0]); p.get('mum') and h.cast(z.a, GEK[0], 0, 1); L.append(z)
    if p.get('mum') == 2:                                                                                # 按在嘴上的那只手整只糊着糖，指头张开贴在脸上，手腕底下坠一滴。不然手和脸一个颜色，1 倍看不出是手
        s = ly(); x, y = p['near'][0]+2.6, p['near'][1]-.4; C = ['#6e3f28', '#8f5631', '#b0713c', '#cc9450', '#e6bd78']
        for ang, l in ((-164, 5), (-118, 5.8), (-70, 6), (-20, 5.6)): c, z = np.cos(np.radians(ang)), np.sin(np.radians(ang)); lm(s, f'{x+c},{y+z},1.1 {x+c*l*.7},{y+z*l*.7},.8 {x+c*l},{y+z*l},1.5', C, 2, sh=GEK[0])
        v(s, f'{x-2.6},{y-1.4} {x+.4},{y-2.2} {x+2.8},{y-.8} {x+2.4},{y+1.8} {x-.4},{y+2.6} {x-2.6},{y+1.2}', C, 3); lm(s, f'{x+.6},{y+2},1.1 {x+.8},{y+4.4},.8 {x+.8},{y+6},1.2', SYR, 2)
        L.append(s)
    return L
LRP = {0: dict(head=(47, 29.6), lean=1.6, tilt=7, snout=3), 1: dict(yaw=1, side=1, head=(45, 28.8), lean=.9, snout=1.6), 2: dict(yaw=2, head=(39.6, 30.4), lean=-.4, dy=.6), 3: dict(yaw=3, side=-1, head=(34.6, 31), lean=-1.6, snout=1.6, tail=-1, sway=-1.6), 4: dict(turn=1, head=(32, 33.4), lean=-2.6, tilt=9, snout=3, tail=-1, sway=-2.6)}      # 看哪边，脖子就往哪边探
LR = lambda i, **k: {**dict(near=(45, 47.4), far=(51, 45.6), pull=.7), **LRP[i], **k}; TB = lambda **k: {**dict(pole=2, pull=0, head=(43, 21.6), tilt=-8, mouth=2.4, lean=2.4, near=(49.6, 33), far=(60, 32.4), gaze=1), **k}; TC = lambda **k: {**dict(near=(42, 51), pull=0, head=(46.6, 24.4), tilt=9, lean=3, dy=.4, gaze=1), **k}
TANG = [ # 0 1 拉糖　2 扭头看另一头　3 4 吸气　5 6 喊　7 喊完　8 9 舔眼睛
    dict(near=(45, 47.4), far=(51, 45.6), pull=.7), dict(near=(42.6, 46.4), far=(56, 43.4), pull=1.5, head=(41, 28.4), tail=1.4, dy=.4), dict(near=(44.6, 47.6), far=(51, 46), pull=.8, turn=1, head=(40, 28), tail=-1),
    dict(near=(44, 49), far=(50, 48), pull=.6, head=(39, 27.6), tilt=-8, lean=-1.4, puff=.5, tail=1), dict(near=(41, 50), far=(48.4, 49.4), pull=0, head=(37.6, 26.4), tilt=-16, lean=-2.6, puff=1.5, shut=1, tail=2, sway=-.6, dy=-.6),
    dict(near=(42, 50), far=(55, 45), pull=0, head=(44.4, 29), tilt=-6, lean=2.6, mouth=2.7, tail=-2, sway=.8, gaze=1), dict(near=(41.4, 51), far=(55.6, 44), pull=0, head=(45, 28.2), tilt=-10, lean=3, mouth=3.1, tail=1, sway=0, gaze=1), dict(near=(44, 48.6), far=(50.6, 47), pull=.5, head=(41, 28.4), gaze=0, tail=0),
    dict(near=(45, 47.4), far=(51, 45.6), pull=.7, lick=.4, gaze=0), dict(near=(45, 47.4), far=(51, 45.6), pull=.8, lick=1, gaze=0, tail=1),
    # 头慢慢转 10 偏右 11 正对着 12 偏左（两头就是 0 和 2）　眼睛先瞟回来 13 偏右 14 正对着 15 偏左 16 左
    LR(1), LR(2), LR(3), LR(1, wide=1), LR(2, side=1, wide=1), LR(3, side=1, wide=1), LR(4, gaze=-1, wide=1),
    # 横过来挡着 17 甩 18 接住 19 往下一压 20 稳住　数糖 21 探头 22 23 24 点 25 愣住
    TB(pole=0, head=(43, 25), tilt=-4, mouth=1, near=(41, 37), far=(50, 31), lean=1), TB(), TB(near=(49.6, 34), far=(60, 34.4), head=(43.6, 22.4), tilt=-4, mouth=2.8, lean=3, dy=.6, tail=-1.6), TB(tail=1, mouth=2),
    TC(far=(61, 40), point=4), TC(far=(63.4, 41.4), point=26, tilt=12), TC(far=(60.6, 42), point=34, tilt=14, head=(46.4, 25.4)), TC(far=(61.6, 37), point=-20, tilt=6), dict(near=(43, 48), far=(55, 41), pull=0, head=(42.4, 25), tilt=-6, lean=-.6, mouth=.9, gaze=0, tail=2),
    LR(0), LR(4),      # 26 往右探着 27 往左探着
    # 听音乐盒，眯着眼跟着晃：28 晃到右 29 正中 30 晃到左
    dict(near=(45.4, 47), far=(51.6, 45), pull=.6, head=(42.8, 29.2), tilt=15, lean=1.2, shut=1, tail=-1, sway=-.5), dict(near=(45, 47.6), far=(51, 45.8), pull=.8, head=(41, 27.6), tilt=3, shut=1),
    dict(near=(44.4, 47.4), far=(50.4, 45.4), pull=.6, head=(39, 28.4), tilt=-10, lean=-1.2, shut=1, tail=1.4, sway=.5)]
# ═════ 店嫂：车马店的，一只沙地仓鼠。腮帮子里永远存着粮，嚼着跟你说话；叉腰站着，抓草喂牛
HAM = ramp(66, .056, [.36, .45, .55, .65, .74, .82], 20); HAMB = ramp(74, .034, [.58, .68, .77, .85, .91], 10); OLIVE = ramp(104, .032, [.40, .47, .55, .63, .71], -26); HAY = ramp(80, .076, [.50, .60, .70, .79, .87], 8); PAW = ramp(34, .058, [.50, .60, .70, .78], 14)
def hay(s, x, y, w, h, k=1):
    """一抱干草：底下一团，外头一根根往外支"""
    v(s, f'{x-w},{y+h} {x-w*.7},{y+h*.2} {x-w*.1},{y-h*.5} {x+w*.6},{y+h*.1} {x+w},{y+h}', HAY, 4, light=(.4, -.75))
    for a, b, c, e, r in ((-.9, .9, -1.25, .3, 1), (-.5, .2, -.9, -.6, 3), (0, 0, .2, -1.1, 3), (.4, .3, .95, -.5, 4), (.7, .8, 1.35, .5, 2), (-.3, .6, .3, .1, 1), (.1, .8, .7, .4, 1), (-.7, .7, -.2, .4, 3)): lm(s, f'{x+w*a},{y+h*b},.7 {x+w*(a+c)/2},{y+h*(b+e)/2-.4*k},.7 {x+w*c},{y+h*e},.6', [HAY[r]]*3, 1)
def dian(p=None):
    p = {**dict(head=(37, 27), tilt=0, lean=0, dy=0, near=None, far=None, chew=0, shut=0, back=0, hold=0, fly=None, mouth=0, sway=0, heap=1, seed=0), **(p or {})}
    L = []; ly = lambda: S(80, 68); X, Y = p['head']; b = p['lean']; d = p['dy']; w = p['sway']; th = p['tilt']; r3 = lambda q: rot(q, th, X, Y)
    def paw(s, x, y, R, a=0):
        for g in (-46, 0, 44): c, z = np.cos(np.radians(g+a)), np.sin(np.radians(g+a)); lm(s, f'{x},{y},1 {x+c*2.9},{y+z*2.9},.9', R, 2)
        v(s, f'{x-1.9},{y-1.5} {x+.6},{y-1.8} {x+1.8},{y+.2} {x+.3},{y+1.9} {x-1.8},{y+1.2}', R, 2)
    def armof(a, q, sd, R, sh=None, r=3.3):
        s = ly(); m = bend(a, q, max(13.5, np.hypot(q[0]-a[0], q[1]-a[1])*1.16), sd); arm(s, f'{a[0]},{a[1]},{r} {m[0]:.2f},{m[1]:.2f},{r-.7} {q[0]},{q[1]},1.8', R, 4, sh=sh); paw(s, *q, PAW, np.degrees(np.arctan2(q[1]-m[1], q[0]-m[0]))); return s
    # 短尾巴、远的那只脚、远的胳膊
    s = ly(); lm(s, f'25,55,2.4 {21.4-w*.4},{55.4-w*.3},1.9 {19-w},{53.4-w*.5},1.2', HAM[:5], 3); lm(s, '39,60,2 41.4,61.8,1.4 45,62.1,1.2', PAW[:3], 2); L.append(s)
    if p['far']: L.append(armof((42+b, 41+d), p['far'], 1, HAM[:5]))
    # 身子：上窄下宽，一大坨，肚子往前腆
    s = ly(); M = v(s, f'{22.6+b*.1},{56+d*.3} {21.8+b*.2},{49+d*.6} {25+b*.6},{41+d} {30+b},{34+d} {40+b},{33+d} {45+b*.9},{39+d} {48.4+b*.5},{47+d*.6} {48.6+b*.2},{55+d*.3} 44,60.6 35,61.6 26.6,60.4', HAM, 9, bias=.02)
    s.cut(M, f'{24+b*.7},{42+d} {28+b*.9},{36+d} {30+b*.9},{36.6+d} {27+b*.6},{44+d} {24.6+b*.3},{52+d*.5} {22.6+b*.2},{52+d*.5}', HAM[1])                                          # 背上一道深的
    K = v(s, f'{38+b},{38+d} {43+b},{37.6+d} {46+b*.8},{42+d} {49+b*.5},{48+d*.6} {49.4+b*.2},{54+d*.3} 47.6,59.4! 43,58.4 39,60! 34.6,58.8 31,59.8! {31.4+b*.3},{52+d*.4} {34.4+b*.7},{44+d}', OLIVE, 6, sh=HAM[0])
    for q in (f'{39+b*.8},{43+d} 37,50 36.6,57.6', f'{44.6+b*.7},{42+d} 45.4,50 44,57'): s.line(K, q, OLIVE[1])
    s.line(K, f'{41.6+b*.8},{41+d} 42.4,48', OLIVE[4]); s.line(K, '34.4,54 33.4,58', OLIVE[1]); s.line(K, '46.8,50 46.4,56.4', OLIVE[4]); s.cut(K, f'{39.6+b*.8},{43.4+d} {43+b*.8},{43+d} {43.4+b*.8},{46+d} {41+b*.8},{46.6+d}', OLIVE[2]); s.fill(s.blob('40,57 44.6,56.6 45.4,58.4 41,59') & K, HAY[1]); s.cut(K, '37.4,50 43.4,49.6 43,54 38,54.4', OLIVE[1]); s.line(K, '37.4,49.8 40.4,50.4 43.4,49.4', OLIVE[4])
    s.line(s.a & ~K, f'{34.6+b*.7},{45.6+d} 29,{47.4+d*.6} 23,{47+d*.6}', OLIVE[1]); s.line(s.a & ~K, f'{36.6+b},{39+d} {33+b},{34+d}', OLIVE[2]); L.append(s)
    s = ly(); lm(s, '31.6,60.2,2.2 34.6,61.9,1.5 38.4,62.1,1.2', PAW, 2); L.append(s)
    # 头：没脖子，两只腮帮子比脸还宽
    s = ly(); c1 = p['chew']; e = ly()
    v(e, r3(f'{X-6.6},{Y-5} {X-8.6},{Y-9.4} {X-5.6},{Y-12} {X-2.2},{Y-10.4} {X-1.8},{Y-6}'), HAM[:5], 3); e.cut(e.a, r3(f'{X-6.2},{Y-6.6} {X-6.8},{Y-9.2} {X-5},{Y-10} {X-3.6},{Y-8.6} {X-3.8},{Y-6.4}'), PAW[1])
    v(s, r3(f'{X+1.4},{Y-6} {X+1.6},{Y-9.8} {X+4},{Y-10.6} {X+5.6},{Y-8.4} {X+4.8},{Y-5}'), HAM[:4], 2)
    H = v(s, r3(f'{X-10.4},{Y+3} {X-9.4},{Y-3.4} {X-4.4},{Y-7.6} {X+2.6},{Y-7.6} {X+7.4},{Y-3.6} {X+10.6},{Y+.6} {X+9.6},{Y+3.8} {X+5.6},{Y+7} {X-1},{Y+9.4} {X-7.6},{Y+8}'), HAM, 8, sh=HAM[0], bias=.03)
    s.cut(H, r3(f'{X-3},{Y-7.6} {X+1.6},{Y-7.8} {X+4.4},{Y-4.6} {X+2.8},{Y-4.2} {X-1.4},{Y-5.8}'), HAM[2])                                        # 额头一道深的
    s.fill(s.blob(r3(f'{X+2.6},{Y+1.4} {X+7.6},{Y+.8} {X+10.4},{Y+1.8} {X+8.6},{Y+4.8} {X+4.4},{Y+6.4} {X+1.4},{Y+4.4}')) & s.a, HAMB[2])
    C = v(s, r3(f'{X-7.6-c1*.3},{Y+3.4} {X-5},{Y-.4} {X-.4},{Y-.2} {X+3+c1*.6},{Y+3} {X+2.8+c1},{Y+7.4+c1*.4} {X-1.6},{Y+10+c1*.6} {X-6.4},{Y+8.4}'), HAMB, 6, light=(.42, -.72), sh=HAM[1])
    ex, ey = (int(round(float(q))) for q in r3(f'{X+3.4},{Y-1.8}').split(',')); z = {'k': '#2a1814', 'w': '#ffeccc', 'o': HAM[1], 'b': '#5a3420'}
    s.px(ex-1, ey-2, '.kkk/kkwk/kkkk/.bk.' if not p['shut'] else '..../..../kkkk/o..o', z)
    nx, ny = (int(round(float(q))) for q in r3(f'{X+10},{Y+.6}').split(',')); s.px(nx-1, ny-1, 'pp/pq', {'p': PAW[2], 'q': PAW[0]})
    if p['mouth']: v(s, r3(f'{X+4.6},{Y+4} {X+8.8},{Y+3} {X+8},{Y+5.4+p["mouth"]} {X+5},{Y+6+p["mouth"]}'), ['#5a2422', '#5a2422', '#8a3c38'], 1); q = [int(round(float(a))) for a in r3(f'{X+7.4},{Y+3.8}').split(',')]; s.px(q[0], q[1], 'ww/ww', {'w': '#ffeccc'})
    else: s.line(s.a, r3(f'{X+9},{Y+3} {X+6.6},{Y+4.4} {X+4},{Y+3.8}'), '#6a3c2c'); q = [int(round(float(a))) for a in r3(f'{X+7.2},{Y+4.6}').split(',')]; s.px(q[0], q[1], 'ww', {'w': '#ffeccc'})
    o = ly(); o.a = e.a.copy(); o.rgb = e.rgb.copy(); hs = [s, o]; k = ly(); lm(k, r3(f'{X-4},{Y-7},.7 {X-9},{Y-9.6},.7 {X-13.4},{Y-9.8},.6'), [HAY[3]]*3, 1); lm(k, r3(f'{X-12},{Y-9.9},1 {X-14},{Y-10.6},.8'), [HAY[4]]*3, 1); hs.append(k)      # 耳朵后头别着一根草
    if p['back']:
        t = int(round(X*2))-1; src = np.clip(t-np.arange(80), 0, 79)
        for h in hs: h.a = h.a[:, src]; h.rgb = h.rgb[:, src]
    L += hs
    if p['heap']: s = ly(); hay(s, 53, 57.4, 9.4, 6); s.erase(np.arange(68)[:, None]+np.zeros((68, 80), int) > 63); L.append(s)
    if p['hold']: s = ly(); q = p['near']; hay(s, q[0]+2.6, q[1]-3.6, 7.6*p['hold'], 6, 0); L.append(s)
    if p['seed']: s = ly(); x, y = p['near']; v(s, f'{x-.6},{y-4} {x+1},{y-7} {x+3.4},{y-7.4} {x+4.6},{y-5} {x+3.4},{y-1.8} {x+.6},{y-1.4}', [HAY[1], HAY[2], HAY[4]], 2); s.line(s.a, f'{x+1},{y-3} {x+2.6},{y-6}', HAY[0]); L.append(s)      # 指头捏着一粒谷
    if p['near']: L.append(armof((31.6+b, 41+d), p['near'], 1, HAM, HAM[0]))
    else:                                                                                              # 叉着腰：胳膊肘往后撑出去
        s = ly(); arm(s, f'{30.6+b},{40.6+d},3.4 {22.6+b*.6-w*.3},{45+d},2.8 {29.4+b*.4},{49.6+d*.6},1.8', HAM, 4, sh=HAM[0]); paw(s, 29.8+b*.4, 49.6+d*.6, PAW, 20); L.append(s)
    if p['fly']:
        s = ly()
        for x, y, a, l, k in p['fly']:                                                                  # 一根根草：长短、粗细、亮暗都不一样，两根一撮的只有几处
            c, z = np.cos(np.radians(a))*l, np.sin(np.radians(a))*l; lm(s, f'{x-c},{y-z},.75 {x+z*.18},{y-c*.18+.5},.85 {x+c},{y+z},.7', [HAY[k]]*3, 1)
            if l > 2.7: lm(s, f'{x-c*.2+z*.5},{y-z*.2+c*.5},.7 {x+c*.8+z*.5},{y+z*.8+c*.5},.65', [HAY[max(1, k-2)]]*3, 1)
        L.append(s)
    return L
DIAN = [ # 0 1 叉腰嚼着　2 眨眼　3 4 扭头看店里　5～8 弯腰 抓 抱起来　9～11 撒出去　12 13 拍手　14 站回来
    dict(far=(47, 48)), dict(far=(47, 48.6), chew=1.2, dy=.6, head=(37, 27.6), sway=1), dict(far=(47, 48.4), chew=.4, shut=1, dy=.4, head=(37, 27.4)), dict(far=(47, 48), back=1, head=(35, 27), sway=-1), dict(far=(47, 48.6), back=1, chew=1.2, head=(35, 27.6), dy=.6, sway=.6),
    dict(near=(47, 49.6), far=(50, 50), head=(40.4, 29.6), tilt=9, lean=3, dy=1), dict(near=(49.4, 54.4), far=(54, 55), head=(44.6, 34.6), tilt=20, lean=7, dy=3.4, sway=1.6), dict(near=(47.4, 48), far=(54, 47), head=(40, 29.4), tilt=6, lean=3, dy=1, hold=1, sway=.6), dict(near=(42, 46), far=(49.6, 44.6), head=(35.4, 27), tilt=-5, lean=-2, hold=1, sway=-1.4),
    dict(near=(51, 41), far=(54.6, 42), head=(40.4, 27.4), tilt=3, lean=3.4, mouth=1, fly=((58.6, 35, -34, 3.4, 4), (64.4, 33.4, -12, 2.2, 3), (66.4, 38.6, 14, 3, 4), (60.6, 39.8, 46, 1.8, 2), (59.6, 44, 30, 2.8, 3), (70, 36.6, -40, 1.6, 4), (65, 43, 70, 2, 2), (71, 41.6, 8, 2.4, 3))), dict(near=(51.4, 43.6), far=(54.4, 45), head=(40.4, 28), tilt=5, lean=3, mouth=1.2, fly=((62.4, 37.6, -8, 3.4, 4), (68, 35.6, 18, 2.2, 3), (71, 41, 38, 3, 4), (63.4, 44, 66, 1.8, 2), (64, 49.4, 12, 2.8, 3), (74, 38.4, -12, 1.6, 4), (69, 47.6, 40, 2, 2), (74.4, 46.6, 30, 2.4, 3))), dict(near=(47, 47), far=(51, 47.6), head=(38.6, 27.8), tilt=3, lean=1.6, fly=((65, 43.6, 16, 3.4, 4), (70, 42, 44, 2.2, 3), (73, 48.6, 12, 3, 4), (66, 52, 30, 1.8, 2), (65.6, 60, -6, 2.8, 3), (75.4, 44.6, 20, 1.6, 4), (70.4, 56.4, 14, 2, 2), (75, 56, -10, 2.4, 3))),
    dict(near=(46, 45.4), far=(48.4, 43.4), head=(37.4, 27.4), chew=.8, fly=((66, 53.4, 40, 3.4, 4), (71, 52, 20, 2.2, 3), (73, 58.6, -8, 3, 4), (65, 61.4, 4, 2.8, 3), (75.4, 54.6, 34, 1.6, 4), (69.4, 62, -6, 2, 2), (75, 62, 6, 2.4, 3))), dict(near=(45.6, 43.4), far=(48.6, 46.4), head=(37.4, 27.6), chew=.2, shut=1, dy=.3, fly=((67, 60.8, 8, 3.4, 4), (72, 60.4, -12, 2.2, 3), (73, 61.6, 3, 3, 4), (64.6, 61.4, 4, 2.6, 3), (69.6, 61.8, -4, 2, 2))), dict(far=(47, 48.4), head=(37, 27.4), dy=.3)]
# ═════ 鞭叔：赶车的，一只老犰狳（原来是穿山甲，跟路人 18 太像，换了）。鞭子就是自己的尾巴，尖上接一截皮绳；弓着背，两手揣在胸前走路。掉头先缩成一团，再朝那边展开
SCL = ramp(54, .054, [.25, .34, .44, .55, .66, .77], 24); PSK = ramp(44, .056, [.46, .57, .68, .77, .85], 18); SCF = ramp(82, .030, [.54, .64, .74, .83, .90], 8); ROLL = ramp(350, .070, [.34, .42, .51, .60, .69], 26); LASH = ['#4a3026', '#6c4835', '#92694c']
def scale(s, x, y, a, l, w, k, R=SCL):
    """一片鳞：根宽尖窄，尖朝 a。根那头压在上一片底下所以暗，越往尖越亮；底下那片上落一圈暗。支出身子的尖不描暗，轮廓才是锯齿"""
    c, z = np.cos(np.radians(a)), np.sin(np.radians(a)); q = lambda u, t: f'{x+u*l*c-t*w*z:.2f},{y+u*l*z+t*w*c:.2f}'; sh = lambda e, f=1.: ' '.join((q(-.5, -.8*f), q(.0, -1*f), q(.5+e, -.6*f), q(1.12+e, 0)+'!', q(.5+e, .6*f), q(.0, 1*f), q(-.5, .8*f)))
    s.fill(s.blob(sh(1.1/l, 1+.9/w)) & s.a, R[max(0, k-2)]); g = s.blob(sh(0)); s.fill(g, R[k]); s.cut(g, f'{q(-.6, -1.2)} {q(-.6, 1.2)} {q(.0, 1.2)} {q(.16, 0)} {q(.0, -1.2)}', R[k-1])
    t = -1 if z*.4+c*.9 > 0 else 1; s.cut(g, f'{q(.24, -.1*t)} {q(.2, 1*t)} {q(.6, .8*t)} {q(1.2, 0)} {q(.7, -.16*t)}', R[min(5, k+1)])                 # 朝光的半边尖
def bands(s, pts, ts, deep, inside, tone, bulge=1.3, back=.6):
    """一圈一圈的宽甲，横着箍在背上。pts 从尾往头，尾那头先画，前一圈压着后一圈。deep = 往肚子那边箍多深，两头浅中间深；外沿每圈鼓一点"""
    c, nn = spine(pts); N = len(c)-1; C = np.array(inside, float); P_ = lambda t: c[min(N, max(0, int(round(t*N)))), :2]
    for i in range(len(ts)-1):
        a, b = P_(ts[i]-.035), P_(ts[i+1]); m = (a+b)/2; k = lambda p, u: p+(C-p)/np.hypot(*(C-p))*u; f = lambda p: f'{p[0]:.2f},{p[1]:.2f}'; g = deep*(1-.35*abs(2*(i+.5)/(len(ts)-1)-1)); w = (a-b)/max(.1, np.hypot(*(a-b)))*back
        j = tone(i); q = v(s, ' '.join(map(f, (k(a, -.3), k(m, -bulge), k(b, -.5), k(b, g*.5)+w*.6, k(b, g)+w, k(m, g+1.3)+w, k(a, g)+w, k(a, g*.5)+w*.6))), SCL[max(1, j-2):j+1], 3, sh=SCL[1], clean=2)
        s.line(q, ' '.join(map(f, (k(b, .8)+w*.7, k(b, g*.5)+w*1.3, k(b, g-1)+w*1.7))), SCL[min(5, j+1)]); s.line(q, ' '.join(map(f, (k(a, 1), k(a, g*.5)+w*.4, k(a, g)+w*.6))), SCL[max(0, j-4)])
def rings(s, pts, ts, tone, R=SCL):
    """尾巴上的箍：从梢往根画，一节套一节，每节前沿亮、后沿暗"""
    c, nn = spine(pts); N = len(c)-1
    for i in range(len(ts)-1):
        a, b = (min(N, max(0, int(round(t*N)))) for t in (ts[i]+.04, ts[i+1])); p, q, n0, n1 = c[a, :2], c[b, :2], nn[a], nn[b]; w0, w1 = c[a, 2]*.94+.2, c[b, 2]*1.06+.8; m = (p+q)/2; nm = (n0+n1)/2; wm = (w0+w1)/2+.3; f = lambda z: f'{z[0]:.2f},{z[1]:.2f}'; e = 1 if n1[1]*.8-n1[0]*.5 < 0 else -1
        g = v(s, ' '.join(map(f, (p-n0*w0, m-nm*wm, q-n1*w1, q+n1*w1, m+nm*wm, p+n0*w0))), R[max(0, tone(i)-2):tone(i)+2], 2, sh=R[0], clean=2); s.line(g, f'{f(q-n1*w1*.8)} {f(q+n1*w1*.8)}', R[min(5, tone(i)+1)]); s.line(g, f'{f(q+n1*e*w1*.2)} {f(q+n1*e*w1*.8)}', R[5])
def shingle(s, pts, rows, inside, l, w, tone):
    """顺着一条线（从尾往头）铺鳞。rows = [(往里挪多少, 外撇几度, 哪几处)]，尾那头先画，一片压一片。inside = 身子里头的一点；tone(x, y) = 亮几档"""
    c, nn = spine(pts); N = len(c)-1; J_ = []
    for o, out, ts in rows:
        for t in ts:
            k = int(round(t*N)); p = c[k, :2]; n = nn[k]; n = -n if np.dot(n, np.array(inside)-p) > 0 else n; f = c[max(0, k-2), :2]-c[min(N, k+2), :2]; f = f/np.hypot(*f); f = f*np.cos(np.radians(out))+n*np.sin(np.radians(out)); J_.append((t, *(p-n*o), np.degrees(np.arctan2(f[1], f[0]))))
    for t, x, y, a in sorted(J_, key=lambda q: q[0]): scale(s, x, y, a, l, w, tone(x, y))
REST = ((27, 54), (16.6, 53), (10.6, 44), (12.4, 32.6), (18.6, 24)); LAX = ((18.6, 24), (23, 18.4), (28, 21.6), (27.6, 32))
UPT = ((27.6, 51), (18, 53), (11.4, 46), (12, 35), (17.4, 27)); UPL = ((17.4, 27), (21, 20.4), (26.4, 22.4), (26.4, 32))
def bian(p=None):
    p = {**dict(sit=1, head=(43, 31), tilt=8, lean=0, dy=0, tail=REST, lash=LAX, shut=0, tongue=0, feet=((33, 0), (39, 0)), pop=0, ball=0, flip=0, hands=0, mouth=0, point=None), **(p or {})}
    L = []; ly = lambda: S(80, 68); X, Y = p['head']; b = p['lean']; d = p['dy']; r3 = lambda q: rot(q, p['tilt'], X, Y)
    def tail():
        s = ly(); T = p['tail']; W = (4.2, 3.7, 3, 2.3, 1.5); pts = ' '.join(f'{x},{y},{w}' for (x, y), w in zip(T, W)); lm(s, pts, SCL[:4], 4); rings(s, pts, (1, .86, .72, .57, .41, .24, .06), lambda i: 3)      # 尾巴：一节套一节的箍，从梢往根画
        e = ly(); lm(e, ' '.join(f'{x},{y},{w}' for (x, y), w in zip(p['lash'], np.linspace(1.15, .9, len(p['lash'])))), LASH, 1); x, y = T[-1]; v(e, f'{x-1.9},{y-1.6} {x+1.7},{y-1.8} {x+1.9},{y+1.4} {x-1.6},{y+1.8}', SCF[:3], 1); L.append(e); L.append(s)
        if p['pop']:
            x, y = p['lash'][-1]; s = ly(); [lm(s, f'{x+a*.35},{y+c*.35},{w_} {x+a},{y+c},.7', ['#5c3422', '#7a4628', '#7a4628'], 1) for a, c, w_ in ((3.6, -4, .9), (3.4, 3.4, .8), (-3.4, -4.4, .8), (-1.6, 4.6, .7))]; v(s, f'{x-1.6},{y-.4} {x},{y-1.8} {x+1.8},{y+.2} {x+.2},{y+1.7}', ['#f0b040', '#ffd860', '#fff2b0'], 1); L.append(s)
    if p['ball']:                                                                                      # 缩成一团：尾巴绕过来盖住脸
        s = ly(); k = p['ball']; M = v(s, f'20,54 22.6,45 30,{40.6-k} 39,{41-k} 46.6,46 49,54 46,60.4 38,62 28,62 22,59.6', SCL, 9, bias=.02)
        bands(s, f'23,60.4,1 21,53,1 25,{45.4-k*.5},1 33,{41-k},1 41,{41.6-k*.8},1 47,47.4,1 48.4,53,1', (0, .16, .31, .46, .61, .76, .9), 13, (35, 58), lambda i: (3, 3, 4, 5, 5, 4)[i])
        e = ly(); T = lm(e, '22.4,58.6,2.8 30,60,3 39,59.2,2.8 45.6,54.6,2.2 47.4,49,1.5', SCL[:4], 4, sh=SCL[0])
        rings(e, '47.4,49,1.5 45.6,54.6,2.2 39,59.2,2.8 30,60,3 22.4,58.6,2.8', (0, .17, .35, .54, .74, .96), lambda i: (4, 4, 3, 3, 2)[i])
        e.a[64:] = False; f = ly(); lm(f, '47.4,49.6,1 50,45.4,.9 48.4,41.6,.9 45,41,.8', LASH, 1); L += [f, s, e]
    else:
        tail()
        if p['sit']:                                                                                   # 坐着的铺盖卷
            s = ly(); M = v(s, '17.6,59.6 19,55.6 23,55 38,55.2 40.4,57 40.6,61.4 38.6,63.4 21,63.4 18,62.4', ROLL, 4); s.fill(s.blob('17.8,59.4 19.6,55.8 22.8,56.4 24,59.6 22.6,63 19.4,63') & M, ROLL[3]); s.line(M, '19.4,59.6 20.6,57.8 22.2,59 21.6,61.2 20,61.4', ROLL[1]); s.line(M, '28,55 29,59 28.4,63.4', LASH[2]); s.line(M, '35.4,55.2 36.4,59 35.8,63.4', LASH[2]); s.line(M, '30.4,57 34,57.2', ROLL[4]); L.append(s)
        def leg(x, up, near):
            """大腿外头有鳞，膝盖往下是软皮；膝盖圆的，亮一块"""
            s = ly(); R = PSK[:4] if near else PSK[:3]
            if p['sit']: a = 0 if near else 4; hx, hy, kx, ky, fx, fy = 31+a*.6, 53+d, 41+a, 52+d*.6, 41.4+a, 62.
            else: fx, fy = x, 62.-up; hx, hy = (33 if near else 37)+b*.3, 50+d; kx, ky = (hx+x)/2+2.4+up*.4, 55.6+d*.5-up*.5
            m = lm(s, f'{hx},{hy},4.6 {(hx+kx)/2},{(hy+ky)/2-.4},4.3 {kx},{ky},3.5 {(kx+fx)/2-.2},{(ky+fy)/2},2.6 {fx-.6},{fy-1.8},2.1', R, 4, sh=SCL[0]); s.cut(m, f'{kx-.8},{ky-2.8} {kx+2.2},{ky-2} {kx+2.4},{ky+.6} {kx+.4},{ky+.4}', R[-1]); s.line(m, f'{kx-2.6},{ky+3} {kx-1},{ky+2.6} {kx+.6},{ky+3.4}', R[0])
            if near: s.line(m, f'{hx+1},{hy-4.4} {(hx+kx)/2+.6},{(hy+ky)/2-4.2} {kx+.6},{ky-3.4}', R[-2]); s.line(m, f'{hx-3},{hy+2} {hx},{hy+3.8} {(hx+kx)/2+.4},{(hy+ky)/2+3.4}', R[0])
            v(s, f'{fx-2.6},{fy-1.4} {fx+1},{fy-2} {fx+4.4},{fy-.4} {fx+4.8},{fy+1.4} {fx-2.4},{fy+1.4}', PSK[:4] if near else PSK[:3], 2); s.line(s.a, f'{fx+3},{fy-.4} {fx+3.4},{fy+1}', PSK[0]); return s
        L.append(leg(p['feet'][1][0], p['feet'][1][1], 0))
        # 身子：弓着的背全是鳞，肚皮是光的
        s = ly(); B = v(s, f'{26+b*.2},{55+d} {24+b*.3},{47+d} {26.4+b*.6},{39.6+d} {31.6+b*.9},{34.4+d} {38+b},{32.6+d} {43.4+b},{35+d} {45+b*.8},{42+d} {44.4+b*.4},{49.6+d} 40.6,{55.4+d*.4} 30,{57+d*.4}', PSK, 7, bias=.04, sh=SCL[0])
        s.cut(B, f'{41+b},{37+d} {44.4+b*.9},{38+d} {44.8+b*.7},{44+d} {42+b*.6},{46+d}', PSK[4]); [s.line(B, f'{38.6+b*.6},{y+d} {42+b*.6},{y+1.4+d} {45+b*.5},{y+.4+d}', PSK[1]) for y in (47.4, 51)]                     # 肚皮上两道褶
        bands(s, f'{21},{55.6+d*.5},1 {23+b*.2},{49.6+d},1 {25+b*.6},{41.6+d},1 {30.6+b*.9},{34.8+d},1 {39.4+b},{31.6+d},1 {43+b},{33+d},1', (0, .17, .33, .49, .65, .8, .97), 11.4, (39, 49+d), lambda i: (3, 3, 4, 4, 5, 5)[i]); L.append(s); L.append(leg(p['feet'][0][0], p['feet'][0][1], 1))
        # 头：尖尖一个长嘴，头顶的鳞一直盖到眉毛；脖子上一条旧围巾
        s = ly(); lm(s, f'{39+b},{37+d},4.6 {(40+b+X)/2},{(36+d+Y)/2},4.2 {X-1},{Y+1},4', PSK, 5); L.append(s); h = ly()
        if p['tongue']: q = p['tongue']; lm(h, r3(f'{X+12},{Y+3.4},.7 {X+14+q*2},{Y+4.4+q},.7 {X+14.6+q*3},{Y+7+q*2},.7'), ['#a85a54', '#c4746a'], 1)
        if p['mouth']: g_ = p['mouth']; v(h, r3(f'{X+.6},{Y+3.6} {X+6},{Y+4.4} {X+10.6},{Y+4+g_} {X+10},{Y+5.8+g_} {X+5},{Y+7+g_*.6} {X},{Y+6.4}'), PSK[1:], 2); h.fill(h.blob(r3(f'{X+2},{Y+3.6} {X+11},{Y+3.4} {X+10},{Y+4.2+g_} {X+5},{Y+5.2+g_*.6}')), '#4a221e'); h.line(h.a, r3(f'{X+4.6},{Y+4.6+g_*.5} {X+8.4},{Y+4+g_*.8}'), '#b4645a')      # 说话：长嘴底下张开一道
        H = v(h, r3(f'{X-7},{Y+1.6} {X-6},{Y-4} {X-1},{Y-6.6} {X+4},{Y-4.8} {X+9},{Y-.4} {X+13},{Y+2.4} {X+12.4},{Y+4.4} {X+6},{Y+5.4} {X},{Y+6} {X-5},{Y+5}'), PSK, 6, sh=SCL[0], bias=.02)
        ex, ey = (int(round(float(q))) for q in r3(f'{X+2.4},{Y+.2}').split(',')); h.px(ex-1, ey-1, '.kk/kwk/.kk' if not p['shut'] else '.../kkk/...', {'k': '#2a1814', 'w': '#ffeccc'})
        h.line(H, r3(f'{X+11.4},{Y+3.8} {X+6},{Y+4} {X+2.4},{Y+3.4}'), PSK[0]); h.line(H, r3(f'{X+12},{Y+2.2} {X+12.4},{Y+2.6}'), SCL[1]); h.cut(H, r3(f'{X-1.8},{Y+1} {X-.4},{Y+.4} {X},{Y+2.4} {X-1.4},{Y+3.2}'), PSK[1]); h.line(H, r3(f'{X+6},{Y-.8} {X+9.6},{Y+1.2}'), PSK[4])
        k = ly(); q = v(k, f'{X-5.6},{Y+4.4} {X-1.6},{Y+5.2} {X+2.4},{Y+5.2} {X+3},{Y+8} {X-.6},{Y+9.8} {X-5},{Y+8.6}', ROLL, 3, sh=SCL[0]); k.line(q, f'{X-5},{Y+6} {X-1.6},{Y+7.2} {X+2.4},{Y+6.4}', ROLL[1]); sc = p.get('scarf', 0); lm(k, f'{X+.4},{Y+8.4},1.6 {X+1.4+b*.2+sc*.5},{Y+11.6},1.6 {X+.6+b*.4+sc},{Y+14.4-abs(sc)*.3},1.2', ROLL[:4], 2, sh=PSK[0])
        g = ly(); z_ = [rp(X+a, Y+c, p['tilt'], X, Y) for a, c in ((-6.6, 4.6), (-6.6, -1.6), (-2.4, -5.8), (3.6, -5.2))]; nx, ny = 35+b, 33+d                                                               # 脑门、后脑勺、脖子的鳞，一路接到背上
        q0 = ' '.join(f'{x:.2f},{y:.2f}' for x, y in z_); cap_ = [rp(X+a, Y+c_, p['tilt'], X, Y) for a, c_ in ((4.6, -3.4), (1.4, -2), (-1.6, -.6), (-3.4, 2.4))]; m_ = v(g, q0+' '+' '.join(f'{x:.2f},{y:.2f}' for x, y in cap_), SCL[1:], 4, sh=PSK[0]); g.line(m_, r3(f'{X-5.6},{Y-1} {X-3},{Y-2} {X-.6},{Y-5}'), SCL[1]); g.line(m_, r3(f'{X-1},{Y-5.4} {X+2.4},{Y-4.8} {X+4.4},{Y-3.6}'), SCL[5])
        for o_, R_ in ((2.4, PSK[:3]), (-1.4, PSK)): e_ = p.get('ear', 0); v(g, r3(f'{X-3+o_},{Y-4} {X-6+o_-e_},{Y-8} {X-6.4+o_-e_},{Y-11.6} {X-3.6+o_-e_*.6},{Y-10.4} {X-1+o_},{Y-4.8}'), R_, 2, sh=SCL[0])      # 两只竖着的长耳朵
        L += [h, k, g]
        # 两只手揣在胸前，长指甲搭在一起
        if p['point']:                                                                                 # 往前指：胳膊肘坠着，小臂平着送出去，一根长指甲伸着，另两根蜷着
            s = ly(); x, y = p['point']; arm(s, f'{40+b},{41+d},3 {42+b*.8},{48+d},2.7 {x},{y},1.8', PSK, 4, sh=PSK[0]); v(s, f'{x-1.6},{y-1.8} {x+1.4},{y-2} {x+2.6},{y+.2} {x+1},{y+2} {x-1.8},{y+1.6}', PSK, 2); lm(s, f'{x+1.6},{y-.8},1.1 {x+4.6},{y-1},.9 {x+7},{y-.4},.7', PSK[2:], 1, sh=PSK[0]); lm(s, f'{x+1.6},{y+1},.9 {x+3},{y+2},.8 {x+1.8},{y+3},.7', PSK[1:4], 1); L.append(s)
        else: s = ly(); q = p['hands']; arm(s, f'{40+b},{41+d},3 {39.4+b*.8},{47.6+d+q*.4},2.6 {46+b*.7},{47+d-q},1.7', PSK, 4, sh=PSK[0]); x, y = 46.8+b*.7, 46.6+d-q
        v(s, f'{x-2},{y-1.6} {x+1},{y-1.8} {x+2},{y+.2} {x+.6},{y+1.8} {x-2},{y+1.4}', PSK, 2); [lm(s, f'{x+.8},{y+a*.8},.9 {x+3},{y+a+.2},.8 {x+4.2},{y+a+1.6},.7', PSK[2:], 1) for a in (-1.2, .8)]; L.append(s)
    if p['flip']:
        src = np.clip(72-np.arange(80), 0, 79); ok = (72-np.arange(80) >= 0)
        for h in L: h.a = h.a[:, src] & ok; h.rgb = h.rgb[:, src]
    return L
def bwalk(i):
    f = []
    for o in (0, 7): k = (i+o) % 14; f.append((36.4+4.9-1.4*k, 0) if k < 7 else (36.4-4.9+1.4*(k-7), 2.6*np.sin(np.pi*(k-6.5)/7)))
    a = 2*np.pi*i/14; u = np.sin(a); c = .7*abs(np.sin(a)); z = lambda P, m: tuple((x+m*u*.5*j, y-c*.5+m*.4*np.cos(a)*j) for j, (x, y) in enumerate(P))
    T = z(UPT, .8); q = T[-1][0]-UPT[-1][0], T[-1][1]-UPT[-1][1]; return dict(sit=0, head=(44+u*.4, 29.6-c), tilt=9+u*1.6, dy=-c, tail=T, lash=tuple((x+q[0]*(1-.3*j), y+q[1]*(1-.3*j)) for j, (x, y) in enumerate(UPL)), feet=(f[0], f[1]), hands=u*.5, scarf=2.*np.sin(2*a-1.4)-.6, ear=.9*np.sin(2*a-.9))      # 围巾头和耳朵比步子慢半拍
OV = ((27, 54), (20, 44), (22.4, 31), (33, 20.4), (45, 18))
BIAN = [ # 0～3 坐着，尾巴慢慢晃　4 5 往后收　6 7 甩过头顶　8 啪　9 皮绳落下来　10 11 收回来　12 13 站着　14～27 走　28～31 缩成一团掉头
    dict(), dict(dy=.5, head=(43, 31.6), tail=((27, 54), (16.4, 53.6), (9.8, 45), (11, 33.6), (17, 24.6)), lash=((17, 24.6), (21, 18.6), (26.6, 21), (26.8, 31.6))), dict(shut=1, tongue=.4), dict(dy=.5, head=(43, 31.6), tongue=1, tail=((27, 54), (16.4, 53.6), (9.8, 45), (11, 33.6), (17, 24.6)), lash=((17, 24.6), (21, 18.6), (26.6, 21), (26.8, 31.6))),
    dict(head=(42.4, 30.4), tilt=3, lean=-1, tail=((27, 54), (15.6, 54), (8, 46), (7.6, 35), (12, 26)), lash=((12, 26), (15, 18), (21.6, 17), (24.6, 26))), dict(head=(41, 30), tilt=-2, lean=-2.4, shut=1, hands=1, tail=((27, 54), (15, 56), (6.4, 49.4), (4.4, 38.4), (7.4, 29)), lash=((7.4, 29), (5, 19), (11, 11), (19, 14))),
    dict(head=(43, 32), tilt=8, lean=0, hands=.6, tail=((27, 54), (16, 48), (13, 34.6), (18.4, 22), (28, 14)), lash=((28, 14), (20.4, 7), (10.4, 8.6), (5, 17))), dict(head=(44.6, 34), tilt=13, lean=1.6, dy=.6, tail=((27, 54), (18, 46), (18.4, 32), (27.4, 20.4), (38.4, 15.4)), lash=((38.4, 15.4), (49, 8.4), (59, 10), (61, 19))),
    dict(head=(45.4, 35), tilt=15, lean=2.4, dy=1, shut=1, tail=OV, lash=((45, 18), (53, 11.4), (62, 7), (69.4, 7.4), (71.4, 11.6)), pop=1), dict(head=(45, 34.6), tilt=13, lean=2, dy=.8, tail=OV, lash=((45, 18), (54, 16.4), (61.4, 19.6), (65, 15.6), (62, 11))),
    dict(head=(44, 32.4), tilt=9, lean=.8, tail=((27, 54), (16.4, 47.6), (14.4, 34), (20.4, 22.4), (29.4, 15.4)), lash=((29.4, 15.4), (38, 9.4), (47, 13), (51, 22))), dict(dy=.2, head=(43, 31.2), tail=((27, 54), (16.4, 52), (11, 43), (13.4, 31.4), (20, 23)), lash=((20, 23), (25.4, 18), (30.6, 21.6), (30, 30))),
    dict(sit=0, head=(44, 29.6), tilt=9, tail=UPT, lash=UPL, feet=((34, 0), (39.4, 0))), dict(sit=0, head=(44, 30), tilt=9, dy=.5, shut=1, tail=tuple((x-.5*i, y+.3*i) for i, (x, y) in enumerate(UPT)), lash=tuple((x-1.4, y+1) for x, y in UPL), feet=((34, 0), (39.4, 0)))] \
    + [bwalk(i) for i in range(14)] + [dict(sit=0, head=(43, 36), tilt=34, lean=1, dy=3, shut=1, tail=((27, 53), (18, 57), (11.4, 52), (11, 42), (16, 34)), lash=((16, 34), (20, 28), (25.6, 30), (25, 38)), feet=((34, 0), (39.4, 0))), dict(ball=1.4), dict(sit=0, flip=1, head=(43, 36), tilt=34, lean=1, dy=3, tail=((27, 53), (18, 57), (11.4, 52), (11, 42), (16, 34)), lash=((16, 34), (20, 28), (25.6, 30), (25, 38)), feet=((34, 0), (39.4, 0))), dict(sit=0, flip=1, head=(44, 29.6), tilt=9, tail=UPT, lash=UPL, feet=((34, 0), (39.4, 0)))]
# ═════ 弯得圆的胳膊腿：从头到尾一整条，粗细跟着肉走，弯的地方鼓出来，内侧挤出两三道褶
def flesh(s, P, R, r=5, sh=None, inner=None, limb=0, deep=1., bias=0):
    """P = 一串 (x, y, 粗)，第三个点是肘或膝。inner = 弯的内侧朝哪边（度）：那边压两道褶，外侧鼓出来的地方顺着弯亮一道"""
    t = ' '.join(f'{a:.2f},{b:.2f},{c:.2f}' for a, b, c in P)
    if limb: ARMS.append([(a, b) for a, b, _ in P])
    m = lm(s, t, R, r, sh=sh, bias=bias); x, y, w = P[2]
    if inner is not None:
        a0 = np.radians(inner); o = np.array([np.cos(a0), np.sin(a0)]); q = np.array([-o[1], o[0]]); at = lambda u, k: f'{x+o[0]*u*w+q[0]*k*w:.2f},{y+o[1]*u*w+q[1]*k*w:.2f}'
        s.line(m, f'{at(1.1, -.1)} {at(.55, .02)} {at(.02*deep, -.12)}', R[1]); s.line(m, f'{at(1.05, .55)} {at(.6, .5)} {at(.25, .62)}', R[2])
        s.line(m, f'{at(-.42, -.75)} {at(-.62, -.2)} {at(-.5, .5)}', R[-2])
    return m
def v0(c): c = hexc(c) if isinstance(c, str) else c; return tuple(int(x) for x in np.array(c)[:3])
EYE = []                                                       # 每画一格，眼睛在哪；None = 看不见人
def mirror(L):
    src = np.clip(72-np.arange(80), 0, 79); ok = (72-np.arange(80) >= 0)
    for h in L: h.a = h.a[:, src] & ok; h.rgb = h.rgb[:, src]
def gait(i, N, px, c, up):
    """第 i 格这只脚在哪：前半圈踩住，跟着地往后退，一格 px；后半圈抬起来往前送。返回 (x, 抬多高)"""
    k = i % N; h = N//2; a = px*(h-1)/2
    if k < h: return c+a-px*k, 0.
    u = (k-h+1)/(N-h+1); return c-a+(2*a+px*.6)*u-px*.6*u*u, up*np.sin(np.pi*u)
# ═════ 大个：粮水铺看缸的，一头老犀牛。眼神不好，缸得一口一口摸着数；腰上挂一串记数的绳结
RHI = ramp(50, .034, [.29, .38, .48, .58, .67, .76, .83], 26); RAG = ramp(34, .092, [.34, .43, .52, .61, .69], 20); RPK = ramp(24, .048, [.42, .51, .60, .69], 18); HORN = ramp(76, .034, [.52, .64, .75, .85, .92], 8); MUST = ramp(64, .064, [.36, .45, .54, .63, .72], 20); BELT = ramp(70, .030, [.50, .61, .72, .82, .90], 10)
def daz(p=None):
    p = {**dict(lean=0, dy=0, head=(44, 20), tilt=6, shut=0, near=((30, 27.6), (26.6, 38), (37, 41)), far=((43, 27), (47.6, 34.6), (51, 32.6)), legs=((31, 62, 0), (42, 62, 0)), staff=(51, 6, 51, 63), flat=0, sway=0, count=0, sag=0, brow=0, ear=0, tail=None, front=0, back=0, flip=0, nh='搭', fh='握'), **(p or {})}
    L = []; ly = lambda: S(80, 68); b, d = p['lean'], p['dy']; X, Y = p['head']; r3 = lambda q: rot(q, p['tilt'], X, Y); w = p['sway']
    def leg(i, R, hx):
        s = ly(); fx, fy, lift = p['legs'][i]; kx = (hx+fx)/2+2.6+lift*.5; ky = 53+d*.5-lift*.3; flesh(s, ((hx, 44+d, 6.6), ((hx+kx)/2+.6, 48.6+d*.8, 6.2), (kx, ky, 5), (fx-.2+(kx-fx)*.3, (ky+fy)/2+1, 4.5), (fx-.4, fy-2.6, 4.4)), R, 6, sh=RHI[0] if i == 0 else None, inner=180, deep=.8)
        v(s, f'{fx-5},{fy+1.4} {fx-4.8},{fy-2.4} {fx},{fy-3.6} {fx+4.4},{fy-2.6} {fx+6.2},{fy} {fx+6},{fy+1.4}', R, 3); s.line(s.a, f'{fx-4},{fy-3.2} {fx},{fy-2.4} {fx+3.6},{fy-3.2}', R[1])
        for a, c in ((1.2, 1.7), (3.7, 1.5)): v(s, f'{fx+a-c},{fy+1.4} {fx+a-c*.7},{fy-.8} {fx+a+c*.5},{fy-1} {fx+a+c},{fy+1.4}', HORN[:3], 1)
        s.a[64:] = False; return s
    def fist(s, x, y, kind, R):
        """三根粗指头，一根一根点出来：握着杆子的、按在缸上的、搭在腰带上的"""
        M_, ox, oy = {'握': ('cddde../bcccdd./abbbbba/cdddde./bcccdda/abbbbb./.cddde./.bccc.', -3, -4), '按': ('.cddd..../cddddeee./cdddcccn./cdddaaaa./bcddddeen/bcddaaaa./bccdddeen/.bbcaaaa.', -3, -4), '搭': ('.cdddd../cddddde./bcddcdcd/bcdadade/bcdadade/.bcacacd/..nanan.', -3, -3)}[kind]
        s.px(int(round(x+ox)), int(round(y+oy)), M_, {'a': R[0], 'b': R[1], 'c': R[2], 'd': R[3], 'e': R[4], 'n': HORN[2]})
    def staff():
        x0, y0, x1, y1 = p['staff']; s = ly(); n = int(max(abs(y1-y0), abs(x1-x0)))
        for i in range(n+1): x, y = int(round(x0+(x1-x0)*i/n)), int(round(y0+(y1-y0)*i/n)); steep = abs(y1-y0) >= abs(x1-x0); s.px(x, y, 'ab' if steep else 'a/b', {'a': WOOD[3 if i % 29 < 23 else 2], 'b': WOOD[1]})
        v(s, f'{x0-1.4},{y0-1} {x0+2},{y0-1.4} {x0+2.8},{y0+2} {x0+1.8},{y0+4} {x0-1.2},{y0+4}', WOOD[1:4], 1); s.line(s.a, f'{x0-.6},{y0+3} {x0+2},{y0+3.2}', BELT[2]); L.append(s)
    # 尾巴、远的腿
    s = ly(); w = p['sway'] if p['tail'] is None else p['tail']; lm(s, f'{23+b*.2},{42+d},1.6 {19.4-w},{47+d},1.3 {19.8-w*1.6},{52+d},1', RHI[:5], 2); v(s, f'{18.6-w*1.6},{51+d} {21-w*1.6},{51+d} {21.6-w*1.8},{55.4+d} {19.6-w*1.8},{56.4+d} {18-w*1.8},{54.6+d}', RHI[:3], 1); L.append(s); w = p['sway']
    L.append(leg(1, RHI[:5], 39+b*.3))
    if not p['flat']: staff()
    s = ly(); a, e, h = p['far']; flesh(s, ((a[0]+b, a[1]+d, 4.6), ((a[0]+e[0])/2+b*.8+.6, (a[1]+e[1])/2+d, 4.5), (*e, 3.9), ((e[0]+h[0])/2, (e[1]+h[1])/2, 3.6), (*h, 2.7)), RHI[:5], 5, inner=-70, limb=1); fist(s, *h, '按' if p['count'] else p['fh'], RHI[1:6]); L.append(s)
    # 身子：桶一样，肩胛鼓着，肚子坠在腰带上
    s = ly(); M = v(s, f'{24+b*.7},{29+d} {28+b},{21.4+d} {36+b},{18.6+d} {44+b},{21.6+d} {48+b*.8},{29+d} {49.4+b*.5},{37+d} {48+b*.2},{45+d+p['sag']} 43,{49+d+p['sag']} 32,{49.4+d+p['sag']} 24.6,{46.4+d+p['sag']*.6} {22+b*.3},{38+d}', RHI, 10, bias=.02)
    s.cut(M, f'{27+b},{22.6+d} {35+b},{19.4+d} {41+b},{21+d} {36+b},{23.4+d} {29+b},{26+d}', RHI[5]); s.cut(M, f'{41+b*.8},{31+d} {46.6+b*.7},{30+d} {47.6+b*.5},{36+d} {43+b*.5},{38.4+d}', RHI[5]); s.cut(M, f'{42+b*.8},{32+d} {45.6+b*.7},{31.4+d} {46+b*.5},{34+d}', RPK[3])
    for q, k in ((f'{37+b},{19.6+d} {40.6+b},{26+d} {39.4+b*.8},{34+d} {35+b*.5},{40+d}', 1), (f'{23+b*.5},{34+d} {28+b*.5},{36.4+d} {33+b*.4},{36+d}', 2), (f'{46+b*.8},{25.4+d} {43+b*.8},{27.4+d} {41.6+b*.8},{27+d}', 1), (f'{39+b*.4},{39.6+d} {44+b*.4},{40.6+d} {48+b*.3},{39+d}', 2)): s.line(M, q, RHI[k])
    s.line(M, f'{38.4+b},{20.4+d} {42+b},{26.4+d} {40.6+b*.8},{34+d}', RHI[5]); L.append(s)
    L.append(leg(0, RHI, 31+b*.3))
    # 围布和腰带：布是坠着的，前后两片，褶从腰带底下散开
    s = ly(); K = v(s, f'22.6,{42+d} 34,{44.6+d} 47.6,{42.4+d} {49.4+w*.3},{49+d*.8} {47.4+w*.8},{55.4+d*.4} {42+w*.8},{53.6+d*.4} {37+w},{56.6+d*.4} {30+w*.9},{54.6+d*.4} {25+w},{56+d*.4} {21.4+w*.6},{50+d*.7}', MUST, 6, sh=RHI[0])
    f_ = lambda q: ' '.join(f'{x+(w*.8 if y > 50 else w*.3 if y > 47 else 0):.2f},{y+d*(1 if y < 47 else .5):.2f}' for x, y in q)                                             # 三道大褶，一道一个样：窄的、宽的、半截没了的
    s.cut(K, f_(((28.4, 45), (30, 45.4), (28.6, 50), (28.2, 56), (25.4, 56), (26.6, 50))), MUST[1]); s.line(K, f_(((28.2, 45.4), (26.4, 50), (25.2, 55.6))), MUST[0]); s.cut(K, f_(((37.4, 45.4), (38.8, 45.6), (39.4, 50), (38.4, 56), (36.4, 56), (37.6, 50.4))), MUST[1]); s.line(K, f_(((37.4, 45.6), (37.2, 50.4), (36, 56))), MUST[0]); s.line(K, f_(((44, 45), (45.6, 49), (45.8, 51.6))), MUST[1])
    s.cut(K, f_(((31, 46.4), (34.6, 46.8), (34.4, 50), (31.8, 52), (30.4, 50))), MUST[4]); s.cut(K, f_(((40.6, 46.4), (43, 46), (43.8, 49), (42, 51))), MUST[4])
    T = v(s, f'22.6,{39.4+d} 30,{42.2+d} 40,{42.4+d} 48.8,{39.4+d} 49,{43.4+d} 41,{46.6+d} 31,{46.4+d} 22.4,{43.6+d}', BELT, 3, sh=MUST[0]); s.line(T, f'23,{41.4+d} 31,{44.4+d} 40,{44.4+d} 48.4,{41.2+d}', BELT[1]); s.line(T, f'26,{41.4+d} 32,{43+d} 38,{43+d}', BELT[4])
    lm(s, f'44.6,{44.6+d},1 {45.4+w*.4},{49+d},.9 {45+w},{53+d*.6},.9', HAY[1:4], 1); [v(s, f'{x-1.6},{y-1.1} {x+1.5},{y-1.3} {x+1.7},{y+1.1} {x-1.4},{y+1.3}', FRUIT[1] if k == 1 else BELT[:4], 1) for k, (x, y) in enumerate(((45.2+w*.4, 48+d), (45.4+w*.7, 51.4+d*.8), (45+w, 54.4+d*.6)))]; z = int(round(p['sag'])); s.a, s.rgb = np.roll(s.a, z, 0), np.roll(s.rgb, z, 0); L.append(s)
    # 头：长，沉，坠在肩膀前头。脸上分得开：额头、眼窝、鼻梁、腮帮、嘴
    n0 = len(L); EYE.append(None)
    s = ly(); lm(s, f'{36+b},{27+d},8 {(38+b+X)/2},{(26+d+Y)/2+.6},7.4 {X-2},{Y+1},7', RHI, 7); s.line(s.a, f'{X-5},{Y-5.6} {X-4},{Y} {X-6},{Y+6.6}', RHI[1]); s.line(s.a, f'{X-8.4},{Y-3} {X-7.6},{Y+2} {X-9},{Y+6}', RHI[2]); L.append(s); h = ly()
    v(h, r3(f'{X-1},{Y-5} {X-2.4},{Y-10} {X-.4},{Y-12.4} {X+2},{Y-10.4} {X+2.6},{Y-5.6}'), RHI[:5], 2)
    H = v(h, r3(f'{X-7.6},{Y-1} {X-5},{Y-6} {X+.6},{Y-7.4} {X+6},{Y-5} {X+10},{Y-2.6} {X+14.4},{Y-1.8} {X+17},{Y+1.4} {X+16.6},{Y+5.2} {X+12.6},{Y+7.6} {X+7},{Y+7} {X+1},{Y+8.8} {X-5},{Y+6.8}'), RHI, 8, bias=.03, sh=RHI[0])
    h.cut(H, r3(f'{X-3},{Y-5.6} {X+1},{Y-6.8} {X+5},{Y-4.8} {X+3},{Y-3.4} {X-1},{Y-3.6}'), RHI[6]); h.cut(H, r3(f'{X+6.4},{Y-3.8} {X+10},{Y-2} {X+13},{Y-1.2} {X+12},{Y+.4} {X+8},{Y-.6}'), RHI[6])                      # 额头、鼻梁
    h.cut(H, r3(f'{X-3.4},{Y+1.4} {X+1},{Y+.8} {X+4.6},{Y+2.4} {X+4},{Y+5.4} {X-.6},{Y+6.2} {X-3.6},{Y+4.6}'), RHI[5]); h.cut(H, r3(f'{X-2},{Y+2.2} {X+1.4},{Y+2} {X+2.8},{Y+3.6} {X},{Y+4.6}'), RPK[3])                                    # 腮帮
    h.cut(H, r3(f'{X+11.4},{Y+2} {X+15},{Y+1.2} {X+16.6},{Y+3} {X+15.6},{Y+6} {X+12},{Y+7} {X+10},{Y+5}'), RPK[2]); h.cut(H, r3(f'{X+13},{Y+1.8} {X+15.6},{Y+1.6} {X+16},{Y+3.2} {X+13.6},{Y+3.4}'), RPK[3]); h.cut(H, r3(f'{X+3},{Y+6.6} {X+9},{Y+5.4} {X+12},{Y+7.4} {X+7},{Y+7.4}'), RHI[1])           # 嘴皮子、下巴底下
    h.line(H, r3(f'{X+16},{Y+4.6} {X+12.4},{Y+4.8} {X+9},{Y+3.6} {X+7.6},{Y+4.4}'), RHI[0]); h.line(H, r3(f'{X+14},{Y+2.6} {X+15},{Y+2.2}'), RHI[0]); h.line(H, r3(f'{X+8.4},{Y-.2} {X+9.2},{Y+1.8} {X+8.2},{Y+3.2}'), RHI[2]); h.line(H, r3(f'{X+10.4},{Y+.4} {X+11},{Y+2}'), RHI[2])
    v(h, r3(f'{X+11.6},{Y-1.8} {X+12.6},{Y-6} {X+15.6},{Y-10.6} {X+16.4},{Y-6} {X+16.4},{Y-.6}'), HORN, 2, sh=RHI[1]); v(h, r3(f'{X+6.4},{Y-4.2} {X+7.6},{Y-7.4} {X+9.4},{Y-5.4} {X+10},{Y-2.6}'), HORN[:4], 1, sh=RHI[1])
    h.cut(h.a, r3(f'{X+1.6},{Y-2.6} {X+5},{Y-3} {X+7.2},{Y-1} {X+5.6},{Y+1.4} {X+2.2},{Y+1}'), RHI[2]); ex, ey = (int(round(float(q))) for q in r3(f'{X+4.4},{Y-.8}').split(',')); EYE[-1] = None if p['shut'] == 1 else [ex, ey]; h.px(ex-1, ey-1, {0: 'kkk/kwk/.kk', 1: '.../kkk/l.l', 2: 'lll/kwk/.kk', 3: 'kkkk/kwwk/kkkk'}[p['shut']], {'k': '#22130f', 'w': '#ffe8c0', 'l': RHI[1]})
    h.line(H, r3(f'{X+.6},{Y-3.4} {X+3.4},{Y-4} {X+6.2},{Y-2.8}'), RHI[1]); h.line(H, r3(f'{X+2},{Y+1.8} {X+4.6},{Y+2} {X+6.4},{Y+.8}'), RPK[1]); h.line(H, r3(f'{X-.4},{Y-1.6} {X-1.6},{Y+.2}'), RHI[2])       # 眼皮、眼袋、眼角
    e3 = lambda q: rot(r3(q), p['ear'], *(float(z) for z in r3(f'{X-4.4},{Y-4.6}').split(','))); v(h, e3(f'{X-6.4},{Y-4} {X-8},{Y-9.6} {X-5},{Y-12} {X-2.4},{Y-9.4} {X-2.4},{Y-4.6}'), RHI, 3, sh=RHI[1]); h.cut(h.a, e3(f'{X-5.8},{Y-5.4} {X-6.6},{Y-9} {X-5},{Y-10.4} {X-3.8},{Y-8.6} {X-4},{Y-5.4}'), RPK[1]); h.cut(h.a, e3(f'{X-5},{Y-5.4} {X-4.8},{Y-9.6} {X-3.8},{Y-8.4} {X-4},{Y-5.4}'), RPK[2])
    s_ = p['sway']; lm(h, e3(f'{X-6.6},{Y-7},1 {X-8.8-s_*.5},{Y-5},1.1 {X-10-s_},{Y-1.4},.8'), RAG[:4], 1, sh=RHI[1]); q_ = v(h, e3(f'{X-7.4},{Y-8.8} {X-4.6},{Y-9.2} {X-1.8},{Y-8.4} {X-1.8},{Y-5.6} {X-4.6},{Y-5.2} {X-7},{Y-5.8}'), RAG[1:], 2, sh=RHI[1]); h.line(q_, e3(f'{X-6.6},{Y-7} {X-2.6},{Y-7}'), RAG[1])      # 耳朵根上扎的红布条，布头慢半拍
    if p['brow']: h.line(H, r3(f'{X+1},{Y-1.8} {X+4},{Y-2.6} {X+7},{Y-1.2}'), RHI[0]); h.line(H, r3(f'{X+2},{Y-4.4} {X+4.4},{Y-4.8}'), RHI[1]); h.line(H, r3(f'{X+6.4},{Y-3} {X+7.6},{Y-1.6}'), RHI[0])
    L.append(h)
    if p['back']:                                                                                       # 扭头看背后：脖子一转，整个头朝那边
        c2 = int(round(2*(37.5+b))); src = c2-np.arange(80); ok = (src >= 0) & (src < 80); src = np.clip(src, 0, 79)
        for z in L[n0:]: z.a = z.a[:, src] & ok; z.rgb = z.rgb[:, src]
        EYE[-1] = [c2-ex, ey]
    if p['front']:                                                                                      # 转到一半，脸正对着这边
        del L[n0:]; EYE[-1] = None; x, y = X-3.4, Y+1; h = ly()
        for e in (-1, 1): v(h, f'{x+e*3.6},{y-6} {x+e*5.2},{y-10.6} {x+e*8.6},{y-13} {x+e*10.6},{y-11.6} {x+e*10.2},{y-7} {x+e*7.4},{y-3.4} {x+e*4.4},{y-3}', RHI if e < 0 else RHI[:5], 3); h.cut(h.a, f'{x+e*5.6},{y-6} {x+e*6.4},{y-9.6} {x+e*8.8},{y-11.4} {x+e*9.2},{y-8} {x+e*7.2},{y-5}', RPK[1]); h.cut(h.a, f'{x+e*6},{y-6} {x+e*7},{y-9} {x+e*8.2},{y-9.6} {x+e*7.6},{y-6.4}', RPK[2])
        F = v(h, f'{x-6.4},{y-5.6} {x},{y-8} {x+6.4},{y-5.6} {x+7.6},{y+.4} {x+6.6},{y+5} {x+7.4},{y+9} {x+4.4},{y+12.4} {x-4.4},{y+12.4} {x-7.4},{y+9} {x-6.6},{y+5} {x-7.6},{y+.4}', RHI, 7, bias=.02, sh=RHI[0])
        h.cut(F, f'{x-6},{y+6.6} {x},{y+5.4} {x+6},{y+6.6} {x+6.4},{y+9.4} {x+3.6},{y+11.6} {x-3.6},{y+11.6} {x-6.4},{y+9.4}', RPK[2]); h.cut(F, f'{x-4},{y+6.6} {x},{y+6} {x+4.6},{y+6.8} {x+3.4},{y+8.2} {x-3},{y+8}', RPK[3]); h.line(F, f'{x-4.4},{y+10} {x},{y+10.8} {x+4.4},{y+10}', RHI[0]); [h.line(F, f'{x+e*3.4},{y+7.6} {x+e*2.4},{y+8.4}', RHI[0]) for e in (-1, 1)]
        for e in (-1, 1): h.cut(F, f'{x+e*3},{y-2.6} {x+e*6.4},{y-2} {x+e*6.8},{y+1.4} {x+e*3.4},{y+1.6}', RHI[2]); h.px(int(round(x+e*4.8))-1, int(round(y-1)), 'kkk/kwk' if not p['shut'] else '.../kkk', {'k': '#22130f', 'w': '#ffe8c0'}); h.line(F, f'{x+e*2.6},{y-2.4} {x+e*5},{y-3.4} {x+e*7},{y-2.4}', RHI[1])
        lm(h, f'{x-8.4},{y-7},1 {x-11-p["sway"]*.5},{y-5},1.1 {x-11.6-p["sway"]},{y-1.4},.8', RAG[:4], 1, sh=RHI[1]); v(h, f'{x-9.8},{y-9.4} {x-5.8},{y-8.4} {x-4.4},{y-6} {x-6.4},{y-4.8} {x-10},{y-6.4}', RAG[1:], 2, sh=RHI[1])      # 耳根的红布条
        C_ = ((5, 0, 3.1), (4, 0, 3.3), (3, 0, 3.1), (2, 0, 2.9), (1, 0, 2.7), (0, 0, 2.5), (-1, 0, 2.3), (-2, 0, 2.1), (-3, 0, 1.9), (-4, .1, 1.7), (-5, .2, 1.6), (-6, .3, 1.4), (-7, .4, 1.2), (-8, .5, 1.), (-9, .7, .9), (-10, .9, .7), (-11, 1.2, .6))       # 角：根上粗，一格一格收尖，尖往一边偏一点
        for dy_, dx_, r_ in C_:
            xs = [z for z in range(int(x-6), int(x+8)) if abs(z-(x+dx_)) <= r_]; hy_ = int(round(y+dy_))
            for z in xs: u = (z-(x+dx_))/max(r_, 1); t = 4 if u < -.35 else 2 if u < .3 else 1; t -= dy_ >= 4 or (dy_ in (2, -1) and u > -.7); t = min(t+(dy_ < -7), len(HORN)-1); h.a[hy_, z] = True; h.rgb[hy_, z] = v0(HORN[max(t, 0)])
            if dy_ < 5 and xs[-1]+1 < 80 and dy_ > -8: h.rgb[hy_, xs[-1]+1] = v0(RHI[1])                                                    # 背光那边压一道影子
        h.line(F, f'{x-3.4},{y+6} {x},{y+6.8} {x+3.4},{y+6}', RHI[1]); L.append(h)
    if p['flat']: staff()
    s = ly(); a, e, g = p['near']; s.cast(s.limb(f'{a[0]+b},{a[1]+d},6 {e[0]},{e[1]},5.4 {g[0]},{g[1]},3.6'), RHI[1], 1, 1); flesh(s, ((a[0]+b, a[1]+d, 6), ((a[0]+b+e[0])/2-.4, (a[1]+d+e[1])/2, 5.4), (*e, 4.9), ((e[0]+g[0])/2, (e[1]+g[1])/2+.8, 4.4), (*g, 2.9)), RHI, 6, bias=.07, sh=RHI[0], inner=np.degrees(np.arctan2((a[1]+d+g[1])/2-e[1], (a[0]+b+g[0])/2-e[0])), limb=1); fist(s, *g, '按' if p['count'] else p['nh'], [RHI[1], RHI[3], RHI[4], RHI[5], RHI[6]]); L.append(s)
    if p['flip']: mirror(L); EYE[-1] = EYE[-1] and [72-EYE[-1][0], EYE[-1][1]]
    return L
REST_N = ((30, 27.6), (26.6, 38), (37, 41)); BACKST = (17, 8, 25, 63)
def dwalk(i):
    """八格一圈，一格 2.6。落脚后一格身子沉到底，肚皮和围布再晚一格"""
    n, f = gait(i, 8, 2.6, 36, 3.4), gait(i+4, 8, 2.6, 38.6, 3.4); dip = (.6, 1.9, .9, -.2); d = dip[i % 4]; g = dip[(i-1) % 4]*1.25-d; w = (-.8, 2.9, 1.8, -2.3)[i % 4]+(.6 if i < 4 else -.6); j = i % 8; sh = np.sin((i-1)/8*2*np.pi)      # 肚皮和围布都晚一格多，左右脚荡得不一样；近的那只胳膊肘跟着肩膀一前一后
    sx = 54.6-2.6*j if j < 5 else 54.6-10.4+3.9*(j-4)*.9; up = 0 if j < 5 else 2.4*np.sin(np.pi*(j-4)/4); top = 52+(.5 if j < 4 else -.3)
    hy = 32.6+d; k = (hy-6)/57; return dict(lean=2, dy=d, sag=g*1.05, sway=w, tail=np.sin((i-2.6)/8*2*np.pi)*1.7, ear=(0, -5, 12, 5)[i % 4], head=(46+.4*(i % 4 == 1), 20.4+dip[(i-1) % 4]*.9), tilt=8+1.6*(i % 4 == 1), legs=((n[0], 62-n[1], n[1]), (f[0], 62-f[1], f[1])), near=((30+sh*.6, 27.6), (25+sh*1.5, 37.4+d*.5), (33.6+sh*3, 43+d*.6-max(0, sh)*1.6)), staff=(top, 6-up, sx, 63-up), far=((43, 27), (47.8, 35), (top+(sx-top)*k, hy)))
def drun(i):
    n, f = gait(i, 6, 6.4, 37, 5.4), gait(i+3, 6, 6.4, 39, 5.4); d = (1.6, .4, -1.2)[i % 3]; return dict(lean=5, dy=d, sag=((-1.2, 1.6, .4)[i % 3]-d)*.4, sway=(2, .6, -1)[i % 3], head=(48, 22.4+d*.8), tilt=13, legs=((n[0], 62-n[1], n[1]), (f[0], 62-f[1], f[1])), flat=1, staff=(13, 42+d, 73, 38+d), near=((31, 28), (28, 38.6+d), (42, 40+d)), nh='握', far=((44, 28), (51, 38), (57, 39.4+d)))
def dizzy(i):
    a = 2*np.pi*i/6; u, z = np.sin(a), np.cos(a); return dict(lean=4+u*.8, dy=3+.5*z, sway=u*1.6, sag=.4*z, head=(47+u*1.8, 27.6+z*.8), tilt=20+u*5, shut=1, legs=((29, 62, 0), (42.4, 62, 0)), staff=(54, 8, 54, 63), near=((31, 28), (38+u*.4, 42.6), (52, 41)), nh='握', far=((44, 28), (51, 38), (53.4, 34)))
FLP = dict(lean=2, dy=2.2, sag=1, head=(45, 23.4), tilt=12, shut=2, legs=((32, 62, 0), (40.4, 62, 0)), near=((30, 27.6), (26.6, 39), (37, 43.4)), staff=(50, 7, 50, 63), far=((43, 27), (47.6, 36), (50, 34.4)))
TOUCH = dict(lean=5, dy=1.6, head=(47, 28), tilt=16, shut=2, count=1, near=((29.6, 27.6), (38.4, 42.6), (54, 43.6)), far=((43, 27), (53, 39), (58, 36.4)), staff=BACKST, sway=-.8)
BEAD = dict(lean=1.4, dy=.8, head=(43.6, 23.6), tilt=24, shut=2, near=((30, 27.6), (27, 40), (42.6, 46)), staff=(52, 6, 52, 63), far=((43, 27), (48, 35), (52, 33.4)))
SCR = dict(lean=.8, dy=.5, head=(44.4, 22), tilt=16, shut=2, near=((30, 28), (20, 20), (34, 13.4)), sway=.4)
DAZ = [ # 0 1 站着喘气　2 正脸　3 4 扭头看背后　5～8 惊觉、提杆、杵地、往前探　9～14 跑　15～22 走　23～27 捞　28 29 踉跄　30～35 发晕　36 37 站直　38～41 摸缸　42 43 数绳结　44 45 掉头（已经朝左）　46 47 耳朵一动　48 直起腰
    dict(), dict(dy=.8, sag=.4, head=(44, 20.8), near=((30, 27.6), (26.4, 38.8), (37, 41.8))), dict(front=1, dy=.4), dict(back=1), dict(back=1, dy=.8, sag=.4, head=(44, 20.8), near=((30, 27.6), (26.4, 38.8), (37, 41.8))),
    dict(lean=-2, dy=-.4, head=(42, 19.4), tilt=1, shut=3, near=((29, 27.6), (22.6, 36.6), (28, 44.6)), sway=1), dict(lean=-1, dy=-1, sag=-.4, head=(43, 18.6), tilt=2, shut=3, staff=(51, 3, 51, 57), far=((43, 27), (48, 33), (51, 27.6)), near=((29.4, 27.6), (23.6, 37), (30, 44.6))), dict(lean=1.4, dy=2.2, sag=1, head=(45, 22.4), tilt=9, staff=(52, 7, 52, 63), far=((43, 27), (48.6, 37), (52, 36)), near=((30, 27.6), (25.6, 39), (34, 44.6)), sway=-1), dict(lean=3.4, dy=1, head=(47, 21.4), tilt=9, staff=(55, 7, 53, 63), far=((43, 27), (50, 36), (54, 33.4)), near=((30, 27.6), (26, 38.6), (35, 44)))] \
    + [drun(i) for i in range(6)] + [dwalk(i) for i in range(8)] + [
    dict(lean=-1, dy=1, head=(43, 21), tilt=4, staff=BACKST, near=((30, 27.6), (24, 37), (34, 41)), nh='按', far=((43, 27), (48, 36), (54, 37))), dict(lean=7, dy=3, head=(50, 28), tilt=11, shut=3, staff=(15, 13, 25, 63), count=1, near=((33, 29), (44.6, 42.4), (61, 43)), far=((45, 29), (57, 41.4), (67, 38)), legs=((26, 62, 0), (45, 62, 0)), sway=1.6), dict(lean=8, dy=4, sag=1, head=(51, 30), tilt=13, staff=(15, 14, 25, 62), count=1, near=((33, 29.6), (45, 45), (61.6, 44.4)), far=((45, 30), (57.6, 43), (66, 41)), legs=((26, 62, 0), (45, 62, 0))), dict(lean=5, dy=2.2, head=(48, 26), tilt=11, staff=(16, 11, 25, 63), count=1, near=((31, 28.6), (37, 43), (50, 43)), far=((44, 28), (50, 41), (57, 40)), legs=((28, 62, 0), (43.6, 62, 0)), sway=-1), dict(lean=2, dy=.8, head=(45.4, 21.6), tilt=8, near=((30, 27.6), (26, 38.6), (36, 42.4))),
    dict(lean=-4, dy=.6, head=(39.6, 20.4), tilt=-12, shut=1, staff=(47, 7, 55, 63), far=((40, 27), (45.6, 35), (50.6, 32)), near=((27, 28), (20.6, 36.6), (25.6, 44)), legs=((27, 62, 0), (42, 59, 3)), sway=2), dict(lean=-3, dy=2.4, sag=1, head=(40.6, 22.6), tilt=-6, shut=1, staff=(48.6, 7, 54, 63), far=((41, 28), (46.6, 37), (51.2, 35)), near=((28, 28.6), (22.6, 39), (29, 45.6)), legs=((25, 62, 0), (40, 62, 0)), sway=-1)] \
    + [dizzy(i) for i in range(6)] + [
    dict(lean=2.4, dy=2, head=(45.6, 24), tilt=13, shut=2, staff=(53, 7, 53, 63), near=((30.6, 28), (31, 41), (43.6, 42)), far=((43.6, 27.6), (49, 37), (53, 34)), legs=((30, 62, 0), (42, 62, 0))), dict(lean=.6, dy=.6, head=(44.4, 20.8), tilt=7),
    TOUCH, dict(TOUCH, dy=1.2, head=(46.6, 27), tilt=14, near=((29.6, 27.6), (38, 41), (53.6, 39)), far=((43, 27), (52.6, 36.6), (58, 32.4)), sway=0), dict(TOUCH, dy=2.6, sag=.6, head=(48.4, 31), tilt=19, brow=1, near=((29.6, 27.6), (38.6, 44.6), (54.4, 48)), far=((43, 27), (53, 42), (58, 41)), sway=0), dict(TOUCH, dy=2.6, sag=.6, head=(47.6, 29.4), tilt=11, brow=1, near=((29.6, 27.6), (38.6, 44), (54, 46)), far=((43, 27), (53, 42), (58, 41)), sway=.6),
    BEAD, dict(BEAD, dy=1, head=(43.6, 24.2), tilt=25, shut=1, near=((30, 27.6), (27, 41), (43, 49.6)), sway=.8), dict(FLP, flip=1), dict(flip=1), dict(BEAD, ear=-38), dict(BEAD, ear=24, dy=.6),
    dict(lean=1, dy=.6, head=(44.4, 21), tilt=14, near=((30, 27.6), (26.8, 39), (40, 43.4)), staff=(51.4, 6, 51.4, 63), far=((43, 27), (47.8, 34.8), (51.4, 33))),
    # 挠头 49 手抬起来 50 51 在耳朵后头抓 52 停住，歪着头想
    dict(lean=.6, dy=.4, head=(44.4, 21.4), tilt=14, near=((30, 28), (20.6, 31), (28, 22))), dict(SCR), dict(SCR, near=((30, 28), (20, 21.6), (35.6, 17)), ear=22, tilt=18, dy=.9), dict(SCR, near=((30, 28), (20.4, 21), (34.4, 14.4)), tilt=4, head=(43.4, 20), shut=3, ear=-14)]
# ═════ 绳姨：井口放绳子的，一只獾。前臂比腿还粗；一大盘绳子斜挎在身上，脖子上一块绿布
BDG = ramp(70, .010, [.29, .39, .50, .60, .70, .79], 20); BWH = ramp(80, .012, [.60, .72, .83, .91, .96], 10); BDK = ramp(20, .012, [.17, .22, .30, .39, .48], 20); ROPE = ramp(80, .050, [.38, .50, .62, .73, .83], 12); GRN = ramp(130, .036, [.33, .41, .50, .59, .67], -24)
def shen(p=None):
    p = {**dict(lean=0, dy=0, head=(43, 26), tilt=8, shut=0, hands=((52, 36), (53, 30)), elbows=((40, 44.4), (50, 40)), legs=((30, 62, 0), (42, 62, 0)), rope=(53, 26), sway=0, coil=1, sit=0, bowl=None, food=None, strand=None, jolt=0, flip=0, chew=0, face=0, pile=0, hoop=None), **(p or {})}
    L = []; ly = lambda: S(80, 68); b, d = p['lean'], p['dy']; X, Y = p['head']; r3 = lambda q: rot(q, p['tilt'], X, Y); w = p['sway']; (h1, h0), (e1, e0) = p['hands'], p['elbows']
    def leg(i, R, hx):
        s = ly(); fx, fy, lift = p['legs'][i]; kx = (hx+fx)/2+2.4+lift*.5+d*.3; ky = 54.4+d*.3-lift*.3
        if p['sit']: kx, ky = fx+.4, 51.4+(.6 if i else 0)
        flesh(s, ((hx, 48.6+d, 5.4), ((hx+kx)/2+.7, 51.6+d*.7, 5.2), (kx, ky, 4), (fx+(kx-fx)*.3, (ky+fy)/2+.8, 3.5), (fx-.4, fy-1.6, 3)), R, 5, sh=BDG[0] if i == 0 else None, inner=180, deep=.8)
        v(s, f'{fx-3.4},{fy+1.4} {fx-3.2},{fy-1.8} {fx+1},{fy-2.6} {fx+4.6},{fy-1} {fx+5.6},{fy+1.4}', BDK[1:] if i == 0 else BDK[:4], 2); [lm(s, f'{fx+a},{fy+.4},.8 {fx+a+1.8},{fy+1},.6', BWH[1:4], 1) for a in (2.6, 4.6)]; s.a[64:] = False; return s
    def paw(s, x, y, a): s.px(int(round(x))-2, int(round(y))-3, '.cddd./cdddde/bccccn/cdddde/bccccn/.cddd./.bbbb.' if p['rope'] else '.cddd./cddddd/bcddcd/bcacac/.nanan', {'a': BDK[0], 'b': BDK[1], 'c': BDK[2], 'd': BDK[3], 'e': BDK[4], 'n': BWH[2]})
    def armof(a, e, h, R, near):
        s = ly(); a = (a[0]+b, a[1]+d); flesh(s, ((*a, 4.4), ((a[0]+e[0])/2-.4, (a[1]+e[1])/2+.4, 4.2), (*e, 3.7), ((e[0]*.55+h[0]*.45), (e[1]*.55+h[1]*.45), 3.7), (*h, 2.3)), R, 5, bias=.05 if near else 0, sh=BDG[0], inner=np.degrees(np.arctan2((a[1]+h[1])/2-e[1], (a[0]+h[0])/2-e[0])), limb=1); paw(s, *h, -10); return s
    if p['pile']:          # 晌午坐在袋子上：那盘绳垫在屁股底下，后头露出一截，绳头耷拉在袋子边上
        s = ly(); s.fill(s.limb('17,54.4,3 22,55,4.2 30,55.2,4.2 36.6,55,3'), ROPE[0])
        for z, c in (('16,56.6,1.4 19,58.4,1.5 25,59,1.5 32,58.8,1.5 37.4,57,1.2', 0), ('14.8,54,1.4 18.6,55.8,1.5 25,56.4,1.5 32,56.2,1.5 38,55,1.2', 1), ('15.6,51.6,1.3 19,53,1.5 25,53.6,1.5 32,53.4,1.4', 2)): lm(s, z, ROPE[c:c+3], 1)
        [s.line(s.a, z, ROPE[0]) for z in ('14.6,55.4 18.6,57 25,57.6 32,57.4 38,56', '15.4,52.8 19,54.4 25,55 32,54.8')]; s.line(s.a, '15.4,51 18.6,52 22,52.6', ROPE[4])
        lm(s, '15.6,56,1.1 13.6,58,1 14.4,60.4,1 12.6,62,.8', ROPE[1:4], 1); L.append(s)
    def hoop(front):          # 两手撑开的绳圈：后半圈在头后面，前半圈在头前面
        cx, cy, rx, ry, a0 = p['hoop']; s = ly(); pt = lambda t, o: rot(f'{cx+(rx+o*.3)*np.cos(t):.2f},{cy+(ry*np.sin(t))+o:.2f}', a0, cx, cy); T_ = np.linspace(0, np.pi, 9)*(1 if front else -1)
        for o, c in ((2.6, 0), (0, 1), (-2.4, 2)) if front else ((1.4, 0), (-1, 0)): lm(s, ' '.join(pt(t, o)+',1.5' for t in T_), [ROPE[k] for k in ((c, c+1, c+2))], 1)
        if front: [s.line(s.a, ' '.join(pt(t, o) for t in T_), ROPE[0]) for o in (1.3, -1.2)]; s.line(s.a, ' '.join(pt(t, -2.9) for t in T_[1:4]), ROPE[4]); q = [float(z) for z in pt(T_[6], 0).split(',')]; v(s, f'{q[0]-1.4},{q[1]-3.6} {q[0]+1.2},{q[1]-3.4} {q[0]+1.6},{q[1]+3} {q[0]-1},{q[1]+3.4}', ROPE[1:], 1, sh=ROPE[0])
        return s
    # 尾巴、远的腿、绳子、远的胳膊
    s = ly(); v(s, f'{25+b*.2},{50+d} {20-w},{49.4+d} {16.6-w*1.4},{53+d} {18-w*1.4},{57+d*.5} {22-w},{56.4+d*.6} {27},{55+d*.6}', BDG[:5], 4); s.cut(s.a, f'{17-w*1.4},{52.6+d} {19.4-w*1.4},{52+d} {19.4-w*1.4},{56.4+d*.6} {17.6-w*1.4},{56.4+d*.6}', BWH[1]); L.append(s); L.append(leg(1, BDK[:4], 38.6+b*.3))
    if p['rope']:
        x, top = p['rope']; s = ly(); [s.px(x, y, 'ab', {'a': ROPE[3 if y % 9 < 6 else 2], 'b': ROPE[1]}) for y in range(int(top), 64)]; L.append(s)
    L.append(armof((42, 35), e0, h0, BDK[1:], 0))
    # 身子：矮墩墩，屁股沉
    s = ly(); M = v(s, f'{25.4+b*.5},{40+d} {29+b*.9},{32.6+d} {36+b},{29.6+d} {43+b},{32+d} {46+b*.8},{39+d} {46.4+b*.4},{47+d} 43.6,{54+d*.6} 35,{56.6+d*.5} 27,{55+d*.6} 23,{48.6+d}', BDG, 9, bias=.02)
    s.cut(M, f'{41+b*.8},{36+d} {45+b*.8},{37+d} {45.6+b*.4},{46+d} 43,{52.6+d*.6} 39,{52+d*.6} {40+b*.4},{44+d}', BDK[2]); s.cut(M, f'{43+b*.8},{38+d} {44.8+b*.8},{38.4+d} {45+b*.4},{45+d} 43,{49+d*.7}', BDK[3])                  # 肚皮是黑的
    for q in (f'{27+b*.5},{38+d} {29+b*.5},{42+d} {28.4+b*.3},{46+d}', f'{25.6+b*.4},{44+d} {27.4+b*.3},{48+d} {26.6},{51.6+d*.7}', f'{33+b*.4},{50+d*.8} {34.6+b*.3},{53+d*.6} 33.8,{55.4+d*.5}'): s.line(M, q, BDG[1])                                       # 毛一绺一绺压着
    for q in (f'{29+b*.7},{36+d} {31+b*.6},{40+d} {30.6+b*.4},{43+d}', f'{28.6+b*.4},{47+d} {30.4+b*.3},{50+d*.9}'): s.line(M, q, BDG[5])
    L.append(s); L.append(leg(0, BDG, 31+b*.3))
    if p['coil']:
        # 斜挎的一盘绳：四股，前头搭在肩上，后头坠到胯；股和股之间有缝，光只落在朝上的那几股
        s = ly(); base = [(41.4+b, 31+d), (34.6+b*.8, 33.4+d), (29+b*.6, 38.4+d), (27.6+b*.4, 44+d), (31+b*.3, 48.4+d), (37+b*.3, 48.6+d), (42.4+b*.5, 44.6+d), (45+b*.7, 38.6+d)]
        cx, cy = 36+b*.5, 40+d; ring = lambda o, sag=0: [(x+(x-cx)/np.hypot(x-cx, y-cy)*o, y+(y-cy)/np.hypot(x-cx, y-cy)*o+(w*.3+sag if y > 43 else 0)) for x, y in base]; path = lambda P, w_: ' '.join(f'{x:.2f},{y:.2f},{w_}' for x, y in P)
        s.fill(s.limb(path(ring(-.6), 4.7)), ROPE[0]); lm(s, path(ring(3.4, 2.2)[2:6], 1.5), [ROPE[0], ROPE[1], ROPE[2]], 1)                      # 最外头一股松了，往下坠着一截
        for o, c in ((2.9, (1, 2, 3)), (-1.1, (2, 3, 4)), (-5, (2, 3, 4))): lm(s, path(ring(o), 1.35), [ROPE[i] for i in c], 1)
        v(s, f'{30.4+b*.4},{35+d} {33+b*.4},{33.8+d} {34.6+b*.4},{38+d} {32+b*.4},{39.4+d}', ROPE[1:], 2, sh=ROPE[0]); s.line(s.a, f'{31.6+b*.4},{35.6+d} {33+b*.4},{38+d}', ROPE[1]); L.append(s)                                                                  # 扎住这一盘的那一圈
    if p['hoop']: L.append(hoop(0))
    # 头：扁长，黑白三道。白的不是一片白，朝光的亮，腮底下暗下去
    s = ly(); lm(s, f'{37+b},{34+d},5.8 {(39+b+X)/2},{(33+d+Y)/2},5.4 {X-2},{Y+1},5.4', BDG, 5); L.append(s); h = ly()
    v(h, r3(f'{X-.6},{Y-5} {X-.8},{Y-8.4} {X+1.4},{Y-9.4} {X+3.2},{Y-7.6} {X+2.6},{Y-4.6}'), BDK[:4], 2)
    H = v(h, r3(f'{X-7.4},{Y+.6} {X-6},{Y-4.6} {X-1},{Y-7} {X+4},{Y-5.6} {X+8.4},{Y-2} {X+12.4},{Y+.4} {X+13},{Y+3} {X+10.6},{Y+5} {X+5},{Y+6} {X-1},{Y+7.6} {X-6},{Y+5.6}'), BWH, 7, sh=BDG[0], bias=.0)
    D = h.blob(r3(f'{X-7.2},{Y-2.6} {X-3},{Y-4.4} {X+2},{Y-3.4} {X+7},{Y-.6} {X+11},{Y+1} {X+10.4},{Y+2.4} {X+5.4},{Y+2.4} {X},{Y+2} {X-4.4},{Y+3} {X-7.4},{Y+2.4}')) & H; h.vol(D, BDK, light=(.42, -.72), round_=3, clean=3); h.cut(D, r3(f'{X-3},{Y-3.6} {X+1.6},{Y-2.8} {X+4},{Y-1.6} {X+.4},{Y-1.8}'), BDK[4])                       # 过眼睛的黑道，上沿有一道受光
    h.cut(H & ~D, r3(f'{X-3},{Y+3.6} {X+3},{Y+3} {X+4},{Y+4.6} {X-1},{Y+5.8}'), BWH[3]); h.cut(H & ~D, r3(f'{X+4},{Y+3.2} {X+8.4},{Y+3} {X+8},{Y+4.4} {X+4.6},{Y+4.8}'), RPK[3]); h.cut(H, r3(f'{X-5.6},{Y+5} {X+1},{Y+6.4} {X+6},{Y+5} {X+4},{Y+7.6} {X-4},{Y+7.6}'), BWH[0])
    if p['chew']: v(h, r3(f'{X-1.6},{Y+3.4} {X+2},{Y+2.8} {X+5.4},{Y+3.6} {X+4.6},{Y+6.4+p["chew"]} {X+.4},{Y+7+p["chew"]} {X-2.4},{Y+5.8}'), BWH[1:], 3, sh=BWH[0])
    v(h, r3(f'{X+11.2},{Y+.2} {X+13.4},{Y+.2} {X+14},{Y+2} {X+12},{Y+3}'), ['#2a1a18', '#4a302c', '#8a6258'], 1); h.line(H, r3(f'{X+11.6},{Y+3.6} {X+8},{Y+4.6} {X+5},{Y+3.8}'), BDK[1])
    ex, ey = (int(round(float(q))) for q in r3(f'{X+3.6},{Y-.4}').split(',')); h.px(ex-1, ey-1, {0: 'ooo/okw/.oo', 1: '.../ooo/...', 2: '.../okw/.oo'}[p['shut']], {'k': '#140c0a', 'w': '#ffe8c0', 'o': '#a8804e'})
    v(h, r3(f'{X-5.6},{Y-3.6} {X-7.4},{Y-7.4} {X-5},{Y-9.4} {X-2},{Y-8} {X-1.8},{Y-4.4}'), BDK, 3, sh=BWH[0]); h.line(h.a, r3(f'{X-6.4},{Y-7.8} {X-4.8},{Y-8.8} {X-2.8},{Y-7.6}'), BWH[3]); h.cut(h.a, r3(f'{X-5},{Y-4.8} {X-5.4},{Y-7} {X-3.6},{Y-7.2} {X-3.2},{Y-4.8}'), RPK[0])
    if p['face'] < 0: k = int(round(X*2))-1; src = np.clip(k-np.arange(80), 0, 79); h.a = h.a[:, src]; h.rgb = h.rgb[:, src]
    if p['face'] == 1:          # 正脸：两道黑从耳朵过眼睛，一直收到鼻子两边
        h = ly(); [v(h, f'{X+k*3.4},{Y-4.6} {X+k*4.6},{Y-8.6} {X+k*7.4},{Y-8.4} {X+k*8.2},{Y-5} {X+k*6.4},{Y-2}', BDK[:4] if k > 0 else BDK, 2) for k in (1, -1)]; [h.cut(h.a, f'{X+k*4.6},{Y-5} {X+k*5.2},{Y-7.2} {X+k*6.8},{Y-7} {X+k*6.8},{Y-4.6}', RPK[0]) for k in (1, -1)]
        H = v(h, f'{X-7.6},{Y-1} {X-5.4},{Y-5.6} {X},{Y-7} {X+5.4},{Y-5.6} {X+7.6},{Y-1} {X+6.8},{Y+3.4} {X+4},{Y+6} {X+3},{Y+8.4} {X-3},{Y+8.4} {X-4},{Y+6} {X-6.8},{Y+3.4}', BWH, 6, sh=BDG[0]); D = H & False
        for k in (1, -1): m = h.blob(f'{X+k*2.2},{Y-5.6} {X+k*5.6},{Y-5} {X+k*6.4},{Y-1} {X+k*5},{Y+2.6} {X+k*2.6},{Y+5.6} {X+k*1.6},{Y+4.4} {X+k*2},{Y}') & H; D |= m
        h.vol(D, BDK, light=(.42, -.72), round_=2, clean=2); h.cut(H & ~D, f'{X-3},{Y+4.6} {X+3},{Y+4.6} {X+3.4},{Y+8.6} {X-3.4},{Y+8.6}', BWH[3]); v(h, f'{X-2},{Y+4.4} {X+2},{Y+4.4} {X+1.2},{Y+6.4} {X-1.2},{Y+6.4}', ['#2a1a18', '#4a302c', '#8a6258'], 1); h.line(H, f'{X-2.6},{Y+8} {X},{Y+7.4} {X+2.6},{Y+8}', BDK[1])
        [h.px(int(round(X+k*3.9))-1, int(round(Y-1)), 'oo.' if p['shut'] == 1 else 'okw/ook', {'k': '#140c0a', 'w': '#ffe8c0', 'o': '#a8804e'}) for k in (1, -1)]
    L.append(h)
    s = ly(); q = v(s, f'{X-9},{Y+4} {X-3},{Y+6.4} {X+3.4},{Y+6} {X+4},{Y+9} {X-1},{Y+11.6} {X-6},{Y+10} {X-10},{Y+7.4}', GRN, 3, sh=BDG[0]); s.line(q, f'{X-8.4},{Y+5.8} {X-3},{Y+8.4} {X+2.6},{Y+7.6}', GRN[1]); s.line(q, f'{X-5},{Y+9.4} {X-1},{Y+10} {X+2},{Y+9}', GRN[0]); s.line(q, f'{X-6.4},{Y+5.4} {X-2},{Y+7}', GRN[4]); v(s, f'{X-8.6},{Y+6.4} {X-12},{Y+8-w*.4} {X-14},{Y+11.6-w*.6} {X-11},{Y+12-w*.4} {X-8},{Y+9.4}', GRN[:4], 2, sh=BDG[0]); L.append(s)
    if p['hoop']: L.append(hoop(1))
    if p['bowl']:
        x, y = p['bowl']; s = ly(); v(s, f'{x-4.6},{y-1.4}! {x+4.6},{y-1.4}! {x+3.6},{y+1.6} {x+1.8},{y+3.4}! {x-1.8},{y+3.4}! {x-3.6},{y+1.6}', BOWL, 3); s.line(s.a, f'{x-4},{y-1} {x+4.2},{y-1}', '#e9cfa4'); v(s, f'{x-3},{y-1.4} {x-1.4},{y-3.4} {x+1.6},{y-3.6} {x+3},{y-1.4}', HAY[1:], 2); L.append(s)
    if p['food']: x, y = p['food']; s = ly(); v(s, f'{x-1.8},{y-1.2} {x+.6},{y-2} {x+2.2},{y-.4} {x+1.6},{y+1.6} {x-1.4},{y+1.4}', HAY[1:], 1, sh=BDK[1]); L.append(s)
    if p['strand']: s = ly(); lm(s, ' '.join(f'{x},{y},1.1' for x, y in p['strand']), ROPE[1:4], 1); L.append(s)
    L.append(armof((32.4, 36), e1, h1, BDG, 1))
    if p['flip']: mirror(L)
    return L
def paws(h1, h0, e1=None, e0=None): return dict(hands=(h1, h0), elbows=(e1 or ((h1[0]+32)/2-2, max(h1[1], 40)+4.4), e0 or ((h0[0]+42)/2+2, max(h0[1], 36)+6)))
def swalk(i):
    """十格一圈，一格 1.6；绳盘在胯上一颠一颠"""
    n, f = gait(i, 10, 1.6, 35, 3), gait(i+5, 10, 1.6, 37.6, 3); a = 2*np.pi*i/10; d = (.9, 1, .3, -.3, 0)[i % 5]; u = np.sin(a+.6)
    return dict(lean=1.8, dy=d, head=(45, 26+d*.7), tilt=6+u, rope=None, sway=-u*1.6, legs=((n[0], 62-n[1], n[1]), (f[0], 62-f[1], f[1])), **paws((36-u*2.4, 49), (52+u*2.6, 42), (28-u, 44.4), (50+u*1.4, 44)))
def srun(i):
    n, f = gait(i, 6, 4.6, 36, 5), gait(i+3, 6, 4.6, 38, 5); d = (1.4, .2, -1.4)[i % 3]; u = np.sin(2*np.pi*i/6+.5)
    return dict(lean=5, dy=d, head=(48, 27+d*.7), tilt=9, rope=None, sway=(2, .4, -1.6)[i % 3], legs=((n[0], 62-n[1], n[1]), (f[0], 62-f[1], f[1])), **paws((43-u*4, 47), (57+u*3, 42), (33-u*2, 47), (53+u, 46)))
SIT = dict(sit=1, dy=-3.6, coil=0, rope=None, head=(42.6, 23), tilt=7, legs=((43, 62, 0), (47, 62, 0)), bowl=(51, 42.4))
DOWN = dict(lean=3.4, dy=4, head=(45, 34), tilt=14, shut=2, legs=((26.4, 62, 0), (43.4, 62, 0)), hands=((52, 50), (53, 43.6)), elbows=((39.4, 53), (51.4, 51)), rope=(53, 41), sway=-1)
STOP = dict(rope=None, legs=((30, 62, 0), (41, 62, 0)))
SHEN = [ # 0～2 站在井口攥着绳子　3 4 拽　5～7 弯腰等，绳子动了一下　8 9 点头　10～15 坐着吃饭　16～25 走　26～30 停下抖绳子　31～36 跑回去　37～39 掉头（最后两格已经朝左）
    dict(), dict(dy=.6, head=(43, 26.6), sway=.4), dict(dy=.6, head=(43, 26.6), shut=1, sway=.4),
    dict(lean=1, dy=-.6, head=(44, 24.6), tilt=3, rope=(53, 21), hands=((52, 33), (53, 26)), elbows=((41, 43), (50.6, 38)), sway=1), dict(lean=-2.4, dy=2.4, head=(41, 28), tilt=9, shut=2, rope=(53, 32), hands=((52, 45.6), (53, 38.6)), elbows=((37, 49), (49, 47)), sway=-1.8, legs=((28, 62, 0), (43, 62, 0))),
    DOWN, dict(DOWN, dy=4.6, head=(45.4, 36), tilt=20, shut=1, sway=0), dict(DOWN, dy=3, lean=4.4, head=(46.4, 33.4), tilt=13, shut=0, hands=((52, 52.6), (53, 46.4)), elbows=((40, 53), (51.6, 53)), rope=(53, 44), sway=2),
    dict(dy=1, head=(43.6, 29), tilt=17, shut=1, sway=-.6), dict(dy=.2, head=(43, 25.6), tilt=4, sway=.4),
    dict(SIT, **paws((46, 44.6), (54, 44), (36, 45), (49, 43))), dict(SIT, head=(42.6, 23.6), chew=.6, shut=1, **paws((46, 44.6), (54, 44), (36, 45), (49, 43))), dict(SIT, head=(43.4, 24.6), tilt=15, shut=2, **paws((50, 39.6), (54, 44), (39, 45), (49, 43))),
    dict(SIT, head=(43, 24), tilt=9, food=(56, 30.4), **paws((53, 33), (54, 44), (42.6, 42.4), (49, 43))), dict(SIT, chew=1.4, shut=2, **paws((47, 43), (54, 44), (36.6, 45), (49, 43))), dict(SIT, lean=5, dy=-2.8, head=(48.6, 25), tilt=9, food=(61.4, 37.6), bowl=(52, 43.4), **paws((58, 39.6), (55, 45), (48.4, 48.4), (50, 45)))] \
    + [swalk(i) for i in range(10)] + [
    dict(STOP, dy=.4, head=(43.4, 28), tilt=16, shut=2, strand=((43, 41), (50, 42), (53, 48), (52, 55)), **paws((44, 41.6), (51, 40.6), (34, 45.6), (50.6, 45))),
    dict(STOP, dy=-.6, head=(43, 26), tilt=10, sway=1.4, strand=((45, 36), (52, 34), (57, 40), (58, 47), (62, 52)), **paws((46, 37), (52.6, 34), (36, 44), (52, 41.4))),
    dict(STOP, dy=1.6, head=(43.6, 28.6), tilt=15, shut=1, sway=-1.6, strand=((45, 46), (52, 47), (58, 42), (63, 46), (66, 54)), **paws((46, 47), (53, 46.6), (36, 49), (50.6, 48))),
    dict(STOP, dy=-.4, head=(43, 26.4), tilt=11, sway=1, strand=((45, 37.6), (52, 36), (56, 43), (61, 45), (63, 53)), **paws((46, 38.6), (52.6, 36), (36, 45), (52, 42.6))),
    dict(STOP, dy=.6, head=(43.2, 27), tilt=10, sway=-.4, strand=((42, 43), (49, 44), (52, 50), (52, 57)), **paws((43, 43.6), (50, 42.6), (33.6, 46.6), (49.6, 46)))] \
    + [srun(i) for i in range(6)] + [dict(STOP, dy=2.4, lean=1, head=(43, 31), tilt=22, shut=2, sway=1.6, **paws((36, 50), (50, 45), (28, 48), (49, 47))), dict(STOP, flip=1, dy=2.4, lean=1, head=(43.6, 29), tilt=14, shut=2, sway=-1.6, **paws((37, 50), (51, 44), (28, 47.6), (49.6, 46.6))), dict(STOP, flip=1, dy=.3, head=(44, 26.4), tilt=7, **paws((36, 48.6), (51, 42), (28, 44.6), (49.6, 44))), \
    # 40～46 坐着拍袋子，头往两边摇　47～54 往后摸着绳子，起身，套过头，落到肩上
    dict(SIT, pile=1, head=(42, 23), tilt=5, shut=2, **paws((24, 50), (54, 44), (21.4, 42), (49, 43))), dict(SIT, pile=1, dy=-3.2, head=(41.6, 24.4), tilt=10, shut=2, **paws((23.4, 57.4), (54, 44), (21.4, 47), (49, 43))),
    dict(SIT, pile=1, head=(41, 23.4), face=1, **paws((23.4, 57.4), (54, 44), (21.4, 47), (49, 43))), dict(SIT, pile=1, lean=-1, head=(37, 23.6), face=-1, tilt=6, shut=1, **paws((23.4, 57.4), (54, 44), (21.4, 47), (49, 43))), dict(SIT, pile=1, head=(41.4, 23.4), face=1, shut=1, **paws((23.4, 57), (54, 44), (21.4, 47), (49, 43))), dict(SIT, pile=1, lean=.6, head=(43.4, 23.6), tilt=6, shut=1, **paws((23.4, 57.4), (54, 44), (21.4, 47), (49, 43))), dict(SIT, pile=1, head=(41, 23.4), face=1, **paws((23.4, 57.4), (54, 44), (21.4, 47), (49, 43))),
    dict(SIT, pile=1, lean=-3, dy=-2.4, head=(34.6, 26), face=-1, tilt=16, shut=2, bowl=None, **paws((19.4, 54), (46, 48), (20, 45), (48, 43))),
    dict(coil=0, rope=None, lean=4, dy=3, head=(46, 31), tilt=14, shut=2, legs=((36, 62, 0), (45, 62, 0)), hoop=(33, 53, 7, 4.4, -16), **paws((27, 54), (47, 50), (26, 46), (50, 44))),
    dict(coil=0, rope=None, lean=2, dy=1, head=(44, 27.6), tilt=12, shut=2, legs=((33, 62, 0), (43, 62, 0)), hoop=(47, 43, 9, 5, -6), **paws((39, 45), (55.4, 42), (31, 46.6), (52, 41))),
    dict(coil=0, rope=None, dy=-.4, head=(42.6, 26.6), tilt=2, shut=1, legs=((31, 62, 0), (42, 62, 0)), hoop=(43, 13, 10.6, 4, -4), **paws((33.4, 16.6), (53, 14.6), (26.4, 27.6), (53.6, 26))),
    dict(coil=0, rope=None, dy=.4, head=(43, 26.8), tilt=14, shut=1, legs=((30, 62, 0), (42, 62, 0)), hoop=(41, 31, 11, 4.4, 8), **paws((30.6, 33.6), (52, 33), (25, 41), (52.4, 41))),
    dict(STOP, dy=1.4, head=(43, 27.6), tilt=12, sway=2.4, **paws((35, 37), (51, 43), (28, 45.6), (49.6, 45))), dict(STOP, dy=-.2, head=(43, 26), tilt=6, sway=-1, **paws((36, 40), (51, 42), (28.4, 46), (49.6, 44))), dict(STOP, dy=.2, head=(43.4, 26.2), tilt=8, sway=.4, **paws((36, 48.6), (51, 42), (28, 44.6), (49.6, 44)))]
SHEN += [dict(q, pile=1) for q in SHEN[10:16]]          # 55～60 同 10～15，屁股底下垫着绳子：晌午坐袋子上用
# ═════ 葱爷：西沟口拉吊桥、屋顶种葱的，一颗老葱头。身子是球根，外皮干得翘边，葱管当头发，一把须根当胡子
ONI = ramp(70, .034, [.42, .55, .67, .77, .86, .93], 34); PAP = ramp(50, .078, [.38, .49, .59, .68, .77], 16); SCA = ramp(122, .080, [.33, .44, .55, .65, .74, .83], -22); DRY = ramp(82, .056, [.42, .52, .62, .72], 10); RTS = ramp(22, .056, [.33, .45, .55, .64, .73], 26); BRD = ramp(84, .020, [.58, .69, .80, .89, .95], 6); UMB = ramp(100, .026, [.56, .67, .78, .87], 8)
RTF = ramp(10, .040, [.27, .35, .43, .51], 20)       # 远的那条腿、那只手：压暗一档
def cong(p=None):
    """c = 球根正中，lean = 往后仰几度。手、脚的位置是桥那边定好的，绳子对着它，别挪。脚底往前 0 = 镇坐标 7861"""
    p = {**dict(c=(36, 51), lean=26, hands=((47, 49), (55, 48)), elbows=None, feet=((44, 63, 0), (52, 63, 0)), hip=((5, 8.6), (8, 7)), knee=((48, 56), (53, 54.6)), grip='攥', shut=0, up=0, sway=0, sit=0, mouth=0, perk=0, brow=0, look=0, stub=0), **(p or {})}
    L = []; ly = lambda: S(80, 68); (cx, cy), le, w = p['c'], p['lean'], p['sway']; an = np.radians(-le); u = p['up']
    def xy(x, y): return cx+x*np.cos(an)-y*np.sin(an), cy+x*np.sin(an)+y*np.cos(an)
    def t(q): return ' '.join('%.2f,%.2f' % xy(z[0], z[1])+(',%.2f' % z[2] if len(z) > 2 else '') for z in q)
    def leg(i, R):
        s = ly(); fx, fy, tip = p['feet'][i]; h = xy(*p['hip'][i]); k = p['knee'][i]; flesh(s, ((*h, 2.3), ((h[0]+k[0])/2, (h[1]+k[1])/2-.4, 2.2), (*k, 2.1), ((k[0]+fx)/2+.2, (k[1]+fy)/2, 1.8), (fx-.4, fy-1.6, 1.7)), R, 4, sh=ONI[0] if i == 0 else None, inner=150, limb=1)
        g = lambda q: rot(q, tip, fx, fy-1)
        for x, y, r in ((-2.6, .1, 1), (3.6, .1, 1.1), (1, .3, 1.2)): lm(s, g(f'{fx-.4},{fy-2.2},1.6 {fx+x*.6},{fy-1.4},{r+.3} {fx+x},{fy-.7+y*.4},{r*.8}'), R, 2)                       # 脚是三根粗须根，叉开踩着
        s.a[64:] = False; return s
    def hand(s, x, y, R):
        x, y = int(round(x)), int(round(y)); k, ox, oy = {'攥': ('.cd./bcde/accd/bcde/.ab.', -1, -2), '张': ('d.d./.dcd/bccc/.bcd/..a.', -1, -2), '搭': ('.cc./bcde/bdad/a.a.', -1, -1), '撑': ('.cd./bcde/dada', -1, -1), '指': ('...ccd./deeedcc/...bccc/...abb.', -5, -1)}[p['grip'] if isinstance(p['grip'], str) else p['grip'][R is RTF]]
        s.px(x+ox, y+oy, k, {'a': R[0], 'b': R[1], 'c': R[2], 'd': R[3], 'e': R[-1]})
    def armof(i, a, R):
        h = p['hands'][i]; a = xy(*a); e = (p['elbows'] or (None, None))[i] or ((a[0]+h[0])/2, (a[1]+h[1])/2+1.8); s = ly(); q = f'{a[0]},{a[1]},2.4 {e[0]},{e[1]},2 {h[0]},{h[1]},1.5'
        flesh(s, ((*a, 2.1), ((a[0]+e[0])/2, (a[1]+e[1])/2+.2, 1.9), (*e, 1.8), ((e[0]+h[0])/2, (e[1]+h[1])/2, 1.6), (*h, 1.3)), R, 4, sh=ONI[0] if i == 0 else None, inner=-80, limb=1); hand(s, *h, R); s.a[64:] = False; return s
    def leaf(x0, n, a, bend, wd, kind='', R=SCA):
        """一根葱管：从脖子里长出来，一路往下坠。折 = 中间折断耷拉下来，花 = 顶上开着葱花球，枯 = 尖儿黄了"""
        a, bend = a*(1-.5*p['perk']), bend*(1-1.2*p['perk']); s = ly(); x, y = xy(x0, -11.4); th = np.radians(-le*(1-.5*max(p['perk'], 0))+a); P = [(x, y, wd*.8)]; N = 14; cut = .56 if kind == '折' else 9
        for i in range(1, N+1):
            k = i/N; th += np.radians(bend+w*.9*(k > .2))/N*(1+k)
            if k > cut: th += np.radians((118 if a > -8 else -118)*(1-.45*p['perk'])); cut = 9
            x += n/N*np.sin(th); y -= n/N*np.cos(th); P.append((x, y, wd*(1.06-.62*k**1.6) if kind != '花' else wd*.72))
        q = ' '.join('%.2f,%.2f,%.2f' % z for z in P); M = lm(s, q, R, 2); c, nn = spine(q, 1); m = len(c); s.line(M, ' '.join('%.2f,%.2f' % tuple(c[int(z*(m-1)), :2]+nn[int(z*(m-1))]*np.sign(nn[int(z*(m-1))][0]*-1 or 1)*wd*.42) for z in (.06, .3, .5)), R[-1])
        if kind == '枯': j = int(m*.74); s.cut(M, s_poly(c[j:, :2], 2.4), DRY[1]); s.cut(M, s_poly(c[int(m*.86):, :2], 2), DRY[2])
        if kind == '折': j = int(m*.56); s.line(M, '%.2f,%.2f %.2f,%.2f' % (*(c[j, :2]-nn[j]*wd), *(c[j, :2]+nn[j]*wd)), R[0]); s.cut(M, s_poly(c[int(m*.84):, :2], 2), DRY[1])
        if kind == '花':
            v(s, f'{x-3.6},{y-.4} {x-2.6},{y-3.4} {x+.4},{y-4.6} {x+3.2},{y-3} {x+3.8},{y+.2} {x+2},{y+2.4} {x-1.8},{y+2.4}', UMB, 3, sh=SCA[1])
            s.cut(s.a.copy(), f'{x-.6},{y-4.8} {x+4.4},{y-4} {x+4.2},{y+.6} {x+1.6},{y-1}', UMB[3]); s.cut(s.a.copy(), f'{x-4.4},{y-.2} {x-1},{y+.6} {x+2.4},{y+3} {x-3},{y+3}', UMB[0]); s.px(int(round(x-2)), int(round(y-2)), 'aa', {'a': UMB[2]})
        return s
    def s_poly(c, r): return ' '.join(f'{x-r:.2f},{y-r*.4:.2f}' for x, y in c[::4])+' '+' '.join(f'{x+r:.2f},{y+r*.4:.2f}' for x, y in c[::-4])
    L += [leaf(-1.4, 19, -30, -34, 1.5, '枯', SCA[:5]), leaf(1.4, 20, 14, 26, 1.5, '', SCA[:5]), leaf(.4, 23, -4, 8, 1.2, '花', SCA[:5])]
    if p['stub']: s = ly(); x, y = p['hands'][1]; q = f'{x-2},{y+.6},.9 {x+3.6},{y-.4},.9 {x+8},{y+2.4},.8 {x+11},{y+6.4},.7'; M = lm(s, q, ROPE[1:], 1); s.line(M, f'{x+1},{y-.4} {x+4},{y-.6} {x+7.6},{y+1.8}', ROPE[-1]); L.append(s)      # 手里还剩半截绳尾，正在抽走
    L += [leg(1, RTF), armof(1, (6, -1.4), RTF)]
    # 球根：下半鼓，脖子收得细，一道一道的筋从脖子拉到根
    s = ly(); M = v(s, t([(-2.6, -13), (-4.6, -9.4), (-9, -5), (-11.4, .6), (-10.4, 6), (-5.6, 10.4), (0, 11.4), (5.6, 10.2), (10.2, 6), (11, .6), (8.8, -5), (4.6, -9.4), (2.6, -13)]), ONI, 10, bias=.02)
    for f, c in ((-.46, 2), (-.1, 3), (.3, 3), (.72, 2)): s.line(M, t([(f*3, -11.4), (f*8.6, -5), (f*11.4, .8), (f*9.6, 6.4), (f*3, 11)]), ONI[c])
    s.cut(M, t([(1.4, -9.6), (3.4, -9), (6.4, -5.4), (4.4, -4.6), (2, -6.4)]), ONI[5])
    # 干了的外皮：包着后背那半边，前沿裂得一高一低，有一片翘出去
    K = s.cut(M, t([(-3, -13), (-12, -7), (-13, 6), (-6, 12), (-5, 10.4), (-6.8, 6.4), (-4.4, 3.4), (-7.4, .6), (-5, -3.4), (-6, -6), (-2, -9.6), (-1.6, -13)]), PAP[2]); s.cut(M, t([(-7, -7.4), (-5.4, -6.6), (-6.4, -3), (-9, 0), (-9.8, -2.4)]), PAP[3]); s.cut(M, t([(-11.6, 2), (-8, 4), (-5.6, 8), (-5, 11.6), (-10, 8)]), PAP[1])
    for q, c in (([(-3, -12), (-7.4, -5), (-9, 1), (-7.6, 7)], 1), ([(-1.6, -12.4), (-2, -9.6), (-5.8, -6), (-4.8, -3.4), (-7.2, .6), (-4.2, 3.4), (-6.6, 6.4), (-4.8, 10)], 4)): s.line(M, t(q), PAP[c])
    s.line(M, t([(-1, -9.4), (-4.8, -5.8), (-3.8, -3.2), (-6.2, .8), (-3.2, 3.6), (-5.6, 6.6)]), ONI[1])
    v(s, t([(-10.4, -2.6), (-13, -4.6), (-14, -3), (-12.6, .4), (-10.6, 1.4)]), PAP[1:], 1); L.append(s)
    # 脸：眼皮耷拉，两撮干皮当眉毛，鼻头是个小疙瘩，须根胡子往下坠
    s = ly(); lk = p['look']; f = lambda x, y: xy(x+lk*(1-abs(x-4)*.04), y-u)
    for x, y in ((3.4, -3.4), (8, -3.2)):
        ex, ey = (int(round(z)) for z in f(x, y)); s.px(ex-1, ey-1, {0: 'bbb/kwk/.a.', 1: 'aaa/kkk', 2: 'wkk/wkk/.w.', 3: 'kkk/kwk/kkk', 4: 'bbb/wkk'}[p['shut']], {'k': '#22130f', 'w': '#ffe8c0', 'a': ONI[1], 'b': ONI[2]})
    for q in ([(1, -5.4), (3.4, -6.8), (5.4, -5.6)], [(7, -5.8), (9.2, -6.4), (10.6, -4.8)]): lm(s, ' '.join('%.2f,%.2f,.8' % f(z[0], z[1]-p['brow']) for z in q), PAP[1:], 1)
    n = f(6.6, -.6); v(s, f'{n[0]-1.6},{n[1]+.6} {n[0]-.4},{n[1]-1.4} {n[0]+1.8},{n[1]-.6} {n[0]+1.6},{n[1]+1.4} {n[0]-.4},{n[1]+1.8}', [ONI[1], PAP[2], PAP[3], PAP[4]], 1)
    if p['mouth']: m_ = f(6.4, 2.6); s.px(int(round(m_[0]))-1, int(round(m_[1])), '.kk/kkk', {'k': '#3a1d18'})
    b_ = f(5.4, 2); s.fill(s.limb(f'{b_[0]-.6},{b_[1]+1},4 {b_[0]+w*.3-.4},{b_[1]+7},1.6') & M, ONI[2])
    for i, (x, ln_, d_) in enumerate(((2.8, 3.6, -1.4), (4, 5.6, -.6), (5.4, 7, .2), (6.8, 5.8, .6), (8, 3.8, 1.2))): b0 = f(x, 2.2+(.5-abs(i-2)*.3)); lm(s, f'{b0[0]},{b0[1]},1.2 {b0[0]+d_*.7+w*.2},{b0[1]+ln_*.5},1 {b0[0]+d_+w*.4},{b0[1]+ln_*.86},.6', BRD[1:] if i % 2 == 0 else BRD[:4], 1)
    if p['mouth'] == 2: m_ = f(6.2, 2.8); v(s, f'{m_[0]-2},{m_[1]-.4} {m_[0]+.4},{m_[1]-1} {m_[0]+2.4},{m_[1]-.2} {m_[0]+1.4},{m_[1]+2} {m_[0]-1},{m_[1]+2}', ['#2e1512', '#4a221e'], 1); s.line(s.a, f'{m_[0]-.4},{m_[1]+1.6} {m_[0]+1},{m_[1]+1.4}', '#b4645a')      # 说话：胡子中间张开一个口
    L.append(s); L.append(leg(0, RTS))
    L += [leaf(-1.6, 21, -14, -22, 1.8), leaf(1, 19, 4, 10, 1.7, '折'), leaf(-.2, 13, -40, -60, 1.4, '枯')]
    s = ly(); v(s, t([(-3.2, -9.6), (-3, -13.4), (0, -14.6), (3, -13.4), (3.2, -9.6), (0, -8.8)]), [ONI[2], ONI[3], ONI[4], ONI[5]], 2); s.line(s.a, t([(-1, -13.4), (-1, -9.6)]), ONI[2]); s.line(s.a, t([(1.4, -13.4), (1.6, -9.6)]), SCA[4]); L.append(s)      # 脖子：葱白，套在葱管外头
    L.append(armof(0, (-1.4, -.6), RTS if p['grip'][0] != '指' else [RTS[min(i+1, len(RTS)-1)] for i in range(len(RTS)-1)]+['#f0cf9c'])); return L
def _co(town, le, **k):
    """town = 左手、右手、左脚、右脚、球根正中，镇坐标，照 给sand-beings_葱爷拉桥.md"""
    q = [(x-7861+36, y+2429+63) for x, y in town]; f = k.pop('tip', (0, 0)); kn = k.pop('dk', ((3, -8), (3, -9.4))); return dict(c=q[4], lean=le, hands=(q[0], q[1]), feet=((*q[2], f[0]), (*q[3], f[1])), knee=tuple((q[2+i][0]+kn[i][0], q[2+i][1]+kn[i][1]) for i in (0, 1)), **k)
def mix(a, b, t, **k):
    """两格之间补一格。数字走中间，抓法和眼神到一半就换"""
    d = dict(c=(36, 51), lean=26, hip=((5, 8.6), (8, 7)), elbows=None, grip='攥', shut=0, up=0, sway=0, mouth=0, perk=0, brow=0); a, b = {**d, **a}, {**d, **b}
    def m(x, y): return x if x is y or isinstance(x, str) or isinstance(y, str) or x is None or y is None else tuple(m(i, j) for i, j in zip(x, y)) if isinstance(x, tuple) else x+(y-x)*t
    o = {q: (b if t >= .5 else a)[q] if q in ('shut', 'mouth', 'grip') or None in (a[q], b[q]) else m(a[q], b[q]) for q in a}; return {**o, **k}
PU = [_co(((7872, -2443), (7880, -2444), (7869, -2429), (7877, -2429), (7861, -2441)), 26),
      _co(((7875, -2444), (7883, -2444), (7870, -2429), (7878, -2429), (7865, -2443)), 15, brow=.8, sway=-5, shut=3, dk=((2, -8.6), (2.4, -10))),
      _co(((7871, -2442), (7879, -2443), (7869, -2429), (7877, -2429), (7859, -2441)), 33, shut=1, sway=7, dk=((1.6, -6.6), (2, -8))),
      _co(((7872, -2443), (7880, -2444), (7869, -2429), (7877, -2429), (7861, -2441)), 28, shut=1, sway=2)]
SE = _co(((7873, -2443), (7881, -2444), (7869, -2429), (7877, -2429), (7863, -2442)), 20, shut=2, up=2, brow=1.4, perk=.9, mouth=1)
LG = [_co(((7871, -2448), (7880, -2450), (7869, -2429), (7877, -2430), (7857, -2441)), 40, grip='张', elbows=((38, 55), (45, 54.4)), shut=3, brow=1.6, mouth=1, sway=-10, perk=.3, tip=(-6, -14)),
      _co(((7847, -2434), (7870, -2447), (7872, -2434), (7877, -2437), (7857, -2441)), 52, grip=('撑', '张'), elbows=((22, 52), (41, 51)), shut=1, brow=-.4, mouth=1, sway=14, perk=-.3, tip=(-40, -46), dk=((-5, -4), (-5, -5))),
      _co(((7848, -2430), (7864, -2434), (7871, -2429), (7876, -2430), (7858, -2440)), 22, grip=('撑', '搭'), elbows=((25, 55), (39, 53)), shut=2, up=3, brow=1.2, mouth=1, sway=2, tip=(-8, -14), dk=((-3.4, -8), (-3.6, -7.6))),
      _co(((7850, -2434), (7867, -2437), (7860, -2429), (7867, -2429), (7860, -2443)), -8, grip=('张', '搭'), elbows=((23, 51), (43, 50)), hip=((-1, 9.4), (4, 9)), shut=1, sway=-4, dk=((1.6, -3.6), (2, -3.6))),
      dict(c=(23, 40), lean=4, hands=((21, 50), (30, 50)), elbows=((17.4, 46.6), (32.4, 45.6)), feet=((25, 63, 0), (32, 63, 0)), hip=((1, 9.4), (5.4, 9)), knee=((27.4, 52.6), (33.6, 52.4)), grip='搭', up=2, shut=2, brow=.6)]
UP = dict(c=(32, 44), lean=0, hands=((20, 53), (42, 50)), elbows=((20, 46), (42.6, 45)), feet=((30, 63, 0), (37, 63, 0)), hip=((-2, 9.6), (3.4, 9.4)), knee=((31.4, 57.6), (38, 57.4)), grip='搭', shut=1)
RF = {**PU[0], 'brow': -1.2, 'look': 0}; PT = {**RF, 'look': -4.4, 'shut': 3, 'mouth': 1, 'brow': 1, 'sway': -6, 'grip': ('指', '攥'), 'perk': .85, 'hands': ((13, 45), PU[0]['hands'][1]), 'elbows': ((23, 55.8), None)}
PK = {**PU[0], 'c': (37, 49.6), 'lean': 9, 'look': -5, 'up': 2.6, 'shut': 2, 'brow': 1.4, 'perk': .95, 'mouth': 0}
CONG = [ # 0 拽着　1 桥要拖他　2 被拖过去　3 往回坐　4 坐到底，葱叶甩过去　5 收回来　6 歇一口气，肩膀落下
    PU[0], mix(PU[0], PU[1], .4, sway=6, shut=0, hands=PU[0]['hands']), PU[1], mix(PU[1], PU[2], .5, sway=-9, shut=3, brow=-.5, hands=PU[1]['hands']), PU[2], mix(PU[2], PU[3], .5, sway=-4, shut=1, hands=PU[2]['hands']), PU[3],
    # 7 愣住　8 葱叶全竖起来，抬头看　9 落回去一点　10 眨一下
    mix(PU[0], SE, .4, shut=3, perk=-.25, hands=PU[0]['hands']), {**SE, 'perk': 1.15, 'up': 2.6}, SE, {**SE, 'shut': 1, 'brow': .6, 'perk': .8},
    # 11 手一松　12 往后倒　13 坐到地上，脚翘起来　14 弹一下　15 脚落下
    LG[0], mix(LG[0], LG[1], .5, sway=-14, grip='张', shut=3, c=(32, 52), elbows=((37, 53), (45, 51)), stub=1), LG[1], mix(LG[1], LG[2], .3, sway=-12, shut=1, perk=.2), mix(LG[1], LG[2], .75, sway=6, shut=0),
    # 16 抬头看桥　17 疙瘩卡住，一缩　18 缩着往上瞄　19 松口气
    LG[2], {**LG[2], 'c': (33, 52), 'up': -1, 'shut': 1, 'brow': -1, 'perk': 1.1, 'mouth': 0, 'lean': 18}, {**LG[2], 'c': (33, 52), 'up': 1, 'shut': 4, 'perk': .8, 'mouth': 0, 'lean': 18}, {**LG[2], 'mouth': 0, 'shut': 1, 'brow': 0, 'up': .6, 'sway': -2},
    # 20 往前倾，撑腿　21 站起来一半　22 站直　23 24 拍屁股上的土
    mix(LG[2], LG[3], .5, sway=8, shut=1, mouth=0, grip=('撑', '搭')), LG[3], {**UP, 'sway': 5}, {**UP, 'hands': ((18, 52), (42, 50)), 'elbows': ((19.4, 45.4), (42.6, 45)), 'sway': -3, 'lean': 3}, {**UP, 'hands': ((23, 56), (42, 50)), 'elbows': ((18.6, 50), (42.6, 45)), 'sway': 2, 'lean': 5},
    # 25 往后退一步　26 往下坐　27 坐实　28 坐在凳上看桥　29 眨眼　30 低头歇着　31 葱叶晃
    {**UP, 'c': (28, 43.4), 'lean': 4, 'hands': ((22, 53), (37, 51)), 'elbows': ((18, 47), (38.6, 46)), 'feet': ((25, 63, 0), (35, 62, 14)), 'knee': ((27, 56.6), (34.6, 56)), 'sway': 4},
    {**mix(UP, LG[4], .7), 'c': (24, 41), 'lean': -5, 'shut': 1, 'sway': -7, 'up': 0}, {**LG[4], 'c': (23, 41), 'shut': 1, 'up': 0, 'sway': 8, 'brow': 0}, LG[4], {**LG[4], 'shut': 1, 'sway': 2}, {**LG[4], 'up': 0, 'shut': 0, 'brow': 0, 'sway': 1}, {**LG[4], 'up': 0, 'shut': 0, 'brow': 0, 'sway': 5},
    # 不肯放 32 绷住 33 脸甩过去 34 甩回来 35 甩过去，小一点 36 胳膊肘抬起来 37 反手往身后一指 38 又点一下 39 抓回去　探头看结 40 直起来 41 脖子伸长往后瞅 42 眨眼 43 点头
    {**RF, 'brow': -.8}, {**RF, 'look': -5.4, 'sway': 13, 'shut': 1}, {**RF, 'look': 3.2, 'sway': -13, 'shut': 1}, {**RF, 'look': -4.4, 'sway': 8, 'shut': 0, 'mouth': 1},
    {**RF, 'look': -2, 'sway': -3, 'shut': 3, 'mouth': 1, 'grip': ('张', '攥'), 'hands': ((27, 46), RF['hands'][1]), 'elbows': ((31.6, 56), None)}, {**PT}, {**PT, 'hands': ((14, 41.4), RF['hands'][1]), 'elbows': ((23, 54.4), None), 'sway': 4, 'mouth': 0}, {**RF, 'look': -1, 'sway': 3, 'shut': 0, 'hands': ((44, 50.4), RF['hands'][1])},
    {**PK, 'look': 0, 'lean': 16, 'perk': .3, 'up': 1}, PK, {**PK, 'shut': 1, 'perk': .7}, {**PK, 'look': -1, 'lean': 18, 'up': -1.4, 'shut': 1, 'perk': .2, 'brow': 0, 'sway': 4}]
# ═════ 飞碟来了：每人一小段，最后一格停住；灯走了先动眼睛再动身子。动作名：街上的人 bow / unbow（跟 air.hush 走），空着手的加 _bare；鼾叔尺叔 cower / uncower（跟 law.looming 走，缩着就看不见摊子，pickings.gd 认这个名字）
CUI += [ # 14 抬眼一看，剩下半片叶子塞进嘴 15 抓住帽子两边 16 拉下来 17 停：一棵菜 18 前沿掀起一条缝 19 松手
    dict(head=(39, 35.6), eyes='O', gaze=0, mouth=0, puff=.35, item=None, near=((35, 50), (44, 42)), far=((46, 49), (50, 42)), leaf=1),
    dict(head=(38.6, 37), eyes='O', gaze=1, puff=.35, item=None, near=((27, 47), (26.6, 36)), far=((50, 47), (51, 35)), leaf=-1.6, lean=-1),
    dict(head=(38, 40), hood=.6, item=None, near=((25, 50), (24.6, 41.6)), far=((51, 50), (52, 42)), lean=-1.6),
    dict(head=(37.6, 41.6), hood=1.1, item=None, near=((24.4, 51.6), (23.6, 45)), far=((51.4, 51.6), (51.6, 45)), lean=-2),
    dict(head=(37.6, 41), hood=.4, peep=4.2, eyes='o', gaze=1, item=None, near=((25.4, 51), (24.6, 45)), far=((50.4, 48), (51.6, 36.6)), lean=-2),
    dict(head=(38.6, 37.6), eyes='o', gaze=1, mouth=3, item=None, near=((27, 48), (26.6, 38)), far=((50, 48), (51, 37)), leaf=1.8, lean=-1)]
_in = dict(far=((43.4, 50.6), (47, 48.6)))
HAN += [ # 13 醒了，只睁眼 14 脖子往回抽 15 进去了，帽子还在半空 16 停：罐盖堵着壳口 17 盖子底下一只眼 18 头探出来
    dict(head=(44.2, 36), hat=.4, tilt=4, eyes='O', gaze=0), dict(_in, head=(41.4, 38), hat=.2, hop=2.4, tilt=-4, eyes='s', breath=-.4),
    dict(_in, head=(40.4, 43), hat=.6, hop=4, tilt=-4, breath=.4, tuck=2), dict(_in, head=(41, 46.4), hat=1, hop=.4, tilt=9, breath=.8, tuck=2),
    dict(_in, head=(41, 41), hat=.6, hop=1, tilt=4, eyes='o', gaze=1, breath=.6), dict(head=(43, 37.4), hat=.6, tilt=6, eyes='s', breath=.2),
    dict(_in, head=(41, 46.4), hat=.8, hop=1.6, tilt=6, breath=.1, tuck=2)]      # 19 壳里喘气，罐盖顶起来一点
_hug = dict(near=((36.4, 50.4), (47, 47)), far=((46.6, 47), (49.6, 41)), bit=11)
CHI += [ # 23 眼睛往上 24 一把把布搂过来，蹿直 25 停：抱着布装树枝 26 睁一条缝 27 软下来 28 停久了触角一颤，布跟着紧一紧
    dict(near=((38, 50), (45.4, 43)), far=((47, 47.6), (57.4, 42)), pin=1, bit=0, eyes='O', brow=1, feel=-1.4, head=(40.4, 25)), dict(_hug, eyes='O', brow=1, head=(41.6, 21), neck=(36.4, 32), slim=.6, ant=-1.4),
    dict(_hug, eyes='-', head=(42.4, 17.6), neck=(37.6, 28.4), slim=1, ant=.6), dict(_hug, eyes='s', head=(42.4, 17.6), neck=(37.6, 28.4), slim=1, ant=.6),
    dict(_hug, eyes='o', head=(41.4, 23), neck=(35.8, 34), slim=.4, chew=1, feel=1, sway=.8), dict(_hug, near=((36.4, 50), (46.4, 46)), far=((46.4, 46.6), (49, 40.4)), eyes='-', head=(42, 18), neck=(37.4, 28.8), slim=1, ant=-.8, sway=.5)]
DING += [ # 44 眼往上翻 45 两手扶住 46 停：矮下去半截，罐子一点没歪 47 睁眼往上瞧 48 起来一半　空着头：49 50 停 51 52
    dict(HEAD, eyes='u', neck=(35.4, 38.6), mouth=1), dict(HEAD, near='罐底', far='罐口', hip=(34.2, 52.6), neck=(35.4, 41.6), eyes='u', mouth=2, skirt=-.6), dict(HEAD, near='罐底', far='罐口', hip=(33.6, 55), neck=(35, 45.6), eyes='-', mouth=3), dict(HEAD, near='罐底', far='罐口', hip=(33.6, 55), neck=(35, 45.6), eyes='u', mouth=3), dict(HEAD, near='罐底', far='罐口', hip=(34.2, 52), neck=(35.4, 41), eyes='s', mouth=1, skirt=.5),
    dict(eyes='u', mouth=1, neck=(35.4, 39), leaf=-1.6), dict(near=(42.4, 49), far=(33, 50), hip=(33.4, 54.6), neck=(35, 45), eyes='-', mouth=3, leaf=-3.6), dict(near=(42.4, 49), far=(33, 50), hip=(33.4, 54.6), neck=(35, 45), eyes='u', mouth=3, leaf=-3), dict(hip=(34.2, 52), neck=(35.4, 41), eyes='s', mouth=1, leaf=-1)]
TANG += [ # 31 喊到一半抬头 32 手往嘴上捂 33 停：两手捂着嘴，眼睛往上 34 眼睛先下来 35 松手，糖粘在嘴上扯出丝
    dict(near=(44, 48.6), far=(52, 46), pull=.6, head=(41.6, 28), tilt=-8, mouth=1.4, gaze=2, tail=1), dict(near=(41, 41.6), far=(48.6, 40), pull=.3, yaw=1, side=2, head=(43, 30), dy=1, lean=-.2, mum=1, tail=-1),
    dict(near=(37.4, 37), far=(42.4, 37.6), pull=0, yaw=2, side=2, tilt=-24, head=(39.6, 32.6), dy=2.4, lean=-1.2, mum=2, tail=-2.4), dict(near=(37.4, 37), far=(42.4, 37.6), pull=0, yaw=2, side=1, tilt=-24, head=(39.6, 32.6), dy=2.4, lean=-1.2, mum=2, tail=-2.4),
    dict(near=(45, 45.6), far=(52, 44), pull=0, yaw=1, side=1, head=(42.4, 30), dy=1.2, lean=-.4, tail=0, thread=(47.6, 34))]
WHO3 = {'chi': (chi, CHI), 'ding': (ding, DING), 'cui': (cui, CUI), 'han': (han, HAN), 'tao': (tao, TAO), 'sao': (sao, SAO), 'piao': (piao, PIAO), 'tang': (gek, TANG), 'dian': (dian, DIAN), 'bian': (bian, BIAN), 'daz': (daz, DAZ), 'shen': (shen, SHEN), 'cong': (cong, CONG)}
def cells(n): f, P = WHO3[n]; return [bake(f(p)) for p in P]
def look(n, out, k=1, cols=6, sc=5):
    A = cells(n); o = Image.new('RGB', (cols*80*sc, -(-len(A)//cols)*68*sc), (224, 168, 140))
    for i, a in enumerate(A): q = Image.fromarray(a[k]).resize((80*sc, 68*sc), 0); o.paste(q, (i % cols*80*sc, i//cols*68*sc), q)
    o.save(out)
def check(n):
    """半透明、碰边、脚底行、飘着的碎块、胳膊伸直斜举"""
    bad = 0; f, P = WHO3[n]; base = 63
    for k, p in enumerate(P):
        ARMS.clear(); f(p)
        for a in ARMS:
            a = np.array(a); d = a[-1]-a[0]; L = np.hypot(*d); go = np.hypot(*np.diff(a, axis=0).T).sum(); up = np.degrees(np.arctan2(-d[1], abs(d[0])))
            if L > 10 and L/go > .9 and 15 < up < 80: print(n, k, '胳膊伸直斜举', a.round(1).tolist()); bad += 1
    for k, (r_, q) in enumerate(cells(n)):
        m = q[..., 3] > 0; lab, c = ndi.label(m, np.ones((3, 3))); sz = sorted(ndi.sum(m, lab, range(1, c+1)))[:-1]; sz = [] if P[k].get('fly') and len(sz) <= len(P[k]['fly']) else sz; ys, xs = np.where(m); w = []
        if set(np.unique(q[..., 3]))-{0, 255}: w.append('半透明')
        if (ys.min() < 1 and n != 'piao') or xs.min() < 1 or xs.max() > 78: w.append('碰边')
        if ys.max() != P[k].get('low', base) and not P[k].get('off'): w.append(f'脚底 {ys.max()}')
        if sz and not P[k].get('air'): w.append(f'单独的块 {[int(z) for z in sz]}')
        if w: print(n, k, w); bad += 1
    print(n, len(P), '格，毛病', bad); return bad
if __name__ == '__main__' and sys.argv[1] == '看': check(sys.argv[3]); look(sys.argv[3], sys.argv[2])
CHOLD = [0]*6+[1, 2, 2, 3, 4, 4, 4, 5]+[6]*7+[0]*5+[1, 2, 3, 4, 4, 5]+[6]*8+[0]*4
CONGA = {'idle': dict(frames=CHOLD, loop=True, note='拽着绳往后坠。桥一沉把他拖过去，他再一屁股坐回来'), 'see': dict(frames=[7, 7, 8, 9, 9, 9, 10, 9, 9, 9], loop=False, note='看见滑子掉头：愣一下，葱叶竖起来'),
         'let_go': dict(frames=[11, 12, 13, 13, 14, 15, 16, 16, 16, 16, 17, 17, 18, 18, 18, 19, 19, 19, 20, 21, 21, 22, 23, 24, 23, 24, 22, 25, 26, 27, 27, 28, 28, 28], loop=False, note='松手、坐倒、抬头看桥卡住、站起来拍土、坐回小凳'),
         'refuse': dict(frames=[32, 33, 34, 33, 34, 35, 36, 37, 37, 38, 37, 38, 37, 37, 39, 32, 0], loop=False, note='不肯放：一只手死攥着绳，脸左右甩，反手往身后的对岸指两下，再抓回去'), 'peek': dict(frames=[40, 41, 41, 41, 42, 41, 41, 41, 43, 43, 40, 0], loop=False, note='探头往身后看绳上的结：直起来，伸长了瞅，眨眼，点头'),
         'stool': dict(frames=[28]*10+[29]+[28]*6+[30]*6+[31, 31]+[30]*5+[29]+[30]*4+[31]*2+[28]*3, loop=True, note='桥放下以后，坐在小凳上看一眼桥，低头歇着')}
ROPE_AT = {**{k: '平时1' for k in (0, 1, 7, *range(32, 44))}, 2: '平时2', 3: '平时2', 4: '平时3', 5: '平时3', 6: '平时4', 8: '看见灯掉头', 9: '看见灯掉头', 10: '看见灯掉头', 11: '1_手一松', 12: '2_绳往上抽', 13: '2_绳往上抽', 14: '3_疙瘩卡住', 15: '3_疙瘩卡住', 16: '3_疙瘩卡住', 17: '4_绳一抖', 18: '4_绳一抖'}      # 哪一格配哪一拍的绳；没写的都是 5_留下的
DST3 = OUT+'/正式/三处偷'; PAT = HERE+'/../../../cloud_steam/art/patrol/'
NAME = {'cong': ('sand_cong', '葱爷：一颗老葱头，拽着老吊桥的绳子。脚底对镇坐标 (7861, -2429)，每一格都一样，走动画在格子里头了', CONGA), 'shen': ('sand_roper', '绳姨：井口放绳子的，一只獾，斜挎一盘绳。不抓人', {
    'walk': dict(frames=list(range(16, 26)), loop=True, note='每帧往前 1.6 像素'), 'shake': dict(frames=[26, 26, 27, 28, 29, 28, 29, 30, 30, 26, 26], loop=False, note='走几步停下来，扯出一截绳子抖两下'),
    'run': dict(frames=list(range(31, 37)), loop=True, note='底下拽绳，跑回井口。每帧往前 4.6 像素'), 'turn': dict(frames=[37, 37, 38, 39], loop=False, note='先低头再转身。最后一帧已经朝左：放完再翻面'),
    'sit_bag': dict(frames=[55, 55, 55, 56, 57, 57, 58, 59, 58, 59, 56, 60, 60, 60, 55, 56], loop=True, note='晌午坐在泥袋上吃饭：和 sit 一样，屁股底下垫着那盘绳。格号 = sit 的格号 + 45'),
    'pat': dict(frames=[40, 41, 40, 41, 41, 42, 43, 43, 44, 45, 45, 44, 43, 43, 42, 46, 46, 46], loop=False, note='坐着：拍两下屁股底下的袋子，头往两边摇，正脸看你一眼。前后都接 sit_bag'),
    'rise': dict(frames=[47, 47, 47, 48, 48, 49, 49, 50, 50, 51, 51, 52, 53, 53, 54, 54], loop=False, note='坐着起身：回手摸到屁股底下那盘绳，拎起来，套过头，落到肩上，拽正。前三格还坐着，第四格起脚站直。后面接站着的动作')}),
 'daz': ('sand_sentry', '大个：粮水铺看缸的，一头老犀牛，拄着量水的木杆。眼神不好，缸得凑近了用手摸着数', {
    'turn': dict(frames=[2], loop=True, note='站岗掉头：只转头，身子不翻，接着放 idle_back 或 idle'),
    'scratch': dict(frames=[49, 50, 51, 50, 51, 50, 52, 52, 52, 50, 51, 50, 49, 0], loop=False, note='少了一包：低头瞅着，抓耳朵后头，停下来想想，又抓。1.4 秒'),
    'about': dict(frames=[2, 3, 3, 44, 45], loop=False, note='整个人转过去：头先转到背后，身子再跟过去。最后一帧已经朝左，放完再翻面。站岗用不着，留给以后来回走'),
    'count': dict(frames=[38, 38, 38, 39, 39, 39, 38, 38, 38, 40, 40, 40, 40, 40, 41, 41, 40, 40, 41, 41, 39, 39, 39, 42, 42, 43, 43, 42, 42, 43, 43, 42, 46, 47, 46, 48, 48], loop=False, note='摸缸：慢慢摸上去，摸到浅的那口停住、皱眉、再摸一遍，再捏着腰上的绳结记数。摸和数的时候看不见人；耳朵一动（46 47），下一格直起腰，又看得见了。手在脚底往前 21 格，缸对准它')}),
 'chi': ('sand_clothseller', '尺叔：卖布的，一条尺蠖，量布靠自己的身子。一边叠布一边说话，不抓人', {
    'raise': dict(frames=[11, 12, 12, 13, 13, 14, 14, 15, 15, 15, 14, 14, 16, 16, 14, 14], loop=True, note='把布举在脸前头：往上一提，布角晚到，甩一下，停在风里轻轻鼓。1.6 秒，从头放又是一抖'),
    'peek': dict(frames=[17, 18, 18, 22, 19, 19, 19, 20, 19, 19, 21, 21, 21, 21, 19, 19], loop=True, note='同一块布，脑袋弯到布底下，露着两只眼睛：看她，眨一下，往两边瞟'),
    'cower': dict(frames=[23, 23, 24, 25], loop=False, note='飞碟来了：尺蠖装树枝，一下子蹿直，闭着眼，把布搂在胸口。缩好了接 cower_hold'), 'cower_hold': dict(frames=[25]*17+[28]*2+[25]*3+[28]*2+[25]*21, loop=True, note='缩着：一动不动，触角偶尔一颤，布搂紧一点。4.5 秒一圈，一直放到灯过去'), 'uncower': dict(frames=[26, 26, 26, 25, 26, 26, 27, 27], loop=False, note='灯走了：先睁一条缝，再闭一下，再软下来')}),
 'han': ('sand_potseller', '鼾叔：卖罐子的，一只陆龟，坐着就睡着。线拴在近处那只手的手指上，每一格都在 (49, 46)。不抓人', {
    'cower': dict(frames=[13, 13, 14, 15, 16], loop=False, note='飞碟来了：头缩进壳里，头上的罐盖正好堵住壳口。拴线的手不动。缩好了接 cower_hold'), 'cower_hold': dict(frames=[16]*14+[19]*7+[16]*11+[19]*8, loop=True, note='缩着：壳里喘气，罐盖慢慢一顶一落。4 秒一圈，一直放到灯过去'), 'uncower': dict(frames=[17, 17, 17, 17, 18, 18], loop=False, note='灯走了：盖子底下先露一只眼，头再出来，接着睡')}),
 'tao': ('sand_dredger', '淘叔：淘渠的，一只土豚，两只长耳朵都塞着布。不抓人', {
    'idle': dict(frames=[0, 0, 0, 2, 0, 0, 1, 1, 1, 3, 1, 1, 0, 0, 2, 0, 1, 1, 21, 21, 21, 22, 22, 22, 22, 22, 23, 23, 0, 0, 24, 24, 24, 25, 24, 24, 24, 0], loop=True, note='拄着长把勺喘气；停下来掏一边耳朵听听，赶紧塞回去；抬头看一眼上头'),
    'listen': dict(frames=[21, 21, 21, 22, 22, 22, 22, 22, 23, 23, 23], loop=False, note='停下来，掏出一边的布听一听，又塞回去'),
    'look': dict(frames=[24, 24, 24, 25, 24, 24, 24, 24], loop=False, note='抬头看一眼')}),
 'sao': ('sand_caisao', '菜嫂：脆哥的姐姐，在凉沟种菜。也是蛤蟆，趴得更矮更宽，头上倒扣一只菜筐，眼睛半睁。不抓人', {}),
 'piao': ('sand_piaojie', '漂姐：漂布的，一只长脖子水鸟，用嘴叼着绳子吊水。不抓人', {
    'idle': dict(frames=[0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 10, 10, 10, 11, 10, 10, 10, 0], loop=True, note='叼着绳子歇口气；一脚踩住，扭头往身后底下看一眼'),
    'haul': dict(frames=[2, 3, 4, 5, 6, 7, 8, 9], loop=True, note='招牌动作：叼住往下拽，脚踩住，再伸上去叼。放整遍接得上')}),
 'dian': ('sand_diansao', '店嫂：车马店的，一只沙地仓鼠，腮帮子里存着粮。叉腰看着，抓草喂牛。不抓人', {}),
 'bian': ('sand_bianshu', '鞭叔：赶车的，一只老犰狳，背上一圈一圈的宽甲。鞭子就是他的尾巴，尖上接一截皮绳。掉头先缩成一团。不抓人', {}),
 'tang': ('sand_candy', '糖嫂：卖糖的，一只壁虎，嗓门最大。尾巴卷着糖把子，两只手拉糖。不抓人', {
    'idle': dict(frames=[0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 0, 2, 2, 2, 2, 0, 0, 8, 9, 9, 8, 0], loop=True, note='两手一合一拉扯着糖；扭头看看另一头；舔一下眼睛'),
    'look': dict(frames=[26, 10, 11, 12, 27], loop=False, note='头从右转到左，五个方向，看哪边脖子往哪边探，正对着缩回来。candy_cap.gd 按帽子在哪挑一格'), 'look_back': dict(frames=[26, 13, 14, 15, 16], loop=False, note='头没动，眼珠子先瞟到右边，瞪大一圈'),
    'bar': dict(frames=[17, 18, 19, 20, 20, 20], loop=False, note='护着糖缸：尾巴一甩，两手接住横过来，嘴张着。杆子不在图里，另画（糖把子_横.png）'), 'count': dict(frames=[21, 24, 22, 22, 24, 23, 23, 24, 22, 23, 25, 25, 25, 25], loop=False, note='探头看缸，一颗一颗点，点完愣住'),
    'sway': dict(frames=[28, 29, 30], loop=False, note='眯着眼跟着音乐盒晃头：右、正中、左。candy_cap.gd 按小调走到哪挑一格'),
    'bow': dict(frames=[31, 31, 32, 33], hold=[17, 18, 19, 20], loop=False, note='飞碟来了：嗓门最大的那个，两手捂住自己的嘴，眼睛往上翻。最后一格停住'), 'unbow': dict(frames=[34, 34, 34, 35, 35], loop=False, note='灯走了：眼睛先下来，手再松开，糖粘在嘴上扯出丝')}),
 'cui': ('sand_greens', '脆哥：卖菜的，一只土黄带红斑的树蛙，腮帮子一鼓就往菜上喷水。菜嫂的弟弟。不抓人', {'turn': dict(frames=[12, 13], loop=False, note='坐着把头转过来，最后一格已经朝着那边'),
    'bow': dict(frames=[14, 14, 15, 16, 17, 17, 17, 17, 17, 18], loop=False, note='飞碟来了：剩下的叶子塞进嘴，拽着叶帽两边往下一拉，蹲成一棵菜；半秒后前沿掀起一条缝，一只眼盯着自己的菜，停在这一格。灯照不到他，所以他不算没看见'), 'unbow': dict(frames=[18, 18, 19, 19], loop=False, note='灯走了：把帽子推上去')}),
 'ding': ('sand_crowd_08', '顶姐：顶罐子的，一截晒白的浮木，走路从来不用手扶。不挡路，不抓人', {
    'put': dict(frames=[19, 20, 21, 22, 23, 24, 25, 25, 25, 26, 26, 27, 27, 28, 28, 28, 30], loop=False, note='放下罐子，1.7 秒。端下来，蹲，0.6 秒着地；从这一刻起地上那只归代码画，图里没有'),
    'pick': dict(frames=[30, 27, 26, 25, 25, 25, 29, 29, 25, 29, 29, 24, 23, 22, 21, 20, 19], loop=False, note='顶起罐子，1.7 秒。抱住，挣两下，1.1 秒离地'),
    'idle_bare': dict(frames=[30, 30, 31, 31, 42, 42, 43, 43, 43, 43, 42, 33, 33, 33, 33, 31], loop=True, note='空着头站着：眼皮耷下来，身子塌一截，歇过来抹一把汗'),
    'walk_bare': dict(frames=list(range(34, 42)), loop=True, note='空着头走，一格 1.6 像素'),
    'bow': dict(frames=[44, 44, 45, 46], hold=list(range(19, 30)), bare=list(range(30, 44)), loop=False, note='飞碟来了：低不了头，一只手托着罐底，一只手够上去扶住罐口，膝盖弯下去半截，闭眼。最后一格停住'), 'unbow': dict(frames=[47, 47, 47, 48, 48], loop=False, note='灯走了：眼睛先往上瞧一眼罐子，再直起来'),
    'bow_bare': dict(frames=[49, 49, 50], loop=False, note='空着头：抱着自己蹲下去，头顶两片芽合上'), 'unbow_bare': dict(frames=[51, 51, 51, 52, 52], loop=False, note='空着头：睁眼，芽张开，直起来')})}
ONLY = set()                                            # 这几位的动作整套换掉，旧的一段不留
def out(n):
    import json
    who, note, more = NAME[n]; assert not check(n); C = cells(n); d = f'{DST3}/{who}'; os.makedirs(d, exist_ok=True)
    new = n not in ('sao', 'cong') and not os.path.exists(f'{PAT}{who}/{who}.json'); J = dict(_comment='tools/beings/tou.py 画的', frame=[80, 68], sheet=f'{who}.png', count=0, cols=8, anchor=[36, 63], faces='right', ms=100, note='', anims={}) if new else json.load(open(f'{PAT}{who}/{who}.json')) if n not in ('sao', 'cong') else dict(_comment='tools/beings/tou.py 画的', frame=[80, 68], sheet=f'{who}.png', count=0, cols=8, anchor=[36, 63], faces='right', ms=100, note='', anims={}) if n == 'cong' else dict(_comment='tools/beings/tou.py 画的，脆哥那套的写法', frame=[80, 68], sheet='sand_caisao.png', count=0, cols=5, anchor=[36, 63], faces='right', ms=100, note='', anims={
        'idle': dict(frames=[0, 0, 0, 1, 1, 1, 0, 0, 2, 0, 1, 1, 3, 3, 3, 3, 0, 0, 1, 1, 4, 4, 5, 5], loop=True, note='蹲着喘气，慢吞吞眨眼，往边上瞟一眼，把筐往上推一推'), 'walk': dict(frames=list(range(6, 14)), loop=True, note='一摇一摆，一格 1.6 像素')}); c = J['cols']; old = J['count']
    if n in ONLY: J['anims'] = {}; J['cols'] = c = 8
    for k, suf in ((1, ''), (0, '_素')):
        w = Image.new('RGBA', (c*80, -(-len(C)//c)*68)); [w.paste(Image.fromarray(q[k]), (i % c*80, i//c*68)) for i, q in enumerate(C)]; w.save(f'{d}/{who}{suf}.png')
    J.pop('tops', None); J.update(_comment=J['_comment'].replace(J['_comment'].split(' ')[0], 'tools/beings/tou.py'), frame=[80, 68], anchor=[36, 63], count=len(C), note=note, eyes=[None]*len(C), look=[0]*len(C)); J['anims'].update(more)
    if who == 'sand_cong': J['rope'] = [ROPE_AT.get(i, '5_留下的') for i in range(len(C))]                    # 每一格配 9_老吊桥/件.json 里哪一拍的绳
    if who == 'sand_junkman': J['pluck'] = J['anims']['grab']['frames'].index(19)                          # 从第几格起铃由图里画
    if who == 'sand_roper': J.update(walk=16, run=46)
    if who == 'sand_sentry':
        J['anims']['stunned'] = dict(frames=list(range(30, 36)), loop=True)                                  # 弹开、爬起来由 pack_sheets.py 接上，这里别接，不然接两遍
        EYE.clear(); [daz(p) for p in DAZ]; J['eyes'] = list(EYE); J['look'] = [180 if p.get('back') or p.get('flip') else 0 for p in DAZ]
        for k in (38, 39, 40, 41, 42, 43, 46, 47): J['eyes'][k] = None
    assert all(max(a['frames']) < len(C) for a in J['anims'].values()); json.dump(J, open(f'{d}/{who}.json', 'w'), ensure_ascii=False, indent=1); print(who, old, '→', len(C), '格', {k: len(a['frames']) for k, a in J['anims'].items()}); return C, J
def pole():
    """糖嫂横过来的糖把子：三格 120×68，脚底 (36, 63)。斜着甩过来、横到位、往下弹一下。果子的个头颜色和竖着那根一样"""
    W = Image.new('RGBA', (360, 68)); B = ((-6.4, -4.6, 2.7, 0), (6, -6, 2.5, 1), (-7, 3, 2.4, 1), (6.8, 1.6, 2.9, 0), (-1.4, -9.6, 2.8, 0), (5.4, 8, 2.3, 1), (-5.4, 9, 2.6, 0), (1, 1.4, 2.4, 0))
    for k, (a, b, bow) in enumerate((((18, 38), (76, 16), 0), ((46, 32), (108, 31), 0), ((46, 32), (108, 34), -2))):
        s = S(120, 68); a, b = np.array(a, float), np.array(b, float); u = (b-a)/np.hypot(*(b-a)); n = np.array([u[1], -u[0]]); c = b-u*12; P = lambda t: a+(b-a)*t-n*bow*4*t*(1-t)
        for t in np.linspace(0, 1-20/np.hypot(*(b-a)), 160): x, y = P(t); s.px(int(round(x)), int(round(y)), 'a/b', {'a': WOOD[2 if t % .37 < .28 else 1], 'b': WOOD[1 if t % .5 < .4 else 0]})
        at = lambda x, y: c+n*x*.92-u*y; J_ = lambda q: ' '.join('%.2f,%.2f' % tuple(at(*map(float, z.split(',')))) for z in q.split())      # 竖着那根的坐标，转过来
        for x, y, r, i in B[:7]: p0, p1 = at(x*.3, y*.5), at(x, y); lm(s, f'{p0[0]},{p0[1]},.8 {p1[0]},{p1[1]},.8', WOOD[:3], 1)
        v(s, J_('-3.4,-7 0,-8 3.4,-7 4,-1 3.2,4 4,10.4 0,11.6 -4,10.4 -3.2,4 -4,-1'), WICK, 4, light=(.42, -.72)); s.line(s.a, J_('-3.4,4 0,4.8 3.4,4'), WICK[0]); s.line(s.a, J_('-1,-6 -1.4,2'), WICK[1]); s.line(s.a, J_('1.6,6 1.8,10'), WICK[1])
        for x, y, r, i in B: x, y = at(x, y); v(s, f'{x-r},{y} {x-r*.6},{y-r*.8} {x+r*.3},{y-r} {x+r},{y-r*.2} {x+r*.6},{y+r*.8} {x-r*.4},{y+r}', FRUIT[i], 2, light=(.42, -.8)); s.px(int(x+r*.1), int(y-r*.6), 'w', {'w': '#fff0c8'})
        q = arr(s.tidy()); q = lit(q, 1, q[..., 3] > 0); W.paste(Image.fromarray(q), (k*120, 0))
    return W
def table():
    """菜摊矮桌：满的、少一把、空的，大小和落脚的位置照现在那张（44×20）。一块旧厚板，四条腿外撇，两把扎好的菜，一只装水的碗"""
    WD = ramp(30, .046, [.30, .38, .46, .55, .64], 22); GR = ramp(114, .066, [.36, .45, .54, .63, .71], -20); ST = ramp(98, .040, [.62, .72, .81]); O = 20; out_ = []
    def bunch(s, x, w, k):                                                                              # 一把菜：叶子在左边散开、边上打卷，菜梗在右边齐头，中间一圈草绳
        y = O+5; m = v(s, f'{x+w*.62},{y-3.6} {x+w-1},{y-3.4} {x+w},{y-1.6} {x+w-.6},{y+.6} {x+w*.6},{y+.8}', ST, 2); s.line(m, f'{x+w*.66},{y-1.6} {x+w-.4},{y-1.4}', ST[0])
        for q, c in ((f'{x+w*.7},{y-3} {x+w*.4},{y-5.6-k*.6} {x+1.4},{y-5} {x-.6},{y-2.6} {x+1.6},{y-1.4} {x+w*.4},{y-.6}', GR[:4]), (f'{x+w*.7},{y+.4} {x+w*.36},{y-2.8} {x+.6+k},{y-3} {x-1.2+k},{y-.4} {x+1+k},{y+1} {x+w*.4},{y+1}', GR)): m = v(s, q, c, 3)
        s.line(m, f'{x+w*.66},{y-1} {x+w*.3},{y-1.2} {x+1+k},{y-.8}', GR[4]); s.line(m, f'{x+w*.36},{y-1.4} {x+w*.24},{y-2.4}', GR[1]); s.line(s.a, f'{x+w*.62},{y-3.4} {x+w*.6},{y+.6}', STRAW[3]); s.line(s.a, f'{x+w*.62+1},{y-3.4} {x+w*.6+1},{y+.6}', STRAW[1])
    for left in (2, 1, 0):
        s = S(80, 68)
        for x, e in ((O+4.4, -1), (O+39.4, 1)): v(s, f'{x-1.6},{O+8} {x+1.8},{O+8} {x+1.4+e},{O+19.5}! {x-1.4+e},{O+19.5}!', WD[:4], 2)
        v(s, f'{O+5},{O+14} {O+22},{O+13.4} {O+40},{O+14} {O+40},{O+15.4} {O+22},{O+15} {O+5},{O+15.6}', WD[:3], 1)      # 底下一根横撑
        m = v(s, f'{O+.4},{O+6} {O+1.4},{O+5.2} {O+16},{O+5.4} {O+30},{O+5} {O+43},{O+5.4} {O+43.6},{O+7} {O+42.8},{O+8.8} {O+28},{O+9.2} {O+12},{O+8.8} {O+1},{O+9}', WD, 2, light=(.3, -.9)); s.line(m, f'{O+3},{O+7.6} {O+12},{O+7.2} {O+21},{O+7.8}', WD[1]); s.line(m, f'{O+27},{O+7.4} {O+35},{O+7.8} {O+42},{O+7.2}', WD[1])
        u = m & ~np.roll(m, 1, 0); xs = np.mgrid[0:68, 0:80][1]; s.rgb[u] = hexc(WD[3]); s.rgb[u & (xs > O+22)] = hexc(WD[4])
        for i, x in ((1, O+15), (0, O+1.6)):
            if left > i: bunch(s, x, 13 if i else 14, i)
            else: s.line(m, f'{x+2},{O+5.4} {x+9},{O+5.4}', WD[1]); s.line(m, f'{x+3.4},{O+6.4} {x+7},{O+6.4}', WD[1]); v(s, f'{x+2.6},{O+5.8}! {x+3.4},{O+4.2} {x+6.4},{O+3.8} {x+5.6},{O+5.8}!', GR[1:], 1); v(s, f'{x+8},{O+5.8}! {x+8.4},{O+4.6} {x+10.4},{O+4.4} {x+10},{O+5.8}!', GR, 1)      # 菜拿走了：一摊水印，几片掉下来的碎叶
        b = v(s, f'{O+31.4},{O+.6}! {O+41},{O+.6}! {O+40},{O+3.4} {O+38},{O+5.6}! {O+34},{O+5.6}! {O+32.2},{O+3.4}', BOWL, 3); s.line(b, f'{O+32.6},{O+1.4} {O+40},{O+1.4}', '#e9cfa4'); s.line(b, f'{O+33},{O+3.4} {O+39},{O+3.4}', BOWL[0])
        a = arr(s.tidy()); out_.append(a[O:O+20, O:O+44])
    return out_
