"""傍晚集市里从楼缝漏下来的两道斜光：一张加亮的光（柱），一张贴在石板街上的（地：光落的那块亮，两边收暗）。只在傍晚有。
太阳在哪儿露头照那一屏的镜头量的：大篷的杆子右边（镜头 6940）、挂钩架和小楼中间（镜头 8220）。
python3 -B 斜光.py [出夹]   → art/sand_town/傍晚走一遍/斜光_*.png 和 斜光.json（接进 sand_jing.json 的 wide 用）"""
import json, sys; import numpy as np; from pathlib import Path; from PIL import Image
根 = Path(__file__).resolve().parents[4]; C = 根 / '云/planets'; O = Path(sys.argv[1]) if len(sys.argv) > 1 else 根 / '云/art/sand_town/傍晚走一遍'
#  名: 上口 [左, 右, y]，落地 [左, 右]（都是世界坐标），光里的暗条 [(从左数几成, 宽几成)]，两边收暗到哪儿 [西, 东]，亮
道 = {'大篷': dict(上=(7340, 7386, 178), 下=(7192, 7268), 条=[(.30, .07), (.68, .035)], 暗=(6990, 7400), 亮=1.15),
      '挂钩': dict(上=(8482, 8524, 172), 下=(8352, 8412), 条=[(.52, .06)], 暗=(8215, 8560), 亮=1.05,
                    挡=[('棚子/伞棚的草席.png', 8411, 200, 5), ('棚子二/伞棚的伞捆.png', 8414, 189, 99)])}
# 挡 = 实的东西 [图（在 集市街上/ 里）, 左上 x, y, 顶上几行挡光]：光落在它上头就断，底下和地上那一截没有。从边上漏过去的走它后头，垂下来的草上不画。草席、伞捆换了图或者挪了要重跑这里
def 断在(q, X0, Y0, W, H, 左, 右):
    """每一格往回找它那道光线：路上先碰到实的东西，就算挡住了。返回 每一丝断在哪一行、哪些格子是实的东西"""
    实 = np.zeros((H, W), bool); 身 = 实.copy()
    for f, x, y, n in q.get('挡', []):
        a = np.array(Image.open(根 / '云/art/sand_town/集市街上' / f).convert('RGBA'))[..., 3] > 127; 身[y - Y0:y - Y0 + a.shape[0], x - X0:x - X0 + a.shape[1]] |= a; a[n:] = False; 实[y - Y0:y - Y0 + a.shape[0], x - X0:x - X0 + a.shape[1]] |= a
    到 = np.full(400, H + 9)                              # 光从左到右分四百丝，每一丝第一下碰到的那一行
    for i in range(400):
        x = np.round(左[:, 0] + (右[:, 0] - 左[:, 0]) * (i + .5) / 400 - X0).astype(int); ok = (x >= 0) & (x < W); hit = np.flatnonzero(ok & 实[np.arange(H), np.clip(x, 0, W - 1)])
        if len(hit): 到[i] = hit[0]
    return 到, 身
def 噪(n, 步, 种): r = np.random.default_rng(种).random(n // 步 + 3); return np.interp(np.arange(n), np.arange(len(r)) * 步, r) * 2 - 1
def 街底(x, y, w, h):
    o = Image.new('RGBA', (w, h))
    for b in json.loads((C / 'data/maps/sand.json').read_text())['blocks']:
        p = C / f"art/newlook/areas/{b['id']}/main.png"
        if p.exists() and b['at'][0] < x + w and x < b['at'][0] + 1200: t = Image.new('RGBA', (w, h)); t.paste(Image.open(p).convert('RGBA'), (b['at'][0] - x, b['at'][1] - y)); o.alpha_composite(t)
    return np.array(o)
def 一道(名, q, 种):
    (a, b, 顶), (c, d), (西, 东) = q['上'], q['下'], q['暗']; X0, Y0, W, H = 西, 顶 - 26, 东 - 西, 180; g = 街底(X0, Y0, W, H); 行 = np.arange(H)[:, None]; 列 = np.arange(W)[None] + X0
    面 = np.array([next((y for y in range(60, H) if g[y:y + 8, i, 3].all()), H) for i in range(W)]); 面 = np.array([int(np.median(面[max(0, i - 24):i + 25])) for i in range(W)])      # 石板的上沿：梯子口、筐不算
    厚 = 13; 地 = int(面[(c + d) // 2 - X0]); v = np.clip((行 - 26) / (地 - 26), -.4, 1.3); 左, 右 = a + (c - a) * v, b + (d - b) * v; u = (列 - 左) / (右 - 左); 到, 身 = 断在(q, X0, Y0, W, H, 左, 右); 头 = 到[np.clip((u * 400).astype(int), 0, 399)]; 挡 = ((行 > 头 + 2) | 身 & (行 < 头)) & (u > 0) & (u < 1)      # 照进去三格才断，草尖上亮一下

    隔 = np.zeros_like(u, bool)
    for p, k in q['条']: 隔 |= (u > p) & (u < p + k)
    # 柱：里外三档，越往上越淡，到石板为止；里头斜着几丝明暗
    丝 = np.interp(np.clip(u, 0, 1) * 60, np.arange(64), np.random.default_rng(种).random(64)); 边 = np.minimum(u, 1 - u); 档 = np.where(边 > .20, 1, np.where(边 > .07, .68, np.where(边 > 0, .36, 0))) * np.where(隔, .35, 1) * (.80 + .20 * np.round(丝 * 2) / 2)
    淡 = np.round(np.interp(行, [0, 24, 42, 64, 110, 170], [0, .1, .6, 1, .86, .74]) * 10) / 10; 止 = (行 < 面[None] + 1) & ~挡
    k = 档 * 淡 * 止 * q['亮']; 尘 = (np.random.default_rng(种 + 9).random((H, W)) > .9965) & (边 > .05) & 止 & (行 > 40); 柱 = np.zeros((H, W, 4), np.uint8); 柱[..., :3] = np.clip(k[..., None] * np.array([84, 92, 78]) + 尘[..., None] * np.array([70, 78, 60]), 0, 255); 柱[..., 3] = 255 * (柱[..., :3].max(-1) > 0)
    # 地：石板那一条
    板 = (行 >= 面[None]) & (行 < 面[None] + 厚) & (g[..., 3] > 0); G = g[..., :3].astype(float); 亮列 = np.flatnonzero(((u > 0) & (u < 1) & ~挡 & 板).any(0)) + X0; 远 = np.maximum(np.maximum(亮列.min() - 列, 列 - 亮列.max()), 0) if q.get('挡') else np.abs(列 - (c + d) / 2) - (d - c) / 2; 端 = np.minimum(列 - 西, 东 - 列)
    w = np.clip(端 / 70, 0, 1) * np.clip(远 / 6, 0, 1); w = np.floor(w * 5 + .5 * 噪(W, 9, 种 + 3)[None]) / 5; w = np.clip(w, 0, 1)
    暗 = G * (1 - w[..., None] * np.array([.36, .46, .42])); 光 = (u > 0) & (u < 1) & ~隔 & ~挡 & 板; 芯 = 光 & (边 > .12); L = G @ [.3, .59, .11]
    亮 = np.clip(G * [1.35, 1.42, 1.42] + [38, 34, 18], 0, [255, 246, 200]); 次 = np.clip(G * [1.18, 1.18, 1.10] + [16, 12, 4], 0, 255); 缝 = L < 88; 亮 = np.where(缝[..., None], G * 1.1, 亮)
    出 = np.where(光[..., None], np.where(芯[..., None], 亮, 次), 暗); 面片 = np.zeros((H, W, 4), np.uint8); 有 = 板 & (光 | (w > 0)); 面片[..., :3] = 出.round(); 面片[~有] = 0; 面片[有, 3] = 255
    return [(n, im, X0, Y0) for n, im in (('地', 面片), ('柱', 柱))]
if __name__ == '__main__':
    单 = []
    for i, (名, q) in enumerate(道.items()):
        for n, im, x, y in 一道(名, q, 70 + i * 11):
            t = Image.fromarray(im); l, u, r, d = t.getbbox(); f = f'斜光_{名}_{n}'; t.crop((l, u, r, d)).save(O / f'{f}.png')
            单.append(['影_傍晚_25', {'layer': '斜光_晚', 'pic': f'res://planets/art/jing/新/晚/{f}.png', 'at': [x + l, y + u], 'size': [r - l, d - u], 'over': ['main', 1 if n == '地' else 7], 'look': 'new', 'eve': True, **({'add': True, 'keep': True} if n == '柱' else {})}])
    (O / '斜光.json').write_text(json.dumps(单, ensure_ascii=False, indent=1)); print([(e['pic'][-12:], e['at'], e['size']) for _, e in 单])
