"""赶集路尽头滚过去的一阵沙。换天、换远处的小集市和河谷都躲在它后头。python3 -B 近沙.py [出到哪个文件夹]
它从右边滚进来、从左边滚出去，高矮一直不变（以前是从地底下往上冒，走几步就升满一屏，像突然冒出来的）：先跑过去几缕贴地的，再是沙头，当中一段盖满一屏，最后是散开的尾巴。
横着走 1.7：它自己在跑，不是立在那儿的东西，所以不跟远坡、近坡比快慢；她往回走它就退回去。竖着跟地平线一样走 .06。左右两边都空着，图边进了画面也看不出来。
镜头 4460 贴地的先进画面，4655 沙头，4940 正好盖满（换景），5148 以前左边不能露（河谷那张的左边还在画面里），5410 走光。
身子的花纹取自沙墙下半截，左右翻过来。重跑过 天.py 要接着跑这个。"""
from 天 import *; from 底子 import shift, noise; from PIL import ImageDraw
W_, H_, 速, 起, 高 = 1140, 340, 1.7, 4737, 4; 头 = 140          # 头：最左边留给先跑出来的那几缕
路 = [(168, 352), (184, 300), (188, 262), (184, 226), (188, 190), (212, 140), (248, 92), (290, 54), (350, 30), (440, 18), (540, 20), (620, 34), (690, 62), (742, 112), (786, 160), (830, 200), (880, 234), (920, 270), (944, 310), (952, 352)]          # 沙的外沿：左脚 → 沙头 → 顶 → 尾巴 → 右脚
def 近沙():
    W_ = 1140 - 头
    源 = np.array(Image.open(D / '沙墙.png').convert('RGBA'))[:, ::-1]; 源 = np.concatenate([源, 源[:, ::-1]], 1)[:, :W_]; 身 = 源[216:216 + H_]; 换布(W_, H_); X = N.XX; Y = N.YY + UP; r = np.random.RandomState(81)
    P = np.array([(x, y) for x, y in 路], float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s_ = np.arange(0, t[-1], 1.); L = np.stack([curve(s_, list(zip(t, P[:, k]))) if 0 else np.interp(s_, t, P[:, k]) for k in (0, 1)], 1)
    for k in (0, 1): L[:, k] = np.convolve(np.pad(L[:, k], 24, 'edge'), np.ones(49) / 49, 'valid')
    T = np.gradient(L, axis=0); T /= np.hypot(*T.T)[:, None]; 里 = np.stack([-T[:, 1], T[:, 0]], 1)          # 往沙里头指
    im = Image.new('1', (W_, H_)); ImageDraw.Draw(im).polygon([tuple(q) for q in L], fill=1); 内 = np.array(im); 深 = 内.astype(float)
    a_ = 内.copy()
    for _ in range(90): a_ = a_ & shift(a_, 1, 0, True) & shift(a_, -1, 0, True) & shift(a_, 0, 1, True) & shift(a_, 0, -1, True); 深 += a_
    p = np.asarray(沙暗)[:, :3]; k = (身[..., None, :3].astype(int) == p[None, None]).all(-1); i = np.where(k.any(-1), k.argmax(-1), 8).astype(float); 罩 = 深 > 9
    沿顶 = np.interp(X[0], [760, 1000], [120, 262])[None]; i += 1.1 * np.exp(-深 / 50) - .9 * np.clip((Y - 230) / 80, 0, 1)
    for a, b_, q in ((72, 18, -1.6), (40, 14, -.9)): e = 深 - a - 40 * (斜(150, 50, 40 + a, -.05, 2, W_, H_) - .5); i += np.where(e > 0, q * np.exp(-e / b_), 0)
    for n, (d, R0, R1, 几) in enumerate(((64, 34, 58, 26), (36, 24, 48, 34), (13, 15, 40, 40), (3, 8, 21, 34))):          # 一团一团往外翻，外头的压着里头的；上头亮，肚子暗。尾巴上的扁、小、少
        for s in np.sort(r.uniform(20, len(L) - 20, 几))[::-1]:
            (x, y), (nx, ny) = L[int(s)], 里[int(s)]; 后 = np.clip((x - 660) / 200, 0, 1)
            if r.uniform() < 后 * .55: continue
            R = r.uniform(R0, R1) * (1 - .5 * 后) * (.7 if y > 250 else 1); m = d + R * r.uniform(.25, .6); cx, cy = x + nx * m, y + ny * m; 扁 = 1.2 + .7 * abs(ny) + 1.3 * 后
            e = ((X - cx) / (R * 扁)) ** 2 + ((Y - cy) / R) ** 2 + (fbm(W_, H_, 17, 13, 700 + n * 60 + int(s) % 59, 3) - .5) * .85; z = e < 1; u = ((Y - cy) + .30 * (X - cx) / 扁) / R; 边 = np.clip((1 - e) / .35, 0, 1)
            影 = shift(z, int(R * .22), int(R * .30), False) & ~z; i = np.where(影, i - (1.5 if R > 18 else .8), i); i = np.where(z, i + 边 * (.30 * i + .70 * (9.4 + .5 * n - 3.6 * u) - i), i); 罩 |= z
    丝 = .62 * 斜(120, 5, 92, .012, 2, W_, H_) + .38 * 斜(46, 3.2, 93, .012, 2, W_, H_); 地 = np.clip((Y - 226 - 10 * np.clip((150 - X) / 150, 0, 1)) / 14, 0, 1)
    细 = .5 * 斜(150, 2.4, 95, .010, 1, W_, H_) + .5 * noise(W_, H_, 60, 4, 96); 密 = .27 + .07 * np.clip((X - 6) / 180, 0, 1) - .5 * (1 - 地) - .5 * np.clip((14 - X) / 14, 0, 1); 缕 = (细 < 密) & (X < 260); 缕 = 缕 & (shift(缕, 3, 0, False) | shift(缕, -3, 0, False)); i = np.where(缕 & ~罩, 7.8 + 8 * (.3 - 细), i); 罩 |= 缕          # 跑在前头的：贴着地的几道细丝，后头的坡要从丝里透得出来，别连成一片把它拦腰盖住
    密 = .52 - .34 * np.clip((X - 790) / 190, 0, 1) - .5 * np.clip((沿顶 - 8 - Y) / 12, 0, 1); 缕 = (丝 < 密) & (X > 760) & (X < 990); i = np.where(缕 & ~罩, 6.8 + 9 * (丝 - .36), i); 罩 |= 缕          # 拖在后头散开的
    孔 = (fbm(W_, H_, 44, 7, 91, 3) + .30 * np.clip(深 / 40, 0, 1) < .10 + .46 * np.clip((X - 730) / 230, 0, 1)) & (Y < 330); 罩 &= ~孔          # 尾巴越往后越稀，透出后头的地
    罩 = np.pad(罩, ((0, 0), (头, 0))); i = np.pad(i, ((0, 0), (头, 0)), constant_values=8); W_ += 头; 换布(W_, H_); X = N.XX; Y = N.YY + UP
    for x, y, l, b, 几 in ((6, 247, 120, 1.8, 5), (92, 252, 150, 2.1, 7), (150, 243, 110, 1.7, 4), (190, 256, 130, 2.2, 6)):          # 路沿上方看得见的四缕，每缕几根细丝拧着，两头尖。人走在路上先看见它们跑过去，就知道沙要来
        for _ in range(几):
            x0 = x + r.uniform(-12, 34); l0 = l * r.uniform(.45, .95); y0 = y + r.uniform(-4.5, 4.5); u = np.clip((X - x0) / l0, 0, 1); c = y0 + 1.8 * np.sin(X / 21. + y) + 3 * (u - .4) * (y - y0) / 4.5; w = b * r.uniform(.6, 1.2) * np.sin(np.pi * u ** .7) ** .8; 缕 = (u > 0) & (u < 1) & (np.abs(Y - c) < w); i = np.where(缕 & ~罩, 11.6 - .5 * (y0 - y), i); 罩 |= 缕
    罩 = despeck(罩, 3); 罩 = despeck(罩, 3); 罩[:, 0] = 罩[:, -1] = False; g = N.并(clean(np.clip(np.round(clean(i, 3)), 0, 15).astype(int), 3), 14); o = np.zeros((H_, W_, 4), np.uint8); o[..., :3] = p[g]; o[..., 3] = 255; o[~罩] = 0; 换布(720, 330); return o
if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else D; (out / '傍晚').mkdir(parents=True, exist_ok=True); a = 近沙(); Image.fromarray(a).save(out / '近沙.png', optimize=True)
    _, 对 = 傍晚表([a]); Image.fromarray(提沙(染(a, 对))).save(out / '傍晚/近沙.png', optimize=True)
    if out == D:
        j = json.loads((D / '天.json').read_text()); w = next(l for l in j['层'] if l['名'] == '沙墙')
        j['层'] = [l for l in j['层'] if l['名'] != '近沙'] + [w | {'名': '近沙', '速': [速, .06], '起': 起, '宽': W_, '高': H_}]; j['近沙高'] = [[4400, 高], [5600, 高]]
        (D / '天.json').write_text(json.dumps(j, ensure_ascii=False, indent=1))
