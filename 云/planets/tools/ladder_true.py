"""tools/ladder_true.py：全星球能爬的木梯，两根长杆拉直。板.py 的 做梯() 给每根杆画了个「弯」，画出来是隔二三十行错一格，像对歪了的两截棍。
以脚那一段为准，上头整段挪过去；横档两头跟着接到杆上，要长一格就在当中添一列，要短一格就去一列。绳梯本来是软的，斜板本来是斜的，不动。爬的位置 x、y0、y1 和每档的高低一个不改。
拆集市 / 拆陶瓦镇 / 拆暗渠 / 拆屋里 / 拆桥 / 换短井 重跑以后跑一遍，跑几遍都一样：python3 -B tools/ladder_true.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]; SRC = ROOT.parent / "art/sand_town"
DIRS = [ROOT / "art/newlook/lianggou/踩上去会动", SRC / "凉沟/踩上去会动"] + [d / n for n in ("集市", "陶瓦镇", "暗渠", "屋里") for d in (ROOT / "art/newlook/踩上去会动", SRC / "踩上去会动")]
SKIP = {"上街斜板", "短井下半截"}                     # 斜的；短井下半截是另一套画法，本来就直
ON = {"深井上半截": "深井下半截", "歇脚井上半截": "歇脚井下半截"}      # 上下两截是一架：上半截照下半截的脚
FEET = {n: (1, 0) for n in ("梯8162_728", "梯8490_704", "梯8942_666", "梯9284_670")}      # 斜坡上够不着地的脚，左、右各往下接几行
def rods(a, mx):
    """两根杆每一行的正中在哪一列"""
    out = []
    for lo, hi in ((0, mx), (mx, a.shape[1])):
        c = [None] * len(a)
        for y in range(len(a) - 1, -1, -1):
            x = np.flatnonzero(a[y, lo:hi, 3]) + lo
            if len(x) in (3, 5): c[y] = int(x[0] + x[-1]) // 2
            elif len(x): near = c[y + 1] if y + 1 < len(a) else None; c[y] = near if near is not None and x[0] <= near <= x[-1] else int(round(x.mean()))      # 杆头缺角、错开那一行：跟下面一行
        out.append(c)
    return out
def foot(c):
    """脚那一段在哪一列；最后一段不到 8 行的不算脚，是末尾又错了一下"""
    q = [v for v in c if v is not None]; i = len(q)
    while i:
        j = i
        while j and q[j - 1] == q[i - 1]: j -= 1
        if i - j >= 8: return q[i - 1]
        i = j
    return q[-1]
def whole(a, t):
    x, y, w, h = t["side"]; o = a[y:y + h, x:x + w].copy(); X, Y = t["side_at"]; out = np.zeros((h + 12, w + 24, 4), np.uint8); out[:h, 12:12 + w] = o
    for g in t["rungs"]: u, v, p, q = g["cell"]; b = out[g["at"][1] - Y:, g["at"][0] - X + 12:][:q, :p]; s = a[v:v + q, u:u + p][:len(b)]; m = s[..., 3] > 0; b[m] = s[m]
    return out
def straight(a, t, to, tray):
    x, y, w, h = t["side"]; X, Y = t["side_at"]; mx = t["x"] - X; o = a[y:y + h, x:x + w].copy(); C = rods(o, mx); to = to or [foot(c) for c in C]; n = 0; new = np.zeros_like(o)
    for (lo, hi), c, k in zip(((0, mx), (mx, w)), C, to):
        for r in range(h):
            if c[r] is None: continue
            xs = np.flatnonzero(o[r, lo:hi, 3]) + lo; xs = xs[np.abs(xs - c[r]) <= (1 if len(xs) == 4 else 2)]; new[r, xs + k - c[r]] = o[r, xs]; n += c[r] != k      # 错开的那一行多出一格，去掉
        for r in range(1, h):                                               # 错开的那一行缺的格，照上一行
            if c[r] is not None and c[r - 1] is not None and r > 6:
                for q in range(k - 1, k + 2):
                    if not new[r, q, 3]: new[r, q] = new[r - 1, q]
    a[y:y + h, x:x + w] = new
    for g in t["rungs"]:
        r = min(max(int(round(g["y"])) - Y, 0), h - 1); near = lambda c: next(c[q] for k in range(h) for q in (r - k, r + k) if 0 <= q < h and c[q] is not None)
        l, m = to[0] - near(C[0]), to[1] - near(C[1]); g["at"][0] += l
        if l == m: continue
        u, v, p, q = g["cell"]; s = a[v:v + q, u:u + p].copy(); a[v:v + q, u:u + p] = 0; mid = p // 2; d = m - l
        s = np.concatenate([s[:, :mid], np.repeat(s[:, mid:mid + 1], d, 1), s[:, mid:]], 1) if d > 0 else np.concatenate([s[:, :mid], s[:, mid - d:]], 1); tray.append((g["cell"], s))
    return n, to
def reach(a, t, tray):
    """斜坡上够不着地的脚往下接"""
    for i, d in enumerate(FEET.get(t["name"], ())):
        if not d or t.get("reach"): continue
        x, y, w, h = t["side"]; o = np.concatenate([a[y:y + h, x:x + w], np.zeros((d, w, 4), np.uint8)]); mx = t["x"] - t["side_at"][0]; s = np.s_[:mx] if i == 0 else np.s_[mx:]
        for r in range(h, h + d): o[r, s] = o[r - d, s]
        a[y:y + h, x:x + w] = 0; tray.append((t["side"], o)); t["reach"] = True
def gate():
    """湿印子后头放下来的坑壁梯，wet_gate.png 里另存了一整架（门/湿印子.py 的 梯子()），放到底那一刻换成 hang.gd 画的，两份要一样"""
    d = ROOT / "art/newlook/踩上去会动/陶瓦镇"; t = next(q for q in json.loads((d / "件.json").read_text())["locked"] if q["name"] == "坑壁梯"); w = whole(np.array(Image.open(d / "图.png").convert("RGBA")), t); X, Y = t["side_at"]
    book = json.loads((ROOT / "art/newlook/wet_gate.json").read_text()); u, v, p, q = book["cells"]["ladder"][0]; x, y = book["at"]["ladder"]; cell = np.zeros((q, p, 4), np.uint8); dx, dy = X - 12 - x, Y - y; rows = min(q - dy, len(w))
    for c in range(w.shape[1]):
        if 0 <= c + dx < p: cell[dy:dy + rows, c + dx] = w[:rows, c]
    for f in (ROOT / "art/newlook/wet_gate.png", SRC / "门/湿印子/wet_gate.png"):
        a = np.array(Image.open(f).convert("RGBA"))
        if (a[v:v + q, u:u + p] != cell).any(): a[v:v + q, u:u + p] = cell; Image.fromarray(a).save(f, optimize=True); print("过场里的坑壁梯", f.parent.name)
def main():
    for d in DIRS:
        text = (d / "件.json").read_text(); J = json.loads(text); a = np.array(Image.open(d / "图.png").convert("RGBA")); was = a.copy(); tray = []; T = {t["name"]: t for t in J["things"] + J.get("locked", [])}; moved = 0; done = {}
        for name in sorted((n for n, t in T.items() if t["type"] == "lean" and n not in SKIP), key=lambda n: n in ON):
            t = T[name]; X = t["side_at"][0]; to = None
            if name in ON: q = T[ON[name]]; to = [c + q["side_at"][0] - X for c in done[ON[name]]]
            old = whole(a, t); before = len(tray); n, done[name] = straight(a, t, to, tray); moved += n > 0
            if n and "dip" in t: t["_dip"] = old
            reach(a, t, tray)
        x = y = tall = 0; W = a.shape[1]; H = len(a)
        for cell, s in sorted(tray, key=lambda q: -len(q[1])):
            if x + s.shape[1] > W: x, y, tall = 0, y + tall + 1, 0
            cell[:] = [x, H + 1 + y, s.shape[1], len(s)]; x += s.shape[1] + 1; tall = max(tall, len(s))
        if tray:
            a = np.concatenate([a, np.zeros((y + tall + 1, W, 4), np.uint8)])
            for (u, v, p, q), s in tray: a[v:v + q, u:u + p] = s
        for t in T.values():                                                    # 照在水里的那一份（最底下 110 行）：同一格的颜色跟着原来的挪，新露出来的照同色的格子
            old = t.pop("_dip", None)
            if old is None: continue
            u, v, p, q = t["dip"]["cell"]; e = int(t["y1"]) - t["side_at"][1]; dip = a[v:v + q, u:u + p].copy(); k = t["dip"]["foot"] - (t["x"] - t["side_at"][0]) - 12; o, w = (np.roll(z[e - q:e], k, 1)[:, :p] for z in (old, whole(a, t)))
            m = o[..., 3] > 0; assert (m == (dip[..., 3] > 0)).all(), ("倒影和梯子对不上", t["name"]); tone = {tuple(c): tuple(s) for c, s in zip(o[m].tolist(), dip[m].tolist())}; new = np.zeros_like(dip)
            for r, c in zip(*np.nonzero(w[..., 3])): s = tuple(w[r, c].tolist()); new[r, c] = tone.get(s) or tone[min(tone, key=lambda z: sum(abs(z[i] - s[i]) for i in range(3)))]
            a[v:v + q, u:u + p] = new
        if a.shape != was.shape or (a != was).any():
            Image.fromarray(a).save(d / "图.png", optimize=True); (d / "件.json").write_text(json.dumps(J, ensure_ascii=False, separators=(",", ":") if '"type":"' in text else (", ", ": ")) + ("\n" if text.endswith("\n") else ""))
        print(d.parent.name if d.name == "踩上去会动" else d.name, "拉直", moved, "架，换了大小的格", len(tray))
if __name__ == "__main__": main(); gate()
