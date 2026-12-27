#!/usr/bin/env python3
"""把吊粮袋切成零件给游戏用，不开 Godot。
  python3 -B 装.py            出 云/planets/art/newlook/sack/图.png 和 云/planets/data/sack.json（scripts/sack.gd 读）
  python3 -B 装.py 看 秒…     照 sack.gd 的画法摆这几刻，左边它、右边动.py，存 $SACK_WORK/对.png
手感的数在 手感.json，改完再跑一遍这个，它抄进 data/sack.json。"""
import json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); GO = sys.argv[1:]
import importlib.util as U
q = U.spec_from_file_location("sack_move", HERE / "动.py"); D = U.module_from_spec(q); q.loader.exec_module(D); D.load_art(); P_ = D.P_; Pad = P_.Pad; R = D.R; STEAM = P_.STEAM; X = 9200
DIPS, SLACKS, TURNS, WRAPS, FULLS, GRIPS, REACH, LEANS, WAY, PILES = range(-1, 4), (0, 1, 2, 3.5), 8, 4, 25, 13, 4, range(-5, 6), 9, 10
rgb = lambda c: [int(v) for v in c]


class K:                                                                       # 骗过 her_on 的一只袋子：停在 0、一动不动
    def __init__(s, full=1., lean=0, t=0.): s.full, s.lean, s.t, s.dip, s.xv = full, lean, t, 0., 0.
    def sx(s): return X
    def y(s): return 0


def bake():
    cells, order = {}, []
    def add(name, P, ax=0, ay=0, **more):
        """P 里画了什么就裁多大。ax、ay = 摆的时候拿哪一点对"""
        a = P.a; ys, xs = np.nonzero(a[..., 3])
        if not len(ys): cells.setdefault(name, []).append(dict(r=[0, 0, 0, 0], o=[0, 0], **more)); return
        t, l = ys.min(), xs.min(); g = a[t:ys.max() + 1, l:xs.max() + 1]; c = dict(r=[0, 0, g.shape[1], g.shape[0]], o=[int(P.x0 + l - ax), int(P.y0 + t - ay)], **more); cells.setdefault(name, []).append(c); order.append((g, c))
    M = lambda only, **k: P_.machine(k.pop("y", P_.LOW), rise=k.pop("rise", 0.), only=(only,), **k)
    for d in DIPS: [add("后绳", M("后绳", dip=d, slack=s)) for s in SLACKS]
    for d in DIPS: add("架", M("架", dip=d))
    for w in range(WRAPS):
        for i in range(TURNS): P = Pad(9080, 60, 160, 260); P_.wheel(P, P_.LOW - (P_.LOW - P_.TOP) * w / (WRAPS - 1), P_.WHEEL[2] * math.pi / 3 * i / TURNS); add("轮", P)
    add("腿", M("腿")); add("兜", M("兜", net_y=200), P_.WHEEL[0] + P_.NET, 200); [add("坯", M(f"坯{i}", hop=(0, 0, 0))) for i in range(3)]
    rest, neck, room = (9187, 203), (9200, R["top"] - 4), (9139, 199); way = lambda p, r, u: (D.lerp(p[0], r[0], u), D.lerp(p[1], r[1], u) + 7 * math.sin(u * math.pi))
    add("竿", P_.pole(), tip=list(rest))
    for a, b in ((rest, neck), (neck, room)):
        for i in range(WAY): p = way(a, b, i / (WAY - 1)); add("竿", P_.pole(p), tip=[round(p[0], 2), round(p[1], 2)])
    wide = {}
    for i in range(FULLS):
        P, h, _ = P_.bag(0, max(i / (FULLS - 1), .001)); wide[i] = (float(np.abs(np.nonzero(P.a[26, :, 3])[0] - 36).max()), (h[0], h[1])); add("袋", P, X, 0, hole=[int(h[0] - X), int(h[1])])
    P, h, _ = P_.bag(0, 1., plug=True); add("袋", P, X, 0, hole=[int(h[0] - X), int(h[1])])
    for i in range(GRIPS):
        f = i / (GRIPS - 1); w, h = wide[i * 2]; k = K(max(f, .001)); add("腿后", D.her_on(k, 0, w, h, ("后",))[0], X, 0); [add("腿前", D.her_on(k, u / (REACH - 1), w, h, ("前",))[1], X, 0) for u in range(REACH)]
    for l in LEANS: [add("身", D.her_on(K(1., l, n * .2 + .01), 0, 20, (0, 0), ("身",))[1], X, 0) for n in range(6)]
    P = Pad(X - 30, -40, 60, 40); D.hug(P, X, 0); add("抱", P, X, 0)
    P = Pad(0, 0, 3, 312); [P.tone((P.X == c) & True, np.clip(v - .16 * (((P.Y + c * 1.4) % 6) / 6 < .34), 0, .95), P_.ROPE) for c, v in enumerate((.30, .56, .80))]; add("绳", P)
    P = Pad(-6, -3, 13, 7); P.tone((np.abs(P.X) <= 4.5) & (np.abs(P.Y) <= 1.6), np.clip(.44 + .05 * P.X - .12 * P.Y, .15, .9), P_.WOOD); add("短木", P)
    P = Pad(-6, -3, 13, 12); P.line([(0, 0), (2, 3), (0, 5), (-2, 3)], tuple(rgb(P_.WOOD[2])), 2); add("绳钩", P)
    P = Pad(-3, -3, 7, 7); P.tone(np.hypot(P.X, P.Y * 1.3) < 2.8, np.clip(.60 - .09 * P.Y, .2, .9), P_.A.CLOTH); add("布塞", P)
    road = D.Play.road
    for i in range(PILES):
        pile = .04 + .96 * i / (PILES - 1); G = Pad(9140, 930, 130, 40); hw, hh = 8 + 11 * pile**.5, 1.5 + 7.5 * pile**.6; d = (G.X - 9187) / hw; base = road(G.X) + 3; m = (np.abs(d) < 1) & (G.Y >= base - hh * np.clip(1 - np.abs(d), 0, 1)**.8) & (G.Y <= base); v = .50 + .20 * (P_.N(G.X, G.Y, 3, 2, 61) - .5) - .18 * d; G.tone(m, np.clip(v + .3 * (m & ~np.roll(m, 1, 0)), .05, .95), P_.RICE)
        [G.put((G.X == 9187 + a) & (G.Y == 955 + b), P_.RICE[c]) for a, b, c in ((-20, 3, 3), (-24, 2, 5), (17, 2, 4), (22, 1, 5), (13, 3, 3))]; add("粮堆", G)
    P = Pad(-22, 954, 60, 14); e = ((P.X - 5 - (P.Y - 960) * .8) / 19)**2 + ((P.Y - 960) / 4.2)**2; P.a[e < 1] = (74, 26, 30, 70); P.a[e < .45] = (74, 26, 30, 96); add("影", P)
    T = json.loads((STEAM / "data/maps/touch_lianggou.json").read_text()); S = np.array(Image.open(STEAM / T["pic"].removeprefix('res://planets/')).convert("RGBA"))
    for i in range(3):
        for x, y, w, h, ax, ay in T["pics"][f"鸽_醒{i}"]["cells"]: P = Pad(-ax, -ay, w, h); P.a[:] = S[y:y + h, x:x + w]; add("鸽", P)
    W, x, y, row = 2048, 0, 0, 0; put = []
    for g, c in sorted(order, key=lambda q: -q[0].shape[0]):
        h, w = g.shape[:2]
        if x + w > W: x, y, row = 0, y + row + 1, 0
        c["r"][:2] = [x, y]; put.append((g, x, y)); x += w + 1; row = max(row, h)
    im = Image.new("RGBA", (W, y + row)); [im.paste(Image.fromarray(g), (a, b)) for g, a, b in put]; (STEAM / "art/newlook/sack").mkdir(parents=True, exist_ok=True); im.save(STEAM / "art/newlook/sack/图.png")
    out = dict(_说明="云/tools/sand_town/集市/吊粮袋/装.py 出的，别手改。手感改那边的 手感.json。坐标都是镇坐标；cells：r 图里哪一块，o 左上角离对齐点多远", feel={k: v for k, v in R.items() if k[0] != "_"},
        look=dict(low=P_.LOW, top=P_.TOP, wheel=list(P_.WHEEL), net=P_.NET, window=list(P_.WINDOW), slacks=list(SLACKS), way=WAY, rope_lit=rgb(P_.ROPE[7]), rope_dark=rgb(P_.ROPE[2]), rice=[rgb(c) for c in P_.RICE], road=[9090, 958, -10 / 210], heap=9187, roof=[9142, 170]), cells=cells)
    s = json.dumps(out, ensure_ascii=False); (STEAM / "data/sack.json").write_text(s.replace('"cells": {', '"cells": {\n').replace('], "', '],\n "') + "\n"); print("图", im.size, "格", len(order)); return im, out


class See:
    """照 sack.gd 摆一刻，一行对一行。改那边要改这边。"""
    def __init__(s, im, book): s.im = im; s.C = book["cells"]; s.L = book["look"]; s.R = book["feel"]
    def cell(s, name, i, x, y): c = s.C[name][i]; s.blit(c["r"], x + c["o"][0], y + c["o"][1], *c["r"][2:])
    def blit(s, r, x, y, w, h, flip=False, alpha=1.):
        if r[2] <= 0 or w <= 0: return
        g = s.im.crop((r[0], r[1], r[0] + r[2], r[1] + r[3])); g = g.transpose(0) if flip else g; g = g if (w, h) == (r[2], r[3]) else g.resize((int(w), int(h)), 0)
        if alpha < 1: a = np.array(g); a[..., 3] = a[..., 3] * alpha; g = Image.fromarray(a)
        t = Image.new("RGBA", s.out.size); t.paste(g, (round(x) - D.CX, round(y) - s.cy)); s.out.alpha_composite(t)
    def rect(s, x, y, w, h, c): t = Image.new("RGBA", s.out.size); t.paste((*c, 255), (int(x) - D.CX, int(y) - s.cy, int(x + w) - D.CX, int(y + h) - s.cy)); s.out.alpha_composite(t)
    def pole(s, k):
        """(第几格竿, 袋子挂在哪, 几成宽)"""
        r = s.R; n = s.L["way"]; t = k.at; near = lambda first, u: first + round(D.clamp(u, 0, 1) * (n - 1)); tip = lambda i: s.C["竿"][i]["tip"]; hang = lambda i, w: (i, (tip(i)[0], tip(i)[1] + 4), w); on = (9200, k.y())
        if k.state == "fall" and t < .28: return near(1, 1 - D.sm(0, .28, t)), on, 1.
        if k.state != "swap": return 0, on, 1.
        a, b, c, d = r["hook"], r["in"], r["turn"], r["out"]
        if t < a: return near(1, D.sm(0, a, t)), on, 1.
        if t < a + b: u = D.sm(0, b, t - a)**1.2; return hang(near(1 + n, u), 1 - .45 * D.sm(.55, .95, u))
        if t < a + b + c: return hang(2 * n, .4)
        if t < a + b + c + d: u = D.sm(0, d, t - a - b - c); return hang(near(1 + n, 1 - u), .5 + .5 * D.sm(.12, .5, u) + .08 * math.sin(D.sm(.4, 1, u) * math.pi))
        return n, on, 1.
    def draw(s, f, im, cy):
        """im = 底图"""
        s.out = im.copy(); s.cy = cy; p, k = f.p, f.p.k; L, r = s.L, s.R; dip = int(D.clamp(round(k.tip), -1, 3)); x, y = k.sx(), k.y(); X, Y = round(x), round(y); wx, wy, wr = L["wheel"]
        # 机器
        i, at, wide = s.pole(k); s.cell("竿", i, 0, 0); want = r["slack"] * (1 - k.tight()); si = min(range(4), key=lambda q: abs(L["slacks"][q] - want)); s.cell("后绳", (dip + 1) * 4 + si, 0, 0); s.cell("架", dip + 1, 0, 0); far = D.clamp((L["low"] - y) / (L["low"] - L["top"]), 0, 1); s.cell("轮", round(far * 3) * 8 + int(k.rise / wr % (math.pi / 3) / (math.pi / 3) * 8) % 8, 0, 0); s.cell("腿", 0, 0, 0)
        qx, qy, nx = wx + L["net"], round(181 + (L["low"] - r["low"] + k.rise) / r["ratio"] + k.net), round(k.nx)
        for c, col in ((0, L["rope_lit"]), (1, L["rope_dark"])):
            for j in range(abs(nx) + 1): a, b = wy + c + (qy - wy) * j // (abs(nx) + 1), wy + c + (qy - wy) * (j + 1) // (abs(nx) + 1); s.rect(qx + c + j * (1 if nx > 0 else -1), a, 1, b - a, col)
        s.cell("兜", 0, qx + nx, qy); [s.cell("坯", j, 0, -round(k.hop[j][0])) for j in range(3)]
        if cy < 330: dx, way = p.drone(); s.out = P_.drone(s.out, D.CX, cy, dx, way, p.t, 1. * way, 9200)
        # 地上
        fade = D.clamp(1 - k.rise / 160, 0, 1); c = s.C["影"][0]; s.blit(c["r"], X + c["o"][0], c["o"][1], c["r"][2], c["r"][3], alpha=fade); s.cell("粮堆", round((f.pile - .04) / .96 * 9), 0, 0)
        for b in f.birds:
            q = D.bird(b, p.t, f.ground)
            if q: P_.paste(s.out, q, D.CX, cy)
        # 袋子、绳、粮
        on = p.where == "on"; bi = 25 if k.plug or k.state == "swap" and k.at > r["hook"] + r["in"] + r["turn"] / 2 else round(k.full * 24); gi = min(round(k.full * 12), 12); down = round(k.dip * .6)
        if on: s.cell("腿后", gi, X, Y + down)
        c = s.C["袋"][bi]
        if wide < 1:
            w = max(round(72 * wide), 8) / 72; bx, by, bw, bh = at[0] + c["o"][0] * w, at[1] + c["o"][1], c["r"][2] * w, c["r"][3]; rr = list(c["r"])
            if wide < .62:
                a_, b_, c_, d_ = L["window"]; x0, x1, y0, y1 = max(bx, a_), min(bx + bw, b_ + 1), max(by, c_ - 2), min(by + bh, d_ + 1); rr = [rr[0] + round((x0 - bx) / w), rr[1] + round(y0 - by), round((x1 - x0) / w), round(y1 - y0)]; bx, by, bw, bh = x0, y0, x1 - x0, y1 - y0
            s.blit(rr, bx, by, round(bw), round(bh))
        else: s.cell("袋", bi, round(at[0]) if k.state == "swap" else X, round(at[1]) if k.state == "swap" else Y)
        S = Pad(D.CX, cy, 480, 270); D.grains(S, f.air, p.t); P_.paste(s.out, S, D.CX, cy)
        if on: u = D.sm(0, 1, f.reach); s.cell("身", (int(D.clamp(round(k.lean), -5, 5)) + 5) * 6 + int(p.t / .2) % 6, X, Y + round(r["slide"] * (1 - k.full)**2) + down); s.cell("腿前", gi * 4 + round(f.reach * 3), X, Y + down)
        # 绳
        sw = k.state == "swap"; y0, y1 = 104 + dip, (r["top"] - 6 if sw else y - 3); ex = 9200 if sw else x; hum = .9 * k.tight() * math.sin(p.t * 46) * D.clamp(abs(k.bv) / 30, 0, 1); c = s.C["绳"][0]["r"]; Y0 = max(y0, cy); run = None
        col = lambda v: round(D.lerp(9200, ex, (v - y0) / max(y1 - y0, 1)) + hum * math.sin((v - y0) / max(y1 - y0, 1) * math.pi)) - 1
        v = Y0
        while v <= min(y1, cy + 270): 
            e = v
            while e + 1 <= min(y1, cy + 270) and col(e + 1) == col(v) and e - v < 290: e += 1
            s.blit([c[0], c[1] + int(v + k.wheel) % 6, 3, e - v + 1], col(v), v, 3, e - v + 1); v = e + 1
        ky = max(y1 - 57, 104 + dip + 8); s.cell("短木", 0, round(D.lerp(9200, ex, (ky - y0) / max(y1 - y0, 1))), round(ky)); sw and s.cell("绳钩", 0, 9200, round(y1))
        if on: s.cell("抱", 0, X, Y + round(r["slide"] * (1 - k.full)**2) + down)
        else: Q = D.M.H.Paper(D.CX, cy); f.coat.paint(Q, p.x, p.y, p.vx, p.vy, p.where not in ("jump", "hop")); s.out.alpha_composite(Image.fromarray(np.dstack([Q.a, Q.ok.astype(np.uint8) * 255])))
        return s.out


if __name__ == "__main__":
    im, book = bake()
    if GO[:1] == ["看"]:
        want = [float(t) for t in GO[1:]]; f = D.Film(); s = See(im, book); rows = []
        while want:
            if f.p.t >= want[0]:
                want.pop(0); cy = round(f.cy); base, near = D.base(cy); a = s.draw(f, base, cy); a.alpha_composite(near); b = f.draw(); y = 0; w = Image.new("RGB", (404, 270)); w.paste(a.convert("RGB").crop((120, 0, 320, 270)), (0, 0)); w.paste(b.crop((120, 0, 320, 270)), (204, 0)); rows.append(w)
            f.step()
        n = 2 if len(rows) > 1 else 1; o = Image.new("RGB", (412 * n, 274 * -(-len(rows) // n))); [o.paste(w, (i % n * 412, i // n * 274)) for i, w in enumerate(rows)]; o.resize((o.width * 2, o.height * 2), 0).save(D.WORK / "对.png"); print(o.size)
