"""坑壁梯顶通岔渠口的洞：原来只有 41 格宽、27 格高，她一站正好全挡住，像对着墙蹲下去。往外扩一圈（57×41），带一圈让水和身子磨圆的边沿。
出 云/art/sand_town/坑壁洞/洞沿_坑壁.png + 件.json（世界坐标，cliff 2）。水没停的时候另有一套 洞口水（中午、傍晚各八格）。走路的石台一格不动。
python3 -B 坑壁洞.py      在项目根跑，读游戏里 sand_tukeng 的 cliff"""
import importlib, json, random
from pathlib import Path
import numpy as np
from PIL import Image
出 = Path('云/art/sand_town/坑壁洞'); 出.mkdir(parents=True, exist_ok=True); X0, Y0, W, H = 3520, 508, 84, 56; H2 = 130      # H2：咬缝往下多管一截
崖 = np.array(Image.open('cloud_steam/art/newlook/areas/sand_tukeng/cliff.png').convert('RGBA'))[Y0 - 220:Y0 - 220 + H2, X0 - 3100:X0 - 3100 + W].astype(int)
地 = 560; 顶点 = [(3533, 561), (3532, 550), (3535, 539), (3540, 531), (3548, 524), (3557, 521), (3566, 520), (3575, 523), (3583, 530), (3588, 539), (3590, 550), (3589, 561)]
r = random.Random(5); a = np.zeros((H, W, 4), np.uint8)
def 半宽(y):                                                  # 这一行洞从哪列到哪列
    左 = [p for p in 顶点[:7]]; 右 = [p for p in 顶点[6:]]
    if y < 520: return None
    f = lambda L: np.interp(y, [p[1] for p in L], [p[0] for p in L])
    return f(左[::-1]) + 抖[y % 60], f(右) - 抖[(y * 7 + 3) % 60]
抖 = []; v = 0
for k in range(60): v = max(-1, min(1, v + r.choice((-1, 0, 0, 0, 1)))) if k % 2 else v; 抖.append(v)
洞 = np.zeros((H, W), bool)
for y in range(520, 地 + 1): L, R = 半宽(y); 洞[y - Y0, round(L) - X0:round(R) - X0 + 1] = True
旧洞 = (崖[:H, :, 0] < 46) & (崖[:H, :, 1] < 18); 旧洞[:, :3540 - X0] = False; 旧洞[:, 3581 - X0:] = False; 旧洞[:533 - Y0] = False; 旧洞[地 + 1 - Y0:] = False
def 距(m):                                                    # 每格离 m 有几格（城市距离，够用）
    d = np.where(m, 0, 99)
    for _ in range(8): d = np.minimum(d, 1 + np.minimum.reduce([np.roll(d, 1, 0), np.roll(d, -1, 0), np.roll(d, 1, 1), np.roll(d, -1, 1)]))
    return d
# 洞左边崖上有一道从上到下的直切缝（x=3544 上下），按行左右错开几格咬住，只在洞外头
缝错 = [round(3.2 * np.sin(y / 5.1) + 2.4 * np.sin(y / 2.3 + 1) + 1.6 * np.sin(y / 11. + 2)) for y in range(H2)]
def 咬缝(a, 崖, 台顶, 台底):
    for y in range(H2):
        行 = 崖[y, 3536 - X0:3553 - X0, :3].sum(-1); g = np.abs(np.diff(行)); k = int(g.argmax())
        if g[k] < 40 or 台顶 <= y + Y0 < 台底: continue
        c0 = 3537 - X0 + k; n = 缝错[y]
        for t in range(abs(n)):                                # n>0：左边的暗往右伸；n<0：右边的亮往左伸
            x, 来 = (c0 + t, c0 - 1 - t) if n > 0 else (c0 - 1 - t, c0 + t)
            if a[y, x, 3] == 0 and not (y < H and (洞[y, x] or 旧洞[y, x])) and 崖[y, x, 3]: a[y, x] = (*崖[y, 来, :3], 255)
def 画(崖, 晚):
    r = random.Random(6); a = np.zeros((H2, W, 4), np.uint8)
    外 = 距(洞); 内 = 距(~洞); 旧外 = 距(旧洞)
    暗 = np.array([1, 1, 1.]) if not 晚 else np.array([.78, .62, .60]); 黑 = tuple(int(q) for q in np.median(崖[:H][旧洞][:, :3], 0)); 沿宽 = lambda x, y: 3.2 + 1.5 * np.sin(x / 5.3 + 1) + 1.2 * np.sin(y / 4.1) + (1.3 if y > 540 else 0)
    for y in range(H):
        for x in range(W):
            wx, wy = x + X0, y + Y0
            if wy > 地: continue
            if 洞[y, x]:
                    k = 1.45 if 内[y, x] == 1 else 1.2 if 内[y, x] <= 3 + (wx % 7 == 2) else 1.; a[y, x] = (*(min(255, round(c * k)) for c in 黑), 255); continue
            d, w, 磨 = 外[y, x], 沿宽(wx, wy), False
            if d > w + 2 or not 崖[y, x, 3]: continue
            底 = 崖[y, x, :3]
            if 旧洞[y, x]: 底 = 崖[y, 3595 - X0, :3]
            左边 = wx < 3561; 低 = wy > 536; 上 = not 低 and wy < 530
            if d <= w:                                             # 边沿：贴着洞的一圈磨得又圆又亮，往外落回石头本来的颜色
                磨 = 低 and d <= 2 and (np.sin(wy / 3.7 + (0 if 左边 else 2)) > -.55)
                if d == 1: c = (188, 138, 104) if 磨 and not 左边 else (164, 112, 82) if 磨 else (118, 72, 56) if 上 else (138, 88, 66)
                elif 磨: c = (150, 98, 72)
                else: t = .55 if d <= w - 1 else .3; c = tuple(int(q * (1 - t) + z * t) for q, z in zip(底, np.array((132, 84, 64)) * 暗))
            else: c = tuple(int(q * (.80 if 左边 or 上 else .74)) for q in 底) if d <= w + 1 or r.random() < .4 else None     # 边沿外头一道浅沟，断断续续
            c = c if c is None or d > w else tuple(int(q * z) for q, z in zip(c, 暗)) if d == 1 or 磨 else c
            if c is not None and not (d > w and np.sin(wx / 4.3 + wy / 6.1) < -.45): a[y, x] = (*c, 255)
    for x, y, n in ((3538, 526, 5), (3585, 527, 6), (3570, 516, 4)):       # 三道裂，顺着扩开的边往外走
        for k in range(n): a[y - Y0 - k, x - X0 + (1 if x > 3561 else -1) * (k * 2 // 3)] = ((74, 34, 28, 255) if not 晚 else (34, 14, 14, 255))
    for x0, x1 in ((3546, 3553), (3568, 3576)):                    # 脚底下磨出来的两道亮槽，压在洞里最低那行，不动石台
        for x in range(x0, x1): a[地 - Y0, x - X0] = ((96, 52, 42, 255) if not 晚 else (62, 28, 26, 255))
    咬缝(a, 崖, 559, 571); return a
def 存(a, 名, over, 说, **更):
    ys, xs = np.nonzero(a[..., 3]); x0, y0, x1, y1 = (int(q) for q in (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); Image.fromarray(a[y0:y1, x0:x1]).save(出 / f'{名}.png'); 件.append(dict(名=名, at=[X0 + x0, Y0 + y0], size=[x1 - x0, y1 - y0], over=over, 说=说, **更)); print(名, 件[-1]['at'], 件[-1]['size'])
件 = []; 晚崖 = np.array(Image.open('cloud_steam/art/jing/新/晚/坡_坑底.png').convert('RGBA'))[Y0 - 220:Y0 - 220 + H2, X0 - 3100:X0 - 3100 + W].astype(int)
午 = 画(崖, False); 夜 = 画(晚崖, True); 漏 = (午[..., 3] > 0) & (夜[..., 3] == 0) & (晚崖[..., 3] > 0); 夜[漏] = np.concatenate([晚崖[..., :3], np.full((H2, W, 1), 255)], -1)[漏]      # 中午盖住的地方，傍晚都要有自己的颜色
存(午, '洞沿_坑壁', ['cliff', 2], '坑壁梯顶的洞扩大一圈，磨圆的边沿')
存(夜, '洞沿_坑壁_晚', ['cliff', 3], '同一圈边沿，傍晚的颜色', 晚=True, 装进="art/jing/新/晚/坡_洞沿_坑壁.png")
# 水没停的时候（闸板没抬）：水贴着洞底铺出来，漫过一道高低不平的石沿，从三个缺口往下淌；石台藏在石沿后头。八格循环，换掉原来的 洞口水.png（大小、位置、格数一样）
SX, SY, SW, SH = 3526, 522, 72, 74; 缺 = [(3549, 3563, 596, 1), (3571, 3577, 584, 2), (3540, 3542, 577, 3)]      # 左、右、淌到哪、种子
阶 = Image.open('云/art/sand_town/地上地下/石棱_坑壁梯.png').convert('RGBA'); 阶层 = np.zeros((SH, SW), bool); 阶层[570 - SY:, 3546 - SX:3546 - SX + 25] = (np.array(阶)[..., 3] > 0)[:SH - (570 - SY)]
rr = np.random.RandomState(8); 滴 = rr.rand(16, SW); 列调 = rr.rand(SW); 列错 = rr.randint(0, 16, SW); 列亮 = np.where(rr.rand(SW) < .34, rr.randint(4, 9, SW), 0); 石界 = [3529, 3540, 3542, 3549, 3563, 3571, 3577, 3587, 3596]; 石高 = [560, 562, 559, 562, 558, 562, 559, 561]      # 沿上一块块石头，每块顶多高
def 沿顶(x): k = max(i for i, g in enumerate(石界[:-1]) if x >= g); return 石高[k] + (1 if x == 石界[k] or x == 石界[k + 1] - 1 else 0)
def 水图(崖, 晚):
    亮, 中, 深, 沿亮, 沿中 = ((222, 204, 178), (134, 106, 96), (88, 60, 58), (164, 110, 80), (120, 68, 52)) if not 晚 else ((206, 134, 88), (108, 68, 52), (62, 32, 30), (150, 74, 44), (84, 40, 32)); O = np.zeros((SH, SW * 8, 4), np.uint8)
    黑 = np.median(崖[:H][旧洞][:, :3], 0)
    for f in range(8):
        for x in range(SX, SX + SW):
            顶 = 沿顶(x) if 石界[0] <= x < 石界[-1] else 999; 洞底 = 548 < 560 and 洞[555 - Y0, x - X0] if X0 <= x < X0 + W else False
            缺口 = next((q for q in 缺 if q[0] <= x < q[1]), None)
            for y in range(SY, SY + SH):
                if 阶层[y - SY, x - SX]: continue
                c = None; 里 = y < H + Y0 and 洞[y - Y0, x - X0]
                if 里 or (洞底 and y > 地 and y < 顶):                   # 洞底铺着的那层水：前头亮，越往里越暗
                    面 = 554 + round(1.2 * np.sin(x / 9. + 1) + .8 * np.sin(x / 3.7))
                    if y >= 面 and y < 顶:
                        深浅 = (y - 面) / max(1, 顶 - 面); c = 黑 * (1 - .75 * 深浅 - .15) + np.array(深) * (.75 * 深浅 + .15); 波 = np.sin((x + (y % 3) * 11) / 4.6 + f * np.pi / 4 + y * 1.7)
                        if 波 > .80 and y > 面: c = np.array(中)
                        if 波 > .96 and y > 面 + 2 and 缺口: c = np.array(亮)
                    elif y == 面 - 1 and False: c = 黑
                if c is None and y >= 顶 and 顶 < 900:
                    落 = False
                    if 缺口:                                         # 往下淌的
                        a0, a1, 底, sd = 缺口; t = (y - 顶) / (底 - 顶); 心 = (a0 + a1 - 1) / 2 + 1.2 * np.sin(y / 6. + sd); 半 = (a1 - a0) / 2 * (1 - .55 * t ** 1.4) + .5 * np.sin(y / 2.7 + sd * 2)
                        列底 = 底 - (abs(x - 心) * 1.6 + 7 * 滴[3, (x * 5) % SW])
                        if abs(x + .5 - 心) <= 半 + .3 and y < 列底:
                            落 = True; 底调 = 列调[x - SX]; 段 = (y - 2 * f + 列错[x - SX]) % 16      # 每一列自己的深浅，亮的一小段顺着列往下跑
                            c = np.array(亮 if 段 < 列亮[x - SX] else 中 if 底调 > .45 or 段 > 12 else 深)
                            if t > .5 and (段 + 3) % 16 < (t - .5) * 22: c = None; 落 = False       # 越往下越断，散成一截一截
                    if not 落 and y < 570:                            # 石沿：一块块石头，顶上一线亮，底下压暗；藏住后头的石台
                        k = max(i for i, g in enumerate(石界[:-1]) if x >= g); 深处 = y - 顶; 底色 = 崖[min(H2 - 1, 574 + (y * 3 + 石界[k]) % 9 - Y0), x - X0, :3].astype(float)
                        宽 = 石界[k + 1] - 石界[k]; 厚 = 7 if 宽 > 8 else 5
                        c = 底色 if 缺口 else np.array(沿亮) if 深处 == 0 else np.array(沿中) * (1.12 if 深处 <= 2 and (x - 石界[k]) < 宽 * .6 else 1) if 深处 < 厚 - 2 else np.array(沿中) * .78 if 深处 < 厚 else 底色 * (.62 if 深处 < 厚 + 2 and (x + k) % 5 else .9)
                        if not 缺口 and x == 石界[k + 1] - 1 and 0 < 深处 < 厚: c = np.array(沿中) * .66
                    elif not 落 and 缺口 is None:                    # 淌湿的石头
                        近 = min(abs(x - q[0]) if x < q[0] else abs(x - q[1] + 1) for q in 缺 if y < q[2] - 6) if any(y < q[2] - 6 for q in 缺) else 9
                        if 近 <= 1 + 滴[y % 16, 9] * 2: c = 崖[y - Y0, x - X0, :3] * .74
                    elif not 落: c = 崖[y - Y0, x - X0, :3] * .74 if y < 缺口[2] - 3 else None
                if c is not None: O[y - SY, f * SW + x - SX] = (*np.clip(c, 0, 255).astype(int), 255)
    return O
for 名, q, 晚, 更 in (('洞口水', 崖, False, {}), ('洞口水_晚', 晚崖, True, dict(晚=True, 装进='art/jing/新/晚/坡_洞口水.png'))):
    Image.fromarray(水图(q, 晚)).save(出 / f'{名}.png'); 件.append(dict(名=名, at=[SX, SY], size=[SW, SH], over=['cliff', 4 if 晚 else 3], 说='水没停的时候：洞底铺着的水、石沿、往下淌的三股' + ('，傍晚的颜色' if 晚 else '；换掉原来的 洞口水，over 从 cliff 1 改成 cliff 3'), 格=8, 除非='wet_wall', **更))
(出 / '件.json').write_text(json.dumps(件, ensure_ascii=False, indent=1))
