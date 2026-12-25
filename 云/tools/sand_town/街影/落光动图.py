"""光落在东西上：旧、新对照的动图。飞碟的灯在赶集路和集市各扫一段（中午、傍晚各一张），矿道油灯和灯笼棚闪、晃一圈。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/街影/落光动图.py 飞碟 noon|evening 临时夹    或    灯 临时夹（先跑过 灯晕.py 灯笼 临时夹）    或    灶火 临时夹（先跑过 灯晕.py 灶火 临时夹）。出到 云/art/sand_town/光落下/"""
import sys, importlib, json; from pathlib import Path; 这 = Path(__file__).resolve().parent; sys.path[:0] = [str(这), str(这.parent / '会动'), 'tools']; import numpy as np; from PIL import Image; import 光落下 as 光
出 = Path('../云/art/sand_town/光落下'); 图 = lambda q: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8))
def 存动(L, 名):
    色 = Image.new('RGB', (L[0].width, L[0].height * 2)); 色.paste(L[0], (0, 0)); 色.paste(L[len(L) // 2], (0, L[0].height)); 板 = 色.quantize(255, dither=0); F = [q.quantize(palette=板, dither=0) for q in L]; F[0].save(出 / 名, save_all=True, append_images=F[1:], duration=100, loop=0); print(名, L[0].size, len(L), (出 / 名).stat().st_size // 1024, 'KB')
def 飞碟(段, 夹):
    H = importlib.import_module('换段'); 界 = (.40, .56) if 段 == 'evening' else (.52, .70); 行 = []; 字 = dict(noon='中午', evening='傍晚')[段]
    for 名, cx, cy, 她, 从, 到, 框 in (('赶集', 4666, 190, 4850, 4835, 4935, (110, 90, 350, 225)), ('集市', 6700, 90, 6892, 6868, 6905, (100, 110, 340, 245))):
        src = Path('tools/drone_look.py').read_text(); src = src[:src.index('KIT = {')].replace('Path(__file__).resolve().parents[1]', 'Path.cwd()'); D = {'__name__': 'd'}; 旧参 = sys.argv; sys.argv = ['x'] + (['--集市'] if 名 == '集市' else []); exec(compile(src, 'd', 'exec'), D); sys.argv = 旧参
        p = Path(夹) / f'动底_{名}_{段}.png'
        if not p.exists(): 图(H.一格(H.开(cx, cy), cx, cy, 段, 段, 1, True, 她) / 255.).save(p)
        c = np.array(Image.open(p).convert('RGB')).astype(float) / 255; Y, X = np.mgrid[:270, :480]; 地 = np.array([D['floor'](cx + i + .5) for i in range(480)])[None]; ly = int(D['D']['lens_y']); g = D['L']['灯']; 帧 = []; 多 = 0; 沙 = []
        for n in range(24):
            dx = 从 + (到 - 从) * (.5 - .5 * np.cos(2 * np.pi * n / 24)); m, pool, mote = D['beam_mask'](cx, cy, dx, n * .1, dx, ly); vx, vy = dx - X - cx, ly - Y - cy; k = np.maximum(np.hypot(vx, vy), 1); 对 = 光.飞碟灯(c, m, pool, mote * 0, Y + cy >= 地 - 1, 地 - cy - Y, (vx / k, vy / k), g, 界); 旧亮, 新亮 = [光.亮(q) * 255 for q in 对]; z = 新亮 > 150; 多 = max(多, int(((新亮 - 旧亮)[z] > 3).sum())); 照着 = (m + pool > .3) & (Y + cy >= 地 - 1) & (光.亮(c) > .68); 沙.append(((新亮 - 光.亮(c) * 255)[照着].mean(), (旧亮 - 光.亮(c) * 255)[照着].mean()) if 照着.any() else (0, 0)); 帧.append([图(q).crop(框).resize((480, 270), 0) for q in 光.飞碟灯(c, m, pool, mote, Y + cy >= 地 - 1, 地 - cy - Y, (vx / k, vy / k), g, 界)])
        行.append(帧); print(名, 字, '很亮处比平着加的亮过 3 的格数', 多, '；灯下亮沙比没照时 新/旧', np.round(np.mean(沙, 0), 1))
    L = []
    for n in range(24):
        W = Image.new('RGB', (966, 546), (12, 8, 8))
        for r in range(2):
            for i in range(2): W.paste(行[r][n][i], (i * 486, r * 276))
        L.append(W)
    存动(L, f'动_飞碟的灯_{字}_左旧右新.gif'); L[8].save(出 / f'格_飞碟的灯_{字}_左旧右新.png')
def 灯(夹):
    from 底 import 取; J = json.loads(Path('data/maps/sand_jing.json').read_text())['wide']; A = [np.array(Image.open(出 / q).convert('RGBA')).astype(float) / 255 for q in ('原样/光柱_yaopo.png', '光柱_yaopo.png')]; 行 = [[] for _ in range(4)]
    for i, (x, y) in enumerate(((1671, 538), (2361, 584), (2716, 598))):
        c = 取(x - 80, y - 60, 160, 110).astype(float) / 255; c = c[..., :3] * c[..., 3:] * np.array([.66, .62, .62]); 名 = f'矿道油灯{i + 1}_光.png'; w = next(q for q in J if q['pic'].endswith('/' + 名)); dx, dy = w['at'][0] - x + 80, w['at'][1] - y + 60; W_, H_ = w['size']
        for n in range(48):
            一 = []
            for j, d in enumerate(('原样', '火')):
                g = A[j][y - 60 + 270:y + 50 + 270, x - 80 - 1440:x + 80 - 1440]; o = c + g[..., :3] * (g[..., 3:] > 0); f = np.array(Image.open(出 / d / 名).convert('RGBA')).astype(float)[:, n % 16 * W_:(n % 16 + 1) * W_] / 255; h = min(H_, 110 - dy); o[dy:dy + h, dx:dx + W_] += f[:h, :, :3] * (f[:h, :, 3:] > 0); 一.append(图(o).resize((320, 220), 0))
            行[i].append(一)
    c = np.array(Image.open(Path(夹) / '灯笼棚底.png').convert('RGB')).astype(float) / 255; e = json.loads((出 / '灯笼棚/落光.json').read_text()); F = np.array(Image.open(出 / '灯笼棚' / e['pic']).convert('RGBA')).astype(float) / 255; W_, H_ = e['size']; x, y = e['at'][0] - 8540, e['at'][1] - 60; b = (140, 115, 326, 243)
    for n in range(48): o = c.copy(); f = F[:, n % 24 * W_:(n % 24 + 1) * W_]; o[y:y + H_, x:x + W_] += f[..., :3] * (f[..., 3:] > 0); 行[3].append([图(q).crop(b).resize((320, 220), 0) for q in (c, o)])
    L = []
    for n in range(48):
        W = Image.new('RGB', (4 * 324, 444), (12, 8, 8))
        for r in range(4):
            for j in range(2): W.paste(行[r][n][j], (r * 324, j * 224))
        L.append(W)
    存动(L, '动_油灯三盏和灯笼棚_上旧下新.gif'); L[0].save(出 / '格_油灯三盏和灯笼棚_上旧下新.png')
def 灶火(夹):
    件 = {q['图']: q for q in json.loads(Path('art/newlook/morning/件.json').read_text())}; 底 = np.array(Image.open(Path(夹) / '灶底_无.png').convert('RGB')).astype(float) / 255; L = []
    for n in range(12):
        W = Image.new('RGB', (1448, 658), (12, 8, 8))
        for j, d in enumerate(('原样', '早上')):
            a = 底.copy()
            for 名 in ('早饭火_光', '灶_崖里1_光', '灶_崖里2_光'):
                for k, 加 in ((名[:-2], False), (名, True)):
                    f = np.array(Image.open(出 / d / (k + '.png') if 加 else Path('art/newlook/morning') / (k + '.png')).convert('RGBA')).astype(float) / 255; w = f.shape[1] // 12; f = f[:, n * w:n * w + w]; x, y = 件[k]['在'][0] - 1170, 件[k]['在'][1] - 140; z = a[y:y + f.shape[0], x:x + w]; f = f[:z.shape[0], :z.shape[1]]; m = f[..., 3:]; z[:] = np.minimum(z + f[..., :3] * (m > 0), 1) if 加 else z * (1 - m) + f[..., :3] * m
            q = 图(a); W.paste(q.crop((330, 190, 480, 260)).resize((720, 336), 0), (j * 726, 0)); [W.paste(q.crop(b).resize((358, 318), 0), (j * 726 + i * 362, 340)) for i, b in enumerate(((95, 65, 185, 145), (300, 50, 390, 130)))]
        L.append(W)
    存动(L, '动_早上三处灶火_左旧右新.gif'); L[3].save(出 / '格_早上三处灶火_左旧右新.png')
if __name__ == '__main__': 飞碟(sys.argv[2], sys.argv[3]) if sys.argv[1] == '飞碟' else 灶火(sys.argv[2]) if sys.argv[1] == '灶火' else 灯(sys.argv[2])
