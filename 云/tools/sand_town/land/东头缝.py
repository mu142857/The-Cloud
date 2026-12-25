"""集市最东头两条竖缝（世界坐标 x=10840：sand_ji_x5 和 sand_lan_dong 相接；x=10764：小屋右上角沙底那一截）。
右边那 100 格原来是另一套老土：从 x5 的边上把每一层接着往东画，越往外越错开、拉宽。沙面以上不动，轮廓不动。从 地面_新/打磨前/东头缝/ 的原样重画。"""
from 埋物 import *; import shutil, 埋石, 崖石; from 地底 import 涂色, lab_; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/逆光'; O = CL / '云/art/sand_town/地面_新/打磨前/东头缝'; 块_ = {'集市/sand_ji_x5': (9940, 420), '陶瓦镇/sand_lan_dong': (10840, 218)}
x0, y0, x1, y1 = 10340, 440, 10940, 778; 缝 = 10840
def main():
    B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = 0; 存 = []
    for k, (px, py) in 块_.items():
        f, o = F / k / 'main.png', O / k.split('/')[-1] / 'main.png'
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
        a = np.array(Image.open(o).convert('RGBA')); X0, X1, Y0, Y1 = max(px, x0), min(px + a.shape[1], x1), max(py, y0), min(py + a.shape[0], y1); g = (np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0], np.s_[Y0 - py:Y1 - py, X0 - px:X1 - px]); v = a[g[1]]; z = v[..., 3] > 0; B.a[g[0]][z] = v[z]; 存.append((f, a, g, z))
    X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; al = B.a[..., 3].copy(); lab = lab_(B)
    # 沙底那条线：每列从上往下，最后一格还亮着、还发粉的
    沙 = ok & (lab[..., 0] > .40) & (Y < 486); 末 = np.where(沙.any(0), y0 + B.h - 1 - np.argmax(沙[::-1], 0), 472).astype(float); 末 = np.array([np.median(末[max(0, i - 6):i + 7]) for i in range(B.w)])
    末 = np.minimum(末, 473)
    # 小屋右上角：紫褐那一截换成右边的土，边上咬进去
    s = np.roll(lab, -24, 1); z = ok & (Y > 471 + 1.6 * wave(X, 15, 8601) + 1.0 * wave(X, 6, 8602)) & (Y < 481) & (X > 10735 + 6 * bn(X, Y, 7, 5, 8603)) & (X < 10767) & (lab[..., 2] < .030); 涂色(B, z, s[..., 0], s[..., 1], s[..., 2]); lab = lab_(B)
    # 小屋左上角：左边的层伸进屋顶上头那块旧土里，一层伸得长一层伸得短
    左 = 10423; 层 = np.floor((Y + .08 * X + 1.5 * wave(X, 23, 8609)) / 4.5); 长 = 7 + 26 * cellrand(层, 0 * 层, 8610) + 3 * bn(X, Y, 7, 4, 8611); u = X - 左; z = ok & (u >= -1) & (u < 长) & (Y > 472) & (Y < 489) & (lab[..., 2] > .030) & (lab[..., 0] < .42); 屋 = grow(ok & (lab[..., 2] < .024) & (X > 左 + 4) & (Y > 476), 1); z &= ~屋; i = np.clip(np.round(左 - 2 - .6 * np.clip(u, 0, 99) - x0).astype(int), 0, B.w - 1); j = np.clip(np.round(Y - y0 + 1.2 * wave(X, 17, 8612)).astype(int), 0, B.h - 1); s = lab[j, i]; 涂色(B, z, s[..., 0], s[..., 1], s[..., 2]); lab = lab_(B); print('左上角', int(z.sum()))
    # 右边：顺着层往东续
    t = np.clip(X - 缝, 0, None); sx = 缝 - 1 - t * .70 - 1.5 * wave(Y, 23, 8604) * np.clip(t / 20, 0, 1); dy = np.clip(t / 40, 0, 1) * (4 * wave(X, 83, 8605) - .10 * t) + np.clip(t / 12, 0, 1) * 1.4 * wave(X, 19, 8606); i = np.clip(np.round(sx - x0).astype(int), 10766 - x0, 缝 - 1 - x0); j = np.round(Y - y0 + dy).astype(int); 顶_ = 482 - y0; j = np.clip(np.where(j < 顶_, 顶_ + (顶_ - j) // 2, j), 0, B.h - 1); 源 = lab[j, i]
    土 = ok & (X >= 缝) & (Y > np.maximum(末, 471)[None] - np.clip(t / 16, 0, 1) * (2 + 3.2 * wave(X, 37, 8607) + 1.6 * wave(X, 9, 8608))); 边_ = np.where(土.any(0), np.argmax(土, 0) + y0, 472)[None]; 深 = Y - 边_; 平 = np.median(lab[int(478 - y0):int(486 - y0), 10770 - x0:缝 - x0].reshape(-1, 3), 0); 顶带 = 土 & (深 < 9 + 3 * wave(X, 13, 8613)) & (t > 5 + 4 * bn(X, Y, 5, 3, 8614)); 源 = np.where(顶带[..., None], 平 + np.stack([.012 * (bn(X, Y, 15, 4, 8615) > .15) - .012 * (bn(X, Y, 13, 3, 8616) > .2), 0 * X, 0 * X], -1), 源); 上影 = -.022 * np.exp(-np.clip(Y - 末[None] - 1, 0, None) / 4.); 涂色(B, 土, 源[..., 0] + 上影 * np.clip(t / 14, 0, 1), 源[..., 1], 源[..., 2])
    L = lab_(B); 看 = lambda x, y, n: float(L[int(y - y0), int(x - x0), n])
    for n, (x, y, w, h, a) in enumerate(((10882, 545, 25, 15, .16), (10901, 551, 10, 7, -.3), (10812, 604, 17, 10, -.15), (10866, 624, 12, 7, .25))): 埋石.崩石(B, ok & (Y > 480), x, y, w, h, 8620 + n, a, 看(x, y, 0) + .030, .28, (看(x, y, 1), 看(x, y, 2)), w > 14)
    assert (B.a[..., 3] == al).all()
    for f, a, g, z in 存: c = int((a[g[1]] != B.a[g[0]]).any(-1)[z].sum()); a[g[1]][z] = B.a[g[0]][z]; Image.fromarray(a).save(f); print(f.parent.name, c)
if __name__ == '__main__': main()
