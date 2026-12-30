"""招聘那一段和律师袍的定格图，拼图不是截图。写进 docs/奥斯卡事务所/招聘/。
    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_office_hire_preview.py
"""
import numpy as np
from PIL import Image

import oscar_office_clerk as C
import oscar_office_preview as p
import oscar_robe as R
from oscar_office_kit import Light

OUT = p.art.ROOT / "docs/奥斯卡事务所/招聘"; OUT.mkdir(parents=True, exist_ok=True)
pic = lambda o: Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
def save(o, name, k=1): i = pic(o); i.resize((i.width * k, i.height * k), 0).save(OUT / f"{name}.png", optimize=True)
SEAT = lambda **k: dict(x=155, foot=208, pose=(10, 0), z="seat") | k


def stills():
    on, L4, L8 = Light(1.0), Light(1.0, 4), Light(1.0, 8); D = lambda L=on, **k: C.donkey(**k).color(L)
    yield "1_进门第一眼", p.scene(hook=False, form=0, badge=0, cam=24, who=dict(x=474, foot=228, face=-1, walk=9, z="back"), clerk=(D(nod=30, at=(3, 3)), "seat"))
    yield "2_纸上留个印", p.scene(hook=False, form=0, badge=0, cam=24, who=dict(x=322, foot=228, face=-1, walk=0, z="front", grip=(282, 184)), clerk=(D(nod=20, at=(5, 2), near=(34, 186)), "seat"))
    yield "3_递袍子", p.scene(hook=False, form=1, badge=3, empty=True, cam=40, who=dict(x=345, foot=228, face=-1, pose=(29, 10), z="front"), clerk=(D(x=124, sit=0, robed=False, nod=12, near=(20, 166), far=(46, 165), hold=True, bag=(-21, 204)), "front"))
    yield "4_人走了椅子空着", p.scene(hook=False, badge=3, empty=True, cam=20, sway=8, tilt=1, door=1, papers=.2, who=dict(x=336, foot=228, face=-1, walk=0, z="front", robe=True))
    yield "5_坐下，朝桌子", p.scene(hook=False, cam=4, sway=4, who=SEAT(robe=True))
    yield "6_坐着拉灯绳", p.scene(cam=4, pull=True, who=SEAT(grip=(248, 184)))


def bag():
    """按 B 的小栏，照 scripts/oscar_bag.gd 的 _draw_board 画一遍。左边没穿，右边穿着。"""
    out = []; pics = p.art.ROOT / "planets/art/oscar/bag"; hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)
    def frame(o, x, y, w, h, edge, fill, a=1.0): o[y, x + 1:x + w - 1] = o[y + h - 1, x + 1:x + w - 1] = hx(edge); o[y + 1:y + h - 1, x] = o[y + 1:y + h - 1, x + w - 1] = hx(edge); b = o[y + 1:y + h - 1, x + 1:x + w - 1]; b[:] = b * (1 - a) + hx(fill) * a
    for on in (False, True):
        o = p.scene(hook=False, empty=True, cam=20, who=dict(x=400, foot=228, face=-1, walk=0, z="back", robe=on)); frame(o, 130, 22, 220, 72, "55685f", "10191f", .95)
        for i in range(6):
            x = 140 + i * 34; frame(o, x, 31, 30, 30, "ffe1a2" if i == 0 else "2c3936", "1c282b")
            if i == 0: p.blend(o, np.asarray(Image.open(pics / "robe.png").convert("RGBA")), x + 3, 34)
            if i == 0 and on: o[54:58, x + 22:x + 26] = hx("1c282b"); o[54:57, x + 23:x + 26] = hx("c79a4e"); o[54, x + 23] = hx("ffe1a2")
        p.type_(o, 142, 82, "律师袍", hx("d5dfd6")); p.type_(o, 331, 82, "E", hx("ffe1a2")); out.append(o)
    b = np.asarray(Image.open(pics / "bag.png").convert("RGBA")); z = p.scene(hook=False, empty=True, cam=20, who=dict(x=400, foot=228, face=-1, walk=0, z="back")); p.blend(z, b, 450, 8); return np.concatenate([z, *out], 1)


def robe():
    """原样在上，穿袍在下；站、走、坐、伸手。底色是法务部街上和事务所墙的中间色。"""
    p.art.hero_light = lambda a, k, d: a      # 不打光，看原色
    P = [dict(), dict(walk=7), dict(walk=9), dict(walk=11), dict(pose=(10, 0), foot=66), dict(pose=(29, 11))]; rows = []
    for robe in (False, True):
        row = []
        for q in P:
            q = dict(q); sit = q.pop("foot", None); z = np.zeros((270, 640, 3)) + (92, 106, 104); z[228:] = (62, 72, 70); st = q.get("walk", 0)
            legs = None if not st else [[(-8, 0), (-15 - st, 8), (-24 - st, 16), (-34 - st, 17)], [(8, 0), (19 + st, 5), (24 + st, 13), (31 + st, 17)], [(-3, 0), (-9, 9), (-14, 16), (-24, 17)], [(8, 0), (18, 9), (25, 16), (36, 17)], [(-6, 0), (-13, 9), (-15, 16), (-29, 17)], [(3, 0), (12, 4), (18, 10), (25, 15)]]
            p.hero(z, 238, 208 if sit else 228, lit=False, amt=0, robe=robe, legs=legs, **q); row.append(z[138:242, 190:286])
        rows.append(np.concatenate(row, 1))
    return np.concatenate(rows, 0)


def hoods():
    s, b = R.load(R.SMALL), R.load(R.BIG); g = lambda r, c: b[r * 76:r * 76 + 76, c * 80:c * 80 + 80]; q = [np.pad(s[:, :80], ((4, 0), (0, 0), (0, 0))), np.pad(s[:, 720:800], ((4, 0), (0, 0), (0, 0))), g(10, 0), g(4, 10)]
    o = np.concatenate([np.concatenate([(R.dress(c, h) if h else c) for c in q], 1) for h in (None, "C", "B")], 0); z = np.zeros((*o.shape[:2], 3)) + (92, 106, 104); m = o[..., 3] > 0; z[m] = o[m][:, :3]; return z


if __name__ == "__main__":
    fs = list(stills())
    for n, o in fs: save(o, n, 3)
    save(bag(), "7_按B的小栏", 2)
    r = robe(); save(r, "律师袍_原样并排_1倍"); save(r, "律师袍_原样并排_4倍", 4); save(hoods(), "兜帽两种", 5)
