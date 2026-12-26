"""巡警的动作：每个动作 = 一串姿势数（cop.DEFAULT 里那些）。
走路按真的步子算：支撑脚贴着地往后匀速走（所以不滑步），摆动脚抬起来往前送；披肩下摆比身子晚一点。"""
import math

TAU = math.tau


def stand():
    return [dict()]


def idle(n=16):
    """站岗：呼吸（肩和披肩一起起伏），下摆跟着晚半拍晃，中间往镜头这边扫一眼"""
    out = []
    for i in range(n):
        t = i / n
        br = 0.5 - 0.5 * math.cos(TAU * t)
        look = max(0.0, math.sin(TAU * (t - 0.35) * 1.0)) ** 0.6 if 0.35 < t < 0.85 else 0.0
        out.append(dict(chest=0.9 * br, hem=(0.35 * math.sin(TAU * (t - 0.2)), 0, 0.5 * (0.5 - 0.5 * math.cos(TAU * (t - 0.18)))),
                        head=(26 * look, -2 * br), lean=2.0 - 0.6 * br))
    return out


def walk(n=8, step=2.6, stance=0.62, lift=3.4):
    """一圈 n 帧、每帧身子往前 step 格。stance = 一只脚一圈里有多少时间在地上"""
    a = step * n * stance / 2          # 支撑脚从身前 a 走到身后 a
    out = []

    def foot(ph):
        ph %= 1.0
        if ph < stance:                # 在地上
            k = ph / stance
            x = a - 2 * a * k
            pitch = -14 * max(0, 1 - k * 5) + 16 * max(0, (k - 0.78) / 0.22)   # 脚跟先着地，离地前脚跟先抬
            return (x, 0.9 * max(0, (k - 0.78) / 0.22), pitch)
        k = (ph - stance) / (1 - stance)
        e = 0.5 - 0.5 * math.cos(math.pi * k)
        x = -a + 2 * a * e
        return (x, 0.9 + lift * math.sin(math.pi * k) ** 0.9 * (1 - 0.25 * k), 24 * (1 - k) ** 1.5 - 14 * k ** 2)

    for i in range(n):
        t = i / n
        bob = -0.55 * math.cos(2 * TAU * (t - 0.06)) - 0.35      # 双脚着地时最低
        sway = math.sin(TAU * (t - 0.14))                        # 下摆晚一点
        out.append(dict(
            hip=(0.4, bob), lean=3.0 + 0.8 * math.cos(2 * TAU * t),
            feet=(foot(t), foot(t + 0.5)),
            head=(0.0, 1.0 + 1.2 * math.cos(2 * TAU * (t - 0.1))),
            chest=0.0,
            hem=(1.1 + 0.5 * math.cos(2 * TAU * (t - 0.2)), 0.9 * max(0, sway) + 0.2, 0.9 * max(0, -sway) + 0.9 + 0.6 * math.cos(2 * TAU * (t - 0.22))),
            hem_wave=(0.45, TAU * t * 2),
        ))
    return out


ANIMS = {"stand": stand, "idle": idle, "walk": walk}
