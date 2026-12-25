"""大线轮那根斜着上天的线，挪了位置以后正好从老窑和风筝中间划过去。换成松松的一段：从轮子边上放下来，兜个底，绕在筐里那只橘色线轴上，线头搭在筐沿外头。别的一笔不动。
  python3 -B -W ignore 线轮松绳.py     → art/sand_town/前景/挪开/线轮.png、线轮_动.png、_傍晚.png、线轮_动.json（at 已经往左挪了 120）"""
import sys, json, inspect; sys.argv = ['x']; import 镇上会晃 as 晃, 镇上新 as 新; import numpy as np; from PIL import Image; from scipy import ndimage as ND
原夹 = 新.夹; 夹 = 原夹.parent / '挪开'; 夹.mkdir(exist_ok=True); 行 = inspect.getsource(新.线轮).split('\n')
i = next(k for k, l in enumerate(行) if '上天的那根线' in l); del 行[i:i + 2]      # 去掉上天的线和它搭在轮上的那一小段
j = next(k for k, l in enumerate(行) if l.strip().startswith('return 出('))
行[j:j] = ['    s.tube([(cx + 33, cy - 33), (cx + 41, cy - 18), (cx + 47, cy + 4), (cx + 55, cy + 19), (cx + 66, cy + 23), (cx + 76, cy + 17), (cx + 82, cy + 9)], 2.2, 2.0, 布橙, 60, .20, e=.3)',      # 兜底的那段
           '    [s.tube([(171, y), (177, y + 1.6), (182, y + .4)], 2.0, None, 布橙, 62, t, e=.3) for y, t in ((233, .16), (236, .06), (239, .16), (242, .06))]',      # 绕在线轴上的几圈
           '    s.tube([(182, 243), (189, 246), (192, 254), (191, 266), (194, 277)], 1.9, 1.7, 布橙, 61, .18, e=.3)']      # 线头搭在筐沿外头
空 = dict(新.__dict__); 码 = '\n'.join(行)
def 线轮(*a, **k): d = dict(新.__dict__); exec(码, d); return d['线轮'](*a, **k)
新.表['线轮'] = 线轮
if __name__ == '__main__':
    原F = 晃.原F; 记F = 新.F; 新.F = 原F; a = 线轮(); e = 新.晚['线轮'].copy(); b, k = ND.label(a[..., 3] > 0, np.ones((3, 3))); 碎 = np.isin(b, np.flatnonzero(np.bincount(b.ravel()) < 6)); a[碎] = 0; e[碎] = 0; Image.fromarray(a).save(夹 / '线轮.png'); Image.fromarray(e).save(夹 / '线轮_傍晚.png'); 新.F = 记F
    晃.单['线轮'] = (24, [晃.单['线轮'][1][0], ('松着的线', '摆', [(118, 290, 182, 368)], [(166, 336, 188, 358)], 338, 1.0, .1, .8, 1.2), ('线头', '布', [(176, 346, 202, 396)], [(166, 336, 188, 358)], 362, 1.0, .3, .8, 1.4)], None)
    位 = json.loads((原夹 / '位置.json').read_text()); up = next(q for q in 位['件'] if q['图'] == '线轮.png')
    新.夹 = 夹; 晃.出处 = 夹; q = 晃.拆('线轮', 位); q['at'][0] += json.loads((夹.parent / '挪开_第1轮.json').read_text())['线轮_动'][0]; (夹 / '线轮_动.json').write_text(json.dumps({k: q[k] for k in ('at', 'size', 'sheet', 'hang')}, ensure_ascii=False, indent=1)); print(q['at'], q['size'], q['sheet'])
