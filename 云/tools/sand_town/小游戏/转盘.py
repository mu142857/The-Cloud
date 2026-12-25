"""拉坯铺的转盘：八格，转过六分之一圈接得上。一格 46×23，盘正中在第 23 列，地面在第 21 行。
python3 -B 转盘.py [--装]     出 art/sand_town/小游戏/拉坯/转盘.png；--装 再拷进 cloud_steam/art/newlook/clay/"""
import sys, shutil; 装 = "--装" in sys.argv; sys.argv = ["x", "/tmp"]; sys.dont_write_bytecode = True
from pathlib import Path; H_ = Path(__file__).resolve().parent; sys.path.insert(0, str(H_)); 云 = H_.parents[2]
import tempfile; sys.argv[1] = tempfile.gettempdir()
from 拉坯_画 import 画盘, 盘, 地, CAM
import numpy as np; from PIL import Image
T = np.zeros((23, 46 * 8, 4), np.uint8); X, Y = 盘 - CAM[0] - 23, 地 - CAM[1] - 21
for i in range(8):
    A = np.full((270, 480, 3), 200, np.uint8); 画盘(A, i / 48); q = A[Y:Y + 23, X:X + 46]; 影 = (q == 124).all(-1); z = T[:, i * 46:i * 46 + 46]
    m = (q != 200).any(-1) & ~影; z[m, :3] = q[m]; z[m, 3] = 255; z[影] = (0, 0, 0, 97)
o = 云 / "art/sand_town/小游戏/拉坯/转盘.png"; Image.fromarray(T).save(o); print(o.name, T.shape)
if 装: d = 云.parent / "cloud_steam/art/newlook/clay"; d.mkdir(exist_ok=True); shutil.copy(o, d / "转盘.png"); print("拷了")
