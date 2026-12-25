"""邮差和保养工的站姿，照作者那张猫娘原图（art/cat_planet/npc_clerk/clerk.png）的画法手摆。

标准同原图：四十六七格高、三个半头身、没有描边、每样东西三档挨得近的颜色、
半侧身、有重心。一格一个字母，不用程序打光。出图时一并出黑剪影。

出图：python3 tools/cat_planet/boys/b3.py <输出文件夹>
"""
import sys, os
import numpy as np
from PIL import Image

W = 24
COMMON = {'p': (253, 198, 195), 'q': (168, 121, 120), '8': (255, 220, 199), 's': (236, 168, 132), 'b': (253, 198, 195),
          'W': (254, 255, 253), 'w': (202, 225, 232), 'c': (167, 190, 204),
          'Y': (224, 196, 130), 'y': (190, 160, 106), 'z': (150, 122, 88),
          'B': (146, 108, 84), 'k': (104, 76, 64), 'K': (70, 77, 93), 'X': (170, 226, 232), 'C': (107, 146, 158)}

# 两个人都搭在原图的骨架上：朝一边微侧，近侧的肩和袖子宽，远侧的胳膊是一条窄的暗条，
# 下半身并成一整块往下收，脚是一块厚鞋。邮差出图时左右翻过来，朝左。
POST_PAL = dict(COMMON, **{'G': (222, 160, 118), 'g': (188, 124, 92), 'd': (140, 90, 76),          # 姜黄头发三档
                           'E': (104, 62, 54), 'I': (120, 190, 132),
                           'N': (84, 94, 128), 'n': (62, 70, 100), 'm': (44, 48, 70),              # 藏青三档
                           'R': (204, 98, 84), 'r': (158, 70, 66), 'P': (252, 250, 242), 'i': (190, 198, 208)})
POSTMAN = [
    "........................",
    ".........ggg.....ddd....",
    ".........gpgg...ddqdd...",
    "........ggppNNNNNdqqd...",
    "........ggNNNNNNNNNqd...",
    ".......dgNNNNYNNNNnnd...",
    "......dgYYYYYYYYYYYYd...",
    ".....ddnnnnnnnnnnnnmmm..",
    "....dddgGGGgGGGGGGGgg...",
    "...dgggGGGGg888GGGGgg...",
    "..dgGggGGGg8888888Ggg...",
    "..dgGGgGGG888888888gg...",
    "...dgGgGGG88EE888EE8g...",
    "....dggGgG8bWI88bWI8d...",
    ".....ddggG8888888888dd..",
    "......ddgg888s888888d...",
    ".......ddgd88888888d....",
    ".........dd.sssss.......",
    "........NNNRRRRRNNn.....",
    ".......NNNNrRRYRBNnm....",
    "......NNNNNNrRRBNNnm....",
    "......NNNnPPPPPNNNnm....",
    "......NNnnPPPRPNNNnm....",
    "......NNnnPiiPPNNNnm....",
    "......NNn88PPPPNNNnm....",
    ".......NN88iiiiNNNnm....",
    "........nnBNNNNNNNnm....",
    "........kBkkkYkkkknm.Gg.",
    ".....kBBBNNNNNNNnn8s.gGg",
    ".....BBBBBNNNNNNnn8s..gG",
    ".....BBYBBNNNNNNnnn...GG",
    ".....BBBBBNNNNNNnnn..gGg",
    ".....kkkkkNNNNNNnnn.gGg.",
    "..........NNNNNNnnngGg..",
    "..........NNNNNNnnngg...",
    "..........NNNNNNnnn.....",
    "..........NNNNNnNnn.....",
    "..........NNNNNnNnn.....",
    "..........NNNNNnNnn.....",
    "..........NNNNNnNnn.....",
    "..........YYYYYyYyy.....",
    "...........WWWw.Wwc.....",
    "...........WWWw.Wwc.....",
    "...........WWWw.Wwc.....",
    "...........WWWw.Wwc.....",
    "..........BBBBkBBBk.....",
    "..........BBBBkBBkk.....",
]

MECH_PAL = dict(COMMON, **{'H': (84, 82, 104), 'h': (60, 58, 78), 'x': (40, 38, 52),                 # 黑发三档
                           'A': (228, 182, 150), 'a': (196, 142, 116), 'O': (226, 180, 96),        # 晒黑的皮肤、琥珀色的眼
                           'U': (106, 114, 138), 'u': (80, 88, 110), 'v': (58, 62, 82),            # 灰蓝工装裤
                           'P': (252, 250, 242), 'M': (186, 194, 208), 'm': (140, 148, 168), 'e': (98, 104, 126)})       # 扳手的钢
MECHANIC = [
    "........................",
    ".........hhh.....xxx....",
    ".........hphh...xxqxx...",
    "........hhpph...xhqqx...",
    ".....h..hhHHHHHhhhqqx...",
    "......hhhHHHHHHHHHhhx.h.",
    ".....xhHHHHHHHHHHHHhhxh.",
    "....xhhKKKKKKKKKKKKKhx..",
    "...xxhKXXXCKKKKXXXCKhxx.",
    "....xhKXCCCKHHKXCCCKhx..",
    "..xxhhHKKKKHAAHKKKKHhhx.",
    "...xhhHHHHHAAAAAAAHHhx..",
    "....xhHHHHHAxxAAAxxAhx..",
    "....xhhHHHAbWOAAbWOAhx..",
    ".....xhhHHAAAAAPPAAAxx..",
    "......xxhHAAAaAAAAAx....",
    ".......xxhAAAAAAAAx.....",
    "..........x.aaaaa.......",
    "........WWWKKXKKWWw.....",
    ".......WWWYWWWWWYWwc....",
    "......WWWwYYYYYYYWwc....",
    "......AAawYYYYYYYwAa....",
    "......AAawYYYzzYYwAa....",
    "......AAauYYYYYYYuAa....",
    "......AAaUKKKKKKKKAa....",
    "......AAaUYYYYYYYyua....",
    "......AAaUYYYYYYYyuv....",
    "......BBBUYYYzYYYyuv.WW.",
    "......BBBUYYYYYYYyuv.WWh",
    "......BMmUYYYYYYYyuv..hH",
    ".......MmUYYYYYYYyuv..hH",
    ".......MmUzzzzzzzzuv..hh",
    ".......MmUUUUUUuuuuv.hHx",
    ".......MmUUUUUUuuuuvhHx.",
    ".......MmUUUUUUuuuuhhx..",
    ".......MmUUKXKUuuKXv....",
    ".......MmUUKKKUuuKKv....",
    ".......MmUUUUUUuuuuv....",
    "......MMMmUUUUUuuuuv....",
    ".....MMmMMmUUUUuuuuv....",
    ".....MM..MmUUUUuuuuv....",
    ".....Mm..MmUUUUuuuv.....",
    "..........UUUUUuuuv.....",
    ".........kBBBBkBBBk.....",
    ".........BBBBBkBBBB.....",
    ".........kkkkkkkkkk.....",
]


def sprite(rows, pal):
    a = np.zeros((len(rows), W, 4), np.uint8)
    for y, r in enumerate(rows):
        assert len(r) <= W, (y, len(r))
        for x, ch in enumerate(r):
            if ch != '.': a[y, x] = (*pal[ch], 255)
    return Image.fromarray(a)


FIG = [('邮差', POSTMAN, POST_PAL), ('保养工', MECHANIC, MECH_PAL)]
FLIP = {'邮差'}

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    root = os.path.dirname(os.path.abspath(__file__)) + '/../../../art/cat_planet/npc_clerk/clerk.png'
    c = Image.open(root).convert('RGBA'); ims = [c.crop(c.getbbox())]
    for n, r, p in FIG:
        im = sprite(r, p); im = im.transpose(Image.FLIP_LEFT_RIGHT) if n in FLIP else im; ims.append(im.crop(im.getbbox()))
    for (n, _, _), im in zip(FIG, ims[1:]): im.save(os.path.join(out, n + '.png'))
    K = 10; H = max(i.height for i in ims) + 4; Wd = sum(i.width + 6 for i in ims) + 6
    a = Image.new('RGBA', (Wd, H * 2), (176, 196, 190, 255)); x = 6
    for i in ims:
        a.alpha_composite(i, (x, H - 2 - i.height)); a.paste((40, 40, 48, 255), (x, 2 * H - 2 - i.height), i.getchannel('A')); x += i.width + 6
    a.resize((Wd * K, H * 2 * K), Image.NEAREST).save(os.path.join(out, '三个人_成图和剪影_10倍.png'))
    print([(i.size) for i in ims])
