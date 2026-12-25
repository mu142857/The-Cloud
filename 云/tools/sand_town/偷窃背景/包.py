"""偷窃界面的包里面（592×360，开口在下边）。粗麻布的包身，旧皮子包边、托底，光从底下的开口照进来，越往里越暗。
  python3 -B 包.py 出        → 云/art/steal/新/bag_inside.png
皮带、口袋、补丁的位置和轮廓跟 tools/steal_art.py 的 bag() 一格不差（管着玩法），只换料子。"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
H = Path(__file__).resolve().parent; C = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, str(H.parent / '赶集路整段')); from 画 import nz, rnd, 去散, 移, 长段, 形, 出rgb
W, HH = 592, 360; OUT = H.parents[2] / 'art/steal/新'; X, Y = np.meshgrid(np.arange(W) + 0., np.arange(HH) + 0.); 光x, 光y = W / 2, HH + 40.
皮带 = [(440, 0, 10, 178), (24, 138, 128, 10)]; 袋 = (28, 202, 192, 326); 补 = [(520, 262), (566, 256), (572, 300), (526, 306)]
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class 画布:
    def __init__(s): s.l = np.zeros((HH, W)); s.c = np.zeros((HH, W)); s.h = np.zeros((HH, W))
    def 上(s, m, l, c, h): s.l = np.where(m, l, s.l); s.c = np.where(m, c, s.c); s.h = np.where(m, h, s.h)
    def 加(s, m, d): s.l = np.where(m, s.l + d, s.l)
    def 图(s): h = np.radians(s.h); return Image.fromarray(出rgb(np.stack([np.maximum(s.l, .172), s.c * np.cos(h), s.c * np.sin(h)], -1)))
def 朝(高, 力):                                              # 起伏 → 明暗：朝着开口的一面亮
    gy, gx = np.gradient(高); dx, dy = 光x - X, 光y - Y; n = np.hypot(dx, dy); return -(gx * dx + gy * dy) / n * 力
def 褶(点, 宽, 高, 尖=.8):
    """一道布褶：点是从头到尾的折线，两头收细。按离线多远起伏"""
    P = np.array(点, float); 最 = np.full((HH, W), 1e9); 位 = np.zeros((HH, W)); L = np.hypot(*np.diff(P, axis=0).T); S = np.concatenate([[0], np.cumsum(L)]) / L.sum()
    for (a, b), l, s0, s1 in zip(zip(P[:-1], P[1:]), L, S[:-1], S[1:]):
        t = np.clip(((X - a[0]) * (b[0] - a[0]) + (Y - a[1]) * (b[1] - a[1])) / l ** 2, 0, 1); d = np.hypot(X - a[0] - t * (b[0] - a[0]), Y - a[1] - t * (b[1] - a[1])); z = d < 最; 最 = np.where(z, d, 最); 位 = np.where(z, s0 + t * (s1 - s0), 位)
    收 = np.sin(np.pi * np.clip(位 * .9 + .08, 0, 1)) ** .7; w = 宽 * (.45 + .55 * 收); return 高 * 收 * (np.exp(-(最 / w) ** 2) * (1 - 尖) + np.clip(1 - 最 / w, 0, 1) * 尖)
def 弯(点, n=14):                                           # 折线抹圆
    P = np.array(点, float); t = np.linspace(0, len(P) - 1, n); i = np.arange(len(P)); f = lambda v: np.polyval(np.polyfit(i, v, min(3, len(P) - 1)), t); return list(zip(f(P[:, 0]), f(P[:, 1])))
def 织(力, sd):                                             # 粗麻：一根粗一根细，隔不远断一下；经纬交着
    a = rnd(np.floor(Y / 2), np.floor((X + 40 * rnd(np.floor(Y / 2), 1, sd)) / 17), sd) - .5; b = rnd(np.floor(X / 2), np.floor((Y + 40 * rnd(np.floor(X / 2), 2, sd)) / 13), sd + 1) - .5; 上 = (np.floor(X / 2) + np.floor(Y / 2)) % 2 == 0
    return 力 * np.where(上, a, b) + 力 * .28 * np.where(上, 1, -1)
def 并(l, m, 级=62, n=2): return 去散(np.round(l * 级).astype(int), m, n) / 级
def 皮(k, m, l, sd, c=.055, h=50):                            # 旧皮子：一片深一片浅，几道细裂，磨到的地方发亮
    q = l + .030 * (nz(X, Y, 26, 14, sd) - .5) + .022 * (nz(X, Y, 8, 5, sd + 1) - .5) - .028 * (np.abs(nz(X, Y, 15, 11, sd + 2) - .5) < .018); k.上(m, 并(q, m, 70), c, h)
def 边线(k, m, 亮, 暗): k.加(m & ~移(m, 0, 1), 亮); k.加(m & ~移(m, 0, -1), -暗)
def 针(k, x, y, 横, 长=4, l=.56, c=.05, h=68):               # 一针：粗线，两头扎下去，底下压一道影
    x, y = int(x), int(y); a = np.s_[y:y + 1, x:x + 长] if 横 else np.s_[y:y + 长, x:x + 1]; b = np.s_[y + 1:y + 2, x:x + 长] if 横 else np.s_[y:y + 长, x + 1:x + 2]; k.l[b] -= .06; k.l[a], k.c[a], k.h[a] = l, c, h
    e = np.s_[y:y + 1, x:x + 1]; k.l[e] -= .10
def 包():
    k = 画布(); 全 = np.ones((HH, W), bool); r = np.hypot((X - W / 2) / 1.35, Y - HH - 10); 深 = .335 - .150 * sm(60, 380, r + 26 * (nz(X, Y, 120, 70, 3) - .5))
    高 = 0.                                                  # 褶子：从里头的托底往下垂，左右两边往中间兜；中间放东西的地方留平
    for P, w, a in (([(60, 40), (52, 110), (74, 190)], 15, 6), ([(150, 40), (168, 90), (156, 128)], 12, 4.5), ([(262, 40), (250, 120), (276, 200)], 17, 6), ([(300, 40), (322, 86), (314, 118)], 9, 3), ([(392, 40), (376, 130), (398, 214)], 15, 5.5), ([(540, 40), (560, 130), (536, 220)], 18, 6.5), ([(490, 40), (478, 78), (492, 116)], 9, 3),
                     ([(200, 352), (270, 318), (380, 322), (470, 352)], 20, 4), ([(586, 200), (520, 236), (440, 246)], 14, 3.5), ([(214, 210), (300, 236), (400, 226)], 16, 2.6), ([(584, 330), (520, 322), (450, 340)], 12, 3.5), ([(6, 196), (90, 180), (190, 188)], 11, 3)): 高 = 高 + 褶(弯(P), w, a)
    高 = 高 + 2.4 * nz(X, Y, 70, 46, 9) + .8 * nz(X, Y, 26, 18, 10); 明 = np.clip(朝(高, .19), -.085, .075) * (.72 + .28 * sm(400, 120, r)); 沟 = 朝(高, .19) < -.092; l = 深 + 明 - .022 * 沟 + 织(.028, 21)
    磨 = nz(X, Y, 34, 13, 31) + .35 * nz(X, Y, 9, 4, 32); 口 = sm(150, 40, np.hypot((X - 296) / 1.7, Y - 356)); 薄 = (磨 + .42 * 口) > 1.13; l = l + .026 * 薄 - .030 * (薄 & (np.floor(Y / 2) % 3 == 0) & (nz(X, Y, 14, 2, 33) > .5))      # 磨薄了：颜色发白，纬线断着露出底
    k.上(全, 并(l, 全), .038, 46)
    # 里头那块托底的旧皮子（包底在最里面），下沿不齐，一趟粗针
    沿 = 40 + 5 * np.sin(X / 61.) + 5 * (nz(X, 0 * X, 44, 9, 41) - .5) + 2 * (nz(X, 0 * X, 9, 9, 42) - .5); 底 = Y < 沿; k.加((Y >= 沿) & (Y < 沿 + 4 + 2 * nz(X, 0 * X, 15, 9, 43)), -.045); 皮(k, 底, .205 + .030 * sm(10, 44, Y) - .02 * sm(200, 290, np.abs(X - 296)), 44, .040, 44); k.加(底 & (Y > 沿 - 1.6), .055)
    for x in range(30, 566, 11): y = 沿[0, x] - 6 + (x // 11 % 3 == 0); 针(k, x, y, True, 5, .40, .045, 62)
    # 左下的口袋：同一种麻布，另剪的一片，口上包一条旧皮子，抽着褶
    x0, y0, x1, y1 = 袋; R = lambda a, b, c_, d, r_: (lambda u, v: (u <= 0) & (v <= 0) | (np.hypot(np.maximum(u, 0), np.maximum(v, 0)) <= r_))(np.abs(X - (a + c_) / 2) - (c_ - a) / 2 + r_, np.abs(Y - (b + d) / 2) - (d - b) / 2 + r_) & (X >= a) & (X <= c_) & (Y >= b) & (Y <= d)
    k.加(R(x0 + 2, y0 + 4, x1 + 4, y1 + 4, 8) & ~R(x0, y0, x1, y1, 8), -.085); m = R(x0, y0, x1, y1, 8); q = 1.6 * nz(X, Y, 40, 30, 51)
    for x, d, w in ((46, 262, 5), (61, 246, 4), (78, 284, 6), (99, 252, 4), (114, 270, 5), (133, 248, 4), (150, 290, 6), (172, 258, 5)): q = q + 褶(弯([(x, 214), (x + 2, (214 + d) / 2), (x - 3 + (x - 110) * .04, d)]), w, 2.6)
    q = q + 褶(弯([(40, 306), (110, 316), (184, 300)]), 12, 2.6) + 3.2 * np.clip(1 - np.hypot((X - 116) / 86, (Y - 280) / 52), 0, 1); l = .262 + .024 * sm(330, 210, Y) * 0 + .030 * sm(28, 192, X) + np.clip(朝(q, .13), -.06, .05) - .02 * (朝(q, .13) < -.07) + 织(.024, 61); 薄 = nz(X, Y, 24, 9, 62) + .3 * nz(X, Y, 7, 4, 63) > 1.02; l = l + .020 * 薄; k.上(m, 并(l, m), .042, 47)
    k.加(m & (Y > y1 - 2), -.04); k.加(m & ~移(m, 1, 0), .02); 带 = m & (Y <= 213); 皮(k, 带, .285, 71, .050, 46); k.加(带 & (Y < y0 + 1.5), .075); k.加(m & (Y > 213) & (Y < 217), -.055)
    for x in range(34, 188, 9): 针(k, x, 208, True, 5, .47)
    for x in range(36, 186, 8): 针(k, x, 319, True, 4, .43)
    for y in range(222, 314, 8): 针(k, 33, y, False, 4, .43); 针(k, 187, y, False, 4, .43)
    # 右下的补丁：旧布头，褪了色的红，织着两道米色；四边粗针大线缝上，针脚有长有短
    m = 形(W, HH, 补); u = ((X - 520) * 46 - (Y - 262) * 6) / 46.4 / 46.4; v = ((X - 520) * 6 + (Y - 262) * 46) / 46.4 / 46.4; 影 = 移(m, 2, 3) & ~m; k.加(影, -.055); l = .325 + .02 * v + .030 * (nz(X, Y, 15, 9, 81) - .5) + 织(.015, 82) - .035 * (褶([(520, 292), (545, 282), (572, 284)], 5, 1) > .55); 条 = ((np.abs(v - .30) < .05) | (np.abs(v - .44) < .022) | (np.abs(v - .80) < .035)) & (nz(X, Y, 9, 3, 83) > .22)
    k.上(m, 并(l, m), .058, 38); k.上(m & 条, 并(l + .06, m), .042, 58); k.加(m & ~移(m, 0, 1), .05); 毛 = 移(m, 0, 1) & ~m & (rnd(X, Y, 84) > .55); k.上(毛, .30, .05, 38)
    P = np.array(补, float)
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]; n = 6 if i % 2 == 0 else 5; t_ = (b - a) / np.hypot(*(b - a)); 外 = np.array([t_[1], -t_[0]])
        for j in range(n):
            p = a + (b - a) * (j + .5 + .22 * (rnd(j, i, 85) - .5)) / n; 长 = 3.2 + 1.6 * rnd(j, i, 86); 斜 = .8 * (rnd(j, i, 87) - .3)
            for s in np.linspace(-长, 长 * .7, 12): x, y = np.round(p + 外 * s + t_ * 斜 * s * .5).astype(int); k.l[y + 1, x + 1] -= .012; k.l[y, x], k.c[y, x], k.h[y, x] = .50, .05, 70
    # 四边：旧皮包边，10 像素宽
    边 = np.minimum(np.minimum(X, W - 1 - X), np.minimum(Y, HH - 1 - Y)); k.加((边 >= 10) & (边 < 15 + 3 * nz(X, Y, 19, 19, 90)), -.05); m = 边 < 10; 皮(k, m, np.interp(边, (0, 1, 2, 4, 7, 9), (.24, .37, .43, .385, .33, .24)), 91, .066, 52)
    for x in range(30, W - 30, 9): 针(k, x, 5, True, 5, .60); 针(k, x, HH - 6, True, 5, .60)
    for y in range(30, HH - 30, 9): 针(k, 5, y, False, 5, .60); 针(k, W - 6, y, False, 5, .60)
    for fx in (0, 1):
        for fy in (0, 1):                                       # 四个铜包角，轮廓照旧，旧铜
            x, y = (W - 1 - X if fx else X), (HH - 1 - Y if fy else Y); a = (x <= 25) & (y <= 25) & (x + y <= 33); i = (x >= 1) & (y >= 1) & (x <= 23) & (y <= 23) & (x + y <= 29); k.上(a, .43, .07, 70); k.上(i, 并(.585 + .05 * (nz(X, Y, 9, 6, 95) - .5) - .035 * (nz(X, Y, 6, 4, 96) > .72), i, 60), .088, 76); k.加(i & ((y == 2) | (x == 2)) & (np.maximum(x, y) < 21), .11)
            for p, q_, z in ((7, 7, 2.3), (18, 4, 1.3), (4, 18, 1.3)): o = np.hypot(x - p, y - q_); k.上(o < z + .9, .42, .07, 66); k.上(o < z, .60, .085, 76); k.上((np.abs(x - p) < 1) & (np.abs(y - q_) < 1), .76, .08, 84)
    # 两条皮带挡板：碰撞框一格不差
    for n, (bx, by, bw, bh) in enumerate(皮带):
        竖 = bh > bw; 框 = lambda a, b, c_, d: (X >= a) & (X < c_) & (Y >= b) & (Y < d); k.加(框(bx + 4, by + 4, bx + bw + 4, by + bh + 4) & ~框(bx, by, bx + bw, by + bh), -.075); m = 框(bx, by, bx + bw, by + bh); t = (X - bx) if 竖 else (Y - by); 长 = Y - by if 竖 else X - bx
        皮(k, m, np.interp(t, (0, 1, 2, 5, 7, 9), (.50, .555, .49, .455, .40, .28)), 101 + n, .080, 56); k.加(m & (nz(X, Y, 9 if 竖 else 30, 30 if 竖 else 9, 104) > .70) & (t > 1) & (t < 8), .035)
        for q in range(14, (bh if 竖 else bw) - 16, 9):
            if 26 < q < 54 and 竖 or 50 < q < 76 and not 竖: continue
            for o, l in ((2, .33), (7, .64)): (针(k, bx + o, by + q, False, 5, l) if 竖 else 针(k, bx + q, by + o, True, 5, l))
        if 竖:
            for q in range(66, bh - 20, 18): z = 框(bx + 4, by + q, bx + 6, by + q + 3); k.上(z, .20, .04, 45)
        a, b, c_, d = (bx - 4, by + 34, bx + bw + 4, by + 50) if 竖 else (bx + 56, by - 3, bx + 72, by + 13); z = 框(a, b, c_, d); 里 = 框(a + 1, b + 1, c_ - 1, d - 1); k.上(z, .41, .07, 68); k.上(里, .60, .09, 76); k.加(里 & ((Y == b + 1) | (X == a + 1)), .13); 孔 = 框(a + 4, b + 4, c_ - 4, d - 4); k.上(孔, .33, .06, 50); k.上(孔 & ((np.abs(X - bx - 4.5) < 1) if 竖 else (np.abs(Y - by - 4.5) < 1)), .68, .09, 78)
        for q in (13, bh - 7) if 竖 else (7, bw - 8):
            p = (bx + 4, by + q) if 竖 else (bx + q, by + 4); o = np.hypot(X - p[0], Y - p[1]); k.上((o < 2.6) & m, .40, .07, 64); k.上((o < 1.8) & m, .62, .09, 76); k.上((X == p[0]) & (Y == p[1] - 1), .80, .07, 85)
    return k.图().convert('RGBA')
if __name__ == '__main__' and C[:1] == ['出']: 包().save(OUT / 'bag_inside.png')
