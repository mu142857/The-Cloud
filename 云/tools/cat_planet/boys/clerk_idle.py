"""发射站职员的待机动画。站姿是作者给的原图（art/cat_planet/npc_clerk/clerk.png，48×48，19 色），一格不改。

动的只有几处，都是在原图上挪格子，不加新颜色：
  呼吸   第 1 到 27 行（头到手叉腰的位置）整体落一格，第 28 行被上一行盖住
  眨眼   睫毛那两格换成肤色，下面的眼白和瞳仁换成睫毛色
  耳朵   右耳往下缩一格
  马尾   甩出去的发梢（最左四列）往下垂一格
  尾巴   绕到右边的尾巴尖抬一格、收一格
32 帧一个循环，150 毫秒一帧；第 0 帧就是原图。

出图：python3 tools/cat_planet/boys/clerk_idle.py
"""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parents[3] / 'art' / 'cat_planet' / 'npc_clerk'
NF, MS = 32, 150
BASE = np.array(Image.open(D / 'clerk.png').convert('RGBA'))
SKIN = BASE[11, 18].copy(); LASH = BASE[12, 16].copy(); TAIL = BASE[40, 23].copy()


def frame(i):
    a = BASE.copy()
    if i in (4, 21):                                       # 眨眼
        for x in (16, 17, 21, 22): a[12, x] = SKIN; a[13, x] = LASH
    if i in (18, 19):                                      # 右耳抖一下
        a[2:4, 20:25] = BASE[1:3, 20:25]; a[1, 20:25] = 0
    if i % 16 in (10, 11, 12, 13, 14, 15):                 # 发梢比呼吸晚两帧
        a[19:22, 4:8] = BASE[18:21, 4:8]; a[18, 4:8] = 0
    t = (0, 0, 1, 1, 1, 0, 0, 0, 0, 0, -1, -1, -1, 0, 0, 0)[(i // 2) % 16]
    if t > 0: a[39, 24] = TAIL                             # 尾巴尖
    if t < 0: a[40, 23:25] = 0
    if i % 16 in (8, 9, 10, 11, 12, 13):                   # 呼气：上身落一格
        b = a.copy(); b[2:29] = a[1:28]; b[1] = 0; a = b
    return a


if __name__ == '__main__':
    assert np.array_equal(frame(0), BASE)
    fr = [frame(i) for i in range(NF)]
    Image.fromarray(np.concatenate(fr, axis=1)).save(D / 'clerk_idle.png')
    K = 8; bg = (176, 196, 190, 255)
    big = []
    for a in fr:
        c = Image.new('RGBA', (48, 48), bg); c.alpha_composite(Image.fromarray(a))
        big.append(c.resize((48 * K, 48 * K), Image.NEAREST).convert('RGB'))
    big[0].save(D / '职员待机_8倍.gif', save_all=True, append_images=big[1:], duration=MS, loop=0)
    used = {tuple(p) for a in fr for p in a.reshape(-1, 4) if p[3]}
    print('ok', len(used), '色')
