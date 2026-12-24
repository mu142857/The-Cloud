"""所有能单独拿走的小件排一张 → _preview/小件.png（每件连影子，浅底上看边缘完不完整）。"""
from 看 import *
its = [(p, OUT / i / '小件') for i in ('potter', 'tiler') for p in json.loads((OUT / i / f'{i}.json').read_text())['props']]; W = sum(p['w'] + 34 for p, _ in its); im = Image.new('RGBA', (W, 92), (226, 214, 200, 255)); im.paste((190, 120, 92, 255), (0, 66, W, 92)); x = 6
for p, d in its: put(im, Image.open(d / f"{p['id']}_影.png"), x, 80 - 11); put(im, Image.open(d / f"{p['id']}.png"), x, 80 - p['h']); x += p['w'] + 34
im.resize((W * 3, 276), 0).save(OUT / '_preview' / '小件.png')
