"""大耳朵的零件和 json。  python3 -B 大耳朵_件.py 交 → art/sand_town/大耳朵/零件/   |  核 → 拿零件拼回去，和直接画的逐格比   |  晚 → 傍晚三张"""
import 大耳朵 as E_, 大耳朵_动 as 动, 大耳朵_吼 as 吼_; from 大耳朵 import *
件夹 = 存 / '零件'; 沟到镇 = (5440, -3445)
def 收(L):
    """L：[(图, 左上角沟坐标)]。裁成一样大的格子，每格记自己的左上角。"""
    盒 = []
    for a, at in L: y, x = np.nonzero(a[..., 3]); 盒.append((x.min(), y.min(), x.max() + 1, y.max() + 1) if len(x) else (0, 0, 1, 1))
    w, h = max(b[2] - b[0] for b in 盒), max(b[3] - b[1] for b in 盒); 出 = []
    for (a, at), b in zip(L, 盒): c = np.zeros((h, w, 4), np.uint8); q = a[b[1]:b[3], b[0]:b[2]]; c[:q.shape[0], :q.shape[1]] = q; 出.append((c, [int(at[0] + b[0]), int(at[1] + b[1])]))
    return 出, int(w), int(h)
听下 = lambda t: dict(k=0., 相=t * 20 / 7, 抖=.016, 偏=5 * math.sin(2 * math.pi * t / 3.5), 气=math.sin(2 * math.pi * t / 3.5), 波=t / 3.5)
听上 = lambda t: dict(k=2., 相=t / 1.8 * 5, 抖=.018, 偏=6 * math.sin(2 * math.pi * t / 1.8), 探=4, 气=math.sin(2 * math.pi * t / 1.8), 波=t / 1.8, 张=1., 直=1.)
def 收拢(u):      # 花瓣从张着的收回来，接 演(6.4)
    a, b = 听上(0.), 演(6.4); q = {**b}
    for k in ('k', '偏', '探', '气', '张', '直'): q[k] = a.get(k, 0.) + (b.get(k, 0.) - a.get(k, 0.)) * u * u * (3 - 2 * u)
    return q
def 梯板():
    f = STEAM / 'art/newlook/areas/sand_lg_yao/main.png'; a = np.array(Image.open(f).convert('RGBA')); L = []
    for i in range(13):
        x, y = int(round(1179 + 10.1 * i)), int(round(1890 - 9.2 * i)); q = a[y - 1040:y - 1040 + 6, x - 1000:x - 1000 + 20].copy(); c = np.zeros((7, 20, 4), np.uint8); c[1:7] = q; 有 = q[0, :, 3] > 0; c[0, 有] = q[2, 有]; L.append((c, (x, y)))      # 整块往下挪一格；原来那条亮边压暗，脚盖在上头
    return L
def 缸们():
    o = Image.new('RGBA', (480, 270)); 缸在(o); 空 = np.array(o); L = []; 水 = [np.array(c) for c in ((96, 140, 118), (150, 184, 140), (226, 232, 178))]; 木 = [np.array(c) for c in ((66, 46, 30), (118, 86, 50), (166, 128, 76))]
    for i in range(3):
        a = 空.copy(); x0, y0 = 166, 160
        if i < 2:
            for x in range(x0 - 10, x0 + 11): a[y0, x, :3] = 水[2 if (x + i * 3) % 7 < 2 else 1]; a[y0 + 1, x, :3] = 水[1 if (x + i * 5) % 9 < 3 else 0]; a[y0, x, 3] = a[y0 + 1, x, 3] = 255      # 满到沿，亮的一条
            for x, n in ((x0 - 8, 9 + 2 * i), (x0 + 5, 14 - 2 * i)): a[y0 + 2:y0 + 2 + n, x, :3] = np.round(a[y0 + 2:y0 + 2 + n, x, :3] * .55 + 水[1] * .45)      # 漫出来的两道
            a[y0 + 31:y0 + 36, x0 + 8:x0 + 13] = (*木[1], 255); a[y0 + 31, x0 + 8:x0 + 13, :3] = 木[2]; a[y0 + 35, x0 + 8:x0 + 13, :3] = 木[0]; a[y0 + 32:y0 + 34, x0 + 13] = (*木[2], 255)
        else: a[y0 + 31:y0 + 35, x0 + 8:x0 + 12, :3] = (38, 24, 20); a[y0 + 35, x0 + 8:x0 + 12, :3] = 水[0]
        L.append((a, (1000, 1830)))
    return L
@functools.lru_cache(None)
def 组们():
    板 = lambda d: (只(**d), (1080, 1660)); G = {}
    G['听_朝下'] = ([板(听下(i / 10)) for i in range(35)], dict(循环=True, 用='朝下听，没听见。花瓣半收，慢慢左右找'))
    G['听见_朝下'] = ([板(演(1.7 + i / 10)) for i in range(14)], dict(循环=False, 用='响了一声：猛地探过去，等第二声，没有，缩回来。完了接 听_朝下'))
    G['转上去'] = ([板(演(3.5 + i / 10)) for i in range(11)], dict(循环=False, 用='接 听_朝下，完了接 听_朝上'))
    G['听_朝上'] = ([板(听上(i / 10)) for i in range(18)], dict(循环=True, 用='朝上听姥姥家，花瓣张着。这时候她在下头走，它听不见'))
    G['转下来'] = ([板(收拢(i / 4)) for i in (1, 2, 3)] + [板(演(6.4 + i / 10)) for i in range(7)], dict(循环=False, 用='接 听_朝上，前 3 格收花瓣；完了接 听_朝下。吼_朝上 完了从第 3 格接'))
    for n, 上 in (('朝下', False), ('朝上', True)):
        G['吼_' + n] = ([板(吼_.吼(i / 10, 上)) for i in range(32)], dict(循环=False, 几件事={'探过去': 0, '开始吸': 6, '张开、她被吹起来': 11, '风停、花瓣收': 22}, 用='第二声响了才吼。完了接 听_' + n))
        吼_.镜x = 1180 if 上 else 925; a = dict(k=2., 偏=60.) if 上 else {}
        for 层, 前 in (('人后头', False), ('人前头', True)): G[f'风_{n}_{层}'] = ([(吼_.风(i / 10 - 1.1, 前=前, **a), (吼_.镜x, 1660)) for i in range(6, 40)], dict(循环=False, 从=6, 用=f'从 吼_{n} 第 6 格起一起放，吼完了还有几格叶子落地'))
    吼_.镜x = 1040; 吼_.画高 = 380; G['吼_水帘台'] = ([板(吼_.吼(i / 10, 台=True)) for i in range(32)], dict(循环=False, 用='她在水帘台上。花口冲着崖面，风跑到崖沿翻下去'))
    for 层, 前 in (('人后头', False), ('人前头', True)): G[f'风_水帘台_{层}'] = ([(吼_.风(i / 10 - 1.1, k=0., 偏=-24., 前=前, 台=True), (1040, 1660)) for i in range(6, 40)], dict(循环=False, 从=6, 用='从 吼_水帘台 第 6 格起一起放'))
    吼_.画高 = 270; 吼_.镜x = 925; A, B = 动.爬们(), 动.拔们()
    G['爬下来'] = ([动.体(**{k: v for k, v in q.items() if k not in ('藤', '松', '踩')}) for q in A], dict(循环=False, 几件事={'缸开始一直响，扭头看': 0, '前半截甩到藤上': 10, '尾巴掉下来拍在台上': 68}, 压着的踏板=[[i for i in range(13) if q['踩'] and q['踩'][0] - 14 < 1179 + 10.1 * i < q['踩'][1] - 4] for q in A], 用='完了接 扣缸'))
    G['藤_爬的时候'] = ([动.藤图(q['藤'], q['松']) for q in A], dict(循环=False, 用='和 爬下来 一格对一格，画在它后头'))
    G['扣缸'] = ([动.体(**{k: v for k, v in q.items() if k != '尘'}) for q in B], dict(循环=False, 几件事={'扣上去': 8, '拔第一下': 15, '拔第二下': 25, '拔第三下': 39, '坐倒，起土': 42, '噗一声': 63, '最后一片花瓣垂下来': 69}, 用='第 8 格起缸画在它自己图里，把响着的缸藏掉。最后一格一直留着，画在她后头'))
    import 大耳朵_铃 as 铃_; G['含住铃'] = ([动.体(**q) for q in 铃_.含们()], dict(循环=False, 圈起=铃_.圈起, 几件事={'缩一下': 2, '歪着听': 8, '一口含上去': 14}, 用='另一种收场，接 爬下来。圈起 那格往后是一圈 1.2 秒，头一格是水滴打在铃上的那一下，一直放着。绳子和铃不在图里：第 14 格以前铃挂在 (1161,1962)，以后只画绳子到 y 1950，画在它前头'))
    G['藤_荡回去'] = ([动.藤图(动.藤线(v, 0, 1950, v), 3) for v in [3 * math.exp(-i * .09) * math.sin(i * .65) for i in range(48)] + [0.]], dict(循环=False, 用='和 扣缸 同时开始。最后一格就是清掉以后一直留着的样子，能爬'))
    G['藤_没压着'] = ([动.藤图(动.藤线(1.2 * math.sin(i / 32 * 2 * math.pi), 0, 1950, 1.2 * math.sin(i / 32 * 2 * math.pi)), 3) for i in range(32)], dict(循环=True, 用='平时有一点风。它还在楼梯上的时候就挂在那儿'))
    G['踏板_压弯'] = (梯板(), dict(循环=False, 每格='一块踏板，第 0 格是最底下那块', 用='盖在原来的踏板上、它的脚后头。它趴在楼梯上时盖第 2～11 格；爬下来的时候看 压着的踏板'))
    G['缸'] = (缸们(), dict(循环=False, 每格='0、1 满的，塞着，两格来回是水面在晃；2 空的，塞子拔了', 底=[1166, 2030], 洞=[1176, 2023], 用='at 是缸底正中在 1166 的时候。扣缸 第 8 格起藏掉')); return G
def 出():
    件夹.mkdir(exist_ok=True); [f.unlink() for f in 件夹.glob('*')]; J = {}
    for n, (L, 说) in 组们().items():
        出_, w, h = 收(L); 列 = max(1, min(len(出_), 2048 // w)); 行 = math.ceil(len(出_) / 列); o = np.zeros((行 * h, 列 * w, 4), np.uint8)
        for i, (c, _) in enumerate(出_): o[i // 列 * h:i // 列 * h + h, i % 列 * w:i % 列 * w + w] = c
        Image.fromarray(o).save(件夹 / f'{n}.png', optimize=True); at = [q[1] for q in 出_]; 同 = all(p == at[0] for p in at); J[n] = {'图': f'{n}.png', 'at': at[0], '格': [w, h], '列': 列, '几格': len(出_), **({} if 同 else {'每格at': at}), **说}; print(n, len(出_), (w, h), o.shape[1::-1], round((件夹 / f'{n}.png').stat().st_size / 1024), 'KB')
    头 = {'_说明': '大耳朵_件.py 交 生成，别手改。一格 100 毫秒，一行 列 格。at = 格子左上角的沟坐标（镇坐标 = 加 5440、减 3445）；有 每格at 的，每一格各有各的位置。傍晚不用另外的图，和人一样乘「近」那个颜色', '从后到前': ['缸', '藤', '踏板_压弯', '风_人后头', '它自己', '她', '风_人前头'], '顺序': ['听_朝下', '转上去', '听_朝上', '转下来'], '清掉': ['爬下来', '扣缸'], '她站哪儿挨吹': {'朝下': [1118, 1899], '朝下_吹到': [1030, 1899], '水帘台_往东推': 60, '朝上': [1336, 1760], '朝上_吹到': [1424, 1760], '飞': 0.8, '抬高': 21}, '镜头': '爬下来：第 17 格起从沟 y 1712 摇到 1827，用 2.5 秒，她一按键就还给她', '能爬的藤': {'x': 1246, '上': 1848, '下': 2010}, '件': J}
    (件夹 / '零件.json').write_text(json.dumps(头, ensure_ascii=False, indent=1))
def 取(J, n, i): q = J['件'][n]; w, h = q['格']; a = np.array(Image.open(件夹 / q['图']).convert('RGBA')); x, y = i % q['列'] * w, i // q['列'] * h; return a[y:y + h, x:x + w], (q['每格at'][i] if '每格at' in q else q['at'])
D = json.loads((STEAM / 'data/maps/sand_lg_dusk.json').read_text())
def 染(a, y): c = np.array([np.interp(y, [q[0] for q in D['table']], [q[1 + D['names'].index('近')][j] for q in D['table']]) for j in range(3)]); a = a.copy(); a[..., :3] = np.round(a[..., :3] * c); return a
def 拼(J, 层, x, y, 晚=0, 她_=None):
    f = 试 / '件底.png'; subprocess.run([sys.executable, '-B', 'tools/lianggou_look.py', str(f), str(x), str(y), *(['--晚', '1'] if 晚 else [])], cwd=STEAM, check=True, stdout=subprocess.DEVNULL); o = Image.open(f).convert('RGBA'); o.load(); 色 = (lambda a: 染(a, y)) if 晚 else (lambda a: a)
    for n, i in 层:
        if n == '她': a, 位 = 她_[i][0], (她_[i][1] - 92, 她_[i][2] - 100)
        else: a, 位 = 取(J, n, i)
        吼_.贴(o, 色(a), 位[0] - x, 位[1] - y)
    return o.convert('RGB')
if __name__ == '__main__':
    if sys.argv[1] == '交': 出()
    J = json.loads((件夹 / '零件.json').read_text()); 板 = [('踏板_压弯', i) for i in range(2, 12)]
    if sys.argv[1] == '核':
        坏 = 0
        for n, (L, _) in 组们().items():
            for i, (a, at) in enumerate(L):
                b, 位 = 取(J, n, i); X, Y = min(at[0], 位[0]), min(at[1], 位[1]); W, H = max(at[0] + a.shape[1], 位[0] + b.shape[1]) - X, max(at[1] + a.shape[0], 位[1] + b.shape[0]) - Y; p, q = np.zeros((2, int(H), int(W), 4), np.uint8); p[at[1] - Y:at[1] - Y + a.shape[0], at[0] - X:at[0] - X + a.shape[1]] = a; q[位[1] - Y:位[1] - Y + b.shape[0], 位[0] - X:位[0] - X + b.shape[1]] = b; 坏 += int(((p != q).any(-1) & ((p[..., 3] > 0) | (q[..., 3] > 0))).sum())
        print('拼回去差几个像素：', 坏); H_ = 吼_.戏(); 梯 = lambda i: [('踏板_压弯', j) for j in J['件']['爬下来']['压着的踏板'][i]]
        图 = [拼(J, [('藤_没压着', 5), *板, ('风_朝下_人后头', 8), ('吼_朝下', 14), ('她', 27), ('风_朝下_人前头', 8)], 925, 1660, 0, H_), 拼(J, [('藤_没压着', 9), *板, ('风_朝上_人后头', 9), ('吼_朝上', 15), ('风_朝上_人前头', 9)], 1040, 1660), 拼(J, [('缸', 2), ('藤_爬的时候', 24), *梯(24), ('爬下来', 24)], 1000, 1712), 拼(J, [('藤_荡回去', 30), ('扣缸', 30)], 1000, 1827)]
        o = Image.new('RGB', (1448, 820)); [o.paste(q.resize((720, 405), 0), (i % 2 * 724, i // 2 * 409)) for i, q in enumerate(图)]; o.save(试 / '件核.png')
    if sys.argv[1] == '晚':
        H_ = 吼_.戏(); 拼(J, [('藤_没压着', 5), *板, ('听_朝下', 4), ('她', 6)], 925, 1660, 1, H_).save(存 / '7_傍晚_朝下听.png'); 拼(J, [('藤_没压着', 5), *板, ('风_朝下_人后头', 8), ('吼_朝下', 14), ('她', 27), ('风_朝下_人前头', 8)], 925, 1660, 1, H_).save(存 / '8_傍晚_吹回去.png'); 拼(J, [('藤_荡回去', 48), ('扣缸', len(动.拔们()) - 1)], 1000, 1827, 1).save(存 / '9_傍晚_扣在缸上.png')
