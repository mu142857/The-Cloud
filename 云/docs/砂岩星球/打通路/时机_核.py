#!/usr/bin/env python3
"""核第二到第七段卡时机：python3 -B 打通路/时机_核.py（几秒，不开 Godot）。第一段在 第一段_核.py。
每段算：起步的空当最窄几秒、第一次来最多干等几秒、失败到回到出事的地方几秒；再让三种人走一遍：闷头跑的、一点一停的、站着不动的。最后查从暗渠哪个口进来躲不开哪几段。"""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
D = json.loads((H / "时机.json").read_text()); V, HIDE, BACK, DT, bad = 150., 1.1, 2.5, .02, []
B = D["breath"]; CALM = B["suck"] + B["stop"]; T = CALM + B["blow"]
blow = lambda t: t % T >= CALM
wet = lambda t: blow(t) or t % T < B["drain"]
lap = lambda d: 2 * ((d["to"] - d["from"]) / d["speed"] + d["hold"])
def need(ok, why):
    if not ok: bad.append(why)
def windows(ok, period):
    """（最窄的空当, 最宽的, 最多干等几秒）。半秒以下的零头不算空当"""
    g = [ok(k * DT) for k in range(int(round(period / DT)))]
    if all(g): return period, period, 0.
    if not any(g): return 0., 0., 99.
    i = g.index(False); g = g[i:] + g[:i] + [False]; r, gap, c, w = [], [], 0, 0
    for x in g:
        if x: c += 1
        else:
            if c * DT >= .5: r.append(c * DT); gap.append(w); w = 0
            else: w += c
            c = 0; w += 1
    if not r: return 0., 0., 99.
    return min(r), max(r), max(gap[1:] + [gap[0] + w]) * DT
rows = []
def say(n, w, dist, least=1., most=8.):
    rows.append((n, w, BACK + dist / V)); print(f"{n}：空当 {w[0]:.1f} 秒，最多干等 {w[2]:.1f} 秒，失败 {BACK + dist / V:.1f} 秒后回到出事的地方"); need(w[0] >= least, n + " 太窄"); need(w[2] <= most + .05, n + " 等太久")
def shuttle(d, t):
    leg = (d["to"] - d["from"]) / d["speed"]; h = d["hold"]; t %= 2 * (leg + h)
    if t < leg: return d["from"] + d["speed"] * t, 1
    if t < leg + h: return d["to"], 1
    return (d["to"] - d["speed"] * (t - leg - h), -1) if t < 2 * leg + h else (d["from"], -1)
def path(t, dist, f, v=V): return all(f(t + k * DT, k * DT * v) for k in range(int(dist / v / DT) + 1))
share = lambda f, P: 100 * sum(f(k * .1) for k in range(int(P * 10))) // int(P * 10)
print(f"一口气 {T} 秒：吸 {B['suck']}、停 {B['stop']}、吐 {B['blow']}；渠尾能走的只有 {CALM - B['drain']} 秒")
# 二 涨水
c = D["canal"]; stops = [[c["from"]] * 2, *c["stones"], [c["to"]] * 2]; dry = lambda t, q: not wet(t)
for a, b in zip(stops, stops[1:]): say(f"二 渠尾 {a[1]}→{b[0]}", windows(lambda t: path(t, b[0] - a[1], dry), T), b[0] - a[1])
full = c["to"] - c["from"]; r = [share(lambda t: path(t, full, dry, v), T) for v in (V, 225.)]; print(f"   一口气跑到底：跑 {r[0]}%、快跑 {r[1]}% 能过"); need(max(r) == 0, "二 一口气能跑完")
# 三 小耳朵
e = D["ears"]; W = e["wake"]; near = lambda x: any(abs(x - a) < e["hear"] for a in e["at"])
for a in e["at"]: say(f"三 小耳朵 {a}", windows(lambda t: path(t, 2 * e["hear"], lambda u, q: blow(u)), T), 2 * e["hear"])
def sneak(t0, on, off):
    """一点一停：动 on 秒、停 off 秒，不听吼声。返回几秒过去，醒了返回 None"""
    x, t, m = e["from"], t0, 0.
    while x < e["to"]:
        go = off == 0 or (t - t0) % (on + off) < on; x += V * DT * go
        m = 0. if blow(t) else m + DT * (go and near(x)); t += DT
        if m >= W: return None
    return t - t0
ph = [k * .25 for k in range(int(T * 4))]; print(f"   闷头跑：{100 * sum(sneak(p, 1, 0) is not None for p in ph) // len(ph)}% 能过")
for off in (.2, .8, 1.6, 3.):
    r = [sneak(p, .2, off) for p in ph]; ok = [x for x in r if x]; print(f"   动 0.2 停 {off}：{100 * len(ok) // len(ph)}% 能过" + (f"，要 {sum(ok) / len(ok):.0f} 秒" if ok else "")); need(len(ok) < len(ph) * .35 or min(ok) > 2 * T, "三 一点一停就能过")
# 四 抢滤网
s = D["strainer"]; far = abs(s["mouth"] - s["behind"]); cost = 2 * far / V + s["twist"]; say("四 抢滤网", (B["stop"] - cost,) * 2 + (T - B["stop"] + cost,), s["mouth"] - s["retry"], most=9)
print(f"   一点一停（动 0.2 停 0.2）来回要 {4 * far / V + s['twist']:.1f} 秒，停只有 {B['stop']} 秒；乱点着去，{100 * (B['stop'] - cost) / T:.0f}% 碰巧能成")
# 大耳朵的缸
g = D["big_ear"]; d = g["vat"] - g["drip"]; n = -(-d // (g["push_empty"] * (g["listen_up"] - .5))); print(f"大耳朵：满缸不响，一直推 {d / g['push_full']:.1f} 秒；空缸响，只能趁它听上头的 {g['listen_up']} 秒推，要 {n:.0f} 回、{n * (g['listen_up'] + g['listen_down']):.0f} 秒"); need(n >= 2, "大耳朵 空缸一把就推到")
# 五 滑子
v = D["vine"]; P = lap(v)
def seen(t, x): a, k = shuttle(v, t); return 0 <= (x - a) * k < v["ahead"]
spots = [v["from"] - 12, *v["leaves"], v["to"] + 12]
for a, b in zip(spots, spots[1:]): say(f"五 葡萄桥 {a}→{b}", windows(lambda t: path(t, b - a, lambda u, q: not seen(u, a + q)), P), b - a)
r = share(lambda t: path(t, v["to"] - v["from"], lambda u, q: not seen(u, v["from"] + q)), P); print(f"   闷头跑 {r}% 能过；站在它前头，它有 {v['ahead'] / v['speed']:.1f} 秒认人（要 {v['seen']}）"); need(r < 15, "五 闷头能过"); need(v["ahead"] / v["speed"] > v["seen"], "五 站着能过")
def tap5(t0, off):
    x, t, m = v["from"], t0, 0.
    if off == 0: go = lambda t: True
    else: go = lambda t: (t - t0) % (.2 + off) < .2
    while x < v["to"]:
        g_ = go(t); x += V * DT * g_; t += DT; m = m + DT / v["seen_move" if g_ else "seen"] if seen(t, x) else 0.
        if m >= 1: return False
    return True
r = [share(lambda t: tap5(t, off), P) for off in (0, .1, .2, .5, 1.)]; print(f"   迎着它一直跑、一点一停（停 0.1、0.2、0.5、1）：{r} % 能过"); need(max(r) < 15, "五 迎头能混过去")
# 六 大缸
j = D["jar"]; o = j["drone"]; go = j["go"] + j["stop"]; L = o["light_w"] / 2
for a, b in j["parts"]:
    cart = lambda t: min(b, a + j["speed"] * (t // go * j["go"] + min(t % go, j["go"]))); x, t, lost, tap = a, 0., 0., 0.
    while cart(t) < b:
        if tap <= 0 and cart(t) - x > 10: tap = .2
        if tap > 0: x += V * DT; tap -= DT
        lost = max(lost, abs(x - cart(t))); t += DT
    print(f"六 大缸 {a}→{b}：{t:.0f} 秒，点一下走 30，最多偏 {lost:.0f}（棚子一边 {j['shade'] // 2}）；失败最多重来 {BACK + t:.0f} 秒"); need(lost < j["shade"] / 2, "六 跟不住"); need(BACK + t <= 16, "六 重来太久")
fly = [lambda t, i=i: shuttle(o, t + i * lap(o) / o["count"])[0] for i in range(o["count"])]
out = 2 * j["reach"] / V + j["shoo"]; say("六 出棚子赶鹅", windows(lambda t: all(abs(f(t + k * .05) - j["goose"]) > L + j["reach"] / 2 for f in fly for k in range(int(out / .05) + 1)), lap(o)), j["goose"] - j["parts"][1][0])
r = share(lambda t: path(t, j["parts"][0][1] - j["parts"][0][0], lambda u, q: all(abs(j["parts"][0][0] + q - f(u)) > L for f in fly)), lap(o)); print(f"   不要棚子、自己跑前一半：{r}% 能过"); need(r < 25, "六 不用大缸也能跑过去")
# 七 绳子
w = D["wire"]; (x0, y0), (x1, y1) = w["top"], w["bottom"]; LEN = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5; sl = dict(w["slider"], **{"from": 0, "to": LEN}); far = LEN * (w["off"][0] - x0) / (x1 - x0); fd = w["drone"]; fd["hold"] = lap(sl) / 2 - (fd["to"] - fd["from"]) / fd["speed"]; need(fd["hold"] >= .5, "七 飞碟跟不上滑子的拍子")
def ok(t, both=True):
    def f(u, q): a, k = shuttle(sl, u); return a - q > sl["gap"] and k > 0 or a > q and k < 0 and a - q > v["ahead"]
    return path(t, far, f) and (not both or all(abs(shuttle(fd, t + fd["lead"] + far / V + k * .05)[0] - w["off"][0]) > fd["light_w"] / 2 for k in range(int(HIDE / .05) + 1)))
say("七 绳子", windows(ok, lap(sl)), far, 1., 9.); a = windows(lambda t: ok(t, False), lap(sl)); print(f"   滑子和飞碟都是 {lap(sl):.1f} 秒一趟，每趟空当一样宽；只盯滑子的人以为有 {a[0]:.1f} 秒，多出来的那截一落地就被照"); need(a[0] > windows(ok, lap(sl))[0] + .3, "七 飞碟没用")
# 从暗渠哪个口进来，躲不开哪几段
from 路 import N, E, go as walk
LK = json.loads((H / "打通路.json").read_text())["locks"]; CUT = {tuple(c): l["id"] for l in LK for c in l["cut"]}
X = lambda n: n.split("/")[1]
SEG = {"二 渠尾": [("sand_qu_x1/渠尾", "sand_qu_x1/短井脚")], "三 小耳朵": [("sand_qu_x3/接缝2400_819", "sand_qu_x3/水坎西"), ("sand_qu_x3/接缝2400_634", "sand_qu_x3/旧渠东头")]}
GOAL = "sand_qu_s4/塌井西沿"
for name, a, have in (("河沟，什么都没打通", "sand_zhenxi/飞船", set()), ("河沟，放下了短井的梯子", "sand_zhenxi/飞船", {"short_well"}), ("水窖后门", "sand_ji_x2/井底", {"ji_scale_gone", "ji_cellar_open"})):
    must = []
    for s, es in SEG.items():
        assert all(p in N and q in N for p, q in es), s
        cut = dict(CUT); cut.update({p: "没有这一条" for p in es})
        if GOAL not in walk(a, have, cut): must.append(s)
    print(f"从{name}进来去塌井：{'走得到' if GOAL in walk(a, have, CUT) else '走不到'}，躲不开 {'、'.join(must) or '没有'}")
    if not have: need(len(must) == 2, "第一次来躲得开")
print("全部通过" if not bad else "没过：" + "、".join(bad)); sys.exit(bool(bad))
