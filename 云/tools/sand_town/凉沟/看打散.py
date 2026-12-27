"""把 重复的/ 里的新图换进游戏那几张大图，照 看走一遍.py 的镜头拍（不写 云/planets）。拍(镇x, 镇y, 晚, 新) 回一张。
  python3 -B 看打散.py 出     重出三张看图"""
import sys; 命 = sys.argv[1:]; sys.argv = ['x']; import 看走一遍 as K, 打散 as D, numpy as np; from PIL import Image
R = K.W.R; AREA = R / 'art/newlook/areas'
def 新图():
    """只有新旧不一样、而且在最终画面里露得出来的格子才换；叠的先后照 lianggou_make.py"""
    o = {}
    def 叠(块, 名, 层, 左上):
        f = AREA / 块 / f'{名}.png'; g = np.array(Image.open(f).convert('RGBA')); h, w = g.shape[:2]; 两 = []
        for 新 in (0, 1):
            c = Image.new('RGBA', (w, h))
            for p, at in 层:
                q = D.OUT / p if 新 and (D.OUT / p).exists() else D.源(p); im = Image.open(q).convert('RGBA'); t = Image.new('RGBA', (w, h)); t.paste(im, (at[0] - 左上[0], at[1] - 左上[1])); c = Image.alpha_composite(c, t)
            两.append(np.array(c))
        z = (两[0] != 两[1]).any(-1); g[z] = 两[1][z]; o[f'res://planets/art/newlook/areas/{块}/{名}.png'] = Image.fromarray(g)
    叠('sand_lg_kou', 'main', [(f'沟口/{n}.png', (1000, 0)) for n in ('5_崖身', '6_后排', '7_前排', '7b_叶', '8_脚下')], (1000, 0))
    叠('sand_lg_yao', 'main', [(f'半腰/{n}.png', (1000, 1040)) for n in ('4b_湿沿', '5_崖身', '6_后排', '7_前排', '7b_叶', '8_脚下')], (1000, 1040))
    叠('sand_lg_di', 'cliff', [('沟底/5_崖身.png', (1000, 2080))], (1000, 2080)); 叠('sand_lg_di', 'main', [(f'沟底/{n}.png', (1000, 2080)) for n in ('6_后排', '7b_叶', '8_脚下')], (1000, 2080))
    叠('sand_lg_an', 'cliff', [('黑道/5_洞壁.png', (-20, 1670)), ('黑道/8_脚下.png', (-20, 1670))], (0, 1500)); return o
_新 = None
def 拍(x, y, 晚=False, 新=True, **k):
    global _新; 原 = K.W.码
    if 新 and _新 is None: _新 = 新图()
    def 码(t):
        s = t.read_text(); assert s.count('_c = {}\n') == 1; return compile(s.replace('_c = {}\n', '_c = {}\nclass _图:\n    def open(p):\n        for k, v in _换.items():\n            if str(p).endswith(k.removeprefix("res://planets/")): return v.copy()\n        if str(p).endswith("近岸_沟底.png") and _换: return _岸(p)\n        return Image.open(p)\n').replace('_c[p] = Image.open(ROOT / p', '_c[p] = _图.open(ROOT / p'), str(t), 'exec')
    def 岸(p): im = Image.open(p).convert('RGBA'); n = Image.open(D.OUT / '沟底/8c_近岸.png'); return n.crop((0, 2248 - 2080, im.width, 2248 - 2080 + im.height))
    import builtins; builtins._换 = _新 if 新 else {}; builtins._岸 = 岸; K.W.码 = 码
    try: return K.拍(x, y, 晚=晚, 旧=True, **k)
    finally: K.W.码 = 原
