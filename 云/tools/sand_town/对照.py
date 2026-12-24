"""和《圣诞伪人》的房子并排放：左边标杆，右边陶瓦镇。→ _preview/对照_圣诞伪人.png"""
from 看 import *
D = Path('/Users/jiamulin/Desktop/程序programs/小游戏/圣诞伪人/美术/街'); k = 3
def xm(i): a = Image.open(D / f'房子_{i}.png').convert('RGBA'); a.alpha_composite(Image.open(D / f'房子_{i}_灯.png').convert('RGBA')); return a
def crop_(a, base): b = a.getbbox(); return a.crop((b[0], b[1], b[2], b[3])), base - b[1]
h = {i: json.loads((D / '数据' / f'{i}.json').read_text())['h'] for i in ('daxiong', 'ron')}
def ours(i): J = json.loads((OUT / i / f'{i}.json').read_text()); im = Image.new('RGBA', (J['w'] + 60, J['h'] + 60)); draw(im, i, 30, 50); return im, 50 + J['base']
its = [(xm(i), h[i]) for i in ('daxiong', 'ron')] + [ours(i) for i in ('pi', 'yan')]; W = sum(a.width + 10 for a, _ in its); up = max(b for _, b in its) + 6; dn = 66; im = Image.new('RGBA', (W, up + dn)); x = 0
for n, (a, b) in enumerate(its):
    im.paste((58, 62, 96, 255) if n < 2 else (206, 214, 216, 255), (x, 0, x + a.width + 10, up + dn))
    if n > 1: im.paste((150, 92, 74, 255), (x, up, x + a.width + 10, up + dn))
    im.alpha_composite(a, (x + 5, up - b)); x += a.width + 10
im.resize((im.width * 2, im.height * 2), 0).save(OUT / '_preview' / '对照_圣诞伪人.png')
