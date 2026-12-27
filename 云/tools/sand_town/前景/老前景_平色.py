"""nice -n 15 python3 -W ignore -B 老前景_平色.py 量 → 全星球屋外的老前景按「一大片里只有两三个颜色」排队，写 前景/老前景近看/平色.json
nice -n 15 python3 -W ignore -B 老前景_平色.py 看 出.png 名 名 …   → 放大三倍，平的那片画一圈青边（右边一张）
平：17×17 的框里，占到百分之四以上的颜色不超过三个，最亮最暗差不到 26；框里有八成在图上。连成的最大一片占整件多少"""
import sys, json; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw, ImageFont; import scipy.ndimage as ND
根老 = Path(__file__).resolve().parents[4]; 游老 = 根老 / '云/planets'; 夹老 = 根老 / '云/art/sand_town/前景/老前景近看'
新近 = '风箱 线轮 泥车 碎瓜 驼鞍 大秤 织架 石碾 补船 水位桩 沙筛 灰浆桶 竹筏 管垛 菌木 蒲苇 大螺壳 陶管 风蚀石 燕子'.split()      # 第 20、21 趟新做的、刚重出的，不算
干净 = lambda n: n.replace('.png', '').replace('_动', '').replace('_翻', '').replace('前景_', '')
def 单子():
    J = json.loads((游老 / 'data/maps/sand_jing.json').read_text())['wide']; o = {}
    for z in J:
        if z.get('over', [''])[0] != '最前' or z.get('look') == 'old' or '/晚/' in z['pic'] or 'with' in z: continue
        n = Path(z['pic']).name
        if 干净(n) in 新近: continue
        o.setdefault(n, dict(名=n, 路=z['pic'].replace('res://planets/', ''), 在=f"{z.get('part', '')} {z['at'][0]},{z['at'][1]}", 会动='sheet' in z and '零件' or 'cells' in z and '几格' or ''))
    for p in sorted((游老 / 'art/newlook/lianggou').glob('*.png')):
        if '前景' in p.name or p.stem in ('半腰_10_竹槽', '半腰_12_扇架', '水道_12_捞草耙', '沟口_12_粗绳', '沟口_12_蜂巢', '沟底_10_皮囊架', '黑道_12_牵绳'): o[p.name] = dict(名=p.name, 路=f'art/newlook/lianggou/{p.name}', 在='凉沟 ' + p.name.split('_')[0], 会动='')
    return o
def 平(a, K=17):
    m = a[..., 3] > 127; A = m.sum(); c = (a[..., 0].astype(int) << 16) + (a[..., 1].astype(int) << 8) + a[..., 2]; u, idx = np.unique(c[m], return_inverse=True); I = np.full(m.shape, -1); I[m] = idx; f = lambda x: ND.uniform_filter(x.astype(np.float32), K, mode='constant'); 满 = f(m); 数 = np.zeros(m.shape, int)
    for k in range(len(u)): 数 += f(I == k) > .04 * np.maximum(满, .01)
    l = a[..., :3] @ np.array([.299, .587, .114]); hi = ND.percentile_filter(np.where(m, l, 0), 92, K); lo = ND.percentile_filter(np.where(m, l, 255), 8, K); 平_ = m & (满 > .8) & (数 <= 3) & (hi - lo < 26); 块, n = ND.label(平_)
    if not n: return 0., np.zeros_like(m), int(A), 0.
    s = ND.sum(平_, 块, range(1, n + 1)); 大 = 块 == 1 + int(np.argmax(s)); 大 = ND.binary_dilation(大, np.ones((K, K))) & m; 全 = ND.binary_dilation(平_, np.ones((9, 9))) & m
    return float(大.sum() / A), 大, int(A), float(全.sum() / A)
if __name__ == '__main__':
    if sys.argv[1] == '量':
        R = []
        for n, q in 单子().items():
            a = np.array(Image.open(游老 / q['路']).convert('RGBA'))
            if (a[..., 3] > 127).sum() < 400: continue
            r, _, A, 全 = 平(a); R.append(dict(q, 最大一片=round(r, 3), 平的合计=round(全, 3), 面积=A, 格=round(r * A), 尺寸=a.shape[1::-1], 颜色=len(np.unique(a[a[..., 3] > 127][:, :3], axis=0))))
        R.sort(key=lambda q: -q['最大一片']); (夹老 / '平色.json').write_text(json.dumps(R, ensure_ascii=False, indent=0, default=int))
        for i, q in enumerate(R): print(i + 1, q['名'], q['在'], f"最大{q['最大一片']:.0%} 合计{q['平的合计']:.0%}", '格', q['格'], '/', q['面积'], '色', q['颜色'], q['会动'])
    else:
        L = 单子(); W = Image.new('RGB', (1900, 6000), (150, 104, 84)); d = ImageDraw.Draw(W); 字 = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 16); x = y = g = 0
        for n in sys.argv[3:]:
            q = L[n]; a = np.array(Image.open(游老 / q['路']).convert('RGBA')); r, 大, *_ = 平(a); b = Image.fromarray(a).getbbox(); b = (b[0], b[1], min(b[2], b[0] + 620), min(b[3], b[1] + 330)); im = Image.fromarray(a).crop(b); k = 3; im = im.resize((im.width * k, im.height * k), 0)
            边 = 大 & ~ND.binary_erosion(大); e = np.zeros((*边.shape, 4), np.uint8); e[边] = (60, 230, 220, 255); e = Image.fromarray(e).crop(b); e = e.resize((e.width * k, e.height * k), 0)
            if x + im.width > 1900: x = 0; y += g + 24; g = 0
            W.paste(im, (x, y + 20), im); W.paste(e, (x, y + 20), e); d.text((x + 2, y + 1), f"{n} {q['在']} 最大{r:.0%}", font=字, fill='white'); x += im.width + 12; g = max(g, im.height)
        W.crop((0, 0, 1900, y + g + 24)).save(sys.argv[2])
