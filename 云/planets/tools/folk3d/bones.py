"""骨架和步态：一个人走一圈，t 从 0 到 1，各关节在哪。身子跟着腿动：重心换边、肩和胯反着拧、胳膊摆、头稳着、衣摆和尾巴晚半拍。"""
import math, numpy as np
from .solid import V, turn
T = math.tau
class Gait:
    """hip 胯高；stride 一只脚从最前到最后走多远；lift 抬脚；bob 起伏；sway 左右晃；lean 前倾（度）；twist 肩胯对拧（度）；swing 胳膊摆（度）；stance 一只脚一圈里踩着地的那段；late 衣服慢多少"""
    def __init__(s, hip, stride=14, lift=4, bob=1.1, sway=1.0, lean=4, twist=9, swing=24, stance=.6, wide=3, late=.12, back=False, foot=2.4, toe=5.4, face=0):
        s.__dict__.update(locals()); del s.__dict__["s"]
    @property
    def step(s): return s.stride / s.stance                                                   # 走一圈往前多少单位：踩着的脚不打滑
    def foot_at(s, ph):
        ph %= 1; a = s.stride / 2
        if ph < s.stance:                                                                    # 踩着：匀速往后；脚跟先落，最后脚跟先离地
            k = ph / s.stance; return a - 2 * a * k, max(0, (k - .72) / .28) ** 1.4 * 2.0, 16 * max(0, 1 - k * 5) - 34 * max(0, (k - .72) / .28)
        k = (ph - s.stance) / (1 - s.stance); e = k * k * (3 - 2 * k); return -a + 2 * a * e, 2.0 * (1 - k) + s.lift * math.sin(math.pi * min(1, k * 1.12)) ** 1.0 * (k < .893), -34 * (1 - k) ** 1.6 + 16 * k ** 2
    def pose(s, t, still=False):
        """返回一堆点和角度。still：站着等人，t 是一口气的哪儿：胸口起落、重心慢慢换边"""
        o = {}; z = still; amp = .16 if z else 1
        down = -s.bob * math.cos(2 * T * (t - s.stance / 2 + .25)) * -1 if not z else -.75 * (.5 - .5 * math.cos(T * t))      # 两脚都着地时最低，单脚撑着时最高
        o["bob"] = b = amp * down; o["sway"] = sw = amp * s.sway * math.sin(T * (t + .02)); tw = amp * s.twist * math.cos(T * t); o["twist"] = tw
        pel = V(0, s.hip + b, sw); o["pel"] = pel; o["pelR"] = turn("y", -tw * .7) @ turn("x", amp * s.sway * 2.2 * math.sin(T * t)); o["lean"] = ln = s.lean + amp * 1.3 * math.cos(2 * T * (t - .1))
        o["legs"] = []
        for side in (1, -1):                                                                  # 近侧（z+）先迈
            fx, fy, tilt = s.foot_at(t + (0 if side > 0 else .5)) if not z else (side * -1.2, 0, 0)
            r = math.radians(tilt); dip = max(0, -(s.toe * math.sin(r) - s.foot * math.cos(r)) - s.foot, -(-1.6 * math.sin(r) - s.foot * math.cos(r)) - s.foot)      # 脚尖、脚跟都不许插进地里：绕着着地的那头转
            h = pel + o["pelR"] @ V(0, 0, side * s.wide); a = V(fx + (0 if z else .6), max(fy, 0) * (tilt > -1) + dip + s.foot + (fy if tilt <= -1 and (t + (0 if side > 0 else .5)) % 1 >= s.stance else 0), side * s.wide * .8 + sw * .3); o["legs"].append((side, h, *knee(h, a, (s.hip - s.foot) * (.985 if z else 1), s.back), tilt))
        o["chestR"] = turn("z", -ln) @ turn("y", tw - s.face) @ turn("x", amp * -s.sway * 1.6 * math.sin(T * t)); o["arm"] = [amp * s.swing * math.cos(T * t), -amp * s.swing * math.cos(T * t)]      # 近侧胳膊和近侧腿反着
        o["lag"] = lambda q, n=1: amp * math.sin(T * (n * (t - s.late * q)))                  # 晚几拍的摆动
        o["head"] = turn("z", ln * .75 + amp * 2.0 * math.cos(2 * T * (t - .16))) ; o["headbob"] = amp * s.bob * .45 * math.cos(2 * T * (t - .22)); o["t"] = t; return o
def knee(h, a, L, back=False):
    """两段骨头的膝盖。腿不许拉长：够不着就让脚踝往胯那边收"""
    l1, l2 = L * .51, L * .52; d = a - h; n = float(np.linalg.norm(d)); m = min(n, (l1 + l2) * .995); u = d / n; a = h + u * m if n > m else a
    x = (l1 * l1 - l2 * l2 + m * m) / (2 * m); y = math.sqrt(max(0, l1 * l1 - x * x)); f = V(-u[1], u[0], 0); f = f / max(np.linalg.norm(f), 1e-5); f = f if f[0] > 0 else -f; return h + u * x + f * y * (-1 if back else 1), a
def elbow(sh, R, swing, bend, up, lo, out=0):
    """胳膊：肩、肘、手。swing 往前摆几度，bend 肘弯几度，out 往外张"""
    A = R @ turn("x", -out) @ turn("z", swing); e = sh + A @ V(0, -up, 0); return e, e + A @ turn("z", bend) @ V(0, -lo, 0)
