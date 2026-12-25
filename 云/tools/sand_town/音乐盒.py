"""顺着渠漂过去的音乐盒、木板，和包里的小图标（sand-things）。python3 -B 云/tools/sand_town/音乐盒.py
→ cloud_steam/art/newlook/box/{盒,板}.png、cloud_steam/art/items/{music_box,medicine,noodles,ration,spring}.png；原稿一份在 云/art/sand_town/音乐盒/
盒.png：横着 8 个面（每面转 45 度，0 = 正脸，4 = 背面），竖着 4 格（滚筒和摇把转到哪儿）。一格 24×17，盒底正中在 (12, 16)。
盒子是照一个小立体转出来的，没有近大远小，每个面都是正着看过去的样子。"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; STEAM = ROOT / "cloud_steam"; 原 = ROOT / "云/art/sand_town/音乐盒"
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
W, D, 格宽, 格高 = 16, 9, 24, 17
# 每样料：[亮边, 亮, 中, 暗]
料 = {"木": "d98a58 a4573c 7a3a2c 4c211d", "铜": "ffdf96 e2a24c b06a30 6d3820", "衬": "e7a792 c97f72 a25c57 6f3b3c", "齿": "fff0c0 ffdf96 c98d48 80502c", "滚": "e2a24c b9743a 8a4f2c 562c1e", "黑": "4a2420 35191a 2a1214 200d10"}
料 = {k: [C(c) for c in v.split()] for k, v in 料.items()}


def 体(相):
    """小立体：{(x, y, z): 料}。x 往右，y 往上，z 往里"""
    v = {}
    def 放(x, y, z, m): v[(x, y, z)] = m
    for x in range(W):
        for z in range(D):
            放(x, 0, z, "木")
            if x in (0, W - 1) or z in (0, D - 1):
                for y in range(1, 6): 放(x, y, z, "木")
    for x in (0, W - 1):                                   # 包铜的四个角
        for z in (0, D - 1):
            for y in (0, 1, 5): 放(x, y, z, "铜")
    for x in (7, 8): 放(x, 4, 0, "铜"); 放(x, 3, 0, "铜")          # 搭扣
    for x in range(W):                                     # 盖子竖着开，里头糊着布，磨掉一角
        for y in range(6, 13):
            边 = x in (0, W - 1) or y == 12
            if (x, y) in ((0, 12), (W - 1, 12)): continue
            放(x, y, D - 1, "木"); 放(x, y, D - 2, "木" if 边 or (x, y) in ((13, 10), (14, 10), (14, 9)) else "衬")
    for x in range(2, W - 2):                              # 滚筒：露出来一半，上头的齿跟着转
        for y in range(3, 9):
            for z in range(1, 7):
                r = np.hypot(y - 5.4, z - 3.5)
                if r > 2.7: continue
                齿 = r > 1.7 and x % 3 != 1 and ((0, 2, 1, 3, 0, 1, 3, 2, 1, 0, 2, 3)[x - 2] + y + 相) % 4 == 0      # 一格往上走一行
                放(x, y, z, "齿" if 齿 else "滚")
    a = 相 * np.pi / 2                                      # 摇把：在右边，自己转
    for r in (0, 1, 2): 放(W, int(round(3 + r * np.cos(a))), int(round(4 - r * np.sin(a))), "铜")
    y, z = int(round(3 + 2 * np.cos(a))), int(round(4 - 2 * np.sin(a)))
    放(W + 1, y, z, "齿"); return v


def 面(v, 几):
    """转 几×45 度，正着看"""
    θ = 几 * np.pi / 4; c, s = np.cos(θ), np.sin(θ); out = np.zeros((格高, 格宽, 4), np.uint8); 深 = np.full((格高, 格宽), 99.)
    for py in range(格高):
        y = 格高 - 1 - py
        for px in range(格宽):
            u = px + .5 - 格宽 / 2; 前 = None
            for t in np.arange(-14, 14, .25):               # 从跟前往里走，碰到第一块
                x = u * c - t * s + W / 2; z = u * s + t * c + D / 2; key = (int(np.floor(x)), y, int(np.floor(z)))
                if key in v:
                    m = v[key]; 上空 = (key[0], y + 1, key[2]) not in v; 往里 = 前 and 前[2] != key[2]
                    正 = 前 is None or 前[2] != key[2]; 朝 = (c if 正 else abs(s)) if 几 % 4 else 1
                    级 = 2 if m != "衬" else 1
                    if m == "木" and (key[1] in (2,) and (key[0] * 7 + key[2] * 3) % 5 < 2): 级 = 3      # 木纹
                    if m == "木" and key[1] in (3, 4): 级 = 1 if (key[0] + key[2]) % 7 else 2
                    if m == "滚": 级 = {8: 0, 7: 1, 6: 2}.get(key[1], 3)                # 圆的：上头亮，下头暗
                    if m == "铜": 级 = 1
                    if m == "木" and key[2] >= D - 1 and key[1] > 2 and 几 in (3, 4, 5): 级 = 3 if key[0] in (3, 12) else 2 if key[1] != 9 else 3      # 背面：两道带子，一条板缝
                    if m == "齿": 级 = 1
                    if m == "衬": 级 = 1 if key[1] >= 10 else 2
                    if m == "衬" and key[1] == 11: 级 = 3                              # 盖沿压下来的影子
                    if 上空 and m in ("木", "铜"): 级 = 0
                    if not 正 and 几 % 4: 级 = min(级 + 1, 3)                             # 侧脸背光
                    if y == 0: 级 = 3
                    out[py, px, :3] = 料[m][级]; out[py, px, 3] = 255; break
                前 = key
    return out


def 盒图():
    o = np.zeros((格高 * 4, 格宽 * 8, 4), np.uint8)
    for 相 in range(4):
        v = 体(相)
        for 几 in range(8): o[相 * 格高:(相 + 1) * 格高, 几 * 格宽:(几 + 1) * 格宽] = 面(v, 几)
    return Image.fromarray(o)


def 图(行, 色):
    a = np.zeros((len(行), max(map(len, 行)), 4), np.uint8)
    for y, r in enumerate(行):
        for x, c in enumerate(r):
            if c != ".": a[y, x] = (*C(色[c]), 255)
    return Image.fromarray(a)


# 木板：半截旧船板，一头断了，上头两只钉眼，底下泡得发绿
板 = 图(["...aaaaaaaaaaaaaaaaaaaaaa..",
        ".aabbbbbbbccbbbbbbbbbbbbbba",
        "abbbkbbccbbbbbbbccbbbbkbbb.",
        ".ccccccbbbccccccccccbcccc..",
        "..ddgddddddggddddddddgdd...",
        "....dd..dddddd..ggddd......"], {"a": "d08a5c", "b": "8c4e38", "c": "6b382b", "d": "40231f", "g": "3c4026", "k": "2a1214"})
图标 = {
    "music_box": 图([".aaaaaaaaa.", "abrrrrrrrba", "abRRRRRRRba", "abRRRRRRRba", "bmymmymmymb", "bnnynnynnnbm", "aaaaaaaaaaam", "bbbbbyybbbb.", "bccccyycccb.", "dddddddddd.."],
                   {"a": "d98a58", "b": "a4573c", "c": "7a3a2c", "d": "4c211d", "r": "a25c57", "R": "c97f72", "m": "e2a24c", "n": "b06a30", "y": "ffe6a6"}),
    # 一包药：折好的纸包，细绳十字捆着，露出一点草
    "medicine": 图(["...g.g..", "..tgtg..", ".aaattb.", "aaaatbbc", "tttttttt", "aabbtbcc", "abbbtccd", ".ccdtdd."],
                  {"a": "f0d6a8", "b": "d8ae7c", "c": "b07f58", "d": "80543f", "t": "a13f30", "g": "7f8a4a"}),
    # 一碗面：照 art/newlook/noodle/碗.png 那只，缩成手上拿的
    "noodles": 图([".......ss.", "..YYYYss..", ".YyzyyzYs.", "yyYYzYyyz.", "aaYaaaaaab", "eyYcbcccdd", ".eYcccddd.", "..ecccdd..", "...dddd..."],
                 {"y": "eebf62", "Y": "fff0c0", "z": "b87a34", "s": "9a5238", "a": "e6b088", "b": "c98f6c", "c": "a9604a", "d": "7f3f33", "e": "5a2a26"}),
    # 一包干粮：外头运来的，灰纸压得方方正正，一道黑封条
    "ration": 图(["aaaaaaaaa", "abbbkbbbc", "abbbkbbbc", "bbwwkwbbc", "bbbbkbbcc", "bccckcccd", "ddddddddd"],
                {"a": "c9c0b2", "b": "9d9388", "c": "7b7069", "d": "4c4341", "k": "2e2627", "w": "d9543a"}),
    # 弹簧：立着的，一圈一圈，上头翘出一截
    "spring": 图(["....aab", ".aaab..", "ac..bd.", ".abbd..", "ac..bd.", ".abbd..", "ac..bd.", ".abbd..", "..bbdd."],
                {"a": "ffe0a4", "b": "d09a5c", "c": "9a6440", "d": "6a3d2c"}),
}
if __name__ == "__main__":
    (STEAM / "art/newlook/box").mkdir(parents=True, exist_ok=True); 原.mkdir(parents=True, exist_ok=True); b = 盒图()
    for n, im in {"盒": b, "板": 板}.items(): im.save(STEAM / f"art/newlook/box/{n}.png"); im.save(原 / f"{n}.png")
    for n, im in 图标.items(): im.save(STEAM / f"art/items/{n}.png"); im.save(原 / f"图标_{n}.png"); print(n, im.size)
