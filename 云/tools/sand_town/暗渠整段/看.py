"""把 待审 里的补丁照游戏的接法叠进去拍一屏（借 把关/连着走.py 和 town_map.py，不写 云/planets）。
  python3 -B 看.py 输出.png 脚x 脚y [noon/morning/evening] [--净 不带主角和最前面那层] [--旧 不叠补丁]"""
import sys, json, types, tempfile; from pathlib import Path; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / '把关')); A = sys.argv[1:]; sys.argv = ['看']
import 连着走 as W, 打磨 as M; from PIL import Image; import numpy as np
V, P, G = M.book(); 根 = H.parents[2] / 'art/sand_town/暗渠整段/待审'; 夹 = 根 / '坑和管'
前移 = {}      # 想试前景新位置时填：{'图名': (at, ref)}，None 是拿掉。渔网、吊灯、石拱 12-25 已经在 sand_jing.json 里挪好了
闸 = ('关', 0); 格_ = lambda k: 闸[1] if k.get('态') == '抬' else k['格'] * 14 // 24
def 落光(L):                                                   # 井口的光改成落在管子上：用 sand-light 的 街影/格栅光.py 现算，图只放临时文件夹，不写回
    sys.path.insert(0, str(H.parent / '街影')); import 格栅光 as K
    管 = [int(q) for q in json.loads((夹 / '位置.json').read_text())['光']['怎么来'].split()[-2:]]; g = K.画(K.洞在(), 管); 临 = Path(tempfile.gettempdir())
    for k in ('x1', 'x2'):
        w = next(w for w in L if w['pic'].endswith(f'光柱_{k}.png')); a = np.array(Image.open(W.R / w['pic'].removeprefix('res://planets/')).convert('RGBA')); x, y = w['at']; X, Y = np.meshgrid(np.arange(a.shape[1]) + x, np.arange(a.shape[0]) + y); 里 = (X >= 1740) & (X < 1940) & (Y < -1116); u, v = X - 1720, Y + 1400
        n = np.where((里 & (v < g.shape[0]))[..., None], g[np.clip(v, 0, g.shape[0] - 1), np.clip(u, 0, g.shape[1] - 1)], 0); a[里, :3] = n[里]; a[里, 3] = np.where(n[里].any(-1), 255, 0); f = 临 / f'看_光柱_{k}.png'; Image.fromarray(a).save(f); w['pic'] = 'res://planets/' + str(f)
def 拍(f, x, y, 段='noon', 净=False, 旧=False, 镜=None):
    开_ = Image.open
    def 开图(p, *k):                                            # 岔渠底三只罐口是一张图，最右那只正在闸板的凹槽里：拍的时候当它抹掉了（原图归 sand-houses）
        im = 开_(p, *k)
        if 旧 or not str(p).endswith('岔渠底_罐口.png') or not (根 / '闸板').exists(): return im
        im = im.convert('RGBA'); im.paste((0, 0, 0, 0), (100, 0, im.width, im.height)); return im
    try: Image.open = 开图; return 拍_(f, x, y, 段, 净, 旧, 镜)
    finally: Image.open = 开_
def 拍_(f, x, y, 段, 净, 旧, 镜):
    y = M.snap(P, x, y); cx, cy = 镜 or W.镜(V, G, x, y); old = sys.argv; sys.argv = ['town_map.py', '屏', str(cx), str(cy), '/dev/null', '--newlook', '--时段', 段]; t = W.R / 'tools/town_map.py'; m = types.ModuleType('t'); m.__file__ = str(t)
    try:
        exec(W.码(t), m.__dict__)
        if not 旧:
            L = m.J['wide']; 落光(L)
            for n_, v_ in 前移.items():                               # 前景试新位置：None 是拿掉，不然是 (at, ref)
                for w in [w for w in L if w['pic'].split('/')[-1] == n_ + '.png' and '/前/' in w['pic']]: L.remove(w) if v_ is None else w.update(at=list(v_[0]), ref=v_[1])
            for w in [w for w in L if w['layer'] == '水' and w['pic'].split('水_')[-1][:2] in ('x1', 'x2', 'x3')]:      # 重算过倒影的水：整条水剪成游戏里那样一段一段
                b = w['pic'].split('水_')[-1][1]; q_ = H.parents[2] / f'art/sand_town/逆光/暗渠/sand_qu_x{b}'
                if not (q_ / '水_0.png').exists(): continue
                o_ = json.loads((H.parents[2] / f'art/sand_town/逆光/暗渠/sand_qu_x{b}/位置.json').read_text())['动画']['水']; u, v = w['at'][0] - 640 - (int(b) - 1) * 1200 - o_['x'], w['at'][1] + 1400 - o_['y']; 条 = Image.new('RGBA', (w['size'][0] * 8, w['size'][1])); [条.paste(Image.open(q_ / f'水_{i}.png').convert('RGBA').crop((u, v, u + w['size'][0], v + w['size'][1])), (i * w['size'][0], 0)) for i in range(8)]
                老 = Image.open(W.R / w['pic'].replace('res://planets/', '')).convert('RGBA'); p_, r_ = max(2870 - w['at'][0], 0), min(3005 - w['at'][0], w['size'][0])      # 深井的盖子没推开：井底下那片碎光还没有，用游戏里压平的
                if b == '2' and p_ < r_ and 老.size == 条.size: [条.paste(老.crop((i * w['size'][0] + p_, 0, i * w['size'][0] + r_, w['size'][1])), (i * w['size'][0] + p_, 0)) for i in range(8)]
                f_ = Path(tempfile.gettempdir()) / ('看_' + Path(w['pic']).name); 条.save(f_); w['pic'] = 'res://planets/' + str(f_)
            for 份 in sorted(p for p in 根.iterdir() if (p / '位置.json').exists()):
                件 = json.loads((份 / '位置.json').read_text())
                for n, k in 件.items():
                    if '镇' not in k or k.get('态', 闸[0]) != 闸[0]: continue      # 闸：('关', 0)、('抬', 第几格)、('开', 0)
                    if '开着' in k and 闸[0] != '关': k['镇'] = k['开着'] if 闸[0] == '开' else [k['镇'][0], k['镇'][1] - 件['涌水']['板抬多高'][闸[1]]]
                    f_ = 份 / f'{n}.png'
                    if '格' in k: f_ = Path(tempfile.gettempdir()) / f'看_{n}.png'; Image.open(份 / f'{n}.png').crop((格_(k) * k['大小'][0], 0, (格_(k) + 1) * k['大小'][0], k['大小'][1])).save(f_)
                    已 = [w for w in L if n == '护墙' and w['layer'] == '渠_护墙']      # 护墙重垒过，轮廓跟装进游戏的那张不一样：原地换掉，不能叠
                    if 已: 已[0].update(at=k['镇'], size=k['大小'], pic='res://planets/' + str(f_)); continue
                    L.append(dict(at=k['镇'], size=k['大小'], pic='res://planets/' + str(f_), layer='main', look='new', over=k.get('over', ['cliff', 1])))
                s = 件['小东西']
                挪过 = json.loads((W.R / 'data/maps/sand_new.json').read_text())['blocks']['sand_qu_x1'].get('props', {}).get('漂来的木箱', {}).get('at', [0])[0] > 790      # sand-build 已经在游戏里挪好了，别再挪一遍
                for b in m.B: b['w']['props'] = [p for p in b['w']['props'] if p['id'] not in s['拿掉']]; [p.update(at=[p['at'][0] + int(s['挪'][p['id']][3:]), p['at'][1]]) for p in b['w']['props'] if p['id'] in s['挪'] and not 挪过]
        w0 = m.wides; q = dict(脚=[x, y], 时段=段)
        def 前(im, s, o):
            if any(k[0] == '最前' for k in s):
                if 净: return
                if s == [['最前', 0]]: a, u, v = W.人(m, q, P); c = Image.fromarray(a); c = m.dim(c, m.EVE['地下色'] if y < -900 else m.WORLD) if 段 == 'evening' else c; im.alpha_composite(c, (int(u - m.X0), int(v - m.Y0)))
            w0(im, s, o)
        m.wides = 前; dx, dy = cx - m.X0, cy - m.Y0; im = m.whole(False).crop((dx, dy, dx + 480, dy + 270)).convert('RGB')
    finally: sys.argv = old
    if f: im.save(f)
    return im, (cx, cy)
if __name__ == '__main__': print(拍(A[0], int(A[1]), int(A[2]), next((a for a in A if a in ('noon', 'morning', 'evening', 'afternoon')), 'noon'), '--净' in A, '--旧' in A)[1])
