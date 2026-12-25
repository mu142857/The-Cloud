"""崖里 12～16 格两处太跳的亮边压成本色（sand-far 量的数，横着走一整趟/ 有试样）。形状一格不动。
排在 两种地二.py、台阶磨损.py 后面跑：碎瓦坡崖面接着 两种地二/ 里那张改，槐树下的 lower 从 打磨前/两种地二/ 起。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image
S = Path(__file__).resolve().parents[3] / 'art/sand_town'; 出 = S / '两种地二'; 原 = S / '地面_新/打磨前/两种地二'
for 块, 层, 从, 角, (x0, y0, x1, y1), 亮, 色 in (
        ('sand_huaishu', 'lower', 原, (0, 0), (1020, 270, 1450, 400), 150, (150, 104, 70)),        # 竹架下面那根横竹竿
        ('sand_yaopo', 'cliff', 出, (1440, -270), (1595, 182, 1785, 400), 140, (168, 112, 82))):      # 斜着上去的石阶
    a = np.array(Image.open(从 / 块 / f'{层}.png').convert('RGBA')); w = a[y0 - 角[1]:y1 - 角[1], x0 - 角[0]:x1 - 角[0]]
    m = (w[..., :3] > 亮).all(-1) & (w[..., 3] > 0); w[m, :3] = 色; (出 / 块).mkdir(exist_ok=True); Image.fromarray(a).save(出 / 块 / f'{层}.png'); print(块, 层, int(m.sum()))
