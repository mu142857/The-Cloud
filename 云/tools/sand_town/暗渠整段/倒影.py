"""新画的大东西照进水里：照 land/渠铺.py 里 water() 的算法，只重算「往上翻看得到新东西」的那几格水，天光亮点不动。
  python3 -B 倒影.py 核   先拿没改过的地方对一遍公式
  python3 -B 倒影.py      写 art/sand_town/暗渠整段/待审/倒影/sand_qu_x1…x3/水_0…7.png（大小、位置和 逆光/暗渠 里的一样，装的时候原样替换）"""
from 拱和棚 import *; from 渲染器 import wave as _w
审 = CL / '云/art/sand_town/暗渠整段/待审'; 渠_ = CL / '云/art/sand_town/逆光/暗渠'; NF = 8
def 源():
    """整条水边 3600 宽的背后：旧的和加了新东西的"""
    旧 = np.zeros((560, 3600, 4), np.uint8)
    for i in (1, 2, 3):
        d = CL / f'cloud_steam/art/newlook/areas/sand_qu_x{i}'; im = Image.open(d / 'cliff.png').convert('RGBA'); im.alpha_composite(Image.open(d / 'main.png').convert('RGBA')); 旧[:, (i - 1) * 1200:i * 1200] = np.array(im)
    新 = 旧.copy(); 主 = np.hstack([np.array(Image.open(CL / f'cloud_steam/art/newlook/areas/sand_qu_x{i}/main.png').convert('RGBA'))[..., 3] > 0 for i in (1, 2, 3)]); 改 = np.zeros((560, 3600), bool)
    for 份, n in (('坑和管', '坑'), ('坑和管', '陶管'), ('拱和棚', '拱')):
        x, y = json.loads((审 / 份 / '位置.json').read_text())[n]['镇']; p = np.array(Image.open(审 / 份 / f'{n}.png')); g = np.s_[y + 1400:y + 1400 + p.shape[0], x - 640:x - 640 + p.shape[1]]; m = (p[..., 3] > 0) & ~主[g]; 新[g][m] = p[m]; 改[g] |= m
    return 旧, 新, 改
def 算(src, 改, 水, i):
    """水：哪里是水（整条 560×3600）。回 (颜色, 取的是不是新东西)"""
    h, w = 水.shape; Y, X = np.mgrid[560:560 + h, 0:w].astype(float); a_ = i / NF; nz = 1 / math.hypot(1 - a_, a_); v = 2.
    dn = lambda x, y, sx, sy, sd: (bn(x + v * i, y, sx, sy, sd) * (1 - a_) + bn(x + v * (i - NF), y, sx, sy, sd) * a_) * nz
    顶 = np.where(水.any(0), 水.argmax(0) + 560, 9999).astype(float); 顶 = np.minimum(顶, 9999); k = np.maximum(Y - 顶, 0); row = np.floor(np.sqrt(k * 5.0)); amp = .6 + k * .075
    dx = np.round(amp * 2.0 * dn(X, row * 7.3, 26, 5, 2082) + amp * dn(X, row * 7.3, 9, 5, 2083)).astype(int); 脚 = 顶 - 11; sy = np.clip((脚 - 1 - k * 1.95 + 1.2 * dn(X, row * 7.3, 15, 5, 2084)).astype(int) - 560, 0, h - 1); sx = np.clip(np.arange(w)[None] + dx, 0, w - 1)
    lab = KG.rgb2lab(src[sy, sx][..., :3]); L_ = lab[..., 0]; L2 = .165 + np.maximum(L_ - .17, 0) * (.70 - .004 * k) - .0011 * k; dk = (.74 - .55 * np.clip((L_ - .42) / .35, 0, 1)) * (1 - .55 * np.clip((np.hypot(lab[..., 1], lab[..., 2]) - .115) / .03, 0, 1)); T = np.array([math.cos(math.radians(168)), math.sin(math.radians(168))]) * .040
    lab[..., 1:] = lab[..., 1:] * (1 - dk[..., None]) * .95 + T * dk[..., None]; lab[..., 0] = np.round(np.clip(L2, .15, .95) * 34) / 34; return KG.lab2rgb(lab), 改[sy, sx] & 水
if __name__ == '__main__':
    if '核' not in sys.argv and '再来' not in sys.argv: sys.exit('12-25 已经写回 逆光/暗渠 了，再跑会把倒影叠两遍。渠铺.py 重跑过以后才用「再来」，写完照 笔记 拷回去再跑 格栅光.py')
    旧, 新, 改 = 源(); q = {i: json.loads((渠_ / f'sand_qu_x{i}/位置.json').read_text())['动画']['水'] for i in (1, 2, 3)}; 核 = '核' in sys.argv
    for i in range(1 if 核 else NF):
        全 = np.zeros((560, 3600, 4), np.uint8)
        for b, a in q.items(): p = np.array(Image.open(渠_ / f'sand_qu_x{b}/水_{i}.png').convert('RGBA')); g = np.s_[a['y']:a['y'] + p.shape[0], (b - 1) * 1200 + a['x']:(b - 1) * 1200 + a['x'] + p.shape[1]]; 全[g] = p
        水 = 全[..., 3] > 0; 旧算, 用 = 算(旧, 改, 水, i)
        if 核: d = np.abs(旧算.astype(int) - 全[..., :3]).max(-1); m = 水 & (全[..., :3].max(-1) < 90); print('没有亮点的水：差 0～6 的占', round((d[m] <= 6).mean(), 3), '新东西下面', round((d[m & 用] <= 6).mean(), 3), '差得多的在', np.bincount((np.nonzero(m & (d > 12))[1] // 200))); continue
        新算, _ = 算(新, 改, 水, i); 暗 = 用 & (np.abs(旧算.astype(int) - 全[..., :3]).max(-1) <= 22) & (全[..., :3].max(-1) < 110)
        出_ = 全.copy(); 出_[暗, :3] = np.clip(全[暗, :3].astype(int) + (新算.astype(int) - 旧算.astype(int))[暗], 0, 255)      # 只加「新的减旧的」，水纹、暗缝照旧
        for b, a in q.items(): d = 审 / f'倒影/sand_qu_x{b}'; d.mkdir(parents=True, exist_ok=True); g = np.s_[a['y']:a['y'] + a['高'], (b - 1) * 1200 + a['x']:(b - 1) * 1200 + a['x'] + a['宽']]; Image.fromarray(出_[g]).save(d / f'水_{i}.png')
    if not 核: print('改了', int(暗.sum()), '格')
