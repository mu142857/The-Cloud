"""窝里的布包、湿菜、一盆菜放到街上看。只读 cloud_steam，不开 Godot。
在 cloud_steam 下：nice -n 15 python3 -W ignore -B ../云/tools/sand_town/后半段/上街看.py 图在哪个文件夹 出.png 早|午"""
import sys; from pathlib import Path; 夹, 出, 哪 = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / '前景')]; sys.argv = ['x']
import 看镇上 as K; from 看镇上 import L, np; from PIL import Image, ImageDraw
I = lambda p: Image.open(p).convert('RGBA'); 主 = I('art/hero/hero.png'); 菜, 手, 包, 盆 = (I(夹 / f'{n}.png') for n in ('湿菜', '湿菜_手', '窝里的布包', '一盆菜')); 碗底 = {0: (58, 48), 1: (58, 48), 2: (58, 49), 10: (62, 48), 11: (67, 47)}
def 拿(格, 行, 颤, 朝=1):
    """她端着的那几格；行 None = 手里没菜，伸着手"""
    def 人(m, q, P):
        x, y = q['脚']; h = L.Hero(lambda a, b: b >= y, x, y - 1, 朝); HS = sys.modules['hero_sim']; CO, F = HS.CO, HS.FOOT; 身 = np.array(主.crop((格 * 80, 764, 格 * 80 + 80, 836)))
        if 朝 < 0: 身 = 身[:, ::-1]
        X, Y = CO[0] + (-(79 - F[0]) if 朝 < 0 else -F[0]), CO[1] - F[1]
        def coat(im, fr): n = min(72, im.shape[0] - Y); a = 身[:n]; g = a[..., 3] > 127; im[Y:Y + n, X:X + 80][g] = a[g]
        h.coat = coat; [h.step(1 / 60) for _ in range(60)]; a = Image.fromarray(np.array(h.paint(1 / 60)))
        if 行 is not None:
            c = 菜.crop((颤 * 56, 行 * 56, 颤 * 56 + 56, 行 * 56 + 56)); c.alpha_composite(手); bx, by = 碗底[格]; at = (X + bx - 24, Y + by - 36)
            if 朝 < 0: c = c.transpose(Image.FLIP_LEFT_RIGHT); at = (X + 79 - bx - 31, Y + by - 36)
            大 = Image.new('RGBA', (a.width + 80, a.height + 80)); 大.alpha_composite(a, (40, 40)); 大.alpha_composite(c, (at[0] + 40, at[1] + 40)); a = 大; 移 = 40
        else: 移 = 0
        return np.array(m.dim(a, m.WORLD)) if 'dim' in m.__dict__ else np.array(a), h.px - CO[0] - 移, h.py - CO[1] - 移
    return 人
def 屏(p, 段, 人, 镜=None):
    旧 = L.人; L.人 = 人
    try: return K.屏(p, 段, False, 镜)
    finally: L.人 = 旧
def 乘(im, k): r, g, b, a = im.split(); return Image.merge('RGBA', [*(c.point(lambda v, t=t: min(255, round(v * t))) for c, t in zip((r, g, b), k)), a])
def 窝(r, 行, 列, 格, 光=(1., .93, .88)):
    """东街那只睡在客栈房顶。照 nest.gd 的次序：后、机身、前、布包"""
    q = r['全'].convert('RGBA'); cx, cy = r['镜']; T = (8586 - cx, 150 - cy); z = Image.new('RGBA', q.size); 放 = lambda im, x, y: z.alpha_composite(im.crop((max(0, -x), max(0, -y), im.width, im.height)), (max(0, x), max(0, y)))
    人层 = Image.new('RGBA', q.size); g = r['人']; a = np.array(q); b = np.zeros_like(a); b[g] = a[g]; 人层 = Image.fromarray(b)
    放(乘(I('art/newlook/nest/窝_三_后.png'), 光), T[0] - 42, T[1] - 33); 放(乘(I('art/newlook/drone/机身.png').crop((0, 258, 124, 344)), [.74 * v for v in 光]), T[0] - 62, T[1] - 80); z.alpha_composite(人层)
    放(乘(I('art/newlook/nest/窝_三_前.png'), 光), T[0] - 42, T[1] - 33); 放(乘(包.crop((列 * 72, 行 * 64, 列 * 72 + 72, 行 * 64 + 64)), 光), T[0] - 50, T[1] - 63); q.alpha_composite(z); r['全'] = q.convert('RGB'); return r
def 漂(格, x=3064, 少=0, 段='morning'):
    """暗渠那段水道（x = 泊木盆的地方），一盆菜换在木盆那儿，左上角 = 木盆左上角往上 16"""
    import types, json; U = json.loads(Path('data/maps/sand_qu_new.json').read_text()); b = next(b for b in json.loads(Path('data/maps/sand.json').read_text())['blocks'] if b['id'] == U['block'])['at']; P = sorted(U['tub']['path'])
    y = float(np.interp(x, *zip(*P))); 木 = I('art/newlook/anqu/木盆.png'); wx, wy = b[0] + x, b[1] + round(y); cx, cy = wx - 240, wy - 165; old = sys.argv; sys.argv = ['town_map.py', '屏', str(cx), str(cy), '/dev/null', '--newlook', '--时段', 段]
    try: t = L.R / 'tools/town_map.py'; m = types.ModuleType('镇图'); m.__file__ = str(t); exec(L.码(t), m.__dict__); q = m.whole(False).convert('RGBA'); dx, dy = cx - m.X0, cy - m.Y0
    finally: sys.argv = old
    q = q.crop((dx, dy, dx + 480, dy + 270)); q.alpha_composite(盆.crop((格 % 12 * 58, (格 // 12 + 4 * 少) * 50, 格 % 12 * 58 + 58, (格 // 12 + 4 * 少) * 50 + 50)), (240 - 木.width // 2, 165 - 4 - 木.height // 2 - 16)); return q.convert('RGB')
def 拼(张, 出):
    W = Image.new('RGB', (2 * 966 - 6, -(-len(张) // 2) * 546 - 6), (20, 16, 14)); d = ImageDraw.Draw(W); 字 = K.字(18)
    for i, (im, 话) in enumerate(张): x, y = i % 2 * 966, i // 2 * 546; W.paste(im.resize((960, 540), 0), (x, y)); d.text((x + 9, y + 7), 话, (30, 18, 16), 字); d.text((x + 8, y + 6), 话, (255, 244, 224), 字)
    W.save(出)
if __name__ == '__main__':
    张 = []
    if 哪 == '早':
        for p, 镜, 话 in (((8470, 300), None, '早上，在街上抬头'), ((8700, 300), None, '早上，走到客栈东头'), ((8530, 150), None, '早上，刚从斜绳落到房顶'), ((8550, 150), None, '早上，走到跟前')): 张.append((窝(屏(p, 'morning', L.人, 镜), 0, 0, None)['全'], 话))
        张.append((屏((8700, 300), 'morning', 拿(0, 0, 2))['全'], '早上，街上捧着：支棱'))
        张.append((漂(2), '早上，暗渠：自己漂下来的一盆'))
    else:
        for p, 行, 颤, 朝, 格, 话 in (((8440, 300), 0, 1, -1, 0, '下午，东街：支棱'), ((7560, 296), 3, 4, -1, 2, '下午，西街：耷拉'), ((300, 182), 6, 0, -1, 0, '下午，面铺门口：蔫')): 张.append((屏(p, 'afternoon', 拿(格, 行, 颤, 朝))['全'], 话))
    拼(张, 出)
