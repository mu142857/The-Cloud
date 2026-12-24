"""看房.py <id> [倍数]：上=外面，下=前墙淡掉。→ _preview/看_<id>.png。底色是崖面 / 天的颜色。"""
import sys; from PIL import Image; from pathlib import Path
OUT = Path(__file__).resolve().parents[2] / 'art' / 'sand_town'
def pile(id, wall, front=True):
    o = lambda n: Image.open(OUT / id / f'{n}.png'); im = o('屋身').copy(); im.alpha_composite(o('室内'))
    if not wall and (OUT / id / '漏光.png').exists(): im.alpha_composite(o('漏光'))
    if wall:
        im.alpha_composite(o('前墙'))
        if front and (OUT / id / '前景.png').exists(): im.alpha_composite(o('前景'))
    return im
if __name__ == '__main__':
    id = sys.argv[1]; k = int(sys.argv[2]) if len(sys.argv) > 2 else 4; a, b = pile(id, True), pile(id, False); up = id in ('piao', 'bank', 'liang', 'tuo', 'shu'); im = Image.new('RGBA', (a.width, a.height * 2 + 12), (200, 214, 214, 255) if up else (196, 152, 128, 255))
    for i, q in enumerate((a, b)): im.alpha_composite(q, (0, i * (a.height + 6))); im.paste((150, 92, 74, 255), (0, i * (a.height + 6) + a.height, a.width, i * (a.height + 6) + a.height + 6))
    im.resize((im.width * k, im.height * k), 0).save(OUT / '_preview' / f'看_{id}.png')
