"""两姐妹家拆走三件衣裳以后，墙上两处没补对的，补回去（sand-touch，12-25，sand-air 挑的）：窗光左边是直的、左上那块补满；红布和黄布中间那条淡竖块抹掉。
  python3 -B 姐妹墙.py       出 云/art/sand_town/补墙/姐妹家/室内.png，先不碰正用着的
  python3 -B 姐妹墙.py 写    盖回 凉沟/踩上去会动/抠好的/屋里_jie_室内.png（早上、傍晚两张盖图重算好了再写）
吊着.py 重出这间的时候也会叫 补()。再跑一遍结果不变。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np; from PIL import Image
C = Path(__file__).resolve().parents[3] / 'art/sand_town'; 图 = C / '凉沟/踩上去会动/抠好的/屋里_jie_室内.png'
def 补(a):
    a = a.copy(); 亮 = lambda c: int(c[:3].sum()) // 3; o = a.copy()
    # 一　淡竖块：左右两旁的墙接过来，接缝一行一行错开。暗的那片（49～57 行）右边收成弧
    暗边 = {49: 29, 50: 32, 51: 34, 52: 35, 53: 36, 54: 36, 55: 35, 56: 34, 57: 31}
    for y in range(45, 65):
        for x in range(29 if y in 暗边 else 35, 42):
            a[y, x] = o[y, 28 if y in 暗边 else 34] if x < 暗边.get(y, 37 + (y * 3) % 4 - (y % 7 == 0)) else o[y, 42]
    # 二　窗光：x 不到 56 的还给墙，上头接着那片亮墙，底下接着窗下斜过来的那片
    上, 下 = o[50, 50].copy(), o[66, 50].copy()
    for y in range(47, 79):
        for x in range(44, 56):
            if 亮(o[y, x]) >= 155: a[y, x] = 上 if y < 60 - (x - 46) // 2 else 下
    # 三　上沿从 (56,52) 斜到 (95,46)，两格一级一级上去；缺的那几格用它底下那一格的光
    for x in range(56, 95):
        y = 52 - round((x - 56) * 6 / 39); 起 = next((k for k in range(y, y + 9) if 亮(o[k, x]) >= 155), None)
        if 起: a[y:起, x] = o[起, x]
        for k in range(y - 3, y):
            if 亮(a[k, x]) >= 155: a[k, x] = o[45, x]
    return a
if __name__ == '__main__':
    新 = Image.fromarray(补(np.array(Image.open(图).convert('RGBA')))); 去 = 图 if '写' in sys.argv else C / '补墙/姐妹家/室内.png'; 去.parent.mkdir(parents=True, exist_ok=True); 新.save(去, optimize=True); print(去)
