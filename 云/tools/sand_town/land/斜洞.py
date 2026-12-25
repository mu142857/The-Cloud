"""旧土洞上头那个斜着挖上去的窟窿（镇 3063～3145, 404～505）。后壁露出横着的土层，照着土坑那面的层往里接；洞口下来的光边上碎、宽窄不匀，往下一档一档暗，碰到凸出来的硬层就断一下。
改 逆光/陶瓦镇/{sand_yaopo,sand_tukeng}/{cliff,光柱}.png。光柱原来的上半截是 cloud_steam/tools/sun_beams.py 的 slope() 按一行样子推上去的，现在直接画在图里（它看 md5 变了就不再补；通风井和灯它补的那两处先照样收进图里）。"""
import sys; from 埋物 import *; import shutil, 土层; from 沟土 import 涂; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; T = CL / '云/art/sand_town/逆光/陶瓦镇'; OLD = CL / '云/art/sand_town/地面_新/打磨前/斜洞'; 位 = dict(sand_yaopo=(1440, -270), sand_tukeng=(3100, 220)); x0, y0, w, h = 3040, 270, 160, 260
def 拼(n, 源):
    a = np.zeros((h, w, 4), np.uint8); im = {}
    for b, (x, y) in 位.items():
        im[b] = np.array(Image.open(源 / b / f'{n}.png').convert('RGBA')); H, W = im[b].shape[:2]; X0, X1, Y0, Y1 = max(x0, x), min(x0 + w, x + W), max(y0, y), min(y0 + h, y + H); s = im[b][Y0 - y:Y1 - y, X0 - x:X1 - x]; d = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; k = s[..., 3] > 0; d[k] = s[k]
    return a, im
def 拆(n, a, im, 区):
    for b, (x, y) in 位.items():
        H, W = im[b].shape[:2]; X0, X1, Y0, Y1 = max(x0, x), min(x0 + w, x + W), max(y0, y), min(y0 + h, y + H); k = 区[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; im[b][Y0 - y:Y1 - y, X0 - x:X1 - x][k] = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][k]; Image.fromarray(im[b]).save(T / b / f'{n}.png')
def 画():
    for b in 位:
        for n in ('cliff', '光柱'):
            o = OLD / b / f'{n}.png'
            if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(T / b / f'{n}.png', o)
    c, ci = 拼('cliff', OLD); m, _ = 拼('main', T); B = Board(x0, y0, w, h); B.a[...] = c; X, Y = B.X, B.Y; lab = KG.rgb2lab(c[..., :3])
    Yq = Y; Y = Y - 118; 左 = 3064 + .52 * (Y - 288); 洞 = (c[..., 3] > 0) & (Y > 284) & (Y < 385) & (X > 左 - 12) & (X < 左 + 40); v = X - 左 - 13                                     # v：离洞的中线多远
    # 后壁：土坑那面同一层土往里接，暗两档；硬层凸一条檐，软层掏进去
    r = np.random.default_rng(9801); y = Y + .10 * (X - 3100) + 2.2 * wave(X, 29, 9802) + 1.0 * wave(X, 9, 9803); e = [282, 293, 299, 311, 318, 322, 335, 341, 356, 361, 373, 385, 390, 420]; 色 = [(.355, .050, .046), (.300, .046, .040), (.375, .036, .026), (.320, .058, .050), (.270, .044, .036), (.365, .046, .050), (.390, .024, .040), (.310, .056, .048), (.285, .046, .040), (.340, .050, .052), (.290, .052, .044), (.330, .040, .034), (.270, .044, .036)]
    g = np.clip(np.searchsorted(e, y) - 1, 0, len(色) - 1); t = y - np.array(e)[g]; th = np.diff(e)[g]; q = np.array(色)[g] * [.93, .80, .62] + [0, .004, .002]; 硬 = np.isin(g, (0, 2, 5, 6, 9, 11)); big = bn(X, Y, 19, 9, 9804)
    q[..., 0] += np.where(big > .2, .016, np.where(big < -.22, -.016, 0)) + .045 * (硬 & (t < 1.4)) - .030 * (~硬 & (t < 2.2 + 5 * bn(X, 0 * Y + g * 40, 11, 9, 9805))) - .022 * (硬 & (t > th - 1.6)); q[..., 0] -= .050 * np.clip((Y - 300) / 105., 0, 1)
    q[..., 0] -= .045 * (v < -9 + 3 * bn(X, Y, 7, 9, 9806)) + .030 * (v < -14); q[..., 0] += .030 * ((v > 9 + 4 * bn(X, Y, 7, 11, 9807)) & 硬); 涂(B, 洞, q, .16)
    for x, y_, r_ in ((3079, 316, 2.6), (3098, 338, 3.4), (3090, 341, 1.8), (3112, 379, 2.8), (3121, 382, 1.6)):      # 卡在土里的石子
        d = np.hypot((X - x) / 1.35, Y - y_) + .5 * bn(X, Y, 3, 3, int(x)); s = 洞 & (d < r_); q2 = q.copy(); q2[..., 0] = np.where(Y - y_ - .4 * (X - x) < -.2, .43, .30); q2[..., 1], q2[..., 2] = .030, .036; 涂(B, s, q2, .16)
    凿 = 洞 & (np.abs(((X + 1.9 * Y) % 23) - 11) < .7) & (bn(X, Y, 11, 7, 9808) > .16) & ~硬; q[..., 0] -= .035; 涂(B, 凿, q, .16)      # 镐子刨的印子
    B.a[..., 3] = c[..., 3]; 拆('cliff', B.a, ci, 洞); Y = Yq
    # 光：补接头的脚本原来补的通风井和灯先收进来，再把斜洞这一段换掉
    sys.path.insert(0, str(CL / 'cloud_steam/tools')); import sun_beams as S
    for b, (x, y) in 位.items():
        a = np.array(Image.open(OLD / b / '光柱.png').convert('RGBA')).copy(); S.slope = lambda *k: None; b == 'sand_yaopo' and (S.vent(a, x, y), S.lamps(a, x, y, S.LAMPS)); (OLD / '_补' / b).mkdir(parents=True, exist_ok=True); Image.fromarray(a).save(OLD / '_补' / b / '光柱.png')
    a, gi = 拼('光柱', OLD / '_补'); shutil.rmtree(OLD / '_补'); L = Board(x0, y0, w, h); s = Y - 288.; l = 3117 - (512 - Y) * .52; u = X - l; 毛 = np.clip((512 - Y) / 26., 0, 1)
    左毛 = 毛 * (4.5 * bn(X * .1, Y, 9, 13, 9811) + 1.6 * wave(Y, 7, 9812) + 1.0 * wave(Y, 3.3, 9813) + 1.5); 右毛 = 毛 * (6 * bn(X * .1, Y, 9, 17, 9814) + 1.8 * wave(Y, 9, 9815) + 1.0 * wave(Y, 3.7, 9816) - 1.5); 在 = (u >= 左毛) & (u < 25 + 右毛) & (Y >= 405) & (Y < 512) & ((c[..., 3] > 0) & (m[..., 3] == 0))
    中l = 2 + 毛 * (3 + 5 * bn(X * .1, Y, 9, 31, 9817)) + 左毛; 中r = 15 + 毛 * (-1 + 7 * bn(X * .1, Y, 9, 23, 9818)); 级 = np.where((u >= 中l) & (u < 中r), 2., 1.); 级 = np.where(在 & (Y < 500) & ~((u >= 左毛 + 2) & (u < 23 + 右毛)) & (bn(X, Y, 5, 5, 9819) > .05), .5, 级)
    强 = np.interp(Y + 5 * bn(X, Y, 9, 7, 9820), [406, 430, 452, 474, 496, 512], [1.55, 1.32, 1.12, 1.0, .92, 1.0]); 强 = np.round(强 * 8) / 8; 强 = np.where(洞 & ~硬 & (t < 3.4) & (bn(X, 0 * Y + g * 40, 13, 9, 9821) > -.08), 强 * .72, 强); 强 = np.where(洞 & 硬 & (t < 1.5), 强 * 1.25, 强)      # 凸出来的那条接得多，底下掏进去的断一下
    底 = np.array([(0, 0, 0), (18, 13, 7), (34, 25, 14), (46, 34, 18), (58, 42, 23)]); col = 底[np.round(级 * 2).astype(int)] * 强[..., None]; col = np.clip(np.round(col / 2) * 2, 0, 110).astype(np.uint8); 区 = (Y >= 400) & (Y < 512) & (X > l - 14) & (X < l + 44); L.a[...] = a; L.a[区] = 0; L.a[在, :3] = col[在]; L.a[在, 3] = 255; 拆('光柱', L.a, gi, 区)
    print('斜洞', int(洞.sum()), int(在.sum()))
if __name__ == '__main__': 画()
