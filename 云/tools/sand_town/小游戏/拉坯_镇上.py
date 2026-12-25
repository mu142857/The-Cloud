"""做出来的那只，以后在镇上看得见：顶姐头上那摞、缸婆数坯的那排。python3 -B 拉坯_镇上.py 出图的文件夹"""
import sys; 去 = sys.argv[1]
import 拉坯_画 as P
from 拉坯_画 import *
只 = []
for 名, seed, d in (("手稳", 3, .14), ("一般", 4, .25), ("手慢", 12, .31), ("总扶过头", 21, .33)): m = 玩(seed, d, 尾=.4); c, r = np.array(m.set[:int(m.H)]), None; m.w = 0; c, r = 样子(m); 只.append((f"{名}：{m.名()}", c, r, m)); print(只[-1][0], len(c))
o = []
for t, c, r, m in 只:
    A = np.zeros((60, 100, 4), np.uint8); A[...] = (58, 32, 30, 255); 画泥(A, 34, 54, c, r, 0, 1. if m.H > 12.5 else 0, 0, None, .6)
    for h, x in ((22, 64), (14, 86)): q = 小罐(c, r, h); hh, ww = q.shape[:2]; k = q[..., 3] > 0; x0 = x - 15; ok = k[:, :min(ww, 100 - x0)]; A[54 - hh:54, x0:x0 + ww][ok] = q[:, :ok.shape[1]][ok]
    o.append((t, I.fromarray(A[..., :3])))
board(o, OUT / "四个人做的四只.png", cols=4, sc=5)
DATA = J(游 / "data/maps/sand.json")["blocks"]; b = {x["id"]: x["at"] for x in DATA}; TOPS = J(游 / "art/patrol/sand_crowd_08/sand_crowd_08.json")["tops"]; HEAD = [0, 0, 2, 3, -1]; ROW = [39, 51, 66, 74]; IN = [40, -31, -41, -54]; 高 = [19, 21, 18, 22]
def 场(who, area, at, y, part, f, 罐, frame, 里=False):
    """my_pots.gd 怎么摆就怎么摆"""
    CP.INSIDE = 里; T.WHERE = area; ax, ay = b[area]; cam = [ax + at - 240, ay + y - 185]; draw, X, Y = stage(cam, who, (ax + at + 100, ay + y), part); o = []
    for x, dy, h, (c, r), 第 in 罐[::-1]: q = 小罐(c, r, h, 第); o.append((q, X + x - 15, Y + dy - q.shape[0]))
    return draw([(cellof(游 / "art/patrol", who, frame), f, 0)], o).crop((150, 95, 330, 205))
if __name__ == "__main__":
    形 = [x[1:3] for x in 只]; l = []
    for n in (1, 3): l.append((f"顶姐头上：{只[n][3].名()}", 场("sand_crowd_08", "sand_ji_s2", 148, 606, "noon", 1, [(HEAD[0], TOPS[0] - 63, 13, 形[n], 0)], 0)))
    for t, at, part, f, 里 in (("早上", 196, "morning", -1, False), ("晌午", 516, "noon", -1, False), ("下午", 516, "afternoon", 1, False), ("傍晚，在自己屋里", 112, "evening", 1, True)):
        l.append((f"缸婆，{t}", 场("sand_counter", "sand_huaishu", at, 400, part, f, [((IN if 里 else ROW)[k] * f, 0, 高[3 - k], 形[(1, 0, 3, 2)[k]], 3 - k) for k in range(4)], 1, 里)))
    board(l, OUT / "镇上看得见.png", cols=2, sc=4)
