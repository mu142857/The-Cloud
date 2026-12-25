"""六段台阶，一级一级分别磨：中间踩凹一格、外角崩掉、裂、垫过的、换过的，没有两级一样。先跑 两种地二.py，再跑这个（接着它的成品画）。
  集市 x3 长斜板、x2 两段木梯、x3 下水窖的石阶、凉沟口西边那段、坑里的砖阶。走线不动，踏板的位置不动"""
import sys
from 两种地二 import *
from 两种地二 import 开 as 开二
def 找级(B, m, 线段, 上下=8, 差=.05, 短=3):
    """沿走线找每一级的踏面：比头上那格亮的横道。返回 (x0, x1, y)，从左到右"""
    L = np.where(m, lab_(B)[..., 0], 0.); (x0, y0), (x1, y1) = 线段; 列 = {}
    for x in range(int(x0), int(x1) + 1):
        c = y0 + (y1 - y0) * (x - x0) / (x1 - x0); j = int(x - B.x0); best = None
        for y in range(int(c) - 上下, int(c) + 上下 + 1):
            i = int(y - B.y0)
            if not (1 <= i < B.h - 1 and 0 <= j < B.w and m[i, j]): continue
            v = min(L[i, j] - L[i + 1, j], (L[i, j] - L[i - 1, j]) if m[i - 1, j] else 1)
            if v > 差 and (best is None or v > best[0]): best = (v, y)
        if best: 列[x] = best[1]
    R = []; xs = sorted(列)
    for x in xs:
        if R and R[-1][1] == x and R[-1][2] == 列[x]: R[-1][1] = x + 1
        else: R.append([x, x + 1, 列[x]])
    return [tuple(q) for q in R if q[1] - q[0] >= 短]
六段 = [('sand_ji_x3', 'lower', ((8360, 956), (8760, 650)), (8340, 630, 440, 350)), ('sand_ji_x2', 'lower', ((7360, 808), (7546, 648.3)), (7340, 620, 240, 210)), ('sand_ji_x2', 'lower', ((7080, 958), (7236, 811.8)), (7060, 790, 200, 190)),
       ('sand_ji_x3', 'main', ((8370, 1192), (8640, 964)), (8350, 950, 310, 260)), ('沟口', '8_脚下', ((6500, -2765), (6620, -2895)), (6480, -2910, 160, 160)), ('sand_tukeng', 'main', ((3530, 744), (3590, 632)), (3510, 615, 110, 145))]
def 找顶(B, m, 线段, 上下=9):
    """透明底的图：每一列最高的那格，一样高的连成一级"""
    (x0, y0), (x1, y1) = 线段; R = []
    for x in range(int(x0), int(x1) + 1):
        c = y0 + (y1 - y0) * (x - x0) / (x1 - x0); j = int(x - B.x0); y = next((q for q in range(int(c) - 上下, int(c) + 上下) if m[int(q - B.y0), j]), None)
        if y is None: continue
        if R and R[-1][1] == x and R[-1][2] == y: R[-1][1] = x + 1
        else: R.append([x, x + 1, y])
    return [tuple(q) for q in R if q[1] - q[0] >= 4]
def 降(B, x0, x1, y, 深, 几=1):
    """这几列的踏面往下沉一格：头上露出来的是原来踏面上头的东西"""
    i, j0, j1 = int(y - B.y0), int(x0 - B.x0), int(x1 - B.x0)
    for _ in range(几): B.a[i + 1:i + 深, j0:j1] = B.a[i:i + 深 - 1, j0:j1].copy(); B.a[i, j0:j1] = B.a[i - 1, j0:j1]; i += 1
def 点(B, x, y, dl, 色=None):
    i, j = int(y - B.y0), int(x - B.x0)
    if 0 <= i < B.h and 0 <= j < B.w and B.a[i, j, 3]:
        q = np.zeros((B.h, B.w), bool); q[i, j] = True
        崖石.调(B, q, dl) if 色 is None else 涂色(B, q, *色)
def 磨级(B, 级, 外, 深, 高, 法, r, 沙色, 换色, 能透):
    """法：平 凹 大凹 崩角 裂 沙 换 斜 垫。外 = 往下坡去的那头（-1 左 1 右）"""
    x0, x1, y = 级; w = x1 - x0; X, Y = B.X, B.Y; 身 = (B.a[..., 3] > 0) & (X >= x0) & (X < x1) & (Y >= y) & (Y < y + 深); 崖石.调(B, 身, float(r.uniform(-.045, .035)))
    里留, 外留 = max(1, round(w * r.uniform(.22, .42))), int(r.integers(0, 2)); a, b = (x0 + 里留, x1 - 外留) if 外 > 0 else (x0 + 外留, x1 - 里留); 角 = x1 - 1 if 外 > 0 else x0
    if 法 in ('凹', '大凹'):
        a, b = (a, b); 降(B, a, b, y, 深); 外留 and 点(B, 角, y, -.13); [点(B, x, y + 1, .05) for x in range(a + 1, b - 1)]; [点(B, x, y + 2, .045) for x in range(a, b, 2)]                       # 踩得发亮的那一截
        if 法 == '大凹' and w > 7: 降(B, a + (1 if 外 > 0 else 0), b - (0 if 外 > 0 else 1), y + 1, 深 - 1)
    elif 法 == '崩角': 降(B, min(角, 角 - 外 * (w > 7)), max(角, 角 - 外 * (w > 7)) + 1, y, 深, 2 if w < 9 else 3); 点(B, 角 - 外 * 2, y + 1, .08); 点(B, 角 - 外 * 2, y + 2, -.07)
    elif 法 == '裂':
        x = x0 + round(w * r.uniform(.35, .65))
        for k in range(深 + 高 // 2): 点(B, x + (0, 0, 外, 外, 0, 外, 外 * 2)[k % 7], y + k, -.17)
        点(B, x + 外, y, -.10); 降(B, *((x + 1, x1) if 外 > 0 else (x0, x)), y, 深)
    elif 法 == '沙':                                                            # 里头那个角积着沙，外头踩干净了
        里_ = x0 if 外 > 0 else x1 - 1; n = max(2, round(w * .5))
        for k in range(n):
            for h in range(1 + (k < n * .5)):
                if B.a[int(y - 1 - h - B.y0), int(里_ + 外 * k - B.x0), 3] or 能透: B.a[int(y - 1 - h - B.y0), int(里_ + 外 * k - B.x0), 3] = 255; 点(B, 里_ + 外 * k, y - 1 - h, 0, (沙色[0] - .10 * (h == 0) - .03 * (k % 3 == 0), 沙色[1], 沙色[2]))
    elif 法 == '换': 涂色(B, 身, 换色[0] - .02 * (Y > y + 1), 换色[1], 换色[2]); 涂色(B, 身 & (Y == y), 换色[0] + .14, 换色[1], 换色[2]); 换色[0] > .505 and (点(B, x0 + 1, y + 1, -.14), 点(B, x1 - 2, y + 1, -.14))
    elif 法 == '斜': h = (x0 + x1) // 2; 降(B, *((h, x1) if 外 > 0 else (x0, h)), y, 深); 降(B, *((x1 - 1, x1) if 外 > 0 else (x0, x0 + 1)), y + 1, 深 - 1)
    elif 法 == '垫': 降(B, a, b, y, 深); [点(B, x, y + 深, -.12) for x in range(x0, x1)]; 点(B, 角 - 外, y + 深, .10); 点(B, 角 - 外 * 2, y + 深, .06)
次序 = {1: '凹 崩角 沙 大凹 平 裂 凹 换 斜 大凹 沙 崩角 凹 垫 裂 大凹 平 凹 沙 斜 崩角 大凹 换 凹 裂 沙 大凹 崩角 平 凹 斜 沙'.split(),
      2: '大凹 换 凹 斜 裂 大凹 崩角 凹 平 垫 换 大凹 裂 凹 崩角 斜 大凹 平 凹 换 裂 大凹'.split(), 3: '斜 凹 裂 大凹 换 崩角 凹 垫 大凹 平 凹 裂 换 斜 大凹 崩角 凹'.split(),
      4: '凹 裂 大凹 斜 沙 崩角 大凹 凹 换 裂 大凹 沙 平 崩角 凹'.split(), 5: '崩角 大凹 裂 沙 凹 换 大凹 斜 崩角 沙 凹 裂 大凹'.split()}
def 一段(线段, 套, 外, 深, 高, 沙, 换, 能透=False, 顶=False):
    def f(B, m):
        r = np.random.default_rng(700 + 套); 级 = (找顶 if 顶 else 找级)(B, m, 线段); 旧 = B.a.copy()
        for k, q in enumerate(级): 磨级(B, q, 外, 深, 高, 次序[套][k % len(次序[套])], r, 沙, 换, 能透)
        print('  ', len(级), '级')
    return f
def 砖阶(B, m):
    """坑里那段：先把十二级的宽窄错开（往外伸一两格或缩一格），再磨"""
    级 = 找级(B, m, ((3530, 744), (3590, 632))); r = np.random.default_rng(77); 伸 = [0, 2, -1, 1, 0, 3, -1, 0, 2, 1, -1, 0]; X, Y = B.X, B.Y
    for (x0, x1, y), d in zip(级, 伸):
        j = int(x0 - B.x0); i = int(y - B.y0)
        if d > 0: B.a[i:i + 8, j - d:j] = B.a[i:i + 8, j:j + d][:, ::-1]                 # 有的砖多伸出来
        if d < 0: B.a[i:i + 8, j:j - d] = B.a[i:i + 8, j + d:j]                          # 有的短一截
    一段(((3530, 744), (3590, 632)), 5, -1, 6, 3, (.66, .050, .070), (.50, .070, .055))(B, m)
    for (x0, x1, y), a, b in zip(级, (3, 8, 0, 5, 2, 9, 4, 0, 6, 3, 7, 1), (6, 4, 3, 9, 5, 5, 7, 2, 4, 8, 3, 6)):            # 里头那块砖的亮边：每级断在不同的地方，断掉那截是磕下去的
        z = m & (X >= x0 + 5 + a) & (X < x0 + 5 + a + b) & (np.abs(Y - y - 2) < 2) & (lab_(B)[..., 0] > .62); 涂色(B, z, .33, .070, .045); q = m & 滚(z, 0, 1); 涂色(B, q & (bn(X, 0 * Y, 5, 9, 70 + a) > -.4), .52, .075, .062)
    砖 = m & (X >= 3528) & (X < 3612) & (Y >= 636) & (Y < 744) & (np.abs((Y - 744) - (X - 3530) * (632 - 744) / 60) < 40)
    for i, ((x0, x1, y), 深浅) in enumerate(zip(级, (.02, -.04, .05, -.02, .0, -.06, .04, -.03, .06, -.05, .02, -.02))): 崖石.调(B, 砖 & (X >= x0 + 4) & (X < x0 + 19) & (Y >= y + 1) & (Y < y + 9) & (lab_(B)[..., 0] > .30) & (lab_(B)[..., 0] < .56), 深浅)
def 窖阶(B, m):
    """下水窖那段：原来只有一条条亮线贴在土上。每一级补出一块石头的厚度，长短厚薄都不同，有的缺角，有的陷进土里，再磨"""
    线段 = ((8370, 1192), (8640, 964)); 级 = [q for q in 找级(B, m, 线段) if not (q[0] >= 8608 and q[0] < 8631)]; X, Y = B.X, B.Y; r = np.random.default_rng(91)
    for k, (x0, x1, y) in enumerate(级):
        里_ = int(r.integers(1, 8)); 厚 = int(r.integers(4, 7)); l = float(r.uniform(.315, .385)); 右 = x1 + 里_ + .8 * bn(0 * X, Y, 3, 3, 900 + k); z = m & (X >= x0) & (X < 右) & (Y > y) & (Y <= y + 厚 - (X >= x1 + 里_ - 2) * int(r.integers(0, 3)))
        涂色(B, z, l + .030 * (Y < y + 2) - .045 * (Y > y + 厚 - 1.5) - .02 * (X > x1), .040, .036); 崖石.调(B, m & ~z & 滚(z, 0, 1) & (X > x0), -.045)
        if r.random() < .55: xx = x0 + int((x1 - x0 + 里_) * r.uniform(.35, .7)); 涂色(B, z & (np.abs(X - xx - .3 * (Y - y)) < .6) & (Y > y + 1), l - .09, .040, .032)
    一段(线段, 1, -1, 5, 4, (.52, .040, .045), (.40, .038, .038))(B, m)
def 长斜板(B, m):
    """四百格一根直板。梁、木纹、铁箍是 sand-houses 画好审过的，不动；只把板面分成长短不一的旧木板：接缝、钉子、换过两块、中间踩白踩弯、防滑条掉了两根"""
    (ax, ay), (bx, by) = (8360, 956), (8760, 650); 长 = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / 长, (by - ay) / 长; X, Y = B.X, B.Y; s = (X - ax) * ux + (Y - ay) * uy; v = (X - ax) * -uy + (Y - ay) * ux
    v = v + .35 * bn(s, 0 * s, 60, 9, 801); 板 = m & (v > -1.6) & (v < 5.2) & (s > 4) & (s < 长 - 10); r = np.random.default_rng(80); 头 = [0]
    while 头[-1] < 长: 头.append(头[-1] + float(r.choice([19, 24, 31, 37, 45, 52]) + r.integers(-3, 4)))
    for k, (p, q) in enumerate(zip(头, 头[1:])):
        z = 板 & (s >= p) & (s < q); 新 = k in (3, 8); 纹 = bn(s, v, 15, 1.4, 810 + k)
        if 新: 涂色(B, z & (v >= .8), .455 - .035 * (纹 > .35) + .03 * (纹 < -.5) - .05 * (v > 4), .034, .050)
        else: 崖石.调(B, z & (v >= .8), float(r.uniform(-.05, .045)) - .02 * (纹 > .5))
        沉 = 1.1 * np.clip(1 - np.abs((s - (p + q) / 2) / max((q - p) * .42, 1)), 0, 1) if not 新 and k % 3 != 1 else 0 * s
        顶 = z & (v < 1.0 + 沉); 亮 = bn(s, 0 * s, 9, 9, 830 + k); 涂色(B, 顶, .70 + .05 * (沉 > .5) - .06 * (亮 < -.3), .014, .062); 涂色(B, 顶 & (亮 < -.95), .48, .026, .040)
        涂色(B, 板 & (np.abs(s - q) < .75), .21, .030, .022); 涂色(B, 板 & (np.abs(s - q + 3) < .6) & (np.abs(v - 2.6) < .6), .22, .024, .020)
    for a in (62, 96, 160, 205, 248, 262, 300, 362, 398, 431, 470): 涂色(B, 板 & (np.abs(s - a) < 1.3) & (v < 1.4), .58 if a not in (160, 398) else .24, .022, .050)
def 压平():
    """集市的 main 在梯子从桥墩前头过的地方，烤着 lower 的颜色（jishi_art.flat）：梯子改了，这几截跟着换。踩凹露出来的格子，抄头上那格墙"""
    for 名 in ('sand_ji_x2', 'sand_ji_x3'):
        读 = lambda q: np.array(Image.open(q).convert('RGBA')); 旧, 新 = 读(原 / 名 / 'lower.png'), 读(出 / 名 / 'lower.png'); p = 出 / 名 / 'main.png'; a = 读(p); q = (旧 != 新).any(-1) & (a[..., 3] > 0); 实 = q & (新[..., 3] > 0) & ((旧[..., 3] == 0) | (a == 旧).all(-1)); a[实] = 新[实]
        空 = q & (新[..., 3] == 0) & (a == 旧).all(-1)
        for i, j in zip(*np.nonzero(空)): a[i, j] = a[i - 1, j]
        Image.fromarray(a).save(p); print(名, '压在桥墩上的', int(q.sum()), '换了', int(实.sum()), '露出墙', int(空.sum()))
def 画阶():
    沙集, 木新 = (.70, .040, .070), (.53, .034, .054); (x3, xa, xb, 石_, 沟_, 坑_) = 六段
    开二(['sand_ji_x3'], 'lower', *x3[3], 长斜板)
    开二(['sand_ji_x2'], 'lower', *xa[3], 一段(xa[2], 2, -1, 4, 4, 沙集, 木新, True), 长=True); 开二(['sand_ji_x2'], 'lower', *xb[3], 一段(xb[2], 3, -1, 4, 4, 沙集, 木新, True), 长=True)
    开二(['sand_ji_x3'], 'main', *石_[3], 窖阶)
    开二(['沟口'], '8_脚下', *沟_[3], 一段(沟_[2], 4, -1, 6, 4, (.50, .040, .050), (.52, .024, .056), True, True), 长=True); 开二(['sand_tukeng'], 'main', *坑_[3], 砖阶, 长=True); 压平()
if __name__ == '__main__':
    if '找' in sys.argv: [开二([名], 层, *框, lambda B, m: print(名, len(q := 找级(B, m, 段_)), q)) for 名, 层, 段_, 框 in 六段]
    else: 画阶()
