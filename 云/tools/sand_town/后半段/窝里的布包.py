"""赶集客栈房顶那只窝，窝沿上露着的半只布包。没拽、拽一下、拽两下、拽走了四行。布包是赶集路桥上那只（tether/布包.png），窝是 nest/窝_三_前.png。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/后半段/窝里的布包.py 出到哪个文件夹
出 窝里的布包.png：一格 72×56，左上角 = 窝图左上角 (-24, -26)。10 格一行：0 停着；1～6 打呼时草抖，循环；7～9 从这一行拽到下一行。画在 窝_三_前 上面，跟窝乘一样的光。"""
import math, random, sys
from pathlib import Path
from PIL import Image
W, H, OX, OY = 72, 56, 24, 26
包 = Image.open('art/newlook/tether/布包.png').convert('RGBA').crop((0, 0, 64, 64)); 包 = 包.crop(包.getbbox()); 前 = Image.open('art/newlook/nest/窝_三_前.png').convert('RGBA')
草 = ((66, 34, 28), (98, 52, 34), (134, 80, 44), (168, 108, 58), (196, 138, 78))
# 每一行：布包底边正中在窝图里哪儿、歪几度、窝沿压着它的地方从第几列起（左边已经翻出来了）、包口那只角往她那边扯长几格
行 = [(18, 25, 8, -99, 0), (13, 20, -8, 3, 2), (6, 16, -26, 17, 5)]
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
def 混(a, b, k): return tuple(p + (q - p) * k if p > -90 else (-99 if k < .35 else q * k + (1 - k) * -3) for p, q in zip(a, b))
def 格(态, 抖=0, 压=1., 飞=0):
    """态 = 行里那样五个数，或者 None（拽走了）；抖 = 第几格，0 停；飞 = 拽松的那几根草甩到哪了"""
    im = Image.new('RGBA', (W, H)); r = random.Random(5); 点 = lambda x, y, c: im.putpixel((int(x), int(y)), (*c, 255)) if 0 <= x < W and 0 <= y < H else None
    if 态:
        x, y, 度, 切, 扯 = 态; p = 转(包, 度, 压, 扯); im.alpha_composite(p.crop((0, 0, 60, 60)).crop((max(0, 30 - OX - round(x)), max(0, 56 - OY - round(y)), 60, 60)), (max(0, OX + round(x) - 30), max(0, OY + round(y) - 56)))
        for yy in range(前.height):                       # 窝沿压着没拽出来的那截
            for xx in range(0, 40):
                c = 前.getpixel((xx, yy)); X, Y = xx + OX, yy + OY
                if c[3] < 128 or not (0 <= X < W and 0 <= Y < H) or not im.getpixel((X, Y))[3]: continue
                if xx > 切 + 1.6 * math.sin(yy * 1.9) + (yy % 3 == 0): 点(X, Y, c[:3])
                elif xx > 切 - 3 and (xx * 5 + yy * 3) % 7 == 0: 点(X, Y, c[:3])      # 还勾着几根
        for yy in range(H):                              # 窝沿外头，没翻出来的那几格不露
            for xx in range(OX + (3 if 切 < 5 else -99 if 切 > 10 else 0)):
                if yy > OY + 8 + (OX + 3 - xx) * .2 and im.getpixel((xx, yy))[3]: im.putpixel((xx, yy), (0, 0, 0, 0))
        for xx in range(40 if 切 < 10 else 0):            # 窝底下那条斜边外头也不露
            底 = max((y for y in range(34) if 前.getpixel((xx, y))[3] > 127), default=99)
            for yy in range(OY + 底 + 1, H): im.putpixel((xx + OX, yy), (0, 0, 0, 0)) if xx + OX < W else None
        q = im.copy()
        for yy in range(1, H - 1):                       # 布包压在草上的那道影子
            for xx in range(1, W - 1):
                if im.getpixel((xx, yy))[3] or not (0 <= xx - OX < 84 and 0 <= yy - OY < 34) or 前.getpixel((xx - OX, yy - OY))[3] < 128: continue
                if im.getpixel((xx, yy - 1))[3] or im.getpixel((xx - 1, yy))[3] and yy % 2: q.putpixel((xx, yy), (*草[0], 255))
        im = q
    else:                                                # 空了：沿上塌下去一块，草茬翻着
        for i, xx in enumerate(range(3, 27)):
            深 = round(3.2 * math.sin(math.pi * i / 23) + (i * 7 % 3) * .5)
            for d in range(深):
                顶 = next((y for y in range(34) if 前.getpixel((xx, y))[3] > 127), 9); 点(xx + OX, 顶 + OY + d, 草[0] if d < 深 - 1 else 草[1])
    # 窝边的草：打呼的时候一根根抖。根在窝沿上，梢甩得多
    中 = 态[0] if 态 else 14
    for i in range(17):
        x0 = 4 + i * 2.1 + r.uniform(-.8, .8); 顶 = next((y for y in range(34) if 前.getpixel((max(0, min(83, round(x0))), y))[3] > 127), 9); n = r.randint(4, 9); 歪 = r.uniform(-.55, .55) - (.35 if x0 < 中 else -.2); c = 草[r.choice((2, 2, 3, 3, 4))]
        if 态 and 态[3] > -90 and x0 < 态[3] - 1 and i % 3: continue          # 包已经压到外头来了，底下的草给压住
        a = .34 * math.sin(math.tau * 抖 / 6 + i * 1.7) * (.6 + .4 * (i % 3)) if 抖 else 0
        for k in range(-2, n):
            u = max(k, 0) / n; 点(x0 + OX + round((歪 + a * 1.6) * u * u * n * .9), 顶 + OY + 1 - k, c if k < n - 2 else 草[4] if c != 草[2] else 草[3])
    for i in range(5 if 飞 else 0):                      # 扯松的草往外掉
        u = 飞; x = 中 - 6 + i * 5 - (6 + i * 2) * u; y = 8 - 13 * u * (1 - .1 * i) + 24 * u * u
        for k in range(3): 点(OX + x + k, OY + y + (k * (1 if i % 2 else -1)) // 2, 草[3 if i % 2 else 2])
    return im
def 出():
    s = Image.new('RGBA', (W * 10, H * 4))
    for r in range(4):
        态 = 行[r] if r < 3 else None
        for i in range(7): s.paste(格(态, i), (i * W, r * H))
        if r == 3: continue
        下 = 行[r + 1] if r < 2 else (-9, 4, -38, 60, 7)      # 最后一下：整只出来，离了窝，交到她手里
        for j, (k, 压, 飞) in enumerate(((.12, 1.06, 0), (.62, 1.1, .3), (1.12, .95, .75))): s.paste(格(混(态, 下, min(k, 1.12)), 3 + j, 压, 飞), ((7 + j) * W, r * H))
    return s
if __name__ == '__main__':
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); 出().save(o / '窝里的布包.png'); print('窝里的布包', W * 10, H * 4)
