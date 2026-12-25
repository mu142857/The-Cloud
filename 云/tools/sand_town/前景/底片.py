"""没有前景的底片：整条街各拍一条走过去的镜头，存成 npy，前景反复改的时候不用重拍。
  python3 -B 底片.py [镇西 下街 老窑 暗渠 赶集]     存到 $前景底片（默认草稿区）；镇西、下街一格 7.5 像素、50 毫秒，别的 15 像素、100 毫秒，章鱼平常走路 150 像素/秒
每屏存：<名>.npy (格, 270, 480, 3)、<名>_章.npy 章鱼的遮罩、<名>.json 每格的镜头左上角、脚底"""
import sys, os, json, time; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True; TT = Path(__file__).resolve().parents[1]; OUT = Path(os.environ.get('前景底片', '/private/tmp/claude-501/s/328603083960/scratchpad/底片'))
import numpy as np; from PIL import Image
#        从哪走到哪 (章鱼脚底 x)   停下来拍的那一格的 x   脚在屏幕哪一行   坡道附近的 y
SC = dict(镇西=((-1960, -475), -1597, 224, 405), 下街=((-480, 1845), 330, 203, 400), 老窑=((1440, 3560), 2150, 203, [(1440, 515), (2030, 607), (2700, 625), (3560, 631)]), 暗渠=((60, 4740), 3420, 203, 786), 赶集=((4060, 5225), 4500, 224, 400),
          上街=((25, 1420), 640, 203, 180), 晒场=((980, 2500), 1300, 203, [(980, 10), (1697, 10), (2520, 147)]), 窑坡=((1845, 2430), 2100, 203, [(1845, 368), (2030, 304), (2432, 162)]), 土坑=((2520, 4030), 3300, 224, [(2520, 147), (3100, 401), (4030, 410)]),
          地下=((-300, 1440), 500, 203, [(-300, 550), (8, 516), (830, 507), (1440, 515)])); STEP = {'镇西': 7.5, '下街': 7.5}
sys.argv_ = sys.argv; ARG = sys.argv[1:]
def walk_(k, mode):                                      # 走路的第 k 格，按定稿的光
    global _S
    import 定稿 as D
    o = json.loads((TT.parents[2] / 'cloud_steam/art/octo/octo.json').read_text()); n = 0 if k > 400 else o['anims']['run']['frames'][k % 6]; t = _sheet(); w = t.width // 96
    a = np.array(t.crop((n % w * 96, n // w * 80, n % w * 96 + 96, n // w * 80 + 80))); D.OCT = lambda: a
    return D.octo_lit() if mode == '露天' else D.relight(a, lambda L: np.where(L > .8, L * .9, L * .74), (.012, .002), .98)
_c = {}
def _sheet():
    if 's' not in _c: _c['s'] = Image.open(TT.parents[2] / 'cloud_steam/art/octo/octo.png').convert('RGBA')
    return _c['s']
def one(job):
    n, i, px, walk = job; walk = True; (x0, x1), key, ft, y = SC[n]; y = float(np.interp(px, *zip(*y))) if isinstance(y, list) else y; sys.argv = ['x', '--没有前景']; sys.path[:0] = [str(TT / d) for d in ('把关', '定调一屏', '小东西')]; k = i // 2 if n in STEP else i
    if n not in ('暗渠', '赶集'):
        import 拼屏 as K; K.OFF |= {'最前_上街', '最前_树下', '最前'}; mode = '地下' if n in ('老窑', '地下') else '露天'
        if walk: K._oct[mode] = Image.fromarray(walk_(k, mode))
        a, _, _ = K.shot(px, y, mode, 14, ft=ft); cx, cy, fy = K.S.cx, K.S.cy, K.S.py
        o = np.array(K.OCT())[..., 3] > 0; ox, oy = round(px) - cx - 48, round(fy) - cy + 1 - 61
    elif n == '暗渠':
        sys.path.insert(0, str(TT / 'land')); import 渠铺 as Q
        Q.OUT = next(p for p in (Path(os.environ.get('渠层', '/')), OUT.parent / '_渠', Path('/private/tmp/claude-501/s/078176767025/scratchpad/_渠')) if (p / 'main.npy').exists()); fy = float(Q.at(Q.MAIN, px)); walk and setattr(Q, 'OCT', _dim(walk_(k, '露天'))); a = Q.screen(int(round(px)), fy, i=k % 8)
        cx = int(np.clip(round(px) - 200, 0, 4320)); cy = int(round(fy)) - 203; o = Q.OCT[..., 3] > 0; ox, oy = int(round(px)) - 48 - cx, int(round(fy)) - 60 - cy
    else:
        sys.path.insert(0, str(TT / 'land')); import 赶集 as G
        if walk: q = walk_(k, '露天'); G.DG.octo_lit = lambda *_: q
        o = G.DG.octo_lit()[..., 3] > 0; r = int(round(px)); fy = float(G.g1(r)); fy = 412. if 4512 <= r <= 4844 else fy; cx, cy = r - 200, int(fy - 224); a, _ = G.screen(cx, fy, TT.parents[1] / 'art/sand_town/逆光/陶瓦镇/sand_ganji', px=r); ox, oy = r - cx - 48, int(fy) - cy - 60
    M = np.zeros((270, 480), bool); h, w = o.shape; ox, oy = int(ox), int(oy); w = min(w, 480 - ox); h = min(h, 270 - oy); M[oy:oy + h, ox:ox + w] = o[:h, :w]; return i, np.asarray(a, np.uint8), M, [int(cx), int(cy), round(float(fy), 1), float(px)]
def _dim(a): return a
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for n in ARG or SC:
        t = time.time(); (x0, x1), key, *_ = SC[n]; J = [(n, i, x0 + STEP.get(n, 15) * i, True) for i in range(int((x1 - x0) / STEP.get(n, 15)))] + [(n, 999, key, False)]
        with ProcessPoolExecutor(8) as ex: R = sorted(ex.map(one, J, chunksize=4), key=lambda r: r[0])
        np.save(OUT / f'{n}.npy', np.stack([r[1] for r in R])); np.save(OUT / f'{n}_章.npy', np.stack([r[2] for r in R])); (OUT / f'{n}.json').write_text(json.dumps([r[3] for r in R])); print(n, len(R), '格', round(time.time() - t), '秒', flush=True)
