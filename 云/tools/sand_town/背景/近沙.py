"""赶集路尽头，近处贴着地刮过来的那道沙，换天、换远处的小集市和河谷都躲在它后头。python3 -B 近沙.py [出到哪个文件夹]
以前是「沙墙」那张加宽 100 格，两片同时在画面里就是同一朵云出现两遍；现在单画：左边低、贴着地，右边高，沿是顺风扯出来的一条条，没有云朵那种亮边。
身子的花纹取自沙墙下半截，左右翻过来。它画在远坡前面，横着得走得比远坡快（.5 对 .42）；竖着跟地平线一样走 .06，镜头抬高了它才不会沉到地平线底下去。
重跑过 天.py 要接着跑这个。升起来、落下去的高矮在 天.json 的「近沙高」。"""
from 天 import *
W_, H_ = 900, 560
高矮 = [[4440, 190], [4530, 40], [4640, -10], [4720, -60], [4880, -125], [5100, -125], [5340, 190]]          # 4530 就要高过小集市最西头的棚顶（4502 进画面），4720 以前高过真集市的塔；5100 以前不能落
def 近沙():
    源 = np.array(Image.open(D / '沙墙.png').convert('RGBA'))[:, ::-1]; 源 = np.concatenate([源, 源[:, ::-1][:, :W_ - SW]], 1); 身 = 源[200:]; 身 = np.concatenate([身, 身[::-1]])
    换布(W_, H_); X = N.XX; Y = N.YY + UP; r = np.random.RandomState(77)
    沿 = curve(X[0], [(0, 336), (70, 316), (140, 272), (215, 226), (300, 182), (390, 146), (470, 122), (560, 104), (680, 95), (900, 92)]) + (line1(W_, 90, 5, 2) - .5) * 26 + (line1(W_, 21, 6) - .5) * 9
    罩 = Y > 沿[None]; 坡 = np.gradient(沿)
    for i in range(120):                                       # 顺风扯出去的一条条：根在沙里，尖朝左，越低的地方越长
        x = r.uniform(30, W_); xi = int(min(x, W_ - 1)); L = r.uniform(26, 74) * (1.25 - .5 * x / W_); y = 沿[xi] + r.uniform(1, 9); b = r.uniform(1.6, 5.2); u = (X - (x - L)) / (1.7 * L)
        罩 |= (u > 0) & (u < 1) & (np.abs(Y - y + .05 * (X - x)) < b * np.sqrt(np.clip(u, 0, 1)) * (1 - .3 * u))
    罩 = despeck(罩, 60); 罩 = ~despeck(~罩, 60); 顶 = 罩.argmax(0); 深 = Y - 顶[None]; 深 = np.where(深 < 0, 0, 深)
    yy = np.clip(Y.astype(int) - 60, 0, 身.shape[0] - 1); 色 = 身[yy, X.astype(int), :3]; p = np.asarray(沙暗)[:, :3]; k = (色[..., None, :].astype(int) == p[None, None]).all(-1); assert k.any(-1).all(); i = k.argmax(-1).astype(float)
    纹 = 斜(150, 6, 33, -.05, 3, W_, H_); 纹2 = 斜(60, 14, 34, -.05, 2, W_, H_)
    i += 3.4 * np.exp(-深 / 16) * (.35 + 1.1 * 纹) + 1.6 * np.exp(-深 / 46) * (纹2 - .3); i -= 2.2 * np.clip((Y - 250) / 90, 0, 1) * np.clip((230 - X) / 160, 0, 1)      # 沿上薄、透亮；左脚贴地的地方沉
    for a, b_, t in ((64, 13, -1.6), (128, 20, -1.3), (210, 26, -1.1)): e = 深 - a - 26 * (斜(170, 40, 40 + a, -.05, 2, W_, H_) - .5); i += np.where(e > 0, t * np.exp(-e / b_), 0)      # 身子里前后几道，后头的让前头的压着
    g = N.并(clean(np.clip(np.round(clean(i, 3)), 0, 15).astype(int), 3), 14); o = np.zeros((H_, W_, 4), np.uint8); o[..., :3] = p[g]; o[..., 3] = 255; o[~罩] = 0; 换布(720, 330); return o
if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else D; (out / '傍晚').mkdir(parents=True, exist_ok=True); a = 近沙(); Image.fromarray(a).save(out / '近沙.png', optimize=True)
    _, 对 = 傍晚表([a]); Image.fromarray(染(a, 对)).save(out / '傍晚/近沙.png', optimize=True)
    if out == D:
        j = json.loads((D / '天.json').read_text()); w = next(l for l in j['层'] if l['名'] == '沙墙')
        j['层'] = [l for l in j['层'] if l['名'] != '近沙'] + [w | {'名': '近沙', '速': [.5, .06], '起': 4540, '宽': W_}]; j['近沙高'] = 高矮
        (D / '天.json').write_text(json.dumps(j, ensure_ascii=False, indent=1))
