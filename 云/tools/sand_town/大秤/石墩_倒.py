"""渠尾细腰的那块石墩倒了的样子：石墩.png 第 2 格的腰断开，石帽滑下来，斜靠在西边。
出 cloud_steam/art/newlook/flood/石墩_倒.png（100 × 38，石墩正中在第 62 列）。python3 -B 石墩_倒.py（sand-lift）"""
import os
import numpy as np
from PIL import Image
家 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../cloud_steam/art/newlook/flood/')
A = np.array(Image.open(家 + '石墩.png').convert('RGBA'))[:, 76:152]
断 = 20                                                     # 腰最细的那一行
O = np.zeros((38, 100, 4), np.uint8); 左 = 62 - 38
座 = A.copy(); 座[:断] = 0
列 = np.where(座[断, :, 3] > 0)[0]; a, b = 列[0], 列[-1]
口 = [5, 4, 4, 3, 2, 2, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 4, 4, 5]                 # 断口往下豁几行：西边一大块、东边一小块，手排的
for x in range(a, b + 1):
    顶 = 断 + 口[min((x - a) * len(口) // (b - a + 1), len(口) - 1)]
    座[断:顶, x] = 0
    r = np.where(座[:, x, 3] > 0)[0]; k = (x - a) / (b - a)
    if len(r) > 3:                                          # 新茬：朝上的一面亮，西边豁下去的一面背光
        座[r[0], x, :3] = (170, 100, 64) if .36 < k < .82 else (124, 72, 52)
        座[r[0] + 1, x, :3] = (124, 68, 50) if .36 < k < .6 else (96, 54, 44)
帽 = A[:断].copy(); y, x = np.where(帽[..., 3] > 0); 帽 = 帽[y.min():y.max() + 1, x.min():x.max() + 1]
H, W = 帽.shape[:2]
角 = np.deg2rad(27)                                         # 东头搭在断座上，西头扎进路边的泥里
cx, cy = 48.0, 21.0
for oy in range(38):
    for ox in range(100):
        dx, dy = ox + .5 - cx, oy + .5 - cy
        u = int(np.floor(dx * np.cos(角) - dy * np.sin(角) + W / 2)); v = int(np.floor(dx * np.sin(角) + dy * np.cos(角) + H / 2))
        if 0 <= u < W and 0 <= v < H and 帽[v, u, 3] > 0 and oy < 33: O[oy, ox] = 帽[v, u]
for oy in range(38):                                        # 座在前头，帽子搭在它后沿上
    for ox in range(76):
        if 座[oy, ox, 3] > 0 and (O[oy, 左 + ox, 3] == 0 or oy > 断 + 5): O[oy, 左 + ox] = 座[oy, ox]
# 帽子压着座的地方、扎进泥的地方压暗一档
for ox in range(100):
    r = np.where(O[:, ox, 3] > 0)[0]
    if len(r) and ox < 左 + a:
        for q, m in ((r[-1], .62), (r[-1] - 1, .78)):
            if O[q, ox, 3]: O[q, ox, :3] = (O[q, ox, :3] * m).astype(np.uint8)
Image.fromarray(O).save(家 + '石墩_倒.png')
