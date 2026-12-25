"""第 13～18 位放进集市看（不开 Godot）：python3 -B pai4_place.py    写到 正式/全体再排一遍/放进镇里_第4轮.png"""
import sys; sys.argv = ['x']; sys.dont_write_bytecode = True
from crowd_place import *
D = Path(__file__).resolve().parents[2] / 'art/characters/_新设计/正式/全体再排一遍'
NEW = {4, 9, 11, 13, 14, 16}; seen_ = []
def sheet(i, q): seen_.append(i); return cellof(D if i in NEW else 旧, f'sand_crowd_{i:02d}', q)
who = {}
V_ = [v_ for v_ in VIEW if v_[1] in ('集05', '集21', '集22', '集16')]; W = I.new('RGB', (1930, len(V_)*550))
for r, (t, c, o, p) in enumerate(V_):
    for k, part in enumerate((p, 'evening')): seen_.clear(); im, _, seen = shot(SH[c], part, sheet, who, o); print(t, part, sorted({s[0] for s in seen} & NEW)); W.paste(im.resize((960, 540), 0), (k*970, r*550))
W.save(D / '放进镇里_第4轮.png')
