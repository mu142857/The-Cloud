"""邮差和保养工的站姿，照作者那张猫娘原图（art/cat_planet/npc_clerk/clerk.png）的画法手摆。

标准同原图：四十六七格高、三个半头身、没有描边、每样东西三档挨得近的颜色、
半侧身、有重心。一格一个字母，不用程序打光。出图时一并出黑剪影。

出图：python3 tools/cat_planet/boys/b3.py <输出文件夹>
"""
import sys, os
import numpy as np
from PIL import Image

W = 26
COMMON = {'p': (253, 198, 195), 'q': (168, 121, 120), 'S': (255, 220, 199), 's': (236, 168, 132), 'b': (253, 198, 195),
          'W': (254, 255, 253), 'w': (202, 225, 232), 'Y': (236, 200, 108), 'y': (200, 160, 86), 'z': (158, 122, 74),
          'B': (150, 106, 76), 'k': (108, 74, 58), 'K': (62, 68, 88), 'X': (150, 232, 238), 'c': (98, 172, 192)}

POST_PAL = dict(COMMON, **{'G': (238, 160, 100), 'g': (206, 120, 72), 'd': (154, 84, 60),          # 姜黄头发三档
                           'E': (96, 52, 44), 'I': (104, 188, 120),
                           'N': (78, 94, 146), 'n': (56, 68, 114), 'm': (40, 48, 86),             # 藏青三档
                           'R': (216, 88, 72), 'r': (162, 58, 58), 'P': (252, 250, 242), 'i': (176, 184, 198)})
POSTMAN = [
    "........gG......gg",
    ".......gpG.....gqg",
    ".......gpNNNNNNgqg",
    "......gGNNNNNNNNgg",
    "......gNNNNYYNNNng",
    ".....gGYYYYYYYYYYg",
    ".....gnnnnnnnnnmmmg",
    "....dgGGGGgGGGGGGgd",
    "....dgGGSSGSSSGGSgd",
    "....dgGSSSSSSSSSSgdd",
    "....dgSEESSSSSEESgdGd",
    "....dgSWISSSSSWISggGgd",
    "PPPPdgbSSSSSSSSSbgdGGgd",
    "PPRP.dgSSSSssSSSSgdGGgd",
    "PiiP.dgSSSSSSSSSgd.gGgd",
    "PPPP..ddSSSSSSSdd..gGgd",
    ".SS......sssss......ggd",
    ".SSn...nNRRRRRRNN...gd",
    ".nNNn.NNNNRRYRNNNNn",
    "..nNNNNNNNNRRNNBNNNn",
    "...nnNNNNNNNNNBNNNNn",
    "......nNNNNNNBNNNnNn",
    "......nNNNNNBNNNNnNn",
    ".......NNNNBNNNNNnNn",
    ".......NNNBNNNNNNnNn",
    ".......kkkkkYkkkknNn",
    "...kBBBBBNNNNNNNNnSS...Gg",
    "...BBBBBBBNNNNNNNn.....Gg",
    "...BBBYBBBNNNnNNNngg...Gg",
    "...BBBBBBBNNNnNNNn.gGg.Gg",
    "...kBBBBBkSSSsSSSs..gGGGg",
    "....kkkkk.SSSsSSSs...ggg",
    "..........SSSsSSSs",
    "...........SSs.SSs",
    "...........YYy.YYy",
    "...........WWw.WWw",
    "...........WWw.WWw",
    "...........WWw.WWw",
    "...........WWw.WWw",
    "...........WWw.WWw",
    "...........WWw.WWw",
    "...........WWw.WWw",
    "...........WWw.WWw",
    "...........WWw.WWw",
    "..........BBBBkBBB",
    "..........BBBBkBBB",
]

MECH_PAL = dict(COMMON, **{'H': (76, 72, 98), 'h': (52, 50, 70), 'x': (32, 30, 44),                 # 黑发三档
                           'A': (226, 176, 142), 'a': (192, 136, 110), 'O': (240, 186, 84),        # 晒黑的皮肤、琥珀色的眼
                           'U': (100, 108, 134), 'u': (72, 80, 104), 'v': (52, 56, 78),            # 灰蓝裤子
                           'M': (184, 192, 208), 'm': (134, 142, 164), 'e': (92, 98, 122)})        # 扳手的钢
MECHANIC = [
    ".......hH.......hx",
    "......hpH......hqx",
    "......hpHH....hhqx",
    ".....hHHHHHHHHHHhx",
    ".....hHHHHHHHHHHHhx",
    "....xhKKKKKKKKKKKKhx",
    "....xhKXXcKKKKXXcKhx.MM.MM",
    "....xhKXccKKKKXccKhx.MM.Mm",
    "....xhHKKKHHHHKKKHhx.MMMMm",
    "....xhHAAHHAAHHAHHhx..MMme",
    "....xhAAAAAAAAAAAHhx.MMme",
    "....xhAxxxAAAAxxxAhxMMme",
    ".....xAaOWAAAAaOWAhMMme",
    ".....xhbAAAaaAAAbhMMme",
    "......xhAAAAAAAAhMMme",
    ".......xxAAAAAAxMMme",
    "..........aaaa.MMme",
    "......WWWKKXKKMMmeW",
    ".....WWWWYWWWMMmeWWw",
    ".....AAWYYYYYYBBBWAa",
    ".....AaWYYYYYYBBBAAa",
    ".....AaWYYYYYYyAAAAa",
    ".....AawYYYzzYyyAAa",
    ".....AaKKKKKKKKKKa",
    ".W...AAYYYzYYzYyy",
    ".WW...AYYYzzzzYyy",
    ".hW...BYYYYYYYYyy",
    ".hh...BYYYYYYYYyyz",
    ".hH....YYYYYYYYyyz",
    "..hH...YYYYYYYYyyz",
    "...hH..zzzzzzzzzzz",
    "....hhhUUUU..UUuu",
    ".......UUUU..UUuu",
    ".......UUUU..UUuu",
    ".......KXKK..KXKK",
    ".......KKKK..KKKK",
    ".......UUUU..UUuu",
    ".......UUUU..UUuu",
    ".......UUUU..UUuu",
    ".......UUUU..UUuu",
    ".......UUUU..UUuu",
    ".......UUUU..UUuu",
    "......kBBBB..BBBBk",
    "......BBBBB..BBBBB",
    "......kkkkk..kkkkk",
]


def sprite(rows, pal):
    a = np.zeros((len(rows), W, 4), np.uint8)
    for y, r in enumerate(rows):
        assert len(r) <= W, (y, len(r))
        for x, ch in enumerate(r):
            if ch != '.': a[y, x] = (*pal[ch], 255)
    return Image.fromarray(a)


FIG = [('邮差', POSTMAN, POST_PAL), ('保养工', MECHANIC, MECH_PAL)]

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    root = os.path.dirname(os.path.abspath(__file__)) + '/../../../art/cat_planet/npc_clerk/clerk.png'
    c = Image.open(root).convert('RGBA'); ims = [c.crop(c.getbbox())] + [sprite(r, p) for _, r, p in FIG]
    for (n, _, _), im in zip(FIG, ims[1:]): im.save(os.path.join(out, n + '.png'))
    K = 10; H = max(i.height for i in ims) + 4; Wd = sum(i.width + 6 for i in ims) + 6
    a = Image.new('RGBA', (Wd, H * 2), (176, 196, 190, 255)); x = 6
    for i in ims:
        a.alpha_composite(i, (x, H - 2 - i.height)); a.paste((40, 40, 48, 255), (x, 2 * H - 2 - i.height), i.getchannel('A')); x += i.width + 6
    a.resize((Wd * K, H * 2 * K), Image.NEAREST).save(os.path.join(out, '三个人_成图和剪影_10倍.png'))
    print([(i.size) for i in ims])
