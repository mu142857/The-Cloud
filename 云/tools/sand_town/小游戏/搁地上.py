"""拉坯铺包满了：松手 → 拉开大衣看两边、摇头 → 合上，转身蹲下、触手托着罐子搁到地上（捡东西那段倒着演）→ 走过去捡起来塞进怀里。python3 -B 搁地上.py 出图的文件夹
照 pot_wheel.gd 的 _set_by、coat.gd 的 _glance、look_hero.gd 的 putting 和 _picking 算；那几处改了这里也要改。"""
import sys; sys.argv = sys.argv[:2]
from 看包_画 import *
F_ = 1 / 60; 站, 搁, 看 = 655., [628, 618, 638], 1.5; 放手 = 看 + .2; 完 = 放手 + 1.35
捡 = [(.1, (2, 17), 4, .15), (.2, (6, 17), 6, .45), (.3, (12, 24), 7, .8), (.7, (13, 24), 8, 1.), (.8, (14, 24), 8, 1.), (.9, (6, 17), 6, .45), (1., (1, 17), 1, 0.), (1.15, (3, 14), 0, 0.), (1.35, (4, 14), 0, 0.)]
手心 = {(13, 24): (60, 57), (14, 24): (55, 56), (1, 17): (51, 47)}
滑 = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., (t - a) / (b - a))))
def 演(物, 第几=0, 包=("shard", "salt", "candy", "pickle", "clay_bowl", "odd_sock", "copper_bead", "melon_strip", "cloth", "button", "tap_handle", "greens", "copper_bell", "stamp", "dried_fish", "jar")):
    m = 玩(4, .25, True, None, .3); 水_ = 水(); 图 = 图标(物); h, w = 图.shape[:2]; 地x = 搁[第几]; 位 = 摆格(包) or 挂(包)
    b = 真.body([1.] * 1401, -200); b.facing = 1; X = 站; b.put(真.V2(0, 0)); [b.walk(F_, 真.V2(0, 0), 0., 0, False) for _ in range(60)]
    张们 = []; 开 = 0.; 摆 = 0.; 速 = 26.; anim = 0.; vx = 0.; t = -.5; 段 = "站"; 捡t = 0.; 说 = []
    while True:
        t += F_; m.step(0); 向 = 0
        if t < 0: 名 = "松手"
        elif t < 看: 名 = "拉开" if t < .35 else "看左边" if t < .62 else "看右边" if t < .9 else "摇头"; 开 = min(1, 开 + F_ / .25); 速 += (-170 * 摆 - 7 * 速) * F_; 摆 += 速 * F_
        elif t < 放手: 名 = "合上"; 开 = max(0, 开 - F_ / .18)
        elif t < 完: 段 = "搁"; 捡t = 完 - t; b.facing = -1 if 地x < X else 1; 开 = 0; 名 = "从怀里拿出来" if 捡t > 1. else "蹲下" if 捡t > .64 else "触手托着推过去" if 捡t > .42 else "收回触手"
        elif t < 完 + .5: 段 = "站"; 捡t = 0.; 名 = "站直"
        elif 段 != "捡":
            名 = "走过去"; 向 = -1 if X > 地x + 11 else 0; rate = 150 / (.3 if 向 else .2) * F_; vx += max(-rate, min(rate, 向 * 90. - vx)); X += vx * F_
            if not 向 and abs(vx) < 1: 段 = "捡"; 朝 = -1 if 地x < X else 1
        else:
            捡t += F_; 名 = "蹲下，托起来" if 捡t < .8 else "站直" if 捡t < 1.05 else "塞进怀里"
            if 捡t >= 1.35: 名 = "完"
            if 捡t > 1.8: break
        if 向: b.facing = 向
        正捡 = 段 in ("捡", "搁") and 捡t < 1.35; 格 = next(q for q in 捡 if 捡t < q[0]) if 正捡 else None
        b.squat = 格[3] if 格 else 0.; b.walk(F_, 真.V2(X - 站, 0), vx, 向, False); anim += F_
        b.tuck = -float(格[2]) if 格 else 0. 
        说.append(名)
        if len(说) % 3: continue
        # ---- 画
        A = 底.copy(); c, r = 样子(m); i = int(m.rot % (1 / 6) * 48) % 8; q = 轮[:, i * 46:i * 46 + 46].astype(int); x, y = 盘 - CAM[0] - 23, 地 - CAM[1] - 21; z = A[y:y + 23, x:x + 46]; z[:] = (z * (1 - q[..., 3:] / 255) + q[..., :3] * (q[..., 3:] / 255)).astype(np.uint8)
        画泥(A, 盘 - CAM[0], 地 - 盘高 - CAM[1] - 1, c, r, m.rot, 1., 1., None, .7); q, x, y = 满[满姨(m)]; 贴(A, q, x, y)
        px, py = rt_(X) - CAM[0], 地 - CAM[1]; 放图 = lambda x, y, 下=h: [A.__setitem__((slice(y, y + 下), slice(x, x + w)), np.where(图[:下, :, 3:] > 127, 图[:下, :, :3], A[y:y + 下, x:x + w]))] if 下 > 0 else None
        if t >= 完 and not 正捡 and 段 != "捡":                                                                # coat.gd 的 _draw_floor：画在她后头
            fx, fy = 地x, 地; s = A[地 - CAM[1], 地x - rt_(w / 2) - 1 - CAM[0]:地x - rt_(w / 2) + w + 1 - CAM[0]]; s[:] = s * .6 + np.array((41, 13, 20)) * .4
            放图(fx - rt_(w / 2) - CAM[0], fy - h - CAM[1])
        左 = b.facing < 0; 位x = 51 if 左 else 54; o = 真.legs(b, 0, 6, [0, 1, 2, 3, 4, 5]).astype(np.uint8); 盖 = lambda q: 贴(A, 晒(q.astype(np.uint8)), rt_(X) - 92, 地 - 101)
        if 开 > 0:
            盖(o); 拍 = int(t / .35) % 4; 盖(真.coat(b, (int(开 * 3), 11) if 开 < 1 else (3 + 拍, 11), (54, 30), False, True))
            for k, it in sorted(enumerate(包), key=lambda q: -图标(q[1]).size):
                if 开 >= .34: 画件(A, px, py, it, 在哪(位[k], 开), 摆 * (1 + .3 * math.sin(k * 2.1)))
            看哪 = 0 if t < .35 else 1 if t < .62 else 2 if t < .9 else 3 + int(t / .14) % 2
            if 开 >= 1: 盖(真.coat(b, (看哪, 12), (54, 30 + (拍 > 1)), False, True))
        elif 格:
            盖(o); 盖(真.coat(b, 格[1], (位x, 30 - (0 if b.tuck < 0 else b.tuck)), 左, True)); f = b.facing; 到 = lambda c: (X + (c[0] - 38) * f, 地 + c[1] - 66); 下 = 0
            if 捡t >= 1.: a = 到(手心[1, 17]); k = 滑(1.15, 1.32, 捡t); 下 = round(k * h); e = 到((49, 47 if 捡t < 1.15 else 46)); e = (e[0], e[1] + 下 + h / 2); u = 滑(.98, 1.05, 捡t)
            else: a = (地x, 地); e = 到(手心.get(格[1], (60, 57))); u = 滑(.42, .64, 捡t)
            物x, 物y = a[0] + (e[0] - a[0]) * u, a[1] + (e[1] - a[1]) * u; 放图(rt_(物x - w / 2) - CAM[0], rt_(物y) - h - CAM[1], h - 下)
            if .08 <= 捡t < .92:
                rest = complex(X + f * 21, 地 - 2); under = complex(物x + f * (w / 2 + 2), 物y - 1); tip = rest + (under - rest) * 滑(.1, .38, 捡t) * (1 - 滑(.66, .88, 捡t)); a = complex(X + f * 9, 地 - 6); im = np.zeros((H.CH, H.CW, 4), np.uint8); d = complex(H.CO[0] - X, H.CO[1] - 地 + 1)
                P2 = complex(a.real + (tip.real - a.real) * .8, min(地 - 1, tip.imag + 7)); H.draw_tube(im, [H.bez(a, complex(X + f * 13, 地 - 1.5), P2, tip, j / 27) + d for j in range(28)], False, -99, None, 1.15); 贴(A, 晒(im), rt_(X) - H.CO[0], 地 - 1 - H.CO[1])
        else: 盖(真.frame(b, anim))
        张们.append((t, 名, 捡t, I.fromarray(A)))
    return 张们
def rt_(v): return math.floor(v + .5)
if __name__ == "__main__":
    B = 演("jar"); 裁 = (60, 88, 180, 192); 全 = [f for *_, f in B]
    存([f.crop((40, 72, 200, 192)) for f in 全], "搁地上_罐子.gif", 640, 480)
    def 近(名, n=0, 捡到=None): L = [q for q in B if q[1] == 名 and (捡到 is None or abs(q[2] - 捡到) < .03)]; return L[min(n, len(L) - 1)][3].crop(裁)
    时 = lambda s: min(B, key=lambda q: abs(q[0] - s))[3].crop(裁); 倒 = lambda c: 时(完 - c)
    board([("摇头", 时(1.2)), ("合上，转身", 倒(1.28)), ("从怀里拿出来", 倒(1.1)), ("往下蹲", 倒(.88)), ("放低", 倒(.7)), ("触手接住", 倒(.55)), ("托着推过去", 倒(.47)), ("着地", 倒(.4)), ("收回触手", 倒(.25)), ("站直", 倒(-.2)), ("走过去捡", 近("蹲下，托起来", 0, .38)), ("塞进怀里", 近("塞进怀里", 2))], OUT / "搁地上_十二刻.png", cols=4, sc=4)
