"""窑坡后头那座老窑，断了的烟囱原来斜着断成一个尖，配上拱门，剪影像庙（主会话 12-25 点名：不要尖顶）。
从断口往下敲掉一截，断成一头高一头低的几级，不带尖。只抹掉和描断口亮边，别处一格不动。白天、傍晚两张一起改；改过了再跑不会再敲。
python3 -B 去尖.py → art/sand_town/远景层次/后二.png、傍晚走一遍/后二_晚.png      碎瓦山加.py 出图以后会自己接着跑"""
from pathlib import Path; import numpy as np; from PIL import Image
D = Path(__file__).resolve().parents[3] / 'art/sand_town'
口 = {x: y for x, y in zip(range(368, 388), (17, 17, 17, 17, 16, 16, 17, 17, 17, 17, 17, 20, 20, 21, 21, 20, 21, 21, 21, 21))}      # 每一列断在第几行
def 去(p, 上):
    """上 = 图顶上多出来几行空的"""
    a = np.array(Image.open(p).convert('RGBA')); 动 = 0
    for x, y in 口.items():
        y += 上; 有 = a[:y, x, 3] > 0
        if not 有.any() or not a[y, x, 3]: continue
        亮 = a[np.flatnonzero(有)[0], x].copy(); 动 += int(有.sum()); a[:y, x] = 0; a[y, x] = 亮
    if 动: Image.fromarray(a).save(p, optimize=True)
    return 动
def 全(): return 去(D / '远景层次/后二.png', 35), 去(D / '傍晚走一遍/后二_晚.png', 0)
if __name__ == '__main__': print('抹掉', 全())
