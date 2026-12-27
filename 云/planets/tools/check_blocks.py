#!/usr/bin/env python3
"""查一份大地图（默认 data/maps/sand.json）：每张图的边长、每块的层盖不盖得满、块有没有叠着、最挤的地方同时要占多少内存。
块、图改了就跑一次：python3 tools/check_blocks.py [地图.json]。有问题返回 1。规则看 docs/大地图_边走边加载.md。
"""
import json, sys
from pathlib import Path
from PIL import Image
import fresh

ROOT = Path(__file__).resolve().parent.parent
MAX_SIDE, MAX_BLOCK, LIMIT_MB = 4096, (2048, 1080), 256
VIEW, KEEP = (480, 270), (1000, 400)            # 和 scripts/stream.gd 的 KEEP 一样
res = lambda p: ROOT / p.replace("res://planets/", "")
arg = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/maps/sand.json"
M = json.loads(arg.read_text())
bad = []
B = []
MAIN = arg.name == "sand.json"
for b in M["blocks"] + (fresh.EXTRA["blocks"] if MAIN else []):       # 凉沟只有新画面有，图只在 art/newlook/ 里
    d = res(M.get("art", "res://planets/art/areas/")) / b["id"]
    w = json.loads((d / "walk.json").read_text())
    if MAIN and b["id"] in fresh.MORE: d = ROOT / "art/newlook/areas" / b["id"]
    (W, H), (x, y) = w["size"], b["at"]
    if W > MAX_BLOCK[0] or H > MAX_BLOCK[1]: bad.append(f"{b['id']} 有 {W}×{H}，一块最大 {MAX_BLOCK[0]}×{MAX_BLOCK[1]}")
    use = {}
    for l in w["layers"]:
        p, s = d / f"{l['name']}.png", l["speed"]
        if s[0] < 1:                              # 天和远景整颗星球共用，只有 home 那块要有
            if b["id"] == M["home"] and not p.exists(): bad.append(f"home 块缺 {p.name}")
            continue
        if not p.exists(): bad.append(f"{b['id']} 缺 {p.name}"); continue
        w0, h0 = Image.open(p).size
        need = (round(W * s[0]), round(H * s[1]))
        if "at" not in l and (w0, h0) != need: bad.append(f"{b['id']}/{p.name} 是 {w0}×{h0}，该是 {need[0]}×{need[1]}")
        use[p] = w0 * h0 * 4
    for p in list((d / "houses").rglob("*.png")) + list((d / "props").glob("*.png")):
        w0, h0 = Image.open(p).size
        use[p] = w0 * h0 * 4
    for p in d.rglob("*.png"):
        if max(Image.open(p).size) > MAX_SIDE: bad.append(f"{b['id']}/{p.name} 边长超过 {MAX_SIDE}")
    B.append((b["id"], x, y, x + W, y + H, sum(use.values()), b.get("ring", ""), w))
for i, a in enumerate(B):
    for c in B[i + 1:]:
        if a[6] == c[6] and a[1] < c[3] and c[1] < a[3] and a[2] < c[4] and c[2] < a[4]: bad.append(f"{a[0]} 和 {c[0]} 叠着")
for name, cfg in M.get("rings", {}).items():       # 能绕回来的圈：太短了两头的副本会碰到一起
    mine = [b for b in B if b[6] == name]
    wide = max(b[3] for b in mine) - min(b[1] for b in mine)
    if cfg.get("wrap") and wide < 2400: bad.append(f"「{name}」这一圈只有 {wide} 宽，能绕回来的至少 2400")
for g in M.get("roads", []):                       # 往里走的路口：和梯子、门离太近，↑ 就被抢走了，只能用 E
    for end in (g["a"], g["b"]):
        bid, n = end.split("/")
        w = next((b[7] for b in B if b[0] == bid), None)
        if not w or n not in w["nodes"]: bad.append(f"路口 {end} 没有这个地方"); continue
        x, y = w["nodes"][n]
        near = [(q[0], f"梯子 {p['a']}~{p['b']}") for p in w["paths"] if p["kind"] in ("ladder", "lift") for q in p["points"] if abs(q[1] - y) < 24]
        near += [(d[0], f"{h.get('name', h['id'])}的门") for h in w.get("houses", []) for d in h.get("doors", [[h["enter"], h["rooms"][0][3]]] if "enter" in h else []) if abs(d[1] - y) < 24]
        bad += [f"路口 {end} 离{what}只有 {abs(px - x):.0f} 像素，至少隔 16" for px, what in near if abs(px - x) < 16]
B = [b for b in B if b[6] == next(iter(b[6] for b in B if b[0] == M["home"]))]      # 下面算内存只看 home 那一圈
X0, Y0 = min(b[1] for b in B), min(b[2] for b in B)
X, Y = max(b[3] for b in B), max(b[4] for b in B)
worst = (0, 0, None)
# 跨块的大图和 8 层背景（tools/jing_make.py）。慢的层按镜头停在哪算它在哪，和 scripts/stream.gd 的 _wide_at 一样；背景有两套，一次只读一套，按大的算
J = json.loads(res(M["scenery"]).read_text()) if "scenery" in M else {"wide": [], "far": {"layers": [], "things": []}}
weigh = lambda p: (lambda q: q[0] * q[1] * 4)(Image.open(res(p)).size)
FAR = sum(weigh(p) for p in {l["pic"] for l in J["far"]["layers"] + J["far"]["things"]})           # 旧的那套左右循环，整套一起读
def spans():
    """新的那套：哪张快进画面了读哪张。图 → [(镜头在 ref 时左边在屏幕哪, 多宽, ref, 横速, 从哪, 到哪, 是不是天, 只在地上吗)]。和 scripts/backdrop.gd 的 _note 一样"""
    out, F = {}, J["far_new"]; sky = json.loads((ROOT / "data/sky.json").read_text())["图"]; inf = float("inf")
    for l in F["layers"]:
        s = sky[l["name"]] if l.get("sky") else None
        q = (0, l["size"][0], s["起"], s["速"][0], s.get("从", -inf), s.get("地上到", inf), True, "只在" in s) if s else (l["at"][0], l["size"][0], F["zero"][0], l["speed"][0], l.get("from", -inf), min(l.get("until", inf), l.get("fade_x", [0, inf])[1]), False, l.get("ground", False))
        for p in (l["pic"], *l.get("more", {}).values()): out.setdefault(p, []).append(q)
        for c in F["things"]:
            if c["layer"] != l["name"]: continue
            a, b = (c["from"], c["to"] + c["w"]) if "road" in c else (c["orbit"]["at"][0] - c["orbit"]["r"][0] - c["w"], c["orbit"]["at"][0] + c["orbit"]["r"][0] + c["w"]) if "orbit" in c else (c["at"][0] - abs(c.get("sway", [0])[0]), c["at"][0] + abs(c.get("sway", [0])[0]) + c["w"])
            out.setdefault(c["pic"], []).append((a + c.get("dx", 0), b - a, *q[2:]))
    return {p: (weigh(p), v) for p, v in out.items()}
SPANS = spans() if MAIN and "far_new" in J else {}
HOME = next(b["at"] for b in M["blocks"] if b["id"] == M["home"])
def windows():
    """看得见这套背景的几片地方：[(框, 原点, 是不是暗渠那间)]，和 backdrop.gd 的 boxes 一样"""
    R = J["far_new"]["reach"]; out = [((HOME[0] + R[0] - 4000, HOME[1] + R[2], HOME[0] + R[1] + 800, HOME[1] + R[3] + 270), HOME, False)]
    new = json.loads((ROOT / "data/maps/sand_new.json").read_text()).get("views", {})
    for q in M.get("views", []):
        f = {**q, **new.get(q["name"], {})}
        if f.get("back", 0) > 0 and q["home"] != M["home"]: x, y, w, h = f["frame"]; out.append(((x, y, x + w, y + h), next(b["at"] for b in M["blocks"] if b["id"] == q["home"]), True))
    return out
WINDOWS = windows() if SPANS else []
def far_new(cx, cy):
    R, t = J["far_new"]["reach"], 0; on = [(o, d) for (l, u, r, b), o, d in WINDOWS if l < cx + VIEW[0] + KEEP[0] and r > cx - KEEP[0] and u < cy + VIEW[1] + KEEP[1] and b > cy - KEEP[1]]
    def seen(q, o, deep):
        x, w, ref, v, fr, un, sky, ground = q
        if deep and ground: return False
        a, b = (min(max(cx + s * KEEP[0] - o[0], R[0]), R[1]) for s in (-1, 1)); a, b = max(a, fr), b if deep and sky else min(b, un)
        return a <= b and x - (b - ref) * v < 482 and x + w - (a - ref) * v > -2
    return sum(n for n, qs in SPANS.values() if any(seen(q, o, d) for q in qs for o, d in on))
for k in ("far", "far_new"):
    for l in J.get(k, {"layers": []})["layers"]:
        if not res(l["pic"]).exists() or list(Image.open(res(l["pic"])).size) != l["size"]: bad.append(f"{l['pic']} 和 sand_jing.json 写的对不上，重跑 tools/jing_make.py")
for w in J["wide"]:
    p = res(w["pic"])
    whole = w.get("sheet") or [w["size"][0] * w.get("cells", 1), w["size"][1]]          # 会晃的：一张零件图（sheet），或者几格横排在一张里
    if not p.exists() or list(Image.open(p).size) != whole: bad.append(f"{w['pic']} 和 sand_jing.json 写的对不上，重跑 tools/jing_make.py")
def wides(cx, cy, look):
    t = 0
    for w in J["wide"]:
        if w.get("look", look) != look: continue
        s, (x, y), (a, b) = w.get("speed", 1), w["at"], w["size"]
        x += (cx - w["ref"]) * (1 - s) if s != 1 else 0
        if x < cx + VIEW[0] + KEEP[0] and x + a > cx - KEEP[0] and y < cy + VIEW[1] + KEEP[1] and y + b > cy - KEEP[1]: t += (w["sheet"][0] * w["sheet"][1] if "sheet" in w else a * b * w.get("cells", 1)) * 4
    return t + (far_new(cx, cy) if look == "new" and SPANS else FAR)
GOU = fresh.EXTRA.get("gou") if MAIN else None
def gou_items():
    """scripts/lianggou.gd 自己读的图：[(哪儿看得见它 x y w h, 左上角, 横竖速, ref, 宽高, 字节)]，沟坐标。范围和它的 build 一样"""
    g, out = GOU, []
    far = [*g["far_clip"][:3], g["far_until"] + 270]; hole = [*g["out_mask"]["at"], *g["out_mask"]["size"]]; m = g["water"]["mask"]; pool = [*m["at"], *m["open"]["size"]]
    def add(q, zone=None, at=None, ref=1000, size=None):
        p = res(q["pic"]); w, h = q["size"]; at = at or q.get("at", [0, 0]); whole = (w, h * q["cells"])
        if not p.exists() or Image.open(p).size != whole: bad.append(f"{q['pic']} 和 sand_lg.json 写的对不上，重跑 tools/lianggou_make.py"); return
        if max(whole) > MAX_SIDE: bad.append(f"{p.name} 边长超过 {MAX_SIDE}")
        out.append((zone or [*at, w, h], at, q.get("speed", [1, 1]), ref, size or [w, h], w * h * 4 * q["cells"]))
    for q in g["far"]: add(q, far)
    add(g["out_mask"])
    for q in g["out"]: add(q, hole)
    for q in g["water"]["both"] + g["water"]["open"] + g["water"]["shut"]: add(q, pool)
    for q in (m["open"], m["shut"], g["water"]["ring"]): add(q, pool, pool[:2])
    for q in g["anim"] + g["still"] + g["curtain"]["pics"] + [g["wheel"], g["facade"], g["lamp"]["fire"], *g["lamp"]["wall"].values()]: add(q)
    for q in g["leaves"]["pics"]: add(q, [30, 2240, 955, 60], [30, 2240])
    for q in g["front"]: add(q, [0, 0, 2760, 3190], ref=q["ref"])
    dusk = json.loads((ROOT / "data/maps/sand_lg_dusk.json").read_text())      # 变傍晚那几秒，换的两张和灯都在
    for q in dusk["lamps"]: add(q)
    for n, q in dusk["swap"].items(): n == "沙梁" or add(q, far if n in [f["n"] for f in g["far"]] else hole)
    for q in (*g["way"]["layers"], *(g["way"]["dune"][k] | {"size": [960, 60]} for k in ("day", "eve"))): add(q, [*g["out_mask"]["at"], 1640, 1590], ref=g["way"]["ref"])      # 坐吊篮一路身后的集市
    q = Image.open(res(g["lift"]["art"] + "/图.png")).size; out.append(([-9999, -9999, 29999, 29999], [0, 0], [1, 1], 1000, [9999, 9999], q[0] * q[1] * 4))      # 吊篮的零件一直在
    return out
ITEMS = gou_items() if GOU else []
def gou(cx, cy):
    if not GOU: return 0
    cx -= GOU["at"][0]; cy -= GOU["at"][1]; t = 0
    hit = lambda x, y, w, h: x < cx + VIEW[0] + 1000 and x + w > cx - 1000 and y < cy + VIEW[1] + 460 and y + h > cy - 460      # lianggou.gd 的 KEEP
    for zone, (x, y), (sx, sy), ref, size, n in ITEMS:
        rx, ry = ref if isinstance(ref, list) else (ref, 0)
        if hit(*zone) and hit(x + cx - (cx - rx) * sx if (sx, sy) != (1, 1) else x, y + cy - (cy - ry) * sy, *size): t += n
    return t
for cx in range(X0, max(X0 + 1, X - VIEW[0] + 1), 80):
    for cy in range(Y0, max(Y0 + 1, Y - VIEW[1] + 1), 80):
        on = [b for b in B if b[1] < cx + VIEW[0] + KEEP[0] and b[3] > cx - KEEP[0] and b[2] < cy + VIEW[1] + KEEP[1] and b[4] > cy - KEEP[1]]
        if not on: continue
        worst = max(worst, (sum(b[5] for b in on) + max(wides(cx, cy, "old"), wides(cx, cy, "new") + gou(cx, cy)), len(on), (cx, cy)), key=lambda t: t[0])
mb = worst[0] / 1048576
if mb > LIMIT_MB: bad.append(f"最挤的地方要 {mb:.0f} MB，超过 {LIMIT_MB} MB")
print(f"{arg.name}：{len(B)} 块，{X - X0}×{Y - Y0}；最大的一块 {max(b[5] for b in B) / 1048576:.0f} MB；最挤的地方（镜头在 {worst[2]}）同时 {worst[1]} 块、{mb:.0f} MB（不含人）")
print("\n".join("不对：" + t for t in bad) or "没有问题")
sys.exit(bool(bad))
