"""能进的屋子早上、中午、傍晚各一张，照 scripts/sun_room.gdshader 算，加上屋里的灯（morning.gd 那份 件.json）。凉沟四间照 lianggou.gd：白天图乘「凉沟」、傍晚换图。没有人、没有散着的小东西。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/街影/屋里三段.py 出.png [屋名…] [--新 夹]     --新 夹：夹里有 块_栋.png 就用它当室内
也能 import：屋(名, 段, 室内=None) → RGB 数组"""
import sys, json; from pathlib import Path; sys.dont_write_bytecode = True; sys.path.insert(0, 'tools')
import numpy as np; from PIL import Image, ImageDraw, ImageFont
import sun_bake as B
T = json.loads(Path('data/sun/taowa.json').read_text())['屋']; SUN = json.loads(Path('data/sun.json').read_text()); 光 = json.loads(Path('data/day.json').read_text())['光']; 灯件 = json.loads(Path('art/newlook/lamps/件.json').read_text())
名 = dict(zip(T, '缸婆家 面铺 拉坯铺 瓦匠家 漂姐家 银行 粮水铺 驼叔家 赶鸟人家 车马店 通铺 坯棚 凉了的窑 大缸茶铺 歇脚屋 淘渠人家 糖铺 布庄 罐子铺 敲鼓的家 客栈 菜铺 粮行 送信的家 药铺 老瘪的棚 茶馆'.split()))
沟 = {'sand_lg_an/quan': '泉眼', 'sand_lg_kou/cong': '葱家', 'sand_lg_yao/jie': '两姐妹家', 'sand_lg_yao/lao': '姥姥家'}; 名 |= 沟
def 数(段):
    a, b = SUN['时段']['noon'], SUN['时段']['evening']; l = 光[段]; k = l['几成']
    r = {q: np.array(l.get(q, (np.array(a[q]) * (1 - k) + np.array(b[q]) * k)), float) for q in ('夜', '屋远', '屋灯', '亮', '窗光', '柱光', '窗外天')}
    if not 收: r['屋远'] = np.array(l.get('屋远', 1 - (1 - np.array([.74, .6, .6])) * k), float)
    return r
收 = dict(幂=SUN['屋']['灯收'], 朱=SUN['屋']['朱收'])      # 灯的远近，和 sun_house.gdshaderinc 的 room_at、sun_room.gdshader 一样。None = 12-25 以前的老样子
def 近灯(y): return np.minimum(y * 1.1, 1) ** 收['幂'] if 收 else y
def 热(c, q):
    """刚点上的灯把画照亮几倍。c 0~1"""
    g = c.mean(-1, keepdims=True); hot = np.array(SUN['屋']['新灯']) * np.ones_like(c)
    if 收: hot = hot * np.concatenate([1 - 收['朱'] * ss(.34, .55, c[..., :1]) * ss(.12, .28, c[..., :1] - c[..., 1:2]), np.ones_like(c[..., :2])], -1)
    return hot + (q['亮'] - hot) * ss(.32, .56, g)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
_烘 = {}
def 图(名):
    """游戏里现在那张；成品里换过、还没装的先叠上去（和 屋里的光柱.py 的 现在() 一样）"""
    b, h = 名.split('/'); q = np.array(Image.open(f'art/newlook/areas/{b}/houses/{h}/室内.png').convert('RGBA')); d = Path('..') / T[名]['图'] if 名 in T else None
    for 旧 in ('室内_对前.png', '室内_对二前.png') if d else ():
        if (d / 旧).exists():
            u, v = (np.array(Image.open(d / f).convert('RGBA')) for f in (旧, '室内.png'))
            if u.shape == v.shape == q.shape: m = (u != v).any(-1); q[m] = v[m]
    return q.astype(float)
def 着了(s, 夜, H, W):
    """每一格听离它近的那盏灯点没点，和 sun_house.gdshaderinc 的 lamp_on 一样"""
    Y, X = np.mgrid[:H, :W].astype(float); 全 = 亮 = 0.
    for (x, y, r, *_), 点 in zip(s['晚灯'], s['点']): w = 1 / ((((X - x) ** 2 + (Y - y) ** 2) / r ** 2) ** 2 + .001); 全 = 全 + w; 亮 = 亮 + w * 满(夜, 点)
    return (亮 / 全)[..., None]
满 = lambda 夜, 点: ss(点, min(点 + .04, 午后) if 点 < 午后 else 点 + .04, 夜)      # 灯点上几成，和 sun_house.gdshaderinc 的 lamp_full 一样
def 欠(s, 夜):
    """晚灯还没点，窗外的日光补几成，和 sun.gd 的 _owed 一样"""
    return sum(b * (1 - 满(夜, p)) for p, b in zip(s.get('点', []), s.get('补', []))) * 夜 / 午后
午后 = 光['afternoon']['几成']
def 沟灯(o, 晚, h, k, H, W):
    """凉沟三家：没点灯的那张跟着天色变，灯着了换成照亮的那张，和 lianggou.gd 的 _lit 一样。没有「没点灯」就照旧一张透出来"""
    q = next(q for q in json.loads(Path('data/maps/sand_lg_dusk.json').read_text())['lamps'] if q['n'] == '屋_' + h); p = Path(f'art/newlook/lianggou_dusk/屋_{h}_没点灯.png')
    if '点' not in q or not p.exists(): return o * (1 - k) + 晚[..., :3] * k
    on = 满(k, q['点']); 没 = np.array(Image.open(p).convert('RGBA')).astype(float)[:H, :W, :3] / 255; a = 0. if k * on >= .999 else 1 - (1 - k) / (1 - k * on); o = o * (1 - a) + 没 * a; return o * (1 - k * on) + 晚[..., :3] * k * on
def 屋(n, 段, 室内=None, 晚灯=None, 带灯=True, 旧=False, 秒=0.):
    新光 = n in T and ('束' in T[n] or '斑' in T[n]) and not 旧; a = 图(n) if 室内 is None else 室内.astype(float); 底 = np.array(Image.open(无光 / (n.replace('/', '_') + '.png'))).astype(float) if 新光 else None; a = np.dstack([挪斑(a, 底, 混(T[n].get('斑'), 段), T[n].get('断'))[..., :3], a[..., 3]]) if 新光 else a; H, W = a.shape[:2]; c = a[..., :3] / 255; h = n.split('/')[1]
    if n in 沟:
        f = np.array(光[段].get('凉沟', [1, 1, 1]), float); k = 光[段]['几成']; f = f * (1 + (np.array([.93, .85, .77]) - 1) * k) if h == 'quan' else f; p = Path(f'art/newlook/lianggou_dusk/屋_{h}.png'); d = np.array(Image.open(p).convert('RGBA')).astype(float) / 255 if p.exists() else None
        if d is not None and d.shape[:2] != (H, W): d = d[:H, :W]
        早 = Path(f'art/newlook/lianggou_dawn/屋_{h}.png'); c = np.array(Image.open(早)).astype(float)[..., :3] / 255 if 段 == 'morning' and 早.exists() and 室内 is None else c      # 早上那张（凉沟早上.py）
        o = c * f; o = o if d is None or k == 0 else 沟灯(o, d, h, k, H, W); return np.round(np.clip(o, 0, 1) * 255 * (a[..., 3:] > 127)).astype(np.uint8)
    s = {'晚灯': []} | T[n]
    if 晚灯 is not None: s['晚灯'] = 晚灯
    key = json.dumps([n, s['晚灯']]);
    if key not in _烘: _烘[key] = B.house(s)
    r, at = _烘[key]; P = B.PAD; hh = r.shape[0] // 2; up, lo = r[P:P + H, P:P + W] / 255., r[hh + P:hh + P + H, P:P + W] / 255.
    q = 数(段); x, y = up[..., 2:3], 近灯(lo[..., 1:2]); g = c.mean(-1, keepdims=True)
    if s.get('点') and 晚灯 is None: y = y * 着了(s, q['夜'], H, W)      # 火苗没着，它照的那片墙不亮
    补 = 欠(s, q['夜']) if 晚灯 is None else 0.; 日 = q['窗外天'] * 补 * np.floor((.4 + .6 * lo[..., :1]) * 6 + .5) / 6      # 日光漫进来，整间都有，离窗近的多
    def 染(c):
        g = c.mean(-1, keepdims=True); m = q['屋远'] + (q['屋灯'] - q['屋远']) * np.floor(x * 6 + .5) / 6; hot = 热(c, q); m = m + (hot - m) * np.floor(y * 6 + .5) / 6 * q['夜']
        sky = np.floor(ss(.54, .7, c[..., 1:2]) * 4 + .5) / 4 * (1 - np.clip(x * 2, 0, 1)); m = m + (q['亮'] - m) * sky + 日 * (1 - sky); return np.clip(np.maximum(c * m, np.minimum(c, [.16, .065, .055])), 0, 1)
    m = q['屋远'] + (q['屋灯'] - q['屋远']) * np.floor(x * 6 + .5) / 6; hot = 热(c, q); m = m + (hot - m) * np.floor(y * 6 + .5) / 6 * q['夜']
    sky = np.floor(ss(.54, .7, c[..., 1:2]) * 4 + .5) / 4 * (1 - np.clip(x * 2, 0, 1)); m = m + (q['亮'] - m) * sky + 日 * (1 - sky); 远 = (abs(底[..., 3:] - 245) < 2) * (c[..., 1:2] > .5) * 1. if 新光 else np.zeros((H, W, 1))
    for x0, y0, x1, y1 in T[n].get('外', []): 远[y0:y1, x0:x1] = (np.floor(ss(.30, .42, c[..., 1:2]) * 4 + .5) / 4)[y0:y1, x0:x1]
    m = m + (q['窗外天'] - m) * 远; o = np.clip(np.maximum(c * m, np.minimum(c, [.16, .065, .055])), 0, 1); o = (束光(o, 底, 束在(n, 段), q['柱光'], 秒, T[n].get('断')) if 新光 else o)
    近 = max(0., 1 - abs(束在(n, 段)[0][2] - T[n]['束']['noon'][0][2]) / T[n]['束']['noon'][0][5]) if 新光 and '束' in T[n] else 1.
    for 名_, (dx, dy) in 小件(n):
        for 尾, 几 in (('', 1.), ('_光', 近)):
            p = Path('art/newlook/areas') / n.split('/')[0] / 'props' / (名_ + 尾 + '.png')
            if not p.exists() or 几 <= 0: continue
            t = np.array(Image.open(p).convert('RGBA')).astype(float) / 255; C = np.zeros((H, W, 4)); x0, y0 = max(dx, 0), max(dy, 0); x1, y1 = min(dx + t.shape[1], W), min(dy + t.shape[0], H)
            if x1 <= x0 or y1 <= y0: continue
            C[y0:y1, x0:x1] = t[y0 - dy:y1 - dy, x0 - dx:x1 - dx]; z = 染(C[..., :3])
            if 新光 and not 尾: z = 束光(z, np.full((H, W, 4), 250.), [[*b[:6], b[6] * (1 - 近), 0] for b in 束在(n, 段)], q['柱光'], 断=T[n].get('断'))
            z = np.clip(z, 0, 1); k = (C[..., 3:] > .5) * 几; o = o * (1 - k) + z * k
    o = o * 255
    ox, oy = T[n]['在']; bx, by = 块在(n)
    for e in 灯件 if 带灯 else []:
        if e.get('时') == '晚' and 光[段]['几成'] < e['晚']: continue
        if e.get('时') not in ('常', '晚') or e['层'] != '屋里': continue
        u, v = e['在'][0] - ox, e['在'][1] - oy; t = np.array(Image.open(f"art/newlook/lamps/{e['图']}.png").convert('RGBA')).astype(float); fx = e.get('框'); w = t.shape[1] // e['格']; t = t[fx[1]:fx[1] + fx[3], fx[0]:fx[0] + fx[2]] if fx else t[:, e.get('起', 0) * w:e.get('起', 0) * w + w]
        x0, y0, x1, y1 = max(u, 0), max(v, 0), min(u + t.shape[1], W), min(v + t.shape[0], H)
        if x1 <= x0 or y1 <= y0: continue
        t = t[y0 - v:y1 - v, x0 - u:x1 - u]; z = o[y0:y1, x0:x1]; o[y0:y1, x0:x1] = np.minimum(z + t[..., :3] * (t[..., 3:] > 0) * e.get('露', 1.), 255) if e['加'] else np.where(t[..., 3:] > 127, t[..., :3], z)
    return np.round(o * (a[..., 3:] > 127)).astype(np.uint8)
_走 = {}; 新图 = json.loads(Path('data/maps/sand_new.json').read_text())['blocks']
def 小件(n):
    块, h = n.split('/')
    if 块 not in _走: p = Path(f'art/areas/{块}/walk.json'); _走[块] = json.loads(p.read_text()) if p.exists() else {}
    w = _走[块]; 新 = 新图.get(块, {}); 角 = 新.get('houses', {}).get(h, {}).get('at'); 角 = 角 or (T[n]['在'] if n in T and 块 == 'sand_huaishu' else None)      # 屋子换过图的，屋角照新的算
    在 = {v['id']: v['at'] for v in w.get('houses', [])}
    if 角: 在[h] = 角
    return [(p.get('file', p['id']), (p['at'][0] - 在[h][0], p['at'][1] - 在[h][1])) for p in w.get('props', []) if p.get('house') == h and h in 在]
无光 = Path('art/newlook/shafts')      # 游戏里现在用的那份
鼓 = lambda 进, X: max(进, 1) if 进 < 3 else 进 + np.floor(1.6 * np.sin(X * .55) + 1.2 * np.sin(X * .23 + 2) + .5)
def 底下(断, X, Y):
    o = np.zeros(np.broadcast(X, Y).shape, bool)
    X = X + np.floor(1.1 * np.sin(Y * 1.3) + .5)
    for l, u, y, 进 in 断 or []: o |= (X >= l) & (X < u) & (Y >= y + max(进, 1))
    return o
def 漏过(b, 断, X, Y):
    """从 (X, Y) 顺着光往回找，碰没碰到挡光的顶面（taowa.json「断」：左、右、高、照进去几格）。和 sun_house.gdshaderinc 的 past() 一样"""
    ax, ay, bx, by, w0, w1 = b[:6]; o = np.ones(np.shape(X))
    if w0 < 0 or not 断: return o
    落 = max(by - ay, 1.); 宽 = lambda t: w0 + (w1 - w0) * np.clip(t, 0, 1); t = (Y - ay) / 落; r = np.clip((X - ax - (bx - ax) * t) / 宽(t), -.5, .5)
    for l, u, y, 进 in 断:
        s = (y - ay) / 落
        if s >= 0: x = ax + (bx - ax) * s + r * 宽(s); o = np.where((Y >= y + 鼓(进, X)) & (x >= l) & (x < u), np.minimum(o, max(-进, 0.)), o)
    return o
def 束光(o, bare, 束, 柱光, 秒=0, 断=None):
    """光柱，和 sun_room.gdshader 的 shafts 一样。o = 乘过颜色的画（0~1），bare = 无光那张。起宽写成负的 = 从侧墙的窗横着进来；多亮写成负的 = 从楼板缝漏下来，断成三条"""
    H, W = o.shape[:2]; Y, X = np.mgrid[:H, :W].astype(float); 物 = np.abs(bare[..., 3] - 250) < 2; 洞 = np.abs(bare[..., 3] - 245) < 2; 毛 = 3.4 * np.sin(X * .11 + Y * .05 + 1) + 2.6 * np.sin(Y * .17 - X * .07) + 2.2 * np.sin(X * .31 + np.sin(Y * .23) * 1.6)
    for b_ in 束:
        ax, ay, bx, by, w0, w1, 亮, 斑 = b_; 过 = 漏过(b_, 断, X, Y) if np.hypot(bx - ax, by - ay) > 1 else 1. - 底下(断, X, Y)
        板 = 亮 < 0; 横 = w0 < 0; 亮 = abs(亮); w0 = abs(w0); 长 = max(np.hypot(bx - ax, by - ay), 1.); ux, uy = (bx - ax) / 长, (by - ay) / 长
        if 横: t = ((X - ax) * ux + (Y - ay) * uy) / 长; d = -(X - ax) * uy + (Y - ay) * ux
        else: t = (Y - ay) / max(by - ay, 1); d = X - (ax + (bx - ax) * t)
        if 长 <= 1: 亮柱 = 0.                                                    # 起落在一处：只有落地的光斑
        else: 亮柱 = 亮
        k = np.clip(t, 0, 1); w = w0 + (w1 - w0) * k; 边 = np.abs(d) * (1 if 横 else uy ** .5); 里 = (t >= 0) & (t <= 1.02) & (np.abs(d) <= w / 2) & ~洞 & (过 > 0)
        外 = np.hypot(np.maximum(边 - w / 2, 0), np.maximum(np.maximum(-t, t - 1), 0) * 长) + 毛 * .8; g = np.floor(np.exp(-np.maximum(外, 0) / 24) * (.3 + .7 * k) * 亮柱 * 6 + .5) / 6 * ~洞 * 过
        o = o + (g * np.where(物, .6, 1.))[..., None] * 柱光 * np.array([.085, .062, .050])
        if 板 and w1 < 13: 里 &= ~((d >= -1.2) & (d < .6))
        elif 板:
            圈 = 边 + 毛 * .35; o = o + (((圈 < 14) * .6 + (圈 < 24) * .4) * (t >= 0) * (t <= 1.02) * 亮 * 过)[..., None] * 柱光 * np.array([.20, .135, .03]); 里 &= ~(((d >= -9) & (d < -7)) | ((d >= -4) & (d < -1.5)) | ((d >= 2) & (d < 5.5)))
        淡 = np.clip((.92 - o @ [.333, .333, .334]) / .59, 0, 1) * 亮柱 * 过; 芯 = 里 & (np.abs(d + w * .12) <= w * .22)
        灰 = 0.
        for n_ in (0, 1): mx, my = np.mod(X - np.floor(秒 * (.3 + .4 * n_) + 1.5 * np.sin(秒 * .35 + n_ * 2)) + 71 * n_, 289), np.mod(Y + np.floor(秒 * (.7 + .8 * n_)) + 71 * n_, 289); 粒 = (np.sin(mx * 12.9898 + my * 78.233) * 43758.5453) % 1; 灰 = 灰 + (粒 >= .993) * ss(.1, .7, np.sin(秒 * .8 + 粒 * 9173 % 1 * 6.283))
        o = o + (里 * 淡 * 灰)[..., None] * 柱光 * np.array([.18, .14, .09])
        o = o + (里 * 淡)[..., None] * 柱光 * (np.array([.19, .145, .09]) + 芯[..., None] * np.array([.10, .075, .04]) + 物[..., None] * np.array([.16, .13, .09]))
        for l, u, y, 进 in 断 or []: 顶 = (里 & (进 < 3) & (Y == y) & (X >= l) & (X < u))[..., None] * .8 * 亮柱 * 过[..., None]; o = o * (1 - 顶) + 柱光 * np.array([.97, .85, .60]) * 顶
        if 斑 > 0:
            e = ((X - bx) / 斑) ** 2 + ((Y - by - .5) / 2.9) ** 2 + 毛 * .035; f = (e < 1) & (Y <= by + 1) & (过 > 0); s = np.array([.62, .50, .36]) + np.array([.38, .50, .64]) * 亮; 几 = np.minimum(过 * 1.5, 1)[..., None]; 亮色 = np.where((e < .38)[..., None], np.array([.97, .91, .74]), np.array([.91, .73, .41])) * 柱光 * s; o = np.where(f[..., None], o * (1 - 几) + 亮色 * 几, o)
    return np.clip(o, 0, 1)
def 混(b, 段):
    if not b: return None
    k = 光[段]['几成']; f = lambda u, v: [f(p, q) for p, q in zip(u, v)] if isinstance(u, list) else u + (v - u) * k
    return b[段] if 段 in b else f(b['noon'], b['evening'])
def 束在(n, 段): return 混(T[n].get('束'), 段) or []
def 挪斑(a, 底, 滑, 断=None):
    """地上的光斑挪着画，和 sun_room.gdshader 的 slip 一样"""
    o = 底.copy(); dx, k, c = 滑 or (0, 1, 0); H, W = 底.shape[:2]; X = np.arange(W); u = np.floor((X - c) / k + c - dx + .5).astype(int); 行 = (u >= 0) & (u < W); u = np.clip(u, 0, W - 1)
    m = (底[:, u, 3] == 240) & 行[None] & ((底[..., 3] == 255) | (底[..., 3] == 240)); m &= ~底下(断, X[None], np.arange(H)[:, None]); o[m] = a[:, u][m]; return o
def 块在(n): return 0, 0
def 量(n, 室内=None, 晚灯=None):
    L = lambda v: v.astype(float) @ [.299, .587, .114]; z = [屋(n, t, 室内, 晚灯) for t in ('morning', 'noon', 'evening')]; a = z[1].any(-1); l = [L(v)[a] for v in z]
    色 = [v[a].mean(0) for v in z]; 暗 = 屋(n, 'evening', 室内, [], 带灯=False) if n not in 沟 else z[2]; 照 = float((L(z[2]) - L(暗))[a].clip(0).mean())
    return dict(早中=float(np.abs(z[0].astype(int) - z[1])[a].mean()), 中晚=float(np.abs(z[2].astype(int) - z[1])[a].mean()), 平均=[round(float(v.mean())) for v in l], 散=[round(float(v.std())) for v in l], 灯添=照, 早红蓝=round(float(色[0][0] / 色[0][2]), 2), 午红蓝=round(float(色[1][0] / 色[1][2]), 2), 晚红蓝=round(float(色[2][0] / 色[2][2]), 2))
def 片(出, 要, 新=None, 列=3):
    f = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 12); 格 = []
    for n in 要:
        i = None if not 新 or not (Path(新) / (n.replace('/', '_') + '.png')).exists() else np.array(Image.open(Path(新) / (n.replace('/', '_') + '.png')).convert('RGBA')); z = [屋(n, t, i) for t in ('morning', 'noon', 'evening')]; h, w = z[0].shape[:2]
        W = Image.new('RGB', (3 * w + 8, h + 18), (12, 8, 8)); [W.paste(Image.fromarray(v), (k * (w + 4), 16)) for k, v in enumerate(z)]; ImageDraw.Draw(W).text((2, 1), 名[n] + ' ' + n, (230, 200, 170), f); 格.append(W)
    格.sort(key=lambda g: g.width); 行 = []; x = y = 高 = 0; 宽 = 1900; 位 = []
    for g in 格:
        if x + g.width > 宽: y += 高 + 8; x = 高 = 0
        位.append((g, x, y)); x += g.width + 14; 高 = max(高, g.height)
    O = Image.new('RGB', (宽, y + 高), (12, 8, 8)); [O.paste(g, (a, b)) for g, a, b in 位]; O.save(出); return O.size
if __name__ == '__main__':
    A = sys.argv[1:]; 新 = A[A.index('--新') + 1] if '--新' in A else None; A = [a for i, a in enumerate(A) if a != '--新' and (i == 0 or A[i - 1] != '--新')]; 要 = A[1:] or list(名); print(片(A[0], 要, 新))
