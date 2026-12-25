"""布庄那一屏前头的布和杆子（12-25）。主角是二楼梁上垂下来的白布，别的布合成大篷、晾布架两片。
  python3 -B 布庄.py 出              → art/sand_town/集市街上/布庄/ 的图和 位置.json（镇坐标；集市坐标减 1960、460）
  python3 -B 布庄.py 看 输出.png 时段 [灰] 脚x …   每行左改前右改后（后排用 待审/ 的）"""
import sys; C = sys.argv[1:]; sys.argv = ['x']; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); sys.path.insert(1, str(H.parent / '沙漠房子')); sys.dont_write_bytecode = True
import json, numpy as np; from PIL import Image
云 = H.parents[2]; sys.path.append(str(云.parent / 'cloud_steam/tools')); OUT = 云 / 'art/sand_town/集市街上/布庄'; 旧 = 云 / 'art/sand_town/沙漠房子/待审/集市'; 墙原 = 云 / 'art/sand_town/沙漠房子/待审/吊着的洞/补好/bu_前墙.png'
def 出():
    import 集市_一屏 as 甲; from 集市_一屏 import 幅, 图, 布卷, 街, shift, ID, new
    from 布绳 import 绳; OUT.mkdir(parents=True, exist_ok=True); 表 = dict(换={}, 新={}, 拿掉=['错棚_布庄右']); 甲.CX, 甲.CY = 8790, 558; 甲.日 = (8940, 658)
    def 存(a, x, y, n, 组='换', **k):
        a = np.asarray(a).copy(); a[..., 3] = np.where(a[..., 3] > 127, 255, 0); a[a[..., 3] == 0] = 0; ys, xs = np.nonzero(a[..., 3]); q = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        Image.fromarray(q.astype(np.uint8)).save(OUT / f'{n}.png'); 表[组][n] = dict(at=[int(x + xs.min()) - 1960, int(y + ys.min()) - 460], size=[q.shape[1], q.shape[0]], **k)
    # 白布：挂在凸窗底下那根杆上，比原来宽一截、长一截，压着铺面右半边；门口不挡
    h = new(22, .5); 幅(h, 9019, 9047, 691, 55, '布麻', .50, 2, 9, 3, 5, 0, 0, None, 3, .8); q = 幅(h, 9014, 9052, 691, 47, '布白', .60, 4, 6, 3, 2, 0, 0, None, 4, 1.5); 甲.透(h, q, .08, 60)      # 后头还搭着一幅麻的，底下露一截
    t = (h.Y - 691) / 47; h.dv(q & (t < .2 + .12 * h.lx(7)[None]), -.05); h.dv(q & (h.X < 9019 + 5 * h.ly(12)), -.06); z = q & (h.Y > 731) & (h.Y < 733.2) & (h.lx(6)[None] > -.25); h.dv(z, -.09)      # 上头兜着、背光那边、下摆缝的一道线
    杆 = h.box(9009, 688, 9056, 690); h.put(杆, '木', .40, True, True); h.dv(杆 & (h.Y == 688), .16); h.dv(杆 & (h.Y == 690), -.12)
    for i, x in enumerate((9016, 9028, 9039, 9050)): z = h.box(x, 687, x + 1, 692 + i % 2); h.put(z, '席', .50, True, True); h.dv(z & (h.Y > 690), -.12)
    布 = 图(h, .05, .3); 占 = h.M.copy(); 存(布, h.x0, h.y0, '布庄的白布', '新', fades='sand_ji_s2/bu', over=['main', 5], look='new')
    # 前墙：从 sand-houses 补好的那张起（旧布已经拆走、后头的墙画全了），只落新布的影子
    w = np.array(Image.open(墙原).convert('RGBA'))
    m = 占[605 - h.y0:605 - h.y0 + w.shape[0], 8953 - h.x0:8953 - h.x0 + w.shape[1]]; M = np.zeros_like(m)
    for i in range(1, 7): M |= shift(m, round(-3 * i / 6), round(5 * i / 6), False)
    r = np.random.RandomState(4); 毛 = np.repeat(r.randint(0, 4, 60), 4)[:len(M)]; 左 = np.where(M.any(1), M.argmax(1), 999); M &= np.arange(M.shape[1])[None] >= (左 + 毛)[:, None]      # 左边那条别太直，布荡开时看得见
    M &= w[..., 3] > 0; w[M, :3] = (w[M, :3] * np.array([.80, .77, .77])).astype(np.uint8); Image.fromarray(w).save(OUT / '前墙.png')
    # 晾布架：一整幅，宽褶，和后头的大篷一个颜色，压得安静
    def 卷(h):
        g = int(街(9210)); 布卷(h, ((9190, g - 6, 7, '粉'), (9203, g - 6, 7.4, '粉'), (9216, g - 7, 7.4, '粉'), (9228, g - 7, 6.6, '粉'), (9197, g - 17, 7, '粉'), (9210, g - 17, 7, '粉'), (9222, g - 17, 6.4, '粉'), (9205, g - 27, 6.4, '粉')), .24)
    h = new(23, .4); 卷(h); q = 幅(h, 9146, 9226, 660, 64, '布粉', .47, 5, 12, 2, 4, 0, 0, None, 6, .42); z = h.box(9143, 659, 9229, 661); h.put(z, '木', .24); h.cut(h.Y > 街(h.X) + 1); 存(图(h, .30, .15), h.x0, h.y0, '摊_卖布的', when=['morning', 'noon', 'afternoon'])
    # 收摊以后：只剩一幅搭着，短一截
    h = new(24, .4); 幅(h, 9168, 9206, 660, 40, '布粉', .30, 3, 7, 2, 2, 0, 0, None, 3, .45); z = h.box(9166, 659, 9208, 661); h.put(z, '木', .24); 存(图(h, .30, .15), h.x0, h.y0, '收摊_晾布架', when=['evening'])
    # 后头：草棚只留西边那座；横梁上那块小碎布和半截绳子去掉
    a = np.array(Image.open(旧 / '错棚_布庄.png').convert('RGBA')); a[:, 150:] = 0; 存(a, 8803, 671, '错棚_布庄')
    a = np.array(Image.open(云.parent / 'cloud_steam/art/jing/新/集/横梁.png').convert('RGBA')); [a.__setitem__((y, slice(42, 52)), a[y, 40]) for y in range(0, 7)]; 存(a, 7312 + 1960, 209 + 460, '横梁')      # 梯子是另一张，别从 待审/集市/横梁.png 起（那张带梯子）
    a = np.array(Image.open(云.parent / 'cloud_steam/art/jing/新/集/后摊_布庄.png').convert('RGBA')); z = a[53:60, 480:498]; z[z[..., 0] > 185] = a[64, 478]; 存(a, 6810 + 1960, 225 + 460, '后摊_布庄')      # 帐篷门帘卷起来那一截：前头的旗杆没了，它看着像一片飘着的碎布
    (OUT / '位置.json').write_text(json.dumps(表, ensure_ascii=False, indent=1))
def 换布(J):
    from 看后排 import 换新
    换新(J); t = json.loads((OUT / '位置.json').read_text()); 名 = lambda w: w['pic'].split('/')[-1][:-4]; 径 = f'res://../云/art/sand_town/集市街上/布庄/'
    J[:] = [w for w in J if not ('/新/集/' in w['pic'] and (名(w).removesuffix('_动') in t['拿掉'] or (名(w).endswith('_动') and 名(w)[:-2] in t['换'])))]; i0 = next(i for i, w in enumerate(J) if 名(w) == '棚架_晾布架')
    for w in J:
        n = 名(w)
        if '/新/集/' in w['pic'] and n in t['换']: w.update(t['换'][n]); w['pic'] = 径 + n + '.png'
    for n, p in t['新'].items(): J.insert(i0, dict(layer=n, pic=径 + n + '.png', **p))
空 = [1800, 1916]      # 布庄门脸前头不站路人（sand_ji.json 西半条街 的 clear，从 5240 算），跟 sand-beings 商量的
def 拍布(x, 段, 改=True):
    import crowd_spots as R; R.BOOK.clear(); 读 = R.__dict__.setdefault('_原J', R.J)
    def J(f):
        d = 读(f)
        if 改 and 'sand_ji.json' in str(f): c = next(q for q in d['flow'] if q['id'] == '西半条街')['clear']; 空 in c or c.append(空)
        return d
    R.J = J
    from 街看 import 拍街; from 看后排 import 换新
    if not 改: return 拍街(x, 段, 换新)
    o = Image.open; Image.open = lambda f, *a, **k: o(OUT / '前墙.png' if str(f).endswith('houses/bu/前墙.png') else f, *a, **k)
    try: return 拍街(x, 段, 换布)
    finally: Image.open = o
if __name__ == '__main__' and C[:1] == ['出']: 出()
if __name__ == '__main__' and C[:1] == ['看']:
    X = [int(a) for a in C[3:] if a.isdigit()]; o = Image.new('RGB', (1928, 544 * len(X)))
    for i, x in enumerate(X):
        for j in (0, 1): a = 拍布(x, C[2], j); a = a.convert('L').resize((120, 68), Image.BOX).convert('RGB') if '灰' in C else a; o.paste(a.resize((960, 540), 0), (j * 964, i * 544))
    o.save(C[1])
