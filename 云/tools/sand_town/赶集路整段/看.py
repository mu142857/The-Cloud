"""赶集路和集市底下的河床，一屏一屏拼（借 把关/连着走.py 和 town_map.py，不写 cloud_steam）。
  python3 -B 看.py 长 输出.png [noon/evening/morning] [街/河]     整段每 120 像素一屏，标脚的坐标
拍(脚x, 脚y, 段, 净, 镜) 回一张 480×270。净 = 不带主角"""
import sys, types, tempfile; from pathlib import Path; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / '把关')); A = sys.argv[1:]; sys.argv = ['看']
import 连着走 as W, 打磨 as M; from PIL import Image, ImageDraw; import numpy as np
V, P, G = M.book()
import hang_sim                                                    # 吊着的小东西（路牌上的红布那些），看图工具还不认：照停着的样子贴
if 'dangle' not in hang_sim.MAKE:
    class 吊着:
        def __init__(s, d, host): s.d = d
        def paint(s, back, main): [main.cell(g['cell'], *g['at']) for g in s.d['bits']]
    hang_sim.MAKE['dangle'] = 吊着
街 = [(x, y) for x, y in zip(range(3960, 5521, 120), np.interp(range(3960, 5521, 120), [3960, 4120, 4480, 4650, 4840, 5060, 5240, 5520], [404, 411, 402, 447, 411, 392, 407, 411]))]
河 = [(6530, 693), (6670, 825)] + [(x, float(np.interp(x, [6800, 7080, 7490, 7695, 7940, 8128, 8360, 8640, 9090, 9300], [948, 958, 970, 959, 950, 946, 956, 964, 958, 948]))) for x in range(6800, 9301, 120)]
def 拍(x, y, 段='noon', 净=False, 镜=None):
    y = M.snap(P, x, y); f = str(Path(tempfile.gettempdir()) / '赶_.png'); W.拍(dict(脚=[x, y], 镜头=list(镜 or W.镜(V, G, x, y)), 时段=段), f, P, not 净); return Image.open(f).convert('RGB')
if __name__ == '__main__' and A[0] == '长':
    段 = A[2] if len(A) > 2 else 'noon'; L = (街 if '街' in A else 河 if '河' in A else 街 + 河); 列 = 5; o = Image.new('RGB', (列 * 484, (len(L) + 列 - 1) // 列 * 288), (30, 24, 20)); d = ImageDraw.Draw(o)
    for i, (x, y) in enumerate(L):
        u, v = i % 列 * 484, i // 列 * 288
        try: o.paste(拍(x, y, 段), (u, v + 14))
        except AssertionError as e: print('没站住', x, y, e)
        d.text((u + 4, v + 1), f'{i + 1}   {x},{round(y)}', fill=(255, 220, 150))
    o.save(A[1]); print(o.size)
