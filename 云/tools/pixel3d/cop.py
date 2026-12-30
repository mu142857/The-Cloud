"""巡警（12-29，黑漆铁甲、玻璃灯眼）的 3D 版：造型 + 姿势。
build(st, pose) 按一组姿势数把零件摆出来；姿势数由 poses.py 里的动作给。"""
import math
import numpy as np

HIP_Z, ANK_Z = 28.6, 3.6
L1, L2 = 12.7, 12.7
LEG_Y = 6.0


def materials(st):
    st.mat("plate", (73, 54, 50))
    st.mat("trim", (126, 75, 48))
    st.mat("helmet", (81, 59, 50))
    st.mat("shadow", (30, 18, 19))
    st.mat("trouser", (51, 35, 34))
    st.mat("trouser_far", (36, 24, 26))
    st.mat("boot", (72, 55, 49))
    st.mat("boot_far", (51, 37, 34))
    st.mat("sole", (32, 21, 23))
    st.mat("glove", (77, 53, 43))
    st.mat("sleeve", (53, 38, 37))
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
    hem=(0.0, 0.0, 0.0),       # 裙甲下沿：(整圈往后拖, 前沿抬, 后沿抬)
    hem_wave=(0.0, 0.0),       # 下摆一圈的波：(幅度, 相位)
    arm_n=None,                # 近手：(手的位置 xyz) —— None = 垂在肩甲下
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

    # ---------------- 手和警棍
    ch = p["chest"]
    for side, hand, sm in ((1, p["arm_f"], "sleeve"), (-1, p["arm_n"], "sleeve")):
        sh = up((0.2, 13.5 * side, 14 + ch))
        st.ball(sh, (8, 6, 7), "plate", n=12)
        st.tube(sh-(0,0,4), sh-(0,0,3), [(0,7.1,5.3),(1,7.6,5.7)], "trim", n=12)
        if hand is None:
            hand = up((-p["feet"][int(side>0)][0]*.55, 17*side, -7))
        hand = np.asarray(hand, float)
        el = ik(sh, hand, 11.4, 11.2, bend=-1)
        el[1] = (sh[1] + hand[1]) / 2 + 0.6 * side
        st.tube(sh, el, [(0, 2.4, 2.4), (1, 2.1, 2.1)], sm)
        st.ball(el, (2.1, 2.1, 2.1), sm)
        st.tube(el, hand, [(0, 3.9, 4.1), (1, 3.0, 3.2)], sm)
        st.ball(hand + (hand - el) / np.linalg.norm(hand - el) * 1.6, (3.5, 3.8, 4.0), "glove")
        if side == -1 and p["baton"] is not None:
            g = hand + (hand - el) / np.linalg.norm(hand - el) * 1.6
            d = rot_y((0, 0, -1), -p["baton"])
            st.tube(g - d * 2.2, g + d * 11.5, [(0, .9, .9), (1, .9, .9)], "baton")
            st.tube(g + d * 10.0, g + d * 12.2, [(0, 1.0, 1.0), (1, 1.0, 1.0)], "baton_cap")

    # 向下叠的三片裙甲，走动时最下面一片摆动得最多。
    for i in range(3):
        center = up((-1 - p["hem"][0] * (1 - i*.4), 0, -12 + 5*i))
        st.tube(center, center+(0,0,9), [(0, 11, 13), (.16, 11, 13), (1, 8, 10)], "plate", n=12)
    st.tube(up((0,0,1)),up((0,0,20+ch)),[(0,9,10),(.58,12,15),(1,8,10)], "plate", n=12)

    yaw, nod = p["head"]
    hc = up((1.5,0,25.0+ch))
    ax = np.array([rot_y(rot_z((1, 0, 0), -yaw), lean + nod), rot_y(rot_z((0, 1, 0), -yaw), lean + nod), rot_y((0, 0, 1), lean + nod)])
    def head(x,y,z):
        return hc + ax[0]*x + ax[1]*y + ax[2]*z
    st.rings([(head(0,0,z),ax[0]*rx,ax[1]*ry) for z,rx,ry in
              [(-10,9,10),(-4,11,12),(3,11,11),(7,8,9),(9,5,6)]], "helmet", n=14)
    st.ball(head(8,-5,-1), (5,7,7), "trim", axes=ax)
    st.ball(head(9,-5,-1), (5,6.6,6.6), "shadow", axes=ax)
    return dict(eye=head(11,-7,-1))
