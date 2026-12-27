#!/usr/bin/env python3
"""摆在路上的东西有没有悬空。以后每次摆东西、挪路、换地面的图都跑：
  python3 tools/float_check.py          新画面，列出差 2 像素以上的；有悬空就退出 1
  python3 tools/float_check.py --写     先把斜路上的东西该沉几像素、埋进土的那截从哪一行裁，写进 data/maps/sand_sink.json（只管新画面），再查
  python3 tools/float_check.py --old    旧画面    --all 合格的也列    --陷 只列埋得深的    块名… 只查这几块
怎么量：一件东西每一列最低的一行不透明像素，和脚下画出来的地面（路 + data/ground*.json 量到的高低）逐列比。
左右各取靠边的四分之一，那一头离地最近的几像素算那一头的（桌子就是桌腿，罐子就是罐底）。正数 = 悬空，负数 = 埋进土里。
data/maps/sand_sink.json 里写了的（顺着斜路往下沉几像素，埋进土的那截裁掉，scripts/town.gd 的 _buried），按沉完、裁完算。
人、会动的东西、凉沟里单摆的也算：人的脚印按左右各 9 像素。挂着的、摆在屋顶架子上的、离路 12 像素以上的不归路管，另列一份，和底下的图比。"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import swing, fresh

ROOT = Path(__file__).resolve().parents[1]
FAR = 12                 # 离路多远以内算摆在这条路上
REST = {"摊_瓜": "堆在板车上", "摊_花布": "挂在棚架上"}      # 看过图、确实不着地的
PAD = {q["id"]: q for q in json.loads((ROOT / "../art/sand_town/垫石/垫石.json").read_text())}      # 底下垫了石头的十件（sand-land）：该沉多少、从哪裁照它的数，不往土里按
REST |= {n: "底下垫着石头" for n in PAD}
NONE = -999999          # 这一列什么都没画
MOST = 2                 # 差几像素算悬空


def pic(rel, new):
    q = ROOT / "art/newlook" / rel
    return q if new and q.exists() else ROOT / "art" / rel


def bottoms(im):
    """每一列最低的不透明像素下面那一行；没有的 NONE"""
    a = np.array(im.convert("RGBA"))[..., 3] >= 128
    return np.where(a.any(0), a.shape[0] - a[::-1].argmax(0), NONE)


class Ground:
    def __init__(self, new):
        self.new, g = new, json.loads((ROOT / f"data/ground{'_new' if new else ''}.json").read_text())["paths"]
        self.lines, self.at, self.walks = [], {}, {}
        for b in fresh.blocks(new):
            w = self.walks[b["id"]] = fresh.walk(b["id"], new)
            self.at[b["id"]] = b["at"]
            for i, p in enumerate(w["paths"]):
                pts = sorted(p["points"])
                if p["kind"] == "ladder" or pts[-1][0] - pts[0][0] < 2: continue
                x0, x1 = int(np.ceil(pts[0][0])), int(pts[-1][0])
                y = np.interp(np.arange(x0, x1 + 1), [q[0] for q in pts], [q[1] for q in pts])
                d = g.get(f"{b['id']}#{p.get('no', i)}"); path = y + b["at"][1]
                if d: y = y + np.interp(np.arange(x0, x1 + 1), np.arange(len(d["d"])) + d["x"], d["d"])
                self.lines.append((x0 + b["at"][0], y + b["at"][1], p["kind"], f"{p['a']}→{p['b']}", path))

    def under(self, x0, x1, y):
        """x0～x1 这一段底下、离 y 最近的那条路，每一列画出来的地面。一条不够长就拿挨着的接上"""
        xs = np.arange(x0, x1 + 1); mid = (x0 + x1) / 2; best = None
        for l in self.lines:
            i = int(round(mid)) - l[0]
            if 0 <= i < len(l[1]) and (best is None or abs(l[1][i] - y) < best[0]): best = (abs(l[1][i] - y), l)
        if best is None: return None, "", 999
        self.gap = best[1][4][int(round(mid)) - best[1][0]] - y                # 那条路的线（没算画出来的高低）离 y 多远
        out = np.full(len(xs), np.nan)
        for l in [best[1]] + [l for l in self.lines if l is not best[1]]:
            i = xs - l[0]; ok = (i >= 0) & (i < len(l[1])) & np.isnan(out)
            if not ok.any(): continue
            v = l[1][i[ok]]
            if l is not best[1]:
                have = np.flatnonzero(~np.isnan(out)); near = out[have[np.abs(have[:, None] - np.flatnonzero(ok)).argmin(0)]]
                v = np.where(np.abs(v - near) <= 14, v, np.nan)
            out[ok] = v
        return out, best[1][3] + ("（台阶）" if best[1][2] == "stairs" else ""), best[0]


def ends(low, ground):
    """low 每一列的底（世界坐标，没有的 NONE）。返回 [左头差, 右头差, 底边哪一列到哪一列]"""
    has = np.flatnonzero(low > NONE)
    if not len(has): return None
    slope = abs(np.nanmax(ground) - np.nanmin(ground)) if not np.isnan(ground).all() else 0
    base = has[low[has] >= low[has].max() - 3 - min(slope, 14)]
    a, b = base[0], base[-1]; q = max(2, (b - a + 1) // 4)
    gap = np.where(low > NONE, ground - low, np.nan)
    f = lambda s: float(np.nanmin(s)) if (~np.isnan(s)).any() else np.nan
    return f(gap[a:a + q]), f(gap[b - q + 1:b + 1]), a, b


def things(G, raw=False):
    """[(哪一类, 块, 名字, 左上角世界坐标, 图, 数据)]。raw = 图不裁"""
    out = []
    for b, w in G.walks.items():
        ox, oy = G.at[b]
        for p in w["props"]:
            if p["id"].startswith("垫石_") or p["id"] == "岔渠底_罐口": continue      # 罐口嵌在墙里，不落地
            f = pic(f"areas/{b}/props/{p.get('file', p['id'])}.png", G.new)
            if f.exists(): out.append(("摊子" if "when" in p else "小物件", b, p["id"], (ox + p["at"][0], oy + p["at"][1]), fresh.buried(Image.open(f), p) if not raw else Image.open(f), p))
    planet = json.loads((ROOT / "data/world.json").read_text())["planets"]["sand"]
    folk = []
    def find(o, who="", name=""):
        if isinstance(o, dict):
            who, name = o.get("who", who), o.get("name", o.get("id", name))
            if "at" in o and "area" in o and "y" in o: folk.append((o, who, name))
            for v in o.values(): find(v, who, name)
        elif isinstance(o, list):
            for v in o: find(v, who, name)
    find(planet)
    if G.new:                                                                  # 新画面里换了地方站的
        for q in fresh.NEW.get("people", []):
            for o, who, name in folk:
                if o["area"] == q.get("area") and name == q.get("name") and set(q.get("when", [])) & set(o.get("when", [])): o.update({k: q[k] for k in ("at", "y", "lift") if k in q})
    for o, who, name in folk:
        if o["area"] not in G.at: continue
        ox, oy = G.at[o["area"]]
        out.append(("人", o["area"], f"{name}（{'、'.join(o.get('when', []))}）", (ox + o["at"], oy + o["y"]), None, o))
    if G.new:
        g = fresh.EXTRA["gou"]
        for i in g["still"] + g["anim"]:
            if any(c in i["n"] for c in "光水灯") or i["n"].startswith("近岸"): continue      # 光、水面、吊着的
            f = ROOT / i["pic"].removeprefix('res://planets/')
            im = Image.open(f).convert("RGBA")
            if i["cells"] > 1: im = im.crop((0, 0, *i["size"]))
            out.append(("凉沟单摆的", "gou", i["n"], (g["at"][0] + i["at"][0], g["at"][1] + i["at"][1]), im, i))
    if G.new:                                                                  # 集市的货、棚架、摊子的大图（按时段换的只看开着的）
        ox, oy = G.at["sand_huaishu"]
        for i in json.loads((ROOT / "data/maps/sand_jing.json").read_text())["wide"]:
            if i.get("look", "new") != "new" or i.get("over", ["", 0])[0] != "main" or "speed" in i or any(c in i["layer"] for c in "光影水岸火晾鸽落"): continue
            f = ROOT / i["pic"].removeprefix('res://planets/')
            if not f.exists(): continue
            im = Image.open(f).convert("RGBA")
            if i.get("cells", 1) > 1: im = im.crop((0, 0, *i["size"]))
            out.append(("大图", "sand_jing", i["layer"], (ox + i["at"][0], oy + i["at"][1]), im, i))
    for f in sorted((ROOT / "data/maps").glob("touch_*.json")):
        if f.stem.endswith("_new") != G.new: continue
        t = json.loads(f.read_text()); ox, oy = G.at[t["block"]]
        for q in t["things"]:
            if "prop" in q and "at" in q and (e := ROOT / t["props"].removeprefix('res://planets/') / f"{q['prop']}.png").exists(): out.append(("碰得动的", t["block"], q["prop"], (ox + q["at"][0], oy + q["at"][1]), Image.open(e), q))
    return out


def look(G, t):
    kind, block, name, (x, y), im, data = t
    if kind == "人":
        ground, line, far = G.under(round(x) - 9, round(x) + 9, y); y = round(y + G.gap) - data.get("lift", 0)          # 人站在路的线上，不是数据里写的 y
        if ground is None or np.isnan(ground[[0, -1]]).all(): return None
        mid = ground[9] - y
        return dict(l=float(np.nanmin(ground[:3])) - y, r=float(np.nanmin(ground[-3:])) - y, mid=mid, line=line, far=far, slope=float(ground[-1] - ground[0]), w=18)
    x, y = round(x), round(y)
    low = bottoms(im); has = np.flatnonzero(low > NONE)
    if not len(has): return None
    bottom = y + low.max(); low = np.where(low > NONE, low + y, NONE)
    ground, line, far = G.under(x + has[0], x + has[-1], bottom)
    if ground is None: return dict(far=999, line="", l=0, r=0, slope=0, w=0)
    ground = np.concatenate([np.full(has[0], np.nan), ground, np.full(len(low) - has[-1] - 1, np.nan)])
    e = ends(low, ground)
    s = ground[e[2]:e[3] + 1]; s = s[~np.isnan(s)]
    return dict(l=e[0], r=e[1], ground=ground - y, line=line, far=far, slope=float(s[-1] - s[0]) if len(s) else 0, w=int(e[3] - e[2] + 1))


def front(G):
    """最前面那层：镜头走到哪都不该看见它的底边悬着。一团一团看，底边不在屏幕外、也不是从上面挂下来的，就列出来"""
    from scipy.ndimage import label
    V = [dict(v) for v in json.loads((ROOT / "data/maps/sand.json").read_text())["views"]]
    for v in V: v.update(fresh.NEW["views"].get(v["name"], {}))
    cams = []
    for x0, y, kind, name, path in G.lines:
        for k in range(0, len(y), 12):
            x, yy = x0 + k, path[k]; r = lambda key: [v for v in V if key in v and 0 <= x - v["rect"][0] <= v["rect"][2] and 0 <= yy - v["rect"][1] <= v["rect"][3]]
            if not r("frame"): continue
            b = r("frame")[0]["frame"]; foot = r("foot")[0]["foot"] if r("foot") else 203
            cams.append((min(max(x - 200, b[0]), b[0] + b[2] - 480), min(max(yy - foot, b[1]), b[1] + b[3] - 270)))
    C = np.array(cams); out = []
    for i in json.loads((ROOT / "data/maps/sand_jing.json").read_text())["wide"]:
        if i.get("look", "new") != "new" or i.get("over", ["", 0])[0] != "最前" or "with" in i: continue      # with = 叠在别人身上的傍晚暖橙
        f = ROOT / i["pic"].removeprefix('res://planets/')
        if not f.exists(): continue
        im = Image.open(f).convert("RGBA"); at = 3 * i["size"][0] if "wind" in i else 0; im = swing.pose(im, i["size"], i["hang"]) if "hang" in i else im.crop((at, 0, at + i["size"][0], i["size"][1])); lab, n = label(np.array(im)[..., 3] >= 128, np.ones((3, 3)))
        for k in range(1, n + 1):
            ys, xs = np.nonzero(lab == k)
            if len(ys) < 200: continue
            sx = i["at"][0] + (C[:, 0] - i.get("ref", 0)) * (1 - i.get("speed", 1)) - C[:, 0]
            sy = i["at"][1] - C[:, 1]; flat, leave, h = i.get("flat", [0, 0]), i.get("leave", 0), i["size"][1]; sy = np.minimum(sy, 0) if flat[0] else sy; sy = np.maximum(sy, 270 - h) if flat[1] else sy      # 平边贴着屏幕，换层整件挪出去：和 stream.gd 一样
            if leave:
                g = lambda a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((C[:, 1] - a) / (b - a), 0, 1)); a = g(*i["fade_y"][:2]) * (1 - g(*i["fade_y"][2:])); sy = sy + (1 - a * a * (3 - 2 * a)) * leave * np.maximum(sy + h if leave < 0 else 270 - sy, 0)
            f0 = i.get("fade_y", [-9999, -9998, 9998, 9999]); live = (C[:, 1] > f0[0] + 6) & (C[:, 1] < f0[3] - 6)      # 换了一条街就淡掉的，淡掉以后不算
            on = live & (sx + xs.max() > 8) & (sx + xs.min() < 472) & (sy + ys.max() < 262) & (sy + ys.min() > 4)
            if on.any(): c = C[int(np.flatnonzero(on)[0])]; out.append((i["layer"] + "/" + f.stem, len(ys), int(i["at"][1] + ys.max()), tuple(int(v) for v in c), int(on.sum())))
    return out


def write():
    """斜路上的东西：低的那头刚好着地，高的那头埋进去；一列一列记下从图的第几行往下裁掉"""
    fresh.SINK.clear(); G = Ground(True); out = {}
    for t in things(G, True):
        if t[0] not in ("小物件", "摊子") or G.new and t[2] in PAD: continue
        r = look(G, t)
        if r is None or r["far"] > FAR or abs(r["slope"]) < 3 or max(r["l"], r["r"]) < 1 and min(r["l"], r["r"]) > -3 or max(r["l"], r["r"]) > 8: continue
        down = max(0, round(max(r["l"], r["r"]))); h = t[4].height
        if not down and t[1].startswith("sand_lg_"): continue      # 凉沟长青苔的石头、盆是照着石台画的，盖在前面是对的
        line = r["ground"] - down; line = np.interp(np.arange(len(line)), np.flatnonzero(~np.isnan(line)), line[~np.isnan(line)])
        cut = np.minimum(h, np.maximum(0, np.round(line))); a = np.array(t[4].convert("RGBA"))[..., 3] > 0
        if not down and not a[np.arange(h)[:, None] >= cut[None, :]].any(): continue      # 什么也不用裁
        out.setdefault(t[1], {})[t[2]] = dict(down=down, cut=[int(min(h, max(0, round(v)))) for v in line])
    for n, q in PAD.items(): out.setdefault(q["block"], {})[n] = q["sink"]
    rows = ",\n".join(f' {json.dumps(b)}: {{\n' + ",\n".join(f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v)}" for k, v in q.items()) + "\n }" for b, q in out.items())
    (ROOT / "data/maps/sand_sink.json").write_text('{\n "_comment": "tools/float_check.py --写 生成，不要手改。斜路上的东西往下沉几像素（down），一列一列从图的第几行往下埋在土里（cut）。scripts/worldmap.gd、tools/fresh.py 读，scripts/town.gd 裁",\n' + rows + "\n}\n")
    fresh.SINK.update(json.loads((ROOT / "data/maps/sand_sink.json").read_text()))
    print(f"写了 {sum(map(len, out.values()))} 件")


def main():
    if "--写" in sys.argv: write()
    new = "--old" not in sys.argv; only = [a for a in sys.argv[1:] if not a.startswith("--")]
    G = Ground(new); bad, deep, off, n = [], [], [], 0
    for t in things(G):
        if only and t[1] not in only: continue
        r = look(G, t); n += 1
        if r is None or t[2] in REST: continue
        q = (max(r["l"], r["r"]), t, r)
        if r["far"] > FAR: off.append(q)
        elif q[0] >= MOST: bad.append(q)
        elif min(r["l"], r["r"]) < -6: deep.append(q)
        elif "--all" in sys.argv: print("   好", t[0], t[1], t[2], f"左 {r['l']:.0f} 右 {r['r']:.0f}")
    say = lambda q: f"  {q[1][0]} {q[1][1]}/{q[1][2]}  左头 {q[2]['l']:+.0f}  右头 {q[2]['r']:+.0f}  底宽 {q[2]['w']}  路在这段落差 {q[2]['slope']:+.0f}  {q[2]['line']}"
    if "--陷" not in sys.argv:
        print(f"悬空 {len(bad)} 件："); [print(say(q)) for q in sorted(bad, key=lambda q: -q[0])]
    print(f"埋进土里 6 像素以上 {len(deep)} 件："); [print(say(q)) for q in deep]
    print(f"不在路上（挂着、摆在屋顶架子上）{len(off)} 件：" + "、".join(f"{q[1][1][5:]}/{q[1][2]}" for q in off))
    if new and not only:
        q = front(G); print(f"最前面那层，上下左右都没连着东西的 {len(q)} 团：" + "、".join(f"{a}（{b} 像素，镜头在 {d}）" for a, b, c, d, e in q))
    print(f"一共看了 {n} 件，{'新' if new else '旧'}画面")
    sys.exit(bool(bad))


if __name__ == "__main__": main()
