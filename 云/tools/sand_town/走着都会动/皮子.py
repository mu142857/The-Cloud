"""西街皮子棚：四张皮子各有各的快慢，三处绳头也接风，她走过去带一下（sand-touch，12-25）。
python3 -B 皮子.py 出.gif    拿真屏幕当底（town_map.py 一屏），动法就是 swing.py 的 strips、pose 加上 sway.gd _feel() 的那一份
装的时候照 `挂`、`快慢` 两行改 cloud_steam/tools/swing.py，见 副本_走着都会动/swing.py_皮货棚.md"""
import json, math, os, subprocess, sys, tempfile; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np; from PIL import Image
C = Path(__file__).resolve().parents[4]; S = C / 'cloud_steam'; 图 = C / '云/art/sand_town/集市街上/遮挡三样/皮货棚.png'; sys.path[:0] = [str(S / 'tools'), str(C / '云/tools/sand_town/门/主角推算')]
挂 = [28, [("摆", [13, 9, 44, 62], 9, 1.8), ("摆", [45, 9, 71, 53], 9, 1.6), ("摆", [78, 9, 111, 66], 9, 1.8), ("摆", [112, 9, 129, 43], 9, 1.4), ("布", [5, 11, 7, 17], 11, 1.3), ("布", [75, 9, 76, 13], 9, 1.2), ("布", [134, 7, 135, 10], 7, 1.1)]]
快慢 = [28, 25, 33, 19, 13, 12, 11]                        # 各件晃一个来回几拍：最大的那张慢，最小的快，绳头更快
def 拆():
    import swing; swing.HANG['皮货棚'] = 挂; 留, [(片, 在, 大, 数)] = swing.strips('皮货棚', Image.open(图).convert('RGBA'))
    for b, p in zip(数['bits'], 快慢): b['period'] = round(p * .1, 2)
    return swing, 留, 片, 在, 大, 数
def 底(X, Y, 有):
    """town_map.py 一屏；有 = False 就把皮货棚两张换成空的"""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); (t / 'w.py').write_text('''
import sys, runpy; from PIL import Image as I
有 = %r; o = I.open
def g(p, *a, **k):
    m = o(p, *a, **k); return m if 有 or not str(p).split('/')[-1] in ('皮货棚.png', '皮货棚_动.png') else I.new('RGBA', m.size)
I.open = g; sys.argv = sys.argv[1:]; sys.path.insert(0, 'tools'); runpy.run_path(sys.argv[0], run_name='__main__')''' % 有)
        subprocess.run([sys.executable, '-B', str(t / 'w.py'), 'tools/town_map.py', '屏', str(X), str(Y), str(t / 'a.png'), '--newlook'], check=True, stdout=subprocess.DEVNULL, cwd=S); return np.array(Image.open(t / 'a.png').convert('RGB'))
棚 = (6338, 254)                                            # 左上角在镇上哪儿（sand_jing.json）
class 带:
    """sway.gd 的 _feel()：她碰着哪件，哪件荡几下自己停"""
    def __init__(s, 数, 在): s.q = 数['bits']; s.o = (棚[0] + 在[0], 棚[1] + 在[1]); s.p = [[0., 0.] for _ in s.q]; s.on = [False] * len(s.q); s.最大 = [0.] * len(s.q)
    def 步(s, f, x, y, vx):
        for i, b in enumerate(s.q):
            软 = b['kind'] == '布'; w = math.tau / (b['period'] * (.55 if 软 else .7)); 多 = min(max(b['long'] * (.14 if 软 else .09), 1.5), 7. if 软 else 5.); l, t = s.o[0] + b['at'][0], s.o[1] + b['at'][1]; p = s.p[i]
            on = l < x + 9 and l + b['cell'][2] > x - 9 and t < y and t + b['cell'][3] > y - 62
            if on and not s.on[i] and abs(vx) > 15: p[1] += math.copysign(多 * w * min(max(abs(vx) / 150, .4), 1.5), vx)
            s.on[i] = on; p[1] -= (w * w * p[0] + 2 * (.2 if 软 else .11) * w * p[1]) * f; p[0] = min(max(p[0] + p[1] * f, -多 * 1.5), 多 * 1.5); s.最大[i] = max(s.最大[i], abs(p[0]))
            if abs(p[0]) < .15 and abs(p[1]) < .15 * w: p[:] = [0., 0.]
if __name__ == '__main__':
    sys.argv[1] = os.path.abspath(sys.argv[1]); os.chdir(S)
    X, Y = 6168, 184; 空, 满 = 底(X, Y, False), 底(X, Y, True); d = np.argwhere((空 != 满).any(-1)); print('棚子露出来的', (d.min(0)[::-1] + (X, Y)).tolist(), (d.max(0)[::-1] + (X, Y)).tolist())
    swing, 留, 片, 在, 大, 数 = 拆(); 身 = 带(数, 在); print([(b['kind'], b['cell'], b['late'], b['period']) for b in 数['bits']])
    from importlib import util as U; 老 = np.array(Image.open(S / 'art/jing/新/集/皮货棚.png').convert('RGBA')); 比 = []
    for v in range(115):                                    # 这一屏给棚子染成什么颜色：照现在装着的那张学
        for u in range(140):
            if 老[v, u, 3] and 0 <= 棚[0] + u - X < 480 and 0 <= 棚[1] + v - Y < 270 and (空[棚[1] + v - Y, 棚[0] + u - X] != 满[棚[1] + v - Y, 棚[0] + u - X]).any(): 比.append(满[棚[1] + v - Y, 棚[0] + u - X] / np.maximum(老[v, u, :3], 1.))
    比 = np.median(np.array(比), 0); print('染', 比.round(3)); 染 = lambda im: Image.fromarray(np.dstack([np.clip(np.array(im)[..., :3] * 比, 0, 255).astype(np.uint8), np.array(im)[..., 3]]))
    import emu as E; from gd2py import V2, L as GL
    地 = lambda u: 368 - (u - 棚[0] - 7) * .157                 # 街面往东高，照三根柱脚量的
    她 = E.g['Body'](); 她.ground_x = 棚[0] - 400; 她.ground = GL([地(棚[0] - 400 + i) for i in range(1100)]); 她.facing = 1; 她.put(V2(棚[0] - 70., 地(棚[0] - 70.) - 1.)); 走 = 0.; F = []; x = 棚[0] - 70.; f = 1 / 60; t = 0.; vx = 0.
    for k in range(60 * 9):
        t += f; 向 = 1 if t < 2.4 else 0 if t < 4.6 else -1 if t < 6.4 else 0; 快 = 150 if t < 4.6 else 225; vx += max(-9., min(9., 向 * 快 - vx)); x += vx * f; 脚 = 地(x); 身.步(f, x, 脚, vx); 她.facing = 向 or 她.facing; 她.walk(f, V2(x, 脚 - 1.), vx, 向, False); 走 += f
        if k % 6: continue
        im = Image.fromarray(空).convert('RGBA'); im.alpha_composite(染(留), (棚[0] - X, 棚[1] - Y))
        for b, p in zip(数['bits'], 身.p): b['kick'] = p[0]
        im.alpha_composite(染(swing.pose(片, 大, 数, t + 20, 棚[0] + 在[0], None, 1.)), (棚[0] + 在[0] - X, 棚[1] + 在[1] - Y)); o = E.frame(她, 走); im.alpha_composite(Image.fromarray(np.where(o[..., 3:] > 127, o, 0).astype(np.uint8)), (int(她.px) - 92 - X, int(她.py) - 100 - Y)); F.append((im, x, vx, t))
    G = [im.convert('RGB').crop((80, 60, 400, 240)).resize((960, 540), 0) for im, *_ in F]; pal = G[0].quantize(255); q = [i.quantize(palette=pal, dither=0) for i in G]; q[0].save(sys.argv[1] + '.gif', save_all=True, append_images=q[1:], duration=100, loop=0); print('带到最歪几格', [round(v, 1) for v in 身.最大])
