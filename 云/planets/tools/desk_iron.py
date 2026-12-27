"""扣东西的桌子在新画面里的样子：empire_cha/desk.png 换成帝国那套黑铁加暗红，形状一格不动。
  python3 -B tools/desk_iron.py     写 art/newlook/desk.png（law.gd 的 _list_desk 读）"""
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
MAP = {                                               # 原来的颜色 → 飞碟机身那几档黑铁、暗红
    (38, 39, 56): (47, 31, 29), (51, 55, 72): (77, 54, 49), (79, 88, 105): (160, 104, 72),
    (77, 64, 116): (92, 34, 27), (93, 83, 136): (116, 45, 33), (62, 46, 95): (70, 25, 22),
    (202, 210, 218): (77, 54, 49), (227, 237, 244): (94, 67, 57)}
im = Image.open(ROOT / "art/patrol/empire_cha/desk.png").convert("RGBA"); q = im.load()
for y in range(im.height):
    for x in range(im.width):
        if q[x, y][3]: q[x, y] = MAP[q[x, y][:3]] + (255,)
im.save(ROOT / "art/newlook/desk.png")
