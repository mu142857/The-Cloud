"""凉沟黑道洞顶漏下来那线光里的灰，画到看图上。数读 data/air_new.json「缝尘」，算法和 scripts/air_life.gd 的 _crack() 一样。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/街影/缝尘.py 出.png    上排中午、下排傍晚，左起没灰、隔两秒一帧"""
import json, math, sys, numpy as np; from PIL import Image
A = json.load(open('data/air_new.json'))['缝尘']; h = lambda n: (lambda v: v - math.floor(v))(math.sin(n * 12.9898) * 43758.5453)
def 点(q, t):
    for i in range(q['颗']):
        u = t / q['命'] + i / q['颗']; age = u - math.floor(u); n = math.floor(u) * 13. + i; s = .04 + .84 * h(n) + .10 * age; w = q['宽'][0] + (q['宽'][1] - q['宽'][0]) * s
        x = q['从'][0] + (q['到'][0] - q['从'][0]) * s + min(max((h(n + 7) - .5) * w + math.sin(age * 3 + n), -w / 2), w / 2); y = q['从'][1] + (q['到'][1] - q['从'][1]) * s
        yield math.floor(x), math.floor(y), math.floor(math.sin(age * math.pi) * 4 + .5) / 4 * (q['透'][1] if h(n + 3) > .6 else q['透'][0])
if __name__ == '__main__':
    q = A[0]; 图 = np.array(Image.open('../云/art/sand_town/凉沟/黑道亮/看/黑道_改前改后.png').convert('RGB')).astype(float); 角 = (5498, -1728); 行 = []
    for 列, 晚 in ((1, 0), (3, 1)):
        a = 图[546:546 + 540:2, 列 * 966:列 * 966 + 960:2]; r = [a]
        for t in (100., 102., 104.):
            b = a.copy()
            for x, y, k in 点(q, t): X, Y = x - 角[0], y - 角[1]; b[Y, X] = b[Y, X] * (1 - k) + np.array(q['晚色' if 晚 else '色']) * k
            r.append(b)
        行.append(np.hstack([np.pad(c[30:240, 310:420], ((0, 2), (0, 2), (0, 0))) for c in r]))
    i = Image.fromarray(np.vstack(行).astype(np.uint8)); i.resize((i.width * 4, i.height * 4), 0).save(sys.argv[1])
    for s in (.2, .5, .8): x = int(q['从'][0] + (q['到'][0] - q['从'][0]) * s) - 角[0]; y = int(q['从'][1] + (q['到'][1] - q['从'][1]) * s) - 角[1]; print(s, 图[546 + y * 2, 966 + (x - 8) * 2:966 + (x + 9) * 2:2].astype(int).max(-1).tolist(), 图[546 + y * 2, 966 + x * 2].tolist())
