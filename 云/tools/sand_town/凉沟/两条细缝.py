"""凉沟和暗渠交界的两条细竖缝（12-25，sand-far 看见、sand-land 查的）。存到 art/sand_town/凉沟/细缝/，路径和原稿一样，不动原稿。
  python3 -W ignore -B 两条细缝.py
一、水面（镇 x 5440）：闸关着时 水面_满 从 5440 就按高水位盖过去，把 漏水.png 里那根横木头的右半截压没了。改成高水位从闸板右边（沟 x 40）画起，
   左边 40 格另出一组 水道_闸前（低水位，8 张，跟着 水面 那组画，漏水那张的木头和水花叠在上头），摆在 沟 (0, 2242)。
二、石子（镇 x 6440）：沟底 5_崖身 最左边两粒让块边切断的石子抹成旁边的土；几道赭色的层到边上不再一刀切，一条一条长短不齐地淡进左边的灰褐。"""
import sys, json; from pathlib import Path; sys.dont_write_bytecode = True; import numpy as np; from PIL import Image; from scipy import ndimage as N
H = Path(__file__).resolve().parent; C = H.parents[2] / 'art/sand_town/凉沟'; 游 = H.parents[3] / 'cloud_steam/art/newlook'; 出 = C / '细缝'; 夹 = ('吊绳', '剩下的', '黑道亮', '重复的')      # 跟 lianggou_make.py 的 LAST 一样的先后
def 开(p): f = next((C / d / p for d in 夹 if (C / d / p).exists()), C / p); return np.array(Image.open(f).convert('RGBA'))
def 存(p, a): (出 / p).parent.mkdir(parents=True, exist_ok=True); Image.fromarray(a).save(出 / p); assert set(np.unique(a[..., 3])) <= {0, 255}, p
闸 = 40
def 水():
    漏 = np.array(Image.open(游 / 'anqu/漏水.png').convert('RGBA')); x0, y0 = 4620 + 640 - 5440, 705 - 1956 + 3445      # 漏水那张的左上角，换成沟坐标
    for k in range(8):
        满 = 开(f'水道/水道_水面_满_{k}.png'); 满[:, :闸] = 0; 存(f'水道/水道_水面_满_{k}.png', 满); a = 开(f'水道/水道_水面_{k}.png')[:, :闸].copy(); l = 漏[:, 440 * k:440 * k + 440] if 漏.shape[1] > 440 else 漏[96 * k:96 * k + 96]
        l = l[2242 - y0:2242 - y0 + a.shape[0], -x0:-x0 + 闸 - 3]; m = (l[..., 3] > 0) & (a[:l.shape[0], :闸 - 3, 3] > 0); a[:l.shape[0], :闸 - 3][m] = l[m]; a[a[..., 3] > 0, 3] = 255; 存(f'水道/水道_闸前_{k}.png', a)
def 石(宽=46):
    p = '沟底/5_崖身.png'; a = 开(p); 原 = a.copy(); h = a.shape[0]; b = a[..., :3].astype(float); L = b @ (.299, .587, .114); 底 = N.median_filter(L, (15, 9)); 亮 = np.zeros(L.shape, bool); 亮[:, :8] = (L - 底 > 9)[:, :8]
    lab, n = N.label(亮); 边 = set(np.unique(lab[:, :2])) - {0}; 石 = np.isin(lab, list(边)) & (np.arange(h)[:, None] > 300); 石 = N.binary_dilation(石, iterations=2) & (np.arange(a.shape[1]) < 10)
    for y, x in zip(*np.nonzero(石 & (a[..., 3] > 0))): a[y, x] = 原[y, 12 + (x * 3 + y // 3) % 5]      # 拿同一行里头几格的土盖上
    r = np.random.default_rng(7); y = 0; 左 = np.array((42, 31, 19), float); 左 /= left if (left := left_l(左)) else 1
    while y < h:                                                                   # 一条一条，两三行一条，长短不齐
        k = int(r.integers(1, 4)); w = int(r.integers(5, 宽)); s = a[y:y + k, :w]; m = s[..., 3] > 0; v = s[..., :3].astype(float); l = v @ (.299, .587, .114); 赭 = m & (l > 26) & (v[..., 0] - v[..., 2] > .60 * v[..., 0]) & (v[..., 1] < .73 * v[..., 0]) & (np.arange(y, y + s.shape[0])[:, None] > 210)
        s[..., :3] = np.where(赭[..., None], np.clip(np.round(l[..., None] * 左), 0, 255), s[..., :3]).astype(np.uint8); y += k
    存(p, a); d = (a != 原).any(-1); yy, xx = np.nonzero(d); print('崖身 变', int(d.sum()), '格，x 到', xx.max() if len(xx) else 0, '石子', int(石.sum()))
def left_l(c): return float(c @ (.299, .587, .114))
if __name__ == '__main__': 水(); 石(); print(len(list(出.rglob('*.png'))), '张')
