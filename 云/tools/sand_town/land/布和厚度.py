"""东西别像纸片：一样东西要有亮的一边和暗的一边；布要有褶，会垂。
side(图, 光在哪边)：按每一行的左右边沿分亮边、正面、暗边。cloth(…)：一块布挂在杆上或者绳上，褶子一道压一道，边跟着褶子起伏。"""
from 新土 import *
def side(im, d=1, k=1., seed=1, only=None):             # d：1 光从右边来，-1 从左边来
    a = im.copy(); m = a[..., 3] > 0; h, w = m.shape; X, Y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5); has = m.any(1); l = np.where(has, m.argmax(1), 0)[:, None]; r = np.where(has, w - m[:, ::-1].argmax(1), 1)[:, None]
    u = (X - l) / np.maximum(r - l, 1); u = u if d < 0 else 1 - u; u = u + .10 * bn(X, Y, 5, 3, seed)      # u：0 朝光，1 背光
    dL = np.select([u < .14, u < .34, u < .62, u < .86], [.13, .060, 0, -.055], -.085) * k; z = m if only is None else m & only; lab = KG.rgb2lab(a[..., :3]); L = lab[..., 0] + dL; warm = np.clip(dL / .13, -1, 1); lab[..., 0] = np.clip(L, .14, .96); lab[..., 1] += .006 * np.minimum(warm, 0) * -1 + .008 * np.maximum(warm, 0); lab[..., 2] += .022 * np.maximum(warm, 0) - .012 * np.maximum(-warm, 0); a[z, :3] = KG.lab2rgb(lab)[z]
    e = z & ~KG.shift(m, d, 0, False) if False else z & ~np.pad(m, ((0, 0), (1, 1)))[:, (2 if d > 0 else 0):(w + 2 if d > 0 else w)]; e &= (bn(X, Y, 3, 4, seed + 1) > -.35) & (u < .2); q = KG.rgb2lab(a[e][:, :3]); q = q * .45 + KG.rgb2lab(np.array(RIM2, np.uint8)[None]) * .55 if e.any() else q; a[e, :3] = KG.lab2rgb(q); return a
def cloth(a, x, y, w, h, T, n=2.6, amp=2., droop=6., end=.0, psi=0., d=1, tear=0, seed=1, hang=None):
    """画进 RGBA 图 a。(x, y) 上角，w 看上去多宽，h 多长，T 从暗到亮的色，n 几道褶，amp 褶子鼓多少，droop 外头那边往下坠多少。hang(s)：上沿的形状。d：光在哪边。"""
    s, t = np.meshgrid(np.linspace(0, 1, w * 7), np.linspace(0, 1, h * 5)); ph = 2 * np.pi * (n * s ** .9 + .16 * t * n ** .5) + psi; grow = .35 + .65 * np.clip(s * 3 + t * .8, 0, 1); z = amp * np.cos(ph) * grow; up = droop * s ** 1.5 if hang is None else hang(s)
    px = x + w * s + .95 * amp * np.sin(ph) * grow - end * w * t * s; py = y + up + h * t * (1 - .06 * s) + .55 * z * t + .8 * np.sin(ph * .5 + 1) * t; slope = np.sin(ph) * grow * d
    v = .50 + .30 * slope + .10 * np.cos(ph) - .12 * t * (1 - s) + .10 * s + .05 * bn(s * 40, t * 30, 7, 5, seed); v = np.where((t > .93), v - .08, v); keep = np.ones(s.shape, bool)
    if tear: keep = ~((s > .80 - .10 * np.abs(t - .55)) & (np.abs(t - .55) < .10 + .5 * (s - .8))) & (t < 1 - .10 * (bn(s * 60, 0 * t, 7, 5, seed + 1) > .35))
    H, W = a.shape[:2]; ix, iy = np.floor(px).astype(int), np.floor(py).astype(int); ok = keep & (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H); o = np.argsort(z[ok], kind='stable'); V = np.full((H, W), -1.); V[iy[ok][o], ix[ok][o]] = v[ok][o]; m = V >= 0
    P = np.pad(m, 1).astype(int); nb = P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]; m = (m & (nb >= 2)) | (nb >= 4)      # 单独一格的毛刺去掉，小洞补上
    U = np.where(V >= 0, V, np.nan); Q = np.pad(U, 1, constant_values=np.nan); med = np.nanmedian(np.where(np.isnan(st_ := np.stack([Q[1 + i:H + 1 + i, 1 + j:W + 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)])), np.where(m, np.nan, 0), st_), 0); V = np.where(m, np.nan_to_num(med, nan=.5), -1); T = np.asarray(T); c = T[clean(tone(np.clip(V, 0, .999), len(T)), 2, m)]; a[m, :3] = c[m]; a[m, 3] = 255
    top = m & ~KG.shift(m, 0, 1, False); a[top & (V > .30), :3] = RIM2; return m
RED = KG.ramp([(.27, .075, 18), (.36, .100, 24), (.46, .125, 30), (.57, .135, 36), (.68, .120, 46), (.79, .095, 60)], 8)
WHITE = KG.ramp([(.38, .035, 28), (.50, .040, 40), (.62, .042, 54), (.74, .046, 66), (.85, .045, 76), (.93, .040, 84)], 8)
OCHRE = KG.ramp([(.34, .060, 34), (.45, .085, 48), (.56, .105, 60), (.67, .115, 70), (.78, .110, 78), (.88, .085, 86)], 8)
