"""把待审三样叠进去拍。 python3 -B 看新.py 对 输出.png 脚x,脚y … [--晚]   每个点一行：左原来、右改后；拍新(x,y,段) 给别处用"""
import sys; A = sys.argv[1:]; import 看 as K, json; from pathlib import Path; from PIL import Image
D = K.H.parents[2] / 'art/sand_town/赶集路整段/待审'; T_ = K.W.R / 'tools/town_map.py'; 原码 = compile(T_.read_text(), str(T_), 'exec')
def 新件(): return [{**q, 'pic': 'res://planets/../art/sand_town/赶集路整段/待审/' + q['pic']} for q in json.loads((D / '位置.json').read_text()).values()]
def 拍新(x, y, 段='noon', **k):
    K.W._码[T_] = compile(T_.read_text() + '\nJ["wide"].extend(' + repr(新件()) + ')\n', str(T_), 'exec')
    try: return K.拍(x, y, 段, **k)
    finally: K.W._码[T_] = 原码
if __name__ == '__main__':
    段 = 'evening' if '--晚' in A else 'noon'; P = [tuple(float(v) for v in a.split(',')) for a in A[2:] if ',' in a]; o = Image.new('RGB', (1928, len(P) * 544))
    for i, (x, y) in enumerate(P): [o.paste(f(x, y, 段).resize((960, 540), 0), (j * 964, i * 544)) for j, f in enumerate((K.拍, 拍新))]
    o.save(A[1])
