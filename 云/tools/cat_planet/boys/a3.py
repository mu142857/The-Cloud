"""发射站职员，第三种画法：照作者给的参考图（一张 48×48 的猫娘像素图）的标准手摆。

量过的标准：连耳朵 47 格高，头（不算耳朵）13 格，约三个半头身；19 个颜色，没有描边，
头发三档、衣服三档，色阶挨得近；眼睛是两格深色睫毛压着一格白一格亮色，半睁。
这里一格一个字母照着摆，不用程序打光。

出图：python3 tools/cat_planet/boys/a3.py <输出.png> [并排用的别的图...]
"""
import sys
import numpy as np
from PIL import Image

PAL = {
    'h': (222, 212, 244), 'L': (192, 178, 226), 'M': (154, 138, 198), 'D': (116, 100, 160),      # 头发：淡紫四档
    'p': (253, 198, 195), 'q': (170, 122, 124),                                                 # 耳朵里
    'S': (255, 220, 199), 's': (236, 170, 136), 'b': (253, 198, 195),                           # 皮肤、阴影、腮红
    'E': (74, 58, 96), 'I': (96, 206, 196), 'W': (254, 255, 253), 'w': (204, 224, 232),          # 睫毛、瞳仁、白、白的阴影
    'O': (120, 214, 220), 'o': (214, 240, 236), 'K': (62, 68, 88), 'X': (150, 240, 240),         # 单片镜、项圈、灯
    'C': (244, 236, 218), 'c': (216, 204, 190), 'g': (178, 166, 164),                           # 奶白外套三档
    'T': (92, 144, 142), 't': (66, 110, 116), 'u': (46, 80, 94),                                # 青绿裙子三档
    'Y': (232, 198, 108), 'y': (190, 150, 84),                                                  # 黄
    'N': (52, 48, 64), 'n': (30, 28, 38), 'B': (150, 108, 80), 'r': (112, 78, 64),               # 袜子、鞋、夹板
    'P': (250, 248, 240), 'i': (160, 170, 186),
}

ROWS = [
    "........MM......DD.......",
    ".......MpM.....DqD.......",
    ".......MppM...DMqD.......",
    "......MLpLLLLLLLMqD......",
    ".....MLLLLLLLLLLLMD......",
    "....MLLhhLLLLLLLLLMD.....",
    "....MLhLLLLLLMLLLLMD.....",
    "...DMLLLLLLSSMLLLLLMD....",
    "...DMLLLLMSSSSSLMLLMD....",
    "...DMLLLSSSSSSSSSMLMD....",
    "...DMLMSEEESSoEEEoLMD....",
    "..DDMLMbsWISSoWIoOKMD....",
    "..DMMDMSSSSSSOOOOOSMD....",
    ".DMMLDDMSSSSsSSSSSMDD....",
    "DMLLMD.DMSSSSSSSSMD......",
    "DDMLMD...MsssssD.........",
    "..DMMD.CCCKKXKKCCc.......",
    "..DMLDCCCCcWsWWcCcg......",
    "...MLCCCCCcWWWWcCcg......",
    "...YYCCCCCcTWWTcCcg......",
    "..ML.cCCgCcTTTTcCcg......",
    "..DLcCCc.CcTTTTcCcg......",
    "...McCC..CcTTTTcCcg......",
    "...DcCCg.CcTTTTcCcg......",
    "....cgCCgCcYYYYcCcg......",
    ".....ggCSScTTTTcCcg......",
    ".......cSCcTTTTcCcg......",
    ".........CcTTTTccgg......",
    ".........CcTTTTccSS......",
    ".........ccttttcgBBBBr...",
    ".........TTTTTttuBPPPr...",
    ".........TTTTTttuBPiPr...",
    ".......LLTTTTTttuBPPPr...",
    "......LLMTTTTTttuBPiPr...",
    ".....LLM.TTTTTttuBPPPr...",
    "....LLM..TTTTTttuBrrrr...",
    "....LLM.TTTTTTtttu.......",
    "....LLM.TTTTTTtttu.......",
    "....LLMMTTTTTTtttu.LL....",
    "....hLLMTTTTTTtttuLLM....",
    ".....LLMYYYYYYyyyyLLM....",
    ".....MLLLLLLLLLLLLLMM....",
    ".......MMMLLLLLLLMM......",
    ".........NNNNnnnn........",
    ".........BBBBrrrr........",
    "........BBBBBrrrr........",
]


def sprite(rows=ROWS):
    assert len({len(r) for r in rows}) == 1, [len(r) for r in rows]
    a = np.zeros((len(rows), len(rows[0]), 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.': a[y, x] = (*PAL[ch], 255)
    return Image.fromarray(a)


if __name__ == '__main__':
    K = 10; ims = [Image.open(p).convert('RGBA') for p in sys.argv[2:]] + [sprite()]
    H = max(i.height for i in ims) + 4; W = sum(i.width + 8 for i in ims) + 8
    out = Image.new('RGBA', (W, H), (176, 196, 190, 255)); x = 8
    for i in ims: out.alpha_composite(i, (x, H - 2 - i.height)); x += i.width + 8
    out.resize((W * K, H * K), Image.NEAREST).save(sys.argv[1])
    sil = Image.new('RGBA', (W, H), (176, 196, 190, 255)); x = 8                  # 黑剪影：单看轮廓读不读得出姿势
    for i in ims:
        m = i.getchannel('A'); sil.paste((40, 40, 48, 255), (x, H - 2 - i.height), m); x += i.width + 8
    sil.resize((W * K, H * K), Image.NEAREST).save(sys.argv[1].replace('.png', '_剪影.png'))
    print(len(ROWS), len(set(''.join(ROWS))) - 1)
