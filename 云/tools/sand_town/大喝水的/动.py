"""大喝水的动起来：喝（3 秒）、吼（4 秒，后头一秒晃两下停住）。100 毫秒一格。身子的画法全在 画.py，这里只管哪一刻什么样。
  python3 -B 动.py 喝 | 停 | 吼     算这一段的每一格，存到 art/sand_town/大喝水的/动/{段}/（后、身、板 三层，透明底）和 {段}.json
  python3 -B 动.py 拼               放回塌井真画面，出动图、逐格条、4 倍
  python3 -B 动.py 试 段 格 格 …     只看几格"""
import sys, json; from pathlib import Path
sys.dont_write_bytecode = True; sys.path[:0] = [str(Path(__file__).resolve().parent)]
import 画 as D; from 画 import *
动 = 存 / '动'; 数 = dict(喝=30, 停=6, 吼=40)
滑 = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(float(np.clip((x - a) / (b - a), 0, 1)))
def 关(t, *K):      # 关键的几刻，中间平滑着过去。K = (时刻, 值)…
    for (a, x), (b, y) in zip(K, K[1:]):
        if t <= b: return np.asarray(x, float) + (np.asarray(y, float) - np.asarray(x, float)) * 滑(a, b, t)
    return np.asarray(K[-1][1], float)
脸 = lambda v: dict(睁=float(v[0]), 斜=float(v[1]), 下=float(v[2]), 看=(float(v[3]), float(v[4])), 缩=float(v[5]))
包时 = [.05 + .52 * i for i in range(6)]      # 喝：每隔半秒多，管口吞进去一口
走 = 1.05                                       # 一口顺着管子走多久
def 咽(t):
    """每一口到了脖子，前头那瓣先顶一下，再往后传。"""
    o = np.zeros(5)
    for a in 包时:
        for k in range(5): x = t - a - 走 - .09 * k; o[k] += (3.4 - .4 * k) * math.exp(-max(x, 0) / .13) * math.sin(min(max(x, 0) / .07, math.pi / 2)) if x > 0 else 0
    return o
def 喝(t):
    权 = np.zeros((5, 3)); p = t / 2.9
    for k in range(5):      # 从前往后一瓣一瓣鼓；快到顶那一下箍绷住，冲过头一点又弹回来
        x = (p - .04 - .125 * k) / .46; w = 滑(0, 1, x) + (.07 * math.sin(math.pi * min(max((x - .85) / .45, 0), 1))); w = min(w, 1.07); 权[k] = (1 - w, w, 0)
    包 = tuple(((1 - (t - a) / 走) , 4.6 * 滑(0, .12, t - a) * (1 - .5 * 滑(走 - .2, 走, t - a)), 8.5) for a in 包时 if 0 < t - a < 走)
    抖_ = round(math.sin(t * 60)) if t > 2.45 else 0; 吞 = max((滑(0, .10, t - a) * (1 - 滑(.10, .34, t - a)) for a in 包时), default=0)
    移 = np.zeros((7, 2)); 移[4:6, 1] -= 1.6 * 吞; 移[2:4, 1] += 1.2 * 吞
    眨 = max((滑(0, .06, t - a - 走) * (1 - 滑(.10, .30, t - a - 走)) for a in 包时), default=0)
    v = 关(t, (0, (.46, .16, 0, -.35, .95, 1.1)), (.35, (.50, .10, .06, -.75, .75, 1.)), (2.4, (.58, .04, .10, -.85, .60, .95)), (2.9, (.62, -.10, .16, -.95, .30, .85))); v[0] -= .16 * 眨
    return dict(权=权, 包=包, 泄=(), 涨=咽(t), dx=抖_, 脸=脸(v), 网歪=2.2 * math.sin(t * 14) * (.4 + 吞), 糊=.12 + .88 * p ** 1.2, 管移=移, 脸移=(0, -1.2 * 眨), 模='吸', 劲=滑(0, .3, t))
def 停(t):      # 示意，下一轮正经画
    v = 关(t, (0, (.70, -.05, .08, -1., .2, .85)), (.15, (1.10, .02, 0, -1., .12, .72)), (.4, (1.02, .02, 0, -1., .12, .8))); return dict(权=纯('鼓'), 包=(), 泄=(), 涨=(0,) * 5, dx=round(.7 * math.sin(t * 60)), 脸=脸(v), 网歪=1.5 * math.sin(t * 20) * (1 - t), 糊=1., 模='吸', 劲=max(0, 1 - t * 1.6))
def 吼(t):
    权 = np.zeros((5, 3)); 起 = (.62, .46, .20, .26, .34); 塌 = (1.95, 1.50, 1.00, .84, .72); 长_ = (1.05, 1.0, .85, .85, .80)
    憋 = 滑(0, .10, t) * (1 - 滑(.12, .30, t))                       # 吼之前再往里憋一口
    晃 = lambda k: math.exp(-(t - 2.85) * 2.0) * math.sin((t - 2.85 - .03 * k) * 2 * math.pi / .56) if t > 2.85 + .03 * k else 0
    for k in range(5): b = 滑(起[k], 起[k] + .55, t); c = 滑(塌[k], 塌[k] + 长_[k], t); c = c + .17 * 晃(k); 权[k] = (b * c, 1 - b, b * (1 - c))
    权[:, 1] += .06 * 憋; 权[:, 0] -= .06 * 憋; 劲 = 滑(.10, .28, t) * (1 - 滑(1.9, 2.9, t)); 发 = [.16 + .30 * i for i in range(9)]
    包 = tuple((-.04 + (t - a) / .62 * 1.06, (6.0 - .35 * i) * 滑(0, .10, t - a), 8.) for i, a in enumerate(发) if 0 < t - a < .62)
    泄 = tuple(((t - a) / .9 * 1.05, 4.2 - .25 * i, 11) for i, a in enumerate(发) if 0 < t - a < .9)
    颤 = round(1.2 * 劲 * math.sin(t * 57)) if t < 2.6 else 0; 移 = np.zeros((7, 2)); 甩 = 劲 * math.sin(t * 21); 移[2:6, 0] += np.array((1.5, 2.4, 2.8, 1.6)) * 甩; 移[2:4, 1] += 1.5 * 劲 * math.sin(t * 33)
    v = 关(t, (0, (1.02, .02, 0, -1., .12, .8)), (.10, (1.12, .06, 0, -.8, .0, .7)), (.30, (.56, -.36, .38, -.95, .15, .6)), (1.7, (.60, -.34, .34, -.95, .15, .6)), (2.6, (.36, .02, .14, -.7, .5, .9)), (3.1, (.30, .14, .04, -.4, .9, 1.05)), (3.45, (.52, .14, 0, -.4, .9, 1.1)), (3.9, (.46, .16, 0, -.35, .95, 1.1)))
    s_ = 晃(0); return dict(权=权, 包=包, 泄=泄, 涨=(0,) * 5, dx=颤 + round(4.2 * s_), 脸=脸(v), 网歪=9 * 劲 * math.sin(t * 38) + 3 * s_, 糊=max(.12, 1 - 滑(.14, .55, t) * .9), 管移=移 + np.array([(3.4 * s_, 0)] * 5 + [(1.8 * s_, 0), (0, 0)]), 脸歪=4. * s_ + 1.5 * 劲 * math.sin(t * 57), 脸移=(-1.6 * 劲, 0), 模='吐' if t < 2.7 else '停', 劲=劲, 声=劲)
段 = dict(喝=喝, 停=停, 吼=吼)
class 桥板:
    """七块板真的搁在背上：背往上顶就跟着起，背往下塌得比掉得快就腾空，落下来磕两下。绳子拴着，飞不远。"""
    def __init__(o, 坐): o.x = [q[0] for q in 坐]; o.y = [q[1] for q in 坐]; o.a = [q[2] for q in 坐]; o.v = [0.] * 7; o.w = [0.] * 7; o.坐 = 坐; o.响 = []
    def 走(o, 坐, 踢=None, dt=.1, 份=20):
        h = dt / 份; 高 = (16, 15, 26, 18, 16, 14, 12); 踢 = 踢 or {}
        for i in range(7):
            for k in range(份):
                f = (k + 1) / 份; x, y, a = (p + (q - p) * f for p, q in zip(o.坐[i], 坐[i])); vs = (坐[i][1] - o.坐[i][1]) / dt; o.v[i] += 620 * h
                if i in 踢 and k == 0: o.v[i] = min(o.v[i], 0) - 踢[i][0]; o.w[i] = 踢[i][1]
                o.y[i] += o.v[i] * h; 贴着 = o.y[i] >= y
                if 贴着:
                    撞 = o.v[i] - vs; o.y[i] = y; o.v[i] = vs - (.30 * 撞 if 撞 > 45 else 0); o.w[i] = (o.w[i] * -.35 if 撞 > 45 else 0)
                elif o.y[i] < y - 高[i]: o.y[i] = y - 高[i]; o.v[i] = max(o.v[i], vs * .5)      # 绳子绷直了
                o.a[i] += o.w[i] * h; 差 = (a - o.a[i] + math.pi / 2) % math.pi - math.pi / 2; o.a[i] += 差 * min(1, h * (26 if 贴着 else 1.5)); o.x[i] += (x - o.x[i]) * min(1, h * 14)
        o.坐 = 坐; return list(zip(o.x, o.y, o.a))
踢表 = {2: {3: (150, 3.), 4: (120, -2.4), 5: (90, 2.)}, 3: {2: (205, 13.6), 6: (80, -2.)}, 5: {1: (120, -3.2)}, 7: {4: (95, 2.6), 0: (80, 2.)}, 9: {1: (90, 2.4), 3: (80, -2.)}, 12: {5: (70, 2.)}, 14: {0: (70, -2.)}}      # 吼到第几格，哪块板被颠起来：(往上多快, 转多快)。第三块颠得最高，在天上翻一个身再掉回去
def 算(名, 只=None):
    f = 段[名]; 板 = None; out = []
    for i in range(数[名]):
        p = f(i / 10); o = 身子(p); 线 = 背线(o); 坐 = 板坐(p['权'], 线)
        if 板 is None: 板 = 桥板(坐); 位 = 坐
        else: 位 = 板.走(坐, 踢表.get(i) if 名 == '吼' else None)
        if 只 is not None and i not in 只: continue
        后, 前 = 板们(位, 线, p['权']); 影 = shift(前[..., 3] > 0, 1, 2, False) & ~(前[..., 3] > 0) & (o[..., 3] > 220); o[影, :3] = (o[影, :3] * .62 + np.array((34, 14, 20)) * .38).astype(np.uint8); out.append((i, p, 后, o, 前, 位, 线))
    return out
def 喷t(o, 镜, t):
    """示意：吼的时候从滤网底下崩出来的草、泥、水。游戏里归代码画。"""
    r_ = np.random.default_rng(8); z = np.array(o); C = [(92, 56, 40), (118, 76, 50), (74, 44, 36), (104, 98, 56), (236, 200, 160)]
    for i in range(420):
        生 = .16 + 2.3 * r_.uniform(0, 1) ** 1.4; 边_ = -1 if i % 4 else 1; vx = 边_ * r_.uniform(50, 230) * (1 if 边_ < 0 else .4); vy = -r_.uniform(30, 230); x0 = 4500 + 边_ * r_.uniform(3, 13); 长_ = r_.integers(1, 5); q = t - 生
        if not 0 <= q < .75: continue
        x = x0 + vx * q; y = -1468 + vy * q + 420 * q * q; c = C[min(i % 9 // 2, 4)]; u = np.array((vx, vy + 840 * q)); u = u / np.hypot(*u); 厚 = 2 if i % 9 < 4 and q < .28 else 1
        for j in range(长_ if q < .3 else 1):
            a, b = x - u[0] * j, y - u[1] * j; X_, Y_ = int(a - 镜[0]), int(b - 镜[1])
            if b > float(踏(a)) - 1 or not (0 <= X_ < z.shape[1] - 2 and 0 <= Y_ < z.shape[0] - 2): continue
            z[Y_:Y_ + 厚, X_:X_ + 厚, :3] = c
    return Image.fromarray(z)
def 景(名, i, 后, 身, 前, 镜=(4380, -1662)):
    p = 段[名](i / 10); t = i / 10 + dict(喝=0, 停=3, 吼=0)[名]; o = 台(镜, (后, 身, 前), t, p['模'], p['劲']); return (喷t(o, 镜, i / 10) if 名 == '吼' else o).convert('RGB')
def 存段(名):
    d = 动 / 名; d.mkdir(parents=True, exist_ok=True); [f.unlink() for f in d.glob('*.png')]; J = []
    for i, p, 后, 身, 前, 位, 线 in 算(名):
        for n, a in (('后', 后), ('身', 身), ('板', 前)): Image.fromarray(a).save(d / f'{n}_{i:02d}.png')
        J.append(dict(格=i, 板=[[round(x, 1), round(y, 1), round(math.degrees(a), 1)] for x, y, a in 位], 背=[round(线(x), 1) for x in range(4530, 4711, 20)]))
    (动 / f'{名}.json').write_text(json.dumps(dict(说明='镇坐标。板：七块板的中心 x、y、斜几度。背：x 从 4530 起每 20 像素，背有多高', 左上=[X0, Y0], 毫秒=100, 格=J), ensure_ascii=False))
def 读段(名): return [tuple(np.array(Image.open(动 / 名 / f'{n}_{i:02d}.png')) for n in ('后', '身', '板')) for i in range(数[名])]
def 动图(L, f, k=2):
    """几格一张共用的色板，不抖色。"""
    L = [倍(a, k) for a in L]; 小图 = Image.new('RGB', (480, 270 * min(len(L), 12))); [小图.paste(L[int(i * len(L) / min(len(L), 12))].resize((480, 270), 0), (0, i * 270)) for i in range(min(len(L), 12))]; [小图.paste(L[int(i * len(L) / min(len(L), 12))].crop((300, 200, 460, 300)).resize((240, 270), 0), (240, i * 270)) for i in range(0, min(len(L), 12), 2)]; 板_ = 小图.quantize(255, Image.Quantize.MEDIANCUT, dither=0); Q = [a.quantize(palette=板_, dither=0) for a in L]; Q[0].save(f, save_all=True, append_images=Q[1:], duration=100, loop=0, disposal=1)
def 拼():
    景_ = {n: [景(n, i, *q) for i, q in enumerate(读段(n))] for n in 数}; 底 = (247, 232, 212)
    动图(景_['喝'], 动 / '1_喝_2倍.gif'); 动图(景_['吼'], 动 / '2_吼_2倍.gif'); 动图(景_['喝'] + 景_['停'] + 景_['吼'], 动 / '3_连着_喝停吼_2倍.gif')
    for n, 名 in (('喝', '4_喝_逐格.png'), ('吼', '5_吼_逐格.png')):
        L = 景_[n][::2]; 列 = 5; o = Image.new('RGB', (列 * 304 - 4, (len(L) + 列 - 1) // 列 * 204 - 4), 底); [o.paste(a.crop((60, 40, 360, 240)), (i % 列 * 304, i // 列 * 204)) for i, a in enumerate(L)]; o.save(动 / 名)
    挑 = [('喝', 11), ('喝', 17), ('吼', 6), ('吼', 13)]; o = Image.new('RGB', (2 * 1204 - 4, 2 * 804 - 4), 底); [o.paste(倍(景_[n][i].crop((60, 40, 360, 240)), 4), (j % 2 * 1204, j // 2 * 804)) for j, (n, i) in enumerate(挑)]; o.save(动 / '6_挑四格_4倍.png')
if __name__ == '__main__':
    k = sys.argv[1]
    if k in 段: 存段(k)
    if k == '拼': 拼()
    if k == '试':
        L = [景(sys.argv[2], q[0], *q[2:5]) for q in 算(sys.argv[2], set(map(int, sys.argv[3:])))]; n = len(L); 列 = 3; o = Image.new('RGB', (列 * 604, (n + 列 - 1) // 列 * 404)); [o.paste(倍(a.crop((60, 40, 360, 240)), 2), (i % 列 * 604, i // 列 * 404)) for i, a in enumerate(L)]; o.save(试 / f'试_{sys.argv[2]}.png')
