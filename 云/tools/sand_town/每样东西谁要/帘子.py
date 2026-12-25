"""每样东西谁要：放下来的棚布（卖罐子的，整幅：西半边长，东半边短、晚半拍）和牛棚草檐的破洞、补上去的草（只补东边半个）。草帘不用了（主对话 12-25 改成抱草补），帘() 留着没人叫。每一格都画好，give.gd 只管挑第几格。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/每样东西谁要/帘子.py 出到哪个文件夹
出 棚布.png、牛棚草顶.png（五格 74×80，从破到补好，左上角 HOLE）。前 DROP 格是放下来，一格 1/16 秒；后面 9 格是停住以后被风吹：第 0 格最左，第 4 格不动，第 8 格最右。"""
import math, random, sys
from pathlib import Path
from PIL import Image
COLS = 9; FPS = 16
# ------------------------------------------------ 棚布：横杆底下 (6882, 210) 起，到 6990。西半边 50 宽 55 长，挂钩三处；东半边 58 宽 34 长，挂钩三处
W, H, L, T = 128, 74, 10, 6                   # 一格多大；布的左上角在格子里哪儿。左上角 = 镇坐标 (6872, 204)
LONG, WIDE = 55, 50; HOOK = (0, 24.5, 49)
东 = dict(x=50, 宽=58, 长=34, 钩=(0, 22, 40, 57), 晚=.3)
Y = ((250, 222, 150), (233, 186, 104), (207, 148, 66), (170, 112, 50)); G = ((230, 219, 198), (196, 178, 160), (164, 141, 128), (126, 102, 95))
条 = ((0, 12, Y), (12, 23, G), (23, 36, Y), (36, 45, G), (45, 50, Y)); 东条 = ((0, 12, Y), (12, 22, G), (22, 39, Y), (39, 47, G), (47, 58, Y))
def 弹簧(p, v, to, f, d, dt):
    w = math.tau * f; v += ((to - p) * w * w - 2 * d * w * v) * dt; return p + v * dt, v
def 放布(长, 晚=0., 秒=2.9):
    """布脚掉到哪了、左右歪多少。先掉一截，挂住弹一下，再从杆上慢慢滑到底"""
    out = []; dt = 1 / 240; k0 = 36 * 长 / LONG; a = [0., 0.]; b = [0., 0.]; s = [0., 0.]; t = 0.
    while t < 秒:
        for q, late in ((a, 晚), (b, 晚 + .11)):       # 左边那角先松
            u = t - late
            if u < 0: continue
            if u < 1 and q[0] < k0 and not (len(q) > 2): q[0] = max(q[0], 6.); q[1] += 620 * dt; q[0] += q[1] * dt
            else:
                if len(q) < 3: q.append(u); q[1] *= .5
                to = k0 + (长 - k0) * min(max((u - q[2] - .30) / .75, 0), 1) ** 1.6
                q[0], q[1] = 弹簧(q[0], q[1], to, 2.6, .24, dt)
        s[0], s[1] = 弹簧(s[0], s[1] + (26 * dt if 晚 < t < 晚 + .3 else 0), 0, .85, .20, dt)
        if len(out) <= t * FPS: out.append((a[0], b[0], s[0] * 1.6))
        t += dt
    return out
def 布(im, la, lb, 歪, 相=0., x0=0, 宽=WIDE, 长=LONG, 钩=HOOK, 色=条, 补丁=True):
    """往 im 上画半幅。la、lb = 左右两头垂多长；歪 = 布脚往右几格；相 = 褶子跑到哪"""
    if max(la, lb) < 1: return
    距 = max(b - a for a, b in zip(钩, 钩[1:])) / 2
    def 沿(u):                                  # 底边：褶子鼓的地方低，凹的地方高，左角被他拽长了一截
        k = la + (lb - la) * u / 宽; 满 = min(k / 长, 1); 凹 = 宽 * .58
        return k + 满 * (2.2 * math.sin(u * .40 + .6 + 相) + 1.3 * math.sin(u * .83 + 2.1) + (5 if 补丁 else 3) * math.exp(-((u - 1) / 6) ** 2) - 3 * math.exp(-((u - 凹) / 4.5) ** 2) - 2 * (u > 宽 - 3))
    for Yp in range(H - T):
        k = min(Yp / LONG, 1.15); 移 = 歪 * (k ** 2.1 * 1.05 + .32 * math.sin(k * 3.6)) + 1.1 * math.sin(k * 5 - 相 * 1.6) * k * min(abs(歪) / 3, 1)
        for X in range(W):
            u = X - L - x0 - 移 + 1.6 * math.sin(k * 2.6) * ((X - L - x0) / 宽 - .5)
            if not 0 <= u < 宽: continue
            底 = 沿(u)
            近 = min(钩, key=lambda h: abs(h - u)); 垂 = 2.6 * (1 - min(1, abs(abs(u - 近) / 距 - 1)) ** 2)
            if Yp < 垂 or Yp > 底: continue
            挤 = max(1 - la / 长, 0)                # 还没放开的时候横褶挤在一起
            f = 0.
            for h in 钩:                            # 从挂钩往下散开的褶子
                for d in (-1, 1): f += 1.25 * math.exp(-((u - h - d * (1.5 + 13 * k * k + 3 * k)) / (1.5 + 2.4 * k)) ** 2) * (1 if d > 0 else -1) * (1 - .3 * k)
            f += .55 * math.sin(u * .40 + .6 + 相 + k * .8) * k + .25 * math.sin(u * .83 + 2.1 - k) * k
            f += 挤 * 1.3 * math.sin(Yp * .62 + 2.2 * math.sin(u * .13 + 1) + .5 * math.sin(u * .4))
            f -= .55 * max(0, 1 - Yp / 5) + .75 * max(0, (Yp - 底 + 17 + 5 * math.sin(u * .27)) / 17) + .013 * (宽 - u) * k
            c = next(c for a, b, c in 色 if a <= u < b)
            q = c[0] if f > .72 else c[1] if f > -.18 else c[2] if f > -.95 else c[3]
            if Yp > 底 - 1: q = c[3] if f < .3 else c[2]       # 卷边压出来的一道
            elif Yp > 底 - 2 and f > -.2: q = c[0]
            if 补丁 and 13 <= u < 21 and 24 <= Yp < 34 and la > 34: q = tuple(round(v * .86 + w * .14) for v, w in zip(q, (150, 70, 40))) if (13 < u < 20 and 24 < Yp < 33) else c[3] if int(u + Yp) % 2 else q      # 一块补丁，针脚一隔一格
            im.putpixel((X, Yp + T), (*q, 255))
def 梯子():
    """靠在横杆上的那架梯子在格子里的哪些点（镇坐标 6971～6993）。布从它后头过，这些点空着"""
    import json
    d = Path('art/newlook/踩上去会动/集市'); 图 = Image.open(d / '图.png').convert('RGBA'); q = next(t for t in json.load(open(d / '件.json'))['things'] if t['name'] == '梯8942_666'); o = set()
    for (x, y, w, h), at in [(q['side'], q['side_at'])] + [(r['cell'], r['at']) for r in q['rungs']]:
        c = 图.crop((x, y, x + w, y + h)); o |= {(at[0] - 1960 - 6872 + i, at[1] - 460 - 204 + j) for i in range(w) for j in range(h) if c.getpixel((i, j))[3] > 60}
    return o
def 搭(im, 到):
    """搭在横杆上头、往后翻过去的那一截。到 = 从西往东搭到第几格"""
    for x in range(min(int(到), 108)):
        c = next(c for a, b, c in 条 if a <= x < b) if x < 50 else next(c for a, b, c in 东条 if a <= x - 50 < b); 鼓 = round(.6 + .6 * math.sin(x * .37 + 1))
        for y in range(1 - 鼓, 7): im.putpixel((L + x, y), (*(c[0] if y == 1 - 鼓 else c[1] if y < 4 - 鼓 else c[2] if y < 5 else c[3]), 255))
# ------------------------------------------------ 草帘：牛棚草檐上，(-796, 333) 起，底下一根压杆
GW, GH, GL, GT, GWIDE, GLONG = 50, 46, 7, 2, 36, 30
草色 = ((214, 158, 84), (178, 124, 64), (142, 94, 52), (104, 66, 42)); 杆 = ((176, 118, 66), (112, 68, 42), (66, 36, 28)); 光 = (255, 222, 150)
檐 = lambda x: 0.
_r = random.Random(12)
根 = [dict(c=_r.choices((0, 1, 2, 3), (2, 5, 5, 2))[0], 缝=_r.random() < .15, 断=_r.randint(6, 26) if _r.random() < .5 else 99, 透=_r.randint(3, 7), 长=_r.choice((0, 0, 1, 1, 2, 3)), 歪=_r.random() < .15) for _ in range(GWIDE)]
def 放帘():
    """卷着滚下来：越滚越快，绳子到头一顿，弹起来，两头一高一低晃两下"""
    out = []; dt = 1 / 240; y, v, a, w, t, hit = 5., 0., 0., 0., 0., False
    while t < 2.2:
        if not hit:
            v += 210 * dt; y += v * dt; a += (.9 - a) * dt * 3
            if y >= GLONG: hit = True; v *= -.34; w = 30.
        else:
            y, v = 弹簧(y, v, GLONG, 2.4, .20, dt); a, w = 弹簧(a, w, 0, 1.9, .17, dt)
            if y > GLONG + .8: y = GLONG + .8; v = min(v, 0)
        if len(out) <= t * FPS: out.append((y, a, t))
        t += dt
    return out
def 帘(y, 斜=0., 推=0.):
    """y = 压杆离檐口多远；斜 = 压杆东头比西头低几格；推 = 被风推着往右几格"""
    im = Image.new('RGBA', (GW, GH)); 点 = lambda x, yy, c, a=255: im.putpixel((x, yy), (*c, a)) if 0 <= x < GW and 0 <= yy < GH else None
    底 = lambda x: 檐(GWIDE / 2) + y + 斜 * (x / GWIDE - .5) * 2
    开 = min(max(y / GLONG, 0), 1); 卷 = round(1 + 3.4 * (1 - 开) ** .7)
    for x in range(GWIDE):
        g = 根[x]; a, b = 檐(x), 底(x)
        for yy in range(round(a), round(b) + 1):
            k = max(yy - a, 0) / GLONG; X = GL + x + round(推 * k ** 1.3 + (1 if g['歪'] and k > .5 else 0)); 深 = yy - a
            if g['缝'] and 深 % 13 not in (6, 7) and 深 > 3: 点(X, GT + yy, 光, 150 if 深 < 17 else 84); continue      # 缝里透天光
            if 深 > g['断'] and 深 < g['断'] + g['透']: 点(X, GT + yy, 光, 190 if 深 < 17 else 110); continue
            i = g['c'] + (1 if 深 < 5 else 0) + (1 if 深 % 13 == 8 else 0)
            if x and 根[x - 1]['缝'] and i > 0 and 深 > 5: i -= 1                       # 挨着缝的那根让光照亮了边
            点(X, GT + yy, 草色[min(i, 3)], 255)
            if 深 % 13 == 7: 点(X, GT + yy, (92, 54, 38) if x % 6 else (188, 140, 84))      # 编草的绳
    for x in range(-2, GWIDE + 2):                  # 卷着的那一捆，和底下的压杆
        X = GL + x + round(推); b = round(底(x))
        if 0 <= x < GWIDE:
            for j in range(-卷, 卷 + 1) if 卷 > 1 else (): 点(X, GT + b + j, 草色[min(max((j > -卷) + (j > 0) + (j > 卷 - 2) + (1 if 根[(x + j * 7) % GWIDE]['c'] > 1 and (x + j) % 3 else 0), 0), 3)])
            for j in range(根[x]['长'] if 卷 <= 1 else 0): 点(X, GT + b + 2 + j, 草色[2 + (j > 0)], 255)
        z = b + (卷 if 卷 > 1 else 0)
        点(X, GT + z, 杆[0] if x % 9 else 杆[1]); 点(X, GT + z + 1, 杆[1] if x % 9 else 杆[2])
        if x in (-2, GWIDE + 1): 点(X, GT + z, 杆[2]); 点(X, GT + z + 1, 杆[2])
    if 卷 > 1:
        for x in (6, 28):                          # 捆着的两道绳
            for j in range(-卷, 卷 + 1): 点(GL + x + round(推), GT + round(底(x)) + j, (92, 54, 38))
    return im
# ------------------------------------------------ 牛棚草檐的破洞，-822～-762。檐子背后是墙，太阳从破口照在墙上；大梁还在，草帘就挂在梁跟前
HOLE = (-828, 331)
def 破洞(墙):
    """墙 = 那一块现在的样子（74×80，左上角 HOLE），只拿来对颜色和留边"""
    im = Image.new('RGBA', (74, 80)); r = random.Random(4); 深, 椽, 椽亮 = (58, 24, 20), (92, 52, 36), (150, 94, 56)
    上 = lambda x: 3 + round(1.3 * math.sin(x * .5) + 1.1 * math.sin(x * 1.7 + 1)); 左, 右 = 7, 65
    for x in range(左 - 2, 右 + 2):
        边 = min(x - 左, 右 - x); u = 上(x) + max(0, 4 - 边) + (2 if 边 < 0 else 0)
        for y in range(u, 15):
            斜 = (x * .55 + y) % 27                     # 照进来的光斜着，一道亮一道暗
            c = (226, 158, 94) if 6 < 斜 < 17 and y > u + 1 else (190, 118, 70) if y > u else (112, 62, 42)
            if y > 12: c = (146, 86, 54)
            im.putpixel((x, y), (*c, 255))
    for x0 in (14, 27, 41, 54):                         # 光秃秃的椽子
        for y in range(上(x0) + 1, 16):
            for d in range(3): im.putpixel((x0 + d, y), (*(椽亮 if d == 0 else 椽 if d == 1 else 深), 255))
    for x in range(左 - 2, 右 + 2):                      # 断口上耷拉着的草
        if r.random() < .42 or min(x - 左, 右 - x) < 4:
            n = r.choice((2, 3, 3, 4, 6)) + max(0, 4 - min(x - 左, 右 - x)); u = 上(x) - 1
            for k in range(n): im.putpixel((max(0, min(73, x + (k // 3 if r.random() < .3 else 0))), u + k), (*草色[min(1 + k // 2, 3)], 255))
    for x in range(12, 60):                             # 漏下来的光：棚里斜斜一道，地上一小摊
        for y in range(27, 74):
            q = x + (y - 27) * .22 - 12
            if 0 <= q < 40 and int(q) % 13 > 3: im.putpixel((x, y), (255, 204, 130, 34 if int(q) % 13 < 11 else 18))
    return im
新草 = ((170, 124, 72), (148, 102, 60), (122, 80, 48), (94, 58, 36), (66, 38, 26))
def 补草():
    """五格：破着、塞上头一把、两把、三把、拍实了。只补东边半个（-796 往东），新草只比旧草亮一点点，别抢眼（12-25 打回压过一档）"""
    底 = 破洞(None); 出来 = []; 段 = ((0, 0), (47, 58), (39, 63), (34, 67), (32, 68))
    for k, (a, b) in enumerate(段):
        im = 底.copy(); r = random.Random(20)
        if k:
            for y in range(24, 80):                       # 补上的地方，漏下来的光就断了
                for x in range(74):
                    x上 = x + (y - 27) * .22
                    if a - 2 <= x上 <= b + 2 and im.getpixel((x, y))[3] in (34, 18): im.putpixel((x, y), (0, 0, 0, 0))
        根 = [(r.randint(32, 68), r.randint(1, 9), r.randint(9, 16), r.uniform(-.34, .34), r.random()) for _ in range(150)]; 根.sort(key=lambda q: q[1])
        for x0, y0, n, 斜, t in 根:
            if not a <= x0 <= b or k < 3 and t > .75: continue
            n = n + (3 if k < 4 and t < .2 else 0); 色 = 1 if t < .35 else 2 if t < .75 else 3
            for j in range(n):
                x, y = round(x0 + 斜 * j), y0 + j + (0 if k == 4 else round(2 * t))
                if not (0 <= x < 74 and y < 25): continue
                c = 色 + (1 if y > 15 else 0) - (1 if j < 2 and t < .5 else 0); im.putpixel((x, y), (*新草[max(0, min(4, c))], 255))
        if k == 4:                                         # 拍实了：横着勒一道绳
            for x in range(33, 68):
                y = 11 + round(math.sin(x * .5) * .6); im.putpixel((x, y), (94, 58, 40, 255)); im.putpixel((x, y - 1), (*新草[0 if x % 3 else 1], 255))
        出来.append(im)
    return 出来
def 全部():
    梯 = 梯子(); b = []; 西, 东边 = 放布(LONG), 放布(东['长'], 东['晚']); nb = len(西)
    帧 = [(w, e, w[2] * .35, k) for k, (w, e) in enumerate(zip(西, 东边))] + [((LONG, LONG, i * 1.25), (东['长'], 东['长'], i * 1.1), i * .5, 99) for i in range(-4, 5)]
    for w, e, 相, k in 帧:
        im = Image.new('RGBA', (W, H)); 布(im, *e, 相 + .4, 东['x'], 东['宽'], 东['长'], 东['钩'], 东条, False); 布(im, *w, 相); 搭(im, (k + 1) * 22)
        for x, y in 梯:
            if 0 <= x < W and 0 <= y < H: im.putpixel((x, y), (0, 0, 0, 0))
        b.append(im)
    c = [帘(y, a) for y, a, _ in 放帘()]; nc = len(c)
    c += [帘(GLONG, i * .3, i * .5) for i in range(-4, 5)]
    return b, nb, c, nc
def 拼(fs):
    w, h = fs[0].size; o = Image.new('RGBA', (w * COLS, h * ((len(fs) - 1) // COLS + 1)))
    for i, f in enumerate(fs): o.paste(f, (i % COLS * w, i // COLS * h))
    return o
if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); b, nb, c, nc = 全部()
    拼(b).save(out / '棚布.png'); 格 = 补草(); 顶 = Image.new('RGBA', (74 * len(格), 80)); [顶.paste(p, (i * 74, 0)) for i, p in enumerate(格)]; 顶.save(out / '牛棚草顶.png'); print('棚布 放', nb, '共', len(b), (W, H), '草帘 放', nc, '共', len(c), (GW, GH))
