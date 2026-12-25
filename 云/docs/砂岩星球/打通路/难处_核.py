#!/usr/bin/env python3
"""把每条路排成一条线：第几分钟、手快还是动脑还是跑腿、是哪种手法。给 ../难处排一排.md 用。
走法和秒数用 前十五分钟、十五到四十、四十到九十 三份的，都是估的，没人试过。类别是我标的（KIND）。
  python3 -B 难处_核.py [--全]      --全 = 整条线都打出来"""
import sys, io, contextlib
FULLOUT = "--全" in sys.argv; sys.argv = ["x", "--收", "--挪"]
with contextlib.redirect_stdout(io.StringIO()): import 四十到九十_核 as m
B, mm, go, SHUT = m.B, m.mm, m.go, m.SHUT
# 名字里有这几个字 → (手 / 脑 / 两样 / 腿, 哪种手法)。没列的都算跑腿
KIND = [("拉一只坯", "手", "扶泥"), ("再拉一只坯", "手", "扶泥"), ("拉坯", "手", "扶泥"), ("弯腰拿干粮", "手", "等他看别处"), ("大个的干粮", "手", "等他看别处"), ("拉绳子，坯滑", "脑", "从那头推开"), ("把绳梯推下去", "腿", "从那头推开"),
 ("断木头", "脑", "挑对那根"), ("灯钩牛", "手", "躲灯"), ("钻桥底过去", "手", "躲灯"), ("拽布包", "两样", "布包"), ("差一个把手", "脑", "找东西"), ("找阿瓢", "两样", "等他看别处"), ("大秤摔下来", "脑", "找东西"), ("解闸绳", "手", "等盘子空"),
 ("掀活板", "腿", "从那头推开"), ("偷糖", "两样", "等他看别处"), ("看两个摊子", "手", "等他看别处"), ("偷卖", "手", "等他看别处"), ("爬鼓楼", "手", "躲灯"), ("粮包落下来", "腿", "从那头推开"), ("骑粮袋", "两样", "躲灯"), ("拔门闩", "腿", "从那头推开"),
 ("赶回去", "手", "听吼声"), ("碰上涨水", "手", "听吼声"), ("小耳朵", "手", "听吼声"), ("喷一回", "手", "听吼声"), ("过第二只", "手", "听吼声"), ("推开桌子", "腿", "从那头推开"), ("等吼声放梯子", "腿", "从那头推开"), ("喂牛", "脑", "从那头推开"),
 ("稀泥", "手", "拽泥袋"), ("推泥袋", "两样", "听吼声"), ("大耳朵", "脑", "引大耳朵"), ("沟底的梯子", "腿", "从那头推开"), ("过葡萄桥", "两样", "躲灯"), ("湿墙后头", "腿", "从那头推开"), ("鸽子窝", "脑", "换东西"), ("水闸", "腿", "从那头推开"),
 ("松老瘪的铃", "手", "踩鼓点"), ("说书的", "手", "赶他停嘴"), ("斜绳", "手", "躲灯"), ("端着面", "手", "端面"), ("坡顶", "脑", "堵烟囱"), ("大缸走", "两样", "跟着棚子"), ("快手", "手", "看胸口"), ("领鹅", "手", "带着走"), ("捡：鱼干", "手", "等它转来")]
kind = lambda w: next(((k, h) for s, k, h in KIND if s in w and "看见" not in w[:2] and "铃给缸婆" not in w), ("腿", ""))
LAMP = [("镇西", "走过陶瓦镇的灯")]
def line(who, plan):
    s = m.S(); m.first40(s, plan)
    with contextlib.redirect_stdout(io.StringIO()): m.live(s, who)
    return s
def check(name, rows, end):
    act = []; print(f"\n== {name}")
    for t, sec, k, w, lamp, times in rows:
        if t > end * 60: break
        if k == "走":
            if lamp > 3: act.append((t, sec, "手", "躲灯", "路上过灯", times))
            continue
        a, h = kind(w); act.append((t, sec, a, h, w, times))
        if FULLOUT: print(f"  {mm(t)} {sec:>4.0f} 秒 {a:<3}{h or '—':<8} {w}{f'（第 {times} 回）' if times > 1 else ''}")
    hot = [x for x in act if x[2] != "腿"]
    print("  连着三处以上同一种手法（中间隔着跑腿的也算连着）：")
    i = 0
    while i < len(hot):
        j = i
        while j + 1 < len(hot) and hot[j + 1][3] == hot[i][3]: j += 1
        if j - i >= 2: print(f"    {mm(hot[i][0])}～{mm(hot[j][0])} {hot[i][3]}：" + " → ".join(x[4].split('，')[0] for x in hot[i:j + 1]))
        i = j + 1
    op = [x for x in act if x[3] or x[2] != "腿"]; i = 0
    while i < len(op):
        j = i
        while j + 1 < len(op) and op[j + 1][3] == op[i][3]: j += 1
        if j - i >= 2 and op[i][3] == "从那头推开": print(f"    {mm(op[i][0])}～{mm(op[j][0])} 从那头推开：" + " → ".join(x[4].split('，')[0] for x in op[i:j + 1]))
        i = j + 1
    print("  没有手快也没有动脑，超过三分钟的：")
    last = 0.
    for x in hot:
        if x[0] - last > 180: print(f"    {mm(last)}～{mm(x[0])}，{(x[0] - last) / 60:.1f} 分，到「{x[4].split('，')[0]}」；中间：" + "、".join(y[4].split('，')[0] for y in act if last <= y[0] < x[0] and y[2] == "腿"))
        last = max(last, x[0] + x[1])
    n = {k: sum(x[1] for x in act if x[2] == k and x[0] < 2400) / 60 for k in ("手", "脑", "两样", "腿")}; print("  头 40 分钟各几分：" + "，".join(f"{k} {v:.1f}" for k, v in n.items()))
if __name__ == "__main__":
    for nm, plan in (("甲 往东，什么都看看", B.FINDER), ("乙 往东，偷", B.THIEF), ("丙 钻黑门洞", B.HOLE)): check(nm, line(nm[0], plan).rows, 80)
