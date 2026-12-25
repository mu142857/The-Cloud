"""查 逆光/ 这套图：每个能去到的镜头位置都盖满；没有半透明；层的右边底边不露；没有冷色；相邻三屏里近坡、远坡没有一模一样的一段；小件的帧数对得上。"""
from 逆光看 import *
J = json.loads((OUT_ / '层.json').read_text())['层']; A = {q['名']: rdp(OUT_ / f"{q['名']}.png") for q in J}; bad = []
for q in J:
    a = A[q['名']]; m = a[..., 3] > 0
    if not set(np.unique(a[..., 3])) <= {0, 255} or a.shape[1] > 8192: bad.append(('半透明或太宽', q['名']))
    if q.get('叠亮'): print(q['名'], a.shape[1::-1], '叠亮，四边有光的格数', [int(e.sum()) for e in (m[0], m[-1], m[:, 0], m[:, -1])]); q['名'] == '光晕' and m[:20].any() and m[0].any() and bad.append(('光晕顶上还有光',)); continue
    lab = rgb2lab(a[m][:, :3]); C = np.hypot(lab[:, 1], lab[:, 2]); h = np.degrees(np.arctan2(lab[:, 2], lab[:, 1])) % 360; cold = float(((h > 110) & (h < 330) & (C > .02)).mean() * 100); print(q['名'], a.shape[1::-1], q['速'], '%.1f MB' % (a.size / 1e6), len(np.unique(a[m][:, :3], axis=0)), '色，冷色 %.2f%%' % cold); cold > .1 and bad.append(('冷色', q['名'], cold))
n = 0
for cx in list(range(-2060, 4140, 120)) + [3660, 4140]:
    for cy in range(-290, 481, 30):
        n += 1; s = np.zeros((270, 480), bool)
        for q in J:
            if q.get('叠亮'): continue
            a = A[q['名']]; x, y = q['x'] - round((cx - CX0) * q['速'][0]), q['y'] - round((cy - CY0) * q['速'][1]); h, w = a.shape[:2]
            if x > 0 or x + w < 480 or y + h < 270 and q['名'] != '天' and y + h > 0 and not (q['名'] == '远山'): bad.append(('露边', q['名'], cx, cy))
            y0, y1 = max(0, y), min(270, y + h)
            if y1 > y0: s[y0:y1] |= a[y0 - y:y1 - y, -x:-x + 480, 3] > 0
        if not s.all(): bad.append(('漏底', cx, cy, int((~s).sum())))
# 重复：把每层顶边的轮廓切成 48 宽的小段，三屏以内找几乎一样的
for nm in ('远坡', '近坡'):
    m = A[nm][..., 3] > 0; c = np.where(m.any(0), m.argmax(0), 999).astype(float); L_ = lum(A[nm]); W = 48; R = []
    for i in range(0, len(c) - W, 24):
        for j in range(i + W, min(i + 1440, len(c) - W), 4):
            u, v = c[i:i + W], c[j:j + W]
            if u.max() < 900 and v.max() < 900 and np.ptp(u) > 6 and np.abs((u - u.mean()) - (v - v.mean())).mean() < .9:
                a = np.stack([L_[int(u[k]) + 3:int(u[k]) + 27, i + k] for k in range(W)]); b = np.stack([L_[int(v[k]) + 3:int(v[k]) + 27, j + k] for k in range(W)])
                if a.shape == b.shape and np.corrcoef(a.ravel(), b.ravel())[0, 1] > .8: R.append((i, j))
    print(nm, '轮廓和夹层都像的段', len(R), R[:4]); R and bad.append(('重复', nm, R[:3]))
JJ = json.loads((OUT_ / '件.json').read_text())
for j in JJ['件'] + JJ['件_跟着淡']:
    a = rdp(OUT_ / f"{j['名']}.png"); (a.shape[1], a.shape[0]) != (j['帧宽'] * j['帧数'], j['帧高']) and bad.append(('帧', j['名'])); set(np.unique(a[..., 3])) <= {0, 255} or bad.append(('件半透明', j['名']))
print(n, '个镜头位置；', 'PASS' if not bad else f'FAIL {len(bad)} {bad[:8]}')
