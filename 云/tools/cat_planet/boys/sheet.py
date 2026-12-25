"""三种造型放在一起，再和巨型女性、主角按同一比例站一排。出到 art/cat_planet/_concept/男性/。"""
import os, sys
from kit import *
from a import make_a
from b import make_b
from c import make_c
from PIL import ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '../../../art/cat_planet/_concept/男性')
os.makedirs(OUT, exist_ok=True)
FONT = sys.argv[1]
BG = (176, 196, 190, 255); GROUND = (150, 160, 150, 255)
ims = [make_a(), make_b(), make_c()]
names = ['发射站职员', '邮差（不肯戴设备）', '保养工']

# 一、三种造型，6 倍
K = 6
W1, H1 = 44 * 3 + 6, 62
s = Image.new('RGBA', (W1, H1), BG)
for k, im in enumerate(ims):
    s.alpha_composite(im, (6 + 44 * k, H1 - 4 - im.height))
s = up(s, K)
big = Image.new('RGBA', (s.width, s.height + 40), BG); big.alpha_composite(s)
d = ImageDraw.Draw(big); f = ImageFont.truetype(FONT, 22)
for k, n in enumerate(names):
    d.text(((6 + 44 * k + 18) * K, s.height + 6), n, (50, 60, 70), font=f, anchor='ma')
big.save(os.path.join(OUT, '三种造型_6倍.png'))

# 二、同一比例站一排，3 倍。参数：字体、巨型女性的定稿图、其余对照（蛇女、主角截图）
fy = 124
row = Image.new('RGBA', (470, 132), BG)
row.paste(GROUND, (0, fy + 1, 470, 132))
x = 6
if len(sys.argv) > 2:
    g = Image.open(sys.argv[2]).convert('RGBA'); g = g.crop(g.getbbox())
    row.alpha_composite(g, (x, fy + 1 - g.height)); x += g.width + 14
for im in ims:
    row.alpha_composite(im, (x, fy + 1 - im.height)); x += 44
x += 4
for ref in sys.argv[3:]:
    h = Image.open(ref).convert('RGBA')
    row.alpha_composite(h, (x, fy + 1 - h.height)); x += h.width + 12
row = row.crop((0, 0, x, 132))
up(row, 3).save(os.path.join(OUT, '比大小_3倍.png'))
for n, im in []:
    im.save(os.path.join(OUT, f'{n}.png'))
print(big.size, row.size)
