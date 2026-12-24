"""一次性：把《圣诞伪人》的 街库.py（只读）改成白天版 渲染器.py。以后直接改 渲染器.py，不用再跑这个。"""
from pathlib import Path
src = Path("/Users/jiamulin/Desktop/程序programs/小游戏/圣诞伪人/美术/街/街库.py").read_text()
def sub(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a[:80]); src = src.replace(a, b)
sub('"""街的公用库：', '"""《云》陶瓦镇的渲染器。从《圣诞伪人》美术/街/街库.py 拷来改成白天（改了哪几处见 说明.md），雪和灯的零件留着没用。\n原说明：街的公用库：')
sub('KX, KZ, STEP = .40, .36, .04', 'KX, KZ, STEP = .30, .22, .042      # 侧面、顶面的斜度比原来收小：横版走路，脚要踩得住')
sub('L = np.array([-.5, .75, -.55])', 'L = np.array([-.58, .56, -.59])      # 低角度斜阳，左上前方')
# 颜色：白天。亮处往暖黄走，暗处往紫褐走
a = src.index("def color(m, k, w):"); b = src.index("# ----------------------------------------------------------------", a)
src = src[:a] + '''def color(m, k, w):                                    # 档 -> rgb。亮处偏暖黄，暗处偏紫褐；w 是反光（红土地映上来的）
    q = (m.L, m.C, m.h, m.emis, int(k), int(w))
    if q not in _lut:
        pol = lambda C, h: (C * math.cos(math.radians(h)), C * math.sin(math.radians(h))); mix = lambda p, r, t: (p[0] * (1 - t) + r[0] * t, p[1] * (1 - t) + r[1] * t)
        Lz = m.L + k * STEP * (1. if k < 0 else .82); p = pol(m.C, m.h)
        p = mix(p, pol(.052, 342), min(.50, -k * .105)) if k < 0 else mix(p, pol(.075, 78), min(.34, k * .10))
        if w: p = mix(p, pol(.085, 40), .11 * w); Lz += .008 * w
        _lut[q] = from_lch(min(.955, max(.235, Lz)), math.hypot(*p), math.degrees(math.atan2(p[1], p[0])) % 360)[:3]
    return _lut[q]

''' + src[b:]
# 整栋一起轻微歪扭：手工土房子没有笔直的线
sub("s.g = s.add(Face(", "s.lay = 'shell'; s.warp = lambda x, y: (x, y); s.hide = set(); s.open = []; s.g = s.add(Face(")
sub("f.id = len(s.F); s.F.append(f); return f", "f.id = len(s.F); f.lay = getattr(f, 'lay', s.lay); s.F.append(f); return f")
sub("            if not f.vis: continue\n", "            if not f.vis or f.lay in s.hide: continue\n")
sub("sx, sy = X + .5 - s.ox, H - s.D - Y - .5; n = f.N;", "sx, sy = s.warp(X + .5 - s.ox, H - s.D - Y - .5); n = f.N;")
sub("x0, x1 = max(0, int(min(a for a, _ in q)) - 1), min(W, int(max(a for a, _ in q)) + 2); y0, y1 = max(0, int(min(b for _, b in q)) - 1), min(H, int(max(b for _, b in q)) + 2)",
    "x0, x1 = max(0, int(min(a for a, _ in q)) - 5), min(W, int(max(a for a, _ in q)) + 6); y0, y1 = max(0, int(min(b for _, b in q)) - 5), min(H, int(max(b for _, b in q)) + 6)")
sub("s.P = np.stack([xs + .5 - s.ox - KX * Z, H - s.D - ys - .5 - KZ * Z, Z], -1)", "wx, wy = s.warp(xs + .5 - s.ox, H - s.D - ys - .5); s.P = np.stack([wx - KX * Z, wy - KZ * Z, Z], -1)")
Path(__file__).with_name('渲染器.py').write_text(src); print('ok', len(src))
