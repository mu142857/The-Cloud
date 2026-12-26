"""第 7 轮（sand-key，12-25，主对话定的）：风蚀石大窟窿朝太阳的那一侧补一条暖的亮面；倒罐的罐口转成侧着，不再正对着人。别人的原图不动，出到 第7轮/。
python3 -W ignore -B 第七轮_石头罐子.py"""
import sys, inspect; from pathlib import Path; sys.dont_write_bytecode = True
这 = Path(__file__).resolve(); 根 = 这.parents[4]; sys.path[:0] = [str(这.parents[1] / '前景')]
import numpy as np; from PIL import Image; from scipy import ndimage as ND; import 重画 as R
出 = 根 / '云/art/sand_town/最不像壁纸/第7轮'; 工 = 根 / 'cloud_steam/art/jing/前'; 读 = lambda p: np.array(Image.open(p).convert('RGBA'))
def 石头():
    a = 读(工 / '风蚀石.png'); o = a.copy(); 有 = a[..., 3] > 0; l, n = ND.label(~有); k = l[288, 130]; 洞 = l == k; assert 3000 < 洞.sum() < 9000, 洞.sum()
    h, w = 有.shape; yy, xx = np.nonzero(洞); 顶, 底 = yy.min(), yy.max(); 粗 = R.noise(w, h, 40, 11, 7101); 细 = R.noise(w, h, 9, 3, 7102)
    for y in range(顶 + 14, 底 + 1):                       # 右沿：洞壁有厚度，照得到太阳的是里头那一条
        r = xx[yy == y].max(); q = (y - 顶) / (底 - 顶); 宽 = (4.5 + 5.5 * np.sin(np.clip((q - .12) / .88, 0, 1) * np.pi) ** .7) * (.72 + .56 * 粗[y, min(r + 4, w - 1)])
        for x in range(r + 1, min(r + 1 + int(round(宽)), w)):
            if not 有[y, x]: break
            t = (x - r) / 宽; 级 = 2.8 - 2.6 * t + 1.6 * (细[y, x] - .5) - .5 * (q > .8); c = (78, 48, 34) if 级 < .7 else (112, 70, 47) if 级 < 1.6 else (150, 98, 65); o[y, x, :3] = c
        if 粗[y, 60] > .40: o[y, r + 1, :3] = (232, 184, 130) if 有[y, r + 1] else o[y, r + 1, :3]
    for x in range(xx.min() + 8, xx.max() + 1):            # 洞底朝上的沿，往左慢慢收掉
        b = yy[xx == x].max(); q = (x - xx.min()) / (xx.max() - xx.min()); 厚 = int(round((1.2 + 3.4 * q) * (.6 + .8 * 粗[300, x])))
        for y in range(b + 1, b + 1 + 厚):
            if 有[y, x] and o[y, x, 0] < 130: o[y, x, :3] = (150, 98, 65) if y == b + 2 else (112, 70, 47)
    return a, o
def 罐():
    源 = inspect.getsource(R.倒罐); ns = dict(vars(R)); exec(源, ns); 旧 = ns['倒罐']()
    for x, y in (("(X - 68) / 35", "(X - 67) / 17"), ("(X - 76) / 24", "(X - 70.5) / 10.5"), ("(X < 66) * 2", "(X < 66) * 2"), (".26 * (X - 60)", ".5 * (X - 62)"), ("((58, 137, 4), (70, 143, 5), (50, 146, 4))", "((63, 139, 3.4), (70, 144, 4), (60, 147, 3))"), ("[44, 50, 55, 59, 66, 71, 77, 80]", "[55, 58, 61, 63, 67, 70, 74, 77]"), ("(X < 80) & (X > 44)", "(X < 77) & (X > 55)"), ("(X < 80) & (X > 47)", "(X < 77) & (X > 56)"), ("[(55, 30), (50, 44)]", "[(60, 36), (56, 52)]")): assert x in 源, x; 源 = 源.replace(x, y)
    exec(源, ns); return 旧, ns['倒罐']()
if __name__ == '__main__':
    出.mkdir(exist_ok=True); a, o = 石头(); assert (a[..., 3] == o[..., 3]).all(); Image.fromarray(o).save(出 / '风蚀石.png'); print('风蚀石 改', int((a != o).any(-1).sum()))
    e = 读(工 / '晚/风蚀石.png'); dx, dy = 32, 8; h, w = e.shape[:2]; c = o[dy:dy + h, dx:dx + w]; 新面 = (a != o).any(-1)[dy:dy + h, dx:dx + w]      # 傍晚叠的那张：在正张里的位置是 (32, 8)
    中, 亮 = 新面 & (c[..., 0] >= 110) & (c[..., 0] < 140), 新面 & (c[..., 0] >= 140) & (c[..., 0] < 200); e[中] = (176, 124, 92, 70); e[亮] = (196, 138, 92, 135); (出 / '晚').mkdir(exist_ok=True); Image.fromarray(e).save(出 / '晚/风蚀石.png')
    旧, 新 = 罐(); g = 读(工 / '倒罐.png'); 原 = 读(根 / '云/art/sand_town/前景/老前景近看/倒罐.png'); assert (g == 原).all(), '工程里的倒罐换过了，先看是谁换的'
    重 = ND.binary_closing((旧 != g).any(-1), np.ones((3, 3)), 2); o = np.where(重[..., None], g, 新)      # 罐身是老前景近看重画过的，留着；只换口和脖子
    Image.fromarray(o).save(出 / '倒罐.png'); m = (o != g).any(-1); print('倒罐 改', int(m.sum()), 'x', np.nonzero(m.any(0))[0][[0, -1]], '半透明', int(((o[..., 3] > 0) & (o[..., 3] < 255)).sum()))
    import json; 格 = [''.join('#' if o[y:y + 8, x:x + 8, 3].mean() > 60 else '.' for x in range(0, o.shape[1], 8)) for y in range(0, o.shape[0], 8)]
    json.dump({'_说明': '第 7 轮：三张图同名同尺寸换。位置照第 6 轮的 位置.json，不变。倒罐罐口窄了，solid 换成这里的', '换图': [{'图': '风蚀石.png', '换掉': 'art/jing/前/风蚀石.png'}, {'图': '晚/风蚀石.png', '换掉': 'art/jing/前/晚/风蚀石.png'}, {'图': '倒罐.png', '换掉': 'art/jing/前/倒罐.png'}], '倒罐_solid': 格}, open(出 / '位置.json', 'w'), ensure_ascii=False, indent=1)
