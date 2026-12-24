"""量一遍：九栋的画布和占位图一样大、没有半透明、没有近黑；能走的线两边是不是真的有瓦；小物件宽高；章鱼趴在每个顶上差多少明暗。"""
import sys; from 房库 import np; from oscarkit.palette import srgb_to_oklab; from 街拼 import *
A = lambda im: np.array(im); oc = A(Image.open(ART / 'characters/octo/octo.png').convert('RGBA').crop((0, 0, 96, 80))); OL = np.median(srgb_to_oklab(oc[oc[..., 3] > 0][:, :3])[:, 0]); print('章鱼明度中位 %.3f' % OL); bad = 0
T = json.loads((R / '云/docs/砂岩星球/槐树下.json').read_text()); full = np.array(street(folk=False, up=0)); st = {}
for h in WK['houses']:
    i = h['id']; al = None; dk = 0; semi = 0
    for n in ('屋身', '室内', '前墙', '前景'):
        im = hs(i, n)
        if not im: continue
        ph = Image.open(PH / 'houses' / i / '屋身.png').size; a = A(im); semi += int(((a[..., 3] > 0) & (a[..., 3] < 255)).sum()); q = a[a[..., 3] > 0][:, :3]; L = srgb_to_oklab(q)[:, 0] if len(q) else np.ones(1); dk += int((L < .27).sum()); bad += im.size != ph; al = a[..., 3] > 0 if al is None else al | (a[..., 3] > 0)
        if im.size != ph: print('  画布不对', i, n, im.size, ph)
    b = A(hs(i, '屋身')); up = b[:max(8, b.shape[0] - int(h.get('wall', 64)))] if 0 else b[: int(b.shape[0] * .5)]; q = up[up[..., 3] > 0][:, :3]; RL = np.median(srgb_to_oklab(q)[:, 0]); f = A(hs(i, '前墙')); q = f[f[..., 3] > 0][:, :3]; FL = np.median(srgb_to_oklab(q)[:, 0]); st[i] = al, h['at']; print(f'{i:6s} 半透明 {semi} 近黑 {dk}  顶 {RL:.3f}（差 {RL - OL:+.3f}） 墙 {FL:.3f}（差 {FL - OL:+.3f}）')
for l in T['lines']:                                     # 走线：每隔 4 格看脚底那条线离最近的房子上沿差几格
    if not any(k in l['id'] for k in ('缸婆', '面铺', '拉坯', '瓦匠')) or '横板' in l['id'] or '竹架' in l['id'] or '梯脚~瓦匠' in l['id']: continue
    D = []; P = l['points']
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        for x in np.arange(x0, x1, 4):
            y = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
            for al, at in st.values():
                X, Y = int(x - at[0]), int(round(y - at[1]))
                if 0 <= X < al.shape[1] and 0 <= Y < al.shape[0] and al[:, X].any(): D.append((bool(al[min(Y + 1, al.shape[0] - 1), X]), int(x))); break
    print(l['id'], '脚下有东西 %d/%d' % (sum(d for d, _ in D), len(D)), [x for d, x in D if not d])
n = 0
for p in T['props']:
    f = ST / '小物件' / f"{p['id']}.png"
    if f.exists(): n += 1; s = Image.open(f); a = A(s.convert('RGBA'))[..., 3]; ok = s.size == (p['w'], p['h']) and not ((a > 0) & (a < 255)).any(); bad += not ok; ok or print('  小物件不对', p['id'], s.size)
print('小物件', n, '件和 json 一致' if not bad else f'有 {bad} 处不对')
