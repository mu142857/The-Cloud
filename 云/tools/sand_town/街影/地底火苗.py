"""地底下没有天光：火苗中午什么颜色，傍晚还是什么颜色。在 云/planets 下跑：python3 -B ../tools/sand_town/街影/地底火苗.py [对比图写到哪]
不碰工程。缸屋小炉不改：傍晚那团橙火比改白了的好看（主对话定的）。出 云/art/sand_town/地底火苗/待审/ 两张火心和 件.json。暗渠四朵只加 dusk，图不换；屋里两样原图连着炉身和墙上的亮，只把火心抠出来另盖一张，炉身和墙照旧跟着屋里变。
dusk = 亮 ÷ 它那儿傍晚本来乘的（暗渠是 地下色，屋里是 屋里）：stream.gd 的 _wide_tone 会除以「亮」，着色器再乘 地下色 或 屋里，乘完正好是 1。air_new.json 里 evening 这三个数改了要重跑"""
import json, sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parents[3] / 'art/sand_town/地底火苗'; 待 = OUT / '待审'; 晚 = json.loads(Path('data/air_new.json').read_text())['时段']['evening']
W = {w['pic'][len('res://planets/art/jing/新/'):-4]: w for w in json.loads(Path('data/maps/sand_jing.json').read_text())['wide'] if '/art/jing/新/' in w['pic']}
数 = lambda k: [round(a / b, 3) for a, b in zip(晚['亮'], 晚[k])]
渠 = {'渠/火苗_0': '暗渠 x1 的灯', '渠/灯火_x2_0': '采石场的灯', '渠/灯火_x3_0': '暗渠 x3 的灯', '渠/灯火_x4_0': '暗渠 x4 的灯'}
屋 = {'火/淘家灶里的炭': ('淘家灶里的炭', (0, 0, 17, 10), 165, 'sand_qu_x2/tao'), '火/淘家油灯': ('淘家油灯', (35, 34, 49, 48), 190, 'sand_qu_x2/tao')}      # 火心在一格里的哪一块、红到多少算火
def 抠(n):
    名, (x0, y0, x1, y1), 红, _ = 屋[n]; w = W[n]; a = np.array(Image.open(w['pic'].removeprefix('res://planets/')).convert('RGBA')); k = w['size'][0]; c = w['cells']; o = np.concatenate([a[y0:y1, i * k + x0:i * k + x1] for i in range(c)], 1); m = (o[..., 0] > 红) & (o[..., 3] > 0); o[~m] = 0
    return o, {**{q: v for q, v in w.items() if q in ('look', 'sway', 'start', 'layer', 'cells', 'over', 'inside')}, 'pic': 'res://planets/art/jing/新/' + n + '_火.png', 'at': [w['at'][0] + x0, w['at'][1] + y0], 'size': [x1 - x0, y1 - y0], 'dusk': 数('屋里')}
def 图(到):
    import subprocess, tempfile; sys.path[:0] = ['tools', str(Path(__file__).parent)]; import 屋里三段 as R
    K, w, h = 4, 84, 50; F = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 15); Z = Image.new('RGB', ((w * K + 6) * 3, (h * K + 24) * 7), (24, 18, 16)); d = ImageDraw.Draw(Z); t = tempfile.mkdtemp() + '/t.png'
    def 贴(底, im, x, y, 乘=(1, 1, 1)): im = np.array(im.convert('RGBA')).astype(float); im[..., :3] *= 乘; o = 底.convert('RGBA'); s = Image.new('RGBA', o.size); s.paste(Image.fromarray(im.clip(0, 255).round().astype(np.uint8)), (x, y)); o.alpha_composite(s); return o.convert('RGB')
    格 = lambda n: Image.open(W[n]['pic'].removeprefix('res://planets/')).convert('RGBA').crop((0, 0, *W[n]['size'])); 行 = []
    for n, 说 in 渠.items():
        q = W[n]; x, y = q['at'][0] + q['size'][0] // 2 - w // 2, q['at'][1] + q['size'][1] // 2 - h // 2; r = []
        for 段 in ('noon', 'evening'): subprocess.run([sys.executable, '-B', 'tools/town_map.py', '屏', str(x - 190), str(y - 110), t, '--newlook', '--时段', 段], check=True, capture_output=True); r.append(Image.open(t).convert('RGB').crop((190, 110, 190 + w, 110 + h)))
        行.append((说, r + [贴(r[1], 格(n), q['at'][0] - x, q['at'][1] - y)]))
    for n, (说, 框, _, 间) in 屋.items():
        q = W[n]; ox, oy = R.T[间]['在'] if hasattr(R, 'T') else json.loads(Path('data/sun/taowa.json').read_text())['屋'][间]['在']; o, e = 抠(n); 火 = Image.fromarray(o[:, :e['size'][0]]); cx, cy = e['at'][0] + e['size'][0] // 2 - ox - w // 2, e['at'][1] + e['size'][1] // 2 - oy - h // 2; r = []
        for 段, 乘 in (('noon', (1, 1, 1)), ('evening', 晚['屋里'])): b = Image.fromarray(np.asarray(R.屋(间, 段))[..., :3].clip(0, 255).astype(np.uint8)); r.append(贴(b, 格(n), q['at'][0] - ox, q['at'][1] - oy, 乘))
        r.append(贴(r[1], 火, e['at'][0] - ox, e['at'][1] - oy)); 行.append((说, [i.crop((cx, cy, cx + w, cy + h)) for i in r]))
    for i, (说, r) in enumerate(行):
        for k, (im, s) in enumerate(zip(r, ('中午', '傍晚 旧', '傍晚 新'))): Z.paste(im.resize((w * K, h * K), 0), (k * (w * K + 6), i * (h * K + 24) + 20)); d.text((k * (w * K + 6) + 2, i * (h * K + 24) + 1), 说 + ' ' + s, (240, 220, 180), F)
        a, b, c = [np.asarray(im).astype(int) for im in r]; m = (b != c).any(-1); 旁 = np.pad(m, 5)[2:-2, 2:-2] if 0 else None; print(说, '变的格', int(m.sum()), '火心 中/旧/新', *[im[m].mean(0).round().astype(int).tolist() for im in (a, b, c)], '旁边 中/晚', *[im[~m].mean(0).round().astype(int).tolist() for im in (a, b)])
    Z.save(到)
if __name__ == '__main__':
    待.mkdir(parents=True, exist_ok=True); 件 = []
    for n in 屋: o, e = 抠(n); Image.fromarray(o).save(待 / (n.split('/')[1] + '_火.png')); 件.append({'跟在': n, '条': e})
    (OUT / '件.json').write_text(json.dumps({'只加dusk': {n: 数('地下色') for n in 渠}, '新加': 件}, ensure_ascii=False, indent=1)); print(数('地下色'), 数('屋里'))
    if len(sys.argv) > 1: 图(sys.argv[1])
