"""python3 -W ignore -B 屋里新_出图.py 中午 页|傍晚 页|早上|去色|进出|走 起 止 → art/sand_town/前景/屋里新/看/。左改前右改后，一页四间；进出 = 进门那一下的六格（出门倒着放）；走 = 从屋子左头走到右头，每件最多挡她多少"""
import sys; 令出 = sys.argv[1:]; sys.argv = ['x']; import 看屋里 as K, json; from 看屋里 import *
八 = '歇脚屋 粮水铺 缸婆家 面铺 拉坯铺 瓦匠家 漂姐家 银行 通铺 糖铺 敲鼓的家 赶集客栈 菜铺 驼叔家 赶鸟人家 罐子铺 粮行 写信的 药铺'.split(); 看 = 夹 / '看'; 看.mkdir(exist_ok=True); 件 = {q['屋']: q for q in json.loads((夹 / '位置.json').read_text())['件']}; c = 令出[0]
if c in ('中午', '傍晚', '早上'):
    段 = {'中午': 'noon', '傍晚': 'evening', '早上': 'morning'}[c]
    if c == '早上': 八 = ['缸婆家', '菜铺', '糖铺']
    for p in [int(令出[1])] if len(令出) > 1 else [0]:
        o = Image.new('RGB', (1926, len(八[p * 4:p * 4 + 4]) * 558), (24, 20, 18)); d = ImageDraw.Draw(o)
        for i, n in enumerate(八[p * 4:p * 4 + 4]):
            for j in (0, 1): r = 屏(n, 段, bool(j)); q = 量(r); o.paste(r['全'].resize((960, 540), 0), (j * 966, i * 558 + 18)); d.text((j * 966 + 3, i * 558 + 2), f"{n} {'改后' if j else '改前'}  {c}  她{q['她']:.0%} 主人{q['主人']:.0%} 门{q['门']:.0%} 梯{q['梯']:.0%}", font=字(13), fill='white')
        o.save(看 / f'第2轮_{c}_{p + 1}.png')
if c == '去色':
    o = Image.new('L', (5 * 246, 4 * 156), 20); d = ImageDraw.Draw(o)
    for i, n in enumerate(八): o.paste(屏(n, 'noon', True)['全'].convert('L').resize((240, 135), Image.BOX), (i % 5 * 246, i // 5 * 156 + 17)); d.text((i % 5 * 246 + 2, i // 5 * 156 + 2), n, font=字(12), fill=230)
    o.resize((o.width * 2, o.height * 2), 0).save(看 / '十九间_去色缩小.png')
if c == '进出':      # 一直是实的：先是剪影从屏幕边上滑进来，停稳了再亮
    S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a)))); 格 = (.2, .45, .6, .75, .87, 1); o = Image.new('RGB', (3 * 484, 6 * 290), (24, 20, 18)); d = ImageDraw.Draw(o); DARK = np.array((.27, .2, .155))
    for i, n in enumerate(('歇脚屋', '缸婆家', '驼叔家')):
        h, x, y, cx, cy, 正 = 站位(n); 关 = np.array(W.拍({'镜头': (cx, cy), '脚': (x, y), '屋': '无/无'}, 人=True, 章鱼=False)[0]).astype(float); r = 屏(n); 开 = np.array(r['全']).astype(float); 关[r['她']] = 开[r['她']]; q = 件[n]; g = np.array(K._读(夹 / q['图'])); X0, Y0 = round(q['at'][0] - cx - (cx - 正) * .25), q['at'][1] - cy; 向 = (0, -(Y0 + g.shape[0])) if n == '驼叔家' else (480 - X0, 0) if X0 > 200 else (-(X0 + g.shape[1]), 0)
        for k, v in enumerate(格):
            滑, 亮 = 1 - S(.3, .85, v), S(.85, 1, v); X, Y = X0 + round(向[0] * 滑), Y0 + round(向[1] * 滑); a = 关 + (开 - 关) * v; 层 = Image.new('RGBA', (480, 270)); 层.paste(Image.fromarray(g), (X, Y)); b = np.array(层); m = b[..., 3] > 127; a[m] = b[m][:, :3] * (DARK + (1 - DARK) * 亮); u, w_ = k % 3 * 484, (i * 2 + k // 3) * 290; o.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (u, w_ + 18)); d.text((u + 3, w_ + 2), f'{n}  墙没了 {v:.0%}  滑进来 {1 - 滑:.0%}  亮 {亮:.0%}', font=字(13), fill='white')
    o.save(看 / '进门滑进来_六格.png')
if c == '走':
    for n in 八[int(令出[1]):int(令出[2])]:
        A = [(f, 量(屏(f'{n}@{f}', 'noon', True))) for f in (0.02, .25, .75, 1)]; print(n, '挡她', [f"{q['她']:.0%}" for _, q in A], '主人', [f"{q['主人']:.0%}" for _, q in A], '门', [f"{q['门']:.0%}" for _, q in A], '梯', [f"{q['梯']:.0%}" for _, q in A])
