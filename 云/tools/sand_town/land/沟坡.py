"""桥底沟左边那道坡脚（陶瓦镇/sand_zhenxi/cliff，镇 -460～-332、y 402～552）。原来是几块平色拼的大石头，坡的边一刀斜到底，桥柱停在石头前面，不知道踩着什么。
坡的边是 main 剪出来的，剪影不能动，所以在它后头这层补：土坡往外溜出来一条，边上有凸有凹；石头半埋在坡上，大小不一；桥柱底下垫两块石头，柱脚的土踩实了。在 沟崖.py 之后跑。"""
from 埋物 import *; import shutil, 崖石, 土层, 桥石; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/逆光/陶瓦镇/sand_zhenxi/cliff.png'; O = CL / '云/art/sand_town/地面_新/打磨前/沟坡/sand_zhenxi/cliff.png'; x0, y0, x1, y1 = -470, 398, -320, 556
def lab_(P): return KG.rgb2lab(P.a[..., :3])
def 上色(B, q, l, a, b): B.a[q, :3] = KG.lab2rgb(np.stack([np.broadcast_to(v, B.X.shape) for v in (np.round(np.asarray(l) / .0125) * .0125, a, b)], -1)[q])
def 画():
    if not O.exists(): O.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(F, O)
    A = np.array(Image.open(O).convert('RGBA')); s = np.s_[y0:y1, x0 + 1960:x1 + 1960]; B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = A[s]; X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; 原 = B.a.copy()
    坡 = -460 + (Y - 402) * .662; d = X - 坡; m = ok & (X < np.interp(Y, [402, 425, 470, 500, 520, 552], [-381, -376, -374, -361, -342, -333])) & (Y > 405) & (Y < 551)
    土层.沟.setdefault('干', ()); 崖石.rocks(B, m, .372 - .06 * np.exp(-np.maximum(Y - 403, 0) / 10.) - .035 * np.exp(-np.maximum(d, 0) / 26.) + 桥石.大面(X + 7900, Y + 780, *土层.错(X, Y), 1) * .5, (), .8, .040, 土='干')
    q = lab_(B)[m]; q[:, 1:] += (np.array([.050, .036]) - q[:, 1:]) * .5; B.a[m, :3] = KG.lab2rgb(q)
    # 坡上溜下来的土：一截鼓一截缩，越往底下堆得越宽
    行 = np.floor((Y + 2 * wave(X, 19, 7001)) / 7.); 宽 = np.interp(Y, [402, 440, 490, 530, 551], [5, 8, 11, 22, 34]) * (.55 + .8 * cellrand(行, 0 * 行, 7002)) + 1.5 * wave(Y, 9, 7003) + 1.2 * bn(X, Y, 5, 5, 7004); 溜 = m & (d < 宽); 崖石.调(B, m & ~溜 & (d < 宽 + 5), -.030)
    上色(B, 溜, .258 + .028 * (宽 - d < 2.4) - .012 * (d < 4) + .014 * (bn(X, Y, 17, 7, 7005) > .15) - .012 * (bn(X, Y, 9, 5, 7006) > .35), .050, .034)
    # 半埋的石头：三大几小，都让土压着脚
    for x, y, w, h, sd, l, f in ((-427, 449, 21, 14, 7011, .315, 1), (-405, 466, 12, 8, 7012, .30, -1), (-376, 512, 19, 14, 7013, .325, 1), (-353, 551, 25, 17, 7014, .33, -1), (-337, 551, 10, 7, 7015, .345, 1), (-367, 539, 11, 8, 7016, .30, 1), (-441, 424, 9, 6, 7017, .30, 1)):
        崖石.块(B, m, x, y, w, h, sd, l, .52, None, f); z = m & (np.abs(X - x) < w * .5) & (Y > y - h * .28 + 1.6 * bn(X, Y, 7, 5, sd)) & (Y <= y); 上色(B, z, .262 + .018 * (Y < y - h * .14), .050, .034)
    # 桥柱踩着的两块石头：上头磨平了，一块垫斜了；柱脚周围一圈踩实的土
    for a, b, t, u, l, sd in ((-399, -383, 511, 519, .395, 7021), (-384, -370, 512.5, 519.5, .36, 7022)):
        z = m & (X >= a) & (X < b) & (Y >= t + .6 * wave(X, 9, sd) + 1.4 * (np.abs(X - (a + b) / 2) > (b - a) / 2 - 1.5)) & (Y < u - 1.5 * (np.abs(X - (a + b) / 2) > (b - a) / 2 - 2)); 崖石.调(B, m & ~z & (np.roll(z, 2, 0) | np.roll(z, 2, 1)), -.035); 上色(B, z, l + .040 * (Y < t + 1.6) - .045 * (Y > u - 2.6) - .02 * (X > b - 3) + .012 * (bn(X, Y, 6, 4, sd + 1) > .2), .040, .040)
    土层.草根(B, m, ((-344, 530, 4, 7031),), lambda x, y: y)
    assert (B.a[..., 3] == 原[..., 3]).all(); print('沟坡', int((B.a != 原).any(-1).sum())); A[s] = B.a; Image.fromarray(A).save(F)
if __name__ == '__main__': 画()
