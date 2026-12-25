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
    # 光是一条连着的：从口子到坑底一个颜色，越靠上越亮。后壁是暗的，所以按「看上去要多亮」倒推该加多少，土层的横纹就不会透成树皮。只有两处石头挡光，影子顺着光往下拖一截
    孔 = (c[..., 3] > 0) & (m[..., 3] == 0); 行 = Y[:, 0]; 左孔 = np.array([np.nonzero(p)[0].min() if p.any() else 999 for p in 孔 & (X > l - 14) & (X < l + 44)]) + x0; 右孔 = np.array([np.nonzero(p)[0].max() if p.any() else 0 for p in 孔 & (X > l - 14) & (X < l + 44)]) + x0
    if '-v' in sys.argv: print([(int(y), int(p - 3117 + (512 - y) * .52), int(q_ - 3117 + (512 - y) * .52)) for y, p, q_ in zip(行[136:242:8], 左孔[136:242:8], 右孔[136:242:8])])
    ll = np.interp(Y, [405, 440, 480, 505, 512], [3.5, 3, 2, 0, 0]) + 毛 * (.4 * wave(Y, 17, 9812) + .7 * wave(Y, 3.3, 9813)); rr = np.interp(Y, [405, 440, 480, 505, 512], [22, 23, 24.5, 25, 25]) + 毛 * (.4 * wave(Y, 19, 9815) + .7 * wave(Y, 3.7, 9816))
    挡 = ((Y >= 438) & (Y < 466) & (u < ll + 4.4 * np.minimum((Y - 437) / 3, 1) - .16 * (Y - 438) + .8 * wave(Y, 5, 9821))) | ((Y >= 470) & (Y < 492) & (u > rr - 4 * np.minimum((Y - 469) / 3, 1) + .19 * (Y - 470) + .8 * wave(Y, 5, 9822)))
    在 = 孔 & (u >= ll) & (u < rr) & (Y >= 405) & (Y < 512) & ~挡
    芯 = (u >= ll + 3 + 1.0 * wave(Y, 9, 9817)) & (u < rr - 5 + 2.6 * wave(Y, 11, 9818) + 1.6 * wave(Y, 4, 9819)); 后 = B.a[..., :3].astype(float)
    亮 = np.interp(Y + 4 * bn(X, Y, 9, 9, 9820), [405, 425, 450, 475, 500, 512], [1.42, 1.31, 1.20, 1.10, 1.02, 1.0]); 亮 = np.round(亮 * 25) / 25; 要 = np.where(芯[..., None], (124, 78, 52), (110, 67, 45)) * 亮[..., None]; col = np.clip(np.round((要 - .85 * 后) / 2) * 2, 0, 146).astype(np.uint8); 下 = ~洞; col = np.where(下[..., None], np.where(芯[..., None], (62, 45, 26), (38, 28, 16)), col).astype(np.uint8); 区 = (Y >= 400) & (Y < 512) & (X > l - 14) & (X < l + 44); L.a[...] = a; L.a[区] = 0; L.a[在, :3] = col[在]; L.a[在, 3] = 255; 拆('光柱', L.a, gi, 区)
    print('斜洞', int(洞.sum()), int(在.sum()))
if __name__ == '__main__': 画()
