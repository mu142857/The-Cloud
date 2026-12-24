"""碎瓦坡标杆：能动的小件，一件一张横排的图，另写 件.json。x、y = 图左上角（本地坐标）；转轴 = 图里的像素。"""
from 标杆坡 import *
OUTP = BG / '件'; LIST = []
def rend(S, gain=.9, amb=0, T=8): S.light(gain=gain, amb=amb, T=T); return S.paint(None)
def emit(name, frames, x, y, piv, kind, layer, ms=0, still=0, **kw):
    a = np.stack(frames); al = a[..., 3].any(0); ys, xs = np.nonzero(al); q = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); fr = [f[q] for f in frames]; h, w = fr[0].shape[:2]; Image.fromarray(np.concatenate(fr, 1)).save(OUTP / f'{name}.png'); ox, oy = int(q[1].start), int(q[0].start)
    LIST.append(dict(名=name, 种类=kind, 层=layer, x=x + ox, y=y + oy, 世界=[x + ox + OX, y + oy + OY], 宽=w, 高=h, 格=len(fr), 静止格=still, 毫秒=ms, 格0=[still * w, 0, (still + 1) * w, h], 转轴=[round(piv[0] - ox, 1), round(piv[1] - oy, 1)], **kw))
def tuft(name, x, h, n, M, layer, seed, dy=0, y=None):       # 草：5 格，根不动，只有上半截倒
    gy_ = (sf(x) if y is None else y) + 1; x0, y0 = int(x) - 26, int(gy_) - 30; fr = []
    for lean in (-1.5, -.7, 0, .7, 1.5):
        S = Relief(x0, y0, 52, 34, base=400); r = np.random.default_rng(seed)
        for i in range(n):
            hh = h * r.uniform(.45, 1); a = r.uniform(-.75, .75); xx = x + r.uniform(-1, 1) * n * .38; g = (sf(xx) if y is None else y) + 1; k = a + lean * r.uniform(.8, 1.1); sh = hh * (1 - .13 * abs(lean)); t = np.clip((g - S.Y) / sh, 0, 9); m = (S.Y <= g) & (t < 1) & (np.abs(S.X - xx - k * hh * .55 * t ** 1.7) < 1.05 - .45 * t); S.put(1 + .4 * i / n + 0 * S.X, m, M, .7 - 1.5 * (a > .25) - .9 * (t < .25) + r.uniform(-.5, .5))
        fr.append(rend(S, 1, 0, 3))
    for f in fr: g = (sf(x) if y is None else y) + 1; row = int(round(g - y0)) - 2; f[row:] = fr[2][row:]
    emit(name, fr, x0, y0, (x - x0, gy_ - y0), '草', layer, 0, 2)
def loose(name, x, w, th, M, layer, seed, off=0):            # 松动的瓦：0 躺着，1、2 翘起来；压在右下那一头转
    g = sf(x); x0, y0 = int(x) - 24, int(g) - 24; fr = []; d0 = ang(x); hx, hy = x + w * .42 * math.cos(math.radians(d0)), g + off + w * .42 * math.sin(math.radians(d0))
    for up in (0, 9, 19): S = Relief(x0, y0, 48, 40, base=400); a = math.radians(d0 + up); flat(S, hx - w * .42 * math.cos(a), hy - w * .42 * math.sin(a), w, th, d0 + up, M, 4, .2, seed); fr.append(rend(S, 1, 0, 4))
    emit(name, fr, x0, y0, (hx - x0, hy - y0), '松瓦', layer)
def swing(name, x, y, w, h, draw, kind, layer, amp=2.2, ms=150, n=6): # 挂着的：n 格循环，越往下摆得越多
    x0, y0 = int(x) - w // 2 - 8, int(y) - 2; fr = []
    for i in range(n): S = Relief(x0, y0, w + 16, h + 8, base=400); draw(S, 6.283 * i / n, amp); fr.append(rend(S, .9, 0, 6))
    emit(name, fr, x0, y0, (x - x0, y - y0), kind, layer, ms)
def cloth(x, y, w, h, M, M2, seed):                          # 布：顶边搭在绳上，底边毛的，有两三道竖褶
    def f(S, p, amp): d = np.clip((S.Y - y) / h, 0, 1.2); sx = amp * d ** 1.4 * np.sin(p - d * 1.7); q = S.X - x - sx; hem = h + 1.4 * wave(q, 5, seed) + 1.2 * d * np.sin(p + q * .35); m = (np.abs(q) < w / 2 - .5 * wave(S.Y, 7, seed + 1) * d) & (S.Y > y - .5) & (S.Y - y < hem); S.put(3 + 1.3 * np.sin(q * .8 + d * 1.2 * np.sin(p) + seed), m, M, 0, over=True); S.stain(m & (np.abs(S.Y - y - h * .74) < 1.3), M2, 0); S.stain(m & (S.Y - y < 1.6), None, .7)
    return f
def strung(x, y, items, seed):                               # 一根绳串着几样
    def f(S, p, amp):
        L = max(v[0] for v in items); X_ = lambda d: x + amp * (d / L) ** 1.3 * math.sin(p - d / L * 1.2); P = [(X_(d), y + d) for d in range(0, int(L) + 1, 3)]; S.rope(P, 0, 1.3, HEMP, 2); [g(S, X_(d), y + d, p) for d, g in items]
    return f
def ring(R, M): return lambda S, x, y, p: S.put(5 + .6 * wave(S.X, 4, 3), (np.hypot(S.X - x, S.Y - y) < R) & (np.hypot(S.X - x, S.Y - y) > R - 1.9), M, 0, over=True)
def bit(w, h, M, sd): return lambda S, x, y, p: S.poly([(x - w, y), (x + w * .8, y - 1), (x + w, y + h * .7), (x + w * .1, y + h), (x - w * .8, y + h * .8)], 5 + sd % 2, M, 0, over=True)
if __name__ == '__main__':
    [f.unlink() for f in OUTP.glob('*.png')]
    G1, G2, G3 = GR, DRYG, Mat(.655, .060, 94, 0)
    for i, (x, h, n, M, l) in enumerate(((2508, 9, 7, G2, '前'), (2561, 12, 8, G1, '后'), (2568, 7, 6, G3, '前'), (2633, 8, 6, G2, '前'), (2680, 14, 9, G2, '后'), (2747, 7, 6, G3, '前'), (2754, 11, 8, G1, '后'), (2791, 8, 7, G1, '前'), (2843, 13, 9, G2, '后'), (2849, 8, 6, G2, '前'), (2890, 7, 6, G1, '前'), (2935, 13, 9, G3, '后'), (2944, 8, 7, G2, '前'), (3004, 9, 7, G1, '后'), (3022, 8, 7, G3, '前'), (3060, 15, 10, G2, '后'), (3067, 9, 7, G2, '前'), (3096, 12, 8, G1, '后'))): tuft(f'草{i + 1:02d}', x, h, n, M, l, 700 + i)
    for i, (x, w, th, M, l, o) in enumerate(((2621, 15, 3.2, yr(0, np.random.default_rng(1)), '后', -1), (2672, 13, 3, yr(2, np.random.default_rng(2)), '前', 0), (2708, 17, 3.6, yr(4, np.random.default_rng(3)), '后', -2), (2762, 9, 2.6, yr(6, np.random.default_rng(4)), '前', 0), (2834, 14, 3.2, yr(2, np.random.default_rng(5)), '后', -1), (2872, 11, 3, yr(0, np.random.default_rng(6)), '前', 0), (2922, 8, 2.6, yr(7, np.random.default_rng(7)), '前', 0), (2968, 18, 3.8, yr(4, np.random.default_rng(8)), '后', -2), (3016, 13, 3.2, yr(2, np.random.default_rng(9)), '前', 0), (3047, 16, 3.4, yr(0, np.random.default_rng(10)), '后', -1))): loose(f'松瓦{i + 1:02d}', x, w, th, M, l, 720 + i, o)
    # 碎片：8 种，踢起来、滚下去用
    fr = []; r = np.random.default_rng(5)
    for i in range(8): S = Relief(0, 0, 9, 9, base=400); flat(S, 4.5, 4.5, (3, 4, 5, 6, 7, 4, 5, 7)[i], (2, 2.4, 2.6, 2.4, 3, 3.4, 4, 4.2)[i], (0, 30, -20, 12, -35, 60, 20, -10)[i], yr(i, r), 3, .2, i); fr.append(rend(S, 1, 0, 2))
    Image.fromarray(np.concatenate(fr, 1)).save(OUTP / '碎片.png')
    # 晾绳和三块布
    ax, ay, bx, by = 2944, sf(2941) - 46, 2993, sf(2997) - 43; ry = lambda x: ay + (by - ay) * (x - ax) / (bx - ax) + 5 * 4 * ((x - ax) / (bx - ax)) * (1 - (x - ax) / (bx - ax)); S = Relief(2936, int(min(ay, by)) - 4, 66, 50, base=400); S.rope([(x, ry(x)) for x in np.linspace(ax, bx, 9)], 0, 1.3, HEMP, 3); emit('晾绳', [rend(S)], 2936, int(min(ay, by)) - 4, (ax - 2936, ay - int(min(ay, by)) + 4), '绳', '后')
    for nm, x, w, h, M, M2, sd in (('布一', 2954, 11, 19, Mat(.735, .030, 76, .4, (5, 7)), Mat(.62, .070, 34, 0), 1), ('布二', 2968, 12, 25, Mat(.60, .040, 118, .4, (5, 7)), Mat(.70, .040, 90, 0), 2), ('布三', 2982, 9, 15, Mat(.655, .062, 52, .4, (5, 7)), Mat(.56, .060, 34, 0), 3)): swing(nm, x, ry(x), w, h, cloth(x, ry(x), w, h, M, M2, sd), '布', '后')
    rg = [Mat(.61, .075, 38, 0), Mat(.68, .060, 60, 0), Mat(.52, .050, 30, 0), Mat(.60, .045, 110, 0)]; swing('试火的陶圈', 2595, 105, 12, 34, strung(2595, 105, [(8, ring(3.4, rg[0])), (15, ring(3.8, rg[1])), (22, ring(3.2, rg[3])), (29, ring(4, rg[2]))], 1), '串', '后', 1.6)
    swing('碎瓦风铃', 2999, by + 6, 14, 24, lambda S, p, a: [strung(2996 + 3.4 * j, by + 6, [(9 + 4 * (j % 2) + 2 * j, bit(1.8, 5, yr(j * 3, np.random.default_rng(j)), j))], j)(S, p + j * 1.3, a) for j in range(3)], '串', '后', 1.4)
    def bask(S, p, a): q = 1.1 * a; bx_ = 3152 + q * math.sin(p); S.rope([(3152, 315), (bx_, 342)], 0, 1.6, air(HEMP, .12), 3); S.rope([(bx_, 342), (bx_ - 8, 353)], 0, 1.2, air(HEMP, .12), 3); S.rope([(bx_, 342), (bx_ + 8, 353)], 0, 1.2, air(HEMP, .12), 3); w = np.interp(S.Y, [351, 354, 366], [10, 10, 7.4]); S.put(4 + .5 * np.sqrt(np.clip(w * w - (S.X - bx_) ** 2, 0, None)), (np.abs(S.X - bx_) < w) & (S.Y > 351) & (S.Y < 366), air(HEMP.new(L=.57), .12), .5 * np.sign(np.sin(S.Y * 1.5 + 2 * np.sign(np.sin((S.X - bx_) * .9)))), over=True); S.dome(bx_, 352, 8.5, 4.6, 3, air(Mat(.53, .085, 36, .4, (5, 3)), .12), z=2, seed=4, rough=.2)
    swing('吊着的泥筐', 3152, 314, 26, 56, bask, '吊筐', '后一', 1.9, 170)
    # 枯枝：3 格
    for nm, x, sd, dg, ln, l in (('枯枝一', 2778, 21, 112, 10, '后'), ('枯枝二', 3084, 34, 66, 11, '后')):
        fr = []
        for bend in (0, 3, -4):
            S = Relief(int(x) - 40, int(sf(x)) - 50, 80, 60, base=400)
            def tw(x, y, ln, dg, w, seed, dep=0):
                q = np.random.default_rng(seed)
                for i in range(4):
                    a = math.radians(dg + bend * (i + dep)); x2, y2 = x + math.cos(a) * ln, y - math.sin(a) * ln; S.rod(x, y, x2, y2, w, Mat(.50, .034, 44, .4, (5, 5)), z=5, w1=w * .74, grain=False)
                    if dep < 2 and i > 0: tw(x2, y2, ln * .6, dg + q.choice([-1, 1]) * q.uniform(28, 52), w * .62, seed * 3 + i, dep + 1)
                    x, y = x2, y2; w *= .76; dg += q.uniform(-22, 22); ln *= .86
                    if w < .8: break
            tw(x, sf(x) + 3, ln, dg, 3.2, sd); fr.append(rend(S))
        emit(nm, fr, int(x) - 40, int(sf(x)) - 50, (40, 50), '枯枝', l)
    # 罐子和瓜苗、小孩搭的房子
    def one(nm, x, y, w, h, fn, kind, l='后', piv=None): S = Relief(int(x) - w, int(y) - h, 2 * w, h + 6, base=400); fn(S); emit(nm, [rend(S)], int(x) - w, int(y) - h, piv or (w, h), kind, l)
    pt = lambda R, H, nk: [(0, nk), (2, nk), (3.6, nk * .84), (H * .42, R), (H * .7, R * .94), (H, R * .6)]
    one('会晃的罐', 2650, sf(2650), 14, 24, lambda S: jar(S, 2650, sf(2650) - 16, pt(8.5, 18, 5), Mat(.60, .078, 36, .5, (5, 4)), 6, 4, None, None, 1, .5, 2), '罐'); one('矮罐', 2913, sf(2913), 14, 22, lambda S: jar(S, 2913, sf(2913) - 11, pt(7.5, 13, 5.4), Mat(.55, .042, 104, .5, (5, 4)), 0, 4, None, None, 2, .5, 2), '罐')
    one('浇水的小碗', 2836, sf(2836), 12, 14, lambda S: jar(S, 2836, sf(2836) - 5, [(0, 6.4), (1.6, 6.4), (4, 5), (7, 2.8)], Mat(.70, .050, 64, .3, (4, 3)), 0, 4, None, None, 3, .4, 1.6), '罐', '前'); one('口朝下的罐', 3074, sf(3074), 14, 20, lambda S: jar(S, 3074, sf(3074) + 1, pt(8, 14, 6), Mat(.665, .058, 58, .5, (5, 4)), 180, 4, None, None, 4, .5, 2), '罐'); one('坡顶的小罐', 2524, sf(2524), 12, 18, lambda S: jar(S, 2524, sf(2524) - 13, pt(5.6, 14, 3.4), Mat(.58, .070, 34, .5, (5, 4)), 0, 4, None, None, 5, .5, 1.8), '罐')
    def house(S):                                         # 碎瓦搭的墙、三片瓦的屋顶、一截陶管当烟囱、破布门帘、门口铺了三颗石子、旁边插着一根草当树
        g = round(sf(3090)); wl = Mat(.60, .062, 40, .3, (4, 3)); [S.slab(3081 + 4.4 * i + (j % 2) * 1.8, g - 3.4 * j - 3, 3081 + 4.4 * i + (j % 2) * 1.8 + 4, g - 3.4 * j, 2, wl.new(L=.58 + .035 * ((i * 3 + j) % 3), h=36 + 9 * ((i + j) % 3)), z=3, seed=i + 5 * j, rough=.3) for j in range(3) for i in range(4 if j % 2 == 0 else 4)]
        S.put(0, (np.abs(S.X - 3092) < 2.6) & (S.Y > g - 7.4) & (S.Y < g + .5), Mat(.28, .035, 24, 0), -.4, over=True); S.put(5, (S.X > 3089.4) & (S.X < 3092.2 - .16 * (S.Y - g + 7)) & (S.Y > g - 7.4) & (S.Y < g - 1.4), Mat(.62, .085, 28), .2, over=True); S.put(6, (np.abs(S.X - 3092) < 4) & (np.abs(S.Y - g + 8) < 1), LOG, .6, over=True)
        flat(S, 3084.6, g - 14.4, 14, 3, -33, Mat(.66, .066, 46), 8, .5, 5); flat(S, 3096.4, g - 14.4, 14, 3, 33, Mat(.56, .066, 34), 7.5, 0, 6); arch(S, 3090.4, g - 16.4, 4, 2, 0, Mat(.70, .050, 70), 10, .3, 7); S.rod(3096.5, g - 21, 3096.5, g - 14, 2.8, Mat(.60, .072, 38), z=6, grain=False); S.rod(3094.6, g - 21, 3098.6, g - 21, 1.6, Mat(.66, .066, 42), z=8, grain=False)
        [S.dome(x, g - .4, 1.7, 1.3, 1.2, Mat(L, .02, 60), z=6) for x, L in ((3096, .74), (3099.4, .66), (3102.6, .72))]; S.rod(3078, g + 1, 3077.4, g - 9, 1.1, Mat(.50, .05, 90), z=4, grain=False); S.dome(3077.2, g - 11, 3, 3.6, 2, Mat(.60, .066, 112), z=5, rough=.25)
    one('小孩搭的房子', 3090, sf(3090), 17, 26, house, '小摆设')
    fr = []
    for b in (-1.2, 0, 1.2):                                  # 瓜苗：两片大叶、一根爬出罐沿的藤
        S = Relief(2790, 200, 60, 70, base=400); px, py = 2820, sf(2816) - 4; L_ = Mat(.61, .088, 122, .5, (3, 3)); S.rope([(px, py), (px + b * .4, py - 7), (px + 2 + b, py - 13)], 0, 1.5, Mat(.56, .070, 118, 0), 3); S.rope([(px + 1, py - 4), (px + 8, py - 5 + b * .3), (px + 14, py + 1), (px + 16 + b * .5, py + 9)], 0, 1.3, Mat(.56, .070, 118, 0), 4)
        for dx, dy, rx, ry_ in ((-4, -13, 5, 3.4), (6, -16, 5.4, 3.6), (10, -6, 3.6, 2.6), (16, 5, 3, 2.4)): S.dome(px + dx + b * (-dy / 14 if dy < 0 else .3), py + dy, rx, ry_, 2.4, L_, z=5, seed=int(dx + 9), rough=.22)
        S.dome(px + 16 + b * .5, py + 12, 2.8, 2.8, 2.6, Mat(.74, .105, 94, 0), z=6); S.stain(np.hypot(S.X - px - 16 - b * .5, S.Y - py - 12) < .8, Mat(.60, .10, 80), 0); S.rod(px + 5, py + 2, px + 7, py - 21, 1.3, LOG, z=2, k=.3, grain=False); S.rod(px + 5, py - 12, px + 8, py - 12.6, 1.2, HEMP, z=7, grain=False); S.dome(px + 2 + b, py - 19, 2, 1.8, 1.6, Mat(.82, .125, 92, 0), z=7); fr.append(rend(S, 1.1))
    emit('瓜苗', fr, 2790, 200, (30, sf(2816) - 204), '草', '后', 0, 1)
    f = dict(说明='x、y 是图左上角（本地坐标，世界坐标 = 加 1960、460，已写在「世界」里）；转轴是图里的像素；格 = 横排几格；毫秒 = 0 的不自己动，被碰到才换格。层：后 = 章鱼后面，前 = 章鱼前面，后一 = 挂在坡后一那层上、跟它一起慢 0.82', 视差=dict(镜头基准x=CAM0 + OX, 速度=SPEED), 件=LIST); (BG / '件.json').write_text(json.dumps(f, ensure_ascii=False, indent=1)); print(len(LIST), '件')
