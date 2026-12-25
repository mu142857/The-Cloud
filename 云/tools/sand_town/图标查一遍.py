"""包里图标查一遍以后重画的（sand-things）：干粮改成粗布包，通勤卡改成晒褪色的旧卡，弹簧、铜铃的大图去掉蓝灰。
python3 -B 图标查一遍.py 画  → 云/art/sand_town/图标/{小,大}/<名>.png。旧图不动
python3 -B 图标查一遍.py 装  → 小的拷进 cloud_steam/art/items/，大的拷进 cloud_steam/art/steal/新/（pack_sheets.py 跑过以后要再装一次，它会把旧的通勤卡拷回来）"""
import shutil, sys
from pathlib import Path
from PIL import Image
云 = Path(__file__).resolve().parents[2]; 出 = 云 / "art/sand_town/图标"; STEAM = 云.parent / "cloud_steam/art"
C = lambda h: (int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
# 粗布：亮到暗；绳；饼：亮到暗。比主角的脸暗一档，黄灰
布 = [C(c) for c in ("bc9a70", "a07e5a", "7e6248", "5a4436")]; 绳 = [C(c) for c in ("ceb488", "8c7048", "4e3a2c")]; 饼 = [C(c) for c in ("d6994e", "b4703a", "824828")]
键 = dict(zip("abcdrRkpqo", 布 + 绳 + 饼))


def 小干粮():
    图 = ["..r.R.pp.", ".aarabqpp", "aaarbbbqo", "rrrRrrrRR", "abbrbbccd", "bbbrbccdd", ".ccRccdd."]
    im = Image.new("RGBA", (9, 7)); [im.putpixel((x, y), 键[k]) for y, l in enumerate(图) for x, k in enumerate(l) if k != "."]; return im


def 大干粮():
    im = Image.new("RGBA", (30, 28)); q = im.load()
    def 点(x, y, c):
        if 0 <= x < 30 and 0 <= y < 28: q[x, y] = c
    for y in range(16):                                             # 烤饼：一张厚圆饼，从布口后头露出上半边
        for x in range(30):
            d = ((x - 18.5) ** 2 + (y - 11) ** 2) ** .5
            if d < 9.2: 点(x, y, 饼[2] if d > 7.8 and x + y > 27 else 饼[0] if x + y < 25 else 饼[1])
    for x, y in ((15, 5), (16, 5), (20, 4), (21, 7), (22, 7), (18, 8), (24, 10), (13, 8)): 点(x, y, 饼[2] if x > 17 else 饼[1])      # 烤糊的点
    左 = [10, 7, 5, 3, 2, 1, 1, 0, 0, 0, 0, 0, 1, 1, 2, 3, 5]; 右 = [13, 16, 19, 22, 25, 27, 28, 28, 28, 28, 28, 28, 28, 27, 26, 25, 22]
    for i, (a, b) in enumerate(zip(左, 右)):                          # 布包：上头鼓、底下坐平。左上亮，右下暗，一块一块的
        for x in range(a, b + 1): k = x * .6 + i * 1.25; 点(x, 10 + i, 布[0 if k < 9.5 else 1 if k < 19 else 2 if k < 28 else 3])
    for i in range(6): [点(x, 10 + i, 布[0]) for x in range(右[i] - 1, 右[i] + 1)]; 点(右[i] - 1, 11 + i, 布[2]); 点(右[i] - 2, 11 + i, 布[2])      # 布口翻出来的边，底下压着影
    for 褶, c in ((((4, 23), (5, 22), (6, 22)), 2), (((8, 25), (9, 24)), 2), (((21, 24), (20, 23), (19, 23)), 3), (((25, 21), (24, 21)), 3), (((5, 14), (6, 13)), 1)): [点(x, y, 布[c]) for x, y in 褶]
    for x in range(29):                                             # 麻绳：横一道、竖一道，上亮下暗
        y = 18 - round(abs(x - 13) ** 2 / 110)
        if q[x, y][3]: 点(x, y, 绳[0] if x < 19 else 绳[1]); 点(x, y + 1, 布[2] if x < 13 else 绳[2])
    for y in range(10, 27):
        if q[13, y][3]: 点(12, y, 绳[0] if y < 22 else 绳[1]); 点(13, y, 布[2] if y < 17 else 绳[2])
    for x, y, k in [(x, y, 0) for x in (10, 11, 12) for y in (17, 18)] + [(13, 17, 1), (13, 18, 1), (11, 19, 1), (12, 19, 1), (13, 19, 2)]: 点(x, y, 绳[k])      # 绳结
    for x, y, k in ((9, 16, 0), (8, 15, 0), (7, 14, 0), (6, 14, 0), (5, 15, 0), (5, 16, 1), (6, 17, 1), (7, 17, 1), (14, 16, 0), (15, 15, 0), (16, 14, 0), (17, 14, 0), (18, 15, 1), (18, 16, 1), (17, 17, 1), (16, 17, 1), (10, 20, 1), (9, 21, 1), (8, 22, 1), (14, 20, 1), (15, 21, 1)): 点(x, y, 绳[k])      # 两只耳朵，两根绳头
    return im.crop(im.getbbox())


def 换(路, 表):
    im = Image.open(路).convert("RGBA"); q = im.load(); 表 = {C(a): C(b) for a, b in (p.split(">") for p in 表.split())}
    for y in range(im.height):
        for x in range(im.width): q[x, y] = 表.get(q[x, y], q[x, y])
    return im


def 小卡(): return 换(云 / "art/items/commute_card.png", "a39c93>a58a66 c9c2b8>c4a87c 7a726b>7a6048 3d3937>8c4630 efe6d3>d8c296 b9ad9b>b0966e a8574a>6a4a38 5f5954>5a4434")


def 大卡():
    im = 换(云 / "art/steal/item_commute_card.png", "8eaa9a>b0966e c4d6c6>d0b688 c67c3a>9a4e34 3e5850>5c4434 e8a458>b86a44 e8b65a>b0966e a67036>b0966e ffecb0>b0966e 648276>8a6e50 4e6c62>745840 ac96a4>9a7a5a"); q = im.load(); w, h = im.size
    for x, y, c in [(x, y, "3a2820") for x in (4, 5) for y in (4, 5)] + [(3, 4, "8a6e50"), (4, 3, "8a6e50"), (6, 5, "d0b688"), (5, 6, "d0b688")]: q[x, y] = C(c)      # 打过的孔
    for x, y in ((9, 9), (10, 9), (17, 10), (21, 9), (13, 10)): q[x, y] = C("b0966e")                       # 那道红条磨掉的地方
    for i in range(4):                                              # 右上角折过，左下角缺一点
        for x in range(w - 4 + i, w): q[x, i] = C("d0b688") if x == w - 4 + i else (0, 0, 0, 0)
    for x, y in ((0, h - 1), (0, h - 2), (1, h - 1), (2, h - 1)): q[x, y] = (0, 0, 0, 0)
    for k in range(6): q[15 + k, 15 - k // 2] = C("cab084")                                              # 一道白折痕
    return im


def 木牌():      # 面铺檐下挑的那块，原来是蓝布幌：两块旧板拼的，两根短绳吊在墙里挑出来的木杆上，漆褪了。15×27，和原来一样大
    牌 = {"a": "a08670", "b": "866d5a", "c": "705948", "d": "563f35", "e": "3e2c28", "r": "9a7c54", "s": "5e4634", "w": "cbae88", "v": "ab8f70"}
    图 = ["dcccbccccbcccbb", "..r.......r....", "..s.......s....", ".aaaaaaaaaaaad.", "abbbbbbabbbbbcd", "abbbbbbbbbbbbcd", "abbbbbbbbbbbbcd", "abbwbbbwbbbbbcd", "abbwwbbwwbbbbcd", "acbbwwbbwwbbbcd", "abbbbwbbbwbbbcd", "abbbwwbbwwbbccd",
         "abbbwbbbwbbbbcd", "abbbbbbbbbbbbcd", "acwwwwwwwwwvbcd", "ddwwwwwwwwwvddd", "abbwwwwwwwvbbcd", "abbwwwwwwwvbbcd", "abbbwwwwwvbbbcd", "abbbbwwwvbbbbcd", "abbbbbbbbbbbbcd", "abbbbbbbbbbbbcd", "abcccbbbbbbbbcd", "abbbbbbbbbbbbcd", "abbbbbbbbbbbccd", "bcccccccccccd..", ".ddddddddddd..."]
    im = Image.new("RGBA", (15, 27)); [im.putpixel((x, y), C(牌[k])) for y, l in enumerate(图) for x, k in enumerate(l) if k != "."]; return im


小 = {"ration": 小干粮, "commute_card": 小卡}
大 = {"ration": 大干粮, "commute_card": 大卡,
     "spring": lambda: 换(云 / "art/steal/item_spring.png", "484a5a>6a3d2c a4aab2>c48c52 dce2e2>f0c888 262634>3a211a ba6838>9a6440"),
     "copper_bell": lambda: 换(云 / "art/steal/item_copper_bell.png", "484a5a>5a3c2c 5a464a>4a2e24")}
if __name__ == "__main__":
    for 夹, 表, 去 in (("小", 小, STEAM / "items"), ("大", 大, STEAM / "steal/新")):
        (出 / 夹).mkdir(parents=True, exist_ok=True)
        for n, f in 表.items():
            p = 出 / 夹 / f"{n}.png"; 名 = n if 夹 == "小" else f"item_{n}"
            if sys.argv[1:] == ["装"]: shutil.copy(p, 去 / f"{名}.png"); print("装", 去.name, 名)
            else: im = f(); im.save(p); print(夹, n, im.size)
    p = 出 / "热碗木牌.png"
    if sys.argv[1:] == ["装"]: shutil.copy(p, 云 / "art/sand_town/逆光/标杆_镇里/件/面铺布幌.png"); print("装 热碗木牌：再跑 装图.sh")
    else: 木牌().save(p)
