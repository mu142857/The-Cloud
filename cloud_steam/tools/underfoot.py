#!/usr/bin/env python3
"""每条路是什么料子：沙（松的，踩上去陷一点、留脚印）、土（踩实的街、土屋顶、晒场）、石（石板、石台阶）、湿（凉沟的湿土，哪几列长着苔看 ground_new.json 的颜色绿不绿）。
  python3 -B tools/underfoot.py      写 data/underfoot.json，scripts/underfoot.gd 读；再念一遍各种料子有多长、哪些路没管
路的号 = 块#第几条，和 data/ground_new.json 一样。没写进来的（木板、屋顶、屋里、桥）脚底下没有反应，它们有自己的那一套（hang.gd、touch.gd）。
哪条是哪种是照着图一条条看的：重画了地面、改了走线，要重看重跑。"""
import collections, json
from pathlib import Path
import fresh
R = Path(__file__).resolve().parents[1]
# 块: (这一块里没点名的是什么, {料子: [点名的几条]})。料子写 None = 不管
T = {
    "sand_ganji": ("沙", {}), "sand_ji_s5": ("沙", {}), "sand_qu_s1": ("沙", {}), "sand_qu_s2": ("沙", {}), "sand_qu_s3": ("沙", {}), "sand_qu_s4": ("沙", {}),
    "sand_zhenxi": ("土", {"沙": [0, 1, 2, 14]}), "sand_huaishu": ("土", {}), "sand_yaopo": ("土", {None: [3]}), "sand_tukeng": ("土", {}), "sand_shaichang": ("土", {}), "sand_ji_x5": ("土", {}),
    "sand_ji_s1": ("石", {"沙": [0, 1, 2]}), "sand_ji_s2": ("石", {}), "sand_ji_s3": ("石", {}), "sand_ji_s4": ("石", {}),
    "sand_ji_x2": ("沙", {"石": [22]}), "sand_ji_x3": ("沙", {"石": [34, 35, 39]}), "sand_ji_x4": ("沙", {}),
    "sand_qu_x1": ("石", {"土": [6]}), "sand_qu_x2": ("石", {"土": [5, 6, 10, 11]}), "sand_qu_x3": ("石", {"土": [6, 12]}), "sand_qu_x4": ("石", {"土": [5]}),
    "sand_lg_kou": ("湿", {}), "sand_lg_yao": ("湿", {}), "sand_lg_di": ("湿", {}), "sand_lg_an": ("湿", {}),
}
# 台子、屋顶平常不管（木板、瓦、棚布有自己的一套），这几块是土的、湿的
台 = {"土": ["通铺脊右", "窑背脚", "塌井西沿", "歇脚屋檐左", "糖铺顶左", "布庄顶左", "罐子铺顶左", "敲鼓家顶左", "客栈顶左", "菜铺顶左", "粮行顶左", "缸婆檐左"],
     "湿": ["菜台一左", "菜台二左", "水帘台左", "石坎一左", "小台一左", "小台二左", "小台三左", "缝台一左", "缝台二左", "缝台三左"]}


# ---- 只管声音（scripts/footstep.gd）。会沉的台子平常都是木头；这些不是
板 = {"沙": ["停车棚", "水铺檐", "桥头棚", "皮货棚", "陶碗棚", "条纹棚", "干果棚", "草席棚", "花布棚", "伞棚", "灯笼棚", "烤饼棚", "帽子棚", "小板车棚", "仓棚", "草垛", "瓜棚", "窑棚顶"], "湿": ["藤台一", "藤台二", "洗衣台", "根台"]}      # 草棚、布棚、草垛：沙沙的
自响 = ("面铺檐", "拉坯铺顶", "屋顶梯脚", "瓦匠檐", "瓦匠脊", "瓦匠梯顶", "一摞菜筐", "矮筐堆", "草料包", "破车架", "车轮上", "坡顶")      # 瓦、筐、草料、松瓦坡：踩上去自己会响
木头 = ("长凳", "树枝", "绳梯顶", "翻了的车")
布草 = ("吊床一", "吊床二", "吊床三", "草席左头")                                         # 吊床是布，草席是草
土顶 = ("葱家顶", "姐妹顶", "姥姥顶", "姥姥家顶")
会沉 = [t["name"] for f in ("踩上去会动/集市", "踩上去会动/暗渠", "踩上去会动/陶瓦镇") for t in json.loads((R / f"art/newlook/{f}/件.json").read_text())["things"] if t["type"] in ("deck", "shed", "bridge")]


def 声(b, p):
    """没写料子的路踩上去是哪种声音。会沉的台子不看这个（footstep 先认台子）"""
    a = str(p.get("a"))
    if p.get("house"): return "木"                                                    # 带 house 的都是二楼的地板
    if a.startswith(自响): return None
    for n in 会沉 + 板["湿"]:                                                           # 板子的两头，台子没认出来的那几格，也照板子算
        if a.startswith(n) and p["kind"] == "platform": return next((k for k, v in 板.items() if n in v), "木")
    if a.startswith(布草): return "沙"
    if a.startswith(土顶): return "土"
    if any(k in a for k in 木头): return "木"
    return "石" if b.startswith(("sand_ji", "sand_qu", "sand_lg")) or a.startswith(("歇脚石", "烟囱脚", "洞口台", "矮墙")) else "土"


def 高(q, x):
    for a, b in zip(q, q[1:]):
        if a[0] <= x <= b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / max(b[0] - a[0], 1e-6)
    return 1e9


def 会动的():
    """凉沟那些会沉的板、桥占着哪几段：那儿归 hang.gd。[(x0, x1, 高 或者 None)]，镇坐标"""
    J = json.loads((R.parent / "云/art/sand_town/凉沟/踩上去会动/件.json").read_text())["things"]
    return [(t["x0"] + 5440, t["x1"] + 5440, [[x + 5440, y - 3445] for x, y in t.get("line") or [[t["x0"], t["y"]], [t["x1"], t["y"]]]]) for t in J if t["type"] in ("deck", "bridge", "shed")]
if __name__ == "__main__":
    G = json.loads((R / "data/ground_new.json").read_text())["paths"]; out, 响, L, skip = {}, {}, collections.Counter(), collections.Counter(); 动 = 会动的()
    for b in fresh.blocks(True):
        for i, p in enumerate(fresh.walk(b["id"], True)["paths"]):
            if p["kind"] != "ladder" and 声(b["id"], p): 响[f"{b['id']}#{int(p.get('no', i))}"] = 声(b["id"], p)
        base, named = T.get(b["id"], (None, {})); who = {i: k for k, q in named.items() for i in q}; at = b["at"]; 上 = None
        for i, p in enumerate(fresh.walk(b["id"], True)["paths"]):
            q = p["points"]; n = abs(q[-1][0] - q[0][0]); uid = f"{b['id']}#{int(p.get('no', i))}"
            if p["kind"] == "platform" and not p.get("house"):
                上 = next((k for k, v in 台.items() if p.get("a") in v), None) or (上 if 上 and 尾 == q[0] else None); 尾 = q[-1]      # 一块台子分几段的，跟着头一段
                if 上: assert uid in G, uid; out[uid] = 上; L[上] += n; continue
            if base == "湿" and n and sum(any(l <= x <= r and abs(高(线, x) - 高([[u + at[0], v + at[1]] for u, v in sorted(q)], x)) < 12 for l, r, 线 in 动) for x in range(int(min(q[0][0], q[-1][0])) + at[0] + 2, int(max(q[0][0], q[-1][0])) + at[0], 4)) > n / 8: skip["凉沟会沉的"] += n; continue
            if p["kind"] not in ("walk", "stairs") or p.get("house"): skip[p["kind"] + ("（屋里）" if p.get("house") else "")] += n; continue
            k = who.get(i, base)
            if p["kind"] == "stairs" and k in ("沙", "湿"): k = "石"                  # 沙地上的台阶是石头砌的
            if k is None: skip[b["id"] + " 没点名"] += n; continue
            assert uid in G, uid; out[uid] = k; L[k] += n
    (R / "data/underfoot.json").write_text(json.dumps({"_comment": "tools/underfoot.py 写的，别手改。每条路脚底下是什么料子，scripts/underfoot.gd 读。floors = 没写料子的路是哪种脚步声，decks = 会沉的台子里不是木头的", "paths": out, "floors": {k: v for k, v in 响.items() if k not in out}, "decks": {n: k for k, v in 板.items() for n in v}}, ensure_ascii=False, indent=0) + "\n")
    print("管了", {k: round(v) for k, v in L.items()}, len(out), "条"); print("没管", {k: round(v) for k, v in skip.items() if v})
