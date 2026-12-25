"""赶集客栈房顶那只窝，里头露着的半只布包。三行：露半只、出来一截、没有。布包是赶集路桥上那只（tether/布包.png），窝是 nest/窝_三_前.png。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/后半段/窝里的布包.py 出到哪个文件夹
窝里的布包.png：一格 72×60，左上角 = 窝图左上角 (-8, -30)。10 格一行：0 停着；1～6 打呼时草抖，循环；7～9 从这一行拽到下一行。画在 窝_三_前 上面，跟窝乘一样的光。
窝里的布包_手.png：压在布包前头的近处那只手，三格 80×72：够着、拽了一截、整只拽出来，从 hero.png 端碗那行第 11、10、0 格抠。"""
import math, random, sys
from pathlib import Path
from PIL import Image
W, H, OX, OY = 72, 60, 8, 30
包 = Image.open('art/newlook/tether/布包.png').convert('RGBA').crop((0, 0, 64, 64)); 包 = 包.crop(包.getbbox()); 前 = Image.open('art/newlook/nest/窝_三_前.png').convert('RGBA')
草 = ((66, 34, 28), (98, 52, 34), (134, 80, 44), (168, 108, 58), (196, 138, 78))
顶 = lambda x: next((y for y in range(34) if 前.getpixel((max(0, min(83, x)), y))[3] > 127), 9)
# 布包底边正中在窝图里哪儿、歪几度、包口那只角往她那边扯长几格。她站在 8536，手够到 8565、8560、8556，窝图里就是 35、30、26
行 = [(36, 21, 6, 0), (28, 14, -14, 3)]; 走 = (19, 12, -26, 5)
def 转(im, 度, 压=1., 扯=0):
    """放大四倍再转，取多的那个颜色，不糊；扯 = 左上那只角往左上拉长"""
    w, h = im.size; k = 4; b = im.resize((w * k, round(h * k * 压)), 0); r = math.radians(度); c, s = math.cos(r), math.sin(r); S = 60; o = Image.new('RGBA', (S, S)); px = b.load(); bw, bh = b.size
    for y in range(S):
        for x in range(S):
            票 = {}
            for j in (.125, .375, .625, .875):
                for i in (.125, .375, .625, .875):
                    u, v = x + i - S / 2, y + j - S + 4; a = u * c - v * s; d = u * s + v * c
                    if 扯 and d < -h * .55 and a < 0: t = min(1, (-d - h * .55) / (h * .45)); a += 扯 * t * .9; d += 扯 * t * .25
                    p, q = int((a + w / 2) * k), int(d * k + bh); z = px[p, q] if 0 <= p < bw and 0 <= q < bh else (0, 0, 0, 0); z = z if z[3] > 127 else (0, 0, 0, 0); 票[z] = 票.get(z, 0) + 1
            m = max(票, key=票.get); o.putpixel((x, y), m)
    return o
混 = lambda a, b, k: tuple(p + (q - p) * k for p, q in zip(a, b))
def 格(态, 抖=0, 压=1., 飞=0, 坑=0.):
    """态 = 布包在哪，None = 没有；抖 = 第几格，0 停；飞 = 扯松的草甩到哪了；坑 = 窝沿塌下去几成"""
    im = Image.new('RGBA', (W, H)); r = random.Random(5)
    def 点(x, y, c):
        if 0 <= x < W and 0 <= y < H: im.putpixel((int(x), int(y)), (*c, 255))
    if 坑:                                               # 原来压着布包的地方塌下去一块，草茬翻着
        for i, xx in enumerate(range(22, 48)):
            深 = round((4.2 * math.sin(math.pi * i / 25) + (i * 7 % 3) * .5) * 坑)
            for d in range(深): 点(xx + OX, 顶(xx) + OY + d, 草[0] if d < 深 - 1 else 草[1])
    if 态:
        x, y, 度, 扯 = 态; p = 转(包, 度, 压, 扯); im.alpha_composite(p, (0, 0), (max(0, 30 - OX - round(x)), max(0, 56 - OY - round(y)))) if OX + round(x) < 30 or OY + round(y) < 56 else im.alpha_composite(p, (OX + round(x) - 30, OY + round(y) - 56))
        q = im.copy()
        for xx in range(84):                             # 窝沿压着底下那截；紧挨着布包的那一圈草压暗
            if not 0 <= xx + OX < W: continue
            t = 顶(xx) + (xx * 5 % 3 == 0)
            for yy in range(t, 34):
                X, Y = xx + OX, yy + OY; c = 前.getpixel((xx, yy))
                if Y >= H or c[3] < 128: continue
                if im.getpixel((X, Y))[3]: q.putpixel((X, Y), (*(草[0] if yy < t + 1 else 草[1] if yy < t + 2 and xx % 2 else c[:3]), 255))
        im = q
    中 = 态[0] if 态 else 35
    for i in range(16):                                  # 窝边的草，根在窝沿上，梢甩得多。挡在布包前头的几根短
        x0 = 14 + i * 2.6 + r.uniform(-.8, .8); n = r.randint(5, 9); 歪 = r.uniform(-.5, .5) + (.35 if x0 > 中 else -.35); c = 草[r.choice((2, 2, 3, 3, 4))]
        if 态 and abs(x0 - 中) < 12:
            if i % 3: continue
            n = 3
        a = .5 * math.sin(math.tau * 抖 / 6 + i * 1.7) * (.6 + .4 * (i % 3)) if 抖 else 0
        for k in range(-2, n):
            u = max(k, 0) / n; 点(x0 + OX + round((歪 + a * 1.6) * u * u * n * .9), 顶(round(x0)) + OY + 1 - k, c if k < n - 2 else 草[4] if c != 草[2] else 草[3])
    for i in range(5 if 飞 else 0):                      # 扯松的草往外掉
        x = 中 - 6 + i * 5 - (6 + i * 2) * 飞; y = 8 - 13 * 飞 * (1 - .1 * i) + 24 * 飞 * 飞
        for k in range(3): 点(OX + x + k, OY + y + (k * (1 if i % 2 else -1)) // 2, 草[3 if i % 2 else 2])
    return im
def 出():
    s = Image.new('RGBA', (W * 10, H * 3))
    for r in range(3):
        态 = 行[r] if r < 2 else None; 坑 = (0, .5, 1)[r]
        for i in range(7): s.paste(格(态, i, 坑=坑), (i * W, r * H))
        if r == 2: continue
        下 = 行[1] if r == 0 else 走
        for j, (k, 压, 飞) in enumerate(((.12, 1.06, 0), (.62, 1.1, .3), (1.12, .95, .75))): s.paste(格(混(态, 下, k), 3 + j, 压, 飞, 坑 + .5 * min(k, 1)), ((7 + j) * W, r * H))
    return s
def 手():
    主 = Image.open('art/hero/hero.png').convert('RGBA'); s = Image.new('RGBA', (240, 72))
    for i, 列 in enumerate((11, 10, 0)):
        c = 主.crop((列 * 80, 764, 列 * 80 + 80, 836)); bx, by = ((67, 47), (62, 48), (58, 48))[i]
        for y in range(by - 4, by + 9):
            for x in range(bx - 16, bx):
                if c.getpixel((x, y))[3] > 127 and y > by - 4 + max(0, x - bx + 4) * 2: s.putpixel((i * 80 + x, y), c.getpixel((x, y)))
    return s
if __name__ == '__main__':
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); 出().save(o / '窝里的布包.png'); 手().save(o / '窝里的布包_手.png'); print('窝里的布包', W * 10, H * 3)
