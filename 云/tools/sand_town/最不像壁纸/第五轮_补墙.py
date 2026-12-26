"""河08 小屋（bie）的墙：原先出图时照着撑木的样子挖空了，撑木一去就透出天来。只补去掉的那根和它的斜撑压过的格子（sand-key，第 5 轮）。
  python3 -B 第五轮_补墙.py [工程文件夹]     写 第5轮/换图/小屋/。墙的样子取自源头 沙漠房子/成品/bie（那边本来就是整的，不用改）。不改原件
要先跑过 第五轮_撑木.py，抠了哪些格子从它的图里比出来"""
import sys, numpy as np; from pathlib import Path; from PIL import Image
CL = Path(__file__).resolve().parents[4]; G = Path(sys.argv[1]) if len(sys.argv) > 1 else CL / 'cloud_steam'; 出 = CL / '云/art/sand_town/最不像壁纸/第5轮/换图'
A = lambda p: np.array(Image.open(p).convert('RGBA')); 旧, 新 = A(G / 'art/newlook/areas/sand_ji_x3/lower.png'), A(出 / 'sand_ji_x3_lower.png'); DX, DY = 8426 - 7695, 843 - 420
去 = ((旧[..., 3] > 0) & (新[..., 3] == 0))[DY:DY + 118, DX:DX + 157]; 去[:, :100] = 0; q = 去.copy()
for y, x in ((0, 1), (0, -1), (1, 0), (-1, 0)): q |= np.roll(去, (y, x), (0, 1))      # 挖的时候比木头宽一圈
源 = CL / '云/art/sand_town/沙漠房子/成品/bie'; 果 = 出 / '小屋'; 果.mkdir(parents=True, exist_ok=True); 房 = 'art/newlook/areas/sand_ji_x3/houses/bie/'
for 图, 源图, 名 in ((房 + '前墙.png', '前墙.png', '前墙'), (房 + '屋身.png', '屋身.png', '屋身'), (房 + '室内.png', '室内.png', '室内'), ('art/newlook/shafts/sand_ji_x3_bie.png', '室内.png', 'sand_ji_x3_bie')):
    a, b = A(G / 图), A(源 / 源图); h = q & (a[..., 3] == 0) & (b[..., 3] > 0); o = a.copy(); 同 = (a[..., 3] > 0) & (b[..., 3] > 0); d = a[..., :3].astype(int) - b[..., :3]
    for y, x in zip(*np.nonzero(h)):      # 墙是源头那张的原样，只照旁边的格子对一下烤过的光
        k = np.nonzero(同[y, max(0, x - 12):x + 13])[0]; k = k[(np.abs(b[y, max(0, x - 12) + k, :3].astype(int) - b[y, x, :3]).sum(-1) < 24)] if len(k) else k; o[y, x, :3] = np.clip(b[y, x, :3] + (np.median(d[y, max(0, x - 12) + k], 0) if len(k) else 0), 0, 255); o[y, x, 3] = 255
    Image.fromarray(o).save(果 / f'{名}.png'); print(名, '补', int(h.sum()), '别处变了', int(((a != o).any(-1) & ~h).sum()), '光差', np.abs(d[同]).mean().round(1))
