"""把远景从最西走到最东拼成长条（把关/远景走片.py）以后，收最糟的五处。只挪位置、补接缝、补遮挡，认可过的山和天一格不动。
python3 -B 走片改.py [沙尘 谷西 牛车 坡 石拱 数]  → art/sand_town/远景层次/走片/  和 走片.json；  走片改.py 试装 夹 [暗渠]  → 把图和数摆进夹里，给 把关/远景走片.py --新 夹 看
沙尘：赶集路上看得见的集市镇原来落到身后左边才淡掉，往前挪 挪 格，正好从石拱里看见它，跟着被沙吞掉。两张要一起换，走在桥上的人和旗、烟一起挪
谷西：沙暴散开以后，那座孤石脚下空着、悬在天上，补一道矮沙梁托住；空谷里补一条从赶集路接到远镇的车路，路边一处歇脚的院子
坡：集市东头远坡、近坡的头是一刀切的，改成一截一截错下去的石头"""
import sys, json; from pathlib import Path; import numpy as np; from PIL import Image
import 谷东 as 谷; from 谷东 import rgb2lab, lab2rgb, 云, 暖, 绿; D = 云 / 'art/sand_town'; 出 = D / '远景层次/走片'; 出.mkdir(parents=True, exist_ok=True)
开 = lambda p: np.array(Image.open(D / p).convert('RGBA')); 存 = lambda a, n: Image.fromarray(np.where(a[..., 3:] > 0, a, 0).astype(np.uint8)).save(出 / f'{n}.png', optimize=True)
挪 = 270
def 沙尘():
    a, b = 开('背景/逆光/沙尘.png'), 开('逆光/陶瓦镇/sand_ganji/背景/沙尘_没有小集市.png'); c = np.s_[:62, 1150:1570]
    码 = lambda q: (q[..., 0].astype(int) << 16) + (q[..., 1].astype(int) << 8) + q[..., 2]; 沙 = set(np.unique(np.concatenate([码(b[:, s])[b[:, s, 3] > 0] for s in (np.s_[700:1100], np.s_[1600:1845])])).tolist())
    q = b[c]; 散户 = (q[..., 3] > 0) & ~np.isin(码(q), list(沙)); 散户[58:] = False                       # 镇子两边零散的树和小屋
    净 = b.copy()
    for y in range(58):                                                                             # 它们原来站的地方，拿同一行最近的沙补上
        空 = np.where(散户[y])[0]; 好 = np.where(~散户[y])[0]
        if len(空): 净[y, 1150 + 空] = q[y, 好[np.abs(好[None] - 空[:, None]).argmin(1)]]
    无 = 净.copy(); 有 = 净.copy(); y, x = np.where(散户); 无[y, x + 1150 + 挪] = q[y, x]; 有[y, x + 1150 + 挪] = q[y, x]
    y, x = np.where((a != b).any(-1)); assert (a[y, x, 3] > 0).all(); 有[y, x + 挪] = a[y, x]; 存(有, '沙尘'); 存(无, '沙尘_没有小集市'); print('沙尘 镇', x.min() + 挪, x.max() + 挪, '散户', int(散户.sum()))
# ------------------------------------------------ 谷西，坐标是 河谷.png 里的
W0, W1, V0, V1 = 0, 640, 60, 230
路 = [(0, 163), (70, 157), (150, 145), (215, 130), (285, 120), (355, 113), (415, 101), (480, 95), (545, 91), (600, 89)]
def 谷西():
    a = 开('逆光/集市/背景/河谷.png'); s = a[V0:V1, W0:W1]; h, w = s.shape[:2]; 有 = s[..., 3] > 0; 首 = 有.argmax(0); 底 = np.asarray(rgb2lab(s[..., :3].reshape(-1, 3))).reshape(h, w, 3).copy(); Y, X = np.mgrid[V0:V1, W0:W1].astype(float)
    沙 = np.median(np.stack([底[首[i] + 8:首[i] + 26, i] for i in range(30, 200)]).reshape(-1, 3), 0)
    for i in range(w): 底[:首[i], i] = 沙
    谷.__dict__.update(X0=W0, Y0=V0, w=w, h=h, 底=底, 画=底.copy(), M=np.zeros((h, w), bool), X=X, Y=Y); 谷.噪.__defaults__ = (w,); 放, 方, 噪, 噪2 = 谷.放, 谷.方, 谷.噪, 谷.噪2
    # 后头一道矮沙梁：托住孤石的脚，往东压进大沙坡后头。三级，一级比一级近，顶上断断续续一线亮
    坡顶 = V0 + 首
    for n, (线, 深, sd) in enumerate((([(0, 108), (26, 106), (70, 109), (112, 107), (170, 112)], -.030, 5), ([(0, 121), (40, 117), (64, 119), (120, 124), (170, 122)], -.052, 9), ([(0, 131), (30, 134), (84, 131), (130, 138)], -.026, 15))):
        顶 = np.interp(X[0], *zip(*线)) + 1.6 * 噪(23, sd) + .7 * 噪(5, sd + 1); m = (Y >= 顶[None]) & (Y < 坡顶[None]); t = 深 + .013 * np.sign(噪2(34, 2.6, sd + 2)) * (噪2(20, 5, sd + 3) > -.1); 放(m, t, 暖, .16); 放(m & (Y < 顶[None] + 1) & (噪(9, sd + 4)[None] > -.35), .03)
    # 车路：两道辙，近处宽远处窄，压过的地方浅一点，边上一点影
    中 = np.interp(X[0], *zip(*路)) + 1.1 * 噪(31, 3); 宽 = np.interp(X[0], [0, 200, 420, 600], [5.5, 3.6, 2.2, 1.4]); 地 = Y > 坡顶[None] + 1; u = (Y - 中[None]) / 宽[None]
    放(地 & (np.abs(u) < 1 + .25 * 噪(7, 8)[None]), .018, 暖, .06)
    for c, sd in ((-.62, 21), (.62, 22)): 放(地 & (np.abs(u - c) < np.maximum(.22, .5 / 宽)[None]) & (噪(6, sd)[None] > -.72), -.050, 暖, .22)
    放(地 & (u > 1.05) & (u < 1.05 + 1.1 / 宽[None]) & (噪(11, 25)[None] > -.1), -.030, 暖, .15)
    # 指路的杆子，隔得有长有短，高矮歪正都不一样，头上绑一块布
    for x, 高, 歪, 布 in ((58, 17, 1, 6), (131, 14, 0, 5), (188, 12, -1, 0), (262, 10, 0, 4), (384, 8, 1, 3), (449, 6, 0, 0), (520, 5, 0, 2)):
        脚 = int(np.interp(x, *zip(*路)) - np.interp(x, [0, 600], [6, 2])); 放(方(x, 脚, x + 高 * .8, 脚 + 1), -.045, 暖, .2)
        for i in range(高): 放(方(x + round(歪 * i / 高 * 1.6), 脚 - i - 1, x + round(歪 * i / 高 * 1.6) + (2 if 高 > 13 and i < 高 - 4 else 1), 脚 - i), -.19, 暖)
        t = x + round(歪 * 1.6) + 1
        for i in range(布): 放(方(t + i, 脚 - 高 + (i > 1) + (i > 4), t + i + 1, 脚 - 高 + 3 + (i > 1) - (i == 布 - 1)), (-.07, -.04, -.10)[i % 3], 红, .6)
    # 路边歇脚的院子：一圈矮墙，门口朝路；一间高一间矮，一棵合欢，两顶帐篷，拴着的牲口和卸下来的货
    谷.树(300, 111, 17, 16, 31); 谷.屋(306, 113, 15, 9, None, ((4, 6), (9, 6))); 谷.屋(318, 114, 9, 14, 3, ((3, 11), (6, 11)))
    for x0, x1, 高 in ((288, 297, 4), (297, 304, 5), (309, 326, 5), (326, 336, 3)): 放(方(x0, 117 - 高, x1, 118), -.11 - .012 * (高 % 3), 暖); 放(方(x0, 117 - 高, x1, 118 - 高), .02); 放(方(x0 + 1, 118, x1 + 2, 119), -.05, 暖, .2)
    for x, 脚, 半, 高, sd in ((345, 117, 8, 9, 1), (358, 115, 6, 6, 2)):
        放(方(x - 半, 脚, x + 半 + 4, 脚 + 1), -.05, 暖, .2)
        for i in range(高):
            k = 半 * ((i + 1) / 高) ** 1.25; 行 = 脚 - 高 + i; 放(方(x - k, 行, x + k, 行 + 1), -.045 - .02 * (i % 3 == 0), 暖); 放(方(x + k * .15, 行, x + k, 行 + 1), -.115, 暖)
        放(方(x - 1, 脚 - 高 - 2, x, 脚 - 高), -.17, 暖); 放(方(x - 1, 脚 - 高 * .5, x + 1, 脚), -.2, 暖)
    for x, 脚, 朝 in ((274, 119, 1), (281, 121, -1)):                                                      # 拴着的牲口：高腿，背上驮着东西
        for i, 行 in enumerate(('......##', '..##..##', '.######.', '.#####..', '.#...#..', '.#...#..', '.#...#..')):
            for j, c in enumerate(行[::朝]): c == '#' and 放(方(x + j, 脚 - 7 + i, x + j + 1, 脚 - 6 + i), -.17 + .10 * (i == 2) + .03 * (i == 1), 暖)
        放(方(x, 脚, x + 9, 脚 + 1), -.045, 暖, .2)
    for x, 脚, a_, b_ in ((331, 120, 4, 3), (336, 121, 3, 2), (329, 121, 2, 2), (369, 117, 5, 3)): 放(方(x, 脚 - b_, x + a_, 脚), -.14, 暖); 放(方(x, 脚 - b_, x + a_, 脚 - b_ + 1), -.02); 放(方(x, 脚, x + a_ + 2, 脚 + 1), -.05, 暖, .2)
    画, M = 谷.画, 谷.M; o = np.zeros((h, w, 4), np.uint8); o[..., :3] = np.asarray(lab2rgb(画.reshape(-1, 3))).reshape(h, w, 3); o[..., 3] = M * 255; 存(o, '谷西'); print('谷西', int(M.sum()))
def 牛车():
    """赶集路上那辆小牛车，照院子那么深浅往沙的颜色里靠三成半"""
    a = 开('背景/逆光/赶路_牛车.png'); L = np.asarray(rgb2lab(a[..., :3].reshape(-1, 3))); 沙 = np.array(rgb2lab(np.array([[226, 178, 148]], np.uint8))).reshape(3); a[..., :3] = np.asarray(lab2rgb(L * .65 + 沙 * .35)).reshape(*a.shape[:2], 3); 存(a, '谷西_牛车')
红 = np.array(rgb2lab(np.array([[190, 86, 62]], np.uint8))).reshape(3)
# ------------------------------------------------ 坡头：一截一截错下去
def 错(a, x0, 块, sd, 斜=.32, 全亮=False):
    """块 = [(离头几格, 掉下去几格)…] 从头往东。每一截连着石层整个往下错，截和截之间一道暗缝，高的那截露出一点断面"""
    h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(float); r = np.random.default_rng(sd); o = a.copy(); 有 = a[..., 3] > 0; 顶 = np.where(有.any(0), 有.argmax(0), h)
    波 = lambda 格, s, n: np.interp(np.arange(n), np.r_[-格, np.cumsum(np.random.default_rng(s).uniform(.4, 1.6, int(n / 格 * 3) + 9) * 格)], np.random.default_rng(s + 1).uniform(-1, 1, int(n / 格 * 3) + 10))
    边 = [x0 + d - 斜 * (Y - 110 if h > 200 else Y - 20) * (.6 + .5 * r.uniform()) + 2.6 * 波(9, sd + 7 * i, h)[:, None] + 1.3 * 波(3, sd + 7 * i + 3, h)[:, None] for i, (d, _) in enumerate(块)]
    号 = sum((X >= e).astype(int) for e in 边) - 1; 掉 = np.array([q for _, q in 块] + [0]); 右界 = x0 + 块[-1][0] + 260; 远 = X < 右界; 落 = np.where(号 >= 0, 掉[号], 0)
    # 每一截的顶也不是平的：各歪各的，还掉几个角
    顶歪 = np.zeros((h, w))
    for i in range(len(块) - 1): 顶歪 += np.where(号 == i, np.round((X - x0 - 块[i][0]) * r.uniform(-.10, .16) + 1.6 * 波(5, sd + 90 + i, w)[None]), 0)
    y = (Y - 落 - 顶歪).astype(int); 里 = (y >= 0) & (y < h); y_ = np.clip(y, 0, h - 1); x_ = np.clip(X.astype(int), 0, w - 1)
    头列 = x0 + 块[0][0] + 74; 借 = np.where(X < 头列, np.minimum(x_ + 74, w - 1), x_)                         # 最头上那一截原图是削过的，拿东边一点的石层来用
    新 = a[y_, 借]; 新[~里] = 0; 新[号 < 0] = 0; L = np.asarray(rgb2lab(新[..., :3].reshape(-1, 3))).reshape(h, w, 3).copy(); m = 新[..., 3] > 0
    for i, e in enumerate(边[1:], 1): 近 = (X >= e) & (X < e + 2) & (号 >= i); 面 = (X >= e + 2) & (X < e + 6 + 2 * 波(6, sd + 50 + i, h)[:, None]) & (号 == i); 露 = Y < 顶[None] + 掉[i - 1] + 10; L[近 & m, 0] -= .05; L[面 & m & 露, 0] -= .035
    头 = (X < 边[0] + 5) & (号 == 0); L[头 & m, 0] -= .03
    上 = m & ~np.roll(m, 1, 0); L[上 & (波(7, sd + 77, w)[None] > -.5) & (远 & (号 < len(块) - 1) | 全亮), 0] += .05
    新[..., :3] = np.asarray(lab2rgb(L.reshape(-1, 3))).reshape(h, w, 3); o = np.where(((远 | 全亮) & (X >= x0 - 60))[..., None], 新, a)
    return o, 边[0]
def 坡():
    a = 开('远景层次/厚度/远坡_集.png'); 原 = a.copy(); L = np.asarray(rgb2lab(a[..., :3].reshape(-1, 3))).reshape(*a.shape[:2], 3).copy(); 有 = a[..., 3] > 0; 顶 = np.where(有.any(0), 有.argmax(0), 0); h, w = 有.shape; Y, X = np.mgrid[0:h, 0:w]
    # 顶上那条橄榄色和后头的田一个颜色，看着像透过去的；换成底下那层石头的颜色，只留最上面一线亮。方方正正的缺口磨掉
    东 = X >= 1752; 皮 = 东 & 有 & (Y - 顶[None] < 9) & (L[..., 2] > .045); 石 = np.median(L[东 & 有 & (Y - 顶[None] >= 10) & (Y - 顶[None] < 26)], 0)
    L[皮, 1:] = L[皮, 1:] * .25 + 石[1:] * .75; L[皮, 0] = L[皮, 0] * .5 + (石[0] + .012) * .5; a[..., :3] = np.where((东 & 有)[..., None], np.asarray(lab2rgb(L.reshape(-1, 3))).reshape(h, w, 3), a[..., :3])
    宽 = 13; 平 = np.convolve(np.pad(顶[1752:].astype(float), 宽 // 2, 'edge'), np.ones(宽) / 宽, 'valid'); r = np.random.default_rng(4); k = np.r_[-9, np.cumsum(r.uniform(2, 11, 400))]; 糙 = np.interp(np.arange(w - 1752), k, r.uniform(-1.5, 1.5, 401)); 新顶 = np.round(平 + 糙).astype(int)
    for i in range(1790, w):
        d = 新顶[i - 1752] - 顶[i]; c = a[:, i].copy(); y = np.clip(np.arange(h) - d, 0, h - 1); a[:, i] = c[y]
        if d < 0: a[h + d:, i] = c[h + d:]
    a, _ = 错(a, 1752, [(0, 74), (26, 52), (70, 35), (92, 21), (151, 9), (196, 0)], 12, 全亮=True); a[:, :1600] = 原[:, :1600]; 存(a, '远坡_集')
    b = 开('逆光/集市/背景/近坡_集.png'); 原 = b.copy(); b, _ = 错(b, 3096, [(0, 66), (34, 47), (58, 26), (118, 15), (149, 6), (205, 0)], 41, .22); b[:, :2900] = 原[:, :2900]; 存(b, '近坡_集'); print('坡 好')
def 石拱():
    """石拱单拆一张：近坡_东 里不带它，坡顶照东边那段接过去；石拱 叠在 近坡_东 上头，同一层速度、同一个左上角，暗渠那边不画它"""
    a = 开('远景层次/厚度/近坡_东.png'); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; 地 = 125; m = (Y < 地) & (X < 292) & (a[..., 3] > 0); 拱 = np.where(m[..., None], a, 0); b = a.copy(); b[m] = 0
    for x in range(34, 292):
        y0 = 105; q = a[y0:地, x + 285].copy(); 深 = min(1, (x - 34) / 14); 顶 = np.flatnonzero(q[:, 3]); 顶 = 顶[0] if len(顶) else 地 - y0; 留 = int(round((地 - y0 - 顶) * 深))
        if 留: b[地 - 留:地, x] = q[顶:顶 + 留]
    存(b, '近坡_东'); 存(拱, '石拱'); print('石拱', int(m.sum()))
def 数():
    """接法：sand_jing.json 的 far_new 要改的几样，另存一份 走片.json；试装(J) 照它改一份，给 远景走片.py --新 用"""
    车 = lambda x, sp, 翻, st: dict(layer='谷西', pic='res://planets/art/jing/远新/谷西_牛车.png', w=24, h=8, cells=4, ms=300, start=st, flip=翻, road='谷西路', speed=sp, x=x, mid=12, foot=1, dx=0, when=[53.5, 6, 60], **{'from': 1802, 'to': 2384})
    q = dict(说明='远景走片第 1 轮（sand-far）。坐标都是那一层的', 换图={n: f'远景层次/走片/{n}.png' for n in ('沙尘', '沙尘_没有小集市', '远坡_集', '近坡_集', '近坡_东')}, 去掉的层=['小集市'], 去掉的件=['集市_旗'], 路东_at=[840, 108],
             往右挪=dict(格=挪, 路='桥路', 件=['赶路_牵驴', '赶路_袍子', '赶路_挑担', '赶路_背筐', '赶路_牛车', '远集市_旗', '远集市_烟']),
             添层=dict(name='谷西', pic='res://planets/art/jing/远新/谷西.png', speed=[.25, .06], at=[1802 + W0, 54 + V0], size=[W1 - W0, V1 - V0], 画在='河谷 后头一位', **{'from': 4940}), 石拱=dict(name='石拱', pic='res://planets/art/jing/远新/石拱.png', speed=[.7, .38], at=[4486, 90], size=[937, 295], 画在='近坡_东 后头一位', 只在='地上，暗渠那间不画'), 添路={'谷西路': [[1802 + x, round(54 + float(np.interp(x, *zip(*路))), 1)] for x in range(0, 601, 10)]}, 添件=[车(1990, 2.4, False, 0), 车(2215, 2.0, True, 2)])
    (出 / '走片.json').write_text(json.dumps(q, ensure_ascii=False, indent=1))
def 试装(夹, 地上=True):
    夹 = Path(夹); q = json.loads((出 / '走片.json').read_text()); J = json.loads((云.parent / '云/planets/data/maps/sand_jing.json').read_text()); F = J['far_new']; 名 = lambda t: t['pic'].split('/')[-1][:-4]; d = q['往右挪']
    F['layers'] = [l for l in F['layers'] if l['name'] not in q['去掉的层']]; F['things'] = [t for t in F['things'] if 名(t) not in q['去掉的件']]; next(l for l in F['layers'] if l['name'] == '路东')['at'] = q['路东_at']; F['roads'][d['路']] = [[x + d['格'], y] for x, y in F['roads'][d['路']]]
    for t in F['things']:
        if 名(t) in d['件'] and t['layer'] == '沙尘':
            if 'road' in t: t['x'] += d['格']; t['from'] += d['格']; t['to'] += d['格']
            else: t['at'][0] += d['格']
    F['layers'].insert([l['name'] for l in F['layers']].index('河谷') + 1, q['添层']); 地上 and F['layers'].insert([l['name'] for l in F['layers']].index('近坡_东') + 1, q['石拱']); F['roads'] |= q['添路']; F['things'] += q['添件']; (夹 / 'sand_jing.json').write_text(json.dumps(J, ensure_ascii=False))
    for n in ('沙尘', '沙尘_没有小集市', '谷西', '谷西_牛车', '近坡_集', '近坡_东', '石拱'): Image.open(出 / f'{n}.png').save(夹 / f'jing/远新/{n}.png')
    a = Image.open(云.parent / '云/planets/art/jing/远新/远坡_集_没有集市.png').convert('RGBA'); n = Image.open(出 / '远坡_集.png').convert('RGBA'); a.paste(n.crop((1700, 0, n.width, n.height)), (1700, 0)); a.save(夹 / 'jing/远新/远坡_集_没有集市.png')
if __name__ == '__main__':
    if sys.argv[1:2] == ['试装']: 试装(sys.argv[2], '暗渠' not in sys.argv)
    else: [globals()[n]() for n in sys.argv[1:] or ['沙尘', '谷西', '牛车', '坡', '石拱', '数']]
