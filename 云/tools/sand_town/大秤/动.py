"""大秤的动作。每一格都把零件按那一刻的角度摆好、重新打光，不是一张图转着落。
  python3 -B 动.py 平时        → art/sand_town/大秤/动图/平时.gif（8 秒一圈）、看她_抖链子.gif
  python3 -B 动.py 倒          → 倒下来.gif、倒下来_慢四倍.gif、倒下来_一格格.png
  python3 -B 动.py 帧 秒 [秒…]  → 草稿：倒下来那一刻，放大看"""
from 画 import *; from 画 import _blur; from functools import lru_cache
import json, subprocess, tempfile, os
动图 = OUT / '动图'; 试 = Path('/private/tmp/claude-501/s/328603083960/scratchpad/秤'); 镜 = (5798, 150); 地 = 249
缓 = lambda t, a, b: float(np.clip((t - a) / (b - a), 0, 1)); 滑 = lambda x: x * x * (3 - 2 * x)
def 键(t, L):                                            # [(秒, 值), …] 之间匀着走
    T = [q[0] for q in L]; V = np.array([q[1] for q in L], float); return np.interp(t, T, V) if V.ndim == 1 else np.array([np.interp(t, T, V[:, k]) for k in range(V.shape[1])])
# ---------------------------------------------------------------- 底子：没有牌坊的那一屏，和牌坊前头的人
@lru_cache(None)
def 底片(时段='afternoon', 镜=镜, 散=False):
    """→ 没有牌坊的那一屏、哪些格子是人。人照新站位：排队的到水铺梯子为止，过秤的只有一个，站在西腿外头。散：大秤一响，过秤的退开了。
    人挡在大秤前头；地上的石堆、灰桶在大秤后头。"""
    m = json.loads((STEAM / 'data/maps/sand.json').read_text()); j = json.loads((STEAM / m['scenery'][6:]).read_text()); c = json.loads((STEAM / m['crowd'][0][6:]).read_text()); t = Path(tempfile.mkdtemp()); o = []
    for f in c['flow']:
        if f['id'] == '西岸排队': f.update(b=630)
        if f['id'] == '桥头': f.update(a=975)
        if f['id'] in ('西岸排队', '桥头'): f['crowd'] = dict.fromkeys(f['crowd'], 3 if f['id'] == '西岸排队' else 1)
    if not 散: c['keepers'].append(dict(shop='过秤的', x=694, y=692, when=['morning', 'noon', 'afternoon', 'evening'], facing=1))
    Image.new('RGBA', (宽, 高)).save(t / 'a.png')
    for w in j['wide']:
        if w['layer'] == '牌坊': w.update(pic='res://' + str(t / 'a.png'), at=[X0 - 左, Y0 - 上], size=[宽, 高])
    (t / 'j.json').write_text(json.dumps(j)); m['scenery'] = 'res://' + str(t / 'j.json'); m['crowd'] = ['res://' + str(t / 'c.json')]; (t / 'm.json').write_text(json.dumps(m))
    for 有 in (1, 0):
        if not 有: c['flow'], c['keepers'] = [], []
        (t / 'c.json').write_text(json.dumps(c)); subprocess.run([sys.executable, '-B', 'tools/town_map.py', '屏', *map(str, 镜), str(t / 'o.png'), '--newlook', '--时段', 时段], cwd=STEAM, env={**os.environ, 'MAP': str(t / 'm.json')}, check=True, stdout=subprocess.DEVNULL); o.append(np.array(Image.open(t / 'o.png').convert('RGB')))
    return o[0], (o[0] != o[1]).any(-1)
def 拼(后层, 前层=(), 抖=(0, 0), 镜=镜, 时段='afternoon', 散=False):
    bg, 前 = 底片(时段, 镜, 散); a = Image.fromarray(bg).convert('RGBA'); 位 = (X0 - 左 - 镜[0], Y0 - 上 - 镜[1]); 贴 = lambda L: [放(a, q, 位) for q in L if q is not None]; 贴(后层); b = np.array(a.convert('RGB')); b[前] = bg[前]; a = Image.fromarray(b).convert('RGBA'); 贴(前层); o = a.convert('RGB')
    if 抖 != (0, 0): o = Image.fromarray(np.roll(np.pad(np.array(o), ((4, 4), (4, 4), (0, 0)), 'edge'), (抖[1], 抖[0]), (0, 1))[4:-4, 4:-4])
    return o
def 放(a, q, 位):
    q = Image.fromarray(q) if isinstance(q, np.ndarray) else q; x, y = 位
    if q.size == (W, H): x += 左; y += 上
    c = Image.new('RGBA', a.size); c.paste(q, (x, y)); a.alpha_composite(c)
移 = lambda a, dx=0, dy=0: 转图(a, 0, (0, 0), (dx, dy))
@lru_cache(None)
def 件(n, *k):                                           # 不变形的零件只算一次
    f = dict(桩=桩子, 槽绳=槽绳, 吊架=吊架, 木闸=木闸, 秤盘=秤盘, 盘上=盘上, 秤砣=秤砣, 秤绳=秤绳, 腿=腿, 爪=爪, 水槽=水槽, 闸绳=闸绳, 车轮=车轮, 钩=钩)[n]; return 照(f(*k), 边=dict(闸绳=.4, 车轮=1.1, 秤绳=.5).get(n, 1.))
@lru_cache(64)
def 身板(睁=.72, 扁=1., 箱=1.): return 身_丙(睁, .12, 扁, 箱)
@lru_cache(None)
def 坛板(坐=True, 绳_=True): return 坐坛(身板(), 坛子(绳_)) if 坐 else 坛子(绳_)
def 眼图(板_, 看, 缩=1., 灭=0.):
    """灭：1 = 灯灭了，只剩玻璃：暗的，裂了两道，还映着一点天。"""
    e = 眼(看, 缩=缩); d = np.hypot(板_.X - 眼心[0], 板_.Y - 眼心[1]); e[~((d < 16) & (板_.Z < 62))] = 0; m = e[..., 3] > 0
    if 灭:
        l = e[..., :3].astype(float).mean(-1); c = np.array([(38, 25, 26), (56, 36, 34), (78, 50, 44), (104, 68, 56)])[np.clip((l - 40) / 60, 0, 3).astype(int)]; e[m, :3] = np.round(e[..., :3] * (1 - 灭) + c * 灭)[m]
        if 灭 > .9:
            for P in (((112, 47), (117, 56), (115, 62), (121, 72)), ((117, 56), (126, 60), (133, 57))):
                for (x0, y0), (x1, y1) in zip(P, P[1:]):
                    for k in np.linspace(0, 1, 24): x, y = int(x0 + (x1 - x0) * k), int(y0 + (y1 - y0) * k); m[y, x] and e.__setitem__((y, x, slice(0, 3)), (196, 140, 104) if k < .5 else (140, 92, 72))
    return e
def 烟(t, 口=(191, 3), n=7, 周=4.):
    """烟囱一口一口地吐：出来是一小团，是重的油烟，不往上飘，贴着风往东拖着散开，散的时候从边上碎掉。"""
    o = np.zeros((高, 宽, 4), np.uint8); y, x = np.mgrid[0:高, 0:宽] + .5; x -= 左; y -= 上; N = noise(宽, 高, 4, 3, 5)
    for k in range(n * 2):
        a = (t - (k % n) * .13 - (k // n) * 周 / 1.) % (周 * 2) / 2.6
        if a >= 1: continue
        cx, cy = 口[0] + 7 + 40 * a, 口[1] + 2 + 5 * math.sin(a * 3) + 2 * math.sin(a * 6 + k) + (k * 7 % 5) - 2; r = 2.6 + 4.8 * a ** .7; d = np.hypot((x - cx), (y - cy) * 1.15) / r; m = d + (N - .5) * .9 < 1.05 - 1.25 * a ** 3; o[m] = (136, 94, 82, 255); o[m & ((x - cx) - (y - cy) > .15 * r)] = (176, 126, 102, 255); o[m & ((y - cy) > .45 * r)] = (104, 70, 64, 255)
    return o
def 章鱼(o, x, 帧, 脸=1):
    m = json.loads((STEAM / 'art/octo/octo.json').read_text()); s = Image.open(STEAM / 'art/octo/octo.png').convert('RGBA'); w, h = m['frame']; q = s.crop((帧 % m['cols'] * w, 帧 // m['cols'] * h, 帧 % m['cols'] * w + w, 帧 // m['cols'] * h + h)); ax = m['anchor'][0]
    if 脸 < 0: q = q.transpose(Image.FLIP_LEFT_RIGHT); ax = w - 1 - ax
    a = o.convert('RGBA'); c = Image.new('RGBA', a.size); c.paste(q, (round(x) - 镜[0] - ax, 400 - 镜[1] - m['anchor'][1])); a.alpha_composite(c); return a.convert('RGB')
# ================================================================ 平时
def 平时(t, 看=None, 睁=None, 抖=None, 缩=1., 拽=0):
    """8 秒一圈。4 秒喘一口气：吐气时身子往下沉 1 像素，梁跟着多弯 1 像素，挂着的全跟着；烟囱冒一口。眼睛看盘，慢慢扫过排队的人，再扫到桥那头，回来，眨一下。秤砣慢慢转。"""
    气 = .5 - .5 * math.cos(2 * math.pi * t / 4); 沉 = 1 if 气 > .5 else 0
    看 = 键(t % 8, [(0, (-.32, .95)), (1.5, (-.32, .95)), (2.1, (-.95, .42)), (3.0, (-.98, .30)), (3.3, (-.90, .46)), (3.9, (-.90, .46)), (5.2, (.92, .40)), (6.0, (.92, .40)), (6.5, (-.32, .95)), (8, (-.32, .95))]) if 看 is None else 看
    睁 = 键(t % 8, [(0, .72), (1.9, .72), (2.1, .80), (5.9, .76), (6.2, .70), (7.0, .72), (7.1, .30), (7.2, .06), (7.3, .40), (7.4, .72), (8, .72)]) if 睁 is None else 睁; 睁 = round(float(睁) * 25) / 25
    扭 = round(.16 * math.sin(2 * math.pi * t / 8), 2); 摆 = round(1.2 * math.sin(2 * math.pi * t / 4 + .8)); b = 身板(睁); a = 漫(b, 照(b)); e = 眼图(b, 看, 缩); 抖_ = 抖 or (lambda x, k: .7 * math.sin(2 * math.pi * (t / 4 + x / 90 + k * .3)))
    挂 = lambda q, dx=0: 移(q, dx, 沉); 后 = [牌坊(5 + 沉), 件('槽绳'), 挂(件('钩', (105, 114))), 件('腿', -1), 件('腿', 1), 件('桩'), 件('闸绳'), 件('水槽'), 挂(件('车轮')), 挂(照(秤砣(0, 扭))), 挂(件('秤绳', 0)), 挂(件('吊架')), 挂(件('木闸')), 挂(件('盘上', 0, 0), 摆 // 2), 挂(件('秤盘', 0), 摆 // 2), 挂(件('爪')), 烟(t), 移(a, 0, 沉), 移(e, 0, 沉), 移(照(坛板()), 0, 沉)]
    if 拽: 后[3] = 移(件('腿', -1), -拽, 0)
    return 后, [铁链(抖=抖_)]
def 看她(t):
    """她走近：眼睛先停住，再慢慢落到她身上，眼皮抬起来；西腿把链子一拽，波从左跑到右，铁皮当啷当啷；她退半步，它看够了又回去看盘。"""
    看 = 键(t, [(0, (-.32, .95)), (.7, (-.32, .95)), (.8, (-.36, .90)), (1.0, (-.90, .62)), (3.6, (-.92, .66)), (4.3, (-.32, .95)), (5, (-.32, .95))]); 睁 = 键(t, [(0, .72), (.8, .72), (1.0, .96), (1.7, .96), (2.2, .60), (3.6, .60), (4.2, .72), (5, .72)]); 缩 = float(键(t, [(0, 1), (.9, 1), (1.1, .55), (3.4, .75), (4.2, 1)])); 拽 = int(round(float(键(t, [(0, 0), (1.5, 0), (1.6, 5), (1.7, 1), (1.8, 3), (1.95, 0), (2.4, 0), (2.5, 4), (2.6, 0), (5, 0)]))))
    def 波(x, k):
        v = .7 * math.sin(2 * math.pi * (t / 4 + x / 90 + k * .3))
        for t0, h in ((1.55, 17), (2.45, 13)):
            u = t - t0 - (x - 43) / 260
            if u > 0: v -= h * math.exp(-u * 3.4) * math.sin(u * 17 - k * .8)
        端 = min(1, (x - 43) / 20, (197 - x) / 20); return v * max(端, 0)
    return 看, 睁, 波, 缩, 拽
def 看她图(t):
    后, 前 = 平时(t, *看她(t)); o = 拼(后, 前, 散=True); x = float(键(t, [(0, 5866), (1.05, 5938), (1.55, 5938), (1.9, 5926), (5, 5926)])); 走 = t < 1.05 or 1.55 < t < 1.9; m = json.loads((STEAM / 'art/octo/octo.json').read_text())['anims']; r = m['run']['frames']; return 章鱼(o, x, r[int(t * 10) % len(r)] if 走 else m['idle']['frames'][int(t * 5) % 6], 1)
# ================================================================ 倒下来，2.3 秒
土团 = []
_r = np.random.default_rng(4)
for k in range(54):
    s_ = 1 if k % 2 else -1; 低 = k < 32; 土团.append(dict(前=低, s=s_, x=55 + s_ * (_r.uniform(66, 92) if 低 else _r.uniform(0, 78)), 晚=_r.uniform(0, .05) if 低 else _r.uniform(.03, .2), 远=_r.uniform(20, 96) if 低 else _r.uniform(6, 34), 高=_r.uniform(0, 5) if 低 else _r.uniform(34, 66), r=_r.uniform(7, 13) if 低 else _r.uniform(9, 17), 命=_r.uniform(.42, .85) if 低 else _r.uniform(.7, 1.5)))
def 土(t, 前):
    """落地那一下：两股贴着地往外滚，跑得快、很快慢下来；当中的慢半拍往上翻。越老越鼓、越淡，从里头破洞，最后散没。"""
    u = t - 1.10
    if u <= 0 or u > 2.0: return None
    o = np.zeros((高, 宽, 4), np.uint8); y, x = np.mgrid[0:高, 0:宽] + .5; x -= 左; y -= 上; N = noise(宽, 高, 7, 5, 9) * .55 + noise(宽, 高, 3, 2, 10) * .45; f = np.full((高, 宽), -9.); G = np.zeros((高, 宽))
    for q in 土团:
        if q['前'] != 前: continue
        a = u - q['晚']
        if a <= 0: continue
        e = 1 - math.exp(-a * 4.2); 老 = a / q['命']; r = q['r'] * (.35 + .75 * (1 - math.exp(-a * 6))) + 3 * a; cx = q['x'] + q['s'] * q['远'] * e; cy = 地 - r * .45 - q['高'] * (1 - math.exp(-a * 3.5)); d = np.hypot((x - cx) / r, (y - cy) / (r * .78)); v = 1 - d - 1.25 * 老 ** 2.4 - (N - .5) * (.5 + 1.0 * 老); m = v > f; f = np.where(m, v, f); G = np.where(m, ((x - cx) * .45 - (y - cy)) / r * .6 + (地 - 14 - y) / 60, G)
    淡 = min(u / 1.6, 1); m = (f > 0) & (y < 地 + 1); 色 = np.array([(150, 92, 72), (180, 118, 90), (206, 146, 110), (228, 176, 134), (244, 206, 160)]) * (1 - .35 * 淡) + np.array([222, 170, 134]) * .35 * 淡; o[m, :3] = 色[np.clip((G[m] * .85 + .95 + (N[m] - .5) * 1.1) * 2.1, 0, 4).astype(int)]; o[m, 3] = 255; return o
def 碎(t, L, g=900.):
    """小东西：[(起飞时刻, x, y, vx, vy, 宽, 高, 颜色)…]，落地就停在地上。"""
    o = np.zeros((高, 宽, 4), np.uint8)
    for t0, x, y, vx, vy, w, h, c in L:
        a = t - t0
        if a < 0: continue
        T = (-vy + math.sqrt(vy * vy + 2 * g * max(地 - 1 - y, 0))) / g; b = min(a, T); X_, Y_ = x + vx * b, y + vy * b + g * b * b / 2; i, j = int(X_) + 左, int(Y_) + 上; o[max(j - h, 0):j, max(i, 0):i + w] = (*c, 255)
    return o
R_ = np.random.default_rng(12); 火星 = [(.0 + (.5 if k > 12 else 0), 142, 146, R_.uniform(-90, 120), R_.uniform(-150, 10), 1, 2 if k % 3 else 1, (255, 222, 140) if k % 2 else (240, 150, 60)) for k in range(28)]
梁屑 = [(R_.uniform(.12, .5), R_.uniform(60, 185), 104, R_.uniform(-6, 6), 0, 1 + (k % 4 == 0), 1, (214, 160, 116) if k % 3 else (120, 76, 58)) for k in range(26)]
木刺 = [(.5, 40, 216, R_.uniform(-150, 60), R_.uniform(-160, -30), int(R_.integers(2, 5)), 1 + (k % 3 == 0), (150, 94, 66) if k % 2 else (96, 58, 46)) for k in range(12)]
缸片 = [(1.08, R_.uniform(70, 96), R_.uniform(222, 240), R_.uniform(-190, 230), R_.uniform(-190, -50), int(R_.integers(3, 7)), int(R_.integers(2, 5)), ((150, 74, 50), (186, 98, 64), (98, 46, 38))[k % 3]) for k in range(13)]
水花 = [(1.02 + R_.uniform(0, .09), 82 + (v := R_.uniform(-1, 1)) * 26, 238, v * 210, R_.uniform(-300, -120) * (1.1 - abs(v) * .5), 1, 1 + (k % 3 == 0), (236, 190, 146) if k % 2 else (206, 146, 108)) for k in range(26)]
def 身位(t):
    """→ 角、移、扁、箱。先绷住，西腿一软往西歪，再整个顺梁滑出去，西头那个角先着地，拍平，压扁，弹半下，坐死。"""
    角 = float(键(t, [(0, 0), (.1, -.4), (.5, -1.2), (.6, -3.5), (.7, -8), (.8, -13.5), (.92, -16), (1.02, -14), (1.12, 0), (3, 0)])); 梁 = 弯度(t) - 5; 扁 = float(键(t, [(0, 1), (1.08, 1), (1.15, .74), (1.2, .66), (1.28, .72), (1.36, .70), (1.46, .62), (3, .62)])); 箱 = float(键(t, [(0, 1), (1.06, 1), (1.13, .0), (3, 0)]))
    a = 缓(t, .72, 1.08); x = -8 * 滑(缓(t, .5, .75)) - 57 * a ** 1.25; 心 = (176, 96); y = min(梁, 12) if t < .72 else 梁_落 + 2.2 * a * 34 + 1100 * (max(t - .72, 0)) ** 2 / 2 * 1.0
    底点 = [(34, 85), (206, 85), (60, 84 + 14 * 箱), (180, 84 + 14 * 箱)]; 低 = max(点(p, 角, 心, (x, 0))[1] for p in 底点); y = min(y, 地 - 低)
    if 1.18 < t < 1.44: y -= 5 * math.sin((t - 1.18) / .26 * math.pi)
    if t < .5 and t > .02: x += (1 if int(t * 40) % 2 else 0) * (.3 < t)
    return 角, 心, (round(x), round(y)), round(扁, 2), round(箱, 1)
梁_落 = 5
def 弯度(t): return float(键(t, [(0, 5), (.05, 7), (.1, 7), (.28, 8), (.32, 11), (.5, 12), (.56, 12), (.72, 9), (.80, 0), (.86, -3), (.94, 1.6), (1.02, -.8), (1.12, 0), (3, 0)]))
def 膝(t, 边):
    if 边 < 0: return 键(t, [(0, (27.5, 133)), (.5, (27.5, 134)), (.6, (20, 143)), (.72, (8, 160)), (.85, (-8, 186)), (1.0, (-26, 224)), (1.1, (-36, 238)), (3, (-36, 238))])
    return 键(t, [(0, (212.5, 133)), (.72, (212.5, 134)), (.8, (209, 140)), (.9, (199, 165)), (1.0, (180, 205)), (1.1, (152, 236)), (1.3, (148, 238)), (3, (148, 238))])
def 接(节, A0, B0, A, 角度):                              # 一节硬的：从 A0→B0 摆到以 A 为头、朝着 角度
    return 转(节, 角度 - math.degrees(math.atan2(B0[1] - A0[1], B0[0] - A0[0])), A0, (A[0] - A0[0], A[1] - A0[1]))
@lru_cache(None)
def 节板(边, 节): return 腿(边, 节)
def 倒腿(t, 边, 位):
    镜_ = lambda p: (240 - p[0], p[1]) if 边 < 0 else p; 胯0, 膝0, 踝0 = 镜_((186, 74)), 镜_((212.5, 133)), 镜_((200, 240)); K = 膝(t, 边); 角, 心, 移_, 扁, 箱 = 位; 胯 = 点(胯0, 角, 心, 移_); h = min((241 - K[1]) / 107.7, 1); θ = math.degrees(math.asin(max(h, .02)))
    θ = θ if 边 < 0 else 180 - θ      # 脚往里拖
    if (t < .5 and 边 < 0) or (t < .72 and 边 > 0): return [照(转(节板(边, 3)))]
    软 = 缓(t, .5, .62) if 边 < 0 else 缓(t, .72, .84); 静 = math.degrees(math.atan2(踝0[1] - 膝0[1], 踝0[0] - 膝0[0])); θ = 静 * (1 - 软) + θ * 软; 下 = 照(接(节板(边, 2), 膝0, 踝0, K, θ)); 上_ = 照(接(节板(边, 1), 膝0, 胯0, K, math.degrees(math.atan2(胯[1] - K[1], 胯[0] - K[0])))); return [上_, 下]
def 倒坛(t, 位):
    """坛子：跟着身子走；落地那下身子停了它没停，跳起来一截，落回塌肩上晃两晃，绳子一松，滚下来，磕在地上碎了。"""
    角, 心, 移_, 扁, 箱 = 位; 底0 = (70, 40)
    if t < 1.10: return [照(转(坛板(), 角, 心, 移_))], None
    肩 = (70 + 移_[0], 85 - (85 - 40) * 扁 + 移_[1]); b = t - 1.10
    if t < 1.36: y = 肩[1] - 13 * math.sin(math.pi * b / .26); return [照(转(坛板(False, True), -7 * math.sin(math.pi * b / .26), 底0, (肩[0] - 70, y - 40)))], None
    if t < 1.76: a = float(键(t, [(1.36, 0), (1.46, 7), (1.56, -4), (1.66, -13), (1.76, -30)])); return [照(转(坛板(False, t < 1.6), a, (60 if a < 0 else 80, 40), (肩[0] - 70, 肩[1] - 40)))], None
    c = 缓(t, 1.76, 2.02)
    if c < 1: x = 肩[0] - 8 - 40 * c; y = 肩[1] - 12 - 5 * math.sin(math.pi * min(c * 1.6, 1)) + (地 - 13 - 肩[1] + 12) * c ** 2; return [照(转(坛板(False, False), -30 - 112 * c, (70, 26), (x - 70, y - 26)))], None
    return [坛尸(), 碎(t, 坛片)], None
坛片 = [(2.0, -40 + R_.uniform(-8, 8), 238, R_.uniform(-80, 60), R_.uniform(-130, -20), int(R_.integers(3, 6)), int(R_.integers(2, 4)), ((150, 74, 50), (186, 98, 64), (98, 46, 38))[k % 3]) for k in range(9)] if (R_ := np.random.default_rng(8)) is not None else []
@lru_cache(None)
def 坛尸():
    """碎了的坛子：底下那半只侧躺着，口子参差，里头是黑的，淌出一摊油。"""
    s = 坛子(False); z = 21 + np.interp(s.X, [55, 60, 64, 67, 72, 75, 80, 86], [0, 5, -3, 4, 6, -2, 2, -4]); s.cut(s.Y < z); q = (s.M >= 0) & (s.Y < z + 3.4) & (np.abs(s.X - 70) < 11); s.put(q, 60, 黑洞, .1); a = 照(转(s, -112, (70, 30), (-41 - 70, 地 - 11.5 - 30))); o = np.zeros((高, 宽, 4), np.uint8); y, x = np.mgrid[0:高, 0:宽] + .5; x -= 左; y -= 上; m = (np.abs(x + 44) < 21 - 5 * np.abs(y - 地 - .5)) & (y > 地 - 1) & (y < 地 + 2); o[m] = (74, 42, 36, 255); o[m & (y < 地) & (np.abs(x + 38) < 9)] = (176, 118, 84, 255); return np.array(叠大(o, a))
def 叠大(*L):
    o = Image.new('RGBA', (宽, 高)); [o.alpha_composite(Image.fromarray(q)) for q in L]; return o
def 落(t, t0, y0, y1, g=900., 弹=4):                     # 自由落体，落地弹一下
    a = t - t0
    if a <= 0: return y0
    T = math.sqrt(max(2 * (y1 - y0) / g, 0)); return y0 + g * a * a / 2 if a < T else y1 - 弹 * abs(math.sin(min((a - T) / .16, 1) * math.pi)) * (a < T + .16)
def 闸断(t):                                             # 木闸早一步断了，掉在地上；桩上的绳子拖到地
    s = 板(33); s.poly([(92.5, 107), (96.5, 107), (96.5, 122), (94, 125), (92.5, 121)], 18, 锈铁, .04); 铆(s, 94.5, 111, t=.2); s.plank(150, 246, 178, 247, 6, 木, 6, .10, frayed=.5); s.tube([(216, 200), (215, 226), (208, 245), (190, 247.4), (176, 246)], 1.7, None, 绳, 8, .02, twist=4); return s
def 倒(t):
    位 = 身位(t); 角, 心, 移_, 扁, 箱 = 位; w = 弯度(t) - 5; dy = round(w); 印 = t > .74; 绳在 = t < .52
    睁 = round(float(键(t, [(0, .72), (.05, 1.0), (1.1, 1.0), (1.16, .3), (1.3, .62), (1.9, .55), (2.1, .34), (3, .34)])) * 25) / 25; 看 = 键(t, [(0, (-.32, .95)), (.08, (.72, .80)), (.5, (.76, .80)), (.62, (-.7, .7)), (1.1, (-.85, .55)), (1.3, (0, .5)), (3, (0, .6))]); 灭 = 0 if t < 1.3 else 1 if t >= 1.9 else (0. if (t - 1.3) % .2 >= .1 else .9)
    b = 身板(睁, 扁, 箱); g = 转(b, 角, 心, 移_); e = 转图(眼图(b, 看, .5 if t < 1.3 else .9, 灭), 角, 心, 移_); a = 照(g); 转角 = .0 if t < .5 else (1.2 * (1 - math.exp(-(t - .5) * 2.2)) * 5)
    后 = [牌坊(弯度(t), 印), 件('槽绳'), 件('桩'), 照(闸断(t)), 土(t, False)]; 后.append(移(件('车轮', round(转角 + 2.2, 2)), 0, dy)); 后.append(移(件('吊架'), 0, dy))
    if 绳在: 后 += [移(件('秤绳', 44), 0, dy)]
    else: 后.append(落绳(t))
    ys = 落(t, .52, 0, 75); 歪 = 0 if ys < 74 else 9 * 滑(缓(t, .93, 1.05)); 后.append(照(转(秤砣(44), 歪, (150, 174), (round(9 * 缓(t, .7, 1.2)), round(ys) + (dy if t < .52 else 0)))))
    if t < 1.10: py = min(4, dy if t < .52 else 4); 后 += [移(件('盘上', 44, 0), 0, py), 移(件('秤盘', 44), 0, py)]
    后 += [q for q in 倒腿(t, 1, 位)] + 倒腿(t, -1, 位)
    后.append(移(件('水槽', 1), 0, 0)); xs = t - .56; 后.append(照(转(水槽(2), 0 if xs < 0 else min(70 * xs, 34), (44, 141), (0, 0 if xs < 0 else min(450 * xs * xs, 90))))) if xs < .47 else None
    # 爪：抓着的时候手指一格一格往外滑；弹开以后整条甩出去，掉在东边
    if t < .5: 后.append(移(件('爪', round(float(键(t, [(0, 0), (.04, 2), (.28, 2), (.34, 4), (.5, 5)])))), 0, dy))
    坛, _ = 倒坛(t, 位); 后 += [a, e, *坛]
    if t >= .5: u = t - .5; T = .62; v = min(u, T); 后.append(照(转(爪(0, True), 170 * v / T * .62 + (8 if u >= T else 0), (160, 116), (round(26 * v / T), round(-150 * v + 900 * v * v / 2 + (0 if u < T else 0) - 0 if u < T else 地 - 12 - 116 + 5 * 0)))))
    后 += [碎(t, 梁屑, 420), 碎(t, 火星, 500) if t < .9 else None, 碎(t, 木刺), 碎(t, 缸片), 碎(t, 水花) if t < 1.6 else None]
    L0 = lambda x: .55 + .16 * (x / 200); 掉 = lambda x: 0 if t < L0(x) else 450 * (t - L0(x)) ** 2; 前 = [铁链(抖=lambda x, k: (1.6 * math.sin(t * 60 + x) if .02 < t < .5 else 0), 掉=掉), 土(t, True)]
    震 = (0, 0)
    for t0, h in ((0, 2), (1.10, 3)):
        if 0 <= t - t0 < .3: 震 = (0, h * (1 if int((t - t0) / .05) % 2 == 0 else -1) if t - t0 < .15 else (1 if int((t - t0) / .05) % 2 == 0 else -1))
    return 后, 前, 震
def 落绳(t):
    s = 板(36); g = lambda y, d=0: min(y + 450 * max(t - .5 - d, 0) ** 2, 247.); s.tube([(100, g(200)), (100, g(160)), *[(x, g(y, .02)) for x, y in 弧(120, 140, 20.6, 180, 360, 9)], (141, g(150))], 2.1, None, 绳, 20, .06, twist=4.2); return 照(s, 边=.5)
def 埋(L):      # 地面以下的不露出来
    for q in L:
        if q is not None: q = q if q.flags.writeable else q.copy(); q[(地 + 2 + (上 if q.shape[0] != H else 0)):] = 0
    return L
def 倒图(t): 后, 前, 震 = 倒(t); 后 = 后[:1] + 埋([None if q is None else np.array(q) for q in 后[1:]]); 前 = 埋(前); return 拼(后, 前, 震, 散=True)
# ================================================================ 出图
def 出gif(L, f, ms, k=2):
    P = [q.resize((q.width * k, q.height * k), 0) for q in L]; 板_ = Image.new('RGB', (480, 270 * 6)); [板_.paste(L[int(i * (len(L) - 1) / 5)], (0, 270 * i)) for i in range(6)]; pal = 板_.quantize(255, dither=0); P = [q.quantize(palette=pal, dither=0) for q in P]; f.parent.mkdir(parents=True, exist_ok=True); P[0].save(f, save_all=True, append_images=P[1:], duration=ms, loop=0, optimize=False, disposal=1)
if __name__ == '__main__':
    c = sys.argv[1]
    if c == '帧':
        T = [float(x) for x in sys.argv[2:]]; n = min(len(T), 3); o = Image.new('RGB', (n * 604, math.ceil(len(T) / n) * 510)); [o.paste(倒图(t).crop((60, 0, 360, 252)).resize((600, 504), 0), (i % n * 604, i // n * 510)) for i, t in enumerate(T)]; o.save(试 / '帧.png')
    if c == '平帧': o = Image.new('RGB', (2 * 484, 2 * 274)); [o.paste(q, (i % 2 * 484, i // 2 * 274)) for i, q in enumerate((拼(*平时(0.)), 拼(*平时(3.)), 看她图(1.1), 看她图(1.75)))]; 大(o, 2).save(试 / '平帧.png')
    if c == '平时': 出gif([拼(*平时(i / 10)) for i in range(80)], 动图 / '平时.gif', 100); 出gif([看她图(i / 10) for i in range(48)], 动图 / '看她_抖链子.gif', 100)
    if c == '倒':
        头 = [拼(*倒(0.)[:2], 散=True)]; T = [i / 20 for i in range(0, 58)]; L = [倒图(t) for t in T]; 出gif(L, 动图 / '倒下来.gif', [600] + [50] * (len(L) - 2) + [1600]); 出gif(L, 动图 / '倒下来_慢四倍.gif', [800] + [200] * (len(L) - 2) + [1600], 2)
        K = [0, 6, 10, 12, 14, 16, 18, 19, 20, 21, 22, 23, 24, 26, 28, 32, 35, 37, 39, 41, 46]; o = Image.new('RGB', (3 * 604, 7 * 510), (24, 18, 18)); [o.paste(L[k].crop((60, 0, 360, 252)).resize((600, 504), 0), (i % 3 * 604, i // 3 * 510)) for i, k in enumerate(K)]; o.save(动图 / '倒下来_一格格.png')
    if c == '零件':
        D = OUT / '零件'; D.mkdir(exist_ok=True); J = dict(_说明='动.py 零件 生成，别手改。at = 图的左上角在镇坐标里的位置；格 = 每格宽高，一行 列 格。一套坐标：镇坐标 = 板内 + (5930,150)', 件={})
        def 条(名, L, 列=10, **k):
            L = [np.array(q) for q in L]; L = [np.array(叠大(转图(q))) if q.shape[0] == H else q for q in L]; m = np.any([q[..., 3] > 0 for q in L], 0); ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; w, h = int(x1 - x0), int(y1 - y0); 列 = min(列, len(L)); o = Image.new('RGBA', (w * 列, h * math.ceil(len(L) / 列))); [o.paste(Image.fromarray(q[y0:y1, x0:x1]), (n % 列 * w, n // 列 * h)) for n, q in enumerate(L)]; o.save(D / f'{名}.png'); J['件'][名] = dict(图=f'{名}.png', at=[int(X0 - 左 + x0), int(Y0 - 上 + y0)], 格=[w, h], 列=列, 几格=len(L), **k)
        弯们 = list(range(-3, 13)); 条('牌坊_压弯', [牌坊(b) for b in 弯们], 8, 弯=弯们, 用='过秤、绷住时换这张；平时第 5↔6'); 条('牌坊_爪印', [牌坊(b, True) for b in range(-3, 10)], 7, 弯=list(range(-3, 10)), 用='爪子松开以后一直用；弹完停在弯 0')
        条('车轮', [件('车轮', i * 30 / 24 * 12 / 360 * 2 * math.pi) for i in range(24)], 12, 每格='15 度', 轮心=[X0 + 120, Y0 + 140]); 条('吊架', [件('吊架')]); 条('木闸', [件('木闸')]); 条('闸绳', [件('闸绳')]); 条('桩', [件('桩')]); 条('槽绳', [件('槽绳')]); 条('水槽', [件('水槽')]); 条('腿_西', [件('腿', -1)]); 条('腿_东', [件('腿', 1)]); 条('爪', [件('爪', k) for k in (0, 2, 4, 5)], 松=[0, 2, 4, 5]); 条('小钩', [件('钩', (105, 114))]); 条('坛子', [照(坛板())])
        扭 = [round(-.16 + .02 * i, 2) for i in range(17)]; 条('秤砣', [照(秤砣(0, k)) for k in 扭], 17, 扭=扭); 条('秤盘', [件('秤盘', 0)]); 条('秤绳', [件('秤绳', 0)]); 条('盘上的缸', [件('盘上', 0, 0)]); 睁们 = [.04, .32, .4, .6, .72, .8, .96]; 身们 = []
        for k in 睁们: b = 身板(k); a = np.array(漫(b, 照(b))); a[眼图(b, (0, 0))[..., 3] > 0] = 0; 身们.append(a)
        条('身_眼窝是空的', 身们, 7, 睁=睁们, 用='先画眼，再画身，眼皮自然盖住眼')
        眼们 = [(round(-1 + .25 * i, 2), y, c) for c in (1., .55) for y in (.3, .5, .7, .95) for i in range(9)]; 条('眼', [np.where((np.hypot(np.mgrid[0:H, 0:W][1] + .5 - 眼心[0], np.mgrid[0:H, 0:W][0] + .5 - 眼心[1]) < 16)[..., None], 眼((x, y), 缩=c), 0).astype(np.uint8) for x, y, c in 眼们], 9, 每行='看 x 从 -1 到 1，每格 .25', 行=[[y, c] for c in (1., .55) for y in (.3, .5, .7, .95)], 行说明='[往下看多少, 瞳孔大小：1 平时 .55 盯住]')
        条('铁链_平时', [铁链(抖=lambda x, k: .7 * math.sin(2 * math.pi * (i / 10 + x / 90 + k * .3))) for i in range(10)], 5, 毫秒=400, 层='人前面'); 条('铁链_抖', [铁链(抖=看她(1.5 + i / 10)[2]) for i in range(20)], 5, 毫秒=100, 腿往西拽=[看她(1.5 + i / 10)[4] for i in range(20)], 层='人前面'); 条('烟', [烟(i / 10) for i in range(40)], 10, 毫秒=100)
        后们, 前们, 逐格 = [], [], []
        for i in range(58):
            t = i / 20; 后, 前, 震 = 倒(t); 后 = [np.array(q) for n, q in enumerate(后) if q is not None and n not in (5, 6)]; 后 = 埋(后[1:]); 后们.append(np.array(叠大(*[转图(q) if q.shape[0] == H else q for q in 后]))); 前们.append(np.array(叠大(*[q for q in 埋(前) if q is not None]))); 逐格.append(dict(秒=t, 弯=round(弯度(t)), 爪印=t > .74, 轮和吊架往下=round(弯度(t) - 5), 震=list(map(int, 震))))
        条('倒_后', 后们, 10, 毫秒=50, 逐格=逐格, 层='牌坊、吊架、车轮之后，人之前'); 条('倒_前', 前们, 10, 毫秒=50, 层='人前面（铁链、贴地的土）'); (D / '零件.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); print(len(J['件']))
    if c == '近':      # 近 x0 y0 x1 y1 秒…（板内坐标）
        x0, y0, x1, y1 = map(int, sys.argv[2:6]); T = [float(x) for x in sys.argv[6:]]; k = 5; w, h = (x1 - x0) * k + 6, (y1 - y0) * k + 6; n = max(1, 1800 // w); o = Image.new('RGB', (n * w, math.ceil(len(T) / n) * h)); [o.paste(大(倒图(t).crop((x0 + X0 - 镜[0], y0, x1 + X0 - 镜[0], y1)), k), (i % n * w, i // n * h)) for i, t in enumerate(T)]; o.save(试 / '近.png')
