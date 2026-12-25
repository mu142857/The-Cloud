#!/usr/bin/env python3
"""烘太阳光要用的图：python3 tools/sun_bake.py，约 15 秒，出到 art/sun/。数据改了、挡光的图重画了，重跑这个再 --import。
  <地图>_<块>.png     上半张：R 挡住没有（0 晒得到 / 110 背阴，天光照得到 / 170 东西挡出来的影子 / 255 地底），G 光柱（0 / 128 光柱 / 255 正中），B 这附近有几成是暗的（整个人的明暗用；地底下已经算进了灯和天光）
                      下半张：R 哪里是平地，能铺长影；G 地上哪里已经有画死的影子（人的影子到这儿就停，不叠两层）。没有平地的块没有下半张
  <地图>_<块>_光.png  画好的光柱和灯晕，裁到只剩有光的那一框，钉死的灰点抹掉了。A 255 太阳的 / 160 灯的
  <地图>_屋_<块>_<名>.png  上半张：R 窗玻璃，数越小天黑时亮得越早（0 不是玻璃），G 窗外墙上和地上的一圈光，B 屋里一直亮着的灯照得多亮；下半张：R 白天从窗和门进来多少光，G 傍晚才点的灯照得多亮
  sky.png             天的颗粒：R 天色错开多少，G 光晕错开多少
  <地图>_<块>_水.png  哪里是水，一帧一位，人的倒影用
  sheets.json         每块的光占哪个框、每栋屋占哪个框
  dust.png motes.png  沙尘、光柱里的灰。和试走场景的一样
块里能写：底（0 / 1 / 2）、背阴、地底、挡（图里不透明的地方就挡光）、暗、亮、敞（晒得到，连地底也掀开：通天的井筒），按这个先后盖；光柱、漫、开关、灯 [x, y, 半径, 多亮]、平地、地影（图，land/影子.py 出的那层）。
每一项都是一串，一样东西写成图 {"图", "在"}、多边形、或者方框 [x, y, 宽, 高]。图的路径从 The Cloud 文件夹算起。"""
import json, sys, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import label
sys.dont_write_bytecode = True
R = Path(__file__).resolve().parents[1]; TOP = R.parent; OUT = R / "art/sun"
def box(a, rx, ry):                                      # 方框平均，边上照最近的补
    a = np.pad(a.astype(float), ((ry + 1, ry), (rx + 1, rx)), "edge").cumsum(0).cumsum(1); w, h = 2 * rx + 1, 2 * ry + 1; return (a[h:, w:] - a[:-h, w:] - a[h:, :-w] + a[:-h, :-w]) / (w * h)
def shape(q, b):                                         # 一样东西（图、多边形、方框）在这一块里占哪些像素
    x, y, w, h = b; o = np.zeros((h, w), bool)
    if isinstance(q, dict):
        a = np.array(Image.open(TOP / q["图"]).convert("RGBA"))[..., 3] > 127; dx, dy = q["在"][0] - x, q["在"][1] - y; x0, y0, x1, y1 = max(dx, 0), max(dy, 0), min(dx + a.shape[1], w), min(dy + a.shape[0], h)
        if x1 > x0 and y1 > y0: o[y0:y1, x0:x1] = a[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
        return o
    if not isinstance(q[0], (list, tuple)): q = [[q[0], q[1]], [q[0] + q[2] - 1, q[1]], [q[0] + q[2] - 1, q[1] + q[3] - 1], [q[0], q[1] + q[3] - 1]]
    im = Image.new("1", (w, h)); ImageDraw.Draw(im).polygon([(px - x, py - y) for px, py in q], fill=1); return np.array(im)
def solid(m):                                            # 5 个点里有 3 个是实的才算挡住，细枝条不算，免得身上闪
    p = np.pad(m, 2, "edge").astype(int); return p[2:-2, 2:-2] + p[2:-2, :-4] + p[2:-2, 4:] + p[:-4, 2:-2] + p[4:, 2:-2] >= 3
def lum(a): a = a[..., :3].astype(float) / 255; return np.cbrt(np.where(a > .04045, ((a + .055) / 1.055) ** 2.4, a / 12.92) @ np.array([.2126, .7152, .0722]))      # 看着多亮，0～1
def quiet(a):                                            # 钉死的灰点（陶瓦镇 100,84,56；暗渠都比光柱亮，R 150 以上）抹掉，照旁边的补：游戏里另有会飘的
    d = (a[..., :3] == (100, 84, 56)).all(-1) | (a[..., 0] >= 150); n = np.zeros(a.shape); c = np.zeros(d.shape); ok = (a[..., 3] > 0) & ~d
    best = np.zeros_like(a); q = np.full(d.shape, -1.)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0)): r = np.roll(a, (dy, dx), (0, 1)); k = np.roll(ok, (dy, dx), (0, 1)) & (r[..., 0] > q); best[k] = r[k]; q[k] = r[..., 0][k]
    a = a.copy(); a[d] = best[d]; return a
def block(s):
    """返回 遮罩图、光的图（没有就是 None）、光的框"""
    b = s["框"]; x, y, w, h = b; r = np.full((h, w), (0, 110, 255)[s.get("底", 0)], np.uint8); g = np.zeros((h, w), np.uint8); f = np.zeros((h, w), np.uint8); L = np.zeros((h, w, 4), np.uint8)
    for k, v in (("背阴", 110), ("地底", 255), ("挡", 170), ("暗", 170), ("亮", 0), ("敞", 0)):
        for q in s.get(k, []): m = shape(q, b); m = solid(m) & (r < 170) if k == "挡" else m & (r != 255) if k == "亮" else m; r[m] = v
    X, Y = np.meshgrid(np.arange(w) + x, np.arange(h) + y); D = [np.hypot(X - u, (Y - v) * 1.1) / k for u, v, k, _ in s.get("灯", [])]
    soft_ = np.zeros((h, w), bool)                       # 「漫」：口子上漫进来的一大片，画照画，人身上不切出边
    for q in s.get("漫", []): soft_ |= shape(q, b)
    for q in s.get("光柱", []):
        a = quiet(np.array(Image.open(TOP / q["图"]).convert("RGBA"))); T = np.zeros_like(L); dx, dy = q["在"][0] - x, q["在"][1] - y; x0, y0, x1, y1 = max(dx, 0), max(dy, 0), min(dx + a.shape[1], w), min(dy + a.shape[0], h); T[y0:y1, x0:x1] = a[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
        near = np.zeros((h, w), bool)
        for d, z in zip(D, s.get("灯", [])): near |= (d * z[2] < 46) & (z[2] < 80)      # 灯自己的那一圈；半径 80 以上的是口子上漏进来的天光
        m = (T[..., 3] > 0) & T[..., :3].any(-1); T[~m] = 0; T[m, 3] = 255; T[m & near, 3] = 160; L = np.maximum(L, T); sun = m & ~near & ~soft_; g[sun & (T[..., 0] >= 30)] = 128; g[sun & (T[..., 0] >= q.get("正中从", 80))] = 255
    for q in s.get("平地", []): f[shape(q, b)] = 255
    e = np.zeros((h, w), np.uint8)
    for q in s.get("地影", []): m = shape(q, b); m &= box(m, 2, 2) > .5; l, n = label(m); e[m & (np.bincount(l.ravel())[l] >= 50)] = 255      # 影.png 里混着一小点一小点的，不是影子，滤掉，不然人的影子上会有洞
    soft = box(np.where(g > 0, 0, np.where(r == 110, .5, r > 0)), 15, 20); deep = r == 255; lamp = np.full((h, w), float(s.get("微光", 0)))
    for d, z in zip(D, s.get("灯", [])): lamp = np.maximum(lamp, z[3] * np.exp(-d ** 2))
    soft = np.where(deep, 1 - np.maximum(.35 * (1 - box(np.where(g > 0, 0., 1.), 15, 20)), .75 * lamp), soft)
    top = np.dstack([r, g, (soft * 255).round().astype(np.uint8)]); out = np.concatenate([top, np.dstack([f, e, f * 0])]) if f.any() else top
    rows, cols = np.flatnonzero(L[..., 3].any(1)), np.flatnonzero(L[..., 3].any(0))
    if not len(rows): return out, None, []
    j, i = rows[0], cols[0]; H, W = rows[-1] + 1 - j, cols[-1] + 1 - i; return out, L[j:j + H, i:i + W], [int(x + i), int(y + j), int(W), int(H)]
PAD = 30                                                 # 屋子的图四边多留的，给照到墙外、地上的光
def house(s):
    """一栋屋：窗、口（敞着的柜台、门）、灯、晚灯照图旁边的 说明.json，taowa.json 里写了的盖过它；都是屋子自己图里的坐标（左上角 = 0, 0）"""
    d = TOP / s["图"]; note = json.loads((d / "说明.json").read_text()) if (d / "说明.json").exists() else {}; s = {k: [q["灯"] if isinstance(q, dict) else q for q in note.get(k, [])] for k in ("窗", "口", "灯", "晚灯")} | s; rd = lambda n: np.array(Image.open(d / f"{n}.png").convert("RGBA")); wall, body = rd("前墙"), rd("屋身"); h, w = wall.shape[:2]; P = lambda a: np.pad(a, ((PAD, PAD), (PAD, PAD)) + ((0, 0),) * (a.ndim - 2)); wall, body = P(wall), P(body); H, W = wall.shape[:2]; Y, X = np.mgrid[:H, :W]; X, Y = X - PAD, Y - PAD
    glass = np.zeros((H, W), np.uint8); hole = np.zeros((H, W), bool); win = np.zeros((H, W), bool); on = wall[..., 3] > 127; rng = np.random.default_rng(len(s["图"]))
    im = rd("窗")[..., 3] > 127 if (d / "窗.png").exists() else None      # 有「窗.png」就照它：不透明的地方是玻璃
    lamps = s["灯"] + s["晚灯"]; home = lambda x, y, a, b: any(np.hypot(max(x - u, u - x - a, 0), max(y - v, v - y - b, 0) * 1.1) < k * .62 for u, v, k, _ in lamps)      # 灯照得到的窗才亮：屋里有人的那几扇，不是整面墙都亮
    sky_ = np.zeros((H, W))                               # 白天从哪些口子进光：所有的窗和门，不管晚上亮不亮
    for x, y, a, b in s["窗"] + s["口"]: sky_[max(y + PAD, 0):y + PAD + b, max(x + PAD, 0):x + PAD + a] = 1
    s["窗"] = [q for q in s["窗"] if home(*q)]; s["口"] = [q for q in s["口"] if home(*q)]
    for i, (x, y, a, b) in enumerate(s["窗"]): z = (X >= x) & (X < x + a) & (Y >= y) & (Y < y + b); m = z & P(im) if im is not None else z & on & (lum(wall) > s.get("棂", .3)); glass[m] = 40 + int(rng.integers(0, 170)); win |= m
    for x, y, a, b in s.get("口", []): hole |= (X >= x) & (X < x + a) & (Y >= y) & (Y < y + b) & ~on
    src = (win | hole) * 1.; foot = h - 1; near = np.zeros((H, W))
    for r, k in ((3, .55), (8, .75), (16, .9)): near = np.maximum(near, np.clip(box(src, r, r) * 2.2, 0, 1) * k)
    land = Y >= foot; spill = np.zeros((H, W))
    for i in np.flatnonzero(src.any(0)): v = np.exp(-((X - (i - PAD)) / 20.) ** 2) * np.clip(1 - (Y - foot) / 9., 0, 1) * land; spill = np.maximum(spill, v)
    halo = np.where(land, spill * .8, near * (on | (body[..., 3] > 127)) * ~win); halo = np.floor(halo * 5 + .5) / 5      # 分档，和画出来的灯晕一样一圈一圈的
    ragged = (np.random.default_rng(5).random((H // 2 + 1, W // 3 + 1)).repeat(2, 0).repeat(3, 1)[:H, :W] - .5) * .16; halo = np.where(halo > 0, np.floor(np.clip(halo + ragged, 0, 1) * 5 + .5) / 5, 0)
    lamp = np.zeros((H, W)); day = np.clip(box(sky_, 14, 14) * 2.4, 0, 1)
    late = lamp.copy()
    for n, z in (("灯", lamp), ("晚灯", late)):
        for x, y, r, k in s.get(n, []): np.maximum(z, k * np.exp(-(np.hypot(X - x, (Y - y) * 1.1) / r) ** 2), out=z)
    day = np.maximum(day, np.clip(box(sky_, 40, 40) * 2.6, 0, .7)); u = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8); return np.concatenate([np.dstack([glass, u(halo), u(lamp)]), np.dstack([u(day), u(late), glass * 0])]), [s["在"][0] - PAD, s["在"][1] - PAD, W, H]
def sky():
    sys.path.insert(0, str(TOP / "云/tools/sand_town/背景")); from 逆光 import B, fbm, noise, UPY
    l = B("天"); h, w = l.h + UPY, l.w; a = (fbm(w, h, 90, 14, 3) - .5) * 26; q = np.zeros((h, w)); m = B("光晕"); n = (noise(m.w, m.h, 34, 16, 2) - .5) * 12; q[UPY:UPY + m.h, :m.w] = n[:h - UPY]; f = lambda v: np.clip(v * 4 + 128, 0, 255).round().astype(np.uint8); return np.pad(np.dstack([f(a), f(q), f(a) * 0]), ((8, 0), (0, 35), (0, 0)), "reflect")      # 从第 -20 行开始；往东接长的那一条照着镜像补
if __name__ == "__main__":
    save = lambda n, a: Image.fromarray(a).save(OUT / n)
    sheets = {}; used = {"sky.png", "dust.png", "motes.png"}; keep = lambda n, a: (save(n, a), used.add(n))
    for p in sorted((R / "data/sun").glob("*.json")):
        j = json.loads(p.read_text()); m = p.stem
        if m == "taowa":
            lack = [b["id"] for b in json.loads((R / "data/maps/sand.json").read_text())["blocks"] if b["id"] not in j["块"] and b["id"] not in j.get("不用填", {})]
            if lack: print("还没填光的块（现在整块算晒得到）：", " ".join(lack))
        for n, s in j["块"].items():
            a, light, at = block(s); assert s["框"][2] <= 2048; keep(f"{m}_{n}.png", a); print(m, n, a.shape[1], "×", a.shape[0], "显存 %.1f MB" % (a.shape[0] * a.shape[1] * 3 / 1e6), "光", at)
            if light is not None: keep(f"{m}_{n}_光.png", light); sheets[f"{m}_{n}"] = at
            if "水" in s:                                # 哪里是水、八帧里哪几帧不是亮的水光：一帧一位。人的倒影只画在这些地方
                q = s["水"]; bits = 0
                for i in range(8): w = np.array(Image.open(TOP / (q["图"] % i)).convert("RGBA")); bits = bits + (((w[..., 3] > 0) & (lum(w) < .46)).astype(np.uint8) << i)
                keep(f"{m}_{n}_水.png", bits); sheets[f"{m}_{n}_水"] = [*q["在"], bits.shape[1], bits.shape[0]]
            for k, qs in s.get("开关", {}).items():      # 开了才亮的光，一个开关一张
                q = qs[0]; a = quiet(np.array(Image.open(TOP / q["图"]).convert("RGBA"))); on = (a[..., 3] > 0) & a[..., :3].any(-1); a[~on] = 0; a[on, 3] = 255; keep(f"{m}_{n}_光_{k}.png", a); sheets[f"{m}_{n}_{k}"] = [*q["在"], a.shape[1], a.shape[0]]; print("  开关", k, sheets[f"{m}_{n}_{k}"])
        for n, s in j.get("屋", {}).items(): a, at = house(s); f = f"{m}_屋_{n.replace('/', '_')}"; keep(f + ".png", a); sheets[f] = at; print(m, "屋", n, at)
    (OUT / "sheets.json").write_text(json.dumps(sheets, ensure_ascii=False)); save("sky.png", sky()); shutil.copy(R / "art/sand_look/out/dust.png", OUT / "dust.png"); shutil.copy(R / "art/sand_look/shed/motes.png", OUT / "motes.png")
    old = [p.name for p in OUT.glob("*.png") if p.name not in used]
    if old: print("用不着了、可以删的：", " ".join(old))
