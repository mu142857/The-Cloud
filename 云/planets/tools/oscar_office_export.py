"""见习律师事务所：把屋子拆成能动的层，连同人物和桌面近景一起写到 planets/art/oscar/office/，尺寸写进 office.json。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_office_export.py [room|people|bench]
在 云/ 下跑，不写参数就全出，大约两分钟。灯有六种样子：关着、亮着、晃到左边两档、晃到右边两档。
"""
import copy
import json
import sys

import numpy as np
from PIL import Image

import oscar_office_art as art
import oscar_office_bench as bench
import oscar_office_people as people
from oscar_office_kit import FLOOR, H, W, Light, over

OUT = art.ROOT / "planets/art/oscar/office"; OUT.mkdir(parents=True, exist_ok=True)
TILT = [None, 0, -4, -8, 4, 8]              # None 是关灯
META = OUT / "office.json"


def lights():
    board = np.zeros((H, W), bool); board[art.DESK[2] + 1:art.DESK[2] + 4, art.DESK[0]:art.DESK[1]] = True; out = []
    for t in TILT: L = Light(0.0 if t is None else 1.0, t or 0); L.cast(board); out.append(L)
    return out


def flat(ks, L, box):
    """几层压成一张 RGBA，裁一块。"""
    o = np.zeros((H, W, 4), np.uint8)
    for k in ks:
        c = k if isinstance(k, np.ndarray) else k.color(L); m = c[..., 3] > 0; o[m] = c[m]
    x0, y0, x1, y1 = box; return o[y0:y1, x0:x1]


def save(name, cells, cols=None):
    """cells 一样大，从左到右、从上到下排。返回一格多大。"""
    h, w = cells[0].shape[:2]; cols = cols or len(cells); rows = -(-len(cells) // cols); o = np.zeros((rows * h, cols * w, 4), np.uint8)
    for i, c in enumerate(cells): o[i // cols * h:i // cols * h + h, i % cols * w:i % cols * w + w] = c
    Image.fromarray(o).save(OUT / f"{name}.png", optimize=True); return dict(cell=[w, h], cols=cols, n=len(cells))


def room():
    J = {}; LS = lights(); on, off = LS[1], LS[0]; wall, shelf, back, rope, ground, desk, things, stand = art.wall(), art.shelf(), art.back_things(), art.rope(), art.ground(), art.desk(), art.desk_things(), art.lamp_stand()
    full = (0, 0, W, H); a, b, c, d = art.DOOR; wall.m[b:d - 2, a:c] = 0
    J["back"] = save("back", [flat([wall, shelf, back, rope, ground], L, full) for L in LS], 1)
    box = (164, 186, 308, 230); J["desk"] = save("desk", [flat([desk, things], L, box) for L in LS], 1) | dict(at=box[:2])
    box = (204, 140, 272, 192); heads = [flat([stand, art.lamp_head(t is not None, t or 0)], L, box) for t, L in zip(TILT, LS)] + [flat([stand, art.lamp_head(v, 0, 4)], LS[v], box) for v in (0, 1)]
    J["lamp"] = save("lamp", heads) | dict(at=box[:2])
    box = (126, 12, 240, 72); sw = [-.10, -.066, -.033, 0, .033, .066, .10]; J["tube"] = save("tube", [flat([art.tube_light(s)], L, box) for L in (off, on) for s in sw] + [flat([art.tube_light(0, 1)], L, box) for L in (off, on)], 8) | dict(at=box[:2], turns=7)
    box = (344, 52, 478, 146); J["blinds"] = save("blinds", [flat([art.blinds(v)], L, box) for L in (off, on) for v in (0, .8, 1.7, 2.6, 3.4)], 5) | dict(at=box[:2])
    cells, at = [], []
    for i, s in enumerate(art.SHEETS):
        y = np.interp(s[0], art._ROPE[:, 0], art._ROPE[:, 1]); at.append([int(s[0]) - 18, int(y) - 6])
        for L in (off, on):
            for j in range(9): cells.append(flat([art.sheet(i, (j - 4) * .09)], L, (at[-1][0], at[-1][1], at[-1][0] + 36, at[-1][1] + 32)))
    J["sheets"] = save("sheets", cells, 18) | dict(at=at)
    box = (182, 166, 216, 191); J["phone"] = save("phone", [flat([art.phone(u)], L, box) for L in (off, on) for u in (0, 3, 7)]) | dict(at=box[:2])
    box = (172, 200, 214, 224); J["drawer"] = save("drawer", [flat([art.drawer(u)], L, box) for L in (off, on) for u in (1, 2, 3)]) | dict(at=box[:2])
    box = (242, 164, 304, 230); J["heap"] = save("heap", [flat([k], on, box) for k in (art.heap(), art.draped(), art.two_slips(1), art.two_slips(2))]) | dict(at=box[:2])
    box = (a - 2, b - 2, c + 2, d + 2); J["door"] = save("door", [flat([art.door_leaf(v)], off, box) for v in (0, .22, .5, .78, 1)]) | dict(at=box[:2])
    box = (0, 186, W, H); J["near"] = save("near", [flat([art.near()], L, box) for L in (off, on)], 1) | dict(at=box[:2])
    # 椅子拖到哪就在哪打光：每 8 格一张，正着一张、被拽歪一张
    xs = list(range(0, 233, 8)); cells = []; st = art.stool_hero()
    front = Light(1.0)                          # 推出来以后在桌子前头，桌面的影子落不到它
    for tilt in (0, 1):
        for dx in xs:
            k = art.K()
            for q in ("m", "l", "n", "take"):
                v = np.roll(getattr(st, q), dx, 1)
                if tilt: v = np.stack([np.roll(r, int(round((FLOOR - y) / 60 * 5)) if 150 < y < FLOOR else 0) for y, r in enumerate(v)])
                setattr(k, q, v)
            x0 = 155 + dx - 38; cells.append(flat([k], front if dx else on, (x0, 160, x0 + 64, 230)))
    J["stool"] = save("stool", cells, len(xs)) | dict(step=8, x0=155, off=38, top=160)
    box = (312, 164, 364, 230); J["chair"] = save("chair", [flat([art.chair_client(0)], L, box) for L in (off, on)]) | dict(at=box[:2])
    # 人坐在灯边上，墙上的影子：盖一层半透明的暗，灯晃的时候整块跟着挪
    he = art.hero_sit(); he[..., 3] = np.where(he[..., 3] > 0, 255, 0)
    for name, m in (("shade_hero", he[..., 3] > 0), ("shade_client", people.pelican(**people.acts()["idle"][0]).solid())):
        L = copy.deepcopy(on); L.shadow[:] = 1; L.cast(m, 0); lit = (on.f[0] * on.shadow > .035) & (L.shadow == 0) & (np.arange(H)[:, None] < FLOOR); a, b, c, d = art.WIN; lit[b:d, a:c] = False; a, b, c, d = art.DOOR; lit[b:d, a:c] = False; g = np.zeros((H, W, 4), np.uint8); g[lit] = (6, 11, 13, 92); Image.fromarray(g).save(OUT / f"{name}.png", optimize=True)
    # 窗外：城、路灯的光晕；人和雨在游戏里走。玻璃单独一层，字和灰都在上头
    street, glass = outside_layers(); Image.fromarray(street).save(OUT / "street.png", optimize=True); save("glass", glass, 1)
    # 门开着时照进来的那块冷光
    g = np.zeros((H, W, 4), np.uint8); k = art.K()
    for p, v in (([(572, 228), (612, 228), (560, 239), (498, 239)], 42), ([(584, 228), (606, 228), (556, 236), (520, 236)], 40)): z = k.area(p); g[z] = (150, 178, 172, 0); g[z, 3] += v
    g[g[..., 3] > 0, 3] = np.minimum(120, g[g[..., 3] > 0, 3]); Image.fromarray(g[220:244]).save(OUT / "spill.png", optimize=True); J["spill"] = dict(at=[0, 220]); return J


def outside_layers():
    o = np.zeros((H, W, 3)) + (9, 12, 13)
    for n in ("sky", "ridge", "far", "midfar", "mid"): s = art.pic(f"art/city/{n}.png"); s = np.concatenate([s, s], 1)[:, 152:]; over(o, s[:270, :W], 0, -14)
    glow = art.tri(lambda a, b: np.exp(-((a - 398) / 46) ** 2 - ((b - 132) / 44) ** 2) + .55 * np.exp(-((a - 592) / 40) ** 2 - ((b - 120) / 50) ** 2), 15, 12, 3); q = np.floor(glow * 5 + .5) / 5
    o = o * (1 + .5 * q[..., None]) + np.array((58, 74, 72)) * q[..., None] * .75; yy, xx = np.mgrid[:H, :W]
    # 湿的人行道：路灯在上头拖出一条长长的倒影，越靠近门槛越暗。边是碎的，不是一刀切
    wet = art.tri(lambda a, b: 1.1 * np.exp(-((a - 592) / 26) ** 2) * np.clip(1.25 - (b - 184) / 60, 0, 1) + .8 * np.exp(-((a - 398) / 34) ** 2) * np.clip(1.2 - (b - 184) / 60, 0, 1), 13, 5, 8); wet = np.floor(wet * 5 + .5) / 5
    road = np.array((17, 24, 25)) + np.array((52, 68, 67)) * wet[..., None]; seam = (np.abs(yy - 186) < 1) | (yy == 203); road = np.where(seam[..., None], road * 1.28 + 4, road); o = np.where((yy >= 185)[..., None], road, o)
    x0, y0, x1, y1 = art.WIN; yy, xx = np.mgrid[:H, :W]; e = np.minimum.reduce([xx - x0, x1 - xx, (y1 - yy) * .8, (yy - y0) * 1.6]); glass = []
    for lang in range(3):
        g = np.zeros((H, W, 4), np.uint8); g[..., :3] = (6, 9, 10); g[..., 3] = np.where(e < 0, 0, np.where(e < 3, 86, np.where(e < 8, 41, 0)))
        s = art.words(("Trainee Counsel", "见习律师事务所", "Avocats stagiaires")[lang], True); x = (x0 + x1) // 2 - s.shape[1] // 2; z = np.zeros((H, W), bool); z[95:95 + s.shape[0], x:x + s.shape[1]] = s
        r = np.roll(z, -1, 0) & ~z; g[r] = (120, 134, 126, 74); g[z] = (10, 14, 15, 226); glass.append(g[y0:y1, x0:x1])
    return np.dstack([np.clip(o, 0, 255), np.full((H, W), 255)]).astype(np.uint8), glass


CELL = (74, 104, 48, 230)       # 鹈鹕一格：身子正中往左、顶、往右、底


def folk():
    J = {}; L = lights()[1]; A = people.acts(); cells, rows = [], {}
    for n, fs in A.items():
        rows[n] = [len(cells), len(fs)]
        for f in fs: o = int(people.SEAT_X + f.get("x", 0)); c = people.pelican(**f).color(L); z = np.zeros((CELL[3] - CELL[1], CELL[0] + CELL[2], 4), np.uint8); a, b = max(0, o - CELL[0]), min(W, o + CELL[2]); z[:, a - o + CELL[0]:b - o + CELL[0]] = c[CELL[1]:CELL[3], a:b]; cells.append(z)
    J["pelican"] = save("pelican", cells, 14) | dict(foot=[CELL[0], people.FEET - CELL[1]], acts=rows, seat=people.SEAT_X, walk=[f["x"] for f in A["walk"]])
    # 见习律师：站里那位提公文包的，换成门口逆光的明度。朝左
    s = art.pic("planets/art/oscar/station/people/lawyer.png"); g = s[..., 0].astype(float); lo, hi, rim = (np.array(v, float) for v in ((13, 19, 21), (60, 73, 73), (138, 158, 152)))
    col = np.where((g > 248)[..., None], rim, np.where((g > 190)[..., None], (hi + rim) / 2, lo + (hi - lo) * np.floor(np.clip((g - 30) / 146, 0, 1) * 6 + .5)[..., None] / 6)); c = np.dstack([col, s[..., 3]]).astype(np.uint8)
    J["trainee"] = save("trainee", [c[:, i * 72:i * 72 + 72][:, ::-1] for i in range(8)]) | dict(foot=[36, 100]); return J


def desk_view():
    B, p = bench, bench.paint; t2 = B.tape(1450, "card")
    Image.fromarray(p(B.table())).convert("RGB").save(OUT / "table.png", optimize=True); Image.fromarray(B.pool()).save(OUT / "pool.png", optimize=True)
    J = dict(unit=B.UNIT, long=B.LONG, tape_h=B.TAPE_H, term_rows=B.TERM_ROWS, tape=save("tape", [B.tape_image(B.tape()), B.tape_image(t2)], 1), roll=save("roll", [B.roll(i / 12, s) for s in (1, .66, .33, .05) for i in range(4)], 4), stub=save("stub", [p(B.stub(i)) for i in range(4)]),
             receipt=save("receipt", [p(B.receipt(t, i)) for t in (False, True) for i in range(3)]), stack=save("stack", [B.stack(i / 5) for i in range(1, 6)]), scraps=save("scraps", [B.scraps(i) for i in (1, 2, 3, 5, 7, 10)]),
             card=save("card", B.card_turn()), terms=save("terms", [p(B.terms())]), coupon=save("coupon", [p(B.coupon())]), bill=save("bill", [p(B.bill())]), wage=save("wage", [p(B.wage())]), hand=save("hand", [p(B.hand(v)) for v in (False, True)]), wing=save("wing", [p(B.wing())]),
             beak=save("beak", [p(B.beak(o, f)) for o, f in ((0, .12), (8, .14), (20, .16), (27, .42), (28, .8), (27, 1.08), (28, 1.16), (14, 1.12), (3, 1.0), (0, .92), (0, .5), (0, .2))], 4)); return J


if __name__ == "__main__":
    want = sys.argv[1:] or ["room", "people", "bench"]; J = json.loads(META.read_text()) if META.exists() else {}
    for w in want: J[w] = dict(room=room, people=folk, bench=desk_view)[w](); print(w)
    META.write_text(json.dumps(J, ensure_ascii=False, separators=(",", ":")))
