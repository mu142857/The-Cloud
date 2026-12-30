"""全城连接处总清单：画图的时候把每块平台、每根柱子、每段栏杆檐口、每盏灯的脚登记下来，再加上路线图里的楼梯、梯子、电梯，一处不漏地列出来。
用法：python oscar_mall_joints.py 出到哪个文件夹 [拿哪张全城图当底，不写就拿已经导出到游戏里的拼] → 清单.json、总览_*.png（每格 72×54，放大 4 倍，右上角是编号）
能自动看的先看：脚底下有没有东西、柱头有没有顶着东西、平台底下空着多长。别的要人一格一格看。"""
import sys, json, math, inspect; from pathlib import Path; sys.path[:0] = [str(Path(__file__).parent)]; import numpy as np; from PIL import Image, ImageDraw, ImageFont
from oscar_look import stage as ST, ground as GR, east as EA, west as WE, bridge as BR, rails as RA, mason as MA, parts as PA, plane as PL, fore as FR
from oscar_mall import layout as L
MODS = (GR, EA, WE, BR, RA, MA, PA); LOG = []; CUR = []; DEEP = [0]; EDGES = []
END = {"slab": 3, "deck": 3, "molding": 3, "balustrade": 3, "fence": 3, "topbar": 3}; POST = ("column", "pilaster", "pier"); FEET = ("lamppost", "urn", "cypress", "topiary", "kiosk", "ticker", "bench", "table", "telescope", "lounger", "bronze_bull"); DOOR = ("shopbox", "door2", "room_door", "cage"); RAIL = ("rail", "handrail")
def hook(name):
    real = {id(getattr(m, name)): getattr(m, name) for m in MODS if hasattr(m, name)}
    for f in real.values():
        sig = inspect.signature(f)
        def w(*a, f=f, sig=sig, **k):
            if not DEEP[0] and a and hasattr(a[0], "m"): b = sig.bind(*a, **k); b.apply_defaults(); CUR.append((name, dict(b.arguments)))
            DEEP[0] += 1
            try: return f(*a, **k)
            finally: DEEP[0] -= 1
        for m in MODS:
            if getattr(m, name, None) is f: setattr(m, name, w)
def scene(m, name):
    f = getattr(m, name)
    def w():
        CUR.clear(); c, ox, oy = f(); a = c.m > 0; LOG.extend((n, d, ox, oy, name) for n, d in CUR); m is not RA and EDGES.append((name, ox, oy, a)); return c, ox, oy
    w.__name__ = name; setattr(m, name, w)
def collect():
    for m, ns in ((BR, ("skyway", "head_w", "head_e")), (EA, ("vault_hall", "service", "offices", "gallery", "gold_street", "viaduct", "stairs_east")), (GR, ("street", "plaza", "arcade", "stair_up", "hall", "kerb")), (WE, ("roofs", "hatch", "old_street", "roofsteps")), (PL, ("under", "under_w", "under_e", "dock", "passage", "gap")), (RA, ("mid", "east", "sky"))): [scene(m, n) for n in ns]
    [hook(n) for n in (*END, *POST, *FEET, *DOOR, *RAIL) if any(hasattr(m, n) for m in MODS)]
    i = ST.layers(); main = np.array(i["main"])[..., 3] > 0; Q = []
    def add(kind, x, y, what, note="", src=""):
        x, y = round(x), round(y)
        if 0 <= x < L.W and 0 <= y < L.H and not any(q["类"] == kind and abs(q["x"] - x) < 14 and abs(q["y"] - y) < 14 for q in Q): Q.append({"类": kind, "x": x, "y": y, "是什么": what, "自动看": note, "画在": src})
    solid = lambda x0, x1, y0, y1: main[max(0, round(y0)):round(y1), max(0, round(x0)):round(x1)].any()
    for n, d, ox, oy, src in LOG:
        if n in ("slab", "deck", "molding"):
            x0, x1, y = d["x0"] + ox, d["x1"] + ox, d["y"] + oy
            if x1 - x0 < 60: continue
            h = (d.get("D") or d.get("h") or 0) + 10 if n != "molding" else 6
            if n != "molding":
                r = main[min(L.H - 1, round(y + h + 14)), max(0, round(x0)):round(x1)]; e = np.flatnonzero(np.diff(np.concatenate(([1], r.astype(int), [1])))); gap = [(round(x0) + int(a), round(x0) + int(b)) for a, b in zip(e[::2], e[1::2]) if b - a > 40]
                for a, b in gap: add("2 平台底下", (a + b) / 2, y + h, f"平台 {round(y)}，x {a}–{b}", f"底下空 {b - a} 格", src)
            for x, s in ((x0, -1), (x1, 1)): add("1 平台端头" if n != "molding" else "5 檐口端头", x, y, f"{'平台' if n != 'molding' else '檐口'} {round(y)}，{'左' if s < 0 else '右'}头", "外头是空的" if not solid(x + s * 6 - 1, x + s * 6 + 1, y + 2, y + 5) else "接着东西", src)
        elif n in POST:
            x = d.get("cx"); x = (d["x0"] + d["x1"]) / 2 if n == "pier" else x if x is not None else d["x"] + d["w"] / 2; add("2 柱脚", x + ox, d["y1"] + oy, f"{n}", "" if solid(x + ox - 2, x + ox + 2, d["y1"] + oy + 1, d["y1"] + oy + 5) else "脚下是空的", src); add("2 柱头", x + ox, d["y0"] + oy, f"{n}", "" if solid(x + ox - 2, x + ox + 2, d["y0"] + oy - 5, d["y0"] + oy) else "顶上是空的", src)
        elif n in ("balustrade", "fence", "topbar"): [add("4 栏杆端头", d[k] + ox, d["y"] + oy, f"{'石栏' if n == 'balustrade' else '铜栏'}{'左' if k == 'x0' else '右'}头", "" if solid(d[k] + ox - 3, d[k] + ox + 3, d["y"] + oy + 1, d["y"] + oy + 6) else "脚下是空的", src) for k in ("x0", "x1")]
        elif n in RAIL: [add("4 扶手端头", d["x" + k] + ox, d["y" + k] + oy, "扶手" + ("低头" if k == "0" else "高头"), "新" if n == "rail" else "旧画法，没有收尾的柱", src) for k in "01"]
        elif n in FEET: add("6 灯和摆设的脚", d["x"] + ox, d["y"] + oy, n, "" if solid(d["x"] + ox - 3, d["x"] + ox + 4, d["y"] + oy + 1, d["y"] + oy + 5) or main[round(d["y"] + oy), round(d["x"] + ox)] else "脚下是空的", src)
        elif n in DOOR and "x0" in d: add("6 店铺和门的脚", (d["x0"] + d["x1"]) / 2 + ox, d["y1"] + oy, n, "" if solid(d["x0"] + ox, d["x1"] + ox, d["y1"] + oy + 1, d["y1"] + oy + 5) else "脚下是空的", src)
    for a, b, k in (*L.STAIRS, *L.CLIMB):
        for n in (a, b): add("3 梯口", *L.N[n], f"{ {'ladder': '梯子', 'escalator': '扶梯'}.get(k, '楼梯')} {a}→{b}，{n}", k)
    for q in json.loads((ST.ROOT / "planets/data/oscar_mall_life.json").read_text())["lifts"]: [add("7 电梯门", q["x"], y, f"电梯 {q['x']}，{y} 层") for y in q["stops"]]
    for n, ox, oy, a in EDGES:
        h, w = a.shape
        for x, s in ((0, -1), (w - 1, 1)):
            r = a[:, x] & np.array([solid(ox + x + s * 2, ox + x + s * 2 + 1, oy + y, oy + y + 1) for y in range(h)]); e = np.flatnonzero(np.diff(np.concatenate(([0], r.astype(int), [0]))))
            for p, z in zip(e[::2], e[1::2]):
                if z - p > 24: add("8 两张图相接", ox + x, oy + (p + z) / 2, f"{n} 的{'左' if s < 0 else '右'}边，y {oy + p}–{oy + z}")
    for n, x, dx, y, up in FR.PLACE: add("8 前景和街面", x, y, f"前景 {n}")
    Q.sort(key=lambda q: (q["类"], q["y"], q["x"])); [q.update({"号": k + 1}) for k, q in enumerate(Q)]; return Q
def sheets(Q, out, img, cols=6, rows=5, w=72, h=54, k=4):
    f = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 20)
    for p in range(0, len(Q), cols * rows):
        o = Image.new("RGB", (cols * (w * k + 6), rows * (h * k + 6)), (90, 90, 96)); d = ImageDraw.Draw(o)
        for j, q in enumerate(Q[p:p + cols * rows]): X, Y = j % cols * (w * k + 6), j // cols * (h * k + 6); x, y = q["x"] - w // 2, q["y"] - h * 6 // 10; o.paste(img.crop((x, y, x + w, y + h)).resize((w * k, h * k), 0), (X, Y)); t = str(q["号"]); d.rectangle((X, Y, X + 12 * len(t) + 8, Y + 24), fill=(20, 20, 24)); d.text((X + 4, Y), t, fill=(255, 230, 160), font=f)
        o.save(out / f"总览_{p // (cols * rows) + 1:02d}.png")
if __name__ == "__main__":
    import oscar_mall_long as LG
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); Q = collect(); (out / "清单.json").write_text(json.dumps(Q, ensure_ascii=False, indent=0)); sheets(Q, out, Image.open(sys.argv[2]).convert("RGB") if len(sys.argv) > 2 else LG.city()); from collections import Counter; print(len(Q), sorted(Counter(q["类"] for q in Q).items())); print("自动看出来的", sorted(Counter((q["类"], q["自动看"][:5]) for q in Q if "空" in q["自动看"] or "旧" in q["自动看"]).items()))
