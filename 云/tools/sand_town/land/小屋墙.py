"""暗渠边那间小屋（淘渠人家）的墙。屋子是从水边的崖里掏出来的：两头还是原来的土层，带凿痕；楼上抹过一层泥，抹得厚薄不匀，掉了的地方露出土坯；
楼下被水汽泡着，底下一圈潮的、长青苔。只动墙面，门窗、衣服、罐子、轮廓一格不碰。两张都改：沙漠房子/成品/tao/前墙.png 和 门/淘渠人家/前墙.png（后一张门洞已经挖空）。"""
from 埋物 import *; import 崖石, 土层, shutil; from pathlib import Path
ART = Path(__file__).resolve().parents[3] / 'art/sand_town'; OLD = ART / '地面_新/打磨前/小屋墙'
#        左   上   右   下    这些框里是东西，不是墙
东西 = ((68, 44, 99, 82), (129, 52, 154, 80), (158, 53, 175, 73), (184, 52, 206, 84), (227, 30, 243, 90), (240, 48, 271, 78), (34, 86, 294, 93), (62, 110, 118, 158), (180, 94, 230, 140), (226, 92, 274, 158), (272, 146, 294, 158), (279, 104, 284, 150), (288, 110, 293, 150))
def 墙(f):
    o = OLD / f.parent.name / f.name
    if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
    a = np.array(Image.open(o).convert('RGBA')); h, w = a.shape[:2]; B = Board(0, 0, w, h); B.a[...] = a; X, Y = B.X, B.Y; ok = a[..., 3] > 0; lab = KG.rgb2lab(a[..., :3]); L0 = lab[..., 0].copy(); no = np.zeros(ok.shape, bool)
    同墙 = (np.abs(lab[..., 0] - .285) < .06) & (lab[..., 1] > .038) & (lab[..., 2] > .018) & (lab[..., 2] < .045)
    for x0, y0, x1, y1 in 东西: no |= (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1) & ~(同墙 if 125 < x0 < 200 and y0 < 60 else np.zeros(ok.shape, bool))
    for x in (45, 65, 83, 106, 124, 147, 182, 224, 285): no |= (np.abs(X - x) < 6) & (Y > 91) & (Y < 102)      # 露出来的椽头和它的影子
    m = ok & ~no; dL = np.zeros(ok.shape); da = np.zeros(ok.shape); db = np.zeros(ok.shape)
    # 墙面先抹平：原来那几块大平色的边太直
    # 哪里抹过泥：楼上中间那一大片，边是一块块剥下来的
    e = 7 * bn(X, Y, 31, 19, 8101) + 3.5 * bn(X, Y, 9, 8, 8102); 泥 = m & (X > 40 + e) & (X < 283 + e) & (Y > 33 + .5 * e) & (Y < 87); 剥 = np.zeros(ok.shape, bool)
    for x, y, rx, ry, sd in ((116, 86, 34, 9, 8111), (103, 79, 9, 9, 8112), (224, 36, 26, 8, 8113), (47, 88, 20, 11, 8115)): 剥 |= (np.hypot((X - x) / rx, (Y - y) / ry) + .55 * bn(X, Y, 9, 6, sd) < 1) & m & (Y < 87)
    泥 &= ~剥; 土 = m & ~泥 & ~剥
    # 原来的土：和外头的崖同一套层
    dv, dh = 土层.层(X + 1944, Y * 1.15 + 300, 8120); dL += 土 * dv * 1.15; b_ = bn(X, Y, 70, 30, 8121); dL += 土 * (.014 * (b_ > .25) - .012 * (b_ < -.3))
    # 抹的泥：一抹子一抹子，弧形，差得很少；上头接一点天光，下头沉
    u = np.floor((X + 14 * wave(Y, 40, 8131)) / 33); s = np.mod(np.hypot(X - u * 33 - 40, (Y - 100) * 1.3) + 3 * bn(X, Y, 17, 9, 8132) + 40 * cellrand(u, 1, 8133), 24); 深 = bn(X, Y, 48, 24, 8134); dL += 泥 * (.013 * (s < 9) - .010 * (s > 20) + .014 * (深 > .3) - .014 * (深 < -.35) + .012 - .020 * (Y > 74 + 2 * wave(X, 19, 8135))); db += 泥 * .004
    # 剥掉的地方：露着土坯，一块一块，比泥凹进去
    fx, fy, t, t2 = 坯(X, Y, 8141); j = (fx < 1) | (fy < 1); dL += 剥 * (-.030 + .040 * (t - .5) - .034 * j + .016 * (fy < 2.2) * ~j); up = 剥 & ~(np.roll(剥, 2, 0) & np.roll(剥, 1, 0)); dL -= .045 * up; dL -= .026 * (剥 & ~np.roll(剥, 1, 1)); ed = 泥 & np.roll(剥, 1, 0) & (bn(X, Y, 9, 9, 8142) > -.3); dL += .040 * ed
    # 楼下：潮气往上洇，一圈不齐的水印，上沿泛一道白碱；脚下青苔
    水 = 128 + 5 * wave(X, 47, 8151) + 2.5 * wave(X, 13, 8152) + 1.2 * wave(X, 5, 8153); 潮 = m & (Y > 水); dL -= .022 * 潮; da -= .008 * 潮; dL += .024 * (m & (np.abs(Y - 水 + 1) < 1) & (bn(X, 0 * Y, 19, 9, 8154) > -.1)); 苔 = m & (Y > 159 - 11 * np.clip(bn(X, 0 * Y, 15, 9, 8155) - .05, 0, 1) + 1.5 * wave(X, 4, 8156)) & (bn(X, Y, 5, 3, 8157) > -.25); dL += .018 * 苔 * (bn(X, Y, 5, 3, 8157) > .2); da -= .034 * 苔; db += .008 * 苔
    # 光：窗里的灯照着窗两边的墙；右头井口漏下来的天光擦着墙边
    r = np.hypot((X - 205) * .8, Y - 118); k = np.clip(1 - (r - 22 - 5 * bn(X, Y, 13, 9, 8161)) / np.where((X < 205) & (Y > 92), 88, 26), 0, 1); k = np.ceil(k * 5) / 5; dL += .0125 * (m & (Y > 94) & (X < 185)); dL += m * .038 * k; da += m * .010 * k; db += m * .020 * k; o_, w_, _ = 土层.错(X + 1944, Y * 1.15 + 300, 8120); q = np.clip((X - 268 + 1.2 * o_ + w_) / 30, 0, 1); dL += m * .040 * np.ceil(q * 3) / 3 * (Y > 30)
    lab[..., 0] = np.where(m, np.clip(np.round((L0 + dL) / .0125) * .0125, .16, .62), L0); lab[..., 1] += np.where(m, da, 0); lab[..., 2] += np.where(m, db, 0); B.a[m, :3] = KG.lab2rgb(lab[m])
    # 凿痕、裂缝、掉了的一块墙角
    for a_ in ((22, 60, 26, 40, 9, 8171), (300, 70, 14, 40, 7, 8173), (40, 126, 34, 30, 8, 8175), (150, 30, 60, 10, 6, 8177)): 土层.凿痕(B, 土, *a_)
    崖石.裂(B, m, ((116, 34), (121, 48), (113, 62)), 1.8, 8181, 0); 崖石.裂(B, m, ((168, 94), (160, 112), (166, 126)), 1.8, 8183, 0)
    B.a[~ok] = a[~ok]; assert (B.a[..., 3] == a[..., 3]).all() and (B.a[no] == a[no]).all(); 两头(B, ok, no); Image.fromarray(B.a).save(f); return B.a
def 崖():
    """屋后那面崖（洞顶盖在前头），搬成这张图的坐标。只读。"""
    q = Image.new('RGBA', (332, 164))
    for n in ('cliff', 'main'): q.alpha_composite(Image.open(ART / f'逆光/暗渠/sand_qu_x2/{n}.png').convert('RGBA').crop((744, 104, 1076, 268)))
    return np.array(q)
def 两头(B, ok, no):
    """屋子是掏出来的，两头不能一刀切：崖上的土层一条条盖进墙里，长短不一；洞顶的土塌下来一块压住左边屋角；右边井口的光从崖上一直扫到墙上。"""
    X, Y = B.X, B.Y; K = 崖(); lk = KG.rgb2lab(K[..., :3]); lab = KG.rgb2lab(B.a[..., :3]); 左 = np.array([np.argmax(ok[y]) if ok[y].any() else 999 for y in range(164)], float)[:, None]; 右 = np.array([331 - np.argmax(ok[y][::-1]) if ok[y].any() else -999 for y in range(164)], float)[:, None]
    # 右边的光：离井越近越亮，一档一档，档的边跟着土层走
    o, w, _ = 土层.错(X + 1944, Y * 1.15 + 300, 8120); g = np.clip(1 - (352 - X + 1.1 * o + w + .35 * np.maximum(60 - Y, 0)) / 104, 0, 1) * np.clip((Y - 34) / 26, 0, 1); g = np.floor(g * 6 + .3) / 6; q = ok & (g > 0) & (~no | (X > 270)); lab[..., 0] += q * .085 * g; lab[..., 1] += q * (.052 - lab[..., 1]) * .8 * g; lab[..., 2] += q * (.062 - lab[..., 2]) * .8 * g
    # 土层盖进来
    v = Y + .05 * X + 2.5 * wave(X, 47, 8201) + 1.2 * wave(X, 13, 8202)
    def 舌(P, x0, fl):
        z = np.zeros(ok.shape, bool)
        for y, h, n, sd in P: t = (v - y) / h; u = (X - x0) * fl; z |= (np.abs(t) < .5) & (u < n * np.sqrt(np.clip(1 - (2 * t) ** 2 * .8, 0, 1)) + 4 * bn(X, Y, 11, 4, sd) + 1.5 * wave(Y, 5, sd + 1))
        return z
    a = 舌(((44, 15, 24, 8211), (66, 9, 11, 8213), (90, 16, 40, 8215), (116, 11, 17, 8217), (139, 20, 34, 8219), (156, 9, 12, 8221)), 左, 1); b = 舌(((36, 12, 15, 8231), (62, 20, 30, 8233), (88, 11, 12, 8235), (108, 17, 26, 8237), (132, 14, 9, 8239)), 右, -1)
    z = ok & (a | b) & ~no & (K[..., 3] > 0); lab[z] = lk[z]; 下 = ok & ~z & ~no & (np.roll(z, 1, 0) | np.roll(z, 2, 0) & (bn(X, Y, 9, 9, 8241) > -.1)); lab[下, 0] -= .035; 上 = z & ~np.roll(z, 1, 0) & (bn(X, Y, 13, 9, 8243) > -.2); lab[上, 0] += .028
    # 洞顶塌下来的一块：压着左边屋角，下沿啃碎，底下几小块滚在檐上
    e = 5 * bn(X, Y, 15, 11, 8251) + 2 * wave(X, 7, 8252); 框 = np.array(Image.open(ART / '沙漠房子/成品/tao/屋身.png').convert('RGBA'))[..., 3] > 0; 框 = (框 | np.roll(框, 1, 1) | np.roll(框, -1, 1)) & ~ok & (K[..., 3] > 0) & (Y > 16); B.a[框] = K[框]; lab[框] = lk[框]      # 断面那一圈平时盖在崖底下，前墙一收才露出来
    s = (ok | 框) & (X < 78 + e) & (Y < 58 - .62 * (X - 8) + e) & (K[..., 3] > 0) & (Y >= 0) & ~no; up = np.clip((Y - 26 - .3 * X).astype(int), 0, 163); src = lk[up, X.astype(int)]; dv, _ = 土层.层(X + 1944 + .8 * Y, Y * 1.1 + 470, 8260); lab[s] = src[s]; lab[..., 0] += s * (dv * .9 + .010 * (bn(X + Y, Y, 31, 15, 8253) > .15)); B.a[..., 3] = np.where(s, 255, B.a[..., 3])
    ed = ok & ~s & ~no & (np.roll(s, 1, 0) | np.roll(s, 2, 0) | np.roll(s, 3, 0)); lab[ed, 0] -= .045; al = B.a[..., 3] > 0; lab[..., 0] = np.round(lab[..., 0] / .0125) * .0125; ch = al & (z | 下 | s | ed | q); B.a[ch, :3] = KG.lab2rgb(np.clip(lab, -.4, .95)[ch])
    for x, y, w_, h, sd, fl in ((70, 25, 13, 9, 8261, 1), (57, 32, 9, 6, 8262, -1), (84, 24, 7, 5, 8263, 1)): 崖石.块(B, ok & ~no, x, y, w_, h, sd, .285, .6, None, fl)
def 坯(X, V, sd):
    r = np.floor((V + 1.1 * wave(X, 29, sd)) / 6.2); fy = V + 1.1 * wave(X, 29, sd) - r * 6.2; x = X + 7 * np.mod(r, 2) + 3 * cellrand(r, 1, sd); k = np.floor(x / 14.); return x - k * 14., fy, cellrand(k, r, sd + 1), cellrand(k, r, sd + 2)
if __name__ == '__main__':
    for f in (ART / '沙漠房子/成品/tao/前墙.png', ART / '门/淘渠人家/前墙.png'): 墙(f); print('改了', f.relative_to(ART))
