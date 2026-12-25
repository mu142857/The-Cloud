"""十个人脚边各搁一样跟他过的日子有关的小东西（sand-things）。不描边，亮边在上，底下压一条影子；不是能捡的，别画得和包里的图标一样。
python3 -B 手边.py → 云/art/sand_town/手边/<谁>.png、位置.json（stream.gd 的 wide，镇坐标，左上角；when 照 world.json 那个人在的时段）"""
import json
from pathlib import Path
from PIL import Image
云 = Path(__file__).resolve().parents[2]; 出 = 云 / "art/sand_town/手边"; 戏 = 云.parent / "cloud_steam"
色 = {"草": "e2bf82 c49a5c 94683c 5e3c26", "布": "b8644a 8a4034", "瓜": "8f9a4a 66743a 46502c f0c08a d8925e 3a2018", "纸": "f4e6c6 dcc49c b0906c 8a6a50 b0503c", "石": "a8846c 7c5a4c 543a34", "墨": "6a5048 46322e 2c1e1e c89a60", "陶": "d08a5c a86040 7a402e 4c2820", "水": "a8b4a0 6e7c70", "砾": "d8b498 a07c68 6e5044"}
P = {}
for 组, 串 in (("ABCD", "草"), ("EF", "布"), ("GHIJKL", "瓜"), ("MNOPQ", "纸"), ("RST", "石"), ("UVWX", "墨"), ("abcd", "陶"), ("ef", "水"), ("jkl", "砾")): P |= dict(zip(组, 色[串].split()))
画 = {
"檐哥": """
...........EE....
..EE......EFFE...
.EFFE.....F..FA..
.F..FA...AABBBBA.
AABBBBA..BBBBBBBB
BBBBBBBB.CCCCCCC.
CCCCCCC..........
""",                                        # 草鞋脱下来摆齐，鞋头朝外
"瞌叔": """
.........J....
G.......JK..G.
GJL...JJKKJ.H.
HGJKJKKJL.JGH.
.HGGHHGG.JGHI.
..HHIHH.GHHI..
""",                                        # 看瓜的，自己先吃了两块
"小职员": """
.....RRS......
....RRSSST....
....SSSTTT....
..MMMMMMMMMMN.
.MNNQQNNNNNNO.
.OMMMMMMMMMMMN
MMNNNNNQNNNNO.
.OOMMMMMMMMMNO
.NNNNNNNNNNOP.
""",                                        # 带回来没填完的单子，拿石头压着
"写信的": """
..X..............
..X..............
...X.............
.UUXU......MM....
.VUVV.....MMNN...
UVVVVW.MM.NMNOO..
VVVWWW.MNNNONOP..
.VWWW..NOP.OOP...
""",                                        # 墨水瓶，两团写坏的
"小渠": """
.....M.......
....MMN......
....MMNO.....
M..MMMNNO..MN
MMMMMNNNNNNN.
.NNQNNNQNNO..
..OOOOOOOP...
""",                                        # 拿旧单子折的船
"没人要的鹅": """
a................
bab..............
cbba...eG.H...a..
.cbbaeeeGHeeeab..
.cbbbbbbbbbbbbc..
..cbbbbbbbbccc...
...cccccccccd....
""",                                        # 破罐子底，有人给它倒了水，扔了两片菜叶
"漂姐": """
...MMMMMMMMMMMMMMMMM....
..MMMNNNNNNNNNNNNNNNO...
..NNOOOOOOOOOOOOOOOOP...
.MMMMMMMMMMMMMMMMMMMMMN.
.MNNNNNNNMNNNNNNNNNNNNO.
.PNNOOOOOOOONNNOOOOOOOP.
MMMMMMMMMMMMMMMMMMMMMMN.
MNNNNNNNNNNNNMMNNNNNNNNO
.OOOOOOOPOOOOOOOOOOOPPP.
""",                                        # 漂好叠起来的布
"豆子": """
.......................
..jj...................
.jjkk......jjj.........
jjkkkl....jjkkk....jjk.
.kkll.....kkkll....kkl.
""",                                        # 等着扔的石子，一排
"糖嫂": """
.A.......P..
.B..QP...N..
..B.QP..O...
..B..N..O...
...B.O.B....
..aaaaaaab..
..ddddddddc.
...bbbbccc..
..abbbbbccd.
.abbbbbbbccd
.bbbbbbbcccd
..bbbbbcccd.
...cccccdd..
""",                                        # 卖空了的糖罐，插着舔过的签子，有一根还剩一点红
"数哥": """
.A......A...........
.B..A..AB......A.A..
.B..B..BC..A..AABAA.
.C..B..C..AB..ABABA.
.C..C..C..B...BEEEB.
.C..C..C.BB...CFFFC.
.C..C.CC.C....CCBCC.
.C..C.C..C....CCCCC.
""",                                        # 数人用的竹签：四根插着，一把捆着
}
def 图(s):
    行 = s.strip("\n").split("\n"); im = Image.new("RGBA", (max(map(len, 行)), len(行)))
    for y, r in enumerate(行):
        for x, c in enumerate(r):
            if c != ".": h = P[c]; im.putpixel((x, y), (*bytes.fromhex(h), 255))
    return im
def 影(im):
    """贴地一条影子，两头比东西宽一格，再淡一条"""
    底 = [x for x in range(im.width) if any(im.getpixel((x, y))[3] for y in range(max(0, im.height - 2), im.height))]; o = Image.new("RGBA", (im.width + 4, im.height + 2))
    for x in 底:
        for dx in (-1, 0, 1): o.putpixel((x + 2 + dx, im.height), (46, 22, 20, 150))
        for dx in (0, 1): o.putpixel((x + 2 + dx, im.height + 1), (46, 22, 20, 60))
    o.alpha_composite(im, (2, 0)); return o
def 借():
    """一只现成的碗，上头扣一只小碟：有人给焦叔送来的饭；郎中熬好的药"""
    碗 = Image.open(next((戏 / "art/newlook").rglob("碗.png"))).convert("RGBA"); 碗 = 碗.crop((碗.width // 2, 0, 碗.width, 碗.height)); 碗 = 碗.crop(碗.getbbox()); 碟 = 图("""
......aa......
...aaabbbbc...
.abbbbbbbcccd.
bbbccccccccddd
"""); o = Image.new("RGBA", (碗.width, 碗.height + 3)); o.alpha_composite(碗, (0, 3)); o.alpha_composite(碟, ((碗.width - 碟.width) // 2, 0)); yield "焦叔", o; yield "郎中", o
全天 = ["morning", "noon", "afternoon", "evening"]
待审 = ("郎中", "糖嫂")      # 审过了从这儿拿掉，再跑一遍，它们就进 位置.json
摆 = {"檐哥": (1190, 280, -36, ["morning"]), "瞌叔": (3800, 407, -27, ["morning"]), "小职员": (-568, 403, 33, ["evening"]), "写信的": (9102, 528, -29, ["evening"]), "小渠": (2900, -1140, 22, ["evening"]),
     "漂姐": (104, 180, 34, 全天), "糖嫂": (7360, 292, -19, ["evening"]), "没人要的鹅": (7412, 968, 26, ["morning", "evening"]), "豆子": (896, 400, 21, ["noon"]), "焦叔": (1680, 394, 31, 全天[:3]), "数哥": (1236, 400, -32, ["afternoon"]), "郎中": (7248, 638, 27, ["evening"])}      # 脚的位置，东西的当中往右几像素
if __name__ == "__main__":
    出.mkdir(exist_ok=True); L = []; 等 = []
    for 谁, im in [*((n, 图(s)) for n, s in 画.items()), *借()]:
        im = 影(im); im.save(出 / f"{谁}.png"); x, y, d, t = 摆[谁]
        (等 if 谁 in 待审 else L).append({"layer": "手边_" + 谁, "pic": f"{谁}.png", "at": [x + d - im.width // 2, y - im.height + 2], "size": list(im.size), "over": ["main", 5], "look": "new", "when": t})
    for 名, 表 in (("位置", L), ("位置_待审", 等)): (出 / f"{名}.json").write_text("[\n " + ",\n ".join(json.dumps(q, ensure_ascii=False) for q in 表) + "\n]\n")
    print({q["layer"][3:]: q["size"] for q in L})
