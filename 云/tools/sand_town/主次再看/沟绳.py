"""凉沟最近那层挂大叶子和鸟窝的横绳：左右两头都断在画面里（左头打了个结悬在半空）。横着接长试过，黑绳横穿菜台和茶棚，更乱。
改成两根老藤，从葡萄桥底（这一层别的藤也都从那儿垂下来）直直吊到叶子和鸟窝上头，横绳不要了。
还有远层「横绳上一丛」：第十九趟把它挂的那根绳拿掉了，藤的顶切平了悬着，整丛从表里去掉。只读游戏里的图，结果放 云/art/sand_town/主次再看/沟/。
python3 -B 沟绳.py [往右挪几格]"""
import sys, json; from pathlib import Path; sys.dont_write_bytecode = True
import numpy as np; from PIL import Image; from scipy import ndimage as N; from scipy.interpolate import PchipInterpolator
根 = Path(__file__).resolve().parents[4]; 游 = 根 / 'cloud_steam/art/newlook/lianggou'; 出 = 根 / '云/art/sand_town/主次再看/沟'; X0, Y0, W, H = 470, 552, 500, 800
色 = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in ('120904', '1a0f06', '23160a', '311f10', '3b2715', '45301b', '857244')], np.uint8)
def 藤(o, P, w0, w1, seed, 亮=1.):
    """一根老藤：P 是走的线。两股拧着，粗细不匀，左上受光断断续续一条"""
    P = np.array(P, float); t_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, t_[-1], 80); P = np.stack([PchipInterpolator(t_, P[:, 0])(u), PchipInterpolator(t_, P[:, 1])(u)], 1); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, d[-1], .5); r = np.random.default_rng(seed); 晃 = lambda k, a: np.interp(s, np.arange(0, s[-1] + 2 * k, k), r.uniform(-a, a, len(np.arange(0, s[-1] + 2 * k, k))))
    x = np.interp(s, d, P[:, 0]) + N.gaussian_filter1d(晃(46, 3.4), 30); y = np.interp(s, d, P[:, 1]); 半 = np.interp(s, [0, d[-1]], [w0, w1]) / 2 + 晃(9, .5); tx, ty = np.gradient(x), np.gradient(y); l = np.hypot(tx, ty); nx, ny = -ty / l, tx / l; 照 = 晃(17, 1)
    for i in range(len(s)):
        for t in np.arange(-半[i], 半[i] + .01, .5):
            X, Y = int(x[i] + nx[i] * t), int(y[i] + ny[i] * t); u = t / 半[i]; 左 = u * np.sign(nx[i] or 1)      # 左 < 0：朝画面左边
            if not (0 <= X < W and 0 <= Y < H): continue
            k = 3.0 - 2.0 * 左 + (1.0 if (s[i] / 5.5 + 左 * .9) % 2 < 1 else -.6); o[Y, X] = [*色[int(np.clip(k, 0, 5))], 255]
            if 左 < -.72 and 照[i] * 亮 > .22: o[Y, X, :3] = 色[6]
def 叶(o, 源, x, y, 翻): b = 源[:, ::-1] if 翻 else 源; h, w = b.shape[:2]; m = b[..., 3] > 0; o[y:y + h, x:x + w][m] = b[m]
if __name__ == '__main__':
    dx = int(sys.argv[1]) if len(sys.argv) > 1 else 0; 出.mkdir(parents=True, exist_ok=True); o = np.zeros((H, W, 4), np.uint8)
    d = json.load(open(游 / '踩上去会动/前藤.json')); z = np.array(Image.open(游 / '踩上去会动/前藤.png').convert('RGBA')); q = {v['name']: v for v in d['vines']}; X = lambda v: v - X0; Y = lambda v: v - Y0
    藤(o, [(X(619), 0), (X(614), 330), (X(620), Y(1236))], 5, 7, 3); [藤(o, L, 4, w, k) for k, (L, w) in enumerate((([(X(619), Y(1228)), (X(598), Y(1252)), (X(552), Y(1272)), (X(535), Y(1290)), (X(531), Y(1297))], 4.4), ([(X(619), Y(1230)), (X(616), Y(1262)), (X(609), Y(1290)), (X(610), Y(1307))], 7), ([(X(620), Y(1230)), (X(645), Y(1256)), (X(676), Y(1290)), (X(674), Y(1318))], 6)), 5)]
    藤(o, [(X(907), 0), (X(913), 300), (X(908), 640), (X(909), Y(1300))], 5, 8, 9); [藤(o, L, 5, 6, k) for k, L in ((21, [(X(909), Y(1292)), (X(901), Y(1310)), (X(901), Y(1332))]), (22, [(X(909), Y(1292)), (X(918), Y(1310)), (X(919), Y(1332))]))]
    丛 = []                                  # 从旁边两根藤上取整丛的小叶子：一行行看，只剩藤那么窄的地方分开
    for n in ('近处一根', '近处二根'):
        x, y, w, h = q[n]['cell']; 块 = z[y:y + h, x:x + w]; 宽 = (块[..., 3] > 0).sum(1); 段, 数 = N.label(宽 > 7)
        for (r,) in N.find_objects(段):
            if 14 <= r.stop - r.start <= 70 and r.start > 20 and 宽[r].max() > 18: e = 块[r].copy(); e[e[..., 0] >= e[..., 1]] = 0; l_, k_ = N.label(e[..., 3] > 0, np.ones((3, 3))); e[l_ != 1 + np.argmax([(l_ == i + 1).sum() for i in range(k_)])] = 0; c = np.flatnonzero(e[..., 3].any(0)); 丛.append(e[:, c[0]:c[-1] + 1])
    丛.sort(key=lambda e: -e.shape[0]); print('小叶子丛', [e.shape[:2] for e in 丛])
    for i, cx, cy, 翻 in ((0, 619, 556, 0), (3, 613, 668, 1), (1, 615, 760, 1), (4, 613, 905, 0), (2, 619, 1070, 1), (1, 909, 553, 0), (4, 913, 676, 0), (2, 914, 820, 1), (0, 910, 965, 1), (3, 909, 1150, 0)): e = 丛[i % len(丛)]; 叶(o, e, X(cx) - e.shape[1] // 2, Y(cy), 翻)
    x, y, w, h = q['大叶子一丛']['cell']; 块 = z[y:y + h, x:x + w]; l, n = N.label(块[..., 3] > 0, np.ones((3, 3)))
    for i, b in enumerate(N.find_objects(l), 1):
        if b[0].stop < 48 and (l[b] == i).sum() < 160: 块[l == i] = 0; print('去掉旧绳结的碎渣', b[1].start, b[0].start)      # 原来绳上的结留在这一格里的边角
    t = 块[28:62, 157:172]; t[t[..., 0] >= t[..., 1]] = 0      # 吊叶子的两根细线，原来系在横绳上
    Image.fromarray(z).save(出 / '前藤.png'); d['vines'] = [v for v in d['vines'] if v['name'] != '横绳上一丛']
    for v in d['vines']:
        if v['name'] in ('大叶子一丛', '鸟窝'): v['at'][0] += dx; v['mid'] = [k + dx for k in v['mid']]
    Image.fromarray(o).save(出 / '半腰_12_吊藤.png'); (出 / '前藤.json').write_text(json.dumps(d, ensure_ascii=False))
    (出 / '件.json').write_text(json.dumps({'n': '半腰_12_吊藤', 'pic': 'res://art/newlook/lianggou/半腰_12_吊藤.png', 'size': [W, H], 'cells': 1, 'at': [X0 + dx, Y0], 'speed': [1.6, 1], 'ref': 1000, 'edge': [952, 1000], '_说明': '顶掉 半腰_12_前景近'}, ensure_ascii=False))
