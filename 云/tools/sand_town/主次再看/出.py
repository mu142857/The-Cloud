"""把稻草人拼成零件图（怎么晃交给 云/planets/scripts/sway.gd，数同 前景/会晃.py），草捆出白天、傍晚两张，鸟出一条。都放 云/art/sand_town/主次再看/稻草人/，不碰游戏里的。
python3 -B 出.py  → 晒场_稻草人_动.png、前景_草捆.png、前景_草捆_傍晚.png、帽子上的鸟.png、件.json（照 sand_jing.json 的写法，两条）"""
import sys, json, math; from pathlib import Path; sys.dont_write_bytecode = True
这 = Path(__file__).resolve(); 根 = 这.parents[4]; 出 = 根 / '云/art/sand_town/主次再看/稻草人'; sys.path[:0] = [str(根 / '云/planets/tools'), str(这.parent)]
import numpy as np; from PIL import Image; import swing
P = 2.6; 大风 = {'布': 1.5, '摆': .8}
#      名: (画法, 拴在第几行, 最多挪几格, 晚几成)。袖子空的最轻，围脖尾最先动；架子和头不动
怎么晃 = {'架': ('摆', 0, 0, 0), '褂': ('布', 52, 2.4, .12), '左袖': ('布', 45, 3.2, .0), '右袖': ('布', 45, 3.6, .22), '围脖尾': ('布', 40, 3., .34), '围脖': ('摆', 0, 0, 0), '头': ('摆', 0, 0, 0)}
def 稻草人():
    import 稻草人 as 草; g = 草.全(); bits = []
    for n, a in g.items():
        法, 顶, 多, 晚 = 怎么晃[n]; im, q = swing._bit(a, a[..., 3] > 0, 法, 顶, 多, 晚 * P, **({'gust': 大风[法]} if 多 else {})); bits.append((im, q))
    pad = 10; sheet, at, size, q = swing._pack(bits, (草.W, 草.H), pad, P); sheet.save(出 / '晒场_稻草人_动.png'); 脚 = [1947, 11]
    return {'layer': '坡顶', 'pic': 'res://planets/art/jing/新/镇/晒场_稻草人_动.png', 'at': [脚[0] - 55 + at[0], 脚[1] - 草.地 + at[1]], 'size': list(size), 'over': ['main', 7], 'look': 'new', 'sheet': list(sheet.size), 'hang': q}
def 草捆():
    import 草捆 as 捆, 重画 as 重; a = 捆.草捆(); Image.fromarray(a).save(出 / '前景_草捆.png'); Image.fromarray(重.末[0]).save(出 / '前景_草捆_傍晚.png')
    件 = {'layer': '近前', 'pic': 'res://planets/art/jing/前/前景_草捆.png', 'at': [1918, -1], 'size': [捆.W, 捆.H], 'over': ['最前', 1], 'look': 'new', 'ref': 1880, 'speed': 1.6, 'fade_y': [-235, -195, -143, -103], 'flat': [False, True], 'leave': 1, 'part': '晒场', 'solid': [''.join('#' if a[j:j + 8, i:i + 8, 3].mean() > 127 else '.' for i in range(0, 捆.W, 8)) for j in range(0, 捆.H, 8)]}
    return 件, {**{k: v for k, v in 件.items() if k not in ('fade_y', 'flat', 'leave', 'part', 'solid')}, 'layer': '近前_晚', 'pic': 'res://planets/art/jing/前/晚/前景_草捆.png', 'with': 件['pic'], 'eve': True}
def 鸟():
    """一格 24×20，脚在 (12,18)。0 站 1 站着换一下脚 2 扭头看她 3 往下一蹲 4～7 扇翅膀（身子在 (12,12)）。都从 nooks/鸽子.png 第一排来，蹲是新画的"""
    a = np.array(Image.open(根 / '云/planets/art/newlook/nooks/鸽子.png').convert('RGBA'))[:20]; c = [a[:, 24 * i:24 * i + 24] for i in range(8)]; 扭 = c[0].copy(); 头 = 扭[:9].copy(); xs = np.nonzero(头[..., 3].any(0))[0]; l, r = xs.min(), xs.max() + 1; 扭[:9] = 0; 扭[:9, l - 1:r - 1] = 头[:, l:r][:, ::-1]
    蹲 = np.zeros_like(c[0]); 蹲[2:] = c[0][:-2]; 脚 = c[0][16:19]; 蹲[18:] = 0; 蹲[16:18] = np.where(蹲[16:18, :, 3:] > 0, 蹲[16:18], 脚[1:3]); Image.fromarray(np.hstack([c[0], c[1], 扭, 蹲, *c[4:8]])).save(出 / '帽子上的鸟.png')
if __name__ == '__main__':
    出.mkdir(parents=True, exist_ok=True); b, c = 草捆(); a = 稻草人(); 鸟()      # 草捆先画：稻草人会把笔的颜色换成主层的
    (出 / '件.json').write_text(json.dumps([a, b, c], ensure_ascii=False, indent=1)); print(a['at'], a['size'], a['sheet'])
