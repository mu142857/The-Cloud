"""下水道的顶（水道_5_崖身）和沟边的崖（半腰、沟底的 5_崖身）在沟 x=1000 接上：崖里的硬层往洞顶里伸，长短不一，越伸越薄收成尖，尖头化进左边的土层。
先跑 沟土.py、沟口崖.py，再跑这个。只改 水道_5_崖身.png 沟 x 780～1000 的顶，和 沟底/5_崖身.png 左沿露出来的几格黑。从 地面_新/打磨前/顶接缝/ 的原样重画。"""
from 埋物 import *; import shutil; from pathlib import Path; from PIL import Image
from 沟土 import 土, 顶点
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/凉沟'; O = CL / '云/art/sand_town/地面_新/打磨前/顶接缝'
def 读(p): return np.array(Image.open(p).convert('RGBA'))
def main():
    for b, k in (('水道', '水道_5_崖身.png'), ('沟底', '5_崖身.png')):
        if not (O / b / k).exists(): (O / b).mkdir(parents=True, exist_ok=True); shutil.copy2(F / b / k, O / b / k)
    a = 读(O / '水道/水道_5_崖身.png'); 底图 = 读(O / '沟底/5_崖身.png'); 腰 = 读(F / '半腰/5_崖身.png')
    右 = np.concatenate([腰[1984 - 1040:, :26], 底图[:220, :26]])      # 沟 y 1984 起
    h = 176; x0 = 760; Y, X = np.mgrid[1984:1984 + h, x0:1000].astype(float); s = np.s_[:h, x0:1000]; 原 = a[s].copy(); lab = KG.rgb2lab(原[..., :3])
    有 = 右[..., 3] > 0; R = KG.rgb2lab(右[..., :3]); 列 = np.array([np.median(R[i, :9][有[i, :9]], 0) if 有[i, :9].any() else [np.nan] * 3 for i in range(len(R))]); 好 = ~np.isnan(列[:, 0]) & (np.arange(len(R)) < 146) & (列[:, 1] > 0); 列 = np.stack([np.interp(np.arange(len(R)), np.nonzero(好)[0], 列[好, c]) for c in range(3)], -1)
    # 左边的底：照 X 880 左边那一段的颜色，叠同一套土层
    边 = np.interp(X, *zip(*顶点)); ok = 原[..., 3] > 0; 左块 = lab[20:h - 40, 60:130].reshape(-1, 3); 底 = np.broadcast_to(np.median(左块, 0), lab.shape).copy(); dv, dh = 土(X, Y); 底[..., 0] += dv
    进 = 1000 - X; 起 = np.clip(进 / 200., 0, 1); u = Y + .05 * 进 - .0011 * 进 ** 2 * .6 + 3 * wave(X, 61, 9701) * np.clip(进 / 40, 0, 1) + 1.2 * wave(X, 17, 9702) * np.clip(进 / 20, 0, 1)      # 顺着层走的高度，x=1000 处正好等于 Y
    # 按右边那一列的明暗切成层
    L = 列[:, 0]; 平 = np.convolve(np.pad(L, 4, 'edge'), np.ones(9) / 9, 'valid'); 界 = [0]
    for i in range(6, len(L) - 6):
        if abs(平[i + 3] - 平[i - 3]) > .022 and i - 界[-1] > 11: 界.append(i)
    界 = np.array(界 + [len(L)]); print('层', len(界) - 1, 界.tolist())
    k = np.clip(np.searchsorted(界, (u - 1984).ravel(), 'right') - 1, 0, len(界) - 2).reshape(X.shape); 上 = 界[k] + 1984.; 厚 = (界[k + 1] - 界[k]).astype(float); f = (u - 上) / 厚
    长 = 62 + 128 * cellrand(k, 0 * k, 9703); 心 = .35 + .3 * cellrand(k, 0 * k, 9704); 剩 = np.clip(1 - (进 / 长) ** 1.6, 0, 1); 在 = (进 < 长) & (f > 心 - 心 * 剩 - .02) & (f < 心 + (1 - 心) * 剩 + .02 + .05 * bn(X, Y, 13, 5, 9705) * (进 > 8))
    qi = np.clip(u - 1984, 0, len(L) - 1).astype(int); 层色 = 列[qi].copy(); v = 层色[..., 0]
    W = np.array([38., 57., 80.])[(cellrand(k, 0 * k, 9706) * 2.99).astype(int)]; U = X + 70 * cellrand(k, 0 * k, 9707) + .25 * (u - 上) + 2 * wave(Y, 19, 9708); fu = np.mod(U, W); j = np.floor(U / W); 块 = (cellrand(j, k, 9709) - .5) * np.clip(进 / 30, 0, 1)
    v = v + .034 * 块 - .034 * ((fu < 1.5) & (cellrand(j, k, 9710) > .35) & (f < .75) & (厚 > 13) & (进 > 9)) + .010 * (bn(X, Y, 37, 13, 9711) > .3) - .010 * (bn(X, Y, 29, 11, 9712) > .34)
    v = v * (1 - .45 * 起) + 底[..., 0] * .45 * 起; 层色[..., 0] = v; 层色[..., 1:] = 层色[..., 1:] * (1 - 起[..., None]) + 底[..., 1:] * 起[..., None]
    # 没有硬层的地方：近缝时往右边同高度的颜色靠一点
    近 = np.clip(1 - 进 / 95., 0, 1) ** 1.3 * .75; q = 底 * (1 - 近[..., None]) + 列[qi] * 近[..., None]; q = np.where(在[..., None], 层色, q)
    下影 = ~在 & np.roll(在, 2, 0) & (进 > 3); q[..., 0] -= .026 * 下影; 上光 = 在 & ~np.roll(在, 1, 0) & (bn(X, 0 * Y, 31, 9, 9713) > -.1) & (进 > 3); q[..., 0] += .022 * 上光
    q[..., 0] = np.round(q[..., 0] / .0125) * .0125
    m = ok & (Y < 边 - 1 + 2.5 * wave(X, 9, 9714)) & (X > 858 + 30 * bn(X, Y, 27, 13, 9715)); 石 = (np.abs(X - 838) < 38) & (Y > 2040) & (Y < 2106); m |= ok & 在 & (X > 800) & (Y < 边 - 2); m &= ~石; 原[m, :3] = KG.lab2rgb(q[m]); a[s] = 原; Image.fromarray(a).save(F / '水道/水道_5_崖身.png')
    # 沟底左沿那几格：下水道石壁的尾巴，还回改沟口崖以前的绿
    旧 = 读(O.parent / '沟口崖/沟底/5_崖身.png'); 底图[62:200, :14] = np.where((旧[62:200, :14, 1:2].astype(int) > 旧[62:200, :14, :1].astype(int) + 2), 旧[62:200, :14], 底图[62:200, :14]); Image.fromarray(底图).save(F / '沟底/5_崖身.png'); print('改', int(m.sum()))
if __name__ == '__main__': main()
