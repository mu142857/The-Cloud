"""集市老桥那批新图怎么贴：newlook_art.py、jing_make.py、src_check.py 共用。源图在 云/art/sand_town/逆光/集市/（桥、街面）、沙漠房子/成品/集市/（摊子、棚、小物件，件.json）和 逆光/集市小件/（桥底下的摊子、别的小物件，件.json）。
画样张时从后往前是：cliff → 后排和房子（先后 60 以下）→ main → lower → 先后 60 起的 → 人。游戏里房子在 main 前面、lower 在 main 后面，改次序会牵动整颗星球，所以在图上动手，画面一个像素不差：
  flat()   main 里被 lower 压住的地方，换成 lower 的颜色（轮廓不动，地面高低表照量）
  under()  该在桥后头的（房子、檐布、绳子），被桥挡住的像素抠掉。写信的左上角让拱石盖住、茶馆的屋顶让露台盖住，都是这么来的"""
import json
from functools import lru_cache
from pathlib import Path
import moved
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
LAND = ROOT / "../云/art/sand_town/逆光/集市"
THINGS = ROOT / "../云/art/sand_town/沙漠房子/成品/集市"
CORNER = (1960, 460)                                     # 集市.json 的坐标减这个 = 「槐树下」的坐标
RECT = {b: tuple(q) for b, q in json.loads((LAND / "位置.json").read_text())["块"].items()}
PIECE = json.loads((THINGS / "件.json").read_text())
LATE = ROOT / "../云/art/sand_town/沙漠房子/待审/集市"     # 过了审、原图还没换的，先用这儿的：桥底木/抠好的/<块>_lower（斜撑、木柱，集市_桥底木.py），坡背土/<块>_main（两道坡背后的土，集市_坡背土.py），各有一夹加过工的压在前头（_高柱、_东口）。集桥.py 重跑过要再跑这几个
LATER = json.loads((LATE / "件.json").read_text())
PIECE = dict(sorted((PIECE | {n: LATER[n] for n in ("鼓楼_望杆", "东口旧车门")}).items(), key=lambda q: q[1]["先后"]))      # 两件新的，待审过了的
PASSED = lambda n: n.startswith(("后排_", "后楼_")) or n in ("鸽子塔", "鼓楼_望杆", "东口旧车门")      # 这几张用 LATE 里的
SMALL = ROOT / "../云/art/sand_town/逆光/集市小件"       # 桥底下的摊子、屋里和两头的小物件（sand-things），名字就是 id，件.json 写着哪一块、块里哪儿
LITTLE = json.loads((SMALL / "件.json").read_text())
SAME = {"鼓楼顶的木箱": "鼓楼_箱"}                      # 小物件在那边叫别的名字
MOVED = ROOT / "../云/art/sand_town/踩上去会动/集市/抠好的"      # 梯子、挂铺归 scripts/hang.gd 画，这几张里没有它们（云/tools/sand_town/踩上去会动/拆集市.py）
ON = (ROOT / "art/newlook/踩上去会动/集市/件.json").exists()      # 零件拷进游戏了才用拆过的，不然梯子会凭空不见
thing = lambda n: LATE / f"{n}.png" if PASSED(n) else MOVED / f"{n}.png" if ON and (MOVED / f"{n}.png").exists() else THINGS / f"{n}.png"
town = lambda at: [at[0] - CORNER[0], at[1] - CORNER[1]]
SPAN = (min(q[0] for q in RECT.values()), min(q[1] for q in RECT.values()), max(q[0] + q[2] for q in RECT.values()), max(q[1] + q[3] for q in RECT.values()))


@lru_cache(None)
def pic(blk, n):
    f = LAND / blk / f"{n}.png"
    if ON and (MOVED / f"{blk}_{n}.png").exists(): f = MOVED / f"{blk}_{n}.png"
    cut = "抠好的" if ON else ""
    for q in (LATE / "桥底木" / cut / f"{blk}_{n}.png", LATE / f"坡背土/{blk}_{n}.png", LATE / "桥底木_高柱" / cut / f"{blk}_{n}.png", LATE / f"坡背土_东口/{blk}_{n}.png", *([ROOT / f"../云/art/sand_town/两种地二/{blk}/lower.png"] if n == "lower" else [])):      # 最后一条：桥根的石头接土（sand-land），main 在 moved.py 的 FOOT 里
        if q.exists():
            assert n != "main" or moved.held(f) != f or f.stat().st_mtime < q.stat().st_mtime, f"{f} 比 {q} 新：先跑 云/tools/sand_town/沙漠房子/集市_坡背土.py，不然新改的会被旧底图盖回去"
            f = moved.held(q)
    if not f.exists(): return None
    a = np.array(Image.open(f).convert("RGBA")); assert a.shape[:2] == RECT[blk][3:1:-1], f
    return a


def flat(blk):
    a, b = pic(blk, "main").copy(), pic(blk, "lower")
    if b is not None: m = (a[..., 3] > 0) & (b[..., 3] > 0); a[m] = b[m]
    return Image.fromarray(a)


@lru_cache(None)
def bridge():
    """整座桥（main、lower）实的地方"""
    x0, y0, x1, y1 = SPAN; m = np.zeros((y1 - y0, x1 - x0), bool)
    for blk, (x, y, w, h) in RECT.items():
        for n in ("main", "lower"):
            if pic(blk, n) is not None: m[y - y0:y - y0 + h, x - x0:x - x0 + w] |= pic(blk, n)[..., 3] > 0
    return m


def under(im, at):
    """at = 左上角，集市.json 的坐标"""
    a = np.array(im.convert("RGBA")); x, y = at[0] - SPAN[0], at[1] - SPAN[1]; b = bridge(); u, v = max(-x, 0), max(-y, 0)
    m = b[y + v:y + a.shape[0], x + u:x + a.shape[1]]; a[v:v + m.shape[0], u:u + m.shape[1]][m] = 0
    return Image.fromarray(a)
