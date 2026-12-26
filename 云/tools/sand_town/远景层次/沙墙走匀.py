"""赶集路那片沙：原来越涌越快，满屏那一格停死；沙里那团光也是说走就走、说停就停。照顺滑的曲线重排（sand-far，背景突然变 第 1 轮）。
  python3 -B 沙墙走匀.py           只印新的数
  python3 -B 沙墙走匀.py 装        写进 背景/天/天.json 和 背景/天.py 的表（审过才跑），再跑 jing_make.py
两头的高低、满屏的位置（镜头 4500 换天）、4942～4950 藏在近沙后面沉完，都没变。"""
import json, re, sys; from pathlib import Path
H = Path(__file__).resolve(); T = H.parents[1]; J = H.parents[3] / 'art/sand_town/背景/天/天.json'
def 弯(x0, y0, k0, x1, y1, k1, 步):
    """从 (x0, y0) 到 (x1, y1)，起步的斜度 k0、到的斜度 k1，中间顺着弯过去"""
    o = []; w = x1 - x0
    for x in range(x0, x1 + 1, 步):
        t = (x - x0) / w; o.append([x, round((2 * t ** 3 - 3 * t * t + 1) * y0 + (t ** 3 - 2 * t * t + t) * w * k0 + (3 * t * t - 2 * t ** 3) * y1 + (t ** 3 - t * t) * w * k1, 2)])
    return o
def 新():
    沙 = 弯(1330, 116, -.229, 1730, 84.7, -.046, 40) + [[3000, 26], [3560, 12], [3740, 2], [3920, -16]] + 弯(4060, -36, -.16, 4480, -184, 0, 20) + 弯(4520, -184, 0, 4940, -28.6, .29, 20) + [[4942, -28], [4950, 340]]
    return {'沙高': 沙, '光三位': 弯(4250, 141, 0, 4750, 325, 0, 25)}
if __name__ == '__main__':
    n = 新(); print(json.dumps(n, ensure_ascii=False))
    if sys.argv[1:] == ['装']:
        d = json.loads(J.read_text()); d['走法']['地上'].update(n); J.write_text(json.dumps(d, ensure_ascii=False, indent=1)); p = T / '背景/天.py'; s = p.read_text(); a, b = s.split("'暗渠地上'", 1)
        for k, v in n.items(): a, c = re.subn(k + r'=\[\[.*?\]\]', lambda m: k + '=' + json.dumps(v), a, count=1); assert c == 1, k
        p.write_text(a + "'暗渠地上'" + b); print('写好了')
