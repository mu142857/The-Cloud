#!/usr/bin/env python3
"""接着 头回玩_核.py（上来往东那张）走第 20 到 60 分钟，两种人：一直偷的、只管找路的。给 ../二十到六十分钟.md 用。
路照地图量，乘 1.6。走法是我排的，每件事几秒是估的，偷一回拿四件也是估的（最多摆六件）；摊子上有什么现读 economy.json，睡过才补。天照 day.json：头一天清几台走几段，睡过以后自己走。
  python3 -B 二十到六十_核.py [--陶片=1] [--改]      --改 = 货卖完就没有「偷」这一项，不会有第三圈"""
import json, sys
from pathlib import Path
from 路 import LATER, go, N, SHUT, M
LATER.clear()      # 这一稿比坡顶那只飞碟早，路上没算它；带它的走法看 从头再走_核.py
DAY = json.loads((Path(__file__).resolve().parents[4] / "cloud_steam/data/day.json").read_text())
SLOW, PART = 1.6, ["早上", "晌午", "下午", "傍晚"]
BIG = DAY["大机器"]; LEAST, EACH, TURN = DAY["最少几分钟"] * 60, DAY["几分钟一段"] * 60, DAY["变多久"]
Z, H, S1, S2, S3, S4 = "sand_zhenxi/", "sand_huaishu/", "sand_ji_s1/", "sand_ji_s2/", "sand_ji_s3/", "sand_ji_s4/"
X1, X2, X3, X4, Q1, Q2, Q4 = "sand_qu_x1/", "sand_qu_x2/", "sand_qu_x3/", "sand_ji_x4/", "sand_qu_s1/", "sand_qu_s2/", "sand_qu_s4/"
SHIP = Z + "飞船"
# (在哪, 干什么, 几秒, 哪一种 空=只看, 打通了什么, 进包几斤)；"烧" = 倒进火盆
JAR, CLOTH, GREEN = S2 + "糖铺梯脚", S2 + "活板二", S4 + "菜铺门口"
SHARD = next((int(a[5:]) for a in sys.argv if a.startswith("--陶片=")), 2)      # 试一串陶片算几斤，现在是 2
ECO = json.loads((Path(__file__).resolve().parents[4] / "cloud_steam/data/economy.json").read_text()); P = ECO["planets"]["canyon"]["people"]
WT = {k: v["weight"] for k, v in ECO["items"].items()} | {"shard": SHARD}
WHO = {"罐": "jar_seller", "布": "cloth_seller", "菜": "greens_seller", "粮": "dage"}
def fresh(): return {k: {**P[p].get("purse", {}), **P[p]["stock"]} if k != "粮" else dict(P[p]["stock"]) for k, p in WHO.items()}
def grab(box, most):
    """照 steal_game.gd 摆六件的次序拿 most 件"""
    out = []
    for r in range(6): out += [i for i, n in box.items() if n > r]
    out = out[:6][:most]
    for i in out: box[i] -= 1
    return out
def rob(k): return ({"罐": JAR, "布": CLOTH, "菜": GREEN}[k], f"偷卖{k}的", 50, "偷摊子", "", k)
HAND = ("sand_ji_x5/菜窖左", "手递一样东西", 15, "手", "", 1)
BACK = ("sand_ji_x2/窖水路口", "拔门闩，出来是镇底下", 15, "开路", "ji_cellar_open", 0)
RIDE = (S4 + "粮行门口", "骑粮袋，看粮行街的飞碟睁眼闭眼", 45, "骑粮袋", "", 0)
POT = (H + "拉坯铺门口", "再拉一只坯", 50, "拉坯", "", 3)
FIRE = (SHIP, "往火盆里倒", 25, "烧", "", 0)
CANAL = [(X1 + "下西口", "跟着音乐盒跑到渠尾，捞起来", 40, "音乐盒", "", 3), (X1 + "短井脚", "渠尾涨水，一块一块赶回去", 55, "涨水", "", 0), (X2 + "旧渠西头", "老鼠、头一只小耳朵", 45, "小耳朵", "", 0),
 (X3 + "旧渠东头", "拔底下的接头，吐出一颗铜珠子", 40, "小耳朵", "", 1), (Q2 + "深井口", "推开桌子", 25, "开路", "well_lid", 0), (X1 + "灯洞", "等吼声放梯子", 25, "开路", "short_well", 0)]
GATE = (Q1 + "上西口", "拔草喂牛，小门开了", 20, "开路", "stable_door", 0)
DEEP = [(Q4 + "塌井西沿", "拔上头的接头，看大喝水的", 60, "小耳朵", "", 1), (Q4 + "塌井西沿", "抢滤网，三回", 75, "大机器", "pump_gone", 0), ("sand_lg_yao/水帘台梯脚", "大耳朵，推缸扣住", 150, "大机器", "ear_gone", 0),
 ("sand_lg_yao/沟底梯口", "放沟底的梯子", 10, "开路", "gully_ladder", 0)]
BRIDGE = [("sand_lg_kou/葱家门口", "葱爷喊别放", 8, "", "", 0), ("sand_lg_kou/吊桥西头", "躲在滑子背后过葡萄桥，打结", 75, "滑子", "", 0), ("sand_lg_kou/葱家门口", "叫葱爷放绳，桥通了", 20, "开路", "top_bridge", 0)]
LIFT, BED = ("sand_lg_di/码头东头", "坐吊篮下集市", 25, "吊篮", "", 0), (S3 + "赶集客栈里", "睡一觉", 15, "睡", "", 0)
THIEF = [RIDE, rob("菜"), rob("罐"), rob("布"), FIRE, POT, (H + "粮水铺门口", "再偷一包干粮，大个回头看了", 35, "偷干粮", "", "粮"),
 rob("罐"), rob("布"), rob("菜")] + ([] if "--改" in sys.argv else [rob("罐"), rob("布"), rob("菜")]) + [(S3 + "鼓楼梯顶", "再上鼓楼，咚伯不在", 15, "", "", 0), (S3 + "赶集客栈里", "进客栈，铺盖卷着，睡不了", 10, "", "", 0),
 HAND, BACK] + CANAL + DEEP + [LIFT, BED, rob("菜"), rob("罐"), rob("布"), (H + "大台阶顶", "问小职员，他丢了章", 12, "章", "", 0), POT, (S1 + "活板一", "跟着大缸走，解章", 70, "章", "", 0), rob("罐"), rob("菜")]
FINDER = [RIDE, HAND, BACK] + CANAL + [GATE, FIRE, POT] + DEEP + BRIDGE + [LIFT, BED, (S3 + "鼓楼梯顶", "咚伯要一碗热面", 15, "热面", "", 0), (H + "大台阶顶", "问小职员，他丢了章", 12, "章", "", 0), FIRE, POT,
 (S1 + "活板一", "跟着大缸走，解章", 70, "章", "", 0), (H + "大台阶顶", "还章，他盖了一串", 12, "章", "", 0), (H + "面铺门口", "要面，没有两串陶片，买不起", 10, "", "", 0), FIRE, (H + "面铺门口", "看收摊", 10, "", "", 0), BED]
def run(name, plan, have, t=18 * 60 + 32., here="sand_ji_x3/下货台上", fire=0, bag=0):
    have = set(have); step, base, ok, big, slept = 0, 14 * 60 + 10., 14 * 60 + 25., 1, False; idle = t; gaps, many, shop = [], {}, fresh(); shop["布"]["shard"] -= 2; shop["布"]["cloth"] -= 2; shop["粮"]["ration"] -= 1
    def part(now):
        nonlocal step, base
        while step < (3 if slept else big):
            due = max(base + ((EACH if slept else LEAST) if step or slept else 0), ok) if not (step == 0 and not slept) else ok
            if now < due: break
            step += 1; base = due + TURN
        return PART[step]
    print("\n" + name)
    for at, what, sec, kind, flag, w in plan:
        d = go(here, have, SHUT).get(at)
        if d is None: sys.exit(f"{name}：{here} 走不到 {at}，有 {sorted(have)}")
        d *= SLOW; t += d; p = part(t)
        if kind:
            if t - idle > 45: gaps.append(f"{int(idle//60)}:{int(idle%60):02d} 起 {t-idle:.0f} 秒，到「{what}」为止")
            idle = t + sec; many.setdefault(kind, []).append(int(t // 60))
        if kind == "烧": put = min(bag, max(24 - fire, 0)); fire += put; bag = 0; what += f"（倒 {put}，火 {fire}）"
        if isinstance(w, str): got = grab(shop[w], 1 if w == "粮" else 4); what += "，拿到 " + (" ".join(ECO["items"][i]["name"]["zh"] for i in got) or "没有"); w = sum(WT[i] for i in got)
        bag += w
        print(f"  {int(t//60):>2}:{int(t%60):02d} {p} 路上{d:3.0f}  {at.split('/')[1]}  {what}，{sec} 秒  包里 {bag}")
        t += sec; here = at; have |= {flag} - {""}
        if flag in BIG and not slept: big += 1; ok = t + 10
        if kind == "睡":
            if p != "傍晚": print("     （还没到傍晚，要等）"); t = max(t, base + (3 - step) * (EACH if slept else 0) + TURN * (3 - step)); part(t)
            shop = fresh(); slept = True; step = 0; base = t; idle = t
    print(f"  到 {int(t//60)}:{int(t%60):02d}。手上没事超过 45 秒的："); [print("   ", g) for g in gaps] or print("    没有")
    print("  同一样做了几回：", {k: v for k, v in many.items() if len(v) > 2}); a = go(SHIP, have, SHUT); print(f"  走得到 {len(a)/len(N):.0%}，火 {fire}/24，摊子上还剩 " + "；".join(k + "：" + " ".join(f"{ECO['items'][i]['name']['zh']}×{n}" for i, n in v.items() if n) for k, v in shop.items()))
HAVE = {"goods_stairs", "rope_ladder", "old_tunnel", "gj_drone_down", "ji_scale_gone", "hatch", "goods_lift"}
def lamp():
    """闷头跑过去（150 不停），灯碰上 0.35 秒就算看见：从哪一刻起跑都试一遍，几成跑得过去。起停慢下来、斜坡、躲的地方都没算"""
    for q in json.loads((Path(__file__).resolve().parents[4] / "cloud_steam/data/drones.json").read_text())["list"]:
        a, b, v, h = q.get("from", 4440), q.get("to", 5420), q.get("speed", 75), q.get("hold", 1.0); go1 = (b - a) / v; full = 2 * (go1 + h)
        def at(t):
            t %= full
            if t < go1: return a + v * t, True
            if t < go1 + h: return b, True
            if t < 2 * go1 + h: return b - v * (t - go1 - h), True
            return a, True
        def on(t): return "shut" not in q or go1 <= t % full < go1 + h - .5 or t % full >= 2 * go1 + h + .5
        ok = 0
        for k in range(200):
            seen = worst = 0.; x = a - 90.; t = full * k / 200
            while x < b + 90:
                seen = seen + .02 if on(t) and abs(at(t)[0] - x) < 60 else 0.; worst = max(worst, seen); x += 3; t += .02
            ok += worst < .35
        print(f"  {q['id']}：灯来回 {full:.0f} 秒，一路 {b - a} 宽，闷头跑得过去 {ok / 200:.0%}")
if __name__ == "__main__":
    lamp()
    run("一直偷的", THIEF, HAVE, bag=8); run("只管找路的", FINDER, HAVE, bag=2)
