"""巡警（灰城那个披肩平顶帽的）的 3D 版：造型 + 姿势。
build(st, pose) 按一组姿势数把零件摆出来；姿势数由 poses.py 里的动作给。"""
import math
import numpy as np

HIP_Z, ANK_Z = 28.6, 3.6
L1, L2 = 12.7, 12.7
LEG_Y = 2.7


def materials(st):
    st.mat("cape", (96, 86, 142), back=(52, 36, 84))
    st.mat("trim", (222, 230, 238))
    st.mat("hat", (84, 72, 128))
    st.mat("hat_top", (104, 96, 152))
    st.mat("band", (226, 234, 242))
    st.mat("visor", (36, 34, 50))
    st.mat("trouser", (72, 58, 110))
    st.mat("trouser_far", (56, 42, 90))
    st.mat("boot", (58, 62, 80))
    st.mat("boot_far", (42, 44, 60))
    st.mat("sole", (26, 26, 40))
    st.mat("skin", (186, 140, 118))
    st.mat("skin_sh", (150, 104, 96))
    st.mat("hair", (42, 36, 48))
    st.mat("collar", (62, 48, 98))
    st.mat("gold", (206, 172, 96))
    st.mat("glove", (224, 232, 240))
    st.mat("sleeve", (80, 68, 122))
    st.mat("baton", (34, 34, 48))
    st.mat("baton_cap", (150, 156, 170))
    st.palette["eye"] = (250, 214, 120)


def rot_y(v, deg):
    """绕左右轴转：正数 = 往前低头 / 往前摆"""
    a = math.radians(deg)
    x, y, z = v
    return np.array([x * math.cos(a) + z * math.sin(a), y, -x * math.sin(a) + z * math.cos(a)])


def rot_z(v, deg):
    a = math.radians(deg)
    x, y, z = v
    return np.array([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z])


def ik(hip, ank, l1, l2, bend=1.0):
    """矢状面里的两段腿：膝盖朝前（bend=1）或朝后（手肘用 -1）"""
    d = ank - hip
    L = min(np.linalg.norm(d), l1 + l2 - 1e-3)
    d = d / np.linalg.norm(d)
    a = math.acos(max(-1, min(1, (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L))))
    perp = np.array([-d[2], 0, d[0]]) * -bend
    if perp[0] * bend < 0:
        perp = -perp
    return hip + d * l1 * math.cos(a) + perp * l1 * math.sin(a)


DEFAULT = dict(
    hip=(0.0, 0.0),            # 胯 (前后, 上下) 的偏移
    lean=2.0,                  # 上身前倾，度
    feet=((1.6, 0.0, 0.0), (-1.8, 0.0, 0.0)),   # 近脚、远脚：(脚踝 x, 抬多高, 脚尖朝下的角度)
    head=(0.0, 0.0),           # 头 (左右转：正数朝镜头, 低头)
    chest=0.0,                 # 呼吸：肩往上
    hem=(0.0, 0.0, 0.0),       # 披肩下摆：(整圈往后拖, 前沿抬, 后沿抬)
    hem_wave=(0.0, 0.0),       # 下摆一圈的波：(幅度, 相位)
    arm_n=None,                # 近手：(手的位置 xyz) —— None = 垂在披肩里
    arm_f=None,
    baton=None,                # 警棍：从近手出去的方向 (度：0 朝下，正数往前)，None = 不拿
)


def build(st, pose=None):
    p = dict(DEFAULT)
    p.update(pose or {})
    st.clear()
    hip = np.array([p["hip"][0], 0, HIP_Z + p["hip"][1]])
    lean = p["lean"]

    def up(v):                               # 上身的点：绕胯前倾
        return hip + rot_y(np.asarray(v, float), lean)

    # ---------------- 腿（远的先）
    for side, (fx, lift, pitch), tm, bm in ((1, p["feet"][1], "trouser_far", "boot_far"), (-1, p["feet"][0], "trouser", "boot")):
        y = LEG_Y * side
        h = hip + np.array([0, y, 0])
        lift += 6.0 * math.sin(math.radians(max(pitch, 0))) + 3.0 * math.sin(math.radians(max(-pitch, 0)))   # 脚尖、脚跟不踩进地里
        ank = np.array([fx, y, ANK_Z + lift])
        knee = ik(h, ank, L1, L2)
        st.tube(h, knee, [(0, 3.5, 3.1), (1, 2.9, 2.7)], tm)
        st.ball(knee, (2.9, 2.7, 2.9), tm)
        st.tube(knee, ank, [(0, 2.9, 2.7), (.55, 2.6, 2.5), (1, 2.5, 2.4)], tm)
        sd = (knee - ank) / np.linalg.norm(knee - ank)
        st.tube(ank + sd * 0.0, ank + sd * 6.2, [(0, 3.0, 2.9), (.85, 3.1, 3.0), (1, 3.2, 3.1)], bm)       # 靴筒
        f = lambda v: ank + rot_y(np.asarray(v, float), pitch)
        st.tube(f((-2.9, 0, -1.3)), f((6.2, 0, -2.0)), [(0, 1.6, 2.3), (.1, 2.3, 2.8), (.55, 2.3, 2.9), (.85, 1.8, 2.7), (1, 1.0, 1.9)], bm, fwd=(0, 0, 1))
        st.tube(f((-3.0, 0, -3.0)), f((6.3, 0, -3.1)), [(0, .7, 2.4), (.1, .7, 2.9), (.85, .7, 2.8), (1, .7, 2.0)], "sole", fwd=(0, 0, 1))
    st.tube(hip + (0, 0, -2.2), up((0, 0, 9)), [(0, 3.4, 5.2), (.3, 3.9, 5.6), (1, 4.0, 5.6)], "trouser")

    # ---------------- 手和警棍（披肩里面，只从下摆底下露出来）
    ch = p["chest"]
    for side, hand, sm in ((1, p["arm_f"], "sleeve"), (-1, p["arm_n"], "sleeve")):
        sh = up((0.2, 5.4 * side, 17.2 + ch))
        if hand is None:
            continue                         # 垂在披肩里，看不见，不摆
        hand = np.asarray(hand, float)
        el = ik(sh, hand, 8.4, 8.0, bend=-1)
        el[1] = (sh[1] + hand[1]) / 2 + 0.6 * side
        st.tube(sh, el, [(0, 2.4, 2.4), (1, 2.1, 2.1)], sm)
        st.ball(el, (2.1, 2.1, 2.1), sm)
        st.tube(el, hand, [(0, 2.1, 2.1), (1, 1.8, 1.8)], sm)
        st.ball(hand + (hand - el) / np.linalg.norm(hand - el) * 1.6, (2.0, 1.9, 2.1), "glove")
        if side == -1 and p["baton"] is not None:
            g = hand + (hand - el) / np.linalg.norm(hand - el) * 1.6
            d = rot_y((0, 0, -1), -p["baton"])
            st.tube(g - d * 2.2, g + d * 11.5, [(0, .9, .9), (1, .9, .9)], "baton")
            st.tube(g + d * 10.0, g + d * 12.2, [(0, 1.0, 1.0), (1, 1.0, 1.0)], "baton_cap")

    # ---------------- 披肩：钟形，背后拖得长一点
    drag, lf, lb = p["hem"]
    wa, wp = p["hem_wave"]
    prof = [  # (高度, 前后半径, 左右半径, 中心往后)
        (20.4 + ch, 3.3, 3.5, 0.0), (19.6 + ch, 4.6, 5.8, 0.1), (18.0 + ch, 5.7, 8.0, 0.4), (14.6 + ch * .6, 6.7, 8.8, 0.9),
        (9.0, 7.6, 9.3, 1.4), (4.4, 8.4, 9.7, 1.9), (1.0, 9.1, 10.0, 2.3)]
    n = 28
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)

    def ring(z, rx, ry, back, k, dz=0.0):
        """k = 这一圈离领口多远（0..1）：越往下越跟着拖"""
        pts = []
        for a in ang:
            c, s = math.cos(a), math.sin(a)
            x = c * rx * (1.0 if c > 0 else 1.12) - back - drag * k * k
            zz = z + dz + k * k * (lf * max(c, 0) ** 2 + lb * max(-c, 0) ** 2 + wa * math.sin(2 * a + wp))
            pts.append(up((x, s * ry, zz)))
        return pts

    def skin_rings(R, mat, cap0=False, cap1=False):
        V = [v for r in R for v in r]
        F = []
        for i in range(len(R) - 1):
            for j in range(n):
                a, b = i * n + j, i * n + (j + 1) % n
                F.append((b, a, a + n, b + n))
        if cap0:
            F.append(tuple(range(n - 1, -1, -1)))
        st._add(V, F, mat)

    z0, z1 = prof[0][0], prof[-1][0]
    R = [ring(z, rx, ry, b, (z0 - z) / (z0 - z1)) for z, rx, ry, b in prof]
    skin_rings(R, "cape", cap0=True)
    z, rx, ry, b = prof[-1]
    T = [ring(z + 0.25, rx + .25, ry + .25, b, 1.0), ring(z - 2.3, rx + .5, ry + .5, b + .1, 1.0)]
    skin_rings(T, "trim")

    # ---------------- 领子、挂绳、头
    neck = up((0.2, 0, 19.2 + ch))
    st.tube(neck, neck + rot_y((0, 0, 3.4), lean), [(0, 3.5, 3.6), (1, 3.3, 3.4)], "collar")
    badge = up((5.6, -2.6, 15.2 + ch))        # 胸口的金扣：太小，渲染出来一帧横一帧竖，改成出图后按这个位置点两格

    yaw, nod = p["head"]
    hc = neck + rot_y((0.5, 0, 6.6), lean)
    ax = np.array([rot_y(rot_z((1, 0, 0), -yaw), lean + nod), rot_y(rot_z((0, 1, 0), -yaw), lean + nod), rot_y((0, 0, 1), lean + nod)])
    H = lambda v: hc + ax[0] * v[0] + ax[1] * v[1] + ax[2] * v[2]
    st.tube(neck + rot_y((0, 0, 2), lean), hc, [(0, 2.3, 2.3), (1, 2.3, 2.3)], "skin_sh")
    st.ball(hc + ax[2] * -0.3, (3.9, 3.6, 4.6), "skin", axes=ax)
    st.ball(H((3.9, 0, -0.9)), (0.9, 0.9, 1.2), "skin", axes=ax)        # 鼻子
    st.ball(H((-1.3, 0, 0.0)), (3.3, 3.8, 3.7), "hair", axes=ax)        # 后脑的短发
    st.ball(H((0.6, 0, 2.2)), (4.0, 3.75, 2.2), "skin_sh", axes=ax)     # 帽檐底下额头的影子
    # 帽子：帽墙 + 白箍 + 一块大平顶 + 短帽檐
    R = lambda z, rx, ry, dx=0.0: (H((dx, 0, z)), ax[0] * rx, ax[1] * ry)
    st.rings([R(2.3, 4.3, 4.05), R(4.3, 4.3, 4.05)], "band", cap0=False, cap1=False)
    st.rings([R(4.3, 4.2, 3.95), R(5.6, 4.7, 4.5, -.2)], "hat", cap0=False, cap1=False)
    st.rings([R(5.6, 7.9, 7.4, -.4), R(7.0, 8.1, 7.6, -.4)], "hat", smooth=False)
    st.rings([R(7.0, 8.1, 7.6, -.4), R(7.05, 8.1, 7.6, -.4)], "hat_top", smooth=False)
    st.ball(H((4.6, 0, 2.8)), (2.6, 3.4, 0.55), "visor", axes=ax)
    return dict(eye=H((3.5, -2.0, 0.4)), eye_vis=yaw > -40, badge=badge)
