"""暗渠的定调图。暗渠.py 井 | 缸。坐标 = docs/砂岩星球/暗渠.json 那一套（左上角 0,0，4800×1120）。
地底下的暗处另有一套上色：档越低越往深褐绿走（不发蓝、不发紫），光只从井口来，按离光束多远一档一档暗下去。"""
import 浮雕 as FU; from 浮雕 import *; from 看 import put
import 拼 as PI
AQ = json.loads((CLOUD / 'docs' / '砂岩星球' / '暗渠.json').read_text()); AN = AQ['nodes']; AT = CLOUD / 'art' / 'sand_town' / '暗渠'; AP = AT / '_preview'; AP.mkdir(parents=True, exist_ok=True)
def apath(*k): return [tuple(q) for a, b in zip(k, k[1:]) for q in next(p['points'] for p in AQ['paths'] if p['a'] == a and p['b'] == b)]
LOW = sorted({(AN[n][0], AN[n][1]) for n in ('下西口', '渠尾', '短井脚', '旧渠坡脚', '窖水路坡顶', '淘家门口', '深井脚', '水坎西', '水坎东', '歇脚井脚', '岔渠', '水塘西', '水塘东', '塌井坡脚', '渠头', '下东口')})
WATER = AQ['water']['main']
# ---------------------------------------------------------------- 暗处的颜色
DK = {}; DAY = FU.color
def cdark(m, k, w):
    q = (m.L, m.C, m.h, int(k))
    if q not in DK:
        pol = lambda C, h: np.array([C * math.cos(math.radians(h)), C * math.sin(math.radians(h))]); L = m.L + k * (.026 if k < 0 else .031 - .0006 * k); p = pol(m.C, m.h); p = p * (1 - min(.6, -k * .12)) + pol(.020, 105) * min(.6, -k * .12) if k < 0 else p * (1 - min(.62, k * .050)) + pol(.058, 98) * min(.62, k * .050)
        DK[q] = from_lch(min(.95, max(.135, L)), math.hypot(*p), math.degrees(math.atan2(p[1], p[0])) % 360)[:3]
    return DK[q]
D_ = lambda L, C, h, amp=.5, cell=(17, 9), **k: Mat(L, C, h, amp, cell, **{'lo': -5, 'hi': 19, 'hue': 0, **k})
CUT = [D_(.232, .023, 62), D_(.212, .022, 58), D_(.250, .022, 72, .5, (29, 5)), D_(.196, .018, 54)]      # 剖面：最暗，深褐
BACK = D_(.292, .022, 98, .5, (19, 13)); BACK2 = D_(.268, .024, 82, .5, (15, 17)); DAMP = D_(.262, .030, 135, .5, (11, 9)); LIME = D_(.372, .018, 100, .4, (23, 4))      # 后壁：凉的褐绿
STONE = D_(.330, .018, 96, .4, (9, 7)); CURB = D_(.430, .020, 98, .4, (13, 4)); LADD = D_(.470, .040, 74, .4, (6, 9)); RING = D_(.350, .052, 46, .4, (13, 5)); FERN = D_(.360, .055, 128, 0); ROOT = D_(.335, .028, 62, .3)
WAT = D_(.250, .032, 150, .3, (31, 4)); BED = D_(.225, .022, 100, .4, (9, 5)); HEMPD = D_(.480, .034, 80, 0); TWIGD = D_(.395, .040, 72, .4, (5, 4)); MUDD = D_(.330, .026, 120, .4, (6, 5)); SOOT = D_(.185, .010, 60, .3)
def beam(x, y, bx, y0, y1, w0, w1):                     # 离光束边多远：负的在里面
    t = np.clip((y - y0) / (y1 - y0), -1, 1.4); return np.abs(x - bx) - (w0 + (w1 - w0) * np.clip(t, 0, 1.4)) / 2
def glow(S, field, sx, relief=2.6, ao_k=2.):            # 打光：field = 这一点有几档光；sx = 光在左边(-1)还是右边(+1)
    full = S.I >= 0; f = np.where(full, S.Z, S.Z[full].min()); p = np.pad(f, 1, 'edge'); gx = np.clip((p[1:-1, 2:] - p[1:-1, :-2]) / 2, -2, 2); gy = np.clip((p[2:, 1:-1] - p[:-2, 1:-1]) / 2, -2, 2); n = np.sqrt(1 + gx * gx + gy * gy)
    nl = (-gx * sx * .62 + gy * .55) / n; ao = sum(np.clip((blur(f, r) - f - .5) / (r * 1.1), 0, 1) for r in (3, 8)) / 2; S.k = field + relief * nl * (.55 + .12 * np.clip(field, 0, 9)) - ao_k * ao + S.lift; return S.k
def well():
    x0, y0, bx = 690, 640, 900; pad = 20; S = Relief(x0 - pad, y0 - pad, 480 + 2 * pad, 270 + 2 * pad); X, Y = S.X, S.Y; F = np.round(line_at(LOW, X)); W = np.round(line_at(WATER, X)); BD = W + 33 + 2.5 * wave(X, 37, 501) + wave(X, 11, 502)
    R = F - 96 + 5 * wave(X, 71, 503) + 2.6 * wave(X, 23, 504) + 1.3 * wave(X, 9, 505) + .7 * wave(X, 4, 506); a = X - bx; half = 15 + 9 * sm(700, 742, Y) + 1.4 * wave(Y, 9, 507) * sm(690, 712, Y); R = np.where(np.abs(a) < 34, np.minimum(R, R - 6 * (1 - np.abs(a) / 34)), R)
    shaft = (np.abs(a) < half) & (Y < R + 4); tun = (Y > R) & (Y < F + 1); hole = shaft | tun
    # ---- 后壁
    z = 2.6 * fnoise(X, Y, 53, 37, 511) + 1.1 * fnoise(X, Y, 21, 15, 512) + .3 * fnoise(X, Y, 8, 6, 513); S.put(z, tun | shaft, BACK, over=True); S.stain(tun & (bnoise(X, Y, 61, 33, 514) + .2 * bnoise(X, Y, 15, 9, 515) > .15), BACK2, 0)
    r = np.random.default_rng(3)
    for cx, cy, n in ((716, 762, 7), (838, 758, 6), (846, 786, 5), (958, 764, 8), (988, 792, 6), (1132, 770, 6), (742, 800, 4)):      # 镐印：一片一片，都朝一个方向
        for i in range(n): x, y, l = cx + r.normal() * 11, cy + r.normal() * 7, r.uniform(5, 9); S.view(x - 8, y - 9, x + 8, y + 9).dig(np.abs((S.view(x - 8, y - 9, x + 8, y + 9).X - x) * .86 + (S.view(x - 8, y - 9, x + 8, y + 9).Y - y) * .5) < .8, 0) if 0 else S.rod(x - l * .28, y + l * .5, x + l * .28, y - l * .5, 1.5, BACK2, z=S.under(x, y) + .2, k=-1.1, grain=False)
    # 塌过的旧井：上面填的是碎石，洞里这一段拿石头重砌过
    q0, q1 = 1030, 1112; mas = tun & (X > q0 + 3 * wave(Y, 11, 516)) & (X < q1 + 3 * wave(Y, 13, 517)); S.put(z - 1, mas, BACK2, -1.4, over=True)
    y = 833.
    while y > 734:
        h = r.uniform(7, 11); x = q0 - r.uniform(0, 9)
        while x < q1 + 4: w = r.uniform(9, 19); S.slab(x, y - h + .8, x + w - .9, y, 3, STONE.new(L=.318 + .016 * r.normal(), h=r.choice([92, 104, 80])), z=1, k=r.uniform(-.7, .5), seed=int(x + y), rough=1., bev=2.2) if x + w < q1 + 9 else None; x += w
        y -= h
    S.stain(mas & (bnoise(X, Y, 25, 17, 518) + .3 * bnoise(X, Y, 8, 6, 519) > .34), BACK2, .2); S.lift += .5 * (mas & (bnoise(X, Y, 25, 17, 518) + .3 * bnoise(X, Y, 8, 6, 519) > .34))
    # 老水位：洞壁上几道水碱，一年比一年低
    for yy, th, s, xa, xb in ((781, 2.4, 1, 690, 822), (793, 1.8, 2, 700, 1026), (808, 3.2, 3, 660, 1200)): c = yy + 1.6 * wave(X, 57, 520 + s) + .6 * wave(X, 9, 523 + s); m = tun & (Y > c) & (Y < c + th * (.4 + .6 * wave(X, 31, 526 + s))) & (X > xa) & (X < xb); S.stain(m, LIME, 0)
    S.stain(tun & (Y > 811 + 1.6 * wave(X, 57, 523)) & ~mas, DAMP, 0); S.stain(mas & (Y > 814 + 2 * wave(X, 19, 531)), None, -.9)
    # 三个放灯的小龛，早先的人留下的，上头熏黑了
    for cx, cy, w, h, soot in ((768, 788, 6, 10, 24), (1006, 786, 5.4, 9, 15)):
        up = np.clip((cy - h * .5 - Y) / soot, 0, 1.2); wd = w * (.75 + .5 * up) + 1.6 * bnoise(X, Y, 7, 6, 541); sm_ = tun & (np.abs(X - cx - 5 * up ** 1.5 - 1.5 * wave(Y, 11, 543)) < wd) & (Y < cy - h * .5); S.stain(sm_ & (up < .55 + .35 * bnoise(X, Y, 8, 6, 542)), SOOT, .6); S.stain(sm_ & (up >= .55 + .35 * bnoise(X, Y, 8, 6, 542)) & (up < .95 + .4 * bnoise(X, Y, 6, 5, 544)), SOOT, 1.9)
        q = (np.abs(X - cx) < w) & (Y < cy) & (Y > cy - h + (w - np.sqrt(np.clip(w * w - (X - cx) ** 2, 0, None))) * .8); S.dig(q, 6, SOOT, -1); S.slab(cx - w - 2, cy - .5, cx + w + 2.5, cy + 2, 3, STONE.new(L=.36), z=S.under(cx, cy + 4) + 1, seed=int(cx), rough=.6)
    S.poly([(764, 788), (765, 785.6), (771, 785.6), (773, 788)], 6, RING.new(L=.42), 0)
    # 洞口往下淌的水印、只长在光够得着的地方的铁线蕨
    for x, w, L_ in ((872, 3, 44), (881, 2, 26), (925, 3.6, 58), (934, 2, 30), (720, 4, 24), (727, 2, 15)): yt = float(np.interp(x, X[0], R[0])); t = np.clip((Y - yt) / L_, 0, 1); S.stain(tun & (np.abs(X - x - 1.3 * wave(Y, 13, 550 + int(x))) < w * (1 - .6 * t)) & (Y < yt + L_), DAMP, -.3)
    # ---- 井壁：陶瓦镇烧的陶圈一只摞一只，坏了的一段换成石头
    y = 612.; i = 0
    while y < 716:
        h = (17, 16, 18, 15, 17, 16, 14)[i % 7]; m = shaft & (Y >= y) & (Y < y + h)
        if i == 3: S.put(2.5 * np.sqrt(np.clip(1 - (a / 19) ** 2, 0, 1)), m, STONE, 0, over=True); S.dig(m & ((np.mod(Y - y, 7.5) < 1) | (np.mod(X + (np.floor((Y - y) / 7.5) % 2) * 5, 11) < 1)), 1.4)
        else: S.put(-3 * np.sqrt(np.clip(1 - (a / 19) ** 2, 0, 1)) + 1.2 * (Y > y + h - 3.4), m, RING.new(L=.345 + .012 * (i % 3 - 1)), -.4 * (i % 2), over=True); S.dig(m & (Y >= y + h - 1), 1.6, None, -.9)
        y += h; i += 1
    S.stain(shaft & (np.abs(a + 7 - wave(Y, 21, 560)) < 1.4) & (Y > 652) & (Y < 712), DAMP, 0)
    # ---- 剖面的土
    solid = (~hole & (Y < F)) | (Y > BD); zf = 9 + 2.2 * wn(X, Y, 41, 23, 561) + 1.1 * wn(X, Y, 15, 11, 562); S.put(zf, solid, CUT[1], over=True); d = Y - 7 * wave(X, 190, 563) - 2 * wave(X, 47, 564) - .8 * wave(X, 9, 565)
    S.stain(solid & (d < 668), CUT[0], 0); S.stain(solid & (d > 690) & (d < 690 + 7 * np.clip(.4 + wave(X, 130, 566), 0, 1)), CUT[2], 0); S.stain(solid & (Y > BD + 15 + 2 * wave(X, 40, 567)), CUT[3], 0); S.stain(solid & (bnoise(X, Y * 1.7, 37, 13, 568) > .42), None, .8)
    for i, (x, y, w) in enumerate(((712, 712, 7), (726, 717, 4), (796, 676, 5), (838, 722, 6), (985, 668, 6), (996, 673, 3.6), (1138, 700, 8), (1152, 694, 4), (760, 899, 5), (1010, 902, 6))): S.dome(x, y, w, w * .66, 3, STONE.new(L=.262, C=.014), k=-.2, seed=i, rough=.4)
    fill = solid & (Y < R + 2) & (np.abs(X - 1070 - 5 * wave(Y, 47, 571)) < 14 + 2 * wave(Y, 9, 572)); S.put(8, fill, CUT[3], -.6, over=True)      # 填死的旧井
    for i in range(46): x, y, w = 1070 + r.uniform(-12, 12), r.uniform(622, 736), r.uniform(2.6, 6); x += 5 * float(wave(np.array(y), 47, 571)); S.dome(x, y, w, w * r.uniform(.6, .85), 3, STONE.new(L=.262 + .018 * r.normal(), C=.018, h=r.choice([90, 60, 46])), z=8, k=r.uniform(-.4, .4), seed=i, rough=.45)
    for x, y, L_, s in ((818, 640, 62, 1), (806, 690, 40, 2)):
        px, py, an = x, y, 1.45
        for i in range(6): an += (-.3, .25, .2, -.28, .15, -.1)[(i + s) % 6]; qx, qy = px + L_ / 6 * math.cos(an), py + L_ / 6 * math.sin(an); S.rod(px, py, qx, qy, 3 - i * .35, ROOT.new(L=.27), z=11, w1=2.7 - i * .35, grain=False); px, py = qx, qy
    e = np.where(np.abs(a) < half + 4, 99, np.abs(Y - R)); S.Z[solid & (e < 3)] -= 2.5 * (1 - e[solid & (e < 3)] / 3)
    for s in (-1, 1):                                   # 陶圈的切口
        y = 612.
        for h in (17, 16, 18, 15, 17, 16): S.slab(bx + s * 17 - 2.6, y + .3, bx + s * 17 + 2.6, y + h - .5, 3, RING.new(L=.36), z=10, seed=int(y) + s, rough=.4, k=-.3); y += h
    for x, h, n, s in ((868, 7, 5, 2), (874, 12, 5, 3), (880, 17, 5, 4), (885, 9, 4, 5), (917, 8, 4, 9), (922, 15, 5, 6), (928, 10, 5, 7), (936, 6, 4, 8)): yt = float(np.interp(x, X[0], R[0])); S.hang(x, yt - 3, h, n, FERN, s, z=13)
    # ---- 水、水底、石头砌的水边
    w_ = (Y >= F + 3) & (Y <= BD); S.put(0, w_, WAT, 0, over=True); x = 660.; j = 0
    while x < 1200:                                     # 能走的那条沿：一块块长石条，浸在水里的那半截只剩影子
        w = r.uniform(13, 31); f = float(np.interp(x + w / 2, X[0], F[0])); q = (X >= x) & (X < x + w - .8) & (Y >= F) & (Y < F + 6 + (j * 5 % 3) - .8 * (np.abs(X - x - w / 2) > w * .45)); S.put(12 - 1.6 * (Y > F + 4.4), q, CURB, r.uniform(-.6, .5), over=True); S.put(8, (X >= x) & (X < x + w) & (Y >= F) & (Y < W + 1) & ~q, STONE.new(L=.27), -.8, over=True); x += w; j += 1
    S.stain((Y >= F) & (Y < F + 1), None, 1.1)
    for j, yy in enumerate((9, 18, 27)): S.stain(w_ & (Y > W) & (np.abs(Y - W - yy - 1.2 * wave(X, 17, 581 + j)) < .55) & (bnoise(X, Y, 23, 9, 584) > -.1), None, -.8)
    for i in range(60): x = r.uniform(680, 1185); w = r.uniform(2.4, 6.5); y = float(np.interp(x, X[0], BD[0])); S.dome(x, y + 1, w, w * .62, 3, BED.new(L=.232 + .014 * r.normal(), h=r.choice([90, 120, 70])), z=6, seed=i, rough=.3) if (i * 7 % 5 < 3 or 860 < x < 950) else None
    S.wat = w_ & (Y >= W)
    # ---- 梯子、绳子
    for s in (-1, 1): S.rod(bx + s * 6, 610, bx + s * 6.4, 835, 2.2, LADD, z=15, seed=s + 2)
    for i, y in enumerate(np.arange(616, 832, 7.)): S.rod(bx - 8, y + (i % 3 - 1) * .4, bx + 8, y + ((i * 5) % 3 - 1) * .5, 1.9, LADD, z=16.5, k=(0, -.5, .4)[i % 3], grain=False)
    S.rope([(911, 612), (912, 826)], w=1.5, mat=HEMPD, z=14); S.rope([(912, 826), (916, 831), (924, 832.6), (938, 832), (946, 826), (950, 817)], w=1.5, mat=HEMPD, z=17)
    cx, ft, bw, bh = 960, float(np.interp(960, X[0], F[0])), 24, 24; t = np.clip((ft - Y) / 17, 0, 1); q = (np.abs(X - cx) < (bw / 2) * (.70 + .27 * t ** .7) + .4 * wave(Y, 4, 586)) & (Y < ft) & (Y > ft - 17); S.put(16 + .5 * np.sqrt(np.clip(144 - (X - cx) ** 2, 0, None)), q, TWIGD, 0, over=True); S.dig(q & (np.mod(ft - Y + .8 * np.sin((X - cx) * .55), 3.4) < 1), 1.2, None, -1.2); S.stain(q & (np.mod(X - cx + 1, 6) < 1.1), None, .5)
    q = (np.abs(X - cx) < bw / 2) & (Y > ft - 18.6) & (Y < ft - 16); S.put(22, q, TWIGD, .6, over=True); hp = 7 * np.sqrt(np.clip(1 - ((X - cx + 1) / 10.5) ** 2, 0, 1)) + .8 * wave(X, 5, 587); S.put(18, (Y < ft - 18) & (Y > ft - 17.5 - hp), MUDD, 0, over=True)
    S.rope([(950, ft - 16), (953, ft - 23), (961, ft - 25)], w=1.5, mat=HEMPD, z=26)
    # ---- 光
    B = beam(X, Y, bx, 700, 834, 34, 74); inb = B < 0; dist = np.hypot(np.maximum(B, 0) * 1., np.maximum(0, 800 - Y) * .30); near = 3.6 * np.exp(-dist / 34) + 1.5 * np.exp(-dist / 95); B2 = beam(X, Y, 1190, 700, 831, 34, 74); near2 = 2.4 * np.exp(-np.maximum(B2, 0) / 26) * sm(690, 830, Y)
    core = 12.2 + 2.6 * sm(752, 826, Y) - 1.4 * sm(-5, 0, B) - 1.7 * sm(760, 700, Y) * (Y > 700) - .7 * sm(700, 660, Y); field = np.where(inb & hole, core, (near + near2) * np.where(hole, 1, .55)); field = np.where((B2 < 0) & hole, 10, field); field = np.where((B >= 0) & (B < 2.4) & hole & (Y > 736), 5.6, field)
    field = np.where(shaft & (Y < 716), 8.8 - 1.6 * np.abs(a) / 15 - .8 * sm(650, 716, Y), field); far = sm(40, 190, np.minimum(np.maximum(B, 0), np.maximum(B2, 0) + 26)); field = field - 1.5 * far * hole
    # 水把光晃到洞壁和洞顶上
    cau = np.sin((X + 9 * wave(Y, 23, 591)) / 6.5) * np.sin((Y + 5 * wave(X, 21, 592)) / 3.4 + X / 19); lim = .52 + np.maximum(B, 0) / 90 + np.maximum(0, F - 14 - Y) / 210; field = field + 1.5 * (tun & ~inb & (B < 58) & (cau > lim)); field = field + .9 * (tun & ~inb & (B < 40) & (cau > lim + .2)); field = field + .75 * bnoise(X, Y, 27, 15, 596) * (hole & ~inb & ~shaft)
    wet = S.wat; dep = Y - W; wb = beam(X + 2.4 * wave(Y, 6, 594), Y, bx, 700, 834, 34, 74); inw = wet & (wb < 0); field = np.where(wet, .2 + 1.6 * np.exp(-np.maximum(wb, 0) / 30) + 1.6 * np.exp(-np.maximum(beam(X, Y, 1190, 700, 831, 34, 74), 0) / 16) - .035 * dep, field); field = np.where(inw, 7.4 - .15 * dep + 1.1 * (np.sin((X - bx) / 4.6 + wave(Y, 40, 595)) > .45) * (dep > 4), field)
    top = (Y >= F) & (Y < W); field = np.where(top, np.where(inb, 11.5, np.maximum(field, .6) + .5), field); ed = solid & (Y < F) & (Y > R - 4) & (np.abs(a) > half); field = field + 1.6 * np.exp(-np.maximum(B, 0) / 40) * ed
    field = np.where(Y > BD, -.2 + .8 * np.exp(-np.maximum(wb, 0) / 12) * (Y < BD + 5), field)
    onl = (np.abs(X - bx) < 9) & (S.Z > 14.2) & (Y < F) & hole; field = np.where(onl, -.6 - .8 * (Y <= 716), field)      # 梯子背着光，在亮处是一道深的
    glow(S, field, np.sign(bx - X)); FU.color = cdark; img = S.paint(None, clean_=.05)
    # 水面：一条线，光底下碎成几截亮的，暗处只剩几丝
    def dash(x, y, w, c):
        j, i0 = int(y - S.y0), int(x - S.x0); img[j, max(0, i0):i0 + int(w)] = (*c, 255)
    hi = [from_lch(.93, .040, 98)[:3], from_lch(.80, .050, 104)[:3], from_lch(.46, .030, 140)[:3], from_lch(.36, .030, 145)[:3]]
    for x in range(int(S.x0), int(S.x0 + S.w)): j = int(np.interp(x + .5, X[0], W[0]) - S.y0); q = abs(x + .5 - bx) - 37; img[j, x - S.x0] = (*(hi[0] if q < 0 else hi[2] if q < 22 or x > 1150 else hi[3]), 255)
    for x, dy, w, c in ((868, 2, 11, 1), (884, 3, 17, 0), (908, 2, 14, 1), (925, 3, 8, 0), (876, 5, 9, 1), (895, 6, 15, 0), (916, 6, 7, 1), (890, 9, 8, 1), (904, 10, 9, 1), (850, 2, 7, 2), (838, 4, 9, 3), (941, 3, 10, 2), (956, 5, 7, 3), (806, 3, 12, 3), (742, 4, 15, 3), (1004, 3, 9, 3), (1086, 4, 14, 3), (1140, 2, 16, 2), (1052, 3, 8, 2), (1066, 3, 5, 2), (1061, 1, 4, 2)): dash(x, np.interp(x, X[0], W[0]) + dy, w, hi[c])
    for x, y in ((889, 752), (909, 744), (918, 771), (879, 789), (893, 803), (922, 806), (906, 781), (884, 770), (913, 818), (872, 812)): dash(x, y, 1, hi[0])
    im = Image.fromarray(img).crop((pad, pad, pad + 480, pad + 270)); return im, (x0, y0), dict(X=X, Y=Y, B=B)
# ---------------------------------------------------------------- 大缸
TOP_ = sorted({tuple(q) for p in AQ['paths'] if p['kind'] == 'walk' and max(k[1] for k in p['points']) < 460 for q in p['points'] if 900 <= q[0] <= 2300})
JX, JY0, JY1 = 1450, 128, 424
BUFF = Mat(.660, .056, 54, .5, (23, 11)); FLASH = Mat(.635, .068, 46, .5, (19, 13)); GREY = Mat(.612, .036, 56, .5, (17, 11)); GLZ = Mat(.445, .040, 74, .35, (21, 9)); GLZ2 = Mat(.500, .048, 80, .3, (15, 7)); GLZ3 = Mat(.400, .034, 62, .3, (13, 11)); CORE = Mat(.520, .012, 60, .4, (7, 4)); RUST = Mat(.560, .070, 46, .3); LIMEP = Mat(.785, .022, 82, .3, (6, 5)); STAP = IRON.new(L=.44, C=.014, h=60)
def jw(y):                                              # 缸的半宽：口小、肩圆、肚子最鼓在 262，往下收一点就进了土
    return np.interp(y, [128, 140, 146, 154, 166, 182, 204, 232, 262, 296, 332, 372, 424, 460], [96, 96, 88, 89, 103, 121, 138, 148, 150, 148, 143, 135, 124, 116])
def smooth(y): return (jw(y - 7) + jw(y) * 2 + jw(y + 7)) / 4
def staple(S, x, y, w, tilt=0.): S.rod(x - w / 2, y - tilt, x + w / 2, y + tilt, 2.2, STAP, z=S.under(x, y, 3) + 1.6, grain=False); [S.dome(x + s * w / 2, y + s * tilt, 1.7, 1.7, 1.5, STAP.new(L=.40), z=S.under(x, y, 3) + 1.4) for s in (-1, 1)]
CRK = [(1523, 140), (1520, 156), (1529, 174), (1524, 192), (1534, 212), (1530, 236), (1541, 254), (1536, 280), (1546, 300), (1543, 322)]
GAP = [(1396, 426), (1393, 402), (1388, 388), (1391, 372), (1386, 360), (1394, 350), (1402, 347), (1409, 338), (1424, 335), (1433, 339), (1446, 333), (1459, 337), (1466, 345), (1477, 349), (1481, 361), (1478, 374), (1484, 389), (1482, 404), (1486, 426)]
def inpoly(P, X, Y):
    c = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        if y0 != y1: c ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
    return c
def segdist(P, X, Y):
    d = np.full(X.shape, 99.)
    for (x0, y0), (x1, y1) in zip(P, P[1:]): t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); d = np.minimum(d, np.hypot(X - x0 - t * (x1 - x0), Y - y0 - t * (y1 - y0)))
    return d
def inside():                                           # 豁口里头：缸肚子里是暗的，天光从缸口掉下来一片，灶上坐着壶
    S = Relief(1376, 320, 122, 110, base=424); X, Y = S.X, S.Y; W0_ = Mat(.400, .046, 42, .5, (15, 9), lo=-5); S.put(.5 * np.sqrt(np.clip(135 ** 2 - (X - JX) ** 2, 0, None)) * -1 + 1.4 * fnoise(X, Y, 23, 15, 701), Y < 425, W0_, over=True)
    for y in (352, 389): S.stain(np.abs(Y - y - wave(X, 23, 702)) < .8, None, -1)
    sh = Mat(.50, .040, 58, .3); S.slab(1404, 366, 1440, 368.6, 4, sh, z=3, seed=1); [S.rod(x, 368, x, 373, 1.8, sh.new(L=.44), z=3, grain=False) for x in (1408, 1436)]
    for i, (x, w, h, M) in enumerate(((1408, 3, 4, BUFF), (1415, 3, 4, BUFF.new(L=.60)), (1421.5, 2.6, 7, GLZ2), (1429, 3.4, 5, LIMEP.new(L=.72)), (1435.6, 2.4, 4, FLASH))): t = np.clip((366 - Y) / h, 0, 1); S.put(9, (Y < 366) & (Y > 366 - h) & (np.abs(X - x) < w * (.6 + .4 * t)), M, .2, over=True)
    S.slab(1400, 405, 1432, 408, 5, sh.new(L=.54), z=4, seed=3); [S.rod(x, 408, x, 425, 2.6, sh.new(L=.46), z=4, grain=False) for x in (1403, 1429)]; [S.put(12, (Y < 405) & (Y > 401) & (np.abs(X - x) < 2 + .3 * (405 - Y)), M, .3, over=True) for x, M in ((1409, BUFF.new(L=.70)), (1423, BUFF.new(L=.64)))]
    q = (np.abs(X - 1464) < 13 - .10 * (424 - Y)) & (Y > 402); S.put(8 + .5 * np.sqrt(np.clip(169 - (X - 1464) ** 2, 0, None)), q, Mat(.53, .050, 48, .5, (6, 5)), 0, over=True); mouth = (np.abs(X - 1463) < 5) & (Y > 411) & (Y < 420) & (np.hypot((X - 1463) / 5, (Y - 416) / 5) < 1.05)
    t = np.clip((402 - Y) / 14, 0, 1); kw = np.interp(t, [0, .25, .6, .85, 1], [7, 9, 8, 4, 2]); q = (Y < 403) & (Y > 388) & (np.abs(X - 1464) < kw); S.put(12 + .5 * np.sqrt(np.clip(kw ** 2 - (X - 1464) ** 2, 0, None)), q, IRON.new(L=.37, C=.012, h=60), 0, over=True); S.rod(1456, 396, 1450, 391, 2.2, IRON.new(L=.37, C=.012, h=60), z=13, grain=False)
    S.light(gain=.5, amb=-1.3, T=5); sky = np.clip(1 - np.abs(X - 1428 - .16 * (Y - 330)) / 26, 0, 1); S.k += 2.6 * (sky > .30 + .18 * bnoise(X, Y, 17, 23, 703)) * (Y < 424) + 1.2 * (sky > .62) - 1.5 * sm(350, 334, Y); fire = np.hypot((X - 1463) / 22, (Y - 414) / 16) < 1 + .15 * bnoise(X, Y, 7, 7, 704); S.k += 1.1 * fire
    a = S.paint(None); a[mouth] = (*from_lch(.42, .10, 40)[:3], 255); a[mouth & (Y > 414.5)] = (*from_lch(.70, .15, 55)[:3], 255); a[mouth & (Y > 417) & (np.abs(X - 1463) < 3)] = (*from_lch(.86, .13, 82)[:3], 255)
    for y in range(338, 388):                           # 壶上的热气：越高越散
        u = (388 - y) / 50; x = 1450 + 5 * math.sin(u * 5.6 + .4) * (.35 + .8 * u) - 5 * u; w = 2.2 + 2.6 * math.sin(math.pi * min(1, u * 1.1))
        for i in range(int(round(x - w / 2)), int(round(x + w / 2))):
            if 1376 <= i < 1498: j, k = y - 320, i - 1376; q = (.34, .26, .17, .10)[min(3, int(u * 4))]; a[j, k, :3] = (a[j, k, :3] * (1 - q) + np.array([222, 212, 190]) * q).astype(np.uint8)
    return a
def jarscene():
    x0, y0 = 1200, 84; S = Relief(x0, y0, 560, 400, base=424); X, Y = S.X, S.Y; G = np.round(line_at(TOP_, X)); r = np.random.default_rng(11); POST = LOG.new(L=.555); WD = OLDW.new(tex=None, C=.040)
    # ---- 当年围着它垒的窑墙，只剩两截
    HOT = Mat(.565, .092, 36, .5, (7, 5)); COOL = Mat(.600, .070, 42, .5, (7, 5))
    for xa, xb, hs, s in ((1262, 1338, (34, 9), 1), (1572, 1652, (25, 5), 2)):
        y = 425.; j = 0
        while y > 385:
            x = xa + r.uniform(-4, 4) - (j % 2) * 5
            while x < xb + 4:
                w = r.uniform(9.5, 13); u = np.clip((x + w / 2 - xa) / (xb - xa), 0, 1); u = 1 - u if s == 1 else u; lim = hs[1] + (hs[0] - hs[1]) * (1 - u) ** 1.2 + 3 * float(wave(np.array(x), 17, 710 + s))
                if 425 - y < lim: near = 1 - u; S.slab(x, y - 5.6, x + w - .6, y + .2, 4, (HOT if near > .55 else COOL).new(L=(.56 if near > .55 else .60) + .024 * r.normal()), z=2, k=r.uniform(-.6, .5), seed=int(x) + j, rough=.8, bev=1.6)
                x += w
            y -= 6.1; j += 1
    [S.dome(x, 424, w, w * .7, 3, COOL.new(L=.58), z=5, seed=i, rough=.4, k=-.2) for i, (x, w) in enumerate(((1254, 4), (1246, 2.6), (1660, 3.6), (1669, 2.4)))]
    # ---- 缸
    w = smooth(Y) + .8 * wave(Y, 31, 720); d = X - JX - 1.6 * wave(Y, 90, 721); q = np.abs(d) < w; body = q & (Y >= 128) & (Y < 430); gap = inpoly(GAP, X + 1.2 * wave(Y, 7, 722), Y + 1. * wave(X, 6, 723)); z = .62 * np.sqrt(np.clip(w * w - d * d, 0, None)) - .10 * np.abs(Y - 262) ** 1.12 + 26
    seams = (168, 210, 256, 308, 362); lump = 1.6 * bnoise(X, Y, 57, 25, 724) + .7 * bnoise(X, Y, 23, 13, 725)
    for i, y in enumerate(seams): c = y + 1.3 * wave(X, 61, 726 + i); lump = lump + 1.5 * np.exp(-((Y - c) / 5.) ** 2) - 1.5 * np.exp(-((Y - c - 6.5) / 1.7) ** 2) * (bnoise(X, Y * .1, 43, 9, 731 + i) > -.35)
    S.put(z + lump, body, BUFF, 0, over=True); S.stain(body & (bnoise(X, Y, 71, 43, 735) + .30 * bnoise(X, Y, 17, 13, 736) + .3 * bumpx(X, 1470, 1545, 25) - .5 * sm(350, 390, Y) > .30), FLASH, 0); S.stain(body & (bnoise(X, Y, 67, 51, 737) + .34 * bnoise(X, Y, 15, 11, 738) + .9 * sm(1520, 1600, X) - .35 * sm(230, 190, Y) > .74), GREY, 0)
    pd = body & (Y > 312) & (bnoise(X, Y, 47, 29, 739) > .12); S.dig(pd & (np.mod(X * .94 + Y * .34, 7) < 1.1) & (cellrand(np.floor((X * .94 + Y * .34) / 7), np.floor((Y - X * .3) / 13), 740) > .35), .7)      # 拍坯子留下的板印
    for y, s in ((210, 741), (308, 742)):               # 两道绳箍：晾的时候勒着绳子，印子烧进去了
        c = y + 1.3 * wave(X, 61, 726 + (1 if y == 210 else 3)); m = body & (np.abs(Y - c) < 3.6); S.Z[m] += 1.6 * np.sqrt(np.clip(1 - ((Y - c) / 3.7) ** 2, 0, 1))[m]; S.dig(m & (np.mod(X * (1 + .25 * np.abs(d) / 150) + (Y - c) * 1.1, 6.2) < 1.5) & (bnoise(X, Y, 37, 9, s) > -.5), 1.3)
    # 釉：从缸口拿桶浇下来的，浇到哪儿算哪儿，流得长短不齐，末了攒成一滴
    yl = lambda x: 196 + 17 * wave(x, 97, 745) + 26 * bumpx(x, 1478, 1566, 26) - 13 * bumpx(x, 1392, 1440, 18) + 5 * wave(x, 21, 746) + 1.6 * wave(x, 6, 744); lim = yl(X); drip = np.zeros(X.shape) - 99
    for i, (x, w_, L_) in enumerate(((1322, 4, 30), (1337, 9, 84), (1347, 5, 47), (1371, 3.4, 26), (1425, 4, 38), (1447, 10, 61), (1457, 6, 108), (1466, 4, 40), (1503, 6, 27), (1556, 11, 52), (1566, 6, 92), (1586, 4, 33))):
        cx = x + 2.2 * wave(Y, 43, 750 + i); y0_ = float(yl(np.array(float(x)))); yb = y0_ + L_; t = np.clip((Y - y0_) / L_, 0, 1); ww = w_ * (1.9 - 1.35 * np.minimum(t * 1.9, 1) ** .6 + .26 * np.exp(-((Y - yb + 4.5) / 4.) ** 2)) + .5 * wave(Y, 9, 758 + i); drip = np.maximum(drip, np.where((Y > y0_ - 8) & (Y < yb) & (np.abs(X - cx) < ww * np.sqrt(np.clip((yb - Y) / 4, 0, 1))), .7 + 1.5 * t * np.sqrt(np.clip(1 - ((X - cx) / (ww + .1)) ** 2, 0, 1)), -99))
    gl = body & (Y > 141) & ((Y < lim) | (drip > 0)); S.Z[gl] += np.maximum(1.4, np.where(Y < lim, 1.4, drip))[gl]; S.stain(gl, GLZ2, 0); S.stain(gl & (Y > lim - 26 + 7 * wave(X, 9, 743)), GLZ, 0); S.stain(gl & (wave(X + 2 * wave(Y, 40, 757), 5, 756) + .6 * wave(X, 17, 755) > .55) & (Y < lim + 14), None, .8); S.stain(gl & (bnoise(X, Y * .45, 21, 23, 749) > .5), GLZ3, 0)
    ash = body & (Y > 141) & (Y < 236) & (d < -20) & (bnoise(X, Y, 19, 11, 760) + .4 * bnoise(X, Y, 6, 5, 761) > .30 + .006 * (Y - 150) + .004 * (d + 90)); S.stain(ash, Mat(.640, .040, 86, .4, (7, 5)), 0)      # 朝火那面落的柴灰
    S.stain(gl & (np.abs(d + w * .47 - 3 * wave(Y, 27, 762)) < 2.6 + 1.6 * wave(Y, 13, 763)) & (Y > 170) & (Y < 262), None, 2.0)      # 釉上的一溜反光
    # 缸口：一圈厚唇
    rim = (np.abs(X - JX) < 97 + .7 * wave(Y, 5, 764)) & (Y >= 129) & (Y < 143 + .8 * wave(X, 37, 765)); S.put(z + 5 * np.sqrt(np.clip(1 - ((Y - 135.5) / 8.5) ** 2, 0, 1)) + 5, rim, GLZ.new(L=.50), 0, over=True); S.stain(rim & (bnoise(X, Y, 25, 9, 766) > .2), FLASH, .3)
    for i, (x, n) in enumerate(((1384, 3), (1476, 4), (1500, 2))):      # 缸口底下的燕子窝
        for k in range(n): S.dome(x + k * 7.2, 148 + (k % 2) * 2.4, 4.6, 4.2, 4, Mat(.56, .040, 56, .4), seed=i * 5 + k, rough=.2, z=S.under(x + k * 7.2, 149, 1)); S.stain((np.hypot((X - x - k * 7.2 - 1.6) / 1.7, (Y - 144.4) / 1.2) < 1) & (k % 2 == 0), Mat(.40, .03, 40, 0), -.6)
        S.stain(body & (np.abs(X - x - n * 3 - wave(Y, 7, 770 + i)) < 1.7) & (Y > 153) & (Y < 153 + 20 + 8 * i) & (bnoise(X, Y, 4, 9, 773) > -.2), LIMEP.new(L=.72), 0)
    # 雨水从缸口往下冲的道
    for i, (x, a_, b_) in enumerate(((1343, 240, 392), (1376, 262, 350), (1500, 236, 410), (1562, 250, 380), (1420, 270, 332))): t = np.clip((Y - a_) / (b_ - a_), 0, 1); S.stain(body & ~gl & (np.abs(X - x - 2.2 * wave(Y, 29, 775 + i)) < 2.6 * (1 - .7 * t)) & (Y > a_) & (Y < b_), None, -.75)
    # 裂缝：烧完凉得太快，从口上一直裂到肚子。锔上了，灌了灰，头上钻了个眼让它别再走
    ds = segdist(CRK, X + 1. * wave(Y, 6, 780), Y); cr = body & (ds < 1.25); S.dig(cr, 3.4, Mat(.40, .034, 40, .3), -.6); fil = body & (ds < 2.5 + .8 * wave(Y, 9, 781)) & (Y > 186) & (Y < 296) & (bnoise(X, Y, 7, 17, 782) > -.25); S.put(S.Z + 1.2, fil, LIMEP, 0, over=True); S.dig(fil & (ds < .7) & (bnoise(X, Y, 5, 13, 783) > .1), 1.5, None, -1.6)
    S.dig(body & (np.hypot(X - 1543, Y - 324) < 2.6), 5, Mat(.33, .03, 36, 0), -1.4)
    for y, w_, t in ((160, 15, .8), (178, 17, -.6), (199, 15, .9), (220, 18, .3), (264, 17, .7), (285, 15, -.4), (306, 14, .6)): staple(S, float(np.interp(y, [p[1] for p in CRK], [p[0] for p in CRK])), y, w_, t)
    for s in (1,): S.dig(body & (np.hypot(X - 1537 - s * 7.5, Y - 243) < 1.3), 2, Mat(.36, .04, 40, 0), -1); S.stain(body & (np.abs(X - 1537 - s * 7.5 - .6 * wave(Y, 7, 785)) < 1.2) & (Y > 244) & (Y < 271), RUST.new(L=.47), 0)      # 掉了一只的，剩下的眼往下淌锈
    # 掉下来又锔回去的一块
    PC = [(1345, 254), (1366, 248), (1391, 259), (1386, 274), (1394, 287), (1371, 302), (1360, 291), (1343, 288), (1350, 272)]; e = segdist(PC + PC[:1], X + 1.2 * wave(Y, 5, 786), Y + wave(X, 6, 787)); S.stain(body & inpoly(PC, X, Y) & ~gl, GREY.new(L=.640, C=.044), 0); S.dig(body & (e < .95), 1.8, Mat(.50, .046, 44, .3), -.5); S.stain(body & (e < 1.7) & (bnoise(X, Y, 9, 9, 788) > .05), LIMEP.new(L=.74), 0); [staple(S, x, y, 9, t) for x, y, t in ((1379, 253, 2.6), (1390, 280, -.8), (1383, 295, 2.4), (1346, 280, .6))]
    # 豁口：碎的时候往外崩，断口有一拃厚，外红里灰，下半截让人摸圆摸亮了
    gd_ = segdist(GAP, X + 1.2 * wave(Y, 7, 722), Y + 1. * wave(X, 6, 723)); lipm = body & ~gap & (gd_ < 8.5 + 1.8 * wave(X + Y, 11, 790)); S.dig(lipm, (1 - gd_ / 9.5).clip(0, 1) * 9, FLASH.new(L=.63), 0); S.stain(lipm & (gd_ < 5.8) & (gd_ > 1.8), CORE, 0); S.stain(lipm & (Y > 366) & (Y < 404), FLASH.new(L=.60), .5)
    for i, (x, y) in enumerate(((1498, 366), (1511, 367), (1500, 379))):      # 记茶钱：一个人五道
        for k in range((4, 5, 3)[i]): S.stain(body & (np.abs(X - x - k * 2.2) < .55) & (Y > y - (k % 2)) & (Y < y + 6 + (k * 3 % 2)), LIMEP, .5)
        if i == 1: S.stain(body & (np.abs((X - x - 4.4) * .55 + (Y - y - 3)) < .6) & (np.abs(X - x - 4.4) < 6.5), LIMEP, .5)
    S.stain(body & (Y > 416 + 3 * wave(X, 23, 791) + 1.5 * bnoise(X, Y, 7, 5, 792)), Mat(.590, .070, 40, .5, (9, 5)), 0)      # 雨点溅上来的红土
    S.I[gap & body] = -1; S.Z[gap & body] = EMPTY
    # ---- 架子：能走的板 300 和 128，两架梯子
    for x in (1604, 1696): S.rod(x, 303, x + (1, -1)[x > 1650], 426, 5, POST, z=92, seed=x, wob=.5)
    S.rod(1607, 372, 1693, 345, 3, POST.new(L=.52), z=90, seed=5); S.rod(1625, 130, 1626, 302, 4.4, POST, z=92, seed=9, wob=.5)
    for a, b, y in ((1600, 1700, 300), (1352, 1630, 128)):
        x = a
        while x < b: w_ = min(b - x, r.uniform(19, 41)); w_ = b - x if b - x - w_ < 10 else w_; S.slab(x, y, x + w_ - .6, y + 4.6 + r.integers(-1, 1) * .5, 5, WD.new(L=.655 + .02 * r.normal()), z=94, k=r.uniform(-.4, .4) + .2, seed=int(x), rough=.0, bev=1.); S.put(93, (X >= x) & (X < x + w_) & (Y >= y) & (Y < y + 3.6), WD.new(L=.55), -.3); x += w_
    for x, a, b in ((1660, 300, 425), (1614, 128, 300)):
        [S.rod(x + s * 6.4, a - 5, x + s * 6.8, b, 2.3, BAMB.new(L=.64), z=97, seed=x + s) for s in (-1, 1)]; [S.rod(x - 8, y, x + 8, y + (i % 3 - 1) * .5, 1.9, BAMB.new(L=.67), z=99, k=(0, .4, -.4)[i % 3], grain=False) for i, y in enumerate(np.arange(a + 5, b - 3, 7.))]
    for x, y in ((1626, 212), (1604, 303), (1696, 303)): S.slab(x - 3.6, y, x + 3.6, y + 4, 2, HEMP, z=96, seed=x, rough=.3)
    S.rope([(1580, 206), (1626, 214)], sag=2.5, w=1.6, mat=HEMP, z=96)
    # 茶幌子、门口的长凳
    S.rod(1372, 318, 1372, 425, 3, BAMB.new(L=.62), z=100, seed=3); S.rod(1366, 326, 1392, 324, 2, BAMB, z=101, grain=False); m = (X > 1375) & (X < 1389 + .8 * wave(Y, 9, 795)) & (Y > 326) & (Y < 361 + 2.4 * wave(X, 5, 796)); S.put(102 + 1.4 * wave(X + .15 * Y, 5, 797), m, Mat(.700, .082, 76, .4, (5, 9)), 0, over=True); S.stain(m & (Y > 353) & (Y < 355.4), Mat(.60, .07, 50, 0), 0)
    S.slab(1487, 408, 1533, 411.6, 5, WD.new(L=.67), z=100, seed=4, rough=.3); [S.rod(x, 411, x + s, 425, 3.2, POST.new(L=.50), z=98, grain=False) for x, s in ((1493, -1.5), (1527, 1.5))]
    # 水缸
    t = np.clip((424 - Y) / 38, 0, 1); w_ = np.interp(t, [0, .3, .62, .86, .9, 1], [8, 12.6, 14, 9.5, 10.5, 10.5]); m = (np.abs(X - 1712) < w_) & (Y < 424) & (Y > 387); S.put(90 + .6 * np.sqrt(np.clip(w_ ** 2 - (X - 1712) ** 2, 0, None)), m, GLZ2.new(L=.56), 0, over=True); S.stain(m & (Y > 408 + 2 * wave(X, 7, 798)), BUFF.new(L=.63), 0); S.slab(1701, 385, 1723, 388, 4, WD, z=100, seed=6)
    for x, h, n, s in ((1290, 8, 7, 1), (1304, 6, 6, 2), (1586, 8, 7, 3), (1640, 7, 6, 4), (1330, 5, 5, 5), (1228, 7, 6, 6)): S.grass(x, 424.5 if 1300 < x < 1700 else float(np.interp(x, X[0], G[0])) + .5, h, n, DRYG.new(L=.68, C=.05), s, z=101)
    S.light(gain=.92, amb=.05, T=26); u = d / w; bd_ = body & ~gap & (S.Z < 90 + 60) & (S.I >= 0); vol = 1.1 * np.exp(-((u + .52) / .30) ** 2) - 2.8 * sm(.22, 1.02, u) - 1.1 * sm(-.80, -1., u) - 1.0 * sm(330, 424, Y) + .5 * sm(200, 160, Y); on_ = np.isin(S.I, [S.mi(q) for q in (BUFF, FLASH, GREY, GLZ, GLZ2, GLZ3)]) | (body & (S.Z < 88)); S.k += vol * (bd_ & on_); FU.color = DAY; img = S.paint(np.where(S.Z < 88, 2.4 - (424 - Y) / 22, 0)); up = Image.fromarray(img)
    # ---- 脚下的土：缸太沉，底下的层都压弯了；烧它那年留下一层红土和灰
    T = Relief(x0, y0, 560, 400, base=424); sag = 13 * np.exp(-((X - JX) / 105) ** 2); D = Y - G; so = Y >= G; dd = Y - 424 - sag - 2.2 * wave(X, 81, 801) - .9 * wave(X, 19, 802); zf = 10 + 1.8 * wn(X, Y, 41, 23, 803) + 1. * wn(X, Y, 15, 11, 804); SO = [SOIL[0].new(L=.590, C=.066, amp=.5), SOIL[1].new(L=.545, C=.064, amp=.5), SOIL[2].new(L=.500, C=.058, amp=.5), SOIL[3].new(L=.455, C=.050, amp=.5)]
    T.put(zf, so, SO[3], over=True); T.stain(so & (dd < 34), SO[2]); T.stain(so & (dd < 16), SO[1]); T.stain(so & (dd < 3.6), SO[0]); T.stain(so & (bnoise(X, Y * 1.9, 31, 11, 805) > .4), None, .7); T.stain(so & (bnoise(X, Y * 1.7, 27, 9, 806) > .5), None, -.7)
    lens = np.clip(1 - np.abs(X - JX - 6) / 172, 0, 1) ** .5; T.stain(so & (dd > 1.5) & (dd < 1.5 + 6.5 * lens + wave(X, 13, 807)) & (lens > 0), Mat(.545, .105, 34, .5, (13, 5)), 0); T.stain(so & (dd > -.6) & (dd < 2.6 * lens + 1.6 * wave(X, 11, 808)) & (lens > .3) & (wave(X, 27, 810) > -.45), Mat(.40, .016, 50, .5, (11, 3)), 0)
    for i, (x, y, w_) in enumerate(((1238, 440, 5), (1296, 452, 4), (1590, 446, 5), (1688, 436, 4), (1420, 462, 7), (1520, 458, 4))): T.dome(x, y, w_, w_ * .64, 3, ROCKG.new(L=.52, C=.036), k=-.2, seed=i, rough=.4)
    cr = so & (D < 3 + .7 * wave(X, 13, 809)); T.put(13.5 - .8 * (D > 2), cr, SO[0].new(L=.665, C=.058, h=48), 0, over=True); T.stain(cr & (D < 1), None, 1.); T.stain(cr & (X > 1396) & (X < 1486), None, .5)
    T.light(gain=.8, T=10); T.k -= 1.7 * bumpx(X, 1540, 1684, 9) * (D < 2.4) + 1. * bumpx(X, 1342, 1392, 5) * (D < 1.6); gr = Image.fromarray(T.paint(None)); im = Image.new('RGBA', (560, 400)); im.paste(Image.fromarray(inside()), (1376 - x0, 320 - y0)); g2 = np.array(im); hole = inpoly(GAP, X + 1.2 * wave(Y, 7, 722), Y + 1. * wave(X, 6, 723)) & (Y < 424); g2[~hole] = 0; im = Image.fromarray(g2); im.alpha_composite(up); im.alpha_composite(gr); return im, (x0, y0)
def sky(cx, cy, w, h):                                  # 天和远处用陶瓦镇的；这里地面在 424，比那边低 22
    im = Image.new('RGBA', (w, h)); s = PI.lay('sky'); im.paste(s.getpixel((3, 0)), (0, 0, w, h)); [im.paste(s, (480 * k, h - 270 if h > 270 else 0)) for k in range(w // 480 + 1)]; p = PI.lay('plain'); [put(im, p, k * p.width - round((cx * .12) % p.width), 22 - cy) for k in range(3)]; return im
def lit(spr, x, y, f):                                  # 人和小物件：在光里提亮，在暗处压下去。游戏里就是乘一个颜色
    a = np.array(spr.convert('RGBA')); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; k = f(xx + x + .5, yy + y + .5)[..., None]; c = a[..., :3] * (np.array([.80, .84, .74]) * (1 - k) + np.array([1.14, 1.10, .98]) * k); a[..., :3] = np.clip(c, 0, 255); return Image.fromarray(a)
def octo(im, x, y, o, f, fr=0, flip=False):
    q = Image.open(CLOUD / 'art' / 'characters' / 'octo' / 'octo.png').convert('RGBA').crop((96 * fr, 0, 96 * fr + 96, 80)); q = q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q; ax = 47 if flip else 48; put(im, lit(q, x - ax, y - 60, f), x - ax - o[0], y - 60 - o[1])
if __name__ == '__main__':
    for k in sys.argv[1:]:
        if k == '井':
            im, o, G = well(); im.save(AP / '_井_空.png'); f = lambda x, y: np.clip(.5 - beam(x, y, 900, 700, 834, 34, 74) / 3, 0, 1); octo(im, 862, round(float(line_at(LOW, 862))), o, f); im.save(AP / '定调图_井口底下.png'); im.resize((1920, 1080), 0).save(AP / '定调图_井口底下_4倍.png')
        if k == '缸':
            j, o = jarscene(); j.save(AP / '_缸_空.png')
            for n, cx, cy, w, h, z in (('定调图_大缸', 1238, 180, 480, 270, 4), ('附_整只大缸', 1220, 92, 520, 360, 3)):
                im = sky(cx, cy, w, h); im.alpha_composite(j.crop((cx - o[0], cy - o[1], cx - o[0] + w, cy - o[1] + h))); octo(im, 1338, 424, (cx, cy), lambda x, y: np.full(x.shape, .62)); im.save(AP / f'{n}.png'); im.resize((w * z, h * z), 0).save(AP / f'{n}_{z}倍.png')
