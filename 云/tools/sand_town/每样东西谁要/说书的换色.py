"""说书的卖关子：绿变橙、橙变回绿，都从头往尾巴一段一段过去，各七格。照工程里那张图往后加格子，原来的 14 格一个像素不动，只改 suspense 用哪些格。
原来是整个人两格就换完，像图坏了；喝茶瞟人那几格还绿、黄、橙来回跳，也一起改成绿的。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/每样东西谁要/说书的换色.py 出到哪个文件夹"""
import json, math, sys
from pathlib import Path
from PIL import Image
P = 'art/patrol/sand_teller/sand_teller'; W, H = 80, 68
绿 = ((47, 52, 19), (67, 67, 33), (87, 84, 46), (111, 103, 64), (134, 123, 82), (157, 144, 102))
黄 = ((73, 43, 6), (91, 60, 22), (113, 79, 39), (136, 98, 57), (157, 120, 76), (179, 142, 97))
橙 = ((86, 30, 18), (106, 47, 29), (129, 67, 43), (152, 87, 57), (176, 109, 74), (198, 132, 92))
本色 = {**{i: 绿 for i in (0, 1, 2, 3, 4, 5, 6, 12, 13)}, **{i: 黄 for i in (7, 10, 11)}, 8: 橙, 9: 橙}
姿势 = [6, 6, 7, 7, 8, 8, 8, 8, 8, 8, 9, 9, 10, 11, 12, 12, 12, 12, 11, 13, 13, 13, 10, 9]      # 和原来一格不差
变, 收 = (1, 7), (10, 16)                                                                # 第几格到第几格在换色，都是七格
宽 = .12                                                                                 # 换到的那一段先发黄，这么宽
def 多远(x, y):
    """离头顶多远，0～1：头、脖子、两只手、脚、尾巴根、卷着的尾巴尖"""
    if y > 41 and x < 27:                                                                # 尾巴：从右下的根往左绕，绕上去，再卷进里头
        a = math.atan2(y - 54, x - 20); u = ((a - .9) % math.tau) / math.tau; r = math.hypot(x - 20, y - 54)
        return .74 + .26 * min(1, u * .85 + (.15 if r < 4.5 else 0))
    if y > 57: return .66 + .08 * min(max((60 - x) / 30, 0), 1)                           # 脚
    if y < 34: return .42 * max(0, y - 12) / 22 + .06 * min(max((x - 30) / 22, 0), 1)      # 头
    return .44 + .2 * min(max((y - 32) / 20, 0), 1)                                        # 脖子、手
def 染(p, i, 到, 从, 去):
    """第 i 格原图，换色走到 到（0～1 出头）：过了的是 去，没到的是 从，当中一段发黄"""
    o = p.copy(); 旧 = 本色[i]; k = {c: n for n, c in enumerate(旧)}
    for y in range(H):
        for x in range(W):
            c = p.getpixel((x, y))
            if c[3] < 128 or c[:3] not in k: continue
            s = 多远(x, y) + .012 * ((x * 7 + y * 13) % 5 - 2)
            o.putpixel((x, y), (*(去 if s < 到 - 宽 else 黄 if s < 到 else 从)[k[c[:3]]], 255))
    return o
def 出():
    im = Image.open(P + '.png').convert('RGBA'); g = lambda i: im.crop((i % 3 * W, i // 3 * H, i % 3 * W + W, i // 3 * H + H))
    新, 用, 源 = [], [], []; 有 = {(i, 本色[i], 本色[i]): i for i in range(14)}
    for t, i in enumerate(姿势):
        if t < 变[0]: q = (0, 绿, 绿)
        elif t <= 变[1]: q = ((t - 变[0] + 1) / 7 * (1 + 宽), 绿, 橙)
        elif t < 收[0]: q = (0, 橙, 橙)
        elif t <= 收[1]: q = ((t - 收[0] + 1) / 7 * (1 + 宽), 橙, 绿)
        else: q = (0, 绿, 绿)
        if q[1] == q[2] and 本色[i] == q[1]: 用.append(i); continue
        k = (i, *q)
        if k not in 有: 有[k] = 14 + len(新); 新.append(染(g(i), i, *q)); 源.append(i)
        用.append(有[k])
    # tale_stop.gd 里他应她那一下（POINT）：点两下涨红着脸，再一段一段收回来
    点 = []
    for i, 拍, q in [(8, 3, (0, 橙, 橙)), (7, 2, (0, 橙, 橙)), (8, 3, (0, 橙, 橙)), (7, 2, (0, 橙, 橙))] + [(8 if j < 4 else 7 if j < 6 else 6, 1, ((j + 1) / 7 * (1 + 宽), 橙, 绿)) for j in range(7)] + [(4, 3, (0, 绿, 绿)), (5, 3, (0, 绿, 绿)), (4, 3, (0, 绿, 绿))]:
        if 本色[i] == q[1] == q[2]: 点.append([i, 拍]); continue
        k = (i, *q)
        if k not in 有: 有[k] = 14 + len(新); 新.append(染(g(i), i, *q)); 源.append(i)
        点.append([有[k], 拍])
    return im, 新, 用, 源, 点
if __name__ == '__main__':
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); im, 新, 用, 源, 点 = 出(); d = json.load(open(P + '.json')); n = d['count']
    assert n == 14 and d['anims']['suspense']['frames'] == 姿势, '原图变了，先看看'
    s = Image.new('RGBA', (3 * W, -(-(n + len(新)) // 3) * H)); s.paste(im, (0, 0)) if im.height == 5 * H else None
    s.paste(Image.new('RGBA', (W, H)), (2 * W, 4 * H))
    for i, p in enumerate(新): s.paste(p, ((n + i) % 3 * W, (n + i) // 3 * H))
    d['count'] = n + len(新); d['anims']['suspense']['frames'] = 用
    for k in ('eyes', 'look', 'tops'):
        if k in d: d[k] += [d[k][i] for i in 源]
    s.save(o / 'sand_teller.png'); (o / 'sand_teller.json').write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8'); print('加', len(新), '格', 用, 'POINT =', json.dumps(点))
