"""集市两头，河床和岸上台阶相接的地方（逆光/集市 的 main：东头 sand_ji_x4 块内 x=520，西头 sand_ji_x2 块内 x=130）。
原来沙和土到这儿被一刀竖切，那边直接是岸。现在岸壁的脚斜着伸到河床底下，沙和土一层层搭上去、越搭越薄；挨着的地方有掉下来埋了半截的石头。
走线、台阶、栏石、沙面那条亮边不动，轮廓不变。从 地面_新/打磨前/岸脚/ 的原样重画。"""
from 埋物 import *; import shutil, 崖石; from pathlib import Path
from 沟土 import 土
CL = Path(__file__).resolve().parents[4]; G = CL / '云/art/sand_town/逆光/集市'; O = CL / '云/art/sand_town/地面_新/打磨前/岸脚'
def 原图(k):
    o = O / k / 'main.png'
    if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(G / k / 'main.png', o)
    return np.array(Image.open(o).convert('RGBA'))
def 画(段, a, 级y, 级x, 坎表, 石表, 号):
    """段：左边河床、右边岸、界在 X=520 的一块（西头翻过来给）。a 是像素，x0=340 y0=500。"""
    x0, y0 = 340, 500; h, w = a.shape[:2]; B = Board(x0, y0, w, h); B.a[...] = a; 原 = B.a.copy(); X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; lab = KG.rgb2lab(B.a[..., :3]); l0 = lab[..., 0]
    # 岸脚的面：从台阶脚下往左下斜出去，一阶一阶
    级 = np.interp(Y, 级y, 级x); 面 = 级 + 2.2 * wave(Y, 13, 8701 + 号) + 1.4 * wave(Y, 5.3, 8702 + 号)
    缘 = 520 + np.clip(14 + 16 * wave(Y, 5, 8711 + 号) + 9 * bn(X, Y, 11, 3, 8712 + 号), 0, 34) * (Y > 562); 脚 = ok & (X >= 面) & (X < 缘) & (Y > 529); 右 = ok & (X >= 520) & (Y > 552)
    底 = np.median(lab[(X > 524) & (X < 560) & (Y > 575) & (Y < 600)], 0); dv, dh = 土(X + 700, Y)
    # 右边岸上的层理接着往里走：从岸上隔一段平移过来，离界越远越往下斜
    mx = np.clip((X + 128 + 9 * wave(Y, 9, 8708 + 号)).astype(int) - x0, 0, w - 1); my = np.clip((Y - y0 - np.round((520 - X) * .10)).astype(int), 0, h - 1); q = lab[my, mx]; 可 = (原[my, mx, 3] > 0) & (np.abs(q[..., 0] - 底[0]) < .06) & (Y - (520 - X) * .10 > 566)
    q = np.where(可[..., None], q, 底 + np.stack([dv * 1.2, 0 * dv, 0 * dv], -1)); 坎 = np.zeros(X.shape)      # 近界上头几格没有可照的，按土层补
    for yy in 坎表:
        t = Y - (yy + .10 * (520 - X) + 1.6 * wave(X, 17, yy) + .8 * wave(X, 6, yy + 1)); 有 = (X < 548 + 9 * wave(Y, 7, yy)) & (Y > 552); 坎 += 有 * (-.040 * ((t >= 0) & (t < 1.6 + 1.4 * bn(X, Y, 13, 5, int(yy)))) + .020 * ((t < 0) & (t > -1.7) & (bn(X, Y, 11, 5, int(yy) + 3) > -.15)) - .014 * ((t >= 1.6) & (t < 6 + 3 * bn(X, Y, 11, 7, int(yy) + 6))))
    q = q + np.stack([坎 - .016 * (X < 面 + 6 + 3 * bn(X, Y, 9, 9, 8703 + 号)) + .036 * ((X < 面 + 1.5) & (bn(X * 0, Y, 11, 7, 8704 + 号) > -.1) & (Y < 600)), 0 * X, 0 * X], -1); B.a[脚, :3] = KG.lab2rgb(q[脚])
    岸 = 右 & (坎 != 0) & (np.abs(l0 - 底[0]) < .05); p = lab.copy(); p[..., 0] += 坎; B.a[岸, :3] = KG.lab2rgb(p[岸])
    边 = ok & (X >= 520) & (X < 528) & (Y > 544) & (Y < 562) & (l0 < 底[0] - .03) & (X < 520 + 8 * bn(X * 0, Y, 5, 5, 8707 + 号) + 4); B.a[边, :3] = KG.lab2rgb(np.broadcast_to(底 - [.018, 0, 0], X.shape + (3,))[边])
    # 河床的土挨着岸：压暗一线，底下几层跟着往上翘
    离 = 面 - X; 影 = ok & (离 > 0) & (离 < 3.5 + 2 * bn(X, Y, 9, 7, 8706 + 号)) & (Y > 545); 崖石.调(B, 影, -.022)
    土m = ok & (离 > 0) & (离 < 62) & (Y > 572) & (Y < 900); 升 = np.round(15 * np.clip(1 - 离 / 62, 0, 1) ** 2).astype(int); src = 原[np.clip((Y - y0).astype(int) + 升, 0, h - 1), (X - x0).astype(int)]; z = 土m & ~影 & (src[..., 3] > 0); B.a[z] = src[z]
    # 埋了半截的落石
    for i, (x, y, r) in enumerate(石表):
        rr = np.random.default_rng(8710 + 号 + i); th = np.sort(rr.uniform(0, 2 * np.pi, 7) * .25 + np.arange(7) * 2 * np.pi / 7); pts = [(x + r * 1.35 * np.cos(t) * rr.uniform(.8, 1.1), y + r * .78 * np.sin(t) * rr.uniform(.8, 1.1)) for t in th]
        im = Image.new('L', (w, h)); from PIL import ImageDraw; ImageDraw.Draw(im).polygon([(a - x0, b - y0) for a, b in pts], fill=255); m = (np.array(im) > 0) & ok; 上 = (Y - y) + .45 * (X - x) * (1 if i % 2 else -1); g = np.zeros(X.shape + (3,)) + 底; g[..., 0] += np.where(上 < -r * .28, .050, np.where(上 < r * .25, .016, -.030)) + .010 * (bn(X, Y, 5, 5, 8720 + 号 + i) > .25); g[..., 1] -= .004; B.a[m, :3] = KG.lab2rgb(g[m]); 下 = np.roll(m, 1, 0) & ~m & ok; 崖石.调(B, 下, -.035)
    if 段 == '西':      # 最后一块栏石原来被切掉了尖，补上，底下压一道影
        尖 = ok & (X < 520) & (X > 520 - 6.5 * np.clip(1 - np.abs(Y - 549.5) / 8.5, 0, 1) - .5) & (Y > 541) & (Y < 558); c = lab[548 - y0, 521 - x0]; g = np.zeros(X.shape + (3,)) + c; g[..., 0] += .022 * (Y < 546) - .030 * (Y > 552) - .012 * (X < 516); 影 = ok & ~尖 & (np.roll(尖, 2, 0) | np.roll(尖, 4, 0) | (X >= 511) & (X < 522) & (Y > 556) & (Y < 561 - (520 - X) * .3)) & (np.abs(l0 - 底[0]) < .2) & (Y > 548); 崖石.调(B, 影, -.040); B.a[尖, :3] = KG.lab2rgb(g[尖])
    assert (B.a[..., 3] == 原[..., 3]).all() and (B.a[:26] == 原[:26]).all(); print(段, int((B.a != 原).any(-1).sum())); return B.a
def main():
    A = 原图('sand_ji_x4'); A[500:928, 340:800] = 画('东', A[500:928, 340:800], [528, 540, 543, 560, 564, 585, 590, 612, 618, 650, 660, 928], [520, 517, 509, 503, 490, 481, 465, 456, 436, 424, 404, 300], (556, 571, 598, 625), ((497, 578, 9), (478, 588, 6), (508, 562, 5), (456, 616, 8)), 0); Image.fromarray(A).save(G / 'sand_ji_x4/main.png')
    a, b = 原图('sand_ji_x1'), 原图('sand_ji_x2'); W = np.concatenate([a, b], 1); s = np.s_[500:928, 1279:1739]      # 西头：两块拼起来，左右翻过来画，再翻回去
    W[s] = 画('西', W[s][:, ::-1], [530, 536, 548, 552, 570, 574, 581, 600, 606, 633, 640, 928], [520, 513, 508, 492, 488, 474, 470, 463, 447, 440, 419, 330], (565, 584, 611, 632), ((500, 566, 7), (463, 610, 10), (483, 592, 5)), 100)[:, ::-1]; Image.fromarray(W[:, :1430]).save(G / 'sand_ji_x1/main.png'); Image.fromarray(W[:, 1430:]).save(G / 'sand_ji_x2/main.png')
if __name__ == '__main__': main()
