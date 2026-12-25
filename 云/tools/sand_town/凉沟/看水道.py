"""把水道和泉眼（沟底那块）拼成一屏来看。取() 读中间文件，画(...) 拼一帧。水道那段镜头 x 是 -240～1000，沟底的层照旧，只把几层水往左多放一段。"""
from 水道 import *; import 水 as W_, 前景 as Q, 远沟口
from 水 import 帧 as _帧, 排好, 全, 圈图
闸 = json.loads((渠 / '水闸/位置.json').read_text()); 提 = 闸['开闸']['闸板往上提']; 闸板 = np.array(Image.open(渠 / '水闸/闸板.png').convert('RGBA')); 沟落 = [np.array(Image.open(渠 / f'水闸/沟落_{i:02d}.png').convert('RGBA')) for i in range(9)]      # sand-land 的，只读
def 取():
    F, L, G = 远沟口.取2(), B.读('pu.npz') + [l for l in B.读('di.npz') if l.n == '4b_湿沿'], [l for l in B.读('fg2.npz') if l.a[..., 3].any()]
    组, 光 = 全(L, F)
    for l in [x for g in 组.values() for x in g] + [光]: l.只 = (520, 1480)
    for l in L: l.a[:, :1000 - l.x0] = 0                                                  # 沟底那块从 x 1000 起
    return dict(F=F, L=L, G=G, 组=组, 光=光, R={l.n: l for l in B.读('shui.npz')}, 前=B.读('shui_fg.npz'), D=dict(np.load(S_ / 'shui_dong.npz')), 圈=圈图())
def 画(T, cx, cy, s=0., at=None, 高=0, 降=0, 轮_=0, 前=True, 提起=None, 落图=None, 盆=None, 灯=None):
    """s 秒；高=7 是关着；降：开闸时整张往下滑几格。"""
    f = int(s * 10) % NF; R, D = T['R'], T['D']; p7 = 7 if 高 else 0; Z = 排好(T['F'], T['L'], T['组'], T['光'], T['G'], p7); 名 = [z if isinstance(z, str) else z.n for z in Z]; i人 = 名.index('人')
    im = _帧(Z[:i人], cx, cy, f, None, s, T['圈'])
    def 贴(a, x, y):
        nonlocal im
        t = 层('t', 1, 1, x, y, a.shape[1], a.shape[0]); t.a = a; c = t.屏(cx, cy); k = c[..., 3] > 0; im[k] = c[k][:, :3]
    贴(R['5_崖身'].a, AX, AY); 贴(闸板, 闸['闸板']['x'] - 4800, 闸['闸板']['y'] + 1485 - ((0 if 高 else 92) if 提起 is None else 提起)); 贴(D['波'][f], *D['波位']); [贴(a, x, y) for a, x, y in (灯 or {}).get('墙', ())]; 贴(R['7b_叶'].a, AX, AY); 贴(R['8_脚下'].a, AX, AY); 贴(R['8b_小东西'].a, AX, AY); 贴(R['9_绞盘架'].a, AX, AY); [贴(a, x, y) for a, x, y in (灯 or {}).get('火', ())]; 贴(D['轮'][轮_ % NF], 盘[0] - 32, 盘[1] - 32)
    贴(D['关' if 高 else '开'][f], 0, W0 - p7 + 降)
    if 落图 is not None: 贴(沟落[落图], 闸['沟落']['x'] - 4800, 闸['沟落']['y'] + 1485)
    if at and at[0] < 1000:                                                               # 人的倒影
        import 定稿 as DG
        a = DG.octo_lit(朝(at[0])); d = 错位(f); wl = int(水二(at[0])) - p7 + 降
        for k in range(44):
            r = 60 - int(round(k * 1.25)) - (1 if 高 else 6)
            if 0 <= r < 61: q = np.zeros((1, 96, 4), np.uint8); q[0] = a[r, :96]; m = q[0, :, 3] > 127; u = rgb2lab(q[0][m][:, :3]) if m.any() else None; q[0, ~m] = 0; m.any() and (u.__setitem__((slice(None), 0), u[:, 0] * (.62 - .2 * k / 44)), u.__setitem__((slice(None), slice(1, 3)), u[:, 1:] * .5 + np.array([-.012, .008])), q.__setitem__((0, m, slice(0, 3)), lab2rgb(u))); 贴(q, at[0] - 48 + int(d[k + 6]), wl + k)
    for k, x, y in 叶位(s, p7 - 降): a = D['叶' if x > 340 else '叶暗'][k][int(s * 2.5 + k) % 4]; 贴(a, x - 14, y - 8)
    if at: im = 章鱼(im, cx, cy, at)
    for a, x, y in 盆 or (): 贴(a, x, y)                                                       # 木盆：后沿和水里那半、人、前沿
    贴(R['8c_近岸'].a, AX, AY)
    for l in Z[i人 + 1:] + (T['前'] if 前 else []):
        c = l.屏(cx, cy); k = c[..., 3] > 0
        if not (hasattr(l, 'n') and 不放(l, cy, cx)): im[k] = c[k][:, :3]
    return im
