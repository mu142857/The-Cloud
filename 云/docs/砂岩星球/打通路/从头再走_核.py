#!/usr/bin/env python3
"""三种第一次来的人（买的、偷的、瞎逛的），从落地到火盆烧满，每一分钟手上有没有事、下一步看不看得见。给 ../从头再走一遍.md 用。
路照地图量（路.py，光跑 150 一秒），乘 1.6。走法、每件事几秒、「看不看得见」都是我排的，没人试过；偷一回拿四件也是估的。天照 day.json 走。
  python3 -B 从头再走_核.py [--盖子] [--一只]      --盖子 = 大秤倒了以后，坡顶大烟囱上坐着一只飞碟（cloud_steam/data/lid.json），烟把坡顶和老土洞堵住"""
import json, sys
from pathlib import Path
from 路 import go, N, SHUT, LATER
STEAM = Path(__file__).resolve().parents[4] / "cloud_steam/data"
DAY, ECO = (json.loads((STEAM / f).read_text()) for f in ("day.json", "economy.json"))
SLOW, PART, BIG = 1.6, ["早上", "晌午", "下午", "傍晚"], DAY["大机器"]
LEAST, EACH, TURN = DAY["最少几分钟"] * 60, DAY["几分钟一段"] * 60, DAY["变多久"]
FULL = ECO["planets"]["canyon"]["fuel_to_leave"]; W = {k: v["weight"] for k, v in ECO["items"].items()}
LID = bool(LATER)                         # 坡顶的烟堵哪几条路，路.py 从 lid.json 的墙算，go() 自己会看
F, H, Y, T, G = "sand_zhenxi/", "sand_huaishu/", "sand_yaopo/", "sand_tukeng/", "sand_ganji/"
J, K, S3, S4 = "sand_ji_s1/", "sand_ji_s2/", "sand_ji_s3/", "sand_ji_s4/"; X1, X2, X3, X4 = "sand_qu_x1/", "sand_qu_x2/", "sand_qu_x3/", "sand_ji_x4/"
Q1, Q2, Q4, LY, LK, LD = "sand_qu_s1/", "sand_qu_s2/", "sand_qu_s4/", "sand_lg_yao/", "sand_lg_kou/", "sand_lg_di/"
near = lambda x, y: min(N, key=lambda k: (N[k][0] - x) ** 2 + 3 * (N[k][1] - y) ** 2)
# 一步 = (在哪, 干什么, 几秒, 手上有没有事, 打通了什么, 进包的东西, 做完看不看得见下一步：1 看得见 .5 半懂 0 看不见)
def s(at, what, sec, busy=1, flag="", got="", see=1): return (at, what, sec, busy, flag, got.split(), see)
LAND = [s(F + "飞船", "落地，火盆蹦一颗火星，伸手烤一下", 14, 1, see=.5), s(F + "西边", "往左走到头，推塌石，掉一撮沙", 5, 1, see=.5),
 s(F + "车马店口", "推小门，牛尾巴扫出来", 12), s(F + "桥东头", "过桥，头顶一卷绳梯", 5, 0), s(H + "面铺门口", "面铺冒热气，什么都按不了", 6, 0, see=0),
 s(H + "大台阶中段", "坯堵着，推推看", 12), s(H + "拉坯铺门口", "拉一只坯，带走一只罐子", 70, got="jar", see=.5)]
def SHOP(steal): return [s(H + "粮水铺门口", "趁大个弯腰拿干粮", 70, got="ration") if steal else s(H + "粮水铺门口", "看大个数缸", 15, 0, see=.5)]
UP = [s(H + "大台阶顶", "拉绳子，坯滑下去", 20, 1, "goods_stairs"), s(F + "绳梯顶", "往西走到头，把绳梯推下去", 15, 1, "rope_ladder"), s(F + "绳梯脚", "爬下来，看见水洞和黑门洞", 8, 0)]
SLOPE = [s(H + "泥场梯口", "墩子踩泥，牛甩尾巴", 6, 0, see=.5), s(Y + "凉了的窑门口", "钻凉了的窑，空的", 12, 0, see=0), s(Y + "坡顶", "坡顶上看见远处", 8, 0, see=.5), s(T + "坑里洞口", "抽断木头，土滑开", 25, 1, "old_tunnel"),
 s(T + "坑壁梯脚", "敲湿墙，水声，没开", 15, see=.5)]
ROAD = [s(G + "沟西沿", "罐蟹躲灯给她看；自己被抓一回", 45), s(G + "沟东沿", "钻桥底过去，顶活板，飞碟回头看", 15), s(G + "沟底", "绕绳、拽布包，重来一回，又被抓一回", 130, 1, "gj_drone_down")]
SCALE = [s(J + "水铺梯脚", "大秤一袋一袋抓，过不去", 40), s(J + "车棚梯顶", "掀筐，鹅啄一口，看见背面的木闸", 25), s(J + "水铺檐右", "拧水嘴，手打滑", 12)]
JARTAP = s(J + "水铺梯脚", "罐子跟阿瓢换把手", 15, got="-jar tap_handle"); QUEUE = s(J + "水铺梯脚", "变成罐子排队，摸他的包", 60, got="tap_handle")
DROP = [s(J + "水铺檐右", "装把手，水灌满，大秤摔下来", 25, 1, "ji_scale_gone", "-tap_handle"), s(J + "活板一", "进集市，掀活板", 12, 1, "hatch", see=0)]
DRUM = [s(S3 + "鼓楼踏脚", "爬鼓楼，躲东街的飞碟", 60, see=.5), s("sand_ji_x3/下货台上", "拉绳结，粮包落下来", 12, 1, "goods_lift", see=.5), s(S4 + "粮行门口", "骑粮袋，看粮行街的飞碟睁眼闭眼", 45, see=.5)]
WELL = [s("sand_ji_x2/窖水路口", "听见井里吼，后门在跳，拔门闩", 25, 1, "ji_cellar_open")]
CANAL = [s(X1 + "下西口", "跟着音乐盒跑到渠尾，捞起来", 40, got="music_box", see=.5), s(X1 + "短井脚", "渠尾涨水，一块一块赶回去", 55), s(X2 + "旧渠西头", "老鼠、头一只小耳朵", 45), s(X3 + "旧渠东头", "拔底下的接头，吐出一颗铜珠子", 40, got="copper_bead"),
 s(Q2 + "深井口", "推开桌子", 25, 1, "well_lid"), s(X1 + "灯洞", "等吼声放梯子", 25, 1, "short_well")]
GATE = s(Q1 + "上西口", "拔草喂牛，小门开了", 20, 1, "stable_door")
PUMP = [s(Q4 + "塌井西沿", "拔上头的接头，看大喝水的", 60, got="spring"), s(Q4 + "塌井西沿", "抢滤网，三回，它崩了", 75, 1, "pump_gone")]
EAR = [s(LY + "水帘台梯脚", "大耳朵，推缸扣住", 150, 1, "ear_gone"), s(LY + "沟底梯口", "放沟底的梯子", 10, 1, "gully_ladder")]
LIFT = s(LD + "码头东头", "坐吊篮下集市", 25, see=.5); BED = s(S3 + "赶集客栈里", "睡一觉", 15, 1, "睡", see=0)
BRIDGE = [s(LK + "葱家门口", "葱爷喊别放", 8, 0), s(LK + "吊桥西头", "躲在滑子背后过葡萄桥，打结", 75), s(LK + "葱家门口", "叫葱爷放绳，桥通了", 20, 1, "top_bridge")]
def FIRE(see=1, sec=25): return s(F + "飞船", "往火盆里倒", sec, 1, "烧", see=see)
POT = s(H + "拉坯铺门口", "再拉一只坯", 50, got="jar", see=.5)
def rob(k, see=1): return s({"罐": K + "糖铺梯脚", "布": K + "活板二", "菜": S4 + "菜铺门口"}[k], f"偷卖{k}的", 50, got="$" + k, see=see)
LIDS = [s(Y + "坡顶", "坡顶给烟堵了：推罐子堵门洞，自己变罐子顶住，飞碟冲上天", 75, 1, "yao_lid_gone")] if LID else []
CLERK = [s(H + "大台阶顶", "问小职员，他丢了章", 12)]; CART = [s(J + "活板一", "跟着大缸走，解章", 70)]; STAMP = [s(H + "大台阶顶", "还章，他要盖陶片，她一串都没有", 12, see=0)]
CANDY = s(K + "糖铺门口", "碰帽子偷糖", 50, got="candy", see=.5)
THIEF = LAND + SHOP(1) + UP + SLOPE + ROAD + SCALE + [QUEUE] + DROP + [CANDY, rob("布", .5)] + DRUM + [rob("菜", .5), rob("罐", 1)] + LIDS + [FIRE(0)]
BUY = [s(K + "糖铺门口", "买糖：「两串陶片」，一串都没有", 10, 0, see=0), s(K + "糖铺梯脚", "卖罐子的：买不起，只能走开", 12, 0, see=0), s(K + "活板二", "卖布的：买不起，只能走开", 12, 0, see=0)]
GANG = near(196, 400)
def GIVE(n, sec=12): return s(GANG, f"罐子给缸婆，她重数一遍，给 {n} 串陶片", sec, got="-jar " + "shard " * n)
PAY = s(J + "水铺梯脚", "一串陶片跟阿瓢买把手", 15, got="-shard tap_handle")
TWO = "--一只" not in sys.argv            # 睡一觉多拉两只，主对话定的；--一只 = 对照
DAYS = [x for _ in range(8) for x in ((POT,) * (1 + TWO) + (FIRE(.5),) + ( s(K + "糖铺门口", "拿今天那块糖", 8, got="candy", see=.5), s(S3 + "赶集客栈里", "过了晌午进客栈，再睡一觉", 15, 1, "睡", see=.5)))]
BUY = [s(K + "糖铺门口", "买一块糖，花掉最后一串", 10, got="-shard candy", see=.5), *BUY[1:]]
BUYER = LAND + SHOP(0) + UP + [GIVE(2)] + SLOPE + ROAD + SCALE + [PAY] + DROP + BUY + DRUM + [s(S4 + "菜铺门口", "卖菜的：买不起", 12, 0, see=0)] + WELL + CANAL + [GATE, FIRE(.5), POT, GIVE(1)] + PUMP + EAR + BRIDGE + [LIFT,
 s(K + "糖铺门口", "摊子收了，音乐盒给不出去", 5, 0, see=0), BED, s(S3 + "鼓楼梯顶", "咚伯要一碗热面", 15)] + CLERK + [POT, GIVE(2), s(H + "面铺门口", "两串陶片买一碗热面", 12, got="-shard -shard"), s(S3 + "鼓楼梯顶", "端热面给咚伯，他欠一回鼓", 40, see=.5), s(K + "糖铺门口", "把音乐盒给糖嫂，拿一块糖", 15, got="-music_box candy", see=.5)] + CART + [
 s(H + "大台阶顶", "还章，他把那串陶片盖了，一串当两串", 12, got="-shard stamped_shard", see=.5), POT, FIRE(.5)] + [POT] * (1 + TWO) + [FIRE(.5), s(S3 + "赶集客栈里", "过了晌午进客栈，再睡一觉", 15, 1, "睡", see=.5)] + DAYS
ROAM = LAND + SHOP(1) + UP + [s(X1 + "下西口", "钻黑门洞进暗渠", 5, 0), s(X1 + "短井脚", "碰上涨水，冲回去两回", 55), s(X1 + "短井脚", "梯子只到一半，推推看", 12), s("sand_qu_x1/窖水路口", "那头的门闩着，推一下", 8),
 s(X2 + "旧渠西头", "老鼠、头一只小耳朵，被喷一回", 45), s(X3 + "旧渠东头", "拔底下的接头，铜珠子", 40, got="copper_bead"), s(Q2 + "深井口", "上来往西，推开桌子", 25, 1, "well_lid"), s(X1 + "灯洞", "等吼声放梯子", 25, 1, "short_well"), GATE,
 s(X1 + "灯洞", "绳姨在拉绳子，拽过一袋稀泥", 30, got="wet_mud", see=.5), s(Q4 + "塌井西沿", "推泥袋，头一回早了，再推，它崩了", 75, 1, "pump_gone", "-wet_mud")] + EAR + [
 s(near(6690, -619), "鸽子窝，铜珠子换蓝石头", 40, got="-copper_bead blue_stone", see=.5), s(near(7862, -2912), "放风筝", 25, see=.5), LIFT, s("sand_ji_x3/药铺门口", "桥墩红门，爬进罐子铺", 30, see=.5), s(X4 + "茶馆二楼梯口", "听说书的卖关子，变一下身，他指她", 25, see=0),
 s(K + "活板二", "蓝石头换布", 12, got="-blue_stone cloth", see=.5), s(J + "活板一", "看见木闸上的绳子，解开，大秤从背后摔下来", 25, 1, "ji_scale_gone", see=.5), s(J + "车棚梯顶", "掀筐，鹅啄一口", 20, see=.5), s(K + "活板二", "天黑了，三个摊子都收了，没人", 12, 0, see=0), s(S3 + "赶集客栈里", "铺盖铺开了，睡一觉", 15, 1, "睡", see=.5), rob("菜", .5), rob("罐", .5), rob("布", .5),
 s("sand_ji_x2/窖水路口", "下到井底，就是早先推不动的那扇门，拔门闩", 20, 1, "ji_cellar_open"), FIRE(0)]
def fresh(): P = ECO["planets"]["canyon"]["people"]; return {k: {**P[p].get("purse", {}), **P[p]["stock"]} for k, p in {"罐": "jar_seller", "布": "cloth_seller", "菜": "greens_seller"}.items()}
def grab(box, most=4):
    out = []
    for r in range(6): out += [i for i, n in box.items() if n > r]
    out = out[:6][:most]
    for i in out: box[i] -= 1
    return out
def run(name, plan):
    t = 0.; here = plan[0][0]; have, bag, fire, shop = set(), [], 0, fresh(); step, base, ok, big, slept = 0, 0., 1e9, 0, 0; idle = 0.; gaps, rows, see, full = [], [], .5, None
    def part(now):
        nonlocal step, base
        while step < (3 if slept else big):
            due = base + EACH if slept else max(base + LEAST, ok)
            if now < due: break
            step += 1; base = due + TURN
        return PART[step]
    print("\n" + name)
    for at, what, sec, busy, flag, got, after in plan:
        d = go(here, have, SHUT).get(at)
        if d is None: sys.exit(f"{name}：{here} 走不到 {at}（{what}），有 {sorted(have)}")
        d *= SLOW; rows.append((t, t + d, f"去 {at.split('/')[1]}", 0, see)); t += d; p = part(t)
        if flag == "睡" and p != "傍晚":
            step_t = max(t, base + (2 - step) * EACH + (1 - step) * TURN) if slept else max(t, base + (3 - step) * (LEAST + TURN)); wait = 0 if (step >= 2 if slept else big >= 3) else step_t - t; rows.append((t, t + wait, "等天黑", 0, 0)); t += wait
        if busy:
            if t - idle > 45: gaps.append((idle, t - idle, what, see))
            idle = t + sec
        if "偷卖" in what and p == "傍晚" or "糖" in what and "塘" not in what and p in ("早上", "傍晚"): sys.exit(f"{name}：{int(t//60)}:{int(t%60):02d} {what}，可是{p}摊主不在")      # world.json 的 when
        for g in got:
            if g[0] == "$": bag += grab(shop[g[1:]])
            elif g[0] == "-":
                if g[1:] in bag: bag.remove(g[1:])
                else: what += "（可是手上没有）"
            else: bag.append(g)
        if flag == "烧":
            put = sum(W[i] for i in bag if i != "music_box"); fire = min(fire + put, FULL); what += f"（{put} 斤，火 {fire}）"; bag = [i for i in bag if i == "music_box"]      # 音乐盒头一下缩手，当他留着
            if fire >= FULL and full is None: full = t + sec
        rows.append((t, t + sec, what, busy, after)); print(f"  {int(t//60):>2}:{int(t%60):02d} {p} 路{d:3.0f}  {what}，{sec} 秒  {'' if after == 1 else '〔下一步半懂〕' if after else '〔不知道下一步〕'} 包 {sum(W[i] for i in bag)}")
        t += sec; here = at; have |= {flag} - {"", "烧", "睡"}; see = after
        if flag in BIG: big += 1; ok = t + 10
        if full and name == "买的": break
        if flag == "睡": shop = fresh(); slept += 1; step = 0; base = t; idle = t
    mins = [0, 0, 0, 0]
    for m in range(int(t // 60) + 1):
        a, b = m * 60, min(m * 60 + 60, t); hand = sum(max(0, min(b, y) - max(a, x)) for x, y, _, k, _ in rows if k); blind = sum(max(0, min(b, y) - max(a, x)) for x, y, _, k, v in rows if not k and v == 0)
        mins[0] += 1; mins[1] += hand >= 20; mins[2] += hand < 20; mins[3] += blind >= 20
        if hand < 20 or blind >= 20: print(f"    第 {m} 分：手上有事 {hand:.0f} 秒，两眼一抹黑地走 {blind:.0f} 秒")
    print(f"  到 {int(t//60)}:{int(t%60):02d}，火 {fire}/{FULL}，" + (f"{int(full//60)}:{int(full%60):02d} 烧满" if full else "没烧满") + f"；一共 {mins[0]} 分钟，手上有事不到 20 秒的 {mins[2]} 分，不知道下一步还在走的 {mins[3]} 分")
    print("  手上没事超过 45 秒的："); [print(f"    {int(a//60)}:{int(a%60):02d} 起 {n:.0f} 秒，到「{w}」；这会儿{'知道去哪' if v == 1 else '半懂' if v else '不知道去哪'}") for a, n, w, v in gaps] or print("    没有")
if __name__ == "__main__":
    run("偷的", THIEF); run("买的", BUYER); run("瞎逛的", ROAM)
