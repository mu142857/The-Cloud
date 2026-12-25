"""偷空的摊子第二天早上不出摊（sand-things）：菜铺窗口放下来的草席帘、布摊光架子上剩的绳头。罐子摊用现成的 收摊_条纹棚。
python3 -B 不出摊.py → 云/art/sand_town/不出摊/{菜铺_草席帘,布摊_绳头}.png、位置.json（镇坐标，左上角）。颜色照早上画，迎光的一边在右"""
import json, random
from pathlib import Path
import numpy as np
from PIL import Image
云 = Path(__file__).resolve().parents[2]; 出 = 云 / "art/sand_town/不出摊"; 墙 = 云.parent / "cloud_steam/art/newlook/areas/sand_ji_s4/houses/cai/前墙.png"
C = lambda h: (*(int(h[i:i + 2], 16) for i in (0, 2, 4)), 255)
席 = [C(c) for c in ("b98b66", "a37554", "8c5f45", "764a38", "583229", "3a1f1d")]      # 照菜铺檐上那排草的颜色，亮到暗
X0, Y0, W, H = 30, 37, 71, 62                                                          # 窗口在前墙图里的位置


def 帘():
    洞 = np.array(Image.open(墙).convert("RGBA"))[Y0:Y0 + H, X0:X0 + W, :3].sum(-1) < 150; r = random.Random(7); im = Image.new("RGBA", (W, H)); q = im.load()
    左 = [next((x for x in range(W) if 洞[y, x]), 0) for y in range(H)]; 左 = [min(左[max(0, y - 1):y + 2]) if y < 20 else 1 for y in range(H)]      # 左上角是圆的，照洞口走
    底 = lambda x: 53 + round(2.2 * x / W)                                              # 右边放得低一点，没拉平
    长 = [0] * W
    for y in range(H):
        x = -r.randint(0, 12)
        while x < W:                                                                  # 草秆横着排，一截一截深浅差一点点；隔四行才有一道缝，缝也断断续续
            n = r.randint(8, 20); 深 = r.choice((0, 0, 0, 0, 1)); 缝 = y % 4 == 3 and r.random() < .6
            for u in range(max(0, x), min(W, x + n)):
                if u < 左[y] or u > 69 or y > 底(u): continue
                k = (3 if 缝 else 2 + 深 * (y % 4 != 0)) - (1 if u > 62 and not 缝 else 0) + (2 if y < 11 else 1 if y < 17 else 0)      # 檐底下压着影，右边迎着光
                q[u, y] = 席[max(1, min(5, k))]
            x += n
    for x, y, n in ((20, 24, 7), (44, 31, 9), (8, 40, 6), (27, 45, 8), (50, 47, 6)):          # 几根翘起来的亮草
        for u in range(x, x + n): q[u, y] = 席[1]
    for cx in (12, 35, 58):                                                           # 三道穿席子的绳，隔三行露一个结
        for y in range(H):
            if q[cx, y][3]: q[cx, y] = 席[1 if y % 8 == 2 and y > 16 else 4 if y % 2 or y < 17 else 3]
    for x in range(1, 69):                                                            # 底下没放完的那截，卷成一条
        b = 底(x)
        for d, k in enumerate((4, 1, 1, 2, 3, 5)):
            y = b - 1 + d
            if y < H: q[x, y] = 席[k if x % 23 not in (12, 13) else (4, 0, 0, 1, 4, 5)[d]]
    for y in range(底(68) - 1, min(H, 底(68) + 5)): q[69, y] = 席[2]                    # 卷头
    return im


绳头 = """
.k........................................k..............
.r........................................rR.............
.r....................k...................r.r............
.R....................rppq................r.R............
.r....................rpPpq...............R..............
..r...................RpPpq...............r..............
..R....................ppPq...............r..............
..r....................qpPp................r.............
.......................qpPp................R.............
........................ppPq.............................
........................qpPq.............................
.........................pPp.............................
.........................qpP.............................
..........................pPq............................
..........................qp.............................
...........................p.............................
"""


def 绳():
    l = 绳头.strip("\n").split("\n"); 键 = {"k": C("8c6648"), "r": C("a98260"), "R": C("7a5744"), "p": C("cf9280"), "P": C("e2ab92"), "q": C("a8705f")}
    im = Image.new("RGBA", (max(map(len, l)), len(l)))
    for y, row in enumerate(l):
        for x, k in enumerate(row):
            if k != ".": im.putpixel((x, y), 键[k])
    return im


if __name__ == "__main__":
    出.mkdir(parents=True, exist_ok=True); a, b = 帘(), 绳(); a.save(出 / "菜铺_草席帘.png"); b.save(出 / "布摊_绳头.png")
    (出 / "位置.json").write_text(json.dumps([
        {"layer": "不出摊_草席帘", "pic": "菜铺_草席帘.png", "at": [8780 + 37 + X0, -292 + 487 + Y0], "size": list(a.size), "over": ["main", 5], "look": "new", "fades": "sand_ji_s4/cai", "unless": "here_greens_seller", "under": "菜铺檐棚"},
        {"layer": "不出摊_绳头", "pic": "布摊_绳头.png", "at": [7200, 202], "size": list(b.size), "over": ["main", 5], "look": "new", "unless": "here_cloth_seller"}], ensure_ascii=False, indent=1) + "\n")
    print(a.size, b.size)
