"""水窖里的冰砖（sand-things）：三块窖冰码着，芯子发白、边上透亮，角化圆了，垫着草。一直在化：水从上头那块的角上滴，顺着台沿流进水里，冷气贴着地往两边淌。
  python3 -B 冰砖.py 看 → 草稿，拼在水窖那一屏上（先要有 冰_前.png）   |  交 → art/sand_town/大秤_小件/冰砖/
窖里的冰砖.png 40×30，和旧图一样大、四边贴到的地方一样（它能变能躲）。冰砖_化水冷气.png 16 格横排，每格 0.1 秒一圈 1.6 秒，头尾接得上。"""
import sys, math, json; from pathlib import Path; import numpy as np; from PIL import Image
G = Path(__file__).resolve().parents[4]; 存 = G / '云/art/sand_town/大秤_小件/冰砖'; 试 = Path('/private/tmp/claude-501/s/328603083960/scratchpad/秤')
冰在, 气在, 宽, 高, N = (8070, 1157), (8014, 1138), 150, 66, 16      # 镇坐标
R = np.random.RandomState(30)
def 噪(w, h, sx, sy, r=R):
    gx, gy = int(w / sx) + 3, int(h / sy) + 3; g = r.rand(gy, gx); y, x = np.mgrid[:h, :w]; u, v = x / sx, y / sy; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
色 = np.array([(38, 50, 48), (58, 78, 73), (84, 110, 101), (116, 144, 130), (152, 176, 157), (190, 206, 183), (226, 230, 204)], float) * [.80, .80, .80]      # 深 → 亮，青里带一点黄，不蓝。整块压过半档，不抢旁边那束光
墙 = np.array((92, 50, 36), float)
def 冰():
    a = np.zeros((30, 40, 4)); Y, X = np.mgrid[:30, :40].astype(float); 纹 = 噪(40, 30, 3.1, 9.); 团 = 噪(40, 30, 6, 5)
    def 块(x0, y0, x1, y1, 圆, 亮, 裂):
        dx = np.minimum(X - x0, x1 - X); dy = np.minimum(Y - y0, y1 - Y); m = (dx >= 0) & (dy >= 0) & (dx + dy >= 圆 - 1 + (X > (x0 + x1) / 2) * 1); d = np.minimum(np.minimum(dx, dy), (dx + dy - 圆 + 1) * .7)
        芯 = np.clip((d - 2.2) / 2.2, 0, 1); v = 2.0 + 芯 * (1.5 + 1.5 * (纹 - .5) + 1.6 * (团 - .5)) + 亮 - .9 * (Y - y0) / (y1 - y0) - .5 * (X - x0) / (x1 - x0)      # 芯子里一丝一丝的白，往下、往右沉
        for (ax, ay, bx, by) in 裂:      # 里头裂开的面：一条亮线，底下一片发亮
            n = max(abs(bx - ax), abs(by - ay)); [v.__setitem__((int(round(ay + (by - ay) * k / n)), int(round(ax + (bx - ax) * k / n))), 5.2) for k in range(n + 1)]; 片 = m & ((X - ax) * (by - ay) - (Y - ay) * (bx - ax) > 0) & (X < max(ax, bx) + 3) & (Y > ay) & (Y < by) & (np.abs((X - ax) - (Y - ay) * (bx - ax) / (by - ay)) < 4); v[片] += .8
        上 = m & ~np.roll(m, 1, 0); 左 = m & ~np.roll(m, 1, 1); 右 = m & ~np.roll(m, -1, 1); 下 = m & ~np.roll(m, -1, 0); v[下] = .6; v[右] = 1.0; v[左] = 2.6; v[左 & (Y < y0 + (y1 - y0) * .45)] = 4.3; v[上] = 5.4; v[上 & (X > x0 + (x1 - x0) * .55)] = 3.6; v[上 & (团 < .33)] = 3.; 内 = m & np.roll(上, 1, 0) & ~上; v[内] = np.minimum(v[内], 2.2)      # 顶上一线亮，紧挨着是透的一线
        q = 色[np.clip(np.round(v), 0, 6).astype(int)]; 透 = (np.clip(1 - 芯, 0, 1) * .38)[..., None] * (~(上 | 左))[..., None]; q = q * (1 - 透) + 墙 * 透; a[m, :3] = q[m]; a[m, 3] = 255
    块(0, 15, 20, 29, 1, .1, [(5, 17, 9, 27)]); 块(21, 14, 39, 29, 2, -.5, [(35, 20, 27, 27)])
    草 = [(116, 88, 48), (150, 116, 66), (84, 60, 36)]
    for x in range(1, 39):      # 两层中间垫的草
        for y in range(13, 13 + 1 + (R.rand() < .7) + (R.rand() < .25)): a[y + (x > 20) * 0, x] = (*草[R.randint(3)], 255)
    块(5, 2, 32, 13, 2, .55, [(21, 4, 26, 12)])
    for x, y, n, s in ((8, 0, 9, 0), (12, 0, 7, 1), (15, 1, 9, 0), (20, 0, 7, 1), (6, 1, 4, 1), (24, 1, 5, 0)):      # 顶上搭的一把草，有几根耷拉下来
        for k in range(n): a[min(29, y + (k * s) // 3), x + k] = (*草[(k + s) % 2], 255)
    for x, n in ((9, 5), (13, 3), (20, 6), (21, 3), (27, 4)):
        for k in range(n): a[1 + k, x + (k > 3)] = (*草[1 if k < n - 1 else 0], 255)
    for x, y in ((3, 14), (4, 15), (35, 14), (36, 15), (37, 15), (18, 15), (22, 15)): a[y, x] = (*草[0], 255)
    return a.astype(np.uint8)
气图 = [噪(宽 * 2, 高, 9, 3.2, np.random.RandomState(7 + i)) for i in range(2)]
def 流(i, X, Y, 速):
    """一圈接得上的流动：同一片雾走两份，一份淡出的时候另一份淡进"""
    o = 0; 
    for s in (0., .5):
        k = (i / N + s) % 1.; w = 1 - abs(2 * k - 1); g = 气图[int(s * 2)]; u = np.abs(X - 76) - k * 速 + 40; v = np.clip(Y + k * 2, 0, 高 - 1.01); x0 = np.clip(u, 0, 宽 * 2 - 2).astype(int); o = o + w * g[v.astype(int), x0]
    return o
def 气(i):
    a = np.zeros((高, 宽, 4), np.uint8); Y, X = np.mgrid[:高, :宽].astype(float); ox, oy = 冰在[0] - 气在[0], 冰在[1] - 气在[1]; 地 = oy + 30
    def 点(x, y, c, t=255):
        if 0 <= x < 宽 and 0 <= y < 高: a[int(y), int(x)] = (*c, t)
    # 台上的一摊水，从冰底下漫到台沿，顺着沿流下去
    for x in range(ox - 9, ox + 50):
        边 = min(x - ox + 9, ox + 49 - x); 
        if 边 < 3 and x % 3 == 0: continue
        点(x, 地, (162, 172, 146) if math.sin(x * .42) + math.sin(x * .23 + 2 * math.pi * i / N) > .95 else (70, 62, 50), 235); 边 > 8 and x % 13 > 3 and 点(x, 地 + 1, (52, 44, 38), 170)
    for x, 相 in ((ox + 7, 0), (ox + 33, 9)):      # 台沿流下去的两道，亮的一截往下走
        for y in range(地 + 1, 地 + 7): k = (y - i * .75 + 相) % 6; 点(x, y, (196, 206, 178) if k < 1.5 else (92, 108, 94), 230)
        r = ((i + 相) % N) / N * 6; k = 1 - r / 6; [点(x + s * round(r) + e * s, 地 + 8, (120, 144, 118), int(230 * k)) for s in (-1, 1) for e in (0, 1)]
    # 上头那块两只角上滴的水：攒着、掉、溅开
    for x, 起, 落, 相 in ((ox + 4, oy + 12, oy + 15, 0), (ox + 33, oy + 11, oy + 14, 7)):
        k = (i + 相) % N; c = (226, 230, 204)
        if k < 9: 点(x, 起, c, 120 + 15 * k); k > 5 and 点(x, 起 + 1, c)
        elif k < 11: 点(x, min(落 - 1, 起 + 1 + (k - 9) * 2), c)
        elif k < 13: 点(x - 1 - (k - 11), 落 - 1 - (k == 11), c, 200); 点(x + 1 + (k - 11), 落 - 1 - (k == 11), c, 200)
    # 冷气：从冰上滑下来，贴着地往两边淌，越远越薄，过了台沿往水面上沉
    离 = np.maximum(np.abs(X - ox - 19.5) - 19, 0); 顶 = 地 - 8 * np.exp(-离 / 11) - 3 - 4.5 * (流(i, X, Y * 0, 34) - .5); 贴地 = np.clip((Y - 顶) / 4, 0, 1) * np.clip((地 + 5 - Y) / 5, 0, 1); 远 = np.clip(1 - 离 / 50, 0, 1) ** 1.2
    浓 = 流(i, X, Y, 34) * 贴地 * 远 * 1.45
    沿冰 = np.exp(-((np.abs(X - ox - 19.5) - 20) / 3.) ** 2) * np.clip((Y - oy - 3) / 8, 0, 1) * (Y < 地); 浓 += .38 * 沿冰 * 流(i, X, Y * 1.0, 10)
    档 = np.select([浓 > .74, 浓 > .54, 浓 > .36], [80, 52, 27], 0); 白 = np.array((196, 212, 194)); 有 = 档 > 0; t = 档[有][:, None] / 255.; 底 = a[有].astype(float); A = 底[:, 3:] / 255.; 出 = t + A * (1 - t)
    a[有, :3] = ((白 * t + 底[:, :3] * A * (1 - t)) / 出); a[有, 3] = (出 * 255)[:, 0]
    return a
def 屏(底, 块, i):
    o = 底.convert('RGBA'); o.alpha_composite(Image.fromarray(石(i)), (石在[0] - 7700, 石在[1] - 981)); 块 is not None and o.alpha_composite(Image.fromarray(块), (冰在[0] - 7700, 冰在[1] - 981)); o.alpha_composite(Image.fromarray(气(i)), (气在[0] - 7700, 气在[1] - 981)); return o.convert('RGB')
# ---------------------------------------------------------------- 冰砖底下那几块石头
石在, 石宽, 石高 = (8054, 1171), 84, 60
石色 = np.array([(45, 19, 14), (56, 26, 23), (68, 35, 29), (81, 45, 37), (99, 61, 48), (117, 77, 59), (134, 94, 70)], float)      # 柱子和石沿上现有的颜色
def 石头(a, cx, cy, rx, ry, 底, seed, 埋=0):
    """一块凿不圆的石头：许多个平面围出来的，一面一个亮度，光从左上那口井来。底 = 到哪一行为止。返回它占的格"""
    r = np.random.RandomState(seed); Y, X = np.mgrid[:石高, :石宽].astype(float); u, v = (X - cx) / rx, (Y - cy) / ry; Z = np.full(u.shape, 9.); 面 = np.zeros(u.shape, int); 亮 = []
    for i in range(26):
        n = r.normal(size=3); n[2] = abs(n[2]) + .15; n /= np.linalg.norm(n); d = r.uniform(.84, 1.0); z = (d - n[0] * u - n[1] * v) / n[2]; m = z < Z; Z[m] = z[m]; 面[m] = i; 亮.append(np.dot(n, (-.62, -.70, .36)))
    占 = (Z > 0) & (Y <= 底); q = 2.35 + 2.5 * np.array(亮)[面] + (噪(石宽, 石高, 5, 2.2, r) - .5) * 1.5 - .05 * (Y - cy) * (Y > cy)
    顶 = 占 & ~np.roll(占, 1, 0); q[顶 & (X < cx + rx * .35)] += 1.2; 缝 = 占 & (np.roll(面, 1, 0) != 面) & (噪(石宽, 石高, 4, 4, r) > .62); q[缝] -= 1.1
    a[占, :3] = 石色[np.clip(np.round(q), 0, 6).astype(int)][占]; a[占, 3] = 255; return 占
def 石(i):
    a = np.zeros((石高, 石宽, 4)); m = np.array(Image.open(G / 'cloud_steam/art/newlook/areas/sand_ji_x3/main.png').convert('RGB')).astype(float); x0, y0 = 石在[0] - 7695, 石在[1] - 420; 底 = m[y0:y0 + 石高, x0:x0 + 石宽].copy(); Y, X = np.mgrid[:石高, :石宽]
    红 = 底[..., 0] > 底[..., 1] + 6; 水面 = (Y > 23) & (Y < 55); 旧 = 水面 & 红
    for y in range(石高):      # 旧石头抹成水：每一行从旁边的水照着翻过来
        好 = np.where(~旧[y])[0]
        for x in np.where(旧[y])[0]: k = 好[np.argmin(np.abs(好 - x))]; 底[y, x] = 底[y, 好[np.argmin(np.abs(好 - (2 * k - x)))]]
    a[旧, :3] = 底[旧]; a[旧, 3] = 255; t = 2 * math.pi * i / N
    石头(a, 13, 13, 11, 13, 16 - 1, 5)      # 台上靠着冰的那块
    for cx, cy, rx, ry, 线, seed in ((29, 40, 20, 15.5, 41, 11), (61, 46, 13, 9.5, 47, 4)):
        b = np.zeros_like(a); 占 = 石头(b, cx, cy, rx, ry, 线, seed); a[占] = b[占]; xs = np.where(占[线])[0]; l, rr = xs.min(), xs.max()
        for y in range(线 + 1, min(线 + 13, 55)):      # 倒影：压扁了翻下来，一行一行左右晃，越往下越淡
            k = y - 线; 源 = int(线 - k * 1.45); 挪 = int(round((.5 + k * .13) * math.sin(t + k * 1.15)))
            for x in range(l - 3, rr + 4):
                if 0 <= x - 挪 < 石宽 and 源 >= 0 and 占[源, x - 挪] and (k + (x // 5)) % 5 != 4: w = .60 * (1 - k / 14); a[y, x, :3] = 底[y, x] * (1 - w) + b[源, x - 挪, :3] * np.array((.62, .68, .52)) * w; a[y, x, 3] = 255
        for x in range(l, rr + 1):      # 水线：湿的一圈深色，高低不齐；紧贴着水一道断断续续的亮
            湿 = 3 + int(round(1.2 * math.sin(x * .7) + .8 * math.sin(x * .31 + 1)))
            for y in range(线 - 湿, 线 + 1):
                if 占[y, x]: a[y, x, :3] = a[y, x, :3] * (.58 if y > 线 - 湿 else .74) + np.array((2, 7, 2))
            亮_ = math.sin(x * .55 + t) + math.sin(x * .24 - t + cx); a[线 + 1, x] = (*((104, 104, 66) if 亮_ > .7 else (60, 66, 40) if 亮_ > -.6 else (22, 28, 15)), 255)
        for 边, 向 in ((l - 1, -1), (rr + 1, 1)):      # 一圈细波往外推
            for q in (0, .5): k = (i / N + q) % 1; x = int(边 + 向 * k * 6); [a.__setitem__((线 + 1 + int(k * 2), x + e), (*(60, 66, 40), 255)) for e in range(-1, 2) if k < .8 and 0 <= x + e < 石宽]
    return a.clip(0, 255).astype(np.uint8)
if __name__ == '__main__':
    b = Image.open(试 / '冰_前.png').convert('RGB'); q = 冰()
    # 旧的那块冰从底图里抹掉：拿右边同一段墙补，只为看样子
    c = np.array(b); x, y = 冰在[0] - 7700, 冰在[1] - 981; c[y - 1:y + 30, x:x + 40] = c[y - 1:y + 30, x + 44:x + 84] if False else np.repeat(c[y - 1:y + 30, x + 42:x + 43], 40, 1); b = Image.fromarray(c)
    if sys.argv[1] == '看':
        o = Image.new('RGB', (1440, 1000)); o.paste(屏(b, q, 0).crop((340, 170, 460, 257)).resize((960, 696), 0), (0, 0)); o.paste(屏(b, q, 5), (0, 710)); o.paste(屏(b, q, 11), (484, 710)); [o.paste(屏(b, q, i).crop((310, 150, 470, 215)).resize((330, 134), 0), (1105, 140 * j)) for j, i in enumerate((0, 3, 6, 9, 12))]; o.paste(屏(b, q, 5).convert('L').resize((240, 135)).convert('RGB'), (1105, 720)); o.save(试 / '冰_看.png')
    if sys.argv[1] == '交':
        存.mkdir(parents=True, exist_ok=True); Image.fromarray(q).save(存 / '窖里的冰砖.png'); S = Image.new('RGBA', (宽 * N, 高)); [S.paste(Image.fromarray(气(i)), (宽 * i, 0)) for i in range(N)]; S.save(存 / '冰砖_化水冷气.png'); S = Image.new('RGBA', (石宽 * N, 石高)); [S.paste(Image.fromarray(石(i)), (石宽 * i, 0)) for i in range(N)]; S.save(存 / '水里的石头.png')
        import shutil; 会动 = G / '云/art/sand_town/会动'; [shutil.copy(存 / f'{n}.png', 会动) for n in ('冰砖_化水冷气', '水里的石头')]; 共 = dict(cells=N, look='new', sway=list(range(N))); (会动 / '冰砖.json').write_text(json.dumps([dict(layer='水窖石头', pic='水里的石头.png', at=石在, size=[石宽, 石高], over=['main', 2], **共), dict(layer='冰砖', pic='冰砖_化水冷气.png', at=气在, size=[宽, 高], over=['main', 7], **共)], ensure_ascii=False, indent=1))
        (存 / '位置.json').write_text(json.dumps({'冰砖_化水冷气': dict(at=气在, size=[宽, 高], cells=N, sway=list(range(N)), start=0, 盖在='冰砖前头、人的脚前头')}, ensure_ascii=False, indent=1))
        F = [屏(b, q, i).crop((200, 60, 480, 240)).resize((1120, 720), 0) for i in range(N)]; P = F[0].quantize(255, dither=0); F = [f.quantize(palette=P, dither=0) for f in F]; F[0].save(存 / '冰砖_动图.gif', save_all=True, append_images=F[1:], duration=100, loop=0); print('好了')
