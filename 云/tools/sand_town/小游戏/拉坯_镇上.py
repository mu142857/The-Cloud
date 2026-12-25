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
CP.INSIDE = False; c, r = 只[1][1:3]
def 场(who, area, cam, part, oct, at, 高, f=1, frame=0):
    P.T.WHERE = area; draw, X, Y = stage(cam, who, oct, part); q = 小罐(c, r, 高); C = cellof(游 / "art/patrol", who, frame); return draw([(C, f, 0)], [(q, X + at[0] - 15, Y + at[1] - q.shape[0])]), X - cam[0], Y - cam[1]
if __name__ == "__main__":
    import json
    b = {x["id"]: x["at"] for x in J(游 / "data/maps/sand.json")["blocks"]}; ax, ay = b["sand_ji_s2"]; hx, hy = b["sand_huaishu"]
    l = []
    for n in (1, 3):
        c, r = 只[n][1:3]
        a, x, y = 场("sand_crowd_08", "sand_ji_s2", [ax + 148 - 200, ay + 606 - 185], "noon", (ax + 148 + 75, ay + 606), (-1, -57), 13); l.append((f"顶姐头上那摞：{只[n][3].名()}", a.crop((130, 105, 290, 205))))
        a, x, y = 场("sand_counter", "sand_huaishu", [hx + 516 - 240, hy + 215], "noon", (hx + 620, hy + 400), (-40, 0), 20, -1); l.append((f"缸婆数到它：{只[n][3].名()}", a.crop((130, 105, 290, 205))))
    board(l, OUT / "镇上看得见.png", cols=2, sc=4)
