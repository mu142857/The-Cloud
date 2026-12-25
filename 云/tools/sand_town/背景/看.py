"""合成一屏玩家真正看到的 480×270。看.py 旧|新 <地名|cx,cy> … [--out 文件] [--倍 2] [--去镇]
镜头左上角 (cx, cy) 用「槐树下」坐标（世界减 1960, 460）。镇子整条先拼一次存在缓存里，--重拼 重新拼。"""
import sys, json, os, math; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / 'land')); sys.path.insert(0, str(H.parent))
from PIL import Image
ROOT = H.parents[2]; BGD = ROOT / 'art' / 'sand_town' / '背景'; CACHE = Path(os.environ.get('CACHE', '/private/tmp/claude-501/s/787021551016/scratchpad'))
X0, Y0 = 2060, 270; FOOT = (200, 203); CX0 = -2060
VIEWS = json.loads((H / '屏.json').read_text()) if (H / '屏.json').exists() else {}
def strip():
    f = CACHE / '镇子.png'
    if '--重拼' in sys.argv or not f.exists():
        import 标杆看 as B; B.NEW().save(f); [((B.BL / f'{n}.{e}').exists() and (CACHE / f'坡层_{n}.{e}').write_bytes((B.BL / f'{n}.{e}').read_bytes())) for n in ('后二', '后一', '脚边', '最前') for e in ('png', 'json')]
    return Image.open(f).convert('RGBA')
def put(im, a, x, y):
    x, y = int(round(x)), int(round(y))
    if x < im.width and y < im.height and x + a.width > 0 and y + a.height > 0: im.alpha_composite(a.crop((max(0, -x), max(0, -y), min(a.width, im.width - x), min(a.height, im.height - y))), (max(0, x), max(0, y)))
_L = {}
def pic(p): return _L.setdefault(str(p), Image.open(p).convert('RGBA'))
def layers(): return json.loads((BGD / '层.json').read_text())['层']
def back_new(cx, cy, upto=None):                        # 和给 sand-build 的公式一字不差
    s = Image.new('RGBA', (480, 270))
    for L in layers():
        a = pic(BGD / f"{L['名']}.png"); put(s, a, L['x'] - round((cx - CX0) * L['速'][0]), L['y'] - round((cy - 199) * L['速'][1]))
        for q in (json.loads((BGD / '件.json').read_text())['件'] if (BGD / '件.json').exists() else ()):
            if q['层'] == L['名'] and '例x' in q:
                R = json.loads((BGD / '路.json').read_text()); r = R['西'] if q['例x'] < 1200 else R['东']; f = q['例x'] // 3 % q['帧数']; m = pic(BGD / f"{q['名']}.png").crop((f * q['帧宽'], 0, (f + 1) * q['帧宽'], q['帧高'])); m = m.transpose(Image.FLIP_LEFT_RIGHT) if q['翻'] else m
                yy = min(r, key=lambda p: abs(p[0] - q['例x'] - 26))[1]; put(s, m, q['例x'] - round((cx - CX0) * L['速'][0]), yy + 1 - q['帧高'] - round((cy - 199) * L['速'][1]))
        if L['名'] == upto: break
    return s
def back_old(cx, cy): import 拼镇 as T; return T.back(cx, cy)
def slope(s, n, sp, cx, cy):                            # sand-land 碎瓦坡的几层
    f = CACHE / f'坡层_{n}.png'
    if f.exists(): x, y = json.loads(f.with_suffix('.json').read_text()); put(s, pic(f), x - 2590 - (cx - 2590) * sp, y - cy)
def octo(s, sx, sy):
    a = pic(ROOT / 'art' / 'characters' / 'octo' / 'octo.png').crop((0, 0, 96, 80)); put(s, a, sx - 48, sy - 60)
def shot(cx, cy, new=True, town=True, me=(200, 203)):
    s = back_new(cx, cy) if new else back_old(cx, cy)
    if town:
        [slope(s, n, sp, cx, cy) for n, sp in (('后二', .6), ('后一', .82))]; s.alpha_composite(strip().crop((cx + X0, cy + Y0, cx + X0 + 480, cy + Y0 + 270)))
        if me: octo(s, *me)
        [slope(s, n, sp, cx, cy) for n, sp in (('脚边', 1), ('最前', 1.35))]
    return s.convert('RGB')
def sheet(ims, k=2, cols=2):
    W, Hh = 480 * k, 270 * k; o = Image.new('RGB', ((W + 8) * cols, (Hh + 8) * ((len(ims) + cols - 1) // cols)), (20, 20, 20)); [o.paste(q.resize((W, Hh), 0), ((W + 8) * (i % cols), (Hh + 8) * (i // cols))) for i, q in enumerate(ims)]; return o
if __name__ == '__main__':
    A = sys.argv[1:]; opt = lambda n, d: A[A.index(n) + 1] if n in A else d; k = int(opt('--倍', 2)); out = opt('--out', str(CACHE / 'a.png')); cols = int(opt('--列', 2)); skip = {i + 1 for i, a in enumerate(A) if a in ('--倍', '--out', '--列')}
    V = [a for i, a in enumerate(A) if i not in skip and not a.startswith('--') and a not in ('旧', '新')] or list(VIEWS); q = [VIEWS[v] if v in VIEWS else [int(t) for t in v.split(',')] for v in V]
    ims = [shot(*c[:2], new='旧' not in A, town='--去镇' not in A) for c in q]; ims[0].save(out) if len(ims) == 1 and k == 1 else sheet(ims, k, cols if len(ims) > 1 else 1).save(out)
