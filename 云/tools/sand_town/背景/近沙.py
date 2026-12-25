"""赶集路尽头，近处贴着地刮过来的那道沙，换天、换远处的小集市和河谷都躲在它后头。python3 -B 近沙.py [出到哪个文件夹]
以前是「沙墙」那张加宽 100 格，两片同时在画面里就是同一朵云出现两遍；现在单画：一道沙头从右边压过来，陡，脚贴着地往左拖，没有云朵那种亮边。
要陡：小集市从右往左整栋整栋地被吞，不会底下没了、剩个棚顶飘着。横着走 .5（比远坡 .42 快，它画在远坡前面）；竖着跟地平线一样走 .06，镜头抬高了它才不会沉到地底下去。
身子的花纹取自沙墙下半截，左右翻过来。重跑过 天.py 要接着跑这个。升起来、落下去的高矮在 天.json 的「近沙高」。"""
from 天 import *; from 底子 import shift
W_, H_ = 900, 560
高矮 = [[4640, 160], [4700, 92], [4752, -14], [4900, -190], [5155, -190], [5245, 50], [5330, 190]]          # 4752 小集市的塔进画面，右边那一头要已经比塔高；4940 换景以前盖满；5148 以前不能落，河谷那张的左边还在画面里
def 近沙():
    源 = np.array(Image.open(D / '沙墙.png').convert('RGBA'))[:, ::-1]; 源 = np.concatenate([源, 源[:, ::-1][:, :W_ - SW]], 1); 身 = 源[200:]; 身 = np.concatenate([身, 身[::-1]])
    换布(W_, H_); X = N.XX; Y = N.YY + UP; r = np.random.RandomState(77); 沿 = curve(X[0], [(0, 470), (90, 420), (190, 345), (290, 312), (380, 284), (436, 246), (478, 190), (512, 132), (548, 92), (620, 76), (740, 72), (900, 78)]) + (line1(W_, 60, 5, 2) - .5) * 16
    yy = np.clip(Y.astype(int) - 60, 0, 身.shape[0] - 1); 色 = 身[yy, X.astype(int), :3]; p = np.asarray(沙暗)[:, :3]; k = (色[..., None, :].astype(int) == p[None, None]).all(-1); assert k.any(-1).all(); i = k.argmax(-1).astype(float)
    沿 = 沿 + 13 * np.sin(X[0] / 19. + 1.4 * np.sin(X[0] / 47.)) * np.clip((X[0] - 380) / 60, 0, 1) * np.clip((600 - X[0]) / 60, 0, 1)      # 沙头一节一节的，不是一条直坡
    罩 = Y > 沿[None] + 12; 弧 = np.r_[0, np.cumsum(np.hypot(1, np.diff(沿)))]; 平 = np.convolve(np.pad(沿, 60, 'edge'), np.ones(121) / 121, 'valid'); 坡 = np.gradient(平)
    深 = np.maximum((Y - 平[None]) / np.sqrt(1 + 坡[None] ** 2) + 16 * (斜(60, 16, 35, -.05, 2, W_, H_) - .4), 0); i += 1.2 * np.exp(-深 / 60) - 1.3 * np.clip((Y - 330) / 90, 0, 1) * np.clip((420 - X) / 200, 0, 1)
    for a, b_, t in ((70, 16, -1.5), (140, 22, -1.2), (225, 28, -1.)): e = 深 - a - 44 * (斜(150, 50, 40 + a, -.05, 2, W_, H_) - .5); i += np.where(e > 0, t * np.exp(-e / b_), 0)      # 身子里前后几道
    for n, (里, R0, R1, 几) in enumerate(((78, 34, 60, 22), (40, 24, 48, 28), (12, 15, 42, 32), (2, 8, 22, 22))):      # 沙头上一团一团往外翻，外头的压着里头的；上头亮，肚子暗
        for s in np.sort(r.uniform(弧[170], 弧[-1], 几))[::-1]:
            x = float(np.interp(s, 弧, X[0])); xi = int(x); 陡 = min(abs(坡[xi]), 1.6); R = r.uniform(R0, R1) * (.55 if x < 390 else 1); l = np.hypot(1, 陡); d = 里 + R * r.uniform(.25, .6); cx, cy = x + 陡 / l * d, 沿[xi] + d / l; 扁 = 1.2 if 陡 > .7 else 1.8
            e = ((X - cx) / (R * 扁)) ** 2 + ((Y - cy) / R) ** 2 + (fbm(W_, H_, 17, 13, 700 + n * 60 + int(s) % 59, 3) - .5) * .85; z = e < 1; u = ((Y - cy) + .30 * (X - cx) / 扁) / R; 边 = np.clip((1 - e) / .35, 0, 1); 影 = shift(z, int(R * .22), int(R * .30), False) & ~z; i = np.where(影, i - (1.5 if R > 18 else .8), i); i = np.where(z, i + 边 * (.30 * i + .70 * (9.4 + .5 * n - 3.6 * u) - i), i); 罩 |= z
    for _ in range(15):                                         # 脚底下贴着地往左拖的几条，根粗尖细，融在沙里
        x = r.uniform(150, 400); xi = int(x); L = r.uniform(60, 130); y = 沿[xi] + r.uniform(12, 26); b = r.uniform(4, 9); u = np.clip((X - (x - L)) / (1.7 * L), 0, 1); 罩 |= (u > 0) & (u < 1) & (np.abs(Y - y - b * .4 + .05 * (X - x) + 3 * np.sin(X / 23. + y)) < b * u ** .8)
    罩 = despeck(罩, 3); g = N.并(clean(np.clip(np.round(clean(i, 3)), 0, 15).astype(int), 3), 14); o = np.zeros((H_, W_, 4), np.uint8); o[..., :3] = p[g]; o[..., 3] = 255; o[~罩] = 0; 换布(720, 330); return o
if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else D; (out / '傍晚').mkdir(parents=True, exist_ok=True); a = 近沙(); Image.fromarray(a).save(out / '近沙.png', optimize=True)
    _, 对 = 傍晚表([a]); Image.fromarray(染(a, 对)).save(out / '傍晚/近沙.png', optimize=True)
    if out == D:
        j = json.loads((D / '天.json').read_text()); w = next(l for l in j['层'] if l['名'] == '沙墙')
        j['层'] = [l for l in j['层'] if l['名'] != '近沙'] + [w | {'名': '近沙', '速': [.5, .06], '起': 4540, '宽': W_}]; j['近沙高'] = 高矮
        (D / '天.json').write_text(json.dumps(j, ensure_ascii=False, indent=1))
