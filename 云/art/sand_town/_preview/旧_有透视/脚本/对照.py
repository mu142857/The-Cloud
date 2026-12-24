"""和《圣诞伪人》的房子并排放：左边标杆，右边陶瓦镇。→ _preview/对照_圣诞伪人.png"""
from 看 import *
D = Path('/Users/jiamulin/Desktop/程序programs/小游戏/圣诞伪人/美术/街'); k = 3
def xm(i): a = Image.open(D / f'房子_{i}.png').convert('RGBA'); a.alpha_composite(Image.open(D / f'房子_{i}_灯.png').convert('RGBA')); return a
def crop_(a, base): b = a.getbbox(); return a.crop((b[0], b[1], b[2], b[3])), base - b[1]
L_ = [(xm('daxiong'), None), (xm('ron'), None)]; h = {i: json.loads((D / '数据' / f'{i}.json').read_text())['h'] for i in ('daxiong', 'ron')}
its = [(L_[0][0], h['daxiong']), (L_[1][0], h['ron'])] + [(lambda a, J: crop_(a, J['base']))(*stack(i)) for i in ('potter', 'tiler')]
W = sum(a.width + 10 for a, _ in its); up = max(b for _, b in its) + 6; dn = 66; im = Image.new('RGBA', (W, up + dn), (0, 0, 0, 0)); x = 0
for n, (a, b) in enumerate(its):
    im.paste((58, 62, 96, 255) if n < 2 else (222, 214, 204, 255), (x, 0, x + a.width + 10, up + dn)); 
    if n > 1: im.paste((184, 114, 86, 255), (x, up - 10, x + a.width + 10, up + dn))
    im.alpha_composite(a, (x + 5, up - b)); x += a.width + 10
im.resize((im.width * k // 2 * 1, im.height * k // 2), 0) if 0 else im.resize((im.width * 2, im.height * 2), 0).save(OUT / '_preview' / '对照_圣诞伪人.png')
