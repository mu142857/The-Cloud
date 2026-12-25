"""python3 -W ignore -B 屋里新_出图.py 中午|傍晚|去色|淡进|走 → art/sand_town/前景/屋里新/看/。左改前右改后；淡进 = 进门那一下的五格；走 = 从屋子左头走到右头，每件最多挡她多少"""
import sys; 令出 = sys.argv[1:]; sys.argv = ['x']; import 看屋里 as K, json; from 看屋里 import *
八 = '粮水铺 驼叔家 赶鸟人家 罐子铺 粮行 写信的 药铺 歇脚屋'.split(); 看 = 夹 / '看'; 看.mkdir(exist_ok=True); 件 = {q['屋']: q for q in json.loads((夹 / '位置.json').read_text())['件']}; c = 令出[0]
if c in ('中午', '傍晚'):
    段 = {'中午': 'noon', '傍晚': 'evening'}[c]
    for p in range(2):
        o = Image.new('RGB', (1926, 4 * 558), (24, 20, 18)); d = ImageDraw.Draw(o)
        for i, n in enumerate(八[p * 4:p * 4 + 4]):
            for j in (0, 1): r = 屏(n, 段, bool(j)); q = 量(r); o.paste(r['全'].resize((960, 540), 0), (j * 966, i * 558 + 18)); d.text((j * 966 + 3, i * 558 + 2), f"{n} {'改后' if j else '改前'}  {c}  她{q['她']:.0%} 主人{q['主人']:.0%} 门{q['门']:.0%} 梯{q['梯']:.0%}", font=字(13), fill='white')
        o.save(看 / f'八间_{c}_{p + 1}.png')
if c == '去色':
    o = Image.new('L', (4 * 246, 2 * 156), 20); d = ImageDraw.Draw(o)
    for i, n in enumerate(八): o.paste(屏(n, 'noon', True)['全'].convert('L').resize((240, 135), Image.BOX), (i % 4 * 246, i // 4 * 156 + 17)); d.text((i % 4 * 246 + 2, i // 4 * 156 + 2), n, font=字(12), fill=230)
    o.resize((o.width * 2, o.height * 2), 0).save(看 / '八间_去色缩小.png')
if c == '淡进':
    S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a)))); o = Image.new('RGB', (5 * 484, 3 * 290), (24, 20, 18)); d = ImageDraw.Draw(o)
    for i, n in enumerate(('粮水铺', '写信的', '歇脚屋')):
        h, x, y, cx, cy, 正 = 站位(n); 关 = np.array(W.拍({'镜头': (cx, cy), '脚': (x, y), '屋': '无/无'}, 人=True, 章鱼=False)[0]).astype(float); r = 屏(n); 开 = np.array(r['全']).astype(float); 关[r['她']] = 开[r['她']]; q = 件[n]; g = np.array(_读(夹 / q['图'])) if '_读' in globals() else np.array(Image.open(夹 / q['图'])); 边 = 1 if q['at'][0] - 正 > 200 else -1; 上 = q['at'][1] - cy < 0 and n != '写信的'
        for k, v in enumerate((0, .5, .65, .82, 1)):
            a = 关 + (开 - 关) * v; t = S(.5, 1, v); 滑 = round(10 * (1 - t)); X, Y = round(q['at'][0] - cx - (cx - 正) * .25) + 边 * 滑, q['at'][1] - cy; 层 = Image.new('RGBA', (480, 270)); 层.paste(Image.fromarray(g), (X, Y)); b = np.array(层); m = (b[..., 3:] > 127) * t; a = a * (1 - m) + b[..., :3] * m; o.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (k * 484, i * 290 + 18)); d.text((k * 484 + 3, i * 290 + 2), f'{n}  墙没了 {v:.0%}  前景 {t:.0%}', font=字(13), fill='white')
    o.save(看 / '进门淡进来_五格.png')
if c == '走':
    for n in 八[int(令出[1]):int(令出[2])]:
        A = [(f, 量(屏(f'{n}@{f}', 'noon', True))) for f in (0.02, .25, .75, 1)]; print(n, '挡她', [f"{q['她']:.0%}" for _, q in A], '主人', [f"{q['主人']:.0%}" for _, q in A], '门', [f"{q['门']:.0%}" for _, q in A], '梯', [f"{q['梯']:.0%}" for _, q in A])
