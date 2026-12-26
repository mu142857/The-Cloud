"""她从屏幕左边走到右边，哪一段脸给前头的东西盖住（sand-key，第 5 轮）。用法和 站三处.py 一样，最后多跟几个号：  挡脸走一遍.py 夹 0 0 晚|早 街04 河02 …
打印：脸盖过三成的几段 [屏幕 x 从, 到]，最重几成。只算镇上的屏，凉沟不算"""
import sys; sys.dont_write_bytecode = True; 号 = sys.argv[5:]; sys.argv = sys.argv[:5]
import json, types, numpy as np; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import 站三处 as Z; M, L = Z.M, Z.L; V, P, G = M.book()
for q in json.loads((Z.夹 / '单.json').read_text()):
    if q['号'] not in 号: continue
    q['时段'] = 'morning' if Z.早 else 'evening'; (cx, cy), (fx, fy) = q['镜头'], q['脚']; 存 = {}; sys.argv = ['town_map.py', '屏', str(cx), str(cy), 'x.png', '--newlook', '--时段', q['时段']]; t = L.R / 'tools/town_map.py'; m = types.ModuleType('镇图'); m.__file__ = str(t); L.exec(L.码(t), m.__dict__); w0 = m.wides; dx, dy = cx - m.X0, cy - m.Y0; 取 = lambda im: np.array(im.crop((dx, dy, dx + 480, dy + 270)).convert('RGB')).astype(int)
    def 前(im, s, o):
        if s == [['main', 8]]: 存['后'] = 取(im)
        w0(im, s, o)
    m.wides = 前; 挡 = np.abs(取(m.whole(False)) - 存['后']).sum(-1) > 40; 记 = {}
    for 向 in (1, -1):
        x, y = int(fx), fy
        while 24 < x - cx < 456:
            if (x - cx) % 4 == 0 and x - cx not in 记:
                a, u, v = L.人(m, {**q, '脚': [x, y]}, P); g = Z.贴(a, u - cx, v - cy)[..., 3] > 127; ys = np.where(g.any(1))[0]; Y = np.arange(270)[:, None]; f = g & (Y >= ys[0] + 13) & (Y <= ys[0] + 29); 记[x - cx] = (f & 挡).sum() / max(f.sum(), 1)
            x += 向
            try: y = M.snap(P, x, y)
            except AssertionError: break
    段 = []
    for x in sorted(记):
        if 记[x] > .3:
            if 段 and x - 段[-1][1] <= 8: 段[-1][1] = x
            else: 段.append([x, x])
    print(q['号'], '走得到', min(记), max(记), '脸盖过三成', 段, '最重', round(max(记.values()), 2), flush=True)
