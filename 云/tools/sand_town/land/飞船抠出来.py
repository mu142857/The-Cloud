"""飞船从 sand_zhenxi 的 lower 里拆出来：没有船的 lower（船压出来的坑、挤起来的土都留着）、飞船、船前头的土；影子也从 影_zhenxi 里拆出来。
叠回去的次序（从后往前，跟游戏里一样，地面盖在 lower 前头）：没飞船的 lower → 飞船 → 船前的土 → main → 坑 → 没飞船的影 → 飞船影。叠完跟原来一格不差（跑的时候自己核对）。
船底被土盖住的那几格照作者原画（cloud_town/ship_parked.png）补，颜色取船上看得见的、原画里同色的最近一格。
只读游戏里现在的图；出到 云/art/sand_town/飞船抠出来/。"""
from 埋石 import *
from pathlib import Path
import json
CL = Path(__file__).resolve().parents[4]; 出 = CL / '云/art/sand_town/飞船抠出来'; SX, SY = 238, 355; 影在 = (-1739 + 1960, 403)
读 = lambda p: np.array(Image.open(p).convert('RGBA'))
存 = lambda n, a: Image.fromarray(a.astype(np.uint8)).save(出 / f'{n}.png')
def 叠(a, b, x, y):
    c = a.copy(); h, w = b.shape[:2]; m = b[..., 3] > 0; c[y:y + h, x:x + w][m] = b[m]; return c
def main():
    出.mkdir(parents=True, exist_ok=True); 原夹 = 出 / '原样'; 原夹.mkdir(exist_ok=True)
    for n, p in (('lower', 'newlook/areas/sand_zhenxi/lower.png'), ('影_zhenxi', 'jing/新/影_zhenxi.png')):
        if not (原夹 / f'{n}.png').exists(): Image.open(CL / 'cloud_steam/art' / p).save(原夹 / f'{n}.png')
    L = 读(原夹 / 'lower.png'); M = 读(CL / 'cloud_steam/art/newlook/areas/sand_zhenxi/main.png'); 画 = 读(CL / '云/art/cloud_town/ship_parked.png'); H, W = 画.shape[:2]
    形 = 画[..., 3] > 127; 现 = L[SY:SY + H, SX:SX + W].astype(int); assert (现[..., 3][形] > 0).all()
    灯 = (画[..., 0].astype(int) - 画[..., 2] > 60); y, x = np.mgrid[0:H, 0:W]
    土 = (现[..., 3] > 0) & (y >= 42) & (现[..., 0] - 现[..., 2] > 48) & ~(灯 & 形) & ~((x >= 136) & (y < 44)); 土 |= (现[..., 3] > 0) & ~形                                # 船外头那几粒也是土
    船 = np.zeros((H, W, 4), int); 见 = 形 & ~土; 船[见] = 现[见]
    for yy, xx in zip(*np.nonzero(形 & 土)):
        同 = 见 & (画[..., :3] == 画[yy, xx, :3]).all(-1) & (y > 40); 同 = 同 if 同.any() else 见 & (y > 40); d = (np.abs(y - yy) * 4 + np.abs(x - xx)) + 9999 * ~同; k = np.unravel_index(d.argmin(), d.shape); 船[yy, xx] = 船[k]
    # 没有船的 lower：船那一片先挖空，土放回去，再在船压着地的地方画坑
    N = L.copy(); 框 = N[SY:SY + H, SX:SX + W]; 框[见] = 0; 地 = M[SY:SY + H, SX:SX + W, 3] > 0; 坑 = 见 & 地
    土前 = np.zeros((H, W, 4), int); 压 = 形 & 土; 土前[压] = 现[压]
    # 影子：船那一整块连着的，从总的影子图里拿走
    S = 读(原夹 / '影_zhenxi.png'); m = S[..., 3] > 0; q = np.zeros(m.shape, bool); cx = 300 - 影在[0]; cy = int(np.nonzero(m[:, cx])[0][0]); st = [(cy, cx)]
    while st:
        a, b = st.pop()
        if 0 <= a < m.shape[0] and 0 <= b < m.shape[1] and m[a, b] and not q[a, b]: q[a, b] = 1; st += [(a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    ys, xs = np.nonzero(q); bx, by = xs.min(), ys.min(); 船影 = (S * q[..., None])[by:ys.max() + 1, bx:xs.max() + 1]; 余影 = S * ~q[..., None]
    # 坑：两堆土中间一道浅槽。后沿留一线亮沙，后壁在背光里，槽底有顺着船身蹭出来的道，前沿挤起来一点、受光。
    # 露在船身后头的归 lower；往下的一片单独一张，垫在船影底下，影子不透明，平时看不见
    bw, bh = 184, 26; B = Board(影在[0], 影在[1] - 1, bw, bh); B.a[...] = 0; B.a[..., :3] = 90; B.a[..., 3] = 255; X, Y = B.X, B.Y
    地顶 = (M[..., 3] > 0).argmax(0)[影在[0]:影在[0] + bw][None, :]; u = (X - 316) / 62.; 深 = 11.5 * np.clip(1 - np.abs(u) ** 2.6, 0, 1) + 1.6 * bn(X, 0 * Y, 13, 9, 14001) + .8 * bn(X, 0 * Y, 4, 9, 14002); d = Y - 地顶
    槽 = (d >= 0) & (d < 深) & (np.abs(u) < 1); t = d / np.maximum(深, 1)
    l = np.where(t < .34 + .10 * bn(X, 0 * Y, 9, 9, 14003), .300, np.where(t < .62 + .10 * bn(X, 0 * Y, 11, 9, 14004), .420, .520)); l = l + .040 * (bn(X, Y, 17, 1.6, 14005) > .25) - .040 * (bn(X, Y, 15, 1.4, 14006) > .30)
    涂色(B, 槽, l, .058 - .012 * (l > .45), .046 + .020 * (l > .45)); 后沿 = 槽 & (d < 1) & (bn(X, 0 * Y, 8, 9, 14007) > -.35); 涂色(B, 后沿, .80, .034, .072)
    唇 = (d >= 深) & (d < 深 + 1.6 + .7 * bn(X, 0 * Y, 6, 9, 14008)) & (np.abs(u) < .93) & (bn(X, 0 * Y, 10, 9, 14009) > -.45); 涂色(B, 唇, .900 - .05 * (d > 深 + 1), .022, .062); 唇下 = np.roll(唇, 1, 0) & ~唇 & (d > 深) & (bn(X, 0 * Y, 7, 9, 14010) > -.1); 涂色(B, 唇下, .640, .050, .070)
    整 = np.zeros((680, 1960, 4), int); 有 = 槽 | 唇 | 唇下; 整[影在[1] - 1:影在[1] - 1 + bh, 影在[0]:影在[0] + bw][有] = B.a[有]
    影罩 = np.zeros((680, 1960), bool); 影罩[影在[1]:影在[1] + q.shape[0], 影在[0]:影在[0] + q.shape[1]] = q; 船罩 = np.zeros((680, 1960), bool); 船罩[SY:SY + H, SX:SX + W] = 坑
    末 = 船罩 & ~np.roll(船罩, -1, 0); 暗 = np.zeros((680, 1960, 4), int); 暗[...] = (66, 28, 20, 255); 露 = 整.copy(); 露[末] = 暗[末]                       # 船底最后一行：抖起来露的就是它，一定要暗
    空处 = 船罩 & (整[..., 3] == 0) & ~末; 露[空处] = M[空处]; N[船罩] = 露[船罩]; 坑图 = 整 * (影罩 & (M[..., 3] > 0))[..., None]
    裁 = lambda a: (lambda yy, xx: (a[yy.min():yy.max() + 1, xx.min():xx.max() + 1], int(xx.min()), int(yy.min())))(*np.nonzero(a[..., 3]))
    土图, tx, ty = 裁(土前); 坑片, kx, ky = 裁(坑图); 存('坑', 坑片); 存('lower_没飞船', N); 存('飞船', 船); 存('船前的土', 土图); 存('影_zhenxi_没飞船', 余影); 存('飞船影', 船影)
    件 = {'说明': '坐标从 sand_zhenxi 那一块的左上角算（世界 -1960, 0）。次序从后往前：lower_没飞船、飞船、船前的土、main（地面，没动过）、坑、影_没飞船、飞船影。抖的时候只挪「飞船」，土不动', '坑': {'图': '坑', '在': [kx, ky]}, '飞船': {'图': '飞船', '在': [SX, SY]}, '船前的土': {'图': '船前的土', '在': [SX + tx, SY + ty]}, '飞船影': {'图': '飞船影', '在': [int(影在[0] + bx), int(影在[1] + by)]}, '影_zhenxi_没飞船': {'图': '影_zhenxi_没飞船', '在': list(影在)}, 'lower_没飞船': {'图': 'lower_没飞船', '在': [0, 0]}}
    (出 / '件.json').write_text(json.dumps(件, ensure_ascii=False, indent=1))
    # 核对：从存下来的文件叠回去
    规 = lambda a: a * (a[..., 3:] > 0)
    R = {k: 读(出 / f'{v["图"]}.png') for k, v in 件.items() if k != '说明'}; 回 = 叠(叠(R['lower_没飞船'], R['飞船'], *件['飞船']['在']), R['船前的土'], *件['船前的土']['在']); 影回 = 叠(R['影_zhenxi_没飞船'], R['飞船影'], int(bx), int(by)); 地原 = 叠(叠(L, M, 0, 0), S, *影在); 地回 = 叠(叠(叠(回, M, 0, 0), R['坑'], kx, ky), 影回, *影在); print('连地面一起叠，差', int((规(地回) != 规(地原)).any(-1).sum()))
    print('lower 差', int((规(回) != 规(L)).any(-1).sum()), '影 差', int((规(影回) != 规(S)).any(-1).sum()), '半透明', sum(int(((a[..., 3] > 0) & (a[..., 3] < 255)).sum()) for a in R.values()), '坑', int(坑.sum()), '补的船底', int((形 & 土).sum())); print(json.dumps({k: v['在'] for k, v in 件.items() if k != '说明'}, ensure_ascii=False), {k: a.shape[1::-1] for k, a in R.items()})
if __name__ == '__main__': main()
