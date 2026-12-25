"""快手睡着放进茶馆二楼看（不开 Godot）：python3 -B kuai_place.py。陶片、胳膊按 cloud_steam/scripts/nap_pick.gd 里的位置画；主角只会站着，触手没画。
她站在胸口左边 44 格。nap_pick.gd 的 STAND 现在是 27，那样触手把他的脸全挡住"""
import sys; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as T, crowd_place, liu
from tou_place import *
area, cam, hero = 'sand_ji_x4', [8790, 440], (9010-4-44, 606); C = tou.cells('kuai'); 旧 = [cellof(游 / 'art/patrol', 'sand_pickpocket', i) for i in (12, 21, 26)]
real = Path.read_text; Path.read_text = lambda s, *a, **k: real(s, *a, **k).replace('"when": ["evening"], "unless": "other_day"', '"when": []') if s.name == 'world.json' else real(s, *a, **k)      # 只看换地方的那天
crowd_place.INSIDE = True; T.WHERE = area; draw, X, Y = stage(cam, 'sand_pickpocket', hero, 'evening'); print(X, Y)
CLAY = [(222, 146, 102), (238, 176, 128), (206, 124, 86)]
def string(long, side=-1, hid=0):
    """露在外头那串：从怀里垂到地上，再朝她那边搭着"""
    o = np.zeros((68, 80, 4), np.uint8); at = lambda d: (32, 56+min(d, 6)) if d <= 6 else (32+side*(d-6), 62)
    for d in range(hid, long+1): x, y = at(d); o[y, x] = (122, 88, 62, 255)
    for k, d in enumerate(range(3, long+1, 6)):
        if d < hid: continue
        x, y = at(d); w = 3 if k % 2 == 0 else 4; o[y-2:y+1, x-1:x-1+w] = (*CLAY[k % 3], 255); o[y, x:x-1+w] = (150, 78, 56, 255); o[y-2, x-k % 2:x-k % 2+2] = (255, 220, 172, 255)
    return o
def d(q, long=6, arm=None, hid=0, up=0):
    z = shine(q, X, Y-1, False, cam, area, 0., f'{area}/cha'); t = [(z[0], int(z[1]), int(z[2])), (string(long, hid=hid), X-36, Y-64)]
    if arm is not None: a = shine(np.roll(C[arm][0], -up, 0), X, Y-1, False, cam, area, 0., f'{area}/cha'); t.append((a[0], int(a[1]), int(a[2])))
    return draw([(np.zeros((68, 80, 4), np.uint8), 1, 0)], t)
if __name__ == '__main__':
    b = (X-cam[0]-90, Y-cam[1]-62, X-cam[0]+60, Y-cam[1]+13); c = lambda *a, **k: d(*a, **k).crop(b)
    P = [('现在的：瘪', c(旧[0])), ('现在的：鼓', c(旧[1])), ('现在的：背过身', c(旧[2])), ('换上：瘪着，抽得动', c(C[16][0])), ('鼓到一半', c(C[19][0])), ('鼓足了', c(C[21][0])), ('先兆：帽子一顶', c(C[22][0])), ('尾巴尖往下放', c(C[23][0])), ('放平了', c(C[24][0], 15)), ('翻到一半', c(C[25][0], 15, hid=5)), ('背朝外，瘪', c(C[26][0], 15, hid=5)), ('背朝外，鼓', c(C[28][0], 15, hid=5)),
         ('按错：抬起来', c(C[20][0], 15, 29)), ('拍下来', c(C[20][0], 15, 30)), ('抱着翻过去', c(C[25][0], 15, 31, 5))]; board(P, D / '快手睡着_4倍.png', cols=3)
    w = I.new('RGB', (1440, 540)); [(w.paste(z, (480*i, 0)), w.paste(z.convert('L').convert('RGB'), (480*i, 270))) for i, z in enumerate((d(旧[0]), d(C[16][0]), d(C[21][0])))]; w.save(D / '快手睡着_原大和去色.png')
    IN, TOP, OUT, FLAT = [17, 17, 18, 18, 19, 19, 20, 20, 21], [21]*4, [20, 19, 18, 18, 17], [16]*14; OVER = [25, 25, 26, 26, 27, 27, 28, 28, 28, 27, 27, 26, 26, 26, 26, 25, 25]; m = {}
    F = [(i, None, 0) for i in IN+TOP+OUT+FLAT+IN+TOP+OUT+[16]*5+[22]*3+[23]*3+[24]*2+OVER+[24, 24, 23, 23]+FLAT[:6]+IN]+[(20, None, 0)]*3+[(20, 29, 0)]*2+[(20, 30, 0)]*5+[(20, 30, 2), (20, 30, 0), (20, 30, 2), (20, 30, 0), (20, 30, 0)]+[(25, 31, 0)]*2+[(27, 31, 0)]*4+[(28, 31, 0)]*4+[(27, 31, 0)]*3+[(26, None, 0)]*2+[(25, None, 0)]*2+[(24, None, 0)]*2+[(23, None, 0)]*2+[(16, None, 0)]*8
    film([m.setdefault(q, c(C[q[0]][0], 15, q[1], 5 if q[0] >= 25 else 0, q[2])) for q in F], D / '动图_快手睡着.gif'); print(len(F))
