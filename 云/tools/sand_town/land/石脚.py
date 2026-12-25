"""集市最东头路边那块红石头：底边一刀平，影子等宽接在下面，看着像石头从沙地里透出来。
石头脚堆上沙，左边厚右边薄，中间露一截石头，沙坎背光，跟地上的影子接成一片。只改已有的像素，轮廓不动，影子不用重算。
从 地面_新/打磨前/石脚/集市小件/ 的原样重画。"""
import numpy as np, shutil
from PIL import Image
from pathlib import Path
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/逆光/集市小件/路边的石头.png'; O = CL / '云/art/sand_town/地面_新/打磨前/石脚/集市小件/路边的石头.png'
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
沙, 沙暗, 沙深, 缝 = map(C, ('845034', '784729', '693c27', '4e281f'))      # 比第 2 轮暗一档：左边那堆亮黄太跳
# 每一列沙堆多高（34 列）：左边坡长，中间露着石头，右边一小堆
高 = [1, 2, 3, 4, 5, 5, 5, 4, 4, 3, 3, 3, 2, 2, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 2, 3, 3, 3, 2, 2, 1]
def main():
    if not O.exists(): O.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(F, O)
    a = np.array(Image.open(O).convert('RGBA')); al = a[..., 3].copy(); H, W = al.shape
    def 点(x, y, c):
        if 0 <= x < W and 0 <= y < H and al[y, x]: a[y, x, :3] = c
    for x, h in enumerate(高):
        for y in range(H - h, H): 点(x, y, 沙 if y == H - h else 沙暗)
    for x, y, n in ((6, 19, 4), (2, 20, 5), (10, 20, 3), (27, 20, 3)): [点(x + i, y, 沙深) for i in range(n)]
    for x, y, n in ((8, 17, 3), (12, 19, 2), (16, 21, 4), (22, 21, 3)): [点(x + i, y, 缝) for i in range(n)]      # 石头插进沙里的暗，只断断续续几处
    assert (a[..., 3] == al).all(); Image.fromarray(a).save(F)
if __name__ == '__main__': main()
