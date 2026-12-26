"""第 6 轮：地底下另看两样（sand-key）。1 她的脸和墙分不分得开；2 一屏几处亮的。先跑过 站三处.py
  python3 -B 地底两样.py 夹 量.txt     脸差：脸的亮度减四周一圈墙的亮度（Lab 的 L），再加颜色差；低于 12 就是糊的。亮处：比整屏中间亮度高 26 以上、连成片超过 90 格的，挨得近的算一处；镜头上半截的街不算"""
import sys, re, ast, json, numpy as np; from pathlib import Path; from PIL import Image; from scipy import ndimage as ND
def lab(a):
    c = np.asarray(a, float)[..., :3] / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92); x = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]); x /= (.9505, 1, 1.089); f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
夹 = Path(sys.argv[1]); R = {m[1]: ast.literal_eval(m[2]) for l in open(sys.argv[2]) if (m := re.match(r'(\S+) (\{.*\})', l))}; 出 = {}
for n, r in sorted(R.items()):
    if not (夹 / f'{n}_空.png').exists(): continue      # 凉沟口那屏是另一支台子拍的，没有空的
    空 = np.array(Image.open(夹 / f'{n}_空.png').convert('RGB')); E = lab(空); o = {'脸差': {}, '脸盖': {}, '融': {}}
    for k in ('左', '中', '右'):
        p = 夹 / f'{n}_{k}.png'
        if k not in r or not p.exists(): continue
        a = np.array(Image.open(p).convert('RGB')); m = np.abs(a.astype(int) - 空).sum(-1) > 12; l, c = ND.label(ND.binary_closing(m, iterations=2)); o['脸盖'][k] = r[k]['脸盖']; o['融'][k] = r[k]['融']
        if not c: continue
        i = 1 + int(np.argmax(ND.sum(m, l, range(1, c + 1)))); ys, xs = np.nonzero(l == i); t = ys.min(); f = np.zeros(m.shape, bool); f[t + 13:t + 27] = 1; f &= (l == i) & m
        if f.sum() < 40: continue
        A = lab(a); 圈 = ND.binary_dilation(f, iterations=9) & ~ND.binary_dilation(l == i, iterations=1); d = A[f].mean(0) - A[圈].mean(0); o['脸差'][k] = round(float(np.sqrt(d[0] ** 2 + .64 * (d[1] ** 2 + d[2] ** 2))), 1)
    if n[:2] != '渠上':
        L = ND.gaussian_filter(E[..., 0], 1.2); v = np.zeros(L.shape, bool); s = 95 if n[0] == '洞' else 0; v[s:] = 1; b = v & (L > np.median(L[v]) + 26); g = ND.binary_dilation(b, iterations=7); l, c = ND.label(g); 大 = [(int(b[l == i].sum()), [int(q) for q in ND.center_of_mass(b, l, i)][::-1]) for i in range(1, c + 1)]; o['亮处'] = sorted([q for q in 大 if q[0] > 90], reverse=True)
    出[n] = o
json.dump(出, open(夹 / '两样.json', 'w'), ensure_ascii=False)
for n, o in 出.items():
    坏 = [k for k in o['脸差'] if o['脸差'][k] < 12]; 挡 = [k for k in o['脸盖'] if o['脸盖'][k] > .15]
    print(n, '脸差', o['脸差'], *(['挡', {k: o['脸盖'][k] for k in 挡}] if 挡 else []), '亮处', len(o.get('亮处', [])), o.get('亮处', '')[:4], '★' if 坏 or 挡 or len(o.get('亮处', [])) > 2 else '')
