"""拉坯：转盘上那坨泥怎么动。只有数，不画；以后照抄成 gd。python3 -B 拉坯_泥.py = 让反应快慢不同的假人各拉五十只，看拉成什么样。
a = 上头歪出去几成（-1～1，右为正），v = 歪得多快。手往哪边推就往哪边加劲；泥自己会越歪越快，所以扶过了头要再扶回来。
三截：一截慢慢倒，一截两下一停，最后一截又快又没准。转盘自己会慢下来，停了就算做完，歪的也收。"""
import math, random
截 = [dict(g=1.3, P=3.6, c=2.2, 长=6.5, 高=20), dict(g=2.3, P=5.4, c=2.5, 长=7.5, 高=30), dict(g=3.7, P=8.6, c=2.4, 长=8.5, 高=41)]
软 = .6                                                                          # 学会以后每塌一回，泥就乖这么多：手慢的也拉得成，只是歪
退, 印 = 4.8, 4.                                                                    # 塌一回多给几秒；塌过的那下在身上留多歪
ROW, SOFT = 44, 17                                                                # 最多多高；最上头这么多格是软的
class 泥:
    def __init__(s, seed=1, taught=False):
        s.r = random.Random(seed); s.a = s.v = 0.; s.k = 0; s.t = s.all = 0.; s.H = 11.; s.q = 0.; s.set = [0.] * ROW; s.o = [0.] * ROW; s.ov = [0.] * ROW; s.dent = [0.] * ROW; s.rot = 0.; s.w = 0.; s.hand = .4; s.push = 0
        s.state = "拉"; s.st = 0.; s.taught = taught; s.falls = 0; s.fat = 0.; s.fv = 0.; s.kicks = s.谱(0); s.help = 0.; s.top = 0; s.ease = 1.
    def 谱(s, k):
        """这一截里泥什么时候往哪边倒：[第几秒, 往哪边, 多大劲, 推多久]"""
        r = s.r; o = []
        if k == 0: d = 1; t = .7
        elif k == 1: d = r.choice((-1, 1)); t = .6
        else: d = r.choice((-1, 1)); t = .4
        while t < 截[k]["长"] - .4:
            if k == 0: o.append((t, d, 1.5, .9)); t += 2.1; d = -d                          # 慢慢歪，歪完等你
            elif k == 1: o += [(t, d, 3.9, .24), (t + .62, -d, 4.4, .24)]; t += 2.0; d = d if r.random() < .5 else -d      # 左一下右一下，停
            else: o.append((t, d, 6.6 + 2.8 * r.random(), .16)); t += .44 + .34 * r.random(); d = -d if r.random() < .68 else d
        return o
    def step(s, push, dt=1 / 60):
        s.push = push if s.state == "拉" else 0; s.all += dt; s.st += dt; q = 截[min(s.k, 2)]; going = s.state in ("拉", "塌", "托"); s.w += ((1.7 if going else 0.) - s.w) * (1 - math.exp(-dt * (2.2 if going else 1.6))); s.rot += s.w * dt
        if s.state == "拉":
            s.t += dt; F = sum(d * f for t, d, f, n in s.kicks if t <= s.t < t + n); s.v += (q["g"] * s.ease * s.a - q["c"] * s.v + q["P"] * (.35 + .65 * s.ease) * push + F * s.ease) * dt; s.a += s.v * dt; calm = max(0., 1 - abs(s.a) / .75)
            低 = 11. if s.k == 0 else 截[s.k - 1]["高"]; s.H = min(q["高"], s.H + (q["高"] - 低) / (q["长"] * .5) * calm * dt)
            s.hand += (min(.8, .3 + .5 * ((s.all * .45) % 1)) - s.hand) * dt * 5
            if push: i = int(s.hand * s.H); [s.dent.__setitem__(j, max(-1.6, s.dent[j] - .9 * dt * math.exp(-((j - i) / 2.2) ** 2))) for j in range(max(0, i - 5), min(ROW, i + 6))]
            if abs(s.a) >= 1: s.塌()
            elif s.t >= q["长"]:
                s.k += 1; s.t = 0.; s.top = s.k; s.taught = True
                if s.k == 3 or s.H < q["高"] - 3.5: s.收()                                       # 这一截没长够：就停在这儿，碗也是一只
                else: s.kicks = s.谱(s.k)
        elif s.state == "塌":
            if s.falls >= 5: s.收()                                                        # 怎么都扶不住：就这么一坨，也收
            elif s.st > .75: s.go("托" if not s.taught else "拉")
        elif s.state == "托":                                                            # 满姨的手从右边伸过来，托着往左
            u = s.st; s.help = 1. if .5 < u < 2.6 else 0.
            if u > .62: s.a += (0 - s.a) * (1 - math.exp(-dt * 5)); s.H += (13 - s.H) * (1 - math.exp(-dt * 3))
            if u > 2.6: s.taught = True; s.k = 0; s.t = 0.; s.v = 0.; s.kicks = [(.5, 1, 1.5, .9)] + [(t + .9, d, f, n) for t, d, f, n in s.谱(0)[1:]]; s.go("拉")
        s.摆(dt)
    def 歇(s, dt=1 / 60, 要=0.):
        """她走开了：没人扶，转盘自己慢慢停，泥软下来一点，歪着留在盘上。回来接着 step"""
        s.push = 0; s.w += (要 - s.w) * (1 - math.exp(-dt * (3 if 要 else .9))); s.w = 0. if not 要 and s.w < .02 else s.w; s.rot += s.w * dt; s.v = 0.; s.a += (max(-.3, min(.3, s.a)) - s.a) * (1 - math.exp(-dt * 2)); s.摆(dt)
    def go(s, n): s.state = n; s.st = 0.
    def 塌(s):
        d = 1 if s.a > 0 else -1; s.falls += 1; s.ease *= 软 if s.taught else 1; s.go("塌"); s.v = 0.; s.a = .92 * d if not s.taught else .45 * d; s.H = max(9.5, s.H - (9 if s.taught else 20)); s.fv = 26.; s.t = max(0., s.t - 退)
        for i in range(ROW): s.set[i] = s.set[i] * .7 + d * 印 * min(1, i / 12)
    def 收(s): s.go("收"); s.push = 0; [s.set.__setitem__(i, s.set[i] + s.o[i] * .55) for i in range(ROW)]; s.a *= .2; s.v = 0.
    def 摆(s, dt):
        """每一层慢半拍跟着上一层，甩过头再晃回来；软的那截会记住自己歪过，往下的已经硬了"""
        h = s.H; s.q = max(0., (h - 11) / 9 if h < 20 else 1 + (h - 20) / 10 if h < 30 else 2 + (h - 30) / 11)      # 长成什么样只看多高：坨、杯、碗、罐
        lo = max(0., s.H - SOFT)
        for i in range(ROW):
            u = min(1., max(0., (i - lo) / min(SOFT, s.H))) if i <= s.H + 1 else 1.; w = 19 - 8 * u; s.ov[i] += ((s.a * 10.5 * u ** 1.4 - s.o[i]) * w * w - .5 * w * s.ov[i]) * dt; s.o[i] += s.ov[i] * dt
            if s.state in ("拉", "托") and i <= s.H + 1: s.set[i] += (s.a * 9 * u - s.set[i]) * dt * (.8 * u if u > 0 else 0)
        s.fv += (-160 * s.fat - 9 * s.fv) * dt; s.fat += s.fv * dt                                # 塌下来胖一圈，颤几下
    def 名(s): bend = max(abs(v) for v in s.set[:int(s.H)]); return ("罐" if s.H > 36 else "碗" if s.H > 23 else "碟") + ("歪" if bend > 3.4 else "")
class 人:
    """假人：看见歪了，过 delay 秒才动手；扶到差不多松开。每次按最少 .07 秒"""
    def __init__(s, delay, seed=0, wrong=True): s.d = delay; s.q = []; s.now = 0; s.held = 0.; s.wrong = wrong; s.r = random.Random(seed)
    def key(s, m, dt=1 / 60):
        s.q.append((m.a, m.v)); a, v = s.q[max(0, len(s.q) - 1 - int(s.d / dt))]; s.held += dt; p = a + .24 * v
        if s.wrong and not m.taught: return 1 if a > .13 else 0                               # 头一回：泥往右歪，跟着往右按
        want = -1 if p > .17 else 1 if p < -.17 else 0
        if want != s.now and s.held > .07: s.now = want; s.held = 0.
        return s.now
if __name__ == "__main__":
    from collections import Counter
    for d in (.12, .18, .24, .30, .36, 9):
        c = Counter(); f = T = 0; hot = [0, 0, 0]; per = []
        for i in range(50):
            m = 泥(i); p = 人(d, i); n = [0, 0, 0]; 前 = 0
            while m.state != "收" and m.all < 60:
                k = p.key(m) if d < 9 else 0; m.step(k); n[min(m.k, 2)] += k != 前 and k != 0; 前 = k
            c[m.名()] += 1; f += m.falls; T += m.all; hot = [x + y for x, y in zip(hot, n)]
        print(f"反应 {d:.2f} 秒：", dict(c), f"平均塌 {f/50:.1f} 次，{T/50:.0f} 秒，三截各按", [round(x / 50, 1) for x in hot])
