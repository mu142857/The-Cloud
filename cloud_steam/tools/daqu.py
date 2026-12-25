"""把设计那边一个大区的搭建数据（../云/docs/砂岩星球/<名>.json，只读）变成游戏里的块：walk.json 和色块图。anqu_build.py（暗渠）、jishi_build.py（赶集路、集市）一起用。
坐标一律用数据里的世界坐标，写进 walk.json 时才减掉块的左上角。整个大区画在几张大画布上再切开，块和块之间天然接得上。
正式图登记在各块的 正式.json，这里不会盖掉。"""
import json, math, random
from pathlib import Path
import numpy as np
from PIL import Image
from town_art import NONE, WALL, WOOD, WOOD_D, WOOD_L, Pic, draw_prop, ladder, lch, sh, window

ROOT = Path(__file__).resolve().parent.parent
AREAS = ROOT / "art/areas"
DOCS = ROOT / "../云/docs/砂岩星球"
R = random.Random
hexc = lambda s: tuple(int(s[k:k + 2], 16) for k in (0, 2, 4)) + (255,)
at = lambda pts, x: next((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if min(a[0], b[0]) <= x <= max(a[0], b[0]) and a[0] != b[0]), None)
SOIL = ((0, "9b6e5d"), (13, "8b6255"), (30, "7a564d"), (52, "704c47"), (88, "6c4e46"), (200, "624440"), (330, "5a3d3a"))      # 从「槐树下」正式图边上取的
FLOORS = ["", "二楼", "三楼", "四楼"]


class Region:
    def __init__(s, name):
        s.name, s.D = name, json.loads((DOCS / f"{name}.json").read_text())
        D = s.D
        s.x0, s.y0 = D["offset"]
        s.w, s.h = D["size"]
        s.rect = {b["id"]: [round(v) for v in b["rect"]] for b in D["blocks"]}
        s.N = {k: list(v) for k, v in D["nodes"].items()}
        s.P = [dict(p, points=[list(q) for q in p["points"]], b_id=p["block"]) for p in D["paths"] if p["block"]]
        s.lines = {p["a"] + "~" + p["b"]: p["points"] for p in D["paths"]}
        s.moves, s.houses, s.props, s.open = [], [], [], set(D["open_ends"])
        s.official = {b: set(json.loads(f.read_text())) if (f := AREAS / b / "正式.json").exists() else set() for b in s.rect}
        s.block_of_node = {}
        for p in s.P:
            for e, q in ((p["a"], p["points"][0]), (p["b"], p["points"][-1])): s.block_of_node.setdefault(e, p["b_id"])
        s.extra = []                                                               # 数据里写在一块里、其实跨了两块的梯子：归到大地图的 bridges
        for p in list(s.P):
            for e, q in ((p["a"], p["points"][0]), (p["b"], p["points"][-1])):
                x, y, w, h = s.rect[p["b_id"]]
                if y - 1 <= q[1] <= y + h + 1: continue
                own = {k: next(n["b_id"] for n in s.P if n is not p and k in (n["a"], n["b"])) for k in (p["a"], p["b"])}
                s.P.remove(p); s.extra.append(dict(a=f"{own[p['a']]}/{p['a']}", b=f"{own[p['b']]}/{p['b']}", kind=p["kind"])); s.block_of_node.update(own)
                break
        s.D["bridges"] = s.D["bridges"] + s.extra
        s._rooms()
        s._jumps()

    # ------------------------------------------------ 路
    outside = staticmethod(lambda ps: [p for p in ps if p["kind"] != "ladder" and not p.get("house")])

    def ground(s, x, near):
        return min((y for y in (at(p["points"], x) for p in s.outside(s.P)) if y is not None), key=lambda y: abs(y - near))

    def split(s, x, near, name):
        """在路上 x 这儿断开，立一个叫 name 的点；本来就有点就用原来的名字"""
        y = round(s.ground(x, near), 2)
        for k, v in s.N.items():
            if abs(v[0] - x) < 1 and abs(v[1] - y) < 2 and s.block_of_node.get(k): return k
        s.N[name] = [x, y]
        for p in s.P:
            for i, (a, b) in enumerate(zip(p["points"], p["points"][1:])):
                if p["kind"] != "ladder" and not p.get("house") and a[0] < x <= b[0] and x < p["points"][-1][0] and abs(at([a, b], x) - y) < 1:
                    s.P.append(dict(p, a=name, points=[[x, y]] + p["points"][i + 1 + (x == b[0]):]))
                    p["points"], p["b"] = p["points"][:i + 1] + [[x, y]], name
                    s.block_of_node[name] = p["b_id"]
                    return name
        raise SystemExit(f"{name} 不在路上")

    def go(s, a, b, how, blk, **k):
        if s.block_of_node.get(b, blk) != blk: b = s.block_of_node[b] + "/" + b
        s.moves.append(dict(a=a, b=b, how=how, b_id=blk, **k))

    def _rooms(s):
        for r in s.D["rooms"]:
            n, i, blk = r["name"], r["id"], r["block"]
            x, y, w, h = r["rect"]
            d = r["door"]
            out, inn = s.split(d["center"], d["foot"], n + "门口"), n + "里"
            s.N[inn] = s.N[out]
            s.block_of_node[inn] = blk
            s.go(out, inn, "enter", blk); s.go(inn, out, "leave", blk)
            low = r["floors"][0]["y"]
            for k, f in enumerate(r["floors"][1:], 1):
                spots = {f["x0"]: n + FLOORS[k] + "左", f["x1"]: n + FLOORS[k] + "右"}
                for q, l in enumerate(r["ladders"]):
                    for end in ("top", "bottom"):
                        if abs(l[end] - f["y"]) < 1: spots[l["x"]] = n + FLOORS[k] + ("梯口" if end == "top" else "梯脚") + (str(q) if q else "")
                xs = sorted(spots)
                for a in xs:
                    s.N[spots[a]] = [a, f["y"]]; s.block_of_node[spots[a]] = blk
                for a, b in zip(xs, xs[1:]): s.P.append(dict(a=spots[a], b=spots[b], kind="walk", house=i, points=[[a, f["y"]], [b, f["y"]]], b_id=blk))
            for q, l in enumerate(r["ladders"]):
                find = lambda yy: next((k for k, v in s.N.items() if k.startswith(n) and abs(v[0] - l["x"]) < .5 and abs(v[1] - yy) < .5 and "梯" in k), None)
                foot = find(l["bottom"])
                if foot is None:
                    foot = n + "楼梯脚"
                    s.N[foot] = [l["x"], round(s.ground(l["x"], low), 2)]; s.block_of_node[foot] = blk
                    s.go(inn, foot, "indoor", blk); s.go(foot, inn, "indoor", blk)
                top = find(l["top"])
                s.P.append(dict(a=top, b=foot, kind="ladder", house=i, grounded=True, points=[s.N[top], s.N[foot]], b_id=blk))
            s.houses.append(dict(id=i, name=n, at=None, rooms=[[x, y, x + w, y + h]], enter=d["center"], doors=[s.N[out]], b_id=blk))

    def _jumps(s):
        near = lambda l, x: min((l[0], l[1]), key=lambda k: abs(s.N[k][0] - x))
        xs = lambda pts: sorted((pts[0][0], pts[-1][0]))
        for j in s.D["jumps"] + s.D["steps"]:
            fx, tx = j["from_at"][0], j["to_at"][0]
            f = min((p for p in s.outside(s.P) if at(p["points"], fx) is not None), key=lambda p: abs(at(p["points"], fx) - j["from_at"][1]))
            t = min((p for p in s.outside(s.P) if at(p["points"], tx) is not None), key=lambda p: abs(at(p["points"], tx) - j["to_at"][1]))
            s.go(near((f["a"], f["b"]), fx), near((t["a"], t["b"]), tx), "jump", f["b_id"], on=[f["a"], f["b"]], fx=fx, tx=tx,
                 span=[max(xs(f["points"])[0], xs(t["points"])[0]), min(xs(f["points"])[1], xs(t["points"])[1])])
        # 数据里只写了往上跳的那一下：隔着空当的两块平台，从高的那块往矮的跳回去也算一步
        for j in s.D["jumps"]:
            if j["rise"] < 8 or j["gap"] < 8: continue
            f = min((p for p in s.outside(s.P) if at(p["points"], j["from_at"][0]) is not None), key=lambda p: abs(at(p["points"], j["from_at"][0]) - j["from_at"][1]))
            t = min((p for p in s.outside(s.P) if at(p["points"], j["to_at"][0]) is not None), key=lambda p: abs(at(p["points"], j["to_at"][0]) - j["to_at"][1]))
            if f["kind"] != "platform": continue
            fa, fb = xs(f["points"]); same = [t]
            for _ in range(4): same = [q for q in s.outside(s.P) if q["kind"] == "platform" and abs(q["points"][0][1] - t["points"][0][1]) < 1 and any({q["a"], q["b"]} & {o["a"], o["b"]} for o in same)]
            if any(xs(q["points"])[0] < fb and xs(q["points"])[1] > fa for q in same): continue      # 高的那块伸到矮的上面来了：按 ↓ 就下来，不用跳
            a, b = near((t["a"], t["b"]), j["to_at"][0]), near((f["a"], f["b"]), j["from_at"][0])
            s.go(a, b, "jump", t["b_id"], on=[t["a"], t["b"]], fx=j["to_at"][0], tx=j["from_at"][0], span=[1, 0])
        bridges = [dict(kind=b["kind"], points=[s.N[b["a"].split("/")[1]], s.N[b["b"].split("/")[1]]], a=b["a"].split("/")[1], b=b["b"].split("/")[1], b_id=b["a"].split("/")[0]) for b in s.D["bridges"]]
        for p in [p for p in s.P if p["kind"] == "platform"]:                  # 平台中间按 ↓ 落到哪条路上，现算
            x = round((p["points"][0][0] + p["points"][-1][0]) / 2)
            # 离台阶口 40 像素以内按 ↓ 是走下台阶（player.gd），要落下去得站远一点
            tops = [min((q["points"][0], q["points"][-1]), key=lambda e: e[1]) for q in s.outside(s.P + bridges) if q["kind"] == "stairs"]
            tops = [e[0] for e in tops if abs(e[1] - p["points"][0][1]) < 6]
            free = [v for v in range(int(xs(p["points"])[0]) + 2, int(xs(p["points"])[1]) - 1) if all(abs(v - e) >= 43 for e in tops)]
            if not free: continue
            # 离底下哪块平台的头太近也不行：身子有宽度，会搭在那个头上，落到的就不是算出来的那条
            ends = [e[0] for q in s.outside(s.P + bridges) if q["kind"] == "platform" for e in (q["points"][0], q["points"][-1]) if e[1] > p["points"][0][1] + 14]
            ends = [e for e in ends if sum(e in xs(q["points"]) for q in s.outside(s.P + bridges) if q["kind"] == "platform") == 1]
            free = [v for v in free if all(abs(v - e) >= 12 for e in ends)] or free
            x = min(free, key=lambda v: abs(v - x))
            y = at(p["points"], x)
            if any(l["kind"] == "ladder" and abs(l["points"][0][0] - x) < 10 and abs(l["points"][0][1] - y) < 4 for l in s.P + bridges): continue      # 正在梯子口，按 ↓ 是下梯子
            below = [(at(q["points"], x), q) for q in s.outside(s.P + bridges) if at(q["points"], x) is not None and at(q["points"], x) > y + 14]
            if not below: continue
            q = min(below, key=lambda t: t[0])[1]
            to = min(((q["a"], q["points"][0]), (q["b"], q["points"][-1])), key=lambda e: abs(e[1][0] - x))[0]
            s.go(min((p["a"], p["b"]), key=lambda k: abs(s.N[k][0] - x)), to, "drop", p["b_id"], fx=x, on=[p["a"], p["b"]])

    # ------------------------------------------------ 画布
    def canvas(s):
        return Pic(s.x0 - 100, s.y0, s.w + 200, s.h)

    def joined(s, *names):
        out = []
        for n in names: out += s.lines[n]
        return out

    def soil(s, p, surf, colors=SOIL, grass="afa077", seed=5, low=None):
        """surf(x) 往下全是土。画进 p"""
        xs = np.arange(s.x0 - 100, s.x0 + s.w + 100)
        sy = np.array([surf(min(max(x, s.x0), s.x0 + s.w)) for x in xs])
        yy = np.arange(s.y0, s.y0 + s.h)[:, None]
        depth = yy - np.round(sy)[None, :]
        wave = 3 * np.sin(xs / 90)[None, :] + 1.5 * np.sin(xs / 23 + 1)[None, :]
        a = np.zeros((s.h, len(xs), 4), np.uint8)
        for d0, c in colors: a[depth >= d0 + (wave if d0 else 0)] = hexc(c)
        a[depth < 0] = 0
        a[(depth >= 0) & (depth < 3)] = hexc(grass)
        p.im.paste(Image.fromarray(a)); p.d = p.d.__class__(p.im)
        r = R(seed)
        for _ in range(round(s.w * s.h / 9000)):
            x, y = r.uniform(s.x0 - 100, s.x0 + s.w + 60), r.uniform(sy.min(), s.y0 + s.h)
            if y > surf(min(max(x, s.x0), s.x0 + s.w)) + 24: p.box(x, y, x + r.randint(10, 34), y + r.randint(3, 7), hexc(r.choice(["76584c", "624440", "7a564d", "5a3d3a"])))

    def dig(s, p, back, cols, tones, floor="8d7468"):
        """挖洞：cols = [(x, 顶, 底)]，把 p（土）挖掉，back（后面那层）画上暗的后壁，底下画一条踩的边"""
        a = np.array(p.im)
        for x, t, b in cols:
            k = round(x) - s.x0 + 100
            if 0 <= k < a.shape[1]: a[max(0, round(t) - s.y0):max(0, round(b) - s.y0), k] = 0
        p.im = Image.fromarray(a); p.d = p.d.__class__(p.im)
        for x, t, b in cols:
            for o, c in tones:
                y = t + o + (3 * math.sin(x / 31 + o) if o > 0 else 0)
                if y < b: back.box(x, y, x + 1, b + 4, c)
            if floor: p.box(x, b, x + 1, b + 3, hexc(floor))

    @staticmethod
    def tunnel(pts, high, rough=1.0):
        """沿着一条线的洞：[(x, 顶, 底)]"""
        return [(x, at(pts, x) - high + rough * (4 * math.sin(x / 37) + 2 * math.sin(x / 11)), at(pts, x)) for x in range(math.ceil(min(pts[0][0], pts[-1][0])), math.floor(max(pts[0][0], pts[-1][0])) + 1)]

    @staticmethod
    def steps(p, a, b, n=None, light="d8c0a6", dark="9d7b6c", thick=6):
        """一级一级的踏步，从 a 到 b"""
        n = n or max(3, round(abs(b[1] - a[1]) / 8))
        for i in range(n):
            x0, x1 = sorted((a[0] + (b[0] - a[0]) * i / n, a[0] + (b[0] - a[0]) * (i + 1) / n))
            y = a[1] + (b[1] - a[1]) * (i + .5) / n
            p.box(x0, y, x1, y + thick, hexc(dark)); p.box(x0, y, x1, y + 2, hexc(light))

    @staticmethod
    def deck(p, pts, thick=6, posts=(), foot=None, rail=0):
        for x in posts: p.box(x, at(pts, x), x + 5, foot(x) + 2, WOOD_D)
        for x in range(round(pts[0][0]), round(pts[-1][0])):
            y = at(pts, x)
            p.box(x, y, x + 1, y + thick, WOOD_D if x % 14 == 0 else WOOD); p.box(x, y, x + 1, y + 2, WOOD_L)

    # ------------------------------------------------ 存
    def store(s, blk, name, im):
        assert set(im.getchannel("A").tobytes()) <= {0, 255}, name
        if name in s.official[blk]: return
        q = AREAS / blk / (name + ".png"); q.parent.mkdir(parents=True, exist_ok=True); im.save(q)

    def cut(s, layers, which):
        """layers = {层名: 画布}；which = {块: [层名]}。空的层不存，walk.json 里也不写"""
        s.layers = {}
        for blk, names in which.items():
            x, y, w, h = s.rect[blk]
            s.layers[blk] = []
            for n in names:
                p = layers[n]
                im = p.im.crop((x - p.o[0], y - p.o[1], x - p.o[0] + w, y - p.o[1] + h))
                if im.getbbox() is None and n not in s.official[blk]: continue
                s.layers[blk].append(n)
                s.store(blk, n, im)

    def into(s, b):
        Pic.out, Pic.keep = AREAS / b, s.official[b]

    def house_pics(s, i, top, side=12, deep=0):
        """这栋房子的三张空画布。top = 画布顶在哪（世界坐标）；deep = 比屋里地面再往下留几像素（街是斜的，墙脚要跟着斜）"""
        hs = next(h for h in s.houses if h["id"] == i)
        x, y, x1, b = hs["rooms"][0]
        hs["at"] = [x - side, top]
        s.into(hs["b_id"])
        return hs, [Pic(x - side, top, x1 - x + side * 2, round(b) + deep - top) for _ in range(3)]

    def plain_house(s, room, wall, roof=None, flat="cc", eave=0, windows=True, open_front=False, up=None):
        """平顶（或者一条瓦檐）的房子，最普通的一种"""
        x, y, w, h = room["rect"]
        b, x1, F = round(y + h), x + w, WALL[wall]
        hs, (body, ins, fw) = s.house_pics(room["id"], round(y) - 16, 14)
        body.box(x, y, x1, b, sh(F, -.06))
        for k in range(int(x) - eave, int(x1) + eave):
            body.box(k, y - 6, k + 1, y + 4, sh(roof, .05 if k % 9 < 2 else -.03 * (k // 9 % 2)) if roof else sh(F, .08))
        body.box(x - eave, y - 6, x1 + eave, y - 3, sh(roof or F, .12))
        ins.box(x + 4, y + 4, x1 - 4, b, lch(F[0] - .22, F[1], F[2] - 6))
        r = R(sum(map(ord, room["id"])))
        for _ in range(12): c, e = r.uniform(x + 6, x1 - 30), r.uniform(y + 10, b - 8); ins.box(c, e, c + r.randint(8, 20), e + r.randint(3, 6), lch(F[0] - .22 + r.choice([-.02, .02]), F[1], F[2] - 6))
        fw.box(x, y + 4, x1, b, sh(F, 0))
        for _ in range(18): c, e = r.uniform(x, x1 - 22), r.uniform(y + 10, b - 12); fw.box(c, e, c + r.randint(6, 20), e + r.randint(3, 8), sh(F, r.choice([-.03, .03])))
        for f in room["floors"][1:]:
            ins.box(x + 4, f["y"], x1 - 4, f["y"] + 4, WOOD)
            if up: fw.box(x, y + 4, x1, f["y"], sh(WALL[up], .04))
            fw.box(x, f["y"] - 2, x1, f["y"] + 3, WOOD_D)
        for l in room["ladders"]: ladder(ins, l["x"], l["top"], l["bottom"])
        fw.box(x, b - 6, x1, b, sh(F, -.09))
        d = room["door"]
        if open_front: fw.box(x + 10, b - 62, x1 - 10, b, WOOD_D); fw.box(x + 13, b - 59, x1 - 13, b, NONE)
        else:
            fw.box(d["x"] - 2, b - d["h"] - 2, d["x"] + d["w"] + 2, b, WOOD_D); fw.box(d["x"], b - d["h"], d["x"] + d["w"], b, lch(.56, .06, 56))
            for k in (1, 2): fw.box(d["x"] + d["w"] * k / 3, b - d["h"], d["x"] + d["w"] * k / 3 + 1, b, lch(.46, .05, 46))
        if windows:
            tops = [f["y"] for f in room["floors"]]
            for fy in tops:
                for wx in range(int(x) + 12, int(x1) - 30, 44):
                    if fy == tops[0] and (open_front or not (wx + 26 < d["x"] - 4 or wx > d["x"] + d["w"] + 4)): continue
                    if fy - 46 > y + 6: window(fw, wx, fy - 46)
        body.save(f"houses/{room['id']}/屋身"); ins.save(f"houses/{room['id']}/室内"); fw.save(f"houses/{room['id']}/前墙")
        return hs

    def things(s, zone, seed=60):
        """小物件：数据里的宽高、位置，画色块"""
        rooms = {r["id"]: r for r in s.D["rooms"]}
        for n, p in enumerate(s.D["props"]):
            home = p["at"] if p["at"] in rooms else ""
            up = home and abs(p["foot"] - rooms[home]["floors"][0]["y"]) > 20
            foot = round(p["foot"] if up else s.ground(p["x"], p["foot"]))
            s.into(p["block"])
            draw_prop(p["kind"], p["w"], p["h"], n + seed).save("props/" + p["id"])
            e = dict(id=p["id"], at=[round(p["x"] - p["w"] / 2), foot - p["h"]], zone="indoor" if home else zone.get(p["at"], "street"), carry=p["carry"], b_id=p["block"])
            if home: e["house"] = home
            if p.get("fade_with"): e["fades"] = p["fade_with"]
            s.props.append(e)

    def write(s, spawn, by):
        v2 = lambda p, o: [round(p[0] - o[0], 2), round(p[1] - o[1], 2)]
        for blk, (x, y, w, h) in s.rect.items():
            o = (x, y)
            mine = lambda ls: [{k: v for k, v in e.items() if k not in ("b_id", "block")} for e in ls if e["b_id"] == blk]
            ps = [dict(p, points=[v2(q, o) for q in p["points"]]) for p in mine(s.P)]
            ms = [dict(m, **{k: m[k] - x for k in ("fx", "tx") if k in m}, **({"span": [m["span"][0] - x, m["span"][1] - x]} if "span" in m else {})) for m in mine(s.moves)]
            used = {p[k] for p in ps + ms for k in "ab"} | {g[k].split("/")[1] for g in s.D["bridges"] for k in "ab" if g[k].startswith(blk + "/")}
            nodes = {k: v2(s.N[k], o) for k in s.N if k in used}
            hs = [dict(q, at=v2(q["at"], o), enter=q["enter"] - x, doors=[v2(d, o) for d in q["doors"]], rooms=[[a - x, b - y, c - x, d - y] for a, b, c, d in q["rooms"]]) for q in mine(s.houses)]
            book = dict(_comment=f"tools/{by} 从 ../云/docs/砂岩星球/{s.name}.json 生成，别手改", size=[w, h], spawn=spawn if spawn in nodes else "-", wall_h=s.D["wall_h"], nodes=nodes, paths=ps, moves=ms,
                        open_ends=[k for k in sorted(s.open) if k in nodes], houses=hs, props=[dict(p, at=v2(p["at"], o)) for p in mine(s.props)], exits=[e for e in s.D["exits"] if e["at"] in nodes],
                        layers=[dict(name=n, speed=[1, 1]) for n in s.layers.get(blk, [])])
            (AREAS / blk).mkdir(parents=True, exist_ok=True)
            (AREAS / blk / "walk.json").write_text(json.dumps(book, ensure_ascii=False, indent=1))
            print(f"{blk}：{len(nodes)} 个地方，{len(ps)} 条路，{len(ms)} 步跳 / 落 / 进出门，{len(hs)} 间屋，{len(book['props'])} 件小物件，层 {' '.join(s.layers.get(blk, []))}")
