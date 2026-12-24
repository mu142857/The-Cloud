"""镇里两屏公用：拼镜头、存层、影子。画法借 land/标杆.py 的山和石柱、land/浮雕.py 的打光，只读。"""
import sys, json; from pathlib import Path; HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'land'), str(HERE.parent)]
import 拼镇 as T, 拼 as PI; from 标杆 import *; from 标杆 import Relief as R0; from 镇库 import t_lime, t_rammed, t_wood, jar as pjar, prop_png, P_JAR, P_BOWL, P_VAT, P_POT, Pad, CLAY, BISQ, basket, drip
MB = OUT / '标杆_镇里'; ML = MB / '_层'; MP = MB / '_preview'; MI = MB / '件'; SP = dict(远一=.16, 远二=.30, 后二=.60, 后一=.82, 最前=1.35); C0 = 2590
off = lambda n, cx: round((C0 - cx) * (1 - SP.get(n, 1.)))      # 慢层：本屏里的位置 + cx + off = 图里的 x
SPLIT = dict(粮仓=(('liang', -9999, 900), ('tuo', 900, 9999)), 缸婆=(('gang', -9999, 186), ('mian', 186, 9999)), 拉坯铺=(('pi', -9999, 884), ('yan', 884, 9999)))      # 一处两栋：影、沉、墙 按房子分开存，进屋只淡掉那一栋
def msave(a, x0, y0, n):
    im = Image.fromarray(np.ascontiguousarray(a)) if not isinstance(a, Image.Image) else a; k = n.split('_')
    if len(k) == 2 and k[0] in SPLIT and k[1] in ('影', '沉', '墙'):
        for i, u, v in SPLIT[k[0]]:
            if u - x0 >= im.width or v <= x0: continue
            c = im.crop((max(u - x0, 0), 0, min(v - x0, im.width), im.height)); bb = c.getbbox(); f = ML / f'{n}_{i}.png'
            if bb: c.crop(bb).save(f); f.with_suffix('.json').write_text(json.dumps([int(x0 + max(u - x0, 0) + bb[0]), int(y0 + bb[1])]))
    im.save(ML / f'{n}.png'); (ML / f'{n}.json').write_text(json.dumps([int(x0), int(y0)]))
def mload(n): p = ML / f'{n}.png'; return (Image.open(p).convert('RGBA'), *json.loads(p.with_suffix('.json').read_text())) if p.exists() else None
def isave(im, x, y, n, z, note=''):                     # 单独的一件：图、左上角、画在哪一层
    f = MB / '件.json'; J = json.loads(f.read_text()) if f.exists() else {}; bb = im.getbbox(); im = im.crop(bb); im.save(MI / f'{n}.png'); J[n] = dict(x=int(x + bb[0]), y=int(y + bb[1]), w=im.width, h=im.height, 层=z, 说明=note); f.write_text(json.dumps(J, ensure_ascii=False, indent=1))
def items(): f = MB / '件.json'; return [(Image.open(MI / f'{n}.png').convert('RGBA'), d['x'], d['y'], d['层']) for n, d in json.loads(f.read_text()).items()] if f.exists() else []
BGD = OUT / '背景'
def back(cx, cy, w=480, h=270):                         # 背景用 sand-far 的那一套（层.json 里写着速度）
    im = Image.new('RGBA', (w, h))
    for q in json.loads((BGD / '层.json').read_text())['层']:
        a = BG_.setdefault(q['名'], Image.open(BGD / f"{q['名']}.png").convert('RGBA')); x, y = q['x'] - round((cx + 2060) * q['速'][0]), q['y'] - round((cy - 199) * q['速'][1]); [T.put(im, a, x + k * a.width, y) for k in (range(-1, 6) if q.get('左右循环') else (0,))]
    return im
BG_ = {}
P_ = lambda im, a, x, y: T.put(im, a, int(x), int(y))
def strip(new=True, octo=(), op=None):                           # 整条镇子，槐树下这一块按新的叠法
    im = Image.new('RGBA', (T.W, T.H)); order = ['sand_zhenxi', 'sand_yaopo', 'sand_tukeng', 'sand_tu_xi', 'sand_tu_zhong', 'sand_tu_dong', 'sand_lan_xi', 'sand_lan_dong']; L = lambda n: (q := mload(n)) and new and P_(im, q[0], q[1] + T.X0, q[2] + T.Y0)
    for n in ('cliff', 'upper', 'lower', 'main'):
        for k in order: (TOWN / k / f'{n}.png').exists() and T.q(im, TOWN / k / f'{n}.png', *RECT[k][:2])
        T.q(im, PI.LAND / f'{n}.png', 0, 0)
        if n == 'upper': L('崖影'); L('街后')
        if n == 'lower': L('树影'); [L(f'{p}_后') for p in PLACE]; new and [P_(im, a, x + T.X0, y + T.Y0) for a, x, y, z in items() if z == '屋后']; L('下街_沉'); L('叠顶'); L('叠顶_沉')
        if n == 'main': L('剖影')
    h_ = im.crop((T.X0, T.Y0, T.X0 + GW, T.Y0 + GH)); [PI.house(h_, h, wall=h['id'] != op) for h in PI.WALK['houses']]; al = PI.WALK['props']; FD = {q['id'] for q in PI.D_['props'] if q.get('fade_with') == op} if op else (); PI.WALK['props'] = [q for q in al if q['id'] not in FD]; PI.props(h_); PI.WALK['props'] = al; im.paste(h_, (T.X0, T.Y0))
    for k, n, x, y in (('sand_zhenxi', 'che', 1050, 233), ('sand_yaopo', 'pu', -28, 564), ('sand_yaopo', 'peng', 198, 186), ('sand_yaopo', 'yao', 370, 350)): [T.q(im, OUT / n / f'{a}.png', x + RECT[k][0], y + RECT[k][1]) for a in ('屋身', '室内', '前墙') if not (n == op and a == '前墙')]
    for p in T.T2['props']:
        n, x, y = p['id'], p['x'] - p['w'] / 2 - OX, round(p['foot']) - p['h'] - OY; f = next(TOWN.glob(f'*/props/{n}.png'), None)
        if op and op in (p.get('fade_with'), p['at'] if p.get('inside') else 0): continue
        if f: T.q(im, f.with_name(f'{n}_影.png'), x, y); T.q(im, f, x, y)
        elif p['at'] not in ('yao', 'pu', 'che') and (OUT / '小物件' / f'{n}.png').exists(): T.q(im, OUT / '小物件' / f'{n}.png', x, y)
    IT = items() if new else []; [P_(im, a, x + T.X0, y + T.Y0) for a, x, y, z in IT if z == '影下']; keep = im.crop(RB(op)) if op else None; L('墙根'); L('树根'); [L(k) for k in ('屋影_面铺', '屋影_拉坯铺')]; [L(f'{p}_{q}{e}') for p in PLACE for q in ('影', '沉', '墙') for e in ([f'_{i[0]}' for i in SPLIT[p]] if p in SPLIT else [''])]; op and (im.paste(keep, RB(op)[:2]), L(f'屋里_{op}_物'), inprops(im, op), L(f'屋里_{op}_影'), L(f'屋里_{op}_光')); [P_(im, a, x + T.X0, y + T.Y0) for a, x, y, z in IT if z == '人后']
    for o in octo: PI.person(im, 'octo', o[0] + T.X0, o[1] + T.Y0, 0, False)
    [P_(im, a, x + T.X0, y + T.Y0) for a, x, y, z in IT if z == '人前']; L('脚边'); [L(f'{p}_前') for p in PLACE]; return im
def RB(i):                                              # 一间屋的外框（整条图里的像素）
    r = [q['rect'] for q in PI.D_['rooms'] if q['id'] == i] or [[a['rect'][0] - 1960, a['rect'][1] - 460, *a['rect'][2:]] for a in D2['rooms'] if a['id'] == i]; x, y, w, h = map(int, r[0]); return (x + T.X0 - 4, y + T.Y0, x + w + T.X0 + 4, y + h + T.Y0)
D2 = json.loads((CLOUD / 'docs' / '砂岩星球' / '陶瓦镇其余部分.json').read_text())
def inprops(im, i):                                     # 屋里能变身的小物件
    for D, dx, dy in ((PI.D_, 0, 0), (D2, 1960, 460)):
        for q in D['props']:
            if not (q.get('inside') and q['at'] == i): continue
            f = next((c for c in (PI.PROPS / f"{q['id']}.png", OUT / '小物件' / f"{q['id']}.png", PI.AREA / 'props' / f"{q['id']}.png", *TOWN.glob(f"*/props/{q['id']}.png")) if c.exists()), None)
            if f: a = Image.open(f).convert('RGBA'); T.put(im, a, round(q['x'] - dx - a.width / 2) + T.X0, round(q['foot'] - dy) - a.height + T.Y0)
            else: print('没找到小物件', q['id'])
def view(st, cx, cy, new=True, front=True):
    s = back(cx, cy)
    for n in (('远一', '远二') if cx > 1500 else ()) + ('后二', '后一') if new else ():
        b = layer_far(n); [P_(s, a, round(x - C0 - (cx - C0) * SP[n]), y - cy) for a, x, y in b]
    s.alpha_composite(st.crop((cx + T.X0, cy + T.Y0, cx + T.X0 + 480, cy + T.Y0 + 270)))
    for n in FADE if new and front else ():
        k = fade(n, cy); q = k > 0 and mload(n)
        if q: a = q[0].copy(); a.putalpha(a.getchannel('A').point(lambda v: round(v * k))); P_(s, a, round(q[1] - C0 - (cx - C0) * SP['最前']), q[2] - cy)
    return s
# 最前两张随镜头高度慢慢淡：(淡入从, 淡入到, 淡出从, 淡出到)，镜头 y = 屏幕上沿。大缸的平底在 y 505，镜头 y 235 起露出来，所以 234 前淡完；藤的横枝在 y 157，所以 165 以下不出现
FADE = dict(最前_上街=(-9999, -9999, 0, 30), 最前_树下=(165, 185, 206, 234))
def fade(n, cy):
    a, b, c, d = FADE[n]; f = lambda t: (t := min(max(t, 0), 1)) * t * (3 - 2 * t); return min(1 if cy >= b else f((cy - a) / (b - a)), 1 if cy <= c else f((d - cy) / (d - c)))
def layer_far(n):                                       # 远处两层：碎瓦坡那边的也放进来，看接不接得上
    r = []; f = OUT / '标杆_碎瓦坡' / '_层' / f'{n}.png'
    if f.exists(): r.append((Image.open(f).convert('RGBA'), *json.loads(f.with_suffix('.json').read_text())))
    return r + ([q] if (q := mload(n)) else [])
PLACE = ('坡顶', '车马店', '通铺', '粮仓', '鸽子房', '竹架', '缸婆', '面铺', '拉坯铺', '龙窑', '晒场')      # 每处四张：后（房子后面）、影、墙（贴在房子上）、前（玩家前面）
VW = dict(上街=(170, 0), 树下=(330, 197)); OC = [(470, 180), (486, 399)]
def up4(im, p): im.convert('RGB').resize((1920, 1080), 0).save(p)
# ---- 影子：平涂的半透明，只有三档深浅，边是叶子、瓦的形状
SHC = (54, 28, 50)
def shimg(lv, alphas=(0, 62, 104, 146)): a = np.zeros((*lv.shape, 4), np.uint8); a[..., :3] = SHC; a[..., 3] = np.array(alphas, np.uint8)[np.clip(lv, 0, len(alphas) - 1)]; a[lv <= 0] = 0; return a
def leafy(X, Y, seed, a=6., b=2.4): return a * bnoise(X, Y, 15, 11, seed) + b * bnoise(X, Y, 5, 4, seed + 1) + b * .5 * bnoise(X, Y, 2.6, 2.3, seed + 2)
class Relief(R0):
    def ink(s, **k): s.light(**k); return s.paint(None)
DK = lambda L=.31, C=.034, h=22: Mat(L, C, h, .4, (6, 6), lo=-3, hi=3)      # 压在镜头边上的暗东西
OC[:] = [(438, 180), (518, 399)]
