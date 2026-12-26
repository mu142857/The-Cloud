"""把主角和居民放进屋里，照 sun_body.gdshader、hero_sun.gdshader 屋里那一支上色，看跟墙搭不搭。不出成品，只看图。
在 cloud_steam 下 import：拼(屋名, 段, [(谁, x, 脚底y, 朝向, 动作)…], 新) → RGB 数组。谁 = "主角" 或 art/patrol 里的名字，x、y 是屋子自己图里的坐标。新 = False 是没有光柱照人的老样子"""
import sys, json, math; from pathlib import Path; sys.dont_write_bytecode = True
_在这 = Path(__file__).resolve().parent; sys.path[:0] = [str(_在这), str(_在这.parents[2] / 'art/sand_town/主角/_design')]
import numpy as np; from PIL import Image
import 屋里三段 as R, sun_bake as B, hero_sim, stage
表 = json.loads(Path('data/sun/taowa.json').read_text()); 表 = 表['屋'] | 表.get('只照人', {})      # 凉沟三家只照人，屋里的画不归它
种 = R.SUN['种类']; 屋 = R.SUN['屋']; 边 = lambda 段: {k: np.array(R.光[段].get(k, R.SUN['时段']['noon'][k] if 段 != 'evening' else R.SUN['时段']['evening'][k]), float) for k in ('亮边', '侧边')}
lab, rgb, tone = stage.lab, stage.rgb, stage.tone
def 主角(朝=1):
    h = hero_sim.Hero(lambda x, y: y >= 200, 300, 199, 朝)
    for _ in range(3): h.last = h.paint(3 / 60)
    im = h.last.copy(); return im if 朝 > 0 else im[:, ::-1], (92 if 朝 > 0 else 91, 100)
def 人(谁, 朝, 动, 格=0):
    b = json.loads(Path(f'art/patrol/{谁}/{谁}.json').read_text()); p = Path(f'art/patrol/{谁}/{谁}_素.png'); t = np.array(Image.open(p if p.exists() else str(p).replace('_素', '')).convert('RGBA')); f = b['anims'][动]['frames'][格]; w, h = b['frame']; c = b['cols']
    im = t[f // c * h:f // c * h + h, f % c * w:f % c * w + w].copy(); ax, ay = b['anchor']; return (im, (ax, ay + 1)) if 朝 > 0 else (im[:, ::-1], (w - 1 - ax, ay + 1))
def 束里(n, 段, X, Y):
    """人站的这一点在不在光柱里、多亮。和 sun_house.gdshaderinc 的 shaft_at() 一样"""
    o = np.zeros(X.shape)
    for ax, ay, bx, by, w0, w1, 亮, _ in (R.混(表[n].get('束'), 段) or []):
        vx, vy = bx - ax, by - ay; far = math.hypot(vx, vy)
        if far <= 1: continue
        ux, uy = vx / far, vy / far; 横 = w0 < 0; t = ((X - ax) * ux + (Y - ay) * uy) / far if 横 else (Y - ay) / max(vy, 1); d = (Y - ay) * ux - (X - ax) * uy if 横 else X - (ax + vx * t); w = abs(w0) + (w1 - abs(w0)) * np.clip(t, 0, 1); o = np.maximum(o, (t >= 0) * (t <= 1.02 + 0.25 * (not 横)) * (abs(d) < w / 2) * abs(亮) * R.漏过((ax, ay, bx, by, w0, w1), 表[n].get('断'), X, Y))
    return o
居民 = dict(跟墙=.48, 晚灯=(1.30, .93, .66), 半边=.42, 柱亮=.86, 柱色=(1.0, .88, .70))
她 = dict(跟墙=0., 晚灯=(1.10, .94, .76), 半边=.30, 柱亮=1.0, 柱色=(1.0, .89, .70))                     # 她平常的颜色不动：不跟着墙暗，只在灯旁边、光柱里变
_表 = {}
def 光表(n):
    if n not in _表: _表[n] = B.house({'晚灯': []} | 表[n])
    return _表[n]
def 灯着(s, 夜, X, Y):
    """每一点听离它近的那盏灯点没点，和 sun_house.gdshaderinc 的 lamp_on 一样"""
    if not s.get('点'): return np.ones(X.shape)
    全 = 着 = 0.
    for (x, y, r, *_), 点 in zip(s['晚灯'], s['点']): w = 1 / ((((X - x) ** 2 + (Y - y) ** 2) / r ** 2) ** 2 + .001); 全 = 全 + w; 着 = 着 + w * R.满(夜, 点)
    return 着 / 全
def 上色(n, 段, im, feet, 种类, 新=True):
    k = 种[种类]; a = im[..., 3] > 127; c = im[..., :3].astype(float); l = lab(c); H, W = a.shape; yy, xx = np.mgrid[:H, :W]; X, Y = feet[0] + xx, feet[1] + yy; up = feet[3] - yy
    r, at = 光表(n); hh = r.shape[0] // 2; P = B.PAD; r = r.copy(); r[hh:, :, 0] = np.maximum(r[hh:, :, 0], r[hh:, :, 2]); q = R.数(段); 欠 = R.欠(表[n], q['夜'])
    def 亮(dx=0):
        x, y = np.clip(X + dx + P, 0, r.shape[1] - 1), np.clip(Y + P, 0, hh - 1); 常, 晚, 天 = r[y, x, 2] / 255., R.近灯(r[y + hh, x, 1] / 255.) * q['夜'] * 灯着(表[n], q['夜'], X + dx, Y), r[y + hh, x, 0] / 255. * q['窗光'] + .35 * 欠 * (1 - r[y + hh, x, 0] / 255.); return np.clip(np.maximum(np.maximum(常, 晚), 天), 0, 1), np.maximum(常, 晚), np.maximum(晚 - 常, 0)
    b, 暖, 新灯 = 亮(); 调 = 她 if 种类 == '主角' else 居民; 右, 左 = 亮(9)[0], 亮(-9)[0]; s = 右 - 左; z = lambda dx, dy: np.pad(a, 2)[2 + dy:2 + dy + H, 2 + dx:2 + dx + W]; top = ~z(0, -1)
    脸 = (种类 == '主角') & (up > 34) & (up < 51) & (c[..., 0] > c[..., 2] + 40) & (c[..., 1] < 95) & (c[..., 0] < 180)
    影, 晒 = np.array(k['影'], float), np.array(k['晒'], float); 暗 = tone(l, 影 * np.array([.86, 1, 1, 1, 1, 1])); 暗 = np.where(脸[..., None], tone(l, 影), 暗); 明 = tone(l, 晒)
    if 种类 == '主角': 明 = 明 + np.array([0, .016, .026]) * 暖[..., None]
    if 新:                                                                    # 灯、窗在哪一边，那半边身子亮，另半边暗
        在 = lambda dx: float(max((R.近灯 if j else float)(r[int(np.clip(feet[1] + feet[3] - 30 + P, 0, hh - 1)) + j * hh, int(np.clip(feet[0] + feet[2] + dx + P, 0, r.shape[1] - 1)), i] / 255.) * k_ for i, j, k_ in ((2, 0, 1), (1, 1, q['夜']), (0, 1, q['窗光']))))
        偏 = np.clip((在(22) - 在(-22)) * 2.5, -1, 1); b2 = np.clip(b + 调['半边'] * 偏 * np.clip((xx - feet[2]) / 12., -1, 1) * np.minimum(b * 2.5, 1), 0, 1)
    else: b2 = b
    v = (np.floor(b2 * 6 + .5) / 6)[..., None]; o = rgb(暗 * (1 - v) + 明 * v)
    if 新: o = o * (1 + (q['屋远'] - 1) * 调['跟墙'] * (1 - 暖[..., None])) * (1 + (np.array(屋['人灯']) - 1) * (暖 - 新灯)[..., None]) * (1 + (np.array(调['晚灯']) - 1) * 新灯[..., None])
    else: o = o * (1 + (np.array(屋['人灯']) - 1) * 暖[..., None])
    自 = 表[n].get('人色')                                                    # 凉沟三家：人用自己的颜色乘，和 sun_house.gdshaderinc 的 own_at() 一样
    if 自: 灯份 = np.clip(新灯[..., None] / np.maximum(v, .01), 0, 1); o = c * (np.array(自['暗']) * (1 + (自['夜'] - 1) * q['夜']) * (1 - v) + (np.array(自['亮']) * (1 - 灯份) + np.array(自['灯']) * 灯份) * v)
    天淡 = 1 + (np.array(q['柱光']) - 1) * .35; 边暖 = np.clip(新灯 / np.maximum(b, .01), 0, 1)[..., None]
    e = ((s > .01) & ~z(1, 0)) | ((s < -.01) & ~z(-1, 0)) | (top & (up > k['头'])); e = e & (b > .25) & (up > 8); g = (.75 * np.minimum(b * 1.3, 1))[..., None]; o = np.where(e[..., None], o * (1 - g) + (np.array(屋['人边']) if not 自 else np.array(自['边']) * 天淡 * (1 - 边暖) + np.array(屋['人边']) * 边暖) * g, o)
    if 新:
        f = 束里(n, 段, X, Y); g = (np.floor(f * 6 + .5) / 6)[..., None]; 照 = rgb(tone(l, np.array(k['柱'], float) * np.array([调['柱亮'], 1, 1, 1, 1, 1]))) * q['柱光'] * np.array(调['柱色']); 照 = c * np.array(自['柱']) * 天淡 if 自 else 照; o = o * (1 - g) + 照 * g; e2 = top & (f > .2); g = g * .8; o = np.where(e2[..., None], o * (1 - g) + (np.where((up > k['头'])[..., None], 边(段)['亮边'], 边(段)['侧边']) if not 自 else np.array(自['边']) * 天淡) * g, o)
    if 种类 == '主角':
        眼 = np.zeros(a.shape, bool)
        for p in ((220, 150, 50), (245, 201, 92)): 眼 |= abs(c - p).max(-1) < 3
        o[眼] = c[眼]
    return np.clip(o, 0, 255), a
def 染(n, 段, 块, x, y):
    """一小块平色的东西（小凳）在屋里这一点是什么颜色，照 sun_room.gdshader，不当成窗外的天"""
    r, _ = 光表(n); hh = r.shape[0] // 2; P = B.PAD; h, w = 块.shape[:2]; q = R.数(段); 常 = r[y + P:y + P + h, x + P:x + P + w, 2:3] / 255.; 晚 = R.近灯(r[y + P + hh:y + P + hh + h, x + P:x + P + w, 1:2] / 255.)
    m = q['屋远'] + (q['屋灯'] - q['屋远']) * np.floor(常 * 6 + .5) / 6; m = m + (np.array(屋['新灯']) - m) * np.floor(晚 * 6 + .5) / 6 * q['夜']; return np.clip(块 * m, 0, 255)
def 拼(n, 段, 们, 新=True, 凳=True):
    o = R.屋(n, 段).copy(); H, W = o.shape[:2]
    for 谁, x, y, 朝, 动, *格 in 们:
        im, (ax, ay) = 主角(朝) if 谁 == '主角' else 人(谁, 朝, 动, *格); t, a = 上色(n, 段, im, (x - ax, y - ay, ax, ay), '主角' if 谁 == '主角' else '人', 新)
        if 动 == 'sit' and 凳:                                                    # resident.gd 的小凳
            for x0, y0, w, h, 色 in ((-10, -11, 13, 3, (143, 111, 88)), (-10, -11, 13, 1, (176, 141, 112)), (-9, -8, 2, 8, (111, 84, 69)), (0, -8, 2, 8, (111, 84, 69))):
                u = x + (x0 if 朝 > 0 else -x0 - w); 块 = np.full((h, w, 3), 色, float); o[y + y0:y + y0 + h, u:u + w] = 染(n, 段, 块, u, y + y0) if 新 else 块
        yy, xx = np.nonzero(a); Y, X = yy + y - ay, xx + x - ax; m = (Y >= 0) & (Y < H) & (X >= 0) & (X < W); o[Y[m], X[m]] = t[yy[m], xx[m]]
    return o
