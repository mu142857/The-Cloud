"""漂姐接过鱼干、仰脖子吞下去、一个鼓包顺着长脖子滑下去。照工程里那张图往后加 7 格，加一个动作 gulp，原来的 12 格一个像素不动。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/每样东西谁要/漂姐吞鱼.py 出到哪个文件夹"""
import json, sys
from pathlib import Path
from PIL import Image
P = 'art/patrol/sand_piaojie/sand_piaojie'; W, H = 80, 68
亮, 浅, 中, 暗 = (221, 189, 167, 255), (202, 170, 149, 255), (173, 142, 124, 255), (129, 97, 84, 255)
def 出():
    im = Image.open(P + '.png').convert('RGBA'); g = lambda i: im.crop((i % 3 * W, i // 3 * H, i % 3 * W + W, i // 3 * H + H))
    鱼 = Image.open('art/items/dried_fish.png').convert('RGBA'); 鱼 = 鱼.crop(鱼.getbbox()); 转, 张 = g(10), g(11)
    def 叼():                                   # 横叼着
        p = 张.copy(); f = 鱼.rotate(90, expand=True); p.alpha_composite(f, (23, 14)); 
        for x, y in ((30, 15), (31, 15), (32, 15), (30, 16), (31, 16)): p.putpixel((x, y), 张.getpixel((31, 15)))      # 上嘴压在鱼上头
        return p
    头 = 张.crop((28, 7, 43, 19)); 身 = 张.copy()
    for y in range(7, 19):
        for x in range(26, 46):
            身.putpixel((x, y), (0, 0, 0, 0))
    def 仰(露):                                  # 露 = 鱼还露在嘴外头几格
        p = 身.copy()
        if 露: p.alpha_composite(鱼.transpose(Image.FLIP_TOP_BOTTOM).crop((0, 0, 7, 露)), (34, 9 - 露 + 1))
        h = 头.transpose(Image.ROTATE_270); p.alpha_composite(h, (35, 7))
        for x, y, c in ((37, 19, 暗), (38, 19, 中), (39, 19, 亮), (36, 18, 暗), (37, 18, 中)):
            if p.getpixel((x, y))[3] == 0: p.putpixel((x, y), c)
        return p
    def 鼓(p, y):                                # 脖子上鼓一个包，中心在第 y 行
        p = p.copy()
        for d, w in ((-3, 0), (-2, 1), (-1, 2), (0, 2), (1, 2), (2, 1)):
            行 = [x for x in range(34, 46) if p.getpixel((x, y + d))[3] > 0]
            if not 行 or not w: continue
            a, b = max(min(行), 37 if y > 27 else 0), max(行)
            for k in range(1, w + 1): p.putpixel((b + k, y + d), 亮 if d < 1 else 浅)
            if -2 < d < 2: p.putpixel((a - 1, y + d), 中 if d < 0 else 暗)
        return p
    return [叼(), 仰(9), 仰(4), 鼓(仰(0), 22), 鼓(张, 25), 鼓(转, 29)]
if __name__ == '__main__':
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); f = 出(); im = Image.open(P + '.png').convert('RGBA'); d = json.load(open(P + '.json')); n = d['count']
    assert n == 12 and 'gulp' not in d['anims'], '原图变了，先看看'
    s = Image.new('RGBA', (3 * W, -(-(n + len(f)) // 3) * H)); s.paste(im.crop((0, 0, 3 * W, n // 3 * H)), (0, 0))
    for i, p in enumerate(f): s.paste(p, ((n + i) % 3 * W, (n + i) // 3 * H))
    s.save(o / 'sand_piaojie.png'); d['count'] = n + len(f)
    for k in ('eyes', 'look', 'tops'):
        if isinstance(d.get(k), list) and len(d[k]) == n: d[k] += [d[k][11]] * len(f)
    d['anims']['gulp'] = {'frames': [10, 11, 12, 12, 12, 13, 13, 14, 15, 15, 16, 16, 17, 17, 10, 11, 10, 10, 0], 'loop': False, 'note': '接过一条鱼干，仰脖子吞下去，一个鼓包顺着脖子往下滑。前后接 idle'}
    json.dump(d, open(o / 'sand_piaojie.json', 'w'), ensure_ascii=False, separators=(', ', ': ')); print(d['count'], [k for k in d if isinstance(d[k], list)], s.size)
    for k, v in d.items():
        if isinstance(v, list) and len(v) == n: print('还有一样按格算的没加：', k)
