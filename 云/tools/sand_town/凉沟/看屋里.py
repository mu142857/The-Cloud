"""把四间屋里放回那一屏，人站进去看。python3 -B 看屋里.py。先跑 屋里.py。"""
import pickle; from 看沟口 import *; import 看水道 as SD
W_ = {a[0]: a[1:] for a in pickle.load(open(S_ / 'wu.pkl', 'rb'))}; O = ROOT / 'art/sand_town/凉沟/屋里'
def 屏(id, 人x, 底):
    foot = {'cong': 1016, 'jie': 1180, 'lao': 1760, 'quan': 2232}[id]; cx = int(np.clip(人x - 240, *((1000, 2280) if id != 'quan' else (520, 1480)))); cy = foot - 203; im = 底(cx, cy); x0, y0, p, w = W_[id]
    def 盖(im, a): X, Y = x0 - cx, y0 - cy; s = a[:, max(-X, 0):480 - X]; d = im[Y:Y + a.shape[0], max(X, 0):max(X, 0) + s.shape[1]]; k = s[..., 3] > 0; d[k] = s[k][:, :3]
    盖(im, p); im = B.章鱼(im, cx, cy, (人x, foot)); 盖(im, w); return im
if __name__ == '__main__':
    T = 取(); T['前'] = []; TS = SD.取(); o = []
    for id, 名, x in (('cong', '葱家', 2414), ('jie', '两姐妹家', 2278), ('lao', '姥姥家', 1512), ('quan', '泉眼洞', 900)): im = 屏(id, x, (lambda cx, cy: 画(T, cx, cy)) if id != 'quan' else (lambda cx, cy: SD.画(TS, cx, cy))); save(im, O / f'{名}_4倍.png', 4); o.append(im)
    save(np.concatenate([np.concatenate(o[:2], 1), np.concatenate(o[2:], 1)], 0), S_ / 'wu2.png', 2)
