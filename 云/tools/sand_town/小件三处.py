"""别的会话要的小件（sand-things）。不描边、不带字。
python3 -B 小件三处.py → 云/art/sand_town/小件三处/
  罐子摊的碗.png    两格 12×8：碗里有陶片、空碗（sand-police 的 pickings.gd）
  渠尾_木板.png、渠尾_竹竿.png    隔天有人在歪掉的石墩旁边搭的（sand-lift）
  罐_<几>_记.png    水铺罐子队身上的记号，画布和 art/newlook/jar_line/罐_<几>.png 一样大，左上角对齐盖上去"""
from pathlib import Path
from PIL import Image
from 手边 import 云, 戏
出 = 云 / "art/sand_town/小件三处"; 出.mkdir(exist_ok=True)
P = dict(zip("abcdeABCDmnopWXYZrstu", "d29a72 a86a4a 86503a 5e3426 351a16 e8c8a4 c88e68 9c5a40 6a3a2c 8a6648 644634 452e24 2e1e1a e6cc9c bc9866 8a6644 5e4230 8c5a38 6a3e28 4e2c1e a87448".split()))
def 图(s, w=0, h=0):
    行 = s.strip("\n").split("\n"); im = Image.new("RGBA", (w or max(map(len, 行)), h or len(行)))
    for y, r in enumerate(行):
        for x, c in enumerate(r):
            if c != ".": im.putpixel((x, y), (*bytes.fromhex(P[c]), 255))
    return im
def 碗():
    满 = 图("""
.....AA.....
..CBABBD.BC.
.CBBDCDABBCa
baDCDBBCDCab
.bbaaaaaabb.
.cbbbbbbbbc.
..ccbbbbcc..
...ddddddd..
"""); 空 = 图("""
............
............
.aaaaaaaaaa.
beeeeeeeeeeb
.bbaaaaaabb.
.cbbbbbbbbc.
..ccbbbbcc..
...ddddddd..
"""); o = Image.new("RGBA", (24, 8)); o.paste(满, (0, 0)); o.paste(空, (12, 0)); o.save(出 / "罐子摊的碗.png"); return o
def 木板():
    """一块泡过水的旧板，一头高一头低，两道绳子勒着，底下垂着水草"""
    w, h = 46, 12; im = Image.new("RGBA", (w, h)); q = im.load()
    for x in range(w):
        t = 1 + x * 4 // w
        if x < 1 or x > w - 2: t += 1
        for k, c in enumerate("mnnoo"):
            if (x in (0, w - 1)) and k in (0, 4): continue
            纹 = c if not ((x * 7 + k * 5) % 13 == 0 and k in (1, 2)) else "o"
            q[x, t + k] = (*bytes.fromhex(P[纹]), 255)
        if x % 11 in (3, 4, 5) and x < 40: q[x, t] = (*bytes.fromhex("a88660"), 255)      # 磨亮的边，断断续续
    for x0 in (9, 35):
        t = 1 + x0 * 4 // w
        for dx in (0, 1):
            for k in range(-1, 6): q[x0 + dx, t + k] = (*bytes.fromhex(P["Y" if dx == 0 else "Z"] if k < 3 else P["Z"]), 255)
    for x, n in ((18, 2), (19, 3), (20, 1), (27, 2), (28, 1)):
        t = 1 + x * 4 // w + 5
        for k in range(n): q[x, min(h - 1, t + k)] = (*bytes.fromhex("4a5430" if k else "66703c"), 255)
    im.save(出 / "渠尾_木板.png"); return im
def 竹竿():
    im = 图("""
..W..........
..X..........
..XWWX.......
.YWXXXWX.....
..XYYXXXWW...
..XZ.YYXXXX..
..Y...ZYYXY..
..X.....ZY...
..X..........
..Y..........
..X..........
..X..........
...X.........
...X.........
...Y.........
...X.........
...X.........
...X.........
...Y.........
...Y.........
...Y.........
...Y.........
...Z.........
...Z.........
..oZn........
.nooom.......
"""); im.save(出 / "渠尾_竹竿.png"); return im
记 = {0: (3, 1, "XWWWXWWXYYX\n.YXXYXXYZY.\n.......XW..\n.......YX..\n........Y.."), 1: (3, 1, "XWWXWWYX\n.YXXYYZ.\n..XW....\n..YX....\n...Y...."), 2: (5, 5, "XWWXWWYX\n.YXYXYZ.\n....XW..\n....YXX.\n.....Y.."),
     4: (3, 1, "XWWWXWWYX\n.YXXYXYZ.\n..WX.....\n..XY.....\n..Y......"), 3: (3, 8, ".W.W.W.\n.X.W.X.\n.X.X.XW\nWXXXXX.\n.XXXXY.\n..XXY..")}      # 0、1、2、4 罐颈上系一截布；3 没有颈子，抹一个泥手印
def 记号():
    out = []
    for i, (x, y, s) in 记.items():
        罐 = Image.open(戏 / f"art/newlook/jar_line/罐_{i}.png").convert("RGBA"); im = Image.new("RGBA", 罐.size); im.paste(图(s), (x, y)); im.save(出 / f"罐_{i}_记.png"); out.append((i, 罐, im))
    return sorted(out, key=lambda t: t[0])
if __name__ == "__main__": 碗(); 木板(); 竹竿(); 记号()
