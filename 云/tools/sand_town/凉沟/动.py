"""最后两样会动的：木盆载着人漂过水道，灯火闪。跑：python3 -B 动.py，出到 art/sand_town/凉沟/会动的/。先跑 水道.py、出沟底.py。"""
from 看水道 import *; import 水道 as SD, 半腰 as Y_
O = ROOT / 'art/sand_town/凉沟/会动的'; 盆图 = [np.array(Image.open(ROOT / f'art/sand_town/凉沟/沟底/浮盆_{k}.png').convert('RGBA')) for k in range(8)]
沿行 = [int(np.nonzero((lum(a[..., :3]) > 200) & (a[..., 3] > 0))[0].min()) for a in 盆图]                     # 前沿从哪一行开始：最亮那条边
前沿 = [np.where((np.arange(40) >= r)[:, None, None], a, 0).astype(np.uint8) for a, r in zip(盆图, 沿行)]
def 坐盆(x, wl, f):
    """x 盆心，wl 水线。人的下半截让前沿挡住，伸到盆外头的触手收掉。朝左坐，光从右边来。"""
    import 定稿 as DG
    a = DG.octo_lit(-朝(x))[:, ::-1].copy(); w = a.shape[1]; a[:, :w // 2 - 19] = 0; a[:, w // 2 + 19:] = 0; r = 沿行[f]; return [(盆图[f], int(x) - 28, wl - 22), (a, int(x) - w // 2, wl - 22 + r + 11 - 60), (前沿[f], int(x) - 28, wl - 22)]
def 灯火():
    """墙上那圈光大一点、小一点；火苗五张；吊着的陶灯三张。都只出跟原图不一样的像素，盖上去就行。"""
    def 墙(v): SD.灯幅[0] = v; l = 层('5_崖身', 1, 1, AX, AY, AW, AH); 壁(l); return l.a
    原 = 墙(74.); 底 = B.读('shui.npz'); 底 = {l.n: l for l in 底}['5_崖身'].a; o = {}
    for n, v in (('大', 80.), ('小', 67.)): a = 墙(v); m = (a != 原).any(-1) & (底 == 原).all(-1); q = np.where(m[..., None], a, 0); yy, xx = np.nonzero(m); y0, x0 = yy.min(), xx.min(); o['墙光_' + n] = (q[y0:yy.max() + 1, x0:xx.max() + 1], (int(x0 + AX), int(y0 + AY)))
    SD.灯幅[0] = 74.; 火 = []; lx, ly = 灯位; 架_ = {l.n: l for l in B.读('shui.npz')}['9_绞盘架'].a
    for k, (dx, h, w) in enumerate(((0, 6, 1.6), (0, 7, 1.7), (1, 6, 1.5), (-1, 6, 1.6), (0, 4, 1.5))):
        a = np.zeros((13, 13, 4), np.uint8); Y, X = np.mgrid[ly - 11:ly + 2, lx - 8:lx + 5]; t = (ly - Y) / h; c = lx - 2 + dx * np.clip(t, 0, 1); 晕 = (np.abs(X - c) < w + 1.4 - t) & (t >= 0) & (t < 1.1); 芯 = (np.abs(X - c) < w * np.clip(1.15 - t, 0, 1)) & (t >= 0) & (t < 1); 旧_ = 架_[ly - 11 - AY:ly + 2 - AY, lx - 8 - AX:lx + 5 - AX]; 旧亮 = (lum(旧_[..., :3]) > 120) & (旧_[..., 3] > 0) & (Y < ly - 1); a[旧亮] = (*lch(.40, .070, 60), 255); a[晕] = (*lch(.72, .125, 66), 255); a[芯] = (*lch(.97, .060, 96), 255); 火.append(a)
    吊 = []
    for k, (大, 芯) in enumerate(((.36, .10), (.52, .20), (.22, .03))): l = 层('x', 1, 1, 0, 0, 24, 26); Y_.灯(l, 12, 14, 0); K, q = 窗画(l, 0, 0, 24, 26); d = ((K.XX - 12) / 4.6)**2 + ((K.YY - 14) / 5.6)**2; z = (d < .72) & (K.YY >= 11); q.put(z, 灯色[1]); q.put(z & (d < 大), 灯色[2]); q.put(z & (d < 芯), 灯色[3]); l.贴(K, q); 吊.append(l.a)
    return o, 火, 吊
闪 = [(0, ''), (0, ''), (1, '大'), (0, ''), (2, ''), (0, ''), (3, '小'), (4, '小'), (0, ''), (1, '大'), (1, ''), (0, ''), (3, ''), (0, ''), (2, '大'), (0, '')]            # 十六拍，每拍 110 毫秒：多半不动，偶尔一跳
def 动图(g, 名, ms, 倍=2):
    pal = Image.fromarray(np.concatenate(g[::max(len(g) // 6, 1)], 0)).quantize(256, method=Image.Quantize.MAXCOVERAGE, kmeans=3, dither=0); h, w = g[0].shape[:2]; r = [Image.fromarray(a).quantize(palette=pal, dither=0).resize((w * 倍, h * 倍), 0) for a in g]; r[0].save(O / 名, save_all=True, append_images=r[1:], duration=ms, loop=0, optimize=False, disposal=1); print(名, len(g), '帧', (O / 名).stat().st_size // 1024, 'KB')
if __name__ == '__main__':
    O.mkdir(parents=True, exist_ok=True); [f.unlink() for f in O.glob('*.*')]; 光, 火, 吊 = 灯火(); 出 = lambda a, n: Image.fromarray(a).save(O / n, optimize=True); 火位 = (灯位[0] - 8, 灯位[1] - 11)
    for n, (a, at) in 光.items(): 出(a, f'灯火_{n}.png')
    for k, a in enumerate(火): 出(a, f'灯火_火苗_{k}.png')
    for k, a in enumerate(吊): 出(a, f'灯火_吊灯_{k}.png')
    for k, a in enumerate(前沿): 出(a, f'木盆_前沿_{k}.png')
    (O / '层.json').write_text(json.dumps(dict(_说明='坐标是沟坐标。灯火的图只有跟原图不一样的像素，直接盖上去，不换原图。',
        木盆=dict(后='沟底/浮盆_0～7.png', 前='木盆_前沿_0～7.png', 毫秒=100, 摆法='两张都放在 (盆心x - 28, 水线y - 22)，中间夹人。人脚底 = 水线 - 22 + 前沿行 + 11，盆外头的触手（离盆心 19 像素以外）收掉', 前沿行=沿行, 水线='水道_层.json 的 水线；闸关着再减 7', 次序='人 → 前沿 → 8c_近岸'),
        水道的灯=dict(火苗='灯火_火苗_0～4.png', 火苗左上=火位, 火苗次序='9_绞盘架 后面盖', 墙光={n: dict(图=f'灯火_{n}.png', 左上=at) for n, (a, at) in 光.items()}, 墙光次序='波光 后面、7b_叶 前面', 每拍毫秒=110, 十六拍=[dict(火苗=k, 墙光=w) for k, w in 闪]),
        吊灯=dict(图='灯火_吊灯_0～2.png', 灯心在图里=[12, 14], 挂在=[dict(谁='姥姥家门口', 灯心=[1386, 1716]), dict(谁='两姐妹家', 灯心=[2190, 1130])], 用法='每 180～600 毫秒随机换一张，0 多一点。两盏别同时换')), ensure_ascii=False, indent=1))
    T = 取(); g = []
    for k in range(48): i, w = 闪[k % 16]; g.append(画(T, 0, 2033, k * .11, (200, 2235), 7, 灯=dict(墙=[(光['墙光_' + w][0], *光['墙光_' + w][1])] if w else [], 火=[(火[i], *火位)])))
    save(np.concatenate([g[0], g[2], g[7]], 1)[60:, :], S_ / 'huo.png', 2); 动图(g, '灯火_水道_动图.gif', 110); h = []; 样 = []
    for k in range(108):                                                                  # 闸开着：速度 220，从泉眼口漂到闸前
        t = k / 20.; x = 1010 - 220 * t; f = int(t * 10) % 8; wl = int(水二(max(x, 0))); cx = int(np.clip(x - 240, 0, 760)); i, w = 闪[int(t / .11) % 16]
        if x < -40: break
        h.append(画(T, cx, 2032, t, None, 0, 提起=提[24], 盆=坐盆(x, wl, f), 灯=dict(墙=[(光['墙光_' + w][0], *光['墙光_' + w][1])] if w else [], 火=[(火[i], *火位)])))
    save(np.concatenate([np.concatenate([h[8], h[45]], 1), np.concatenate([h[76], h[88]], 1)], 0), S_ / 'pen.png', 2); 动图(h, '木盆_漂过水道_动图.gif', 50)
