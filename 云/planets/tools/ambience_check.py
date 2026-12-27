#!/usr/bin/env python3
"""底声全图走一遍：python3 -B tools/ambience_check.py [出图的路径]。照 scripts/ambience.gd 的 heard() 算，沿每条路每 8 像素站一下，四个时段都算，按没风的时候算（最静）。
报：死静的（最响一条都不到 -58）、走一步变太多的、每块地方听得见什么。响度 = 照人耳听的分贝，文件都做成 -30。"""
import json, sys, math, collections
from pathlib import Path
import fresh
R = Path(__file__).resolve().parents[1]; B = json.loads((R / "data/ambience.json").read_text()); PART = ("早上", "晌午", "下午", "傍晚"); 文件 = -30.
lin = lambda d: 10 ** (d / 20)
def ss(a, b, x): u = min(max((x - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)
def near(p, b, s): return 1 - ss(0, 1, math.hypot(max(b[0] - p[0], p[0] - b[2], 0) / s[0], max(b[1] - p[1], p[1] - b[3], 0) / s[1]))
风_ = json.loads((R / "data/wind.json").read_text())
def 阵(t, x, part):
    """和 wind.gd 的 gust() 一样：第 t 秒 x 那儿的风多大，0～1"""
    u = t - x / 风_["快"] + 50; k = math.floor(u / 风_["隔"]); h = abs(math.sin(k * 78.233 + 1.3)) * 43758.5; h -= math.floor(h); a = (u - k * 风_["隔"] - h * 风_["晚"]) / 风_["长"]
    return math.sin(a * math.pi) ** 2 * (.55 + .45 * h) * (1 if k % 2 == 0 else 风_["小阵"]) * (风_["早上"] if part == 0 else 1) if 0 < a < 1 else 0.
def 涨(n, g): s = B["声"][n]; return lin(s["平"]) + (1 - lin(s["平"])) * g if "平" in s else 1.      # ambience.gd 的 swell()
def heard(p, part, 屋=False, 风=0.):
    deep = max(near(p, *q) for q in B["地下"]); leak = B["漏"][2]; o = {}
    for x, a, b in B["井"]:
        if a < p[1] < b: leak = max(leak, B["漏"][0] * (1 - ss(30, B["漏"][1], abs(p[0] - x))))
    for n, _, box, side, db in B["处"]:
        k = near(p, box, side)
        if k > 0: o[n] = max(o.get(n, 0), k * lin(db))
    for n in o:
        s = B["声"][n]; t = s["时"][part]; o[n] *= (lin(t) if t > -59 else 0) * lin(s["db"]) * (1 if s.get("里") else 1 + (leak - 1) * deep) * (lin(B["屋里"]) if 屋 and not s.get("里") else 1)
    return {n: k * 涨(n, 风) for n, k in o.items()}, deep * (1 - .4 * leak)
def dB(k): return 文件 + B["大小"] + 20 * math.log10(max(k, 1e-5))
def 总(o): return dB(math.sqrt(sum(v * v for v in o.values())))
def 路():
    for b in fresh.blocks(True):
        ax, ay = b["at"]; w = fresh.walk(b["id"], True)
        for i, p in enumerate(w["paths"]):
            if p["kind"] == "lift": continue
            pts = [(x + ax, y + ay) for x, y in p["points"]]; out = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]): n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 8)); out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
            yield b["id"], p, out + [pts[-1]]
名 = {"wind": "风", "high": "高处的风", "crowd": "人声", "leaf": "树叶", "cricket": "夜虫", "cicada": "凉沟的虫", "fall": "远瀑", "kiln": "火", "water": "渠水", "spring": "滴水", "cave": "地道"}
色 = {"wind": (214, 178, 120), "high": (240, 226, 190), "crowd": (226, 98, 66), "leaf": (118, 168, 84), "cricket": (196, 210, 84), "cicada": (70, 130, 78), "fall": (150, 205, 200), "kiln": (255, 150, 40), "water": (60, 160, 160), "spring": (130, 222, 210), "cave": (150, 120, 170)}
def 图(out, t):
    """每条路照听得见的底声叠几道色带，越响越粗"""
    from PIL import Image, ImageDraw, ImageFont
    字 = lambda n: ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", n); 栏 = [("陶瓦镇、赶集路", -2100, 4500, -420, 800), ("集市", 4400, 11000, -420, 1260), ("暗渠、凉沟", 500, 8300, -3150, -560)]; 倍 = [2300 / (b - a) for _, a, b, _, _ in 栏]
    高 = [round((d - c) * k) for (_, _, _, c, d), k in zip(栏, 倍)]; im = Image.new("RGB", (2360, sum(高) + 60 * 3 + 110), (40, 33, 34)); D = ImageDraw.Draw(im); 全 = [q for q in 路() if not q[1].get("house")]; y0 = 100
    D.text((30, 18), f"砂岩星球的声音地图 · {PART[t]}", font=字(34), fill=(245, 230, 205)); x = 640
    for n in 名:
        D.rectangle((x, 30, x + 26, 50), fill=色[n]); D.text((x + 32, 28), 名[n], font=字(20), fill=(230, 215, 195)); x += 58 + 21 * len(名[n])
    for (题, a, b, c, d), k, h in zip(栏, 倍, 高):
        D.text((30, y0 + 4), 题, font=字(26), fill=(230, 200, 160)); y0 += 44; D.rectangle((30, y0, 2330, y0 + h), fill=(54, 45, 45))
        for _, p, pts in 全:
            for (px, py), (qx, qy) in zip(pts, pts[1:]):
                if not (a <= px <= b and c <= py <= d and a <= qx <= b and c <= qy <= d): continue
                o, m = heard((px, py), t); 听 = sorted(((dB(v), n) for n, v in o.items() if dB(v) > -60), reverse=True)[:4]; 竖 = abs(qx - px) < abs(qy - py); s = 0
                for v, n in 听:
                    w = max(2, round((v + 62) / 2.2)); X, Y, U, V = 30 + (px - a) * k, y0 + (py - c) * k, 30 + (qx - a) * k, y0 + (qy - c) * k; D.rectangle((X + s, min(Y, V), X + s + w, max(Y, V) + 1) if 竖 else (min(X, U), Y + s, max(X, U) + 1, Y + s + w), fill=色[n]); s += w
        for 地, at in (("飞船", (-1500, 330)), ("车马店", (-860, 210)), ("槐树下", (420, 215)), ("晒场", (1100, -50)), ("大烟囱", (2400, 40)), ("旧土洞", (1700, 520)), ("坑", (3420, 520)), ("赶集路", (4500, 270)), ("西口", (5350, 330)), ("鼓楼", (8000, -160)), ("桥上的街", (7000, 150)), ("牲口市", (7150, 840)), ("水窖", (7800, 1090)), ("菜窖", (10480, 480)), ("井边的地面", (1500, -1650)), ("大缸茶铺", (2060, -1900)), ("暗渠", (2100, -1040)), ("黑道", (5800, -1640)), ("水道", (5800, -1130)), ("沟口", (7000, -3090)), ("茶棚", (7280, -2290)), ("泉眼", (6500, -1330)), ("干瀑布", (7560, -900))):
            if a <= at[0] <= b and c <= at[1] <= d: D.text((30 + (at[0] - a) * k, y0 + (at[1] - c) * k), 地, font=字(20), fill=(250, 240, 225))
        y0 += h + 16
    im.save(out)
def 试听(out):
    """照游戏里的起落走一趟：[x, y, 几秒, 屋里, 时段]，隔得远的当成过场跳过去。比游戏里响 14 分贝"""
    import wave, numpy as np
    程 = [(-1570, 405, 3, 0, 1), (-1100, 405, 4, 0, 1), (330, 400, 3, 0, 1), (330, 400, 4, 1, 1), (330, 400, 3, 0, 1), (2500, 140, 5, 0, 1), (4500, 412, 4, 0, 1), (5600, 405, 3, 0, 1), (7000, 304, 6, 0, 1), (7100, 958, 4, 0, 1), (7700, 1187, 5, 0, 1), (1700, -975, 4, 0, 1), (2940, -1140, 6, 0, 1), (2940, -1540, 4, 0, 1), (6000, -1510, 4, 0, 1), (6620, -1480, 5, 0, 1), (7300, -2190, 5, 0, 1), (7300, -2190, 9, 0, 3), (700, 402, 5, 0, 3)]
    S = 22050; W = {}; 步 = S // 50
    for n in B["声"]: f = wave.open(str(R / f"audio/sfx/amb_{n}.wav")); W[n] = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768
    now = {n: 0. for n in W}; 闷 = 屋 = 0.; Y = []; z = [[0., 0.], [0., 0.]]; 起, t = [], 0.; 位 = 程[0][:2]; k = 0; 轻 = []; 段 = [0., 1., 0., 0.]
    for x, y, 秒, 里, 时 in 程:
        起.append(round(t)); 远 = math.hypot(x - 位[0], y - 位[1]) > 秒 * 225; 从 = (x, y) if 远 else 位
        for j in range(秒 * 50):
            p = (从[0] + (x - 从[0]) * j / 秒 / 50, 从[1] + (y - 从[1]) * j / 秒 / 50); 段 = [v + max(-.02 / B["换时"], min(.02 / B["换时"], (i == 时) - v)) for i, v in enumerate(段)]; want = collections.defaultdict(float); m = 0
            for i in range(4):
                if 段[i] > 0:
                    o, m = heard(p, i, bool(里))
                    for n, v in o.items(): want[n] += v * 段[i]
            走 = lambda a, b, d: a + max(-d, min(d, b - a)); 闷 = 走(闷, m, .02 / B["闷"]); 屋 = 走(屋, 里, .02 / B["闷"]); a, b = np.zeros(步), np.zeros(步)
            for n in W:
                was = now[n]; now[n] = 走(was, want[n], max(abs(want[n] - was), .25) * .02 * 2 / B["淡"])
                if was or now[n]: q = np.take(W[n], np.arange(k, k + 步) % len(W[n])) * np.linspace(was, now[n], 步); (b if B["声"][n].get("里") else a).__iadd__(q)
            轻.append(总(now)); 出 = np.zeros(步)
            for c, (q, 关) in enumerate(((a, max(闷, 屋 * .85)), (b, 屋 * .6))):
                hz = B["收高音"][0] * (B["收高音"][1] / B["收高音"][0]) ** min(关, 1); w = math.tan(math.pi * min(hz, 9500) / S); g = 1 / (1 + 1.414 * w + w * w); b0 = w * w * g; a1 = 2 * (w * w - 1) * g; a2 = (1 - 1.414 * w + w * w) * g; s1, s2 = z[c]
                for i, v in enumerate(q): r = b0 * v + s1; s1 = 2 * b0 * v - a1 * r + s2; s2 = b0 * v - a2 * r; 出[i] += r
                z[c] = [s1, s2]
            Y.append(出); k += 步
        t += 秒; 位 = (x, y)
    y = np.concatenate(Y) * lin(B["大小"] + 14); y[:S // 4] *= np.linspace(0, 1, S // 4); print("试听：峰", round(np.abs(y).max(), 2), "头两秒以后最轻", round(min(轻[100:])), "最响", round(max(轻)), "每站从第几秒起", 起)
    w = wave.open(str(out), "wb"); w.setparams((1, 2, S, 0, "NONE", "")); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
if __name__ == "__main__":
    if len(sys.argv) > 1: 试听(Path(sys.argv[1]) / "试听_从镇西走到凉沟.wav")
    if len(sys.argv) > 1: [图(Path(sys.argv[1]) / f"声音地图_{PART[t]}.png", t) for t in (1, 3)]
    静, 跳, 表, 全 = [], [], collections.defaultdict(lambda: [[] for _ in range(4)]), []
    for b, p, pts in 路():
        for t in range(4):
            was = None
            for q in pts:
                o, m = heard(q, t, bool(p.get("house"))); d = 总(o); 表[b][t].append((d, o)); 全.append((d, b, PART[t], q))
                if d < -58: 静.append((b, p.get("a"), PART[t], tuple(map(round, q)), round(d)))
                if was is not None and abs(d - was) > 1.5: 跳.append((round(abs(d - was), 1), b, p.get("a"), PART[t], tuple(map(round, q))))
                was = d
    print("最响", max(全)[:3], "最轻", min(全)[:4]); print("死静", len(静), 静[:12]); print("走 8 像素变过 1.5 分贝", len(跳), sorted(跳, reverse=True)[:8])
    for b, v in 表.items():
        for t in (1, 3):
            m = collections.defaultdict(float)
            for d, o in v[t]:
                for n, k in o.items(): m[n] = max(m[n], k)
            print(f"{b:13}{PART[t]} {min(d for d, _ in v[t]):.0f}～{max(d for d, _ in v[t]):.0f}  " + "  ".join(f"{名[n]}{dB(k):.0f}" for n, k in sorted(m.items(), key=lambda q: -q[1]) if dB(k) > -62))
