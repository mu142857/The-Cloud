"""站得上去、踩了会动的六样：菜筐、瓦檐、翻了的大车、破车架、草料包、土屋顶。python3 -B 出.py [装]
cloud_steam/tools/装图.sh 里装完地面就跑「出.py 装」：连抠、连写 data/maps/touch_踩_*.json。后面 jing_make.py 收那三张大图，所以只跑装图.sh，别单跑「装」，不然车会缺一块。
从 cloud_steam 现在用的图里取，出 云/art/sand_town/踩得动/：图.png（每样每一格）、件.json（格子在哪、每一列沉几格、瓦缝、罐子）、抠/<块>.png（大层里要抠掉的，白 = 抠）。
0 格和原画一个像素不差。动法的数在 cloud_steam/data/touch.json，画在 touch_things.gd。房子的 屋身.png、车和草料包的 lower.png 重画过就重跑。坐标 = 镇坐标。"""
import json, sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image
C = Path(__file__).resolve().parents[4]; S = C / "cloud_steam"; O = C / "云/art/sand_town/踩得动"; sys.path.insert(0, str(S / "tools")); import fresh
AT = {b["id"]: b["at"] for b in fresh.blocks(True)}
读 = lambda p: np.array(Image.open(p).convert("RGBA"))


def 原层(b):
    """没抠过的那张。游戏里那张要是没抠（刚装过图、重画过），就把它留一份在 原/，抠完再跑也有得取"""
    f, m, o = S / f"art/newlook/areas/{b}/lower.png", O / f"抠/{b}.png", O / f"原/{b}_lower.png"; a = 读(f)
    if o.exists() and m.exists() and not a[np.array(Image.open(m)) > 0].any(): return 读(o)
    o.parent.mkdir(parents=True, exist_ok=True); o.write_bytes(f.read_bytes()); return a


def 剪(a, at, x, y, w, h): return a[y - at[1]:y - at[1] + h, x - at[0]:x - at[0] + w].copy()


def 沉列(a, d, 到):
    """每一列往下沉 d[x] 格，只挤 到[x] 行以上的，底下不动"""
    o = a.copy()
    for x in np.flatnonzero(d):
        s = a[:, x, 3] > 0
        if not s.any(): continue
        t = int(np.argmax(s)); k = int(d[x]); m = int(到); o[t:t + k, x] = 0; o[t + k:m + k, x] = a[t:m, x]; o[m:m + k, x] = a[m - 1, x]; o[m + k:, x] = a[m + k:, x]
    return o


def 鼓(o, y0, y1, x0, x1):
    """y0～y1 这几行，两边往外鼓一格（外头空着才鼓）"""
    for y in range(y0, y1):
        c = np.flatnonzero(o[y, x0:x1, 3]) + x0
        if len(c) == 0: continue
        for e, s in ((c[0], -1), (c[-1], 1)):
            if 0 <= e + s < o.shape[1] and o[y, e + s, 3] == 0: o[y, e + s] = o[y, e]
    return o


def 转(a, m, cx, cy, 度):
    """把 m 里的像素绕 (cx, cy) 转：放大 8 倍转，再一格取最多的那个颜色"""
    if 度 == 0: return np.where(m[..., None], a, 0).astype(np.uint8)
    h, w = m.shape; K = 8; t = np.deg2rad(度); y, x = np.mgrid[0:h * K, 0:w * K]; X, Y = (x + .5) / K - cx, (y + .5) / K - cy
    u, v = np.floor(X * np.cos(t) + Y * np.sin(t) + cx).astype(int), np.floor(-X * np.sin(t) + Y * np.cos(t) + cy).astype(int); ok = (u >= 0) & (u < w) & (v >= 0) & (v < h); u, v = u.clip(0, w - 1), v.clip(0, h - 1); ok &= m[v, u]
    code = np.where(ok, a[v, u, 0].astype(int) * 65536 + a[v, u, 1].astype(int) * 256 + a[v, u, 2] + 1, 0)
    o = np.zeros((h, w, 4), np.uint8)
    for j in range(h):
        for i in range(w):
            c, n = np.unique(code[j * K:j * K + K, i * K:i * K + K], return_counts=True); q = int(c[n.argmax()])
            if q: q -= 1; o[j, i] = (q >> 16, q >> 8 & 255, q & 255, 255)
    return o


def 叠(b, t):
    o = b.copy(); k = t[..., 3] > 0; o[k] = t[k]; return o


class 图集:
    def __init__(s): s.r, s.y, s.x, s.h = [], 1, 1, 0
    def 放(s, a):
        h, w = a.shape[:2]
        if s.x + w > 700: s.x, s.y, s.h = 1, s.y + s.h + 1, 0
        q = [s.x, s.y, w, h]; s.r.append((a, q)); s.x += w + 1; s.h = max(s.h, h); return q
    def 图(s):
        o = np.zeros((s.y + s.h + 1, 701, 4), np.uint8)
        for a, (x, y, w, h) in s.r: o[y:y + h, x:x + w] = a
        return o


def 筐(T):
    out = {}
    for 名, at, 上, 高, 板 in (("一摞菜筐", (7528, 251), [(0, 20), (20, 40), (40, 56)], 17, False), ("一堆菜筐", (8316, 240), [(11, 39), (41, 69)], 19, True)):
        a = 读(S / f"art/jing/新/集/{名}.png"); w = a.shape[1]; cells, dips = [], []
        for x0, x1 in 上:
            for k in (1, 2):
                d = np.zeros(w, int); d[x0:x1] = k; o = a.copy(); o[:, x0:x1] = 沉列(a[:, x0:x1], d[x0:x1], 高 - 6)
                if 板:                                  # 两只筐上搭着一块板：这头沉，板跟着斜，那头不动
                    o[:2] = 0; mid = (x0 + x1) / 2; 那 = 上[1] if x0 < 40 else 上[0]; m2 = (那[0] + 那[1]) / 2; u = np.clip((np.arange(w) - m2) / (mid - m2), 0, 1.35); d = np.floor(k * u + .5).astype(int).clip(0, k)
                    for x in range(w): o[d[x]:d[x] + 2, x] = a[:2, x]
                鼓(o, 7, 高 - 4, max(x0 - 1, 0), min(x1 + 1, w)); cells.append(T.放(o)); dips.append(d.tolist())
        out[名] = {"at": at, "size": [w, a.shape[0]], "peak": [(p + q) / 2 for p, q in 上], "cells": cells, "dips": dips}
    return out


def 大轮(T, 抠):
    X, Y, W, H = 4330, 330, 66, 70; b = "sand_ganji"; a = 剪(原层(b), AT[b], X, Y, W, H); k = a[..., 3] > 0; y, x = np.mgrid[0:H, 0:W]; cx, cy = 32.5, 38.5      # 大轮.png 里减 10
    板 = k & (y >= 6) & (y <= 12) & (x >= 9) & (x <= 55) & ~((y >= 12) & (x > 20) & (x < 43)); 穗 = k & ~板 & (y >= 11) & (y <= 21) & (((x >= 8) & (x <= 20) & (np.hypot(x + .5 - cx, y + .5 - cy) > 20)) | ((x >= 41) & (x <= 56) & (y <= 17)))
    r = np.hypot(x + .5 - cx, y + .5 - cy); 圈 = k & ~板 & ~穗 & (r >= 23.4); 辕 = k & (x < 28) & (y >= 37) & (y <= 41); 芯 = k & ~板 & ~穗 & ~圈 & ~辕 & (r < 23.4)
    向 = np.arctan2(y + .5 - cy, x + .5 - cx); 头 = np.zeros_like(k)                                             # 辐条插进轮圈的那一小截也跟着转，不然转开了够不着
    for u, v in ((4.5, -24), (18.5, -13.5), (22.5, 3.5), (13, 18.5), (-5.5, 23.5), (-23.5, -5.5), (-11.5, -18.5)): 头 |= 圈 & (r < 25.6) & (np.abs(np.angle(np.exp(1j * (向 - np.arctan2(v, u))))) < .09)
    芯 |= 头; 圈 &= ~头
    # 穗子压着轮圈的那几格：轮圈补上
    补 = np.zeros_like(a); q = (r >= 25.2) & (r < 28.8) & (板 | 穗); 补[q] = [58, 25, 18, 255]; 补[q & (r < 26.3)] = [31, 2, 0, 255]; 补[头 & (r >= 24.4)] = [58, 25, 18, 255]
    cells = {}; 抠[b] = 抠.get(b, []) + [(X, Y, 板 | 穗 | 芯)]
    for t in range(-2, 3):
        芯图 = 转(a, 芯, cx, cy, t * 3.0); d = np.floor(t * (x[0] - cx) / 23 + .5).astype(int).clip(-2, 2)
        for s in (-1, 0, 1):
            o = 芯图.copy() if t or s else np.where((芯)[..., None], a, 0).astype(np.uint8)
            if t or s: o = 叠(补, o)
            for i in range(W):                          # 穗子先画，板压在上头
                for j in np.flatnonzero(穗[:, i]):
                    ii = i + (s if j >= 15 else 0); jj = j + d[i]
                    if 0 <= ii < W and 0 <= jj < H: o[jj, ii] = a[j, i]
            for i in range(W):
                for j in np.flatnonzero(板[:, i]): o[j + d[i], i] = a[j, i]
            if t == s == 0: assert (o[板 | 穗 | 芯] == a[板 | 穗 | 芯]).all()
            cells[f"{t},{s}"] = T.放(o)
    return {"at": [X, Y], "size": [W, H], "block": b, "cells": cells, "dips": {str(t): np.floor(t * (x[0] - cx) / 23 + .5).astype(int).clip(-2, 2).tolist() for t in range(-2, 3)}}


def 破车(T, 抠):
    X, Y, W, H = 8794, 918, 96, 50; b = "sand_ji_x4"; a = 剪(原层(b), AT[b], X, Y, W, H); k = a[..., 3] > 0; y, x = np.mgrid[0:H, 0:W]; cx, cy = 68.5, 25.5; r = np.hypot(x + .5 - cx, y + .5 - cy)
    板 = k & (y >= 6) & (y < 12) & (x >= 3) & (x < 89); 轮 = k & ~板 & (x >= 49) & (x < 88) & (r < 20); 圈 = 轮 & (r >= 14.6); 芯 = 轮 & ~圈; cells = {}; 抠[b] = 抠.get(b, []) + [(X, Y, 板 | 轮)]
    挪 = lambda q, d: np.roll(q, d, axis=1)
    for d in range(-3, 4):
        o = 叠(np.where(圈[..., None], a, 0).astype(np.uint8), 转(a, 芯, cx, cy, np.rad2deg(d / 18.5))); o[(y < 12) & 圈] = a[13, 57]; o = 挪(叠(o, np.where(板[..., None], a, 0).astype(np.uint8)), d); cells[str(d)] = T.放(o)
        if d == 0: assert (o[板 | 轮] == a[板 | 轮]).all()
    return {"at": [X, Y], "size": [W, H], "block": b, "cells": cells}


def 草料(T, 抠):
    X, Y, W, H = 6826, 908, 68, 46; b = "sand_ji_x2"; a = 剪(原层(b), AT[b], X, Y, W, H); y, x = np.mgrid[0:H, 0:W]; 包 = (a[..., 3] > 0) & (y >= 6) & (x >= 4) & (x < 63) & ~((y >= 42) & (x >= 11) & (x < 16)); a = np.where(包[..., None], a, 0).astype(np.uint8); cells, dips = [], []; 抠[b] = 抠.get(b, []) + [(X, Y, 包)]
    peak = [14, 24, 34, 44, 54]
    for p in peak:
        for k in (1, 2, 3, 4):
            u = np.abs(np.arange(W) + .5 - p) / (13 + k * 2.2); d = np.where(u < 1, np.floor(k * np.cos(u.clip(0, 1) * np.pi / 2) ** .8 + .5), 0).astype(int); d[(np.arange(W) < 6) | (np.arange(W) > 60)] = 0
            o = 沉列(a, d, 24)
            if k >= 2: 鼓(o, 14, 14 + k * 5, 0, W // 2) if p < 24 else 鼓(o, 14, 14 + k * 5, W // 2, W) if p > 44 else 鼓(o, 18, 18 + k * 4, 0, W)
            cells.append(T.放(o)); dips.append(d.tolist())
    return {"at": [X, Y], "size": [W, H], "block": b, "still": T.放(a), "peak": peak, "cells": cells, "dips": dips}


def 屋(b, h):
    q = next(x for x in fresh.walk(b, True)["houses"] if x["id"] == h); a = 读(S / f"art/newlook/areas/{b}/houses/{h}/屋身.png"); return a, (q["at"][0] + AT[b][0], q["at"][1] + AT[b][1])


def 瓦(T):
    """一片瓦一片瓦地磕：踩这头，那头翘一格，底下露一条黑缝。盖在原画上"""
    out = {}
    for h, 名 in (("mian", "面铺檐"), ("pi", "拉坯铺顶"), ("yan", "瓦匠檐")):
        a, (hx, hy) = 屋("sand_huaishu", h); n = fresh.walk("sand_huaishu", True)["nodes"]; 线 = {"mian": [n["面铺檐左"], n["面铺檐右"]], "pi": [n["拉坯铺顶左"], [860, 263]], "yan": [[920, 260], [935, 249], [950, 243], [972, 240], [994, 243], [1009, 249], [1020, 256]]}[h]
        lo, hi = max(int(线[0][0] - hx), 1), min(int(线[-1][0] - hx), a.shape[1] - 1); lum = a[..., :3].astype(int).sum(2)
        走 = [round(float(np.interp(hx + c, [q[0] for q in 线], [q[1] for q in 线]))) - hy for c in range(lo, hi)]
        def 顶(c, g):                                  # 这一列瓦面在第几行：离站的那条线最近的、上面空着的那格；上头搁着罐子、烟囱的列就照线算
            s = [j for j in range(max(g - 3, 1), min(g + 4, a.shape[0] - 5)) if a[j, c, 3] and not a[j - 1, c, 3]]; return min(s, key=lambda j: abs(j - g)) if s else None
        t = [顶(lo + i, g) for i, g in enumerate(走)]; 差 = int(np.median([q - g for q, g in zip(t, 走) if q is not None])); t = [q if q is not None and abs(q - g - 差) <= (1 if h == "yan" else 0) else g + 差 for q, g in zip(t, 走)]
        v = np.array([lum[q + 2, lo + i] for i, q in enumerate(t)]); 缝 = [i for i in range(1, len(v) - 1) if v[i] < v[i - 1] - 8 and v[i] <= v[i + 1]]
        keep = [0]
        for i in 缝:
            if i - keep[-1] >= 8: keep.append(i)
        if len(v) - keep[-1] >= 6: keep.append(len(v))
        keep = [round(p + (q - p) * i / n) for p, q in zip(keep, keep[1:]) for n in [max(1, round((q - p) / 15))] for i in range(n)] + keep[-1:]      # 瓦缝看不清的长条，平分
        片 = []
        for p, q in zip(keep, keep[1:]):
            if (v[p:q] < 150).mean() > .3 or not a[[t[i] + 3 for i in range(p, q)], range(lo + p, lo + q), 3].all(): continue              # 塌了的、没瓦的那截不算
            一 = []
            for 头 in (0, 1):                          # 0 = 左头翘，1 = 右头翘
                tt = t[p:q]; top = min(tt); hh = max(tt) - top + 6; o = np.zeros((hh, q - p, 4), np.uint8); n = (q - p + 1) // 2 + 1
                for i in range(q - p):
                    if (i < n) if 头 == 0 else (i >= q - p - n):
                        c = lo + p + i; j = tt[i] - top; o[j:j + 4, i] = a[tt[i]:tt[i] + 4, c]; o[j + 4, i] = [38, 12, 10, 255]
                一.append(T.放(o))
            片.append({"x": hx + lo + p, "w": q - p, "y": hy + min(t[p:q]) - 1, "foot": hy + 走[(p + q) // 2], "cells": 一})
        out[名] = {"house": h, "tiles": 片, "loose": [i for i in range(1, len(片), 4)]}; print(名, len(片), "片", [p["w"] for p in 片])
    return out


def 土顶(T):
    """屋顶不沉：檐口掉土，顶上摞着的罐子、烟囱磕一下（盖在原画上，往上跳一格两格）。罐 = [左, 上, 右, 下, 跳几格]，屋身.png 里的像素"""
    out = {}
    for b, h, 名, 罐 in (("sand_ji_s2", "tang", "糖铺顶", [[77, 16, 97, 30, 1], [77, 0, 94, 16, 2]]), ("sand_ji_s2", "bu", "布庄顶", [[29, 6, 37, 18, 1]]), ("sand_ji_s3", "guan", "罐子铺顶", []), ("sand_ji_s3", "gu", "敲鼓家顶", [[69, 12, 77, 23, 1]]), ("sand_ji_s3", "zhan", "客栈顶", [[133, 0, 158, 17, 1]]), ("sand_ji_s4", "cai", "菜铺顶", []), ("sand_ji_s4", "liang2", "粮行顶", []), ("sand_huaishu", "gang", "缸婆檐", []), ("sand_yaopo", "pu", "通铺顶", [[75, 44, 80, 50, 1], [225, 41, 232, 50, 1]]), ("sand_qu_s3", "xie", "歇脚屋檐", []), ("sand_qu_s2", "gang", "缸沿", [[283, 24, 294, 34, 2]])):
        a, (hx, hy) = 屋(b, h); w = fresh.walk(b, True); l, r = (w["nodes"][k] for k in {"通铺顶": ("通铺脊右", "通铺脊东")}.get(名, (名 + "左", 名 + "右"))); 跳 = []
        for x0, y0, x1, y1, n in 罐: c = np.zeros((y1 - y0 + 1, x1 - x0, 4), np.uint8); c[:-1] = a[y0:y1, x0:x1]; k = c[-2, :, 3] > 0; c[-1, k] = [58, 24, 20, 255]; 跳.append({"at": [hx + x0, hy + y0], "cell": T.放(c), "hop": n})
        out[名] = {"block": b, "x0": l[0] + AT[b][0], "x1": r[0] + AT[b][0], "y": l[1] + AT[b][1], "hops": 跳}
    out["缸沿"].update(kind="踩_缸沿", x1=2202)                                    # 那口当房子的老缸：缸口是陶的，不沉。再往东是搭着的木板，板自己会沉
    out["残骸顶"] = {"kind": "踩_残骸", "block": "sand_ji_s1", "x0": 5925, "x1": 6045, "y": 352, "hops": []}      # 大秤倒下来的铁架子：不沉，掉锈和草渣。没倒的时候没有那条平台，踩不到
    return out


def main():
    (O / "抠").mkdir(parents=True, exist_ok=True); T, 抠 = 图集(), {}; J = {"_comment": "云/tools/sand_town/踩得动/出.py 出的，不要手改。坐标 = 镇坐标", "菜筐": 筐(T), "大轮": 大轮(T, 抠), "破车": 破车(T, 抠), "草料": 草料(T, 抠), "瓦": 瓦(T), "土顶": 土顶(T)}
    图们 = {}
    for b, l in 抠.items():
        m = np.zeros(原层(b).shape[:2], np.uint8)
        for x, y, q in l: x -= AT[b][0]; y -= AT[b][1]; m[y:y + q.shape[0], x:x + q.shape[1]] |= (q * 255).astype(np.uint8)
        图们[b] = (原层(b), m)
    a = T.图(); Image.fromarray(a).save(O / "图.png", optimize=True); (O / "件.json").write_text(json.dumps(J, ensure_ascii=False, separators=(",", ":")) + "\n"); print("图", a.shape[1], a.shape[0], len(T.r), "格")
    (O / "大图").mkdir(exist_ok=True); 大 = []                                        # 从 lower 里抠出来的三件，各当一张跨块的大图，cloud_steam/tools/jing_make.py 来收
    for n, k, q in (("踩_大车轮", "大轮", J["大轮"]["cells"]["0,0"]), ("踩_破车架", "破车", J["破车"]["cells"]["0"]), ("踩_草料包", "草料", J["草料"]["still"])):
        x, y, w, h = q; Image.fromarray(a[y:y + h, x:x + w]).save(O / f"大图/{n}.png", optimize=True); 大.append({"layer": n, "pic": f"大图/{n}.png", "at": J[k]["at"], "size": [w, h], "over": ["lower", 1], "look": "new"})
    (O / "大图.json").write_text(json.dumps(大, ensure_ascii=False, indent=1) + "\n")
    if "装" not in sys.argv: return
    for b, (原, m) in 图们.items():                                                # 抠掉。格子、大图都存好了才动游戏里那张
        c = 原.copy(); c[m > 0] = 0; Image.fromarray(m).save(O / f"抠/{b}.png", optimize=True); f = S / f"art/newlook/areas/{b}/lower.png"
        if (读(f) != c).any(): Image.fromarray(c).save(f)
    sys.path.insert(0, str(S / "tools")); import touch_tread; touch_tread.main(); import touch_street; touch_street.register()


if __name__ == "__main__": main()
