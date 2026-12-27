"""撑木去掉以后，地上的长影子跟着收（sand-key，第 5 轮）。用 街影/影.py 的算法拿旧底、新底各算一遍，只把两遍不一样的格子抄进工程现在那几条影子图，别处不动。
在项目根跑：python3 -W ignore -B 云/tools/sand_town/最不像壁纸/第五轮_撑木影.py     约 6 分钟
自己先抄一份工程到临时夹再算，云/planets 一格不动；写 云/art/sand_town/最不像壁纸/第5轮/换图/影_*.png，再照 位置.json 装。底图装没装都能跑（旧底存在 换图/原来的底/）"""
import sys, json, shutil, numpy as np; from pathlib import Path; from PIL import Image; H = Path(__file__).resolve(); 副 = H.parents[4]; 
if len(sys.argv) < 2:      # 抄一份再跑
    import tempfile, subprocess
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / '云/art').mkdir(parents=True); (d / '云/tools').mkdir()
        for q in ('云/planets', '云/art/sand_town', '云/art/characters', '云/tools/sand_town'):
            if (副 / q).exists(): subprocess.run(['cp', '-cR', str(副 / q), str(d / q)], check=True)
        sys.exit(subprocess.run([sys.executable, '-W', 'ignore', '-B', str(d / H.relative_to(副)), str(副)], cwd=d / '云/planets').returncode)
sys.path.insert(0, str(H.parents[1] / '街影')); 真 = Path(sys.argv[1]) / '云/art/sand_town/最不像壁纸/第5轮/换图'; sys.argv = ['x']
import 影
A = 副 / '云/planets/art/newlook/areas'; W = json.loads((副 / '云/planets/data/maps/sand_jing.json').read_text())['wide']; 组 = (('白天', 'noon'), ('傍晚', 'evening'), ('早上', 'morning')); 果 = {}
for 名 in ('旧', '新'):
    for b, l in [(b, l) for b in ('sand_ji_x2', 'sand_ji_x3') for l in ('lower', 'main')]:
        shutil.copy(真 / ('原来的底' if 名 == '旧' else '.') / f'{b}_{l}.png', A / b / f'{l}.png')
    for t, p in 组: T, P = 影.算((7420, 130), p)[:2]; 果[名, t] = P.copy(); print(名, t, P.shape, flush=True)
for t, _ in 组:
    旧, 新 = 果['旧', t], 果['新', t]; 变 = (旧 != 新).any(-1) & ((旧[..., 3] > 0) | (新[..., 3] > 0))
    for w in W:
        if w['layer'] != '街影_' + t: continue
        x, y = w['at'][0] - T.X0, w['at'][1] - T.Y0; W_, H_ = w['size']; g = np.s_[max(y, 0):y + H_, x:x + W_]; m = 变[g]
        if m.shape != (H_, W_) or not m.any(): continue
        o = np.array(Image.open(副 / '云/planets' / w['pic'].removeprefix('res://planets/')).convert('RGBA')); s = o.copy(); q = 新[g].copy(); q[..., 3] = np.where(q[..., 3] > 0, 255, 0); q[q[..., 3] == 0] = 0; o[m] = q[m]
        if (s != o).any(): n = Path(w['pic']).name; Image.fromarray(o).save(真 / n); print(n, w['at'], '改', int((s != o).any(-1).sum()), '变透明', int(((s[..., 3] > 0) & (o[..., 3] == 0)).sum()), '多出来', int(((s[..., 3] == 0) & (o[..., 3] > 0)).sum()), 'x', np.nonzero(m)[1].min() + w['at'][0], np.nonzero(m)[1].max() + w['at'][0])
