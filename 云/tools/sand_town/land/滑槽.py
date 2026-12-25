"""把「后一」里的木滑槽拆成单独一张。槽头搭在窑顶那根带横杆的柱子上，槽脚踩在碎瓦坡后面，它得跟着地面走，不能跟着「后一」慢慢走。
重跑过 件换光.py 以后要接着跑这个。写 逆光/标杆_碎瓦坡/（和 _层/）的 后一.png（没有滑槽的）、滑槽.png（左上角和「后一」一样）。旧光的那张不动。
槽头接着一只倒碎瓦的木斗，也在滑槽这张里。滑槽的颜色照搬合在一起时候的；「后一」去掉滑槽重新换一遍光，露出来的坡面是画实的。"""
import 标杆交接 as J; from 标杆交接 import *
import 标杆光 as B; from 新土 import backlit, KG
NEW = CLOUD / 'art/sand_town/逆光/标杆_碎瓦坡'
def draw(**k):
    got = {}; B.bsave = lambda im, x, y, n: got.update(im=np.array(im)); B.back1(**k); return got['im']
def light(a, air=.06, base=.20):                          # 和 件换光.py 里「后一」那一行一样
    b = backlit(np.pad(a, ((22, 0), (0, 0), (0, 0))), foot=a.shape[0] + 22, bounce=1.15, base=base, reach=300)[22:]; m = a[..., 3] > 0; lab = KG.rgb2lab(b[..., :3]); k = np.clip((.80 - lab[..., 0]) / .3, 0, 1); green = (lab[..., 1] < .012) & (k > 0)
    lab[..., 1] = np.where(green, lab[..., 1] * .4 + .010, lab[..., 1]); c = KG.lab2rgb(lab).astype(float) * (1 - air) + np.array(KG.AIR).reshape(3) * air; b[..., :3] = np.round(c); b[..., 3] = a[..., 3]; b[~m] = 0; return b
if __name__ == '__main__':
    out = {}; full = light(draw(out=out)); rest = light(draw(chute=False)); rest[:, 345:] = light(draw(bin=False))[:, 345:]      # 右边大缸、罐子、三脚架一格不动
    s = np.where(out['滑槽'][..., None], full, 0).astype(np.uint8)
    both = rest.copy(); q = s[..., 3] > 0; both[q] = s[q]; d = (both != full).any(-1); ys, xs = np.nonzero(d); print('滑槽', q.sum(), '格；合起来和原来不同', d.sum(), '格', (xs.min(), xs.max(), ys.min(), ys.max()) if d.any() else '')
    for n, a in (('后一', rest), ('滑槽', s)):
        assert set(np.unique(a[..., 3])) <= {0, 255}
        for f in (NEW / '_层', NEW): Image.fromarray(a.astype(np.uint8)).save(f / f'{n}.png')
