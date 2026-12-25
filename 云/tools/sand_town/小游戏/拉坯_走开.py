"""没有字怎么知道能扶、中途走开泥怎么停；顶姐捧下来看歪罐子。照 pot_wheel.gd、my_pots.gd。python3 -B 拉坯_走开.py 出图的文件夹"""
from 拉坯_镇上 import *
def 走开():
    m = 泥(7, True); g = 她(); w = 水(); p = 人(.2, 7, False); F = []; 刻 = []
    for n in range(17 * 60):
        t = n / 60; 手 = "放" if t < .35 or 8 <= t < 13.2 else "搭" if t < 2.4 or 13.2 <= t < 14.5 else "扶"
        if 手 == "扶": m.step(p.key(m)); w.step(m)
        else:
            m.歇()
            if 手 == "搭": m.w += (.3 - m.w) * (1 - math.exp(-3 / 60))
        g.step(m, 手=手)
        if n % 3 == 0: F.append(一格(m, g, w).crop(框))
        for q, 字 in ((1.5, "站住，触手自己搭上去"), (6.5, "按 E，扶着"), (8.6, "走开，泥还在转"), (12.8, "停了，歪着留在盘上"), (14.2, "回来，又搭上去"), (16.5, "接着扶")):
            if n == int(q * 60): 刻.append((字, 一格(m, g, w).crop(框)))
    board(刻, OUT / "走开六刻.png", cols=3, sc=4); 存(F, "走开.gif")
DOWN = {19: (0, -55), 20: (4, -50), 21: (14, -38), 22: (15, -27)}
def 顶姐():
    F = []; 序 = [(0, 12), (19, 2), (20, 1), (21, 2), (22, 20), (21, 2), (20, 1), (19, 2), (0, 10)]; 歪 = 只[1][1:3]; 正 = 只[3][1:3]; l = []; 有 = {}
    def 画(f, 形): x, y = DOWN[f] if f in DOWN else (HEAD[f], TOPS[f] - 63); return 场("sand_crowd_08", "sand_ji_s2", 148, 606, "noon", 1, [(x, y, 13, 形, 0)], f)
    for f, k in 序:
        if f not in 有: 有[f] = 画(f, 歪)
        F += [有[f]] * (k * 2)
    for f in (19, 20, 21, 22): l.append((f"歪的，端下来看：第 {f} 格", 有[f]))
    l.append(("正的，伸手扶一下", 画(4, 正))); board(l, OUT / "顶姐看罐子.png", cols=3, sc=4); 存(F, "顶姐看歪罐子.gif", 720, 440)
走开(); 顶姐()
