"""整群站在街上看（不开 Godot）：python3 -B pai5_place.py [第几张起 几张]    写到 正式/全体再排一遍/整群_站在街上_<1..>.png
挑的是人最多的、矮胖最多的、全是有名字的那几屏；新画的四位从 正式/ 里拿。"""
import sys; A_ = sys.argv[1:]; sys.argv = ['x']; sys.dont_write_bytecode = True
from crowd_place import *
D = Path(__file__).resolve().parents[2] / 'art/characters/_新设计/正式/全体再排一遍'; NEW = {2, 3, 6, 18}
def sheet(i, q): return cellof(D if i in NEW else 旧, f'sand_crowd_{i:02d}', q)
V_ = [('集01', 'evening'), ('集06', 'afternoon'), ('集10', 'afternoon'), ('集22', 'morning'), ('集08', 'evening'), ('集05', 'noon'), ('集23', 'noon'), ('镇08', 'afternoon')]; L = {q['号']: q for q in J(云 / 'docs/砂岩星球/打磨/镜头.json')['镜头']}
for r, (c, part) in list(enumerate(V_))[int(A_[0]) if A_ else 0:][:int(A_[1]) if A_ else 99]:
    im, _, seen = shot(L[c]['镜头'], part, sheet, {}, tuple(L[c]['脚'])); im.save(D / f'_屏_{r}.png'); print(c, part, sorted(s[0] for s in seen), flush=True)
if all((D / f'_屏_{r}.png').exists() for r in range(len(V_))):
    for k in (0, 1):
        o = I.new('RGB', (1930, 1090))
        for i in range(4): o.paste(I.open(D / f'_屏_{k*4+i}.png').resize((960, 540), 0), (i % 2*970, i//2*550))
        o.save(D / f'整群_站在街上_{k+1}.png')
    g = [I.open(D / f'_屏_{r}.png').convert('L').convert('RGB') for r in range(len(V_))]; o = I.new('RGB', (4*484, 2*274)); [o.paste(q, (i % 4*484, i//4*274)) for i, q in enumerate(g)]; o.save(D / '整群_站在街上_去色.png'); [(D / f'_屏_{r}.png').unlink() for r in range(len(V_))]
