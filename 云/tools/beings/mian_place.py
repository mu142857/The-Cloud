"""面铺和拉坯铺的四位放进真画面里看（不开 Godot）：python3 -B mian_place.py 旧 | 新。打光照 air.gd 的算法"""
import sys; WH = sys.argv[1]; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as T, crowd_place
from tou_place import *
if WH == '新':                                                                                        # 蒸姨往右挪，脸从两个人中间露出来；world.json 没动，只在内存里试
    real = Path.read_text; Path.read_text = lambda s, *a, **k: real(s, *a, **k).replace('"who": "sand_zhengyi", "at": 287', '"who": "sand_zhengyi", "at": 304') if s.name == 'world.json' else real(s, *a, **k)
WHO = {'keng': ('sand_dakeng', None, '大坑'), 'er': ('sand_erkeng', None, '二坑'), 'yuan': ('sand_zhiyuan', 'mian', '小职员'), 'man': ('sand_manyi', 'pi', '满姨')}
RES = {r['who']: r for r in J(游 / 'data/world.json')['planets']['sand']['residents'] if r['who'].startswith('sand_')and 'noon' in r['when']}
def scene(n, cam, hero):
    who, house, name = WHO[n]; crowd_place.INSIDE = bool(house); T.WHERE = 'sand_huaishu'; draw, X, Y = stage(cam, who, hero, 'noon'); f = RES[who]['facing']
    def d(cells):                                                                                     # cells = [(谁, 素图或 None)]
        o = []
        for m, q in cells:
            r = RES[WHO[m][0]]; g = r['facing']; h = WHO[m][1]; x, y = r['at'], round(r['y'])+1
            if q is None: q = cellof(游 / 'art/patrol', WHO[m][0], 0)
            q, ox, oy, _ = shine(q, x, y-1, g < 0, cam, 'sand_huaishu', 0., f'sand_huaishu/{h}' if h else None); o.append((q, int(ox), int(oy)))
        return draw([], o)
    return d
if WH == '旧':
    a = scene('keng', [90, 215], (216, 400)); b = scene('yuan', [150, 215], (460, 400)); c = scene('man', [470, 215], (800, 400)); w = I.new('RGB', (960, 810)); q = [a([('keng', None), ('er', None)]), b([('yuan', None)]), c([('man', None)])]
    for i, z in enumerate(q): w.paste(z.resize((960, 540), 0).crop((0, 200, 960, 470)), (0, 270*i))
    w.save('/private/tmp/claude-501/s/784925851940/scratchpad/w.png')

if WH == '新':
    import mian
    C = {n: tou.cells(n) for n in mian.MINE}; q = lambda n, i: (n, C[n][i][0]); P = []
    a = scene('keng', [70, 200], (216, 400)); b = scene('yuan', [170, 200], (490, 400)); c = scene('man', [470, 200], (850, 400))
    P = [('大坑 二坑：现在的', a([('keng', None), ('er', None)])), ('换上新的', a([q('keng', 0), q('er', 0)])), ('一碗倒进嘴里；面挑得老高', a([q('keng', 1), q('er', 1)])), ('小职员：现在的', b([('yuan', None)])), ('换上新的', b([q('yuan', 0)])), ('只挑一根', b([q('yuan', 1)])), ('满姨：现在的', c([('man', None)])), ('换上新的', c([q('man', 0)])), ('闭着眼赶苍蝇', c([q('man', 1)]))]
    bx = [(130, 110, 330, 215)]*3+[(140, 110, 340, 215)]*3+[(150, 110, 350, 215)]*3; board([(t, z.crop(k)) for (t, z), k in zip(P, bx)], D / '面铺四位_静图_4倍.png')
    w = I.new('RGB', (1440, 540)); [(w.paste(P[k][1], (480*i, 0)), w.paste(P[k][1].convert('L').convert('RGB'), (480*i, 270))) for i, k in enumerate((1, 4, 7))]; w.save(D / '面铺四位_静图_原大和去色.png')
