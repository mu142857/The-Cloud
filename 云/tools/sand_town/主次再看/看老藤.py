"""她走过，两根老藤带着叶子、鸟窝荡，放进真画面里。python3 -B 看老藤.py 出.gif 从x 到x 脚y [走完再等几秒]（沟坐标）。藤照 老藤.py 的 条，画面照 lianggou_look.py，镜头跟着她。"""
import sys, io, math, contextlib; from pathlib import Path; sys.dont_write_bytecode = True
出, x0, x1, 脚, 等 = Path(sys.argv[1]).resolve(), *map(float, sys.argv[2:5]), float(sys.argv[5]) if len(sys.argv) > 5 else 2.
H = Path(__file__).resolve(); sys.argv = ['x']; 根 = H.parents[4]
import importlib.util; sp = importlib.util.spec_from_file_location('老藤', H.parent / '老藤.py'); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
import os, numpy as np; from PIL import Image; os.chdir(根 / 'cloud_steam'); sys.path.insert(0, 'tools'); import hang_rest
条们 = [L.条(v) for v in L.d['vines'] if v['layer'] == '近']; 层 = L.d['layers']['近']; 原藤 = hang_rest.vines
def 新藤(n):
    if n != '近': return 原藤(n)
    o = []
    for c in 条们:
        u, t, w, h = c.d['cell']; g = L.S[t:t + h, u:u + w]; q = c.show(); r = np.floor(np.interp((np.arange(h) + c.d['at'][1] - c.d['hold']) / 24, np.arange(c.n), q) + .5).astype(int); a = np.zeros((h, w + 40, 4), np.uint8)
        for k in range(h): a[k, 20 + r[k]:20 + r[k] + w] = g[k]
        o.append((Image.fromarray(a), [层['at'][0] + c.d['at'][0] - 20, c.d['at'][1]]))
    return o, 层['speed']
hang_rest.vines = 新藤
src = Path('tools/lianggou_look.py').read_text().replace('G = B["gou"]; AT', 'G = B["gou"]; G["front"] = [q for q in G["front"] if q["n"] != "半腰_12_前景近"]; AT', 1); code = compile(src, str(Path('tools/lianggou_look.py').resolve()), 'exec')
草 = []; 掉过 = -99.; 帧 = []; 向 = 1 if x1 > x0 else -1; 走 = abs(x1 - x0) / 150
for i in range(int((走 + 等) * 10)):
    for k in range(6):
        t = (i * 6 + k) / 60; x = x0 + 向 * min(t, 走) * 150; cam = x - 200
        for c in 条们: c.step(1 / 60, (x + 60 - cam + (cam - 1000) * 1.6, 脚), 向 * 150 if t < 走 else 0)
        for q in 草:                                                     # 窝沿掉的细草，照 vines.gd 的 _fall
            q[2] += 1 / 60
            if q[2] >= 0: q[1][1] = min(q[1][1] + 1.5, 46); q[1][0] += (14 * math.cos(q[2] * 4.2 + q[3]) - q[1][0]) * .05; q[0][0] += q[1][0] / 60; q[0][1] += q[1][1] / 60
        for c in 条们:
            if 'straw' in c.d and abs(c.show()).max() > 3 and t - 掉过 > 9: 掉过 = t; 草 += [[[c.d['at'][0] + s[0], c.d['at'][1] + s[1]], [向 * 9., 6.], -.25 * j, j * 2.1] for j, s in enumerate(c.d['straw'])]
    p = str(出) + '.tmp.png'; sys.argv = ['x', p, str(round(cam)), str(round(脚 - 203)), '--脚', str(round(x)), str(round(脚))]
    with contextlib.redirect_stdout(io.StringIO()): exec(code, {'__name__': '__main__', '__file__': str(Path('tools/lianggou_look.py').resolve())})
    图 = Image.open(p).convert('RGB')
    for q in 草:
        if q[2] < 0: continue
        a = .9 * math.sin(q[2] * 3.4 + q[3])
        for j in range(7):
            u, v = math.floor(q[0][0] + math.cos(a) * (j - 3)) - 60 - round((round(cam) - 1000) * 1.6), math.floor(q[0][1] + math.sin(a) * (j - 3)) - round(脚 - 203)
            if 0 <= u < 480 and 0 <= v < 270: 图.putpixel((u, v), [(59, 39, 21), (105, 80, 50)][j >= 3])
    帧.append(图); os.remove(p)
帧 = [f.resize((960, 540), 0).quantize(200, dither=0) for f in 帧]; 帧[0].save(出, save_all=True, append_images=帧[1:], duration=100, loop=0); print(len(帧), '张')
