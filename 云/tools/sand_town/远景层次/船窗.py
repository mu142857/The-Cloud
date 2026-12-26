"""远处自己那条船，窗改成三扇大一点的（火盆每烧满三分之一亮一扇）。sand-far
  python3 -B 船窗.py  → art/sand_town/站在高处看_补/  自己的船.png（顶掉第 1 轮那张）、小船窗.png（亮着的一扇，叠在上面）"""
import numpy as np; from pathlib import Path; from PIL import Image
A = Path(__file__).resolve().parents[3] / 'art/sand_town'; 出 = A / '站在高处看_补'; 出.mkdir(exist_ok=True)
窗 = (31, 25, 19); 行 = 21                                    # 从船尾那头数，第一扇最靠船尾；窗 3×2
if __name__ == '__main__':
    a = np.array(Image.open(A / '站在高处看/自己的船.png').convert('RGBA')); 身 = tuple(a[21, 34]); 暗 = (98, 92, 82, 255)
    a[22, 19:33][(a[22, 19:33] == 暗).all(-1)] = 身                                      # 原来四道细缝抹平
    for x in 窗: a[行:行 + 2, x:x + 3] = 暗
    Image.fromarray(a).save(出 / '自己的船.png', optimize=True)
    w = np.zeros((6, 7, 4), np.uint8); w[2:4, 2:5] = (255, 214, 128, 255); w[2, 2:4] = (255, 240, 184, 255)      # 芯
    光 = (255, 176, 92)
    for y, x, k in [(1, 2, 90), (1, 3, 110), (1, 4, 90), (4, 2, 110), (4, 3, 130), (4, 4, 110), (2, 1, 90), (3, 1, 90), (2, 5, 90), (3, 5, 90), (5, 3, 50)]: w[y, x] = (*光, k)
    Image.fromarray(w).save(出 / '小船窗.png', optimize=True)
