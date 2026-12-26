"""收掉地上那截断管（sand-key，12-25，sand-land 减整条洞时定的）：图清掉，水里的倒影一起收。
  python3 -B 减断管.py    写 art/sand_town/暗渠整段/陶管_减断管/：陶管.png、sand_qu_x2/水_0…7.png（源图）、水_x2_0.png、水_x2_1.png（工程里那两条，八格横排或竖排照原样）
只读工程和 逆光/暗渠。坑和管.py 重跑过就再跑一遍这个"""
import 倒影 as R; from 倒影 import *
出 = CL / '云/art/sand_town/暗渠整段/陶管_减断管'; 工 = CL / 'cloud_steam/art/jing/新/渠'; (出 / 'sand_qu_x2').mkdir(parents=True, exist_ok=True)
管 = np.array(Image.open(审 / '坑和管/陶管.png').convert('RGBA')); 减 = 管.copy(); 减[60:, 434:] = 0; Image.fromarray(减).save(出 / '陶管.png'); X, Y0 = 1654 - 640, 1960 - 1244          # 管子在暗渠坐标里的位置
旧, 有, 改 = 源(); x, y = json.loads((审 / '坑和管/位置.json').read_text())['陶管']['镇']; g = np.s_[y + 1400:y + 1400 + 117, x - 640:x - 640 + 588]; 去 = np.zeros((560, 3600), bool); 去[g] = (管[..., 3] > 0) & (减[..., 3] == 0) & 改[g]; 无 = 有.copy(); 无[去] = 旧[去]
a = json.loads((渠_ / 'sand_qu_x2/位置.json').read_text())['动画']['水']; w, h = a['宽'], a['高']; G = np.s_[a['y']:a['y'] + h, 1200 + a['x']:1200 + a['x'] + w]; print('水', a['x'], a['y'], w, h)
条 = {n: (np.array(Image.open(工 / f'水_x2_{n}.png').convert('RGBA')), at, s) for n, at, s in ((0, (1840, -1124), (400, 51)), (1, (2240, -1130), (400, 52)))}
for i in range(NF):
    源图 = np.array(Image.open(渠_ / f'sand_qu_x2/水_{i}.png').convert('RGBA')); 全 = np.zeros((560, 3600, 4), np.uint8); 全[G] = 源图; 水 = 全[..., 3] > 0
    A, 用 = 算(有, 去, 水, i); B_, _ = 算(无, 去, 水, i); 差 = np.abs(A.astype(int) - 全[..., :3]).max(-1); 暗 = 用 & (差 <= 26) & (全[..., :3].max(-1) < 118); o = 全.copy(); o[暗, :3] = np.clip(全[暗, :3].astype(int) + (B_.astype(int) - A.astype(int))[暗], 0, 255); Image.fromarray(o[G]).save(出 / f'sand_qu_x2/水_{i}.png')
    for n, (t, at, s) in 条.items():
        竖 = t.shape[0] == s[1] * 8; c = np.s_[i * s[1]:(i + 1) * s[1], :s[0]] if 竖 else np.s_[:s[1], i * s[0]:(i + 1) * s[0]]; f = t[c].copy(); u = at[0] - 640
        # 工程里那条是从源图裁的（全 的第 r 行 = 镇 y -1400 + r），对得上才改
        if i == 0:
            xs = np.nonzero(f[..., 3].any(0))[0]; 好 = [(int((np.abs(全[yy:yy + s[1], u:u + s[0], :3].astype(int) - f[..., :3])[f[..., 3] > 0] > 0).sum()), yy) for yy in (at[1] + 1400,)]; 条[n] = (t, at, s); 条位 = globals().setdefault('条位', {}); 条位[n] = min(好); print('条', n, '竖' if 竖 else '横', t.shape, '对得上，差的格', min(好))
        yy = 条位[n][1]; m = 暗[yy:yy + s[1], u:u + s[0]] & (f[..., 3] > 0); f[m] = o[yy:yy + s[1], u:u + s[0]][m]; t[c] = f
    print(i, '倒影格', int(用.sum()), '改', int(暗.sum()), '没改', int((用 & ~暗).sum()))
for n, (t, _, _) in 条.items(): Image.fromarray(t).save(出 / f'水_x2_{n}.png')
