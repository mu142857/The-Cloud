"""主角（穿大衣的章鱼）的图：从 ../云/art/characters/hero/hero_small.png（只读）做出 art/hero/hero.png 和 ball.png。
改了原图就重跑：python3 -B tools/hero_make.py。要用 ../云/art/sand_town/主角/_design/ 里那几个 .py（样板就是它们画的）。

hero.png 一格 80×76，脚底在 (38, 70)：
  第 0 行  15 格大衣（0～5 站着，6 眨眼，7～14 走）。帽子的像素透明度是 254，着色器靠这个认帽子
  第 1 行  爬梯子的零件：没有胳膊的身子、平视的头、抬一半、抬足、压在下巴前头的衣领；5～7 站着抬头抬到一半（第 0、2、4 格的大衣），8～13 抬足（第 0～5 格）
  第 2 行  缩成一团 14 格：身子    第 3 行  同上：帽子、脸、两只手（盖在近处的触手前面）
  第 4 行  钻窄洞时摊平的大衣：0、1 正在摊开，2～9 衣摆往后飘的八格
  第 5 行  被抓：0、1 大衣正被吸起来，2～7 翻着飘的六格；8、9 被提着后领乱抓，10 手放下来，11～14 垂着晃
  第 8 行  0～3 往后仰着拽东西 4～7 攥着触手的手，画在触手前头 8、9 踮起来往高处够（tug_sim.py）
  第 9 行  0～3 往前压着推缸（push_sim.py） 4～7 甩绳套绳结 8、9 攥着触手的手，画在触手前头（toss_sim.py）
  第 10 行 端着一碗热面：0～2 端着 3～5 洒了 6～9 放到脚边 10、11 递出去；12～14 仰头挥手（carry_sim.py，碗不画，碗底在哪写在 look_hero.gd 的 BOWL）
  第 11 行 0～2 正在拉开大衣 3～6 全开、没有头，衣摆荡一圈（coat_sim.py）；9～13 团着睡，把帽子拉下来盖住眼睛（nap_sim.py，盖在第 2 行第 13 格上）
  第 12 行 0～4 拉开大衣时的头：正中、左、右、摇头两格，盖在第 11 行上头；5～6 合上了摇头，整个人
  第 13 行 拧水嘴：0 伸手 1 握住 2、3 使劲 4 打滑 5 趔趄 6 站回来 7、8 看手；9～11 把手转过去 12 松手（twist_sim.py，手在哪写在 look_hero.gd 的 TWIST）
  第 14 行 火盆边上：0 眼睛睁圆 1 低头看火 2 伸手接 3 抱紧 4 抱着看火；5～7 是 2～4 盖在东西前头的手（hug_sim.py）
  第 15 行 被飞碟的灯照着：0 睁大眼、抓住帽檐 1、2 拽下帽子往上瞄、发抖 3 灯走了，掀起帽檐斜眼看（lit_sim.py）
  第 16 行 0～6 一脸灰：闭眼、睁眼、甩头两格、摘帽子倒灰两格、戴回去 7～9 贴着罐口听 10、11 甩头，灰掉了一半（soot_sim.py）
  第 7 行  进矮门：弯腰低头、一只手扶帽子，越来越低六格，高矮写在 look_hero.gd 的 STOOP；第 6～9 格 大耳朵吸气，大衣和帽檐往前飘（tumble_sim.py 的 sucked）
  第 6 行  挤门洞（旧的，不用了）：侧着身、手压着帽子，越来越窄三格；3～7 走斜绳，胳膊弯着张开，从往后歪到往前歪；8～10 绳子在晃，蹲低
ball.png 288×72，三块：朝右缩到底的那一团，脚底在 (48, 67)；同一个位置，只有整顶帽子（透明度 254）和牌子（253）。变身从它开始（scripts/hero_morph.gd）。第三块是朝左缩到底的那一团。"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
C = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(C.parent / "云/art/sand_town/主角/_design"))
import hero_sim as S, hide_sim as D, climb_sim as M, caught_sim as K, rope_sim as R, stoop_sim as T, tumble_sim as U, tug_sim as V, push_sim as W_, toss_sim as Z_, crouch_sim as Y_, carry_sim as C_, hug_sim as B_, lit_sim as I_, soot_sim as J_, mid_sim as Q_, coat_sim as O_, nap_sim as N_, twist_sim as X_, turn_sim as TU, shy_sim as SH, busy_sim as BU, pick_sim as PK, tired_sim as TD, join_sim as JN, stuck_sim as SK_
from stage import HERO, tone, lab, rgb
W, H, UP = 80, 76, 4
def hat_mark(a, m): a = a.copy(); a[..., 3] = np.where(a[..., 3] > 127, 255, 0); a[..., 3][m & (a[..., 3] > 0)] = 254; return a
sheet = np.zeros((H * 21, W * 15, 4), np.uint8)      # 18～20 三行借来认帽子，认完挪走
def put(r, c, a): sheet[r * H + UP:r * H + UP + a.shape[0], c * W:c * W + W] = a
for i in range(15): m = np.zeros((72, 80), bool); m[:19] = S.HATS[i]; put(0, i, hat_mark(S.SHEET[:, i * 80:i * 80 + 80], m))
for i, a in enumerate([M.TORSO, *M.HEADS]): put(1, i, hat_mark(a, np.zeros((72, 80), bool)))
cm = S.SHEET[:, :80].copy(); k = (cm[..., 3] > 127) & (cm[..., 1] > cm[..., 0]); k[:26] = k[33:] = False; cm[~k] = 0; put(1, 4, cm)
def gaze(i, lv):
    """站着抬头：第 i 格的大衣，换上往上看的脑袋。lv = 1 抬一半 2 抬足"""
    a = S.SHEET[:, i * 80:i * 80 + 80].copy(); top = lambda q: np.nonzero(q[..., 3].any(1))[0][0]; d = top(a) - top(S.SHEET[:, :80])      # 喘气的时候脑袋低几格
    c = a[..., :3].astype(int); row = np.arange(72)[:, None]; skin = (c[..., 0] > c[..., 1] * 1.35) & (c[..., 0] > 90) | (row < 26 + d); body = a.copy(); body[(row < 28 + d) & skin] = 0
    for y in range(24 + d, 30 + d):                               # 脖子：脑袋往上仰，下巴底下露出来的用旁边的皮肤补
        for x in range(33, 46):
            if a[y, x, 3] and not body[y, x, 3]: body[y, x] = (128, 58, 62, 255) if x > 36 else (140, 64, 64, 255)
    h = np.roll(M.HEADS[lv], d, 0); h0 = np.zeros((72, 80), bool); h0[:19] = S.HATS[0]; hat = np.zeros((72, 80), bool)
    for x in range(80):
        e = M.rnd((37 - x) * lv / 11.); j = np.nonzero(h0[:, x])[0]
        if len(j): hat[np.clip(j + e + d, 0, 71), x] = True
    k = h[..., 3] > 127; body[k] = h[k]; col = a.copy(); q = (a[..., 3] > 127) & (c[..., 1] > c[..., 0]); q[:26 + d] = q[33 + d:] = False; body[q] = col[q]      # 衣领压在下巴前头
    return hat_mark(body, hat & k)
for n, (i, lv) in enumerate([(0, 1), (2, 1), (4, 1)] + [(i, 2) for i in range(6)]): put(1, 5 + n, gaze(i, lv))
G = [(20, 28, 42), (28, 44, 54), (36, 58, 62), (48, 80, 74), (70, 104, 86), (94, 132, 104)]
def cape(long, ph):
    """摊平的大衣：肩膀在帽子底下，衣摆往后拖 long 格，波纹从前往后走。脚底在 (38, 66)"""
    o = np.zeros((72, 80, 4), np.uint8); x0 = 38 - long; X = np.arange(80); u = np.clip((X - x0) / (44. - x0), 0, 1)       # 0 = 衣摆尖 1 = 肩膀
    wave = np.sin(X * .42 + ph) * (1 - u) ** .7 * 1.5; top = 66 - (3.6 + 11.1 * u ** 1.1 + wave); low = 66 - (1.2 + 2.2 * (1 - u) + np.sin(X * .42 + ph - .9) * (1 - u) * 1.2 + (np.sin(X * 1.1 + 1) > .55) * u)
    for x in range(x0, 58):
        if x > 44: top[x] = 66 - (14.7 - (x - 44) ** 2 * .072); low[x] = 66 - 1.6
        a, b = M.rnd(top[x]), M.rnd(low[x]); a = min(a, b - min(4, 2 + (x - x0) // 3))      # 衣摆有厚度，不拖成一根线
        for y in range(a, max(b, a + 2)):
            v = (y - a) / max(b - a, 1); s = 3.6 - 2.3 * v - np.cos(X[x] * .42 + ph) * .7 * (1 - u[x])                              # 上沿受光，底下暗；波峰背后暗一档
            f = (x + (y - 52) * 1.5 * (1 if x < 44 else -1) + 60) % 9                                                               # 褶从领口斜着往衣摆散开，一条暗、紧挨着一条亮
            s += -1.2 if f < 1.3 and v > .12 else .8 if f < 2.6 and v > .12 else 0
            if x > 50: s -= 1.
            o[y, x] = (*G[int(np.clip(M.rnd(s), 0, 5))], 255)
        if x > x0 + 1: o[max(b, a + 2) - 1, x, :3] = G[0] if x % 9 < 6 else G[1]
    return o
for n, a in enumerate([cape(16, 0.), cape(25, .8)] + [cape(34, k * np.pi / 4) for k in range(8)]): put(4, n, a)
for n, (a, hat) in enumerate(K.cells()): put(5, n, hat_mark(a, hat & (a[..., 2].astype(int) + 8 >= a[..., 0]) & (a[..., 1] < 100)))
for n in range(3): a, hat = K.squeeze(n); put(6, n, hat_mark(a, hat & (a[..., 2].astype(int) + 8 >= a[..., 0]) & (a[..., 1] < 100)))
for n, (a, hat) in enumerate(R.cells()): put(6, 3 + n, hat_mark(a, hat & (a[..., 2].astype(int) + 8 >= a[..., 0]) & (a[..., 1] < 100)))
for n, (a, hat) in enumerate(T.cells()): put(7, n, hat_mark(a, hat & (a[..., 2].astype(int) + 8 >= a[..., 0]) & (a[..., 1] < 100)))
for n in range(4): a, hat = U.sucked(n); put(7, 6 + n, hat_mark(a, hat & (a[..., 2].astype(int) + 8 >= a[..., 0]) & (a[..., 1] < 100)))
for n, (a, hat) in enumerate([V.haul(i) for i in range(4)] + [V.haul_hand(i) for i in range(4)] + [V.up_body(i) for i in range(2)]): put(8, n, hat_mark(a, hat & (a[..., 2].astype(int) + 8 >= a[..., 0]) & (a[..., 1] < 100)))
for n in range(10): a, hat = W_.push(n) if n < 4 else Z_.toss(n - 4) if n < 8 else Z_.toss_hand(n - 6); put(9, n, hat_mark(a, hat & (a[..., 2].astype(int) + 8 >= a[..., 0]) & (a[..., 1] < 100)))
for n, (a, hat) in enumerate(Y_.cells()): put(8 + n // 5, 10 + n % 5, hat_mark(a, hat & (a[..., 2].astype(int) + 8 >= a[..., 0]) & (a[..., 1] < 100)))      # 蹲着拽：第 8 行 10～14 身子，第 9 行 10～13 攥着的手
for r, L in ((10, C_.cells()), (11, O_.cells()), (12, O_.heads()), (13, X_.cells()), (14, B_.cells()), (15, I_.cells()), (16, J_.cells()), (17, Q_.cells())):
    for n, (a, hat) in enumerate(L): put(r, n, hat_mark(a, hat & (a[..., 2].astype(int) + 8 >= a[..., 0]) & (a[..., 1] < 100)))
class Flat(D.Curl):
    """站在平地上缩，触手不画"""
    def __init__(s): s.h = S.Hero(lambda x, y: y >= 1, 0, 0); s.h.x = s.h.px = 0; s.h.y = s.h.py = 0; s.h.hem_x = 0; s.hem0 = 0; s.gy = 0; s.dy = [0] * S.CW; s.frm = [list(l.nodes) for l in s.h.legs]
    def cut(s): x, y = S.CO[0] - 38, S.CO[1] - 66; q = s.im[y - UP:y + 72, x:x + 80].copy(); assert s.im[..., 3].sum() == q[..., 3].sum(), "画到格子外面了"; return q
    def two(s, k):
        out = []; body, hands, leg = D.Curl.body, D.Curl.hands, D.Curl.leg
        s.leg = lambda *a: None; s.hands = lambda *a: None; full = s.paint(k); h = s.cut()
        s.im = np.zeros((S.CH, S.CW, 4), np.uint8); e = D.sit(k); e1 = S.clamp(e, 0, 1); tot = D.HEM_ROW - D.NECK + 1; hh = int(S.clamp(S.rnd(S.lerp(tot, 8, e)), 7, tot + 2)); hem = S.CO[1] + S.rnd(S.lerp(D.HEM_ROW - S.FOOT[1], -1, e1)); body(s, hem=hem, h=hh, e=e1); a = s.cut()
        s.im = np.zeros((S.CH, S.CW, 4), np.uint8); fx = 6 * 80 if k > .8 else 0
        for y in range(D.NECK):
            for x in range(80):
                c = S.SHEET[y, fx + x]
                if c[3] > 127: s.put(x, hem - hh - (D.NECK - 1 - y), c)
        hands(s, k, hem, hh, e1); return a, s.cut()
def whole_hat(sheet):
    """帽子整顶标全：红帽带、灰绳头也算帽子（254），帽檐上的小牌子单独标 253。拿第 0 行第 0 格的帽子去别的格里找，斜着的帽子一列一列对。只改标记，不改颜色"""
    q0 = sheet[:H, :W].astype(int); ys, xs = np.nonzero(q0[..., 3] == 254); c0 = q0[ys, xs, :3]; own = np.unique(c0, axis=0); pick = np.arange(0, len(ys), 17); left = []
    tag = (q0[..., 3] > 0) & ((q0[..., :3] == (221, 211, 191)).all(-1) | (q0[..., :3] == (138, 44, 64)).all(-1)); tag[:, :50] = tag[:, 55:] = False; tag[28:] = False; ty, tx = np.nonzero(tag); tc = q0[ty, tx, :3]; joined = []; assert len(ty) == 12
    for r in range(21):
        for c in range(15):
            cell = sheet[r * H:r * H + H, c * W:c * W + W]
            if not (cell[..., 3] == 254).any(): continue
            pad = np.zeros((H + 140, W + 140, 4), int); pad[70:70 + H, 70:70 + W] = cell; out = pad[..., 3].copy()
            m, dy, dx = min((int((pad[ys[pick] + j + 70, xs[pick] + i + 70, :3] != c0[pick]).any(-1).sum()), j, i) for j in range(-6, 56) for i in range(-45, 46))
            if m > len(pick) * .5: continue                          # 压扁了、转过去的帽子认不出来，照原来标的
            for x in range(xs.min(), xs.max() + 1):
                k = xs == x; e = min(range(-5, 6), key=lambda e: (int(((pad[ys[k] + dy + e + 70, x + dx + 70, :3] != c0[k]).any(-1)).sum()), abs(e)))
                y = ys[k] + dy + e + 70; ok = (pad[y, x + dx + 70, :3] == c0[k]).all(-1) & (pad[y, x + dx + 70, 3] > 0)
                if ok.mean() > .6: out[y[ok], x + dx + 70] = 254
            hue = (pad[..., :3][:, :, None] == own).all(-1).any(-1) & (pad[..., 3] > 0)
            for x in np.nonzero((out == 254).any(0))[0]: y = np.nonzero(out[:, x] == 254)[0]; out[y[0]:y[-1] + 1, x][hue[y[0]:y[-1] + 1, x]] = 254      # 夹在当中、是帽子颜色的也算
            box = [(j, i) for j in range(dy - 6, dy + 7) for i in range(dx - 6, dx + 7)]; same = lambda j, i: (pad[ty + j + 70, tx + i + 70, :3] == tc).all(-1) & (pad[ty + j + 70, tx + i + 70, 3] > 0)
            n, _, j, i = max((int(same(j, i).sum()), -abs(j - dy) - abs(i - dx), j, i) for j, i in box)
            if n >= 7: k = same(j, i); out[ty[k] + j + 70, tx[k] + i + 70] = 253      # 有几格会被帽檐压住
            else: left.append((r, c))
            cell[..., 3] = out[70:70 + H, 70:70 + W]
            my, mx = np.nonzero(cell[..., 3] == 253); sy, sx = np.nonzero((cell[..., :3] == (149, 138, 144)).all(-1) & (cell[..., 3] == 254))
            if len(my) < 12 or not len(sy): continue               # 绳头和牌子中间空着的，顺着绳头往下接到牌子上
            k = np.lexsort((abs(sx - mx.min() - 1), -sy))[0]; y, x = sy[k], sx[k]; aim = int(np.clip(x, mx.min(), mx.max())); path = []
            while y < my.min() - 1: y += 1; path.append((y, x))
            while x != aim: x += int(np.sign(aim - x)); path.append((y, x))
            path = [q for q in path if not cell[q][3]]
            for q in path: cell[q] = (149, 138, 144, 254)
            if path: joined.append((r, c, len(path)))
    print("帽子认出来、没找着小牌子的格", left); print("绳头接上了", joined)
f = Flat()
for i in range(14):
    a, b = f.two(i / 13)
    for r, q in ((2, a), (3, b)): q[..., 3] = np.where(q[..., 3] > 127, 255, 0); sheet[r * H:r * H + H, i * W:i * W + W] = q
for n, q in enumerate(N_.make(sheet[3 * H:4 * H, 13 * W:14 * W])): q[..., 3] = np.where(q[..., 3] > 127, 255, 0); sheet[11 * H:12 * H, (9 + n) * W:(10 + n) * W] = q
for i, (a, m) in enumerate(PK.cells() + [TD.sky(0), TD.sky(1)] + TD.spots() + JN.cells()): put(18, i, hat_mark(a, m))
for i, (a, m) in enumerate(TD.cells()): put(19, i, hat_mark(a, m))
for i, (a, m) in enumerate(SK_.cells()): put(20, i, hat_mark(a, m))
whole_hat(sheet)
low, sky, tired = sheet[18 * H:19 * H, :3 * W].copy(), np.zeros((H, W * 15, 4), np.uint8), sheet[19 * H:20 * H].copy(); stuck = sheet[20 * H:].copy(); sky[:, :8 * W] = sheet[18 * H:19 * H, 3 * W:11 * W]
join = np.zeros((H, W * 15, 4), np.uint8); join[:, :4 * W] = sheet[18 * H:19 * H, 11 * W:15 * W]
get = lambda r, c: sheet[r * H:r * H + H, c * W:c * W + W].copy()      # 转身的中间格：第 4 行 10、11 站着 12、13 端碗；第 6 行 11、12 走绳子（turn_sim.py）
for (r, c), q in zip([(4, 10), (4, 11), (4, 12), (4, 13), (6, 11), (6, 12)], TU.make(get)): sheet[r * H:r * H + H, c * W:c * W + W] = q
for (r, c), q in SH.turns(get).items(): sheet[r * H:r * H + H, c * W:c * W + W] = q      # 第 7 行 10～13 弯着腰扶帽檐，第 15 行 4～6 贴地、7～9 矮门里端碗（shy_sim.py）
sheet = np.concatenate([sheet[:18 * H], np.concatenate([np.concatenate(list(r), 1) for r in list(SH.rows(get)) + list(BU.rows(get))])])      # 第 18～21 行只换头：走着被照到、回头的正脸、往后看；第 21 行是端碗的和刚被吸住的
for i in range(6): sheet[14 * H:15 * H, (8 + i) * W:(9 + i) * W] = BU.stoop_shy(get, i)      # 第 14 行 8～13 弯着腰过矮门时被照到
sheet[24 * H:25 * H, 12 * W:15 * W] = low      # 第 24 行 12～14 蹲下捡东西（pick_sim.py）
sky[:, 8 * W:14 * W] = np.concatenate(BU.fear(get, BU.SPILT), 1)
sheet = np.concatenate([sheet, np.concatenate(BU.fear(get), 1), tired, sky, join, stuck])      # 第 25 行再补十五样被照到的，第 26、27 行累和怕（tired_sim.py），第 28 行动作之间垫的（join_sim.py），第 29 行推不动（stuck_sim.py）
sheet[H:2 * H, 14 * W:15 * W] = BU.head(get)      # 第 1 行 14 爬着被照到的头，第 22～24 行手里有事时被照到、咬牙拽（busy_sim.py）
sheet[sheet[..., 3] == 0] = 0; out = C / "art/hero"; out.mkdir(exist_ok=True); Image.fromarray(sheet).save(out / "hero.png")
two = np.array(Image.open(C.parent / "云/art/sand_town/主角/_design/缩好_朝右朝左.png").convert("RGBA")); ball, back = two[:, :96], two[:, 96:]; full = np.zeros_like(ball)      # 缩到底最后一格游戏里画出来的样子，左右各一张。改了缩成一团的样子，这张要重新存
y, x = np.nonzero(np.isin(sheet[:H, :W, 3], (253, 254))); full[y + 30, x + 10] = sheet[y, x]      # 中间：站着那格的整顶帽子和牌子，挪到缩着的帽子那儿
Image.fromarray(np.concatenate([ball, full, back], 1)).save(out / "ball.png")      # 原色，不压暗：光由 hero_sun 现照
print(sheet.shape, "眼睛", [[tuple(int(v) for v in S.SHEET[r, c, :3]) for c in range(34, 47)] for r in (21, 22)])
