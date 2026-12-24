"""所有能单独拿走的小件排一张 → _preview/小件.png（浅底上看边缘完不完整）。"""
from 看 import *
its = [(p, OUT / i / '小件') for i in ('pi', 'yan') for p in json.loads((OUT / i / f'{i}.json').read_text())['props']]; W = sum(p['w'] + 16 for p, _ in its); im = Image.new('RGBA', (W, 130), (226, 224, 218, 255)); im.paste((176, 122, 98, 255), (0, 120, W, 130)); x = 8
for p, d in its: put(im, Image.open(d / f"{p['id']}.png"), x, 120 - p['h']); x += p['w'] + 16
im.resize((W * 3, 390), 0).save(OUT / '_preview' / '小件.png')
