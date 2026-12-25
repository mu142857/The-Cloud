"""姥姥家的竹筒、洗脚盆傍晚那张：照它们背后那块墙和地从白天到傍晚的比例乘。白天那两张改了就重跑。在 cloud_steam 下 python3 -B ../云/tools/sand_town/屋里摆设_傍晚.py，只写 云/art/sand_town/屋里摆设/傍晚/"""
import json, numpy as np; from PIL import Image; from pathlib import Path
R = Path('../云/art/sand_town/屋里摆设'); 出 = R / '傍晚'; 出.mkdir(exist_ok=True); h = next(q for q in json.loads(Path('art/areas/sand_lg_yao/walk.json').read_text())['houses'] if q['id'] == 'lao'); 读 = lambda p: np.array(Image.open(p).convert('RGBA')).astype(float)
昼, 晚, 表 = 读('art/newlook/areas/sand_lg_yao/houses/lao/室内.png'), 读('art/newlook/lianggou_dusk/屋_lao.png'), []
for q in json.loads((R / '件.json').read_text()):
    if not q['id'].startswith('姥姥'): continue
    a = 读(R / f"{q['id']}.png"); x, y = q['at'][0] - h['at'][0], q['at'][1] - h['at'][1]; s = (slice(max(y - 6, 0), y + a.shape[0] + 6), slice(max(x - 6, 0), x + a.shape[1] + 6)); m = 昼[s][..., 3] > 0; 比 = 晚[s][m][:, :3].mean(0) / 昼[s][m][:, :3].mean(0)
    a[..., :3] = np.clip(a[..., :3] * 比, 0, 255); n = f"屋_lao_{q['id']}.png"; Image.fromarray(a.round().astype(np.uint8)).save(出 / n, optimize=True); 表.append(q | {'图': n, '傍晚乘': [round(float(v), 3) for v in 比]})
(出 / '件.json').write_text(json.dumps(表, ensure_ascii=False, indent=1) + '\n')
